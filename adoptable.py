#!/usr/bin/env python3
"""adoptable: open-source projects that are officially looking for a maintainer.

Commands
  collect    refresh entries from official adoption lists (Jenkins today)
  measure    read each project's git history and estimate its criticality score
  validate   check every data file (runs on each pull request)
  render     rebuild index.json and the table in README.md
  check      tell a team which of its Jenkins plugins need a maintainer

Standard library only. Python 3.9 or newer, plus git for "measure".
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import math
import pathlib
import re
import subprocess
import sys
import tempfile
import time
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parent
JENKINS_API = "https://plugins.jenkins.io/api/plugins?labels=adopt-this-plugin&limit=1000"
STATUSES = ("officially-seeking-maintainer", "no-maintainer-listed", "no-longer-listed")
HOSTS = ("https://github.com/", "https://gitlab.com/", "https://codeberg.org/")

# OpenSSF criticality score: weight and ceiling for each signal (original_pike.yml).
SIGNALS = {
    "age_months": (1.0, 120),
    "idle_months": (1.0, 120),  # smaller is better
    "contributors": (2.0, 5000),
    "organisations": (1.0, 10),
    "commits_per_week": (1.0, 1000),
    "releases": (0.5, 26),
    "issues_updated": (0.5, 5000),
    "issues_closed": (0.5, 5000),
    "comments_per_issue": (1.0, 15),
    "mentions": (2.0, 500000),
}
TOTAL_WEIGHT = sum(weight for weight, _ in SIGNALS.values())
# Organisations, issues, comments and mentions cannot be read from git alone. On the 154
# Jenkins repositories OpenSSF scored on 2025-07-25 they added a median of 0.097
# (middle half: 0.059 to 0.132).
MEDIAN_UPLIFT = 0.097

BOT = re.compile(r"\[bot\]|dependabot|renovate|github-actions|jenkins-?bot|noreply@jenkins", re.I)
NUMBERS = (
    "installs", "maintainers_listed", "active_security_warnings", "contributors_total",
    "contributors_12m", "age_years", "idle_months", "releases_12m",
)
REQUIRED = ("name", "ecosystem", "repo", "evidence", "status", "checked_on")
CRITICALITY = ("published", "published_on", "estimate_low", "estimate_mid")
ALLOWED = set(REQUIRED) | set(NUMBERS) | {"criticality", "notes"}


# ---------------------------------------------------------------- scoring

def criticality(**signals: float) -> float:
    """OpenSSF criticality score. Signals you leave out count as zero."""
    unknown = set(signals) - set(SIGNALS)
    if unknown:
        raise ValueError(f"unknown signals: {sorted(unknown)}")
    total = 0.0
    for name, (weight, ceiling) in SIGNALS.items():
        if name not in signals:
            continue
        value = min(max(float(signals[name]), 0.0), ceiling)
        if name == "idle_months":
            value = ceiling - value
        total += weight * math.log(1 + value) / math.log(1 + ceiling)
    return total / TOTAL_WEIGHT


def measure_history(path: pathlib.Path, now: float | None = None) -> dict:
    """Read what git alone can tell us about a project's health."""
    now = now or time.time()
    log = subprocess.run(
        ["git", "-C", str(path), "log", "--format=%ae%x01%an%x01%ct"],
        capture_output=True, text=True, errors="ignore", check=True,
    ).stdout.splitlines()
    commits = [line.split("\x01") for line in log if line.count("\x01") == 2]
    if not commits:
        raise ValueError(f"no commits found in {path}")
    people = [c for c in commits if not BOT.search(c[0] + c[1])]
    # One person often commits with several emails or names, so take the smaller count.
    contributors = min(len({c[0].lower() for c in people}), len({c[1].lower() for c in people}))
    stamps = [int(c[2]) for c in commits]
    year_ago = now - 365 * 86400
    tags = subprocess.run(
        ["git", "-C", str(path), "for-each-ref", "--format=%(creatordate:unix)", "refs/tags"],
        capture_output=True, text=True, check=True,
    ).stdout.split()
    month = 2629800
    result = {
        "contributors_total": contributors,
        "contributors_12m": len({c[1].lower() for c in people if int(c[2]) > year_ago}),
        "age_years": round((now - min(stamps)) / month / 12, 1),
        "idle_months": round(max(now - max(stamps), 0) / month, 1),
        "releases_12m": sum(int(t) > year_ago for t in tags),
    }
    low = criticality(
        age_months=(now - min(stamps)) / month,
        idle_months=(now - max(stamps)) / month,
        contributors=contributors,
        commits_per_week=sum(s > year_ago for s in stamps) / 52,
        releases=result["releases_12m"],
    )
    result["estimate_low"] = round(low, 3)
    result["estimate_mid"] = round(low + MEDIAN_UPLIFT, 3)
    return result


# ---------------------------------------------------------------- data files

def data_dir(root: pathlib.Path = ROOT) -> pathlib.Path:
    return root / "data" / "projects"


def load(root: pathlib.Path = ROOT) -> list[tuple[pathlib.Path, dict]]:
    return [(p, json.loads(p.read_text("utf-8"))) for p in sorted(data_dir(root).glob("*/*.json"))]


def save(path: pathlib.Path, entry: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(entry, indent=2, ensure_ascii=False) + "\n", "utf-8")


def problems(entry: dict, path: pathlib.Path, today: dt.date | None = None) -> list[str]:
    """Everything wrong with one entry, in plain words."""
    today = today or dt.date.today()
    found = [f"missing \"{key}\"" for key in REQUIRED if not entry.get(key)]
    found += [f"unknown field \"{key}\"" for key in entry if key not in ALLOWED]
    if entry.get("name") and entry["name"] != path.stem:
        found.append(f"\"name\" must match the file name ({path.stem})")
    if entry.get("ecosystem") and entry["ecosystem"] != path.parent.name:
        found.append(f"\"ecosystem\" must match the folder ({path.parent.name})")
    if entry.get("repo") and not str(entry["repo"]).startswith(HOSTS):
        found.append("\"repo\" must be a GitHub, GitLab or Codeberg link")
    if entry.get("evidence") and not str(entry["evidence"]).startswith("https://"):
        found.append("\"evidence\" must be an https link to the official source")
    if entry.get("status") and entry["status"] not in STATUSES:
        found.append(f"\"status\" must be one of: {', '.join(STATUSES)}")
    if entry.get("checked_on"):
        try:
            if dt.date.fromisoformat(str(entry["checked_on"])) > today:
                found.append("\"checked_on\" is in the future")
        except ValueError:
            found.append("\"checked_on\" must look like 2026-12-22")
    for key in NUMBERS:
        value = entry.get(key)
        if value is not None and (isinstance(value, bool) or not isinstance(value, (int, float)) or value < 0):
            found.append(f"\"{key}\" must be a number, zero or more")
    score = entry.get("criticality", {})
    if not isinstance(score, dict):
        found.append("\"criticality\" must be an object")
    else:
        found += [f"unknown field \"criticality.{key}\"" for key in score if key not in CRITICALITY]
        for key in ("published", "estimate_low", "estimate_mid"):
            value = score.get(key)
            if value is not None and (isinstance(value, bool) or not isinstance(value, (int, float)) or not 0 <= value <= 1):
                found.append(f"\"criticality.{key}\" must be between 0 and 1")
    return found


# ---------------------------------------------------------------- commands

def repo_link(scm) -> str:
    if isinstance(scm, dict):
        scm = scm.get("link") or ""
    link = str(scm or "").strip().rstrip("/")
    return link[:-4] if link.endswith(".git") else link


def merge_official(root: pathlib.Path, plugins: list[dict], today: dt.date) -> tuple[int, int, int]:
    """Fold the official Jenkins list into the data files. Returns (added, updated, delisted)."""
    folder, seen, added, updated = data_dir(root) / "jenkins", set(), 0, 0
    for plugin in plugins:
        name, link = plugin.get("name"), repo_link(plugin.get("scm"))
        if not name or not re.fullmatch(r"[A-Za-z0-9_.-]+", name) or not link.startswith(HOSTS):
            continue
        seen.add(name)
        path = folder / f"{name}.json"
        entry = json.loads(path.read_text("utf-8")) if path.exists() else {"name": name, "ecosystem": "jenkins"}
        added, updated = (added, updated + 1) if path.exists() else (added + 1, updated)
        entry.update({
            "repo": link,
            "evidence": f"https://plugins.jenkins.io/{name}/",
            "status": "officially-seeking-maintainer",
            "installs": int((plugin.get("stats") or {}).get("currentInstalls") or 0),
            "maintainers_listed": len(plugin.get("maintainers") or plugin.get("developers") or []),
            "active_security_warnings": sum(1 for w in plugin.get("securityWarnings") or [] if w.get("active")),
            "checked_on": today.isoformat(),
        })
        save(path, entry)
    delisted = 0
    for path in folder.glob("*.json"):
        entry = json.loads(path.read_text("utf-8"))
        if path.stem not in seen and entry.get("status") == "officially-seeking-maintainer":
            entry.update({"status": "no-longer-listed", "checked_on": today.isoformat()})
            save(path, entry)
            delisted += 1
    return added, updated, delisted


def cmd_collect(args) -> int:
    if args.from_file:
        payload = json.loads(pathlib.Path(args.from_file).read_text("utf-8"))
    else:
        request = urllib.request.Request(JENKINS_API, headers={"User-Agent": "adoptable"})
        with urllib.request.urlopen(request, timeout=120) as response:
            payload = json.load(response)
    plugins = payload.get("plugins") or []
    if len(plugins) < args.minimum:
        # A broken or partial answer must never mark hundreds of projects as delisted.
        print(f"only {len(plugins)} plugins came back, expected at least {args.minimum}; nothing changed")
        return 1
    added, updated, delisted = merge_official(ROOT, plugins, dt.date.today())
    print(f"added {added}, updated {updated}, no longer listed {delisted}")
    return 0


def cmd_measure(args) -> int:
    failed = 0
    entries = [(p, e) for p, e in load() if e.get("status") != "no-longer-listed" and (e.get("installs") or 0) >= args.min_installs]
    for path, entry in entries:
        with tempfile.TemporaryDirectory() as temp:
            target = pathlib.Path(args.cache) / entry["repo"].rsplit("/", 1)[-1] if args.cache else pathlib.Path(temp) / "repo"
            try:
                if not target.exists():
                    subprocess.run(
                        ["git", "clone", "-q", "--filter=tree:0", "--no-checkout", "--single-branch", "--", entry["repo"], str(target)],
                        check=True, timeout=180, capture_output=True,
                    )
                found = measure_history(target)
            except (subprocess.SubprocessError, ValueError) as error:
                print(f"skipped {entry['name']}: {error}")
                failed += 1
                continue
        entry.setdefault("criticality", {}).update({k: found.pop(k) for k in ("estimate_low", "estimate_mid")})
        entry.update(found)
        save(path, entry)
    print(f"measured {len(entries) - failed} projects, skipped {failed}")
    return 0


def cmd_validate(_args) -> int:
    entries, bad = load(), 0
    for path, entry in entries:
        for problem in problems(entry, path):
            print(f"{path.relative_to(ROOT)}: {problem}")
            bad += 1
    print(f"checked {len(entries)} projects, {bad} problems")
    return 1 if bad or not entries else 0


def table(entries: list[dict], limit: int) -> str:
    def cell(value, digits=None):
        if value is None:
            return "unknown"
        return f"{value:,.{digits}f}" if digits is not None else f"{value:,}"

    rows = ["| Project | Installs | Listed maintainers | People active in 12 months | Months since last commit | Criticality |",
            "|---|---:|---:|---:|---:|---|"]
    for e in entries[:limit]:
        score = e.get("criticality") or {}
        if score.get("published") is not None:
            shown = f"{score['published']:.2f} published"
        elif score.get("estimate_mid") is not None:
            shown = f"about {score['estimate_mid']:.2f}"
        else:
            shown = "not measured"
        rows.append(f"| [{e['name']}]({e['repo']}) | {cell(e.get('installs'))} | {cell(e.get('maintainers_listed'))} | "
                    f"{cell(e.get('contributors_12m'))} | {cell(e.get('idle_months'), 1)} | {shown} |")
    return "\n".join(rows)


def cmd_render(args) -> int:
    live = [e for _, e in load() if e["status"] != "no-longer-listed"]
    live.sort(key=lambda e: (-(e.get("installs") or 0), e["name"]))
    (ROOT / "index.json").write_text(json.dumps({"count": len(live), "projects": live}, indent=1, ensure_ascii=False) + "\n", "utf-8")
    readme = (ROOT / "README.md").read_text("utf-8")
    block = f"<!-- table:start -->\n{table(live, args.limit)}\n<!-- table:end -->"
    new, count = re.subn(r"<!-- table:start -->.*?<!-- table:end -->", lambda _: block, readme, flags=re.S)
    if count != 1:
        print("README.md needs exactly one pair of table markers")
        return 1
    (ROOT / "README.md").write_text(new, "utf-8")
    print(f"rendered {len(live)} projects, {min(args.limit, len(live))} in the README")
    return 0


COLUMNS = ("name", "ecosystem", "repo", "evidence", "status", "checked_on", "installs",
           "maintainers_listed", "contributors_12m", "idle_months", "criticality")

SCHEMA = """
create table if not exists projects (
  ecosystem text not null,
  name text not null,
  repo text, evidence text, status text, checked_on date,
  installs integer, maintainers_listed integer, contributors_12m integer,
  idle_months real, criticality real,
  updated_at timestamptz not null default now(),
  primary key (ecosystem, name)
);
create table if not exists snapshots (
  taken_on date not null,
  ecosystem text not null,
  name text not null,
  status text, installs integer, criticality real,
  primary key (taken_on, ecosystem, name)
);
"""


def criticality_value(entry: dict):
    """The published OpenSSF score if there is one, else our mid estimate."""
    c = entry.get("criticality")
    if isinstance(c, dict):
        return c["published"] if c.get("published") is not None else c.get("estimate_mid")
    return c


def rows(entries: list[dict]) -> list[tuple]:
    """One tuple per entry, in COLUMNS order; missing values become None."""
    return [tuple(criticality_value(e) if c == "criticality" else e.get(c) for c in COLUMNS) for e in entries]


def cmd_publish(args) -> int:
    """Copy index.json into Postgres (any provider; DATABASE_URL), keeping a dated snapshot."""
    import os
    url = args.database_url or os.environ.get("DATABASE_URL")
    if not url:
        print("Set DATABASE_URL (see docs/self-host.md)")
        return 2
    try:
        import psycopg
    except ImportError:
        print('publish needs psycopg: pip install "psycopg[binary]"')
        return 2
    entries = json.loads((ROOT / "index.json").read_text("utf-8"))["projects"]
    names = ", ".join(COLUMNS)
    marks = ", ".join(["%s"] * len(COLUMNS))
    updates = ", ".join(f"{c} = excluded.{c}" for c in COLUMNS[2:])
    today = dt.date.today()
    with psycopg.connect(url) as conn, conn.cursor() as cur:
        cur.execute(SCHEMA)
        cur.executemany(
            f"insert into projects ({names}) values ({marks}) "
            f"on conflict (ecosystem, name) do update set {updates}, updated_at = now()",
            rows(entries))
        cur.executemany(
            "insert into snapshots values (%s, %s, %s, %s, %s, %s) on conflict do nothing",
            [(today, e["ecosystem"], e["name"], e.get("status"), e.get("installs"), criticality_value(e)) for e in entries])
    print(f"published {len(entries)} projects and a snapshot for {today}")
    return 0


def plugin_names(text: str) -> list[str]:
    """Plugin IDs from a Jenkins plugins.txt file ("git:5.7.0", "git", comments allowed)."""
    names = []
    for line in text.splitlines():
        line = line.split("#", 1)[0].strip()
        if line:
            names.append(re.split(r"[:\s]", line, maxsplit=1)[0])
    return names


def cmd_check(args) -> int:
    known = {e["name"]: e for e in json.loads((ROOT / "index.json").read_text("utf-8"))["projects"] if e["ecosystem"] == "jenkins"}
    source = pathlib.Path(args.file)
    if not source.is_file():
        print(f"{args.file} not found")
        return 2
    names = plugin_names(source.read_text("utf-8"))
    hits = [known[n] for n in dict.fromkeys(names) if n in known]
    for e in hits:
        warnings = e.get("active_security_warnings") or 0
        note = f", {warnings} open security warning{'s' if warnings != 1 else ''}" if warnings else ""
        message = f"{e['name']} is looking for a maintainer ({e.get('maintainers_listed', 0)} listed{note}). You can help: {e['evidence']}"
        print(f"::warning file={args.file}::{message}" if args.github else message)
    print(f"{len(hits)} of {len(set(names))} plugins need a maintainer")
    return 1 if hits and args.strict else 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    commands = parser.add_subparsers(dest="command", required=True)
    p = commands.add_parser("collect"); p.add_argument("--from-file"); p.add_argument("--minimum", type=int, default=50); p.set_defaults(run=cmd_collect)
    p = commands.add_parser("measure"); p.add_argument("--min-installs", type=int, default=0); p.add_argument("--cache"); p.set_defaults(run=cmd_measure)
    p = commands.add_parser("validate"); p.set_defaults(run=cmd_validate)
    p = commands.add_parser("render"); p.add_argument("--limit", type=int, default=25); p.set_defaults(run=cmd_render)
    p = commands.add_parser("publish"); p.add_argument("--database-url"); p.set_defaults(run=cmd_publish)
    p = commands.add_parser("check"); p.add_argument("file", nargs="?", default="plugins.txt"); p.add_argument("--strict", action="store_true"); p.add_argument("--github", action="store_true"); p.set_defaults(run=cmd_check)
    args = parser.parse_args(argv)
    return args.run(args)


if __name__ == "__main__":
    sys.exit(main())

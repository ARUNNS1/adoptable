import contextlib
import datetime as dt
import io
import json
import pathlib
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import adoptable  # noqa: E402

TODAY = dt.date(2026, 12, 22)


def entry(**changes):
    base = {
        "name": "demo", "ecosystem": "jenkins", "repo": "https://github.com/jenkinsci/demo-plugin",
        "evidence": "https://plugins.jenkins.io/demo/", "status": "officially-seeking-maintainer", "checked_on": "2026-12-22",
    }
    base.update(changes)
    return base


def quiet(function, *args):
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        code = function(*args)
    return code, out.getvalue()


class Score(unittest.TestCase):
    def test_weights_add_up_to_the_openssf_total(self):
        self.assertAlmostEqual(adoptable.TOTAL_WEIGHT, 10.5)

    def test_perfect_and_empty_projects(self):
        best = {name: ceiling for name, (_, ceiling) in adoptable.SIGNALS.items()}
        best["idle_months"] = 0
        self.assertAlmostEqual(adoptable.criticality(**best), 1.0)
        self.assertEqual(adoptable.criticality(), 0.0)

    def test_matches_scores_openssf_published(self):
        # Rows from OpenSSF's 2025-07-25 dataset: (signals, published score).
        published = {
            "testng-plugin": ((182, 36, 7, 1.25, 2, 7), 0.41105),
            "android-emulator": ((186, 42, 5, 1.13, 3, 29), 0.42558),
            "NixOS/nixpkgs": ((272, 5000, 8, 3377.12, 5, 284334), 0.77163),
        }
        for name, ((age, people, orgs, commits, releases, mentions), expected) in published.items():
            with self.subTest(name):
                score = adoptable.criticality(
                    age_months=age, idle_months=0, contributors=people, organisations=orgs,
                    commits_per_week=commits, releases=releases, mentions=mentions)
                self.assertAlmostEqual(score, expected, places=4)

    def test_stale_projects_score_lower(self):
        self.assertLess(adoptable.criticality(age_months=60, idle_months=100), adoptable.criticality(age_months=60, idle_months=1))

    def test_unknown_signal_is_refused(self):
        with self.assertRaises(ValueError):
            adoptable.criticality(stars=10)


class Validation(unittest.TestCase):
    path = pathlib.Path("data/projects/jenkins/demo.json")

    def test_good_entry(self):
        self.assertEqual(adoptable.problems(entry(installs=5, criticality={"published": 0.41}), self.path, TODAY), [])

    def test_each_mistake_is_named(self):
        cases = {
            "missing \"evidence\"": entry(evidence=""),
            "unknown field": entry(instals=3),
            "match the file name": entry(name="other"),
            "match the folder": entry(ecosystem="conda-forge"),
            "GitHub, GitLab or Codeberg": entry(repo="http://example.com/x"),
            "must be one of": entry(status="orphan"),
            "in the future": entry(checked_on="2027-01-01"),
            "must look like": entry(checked_on="22/12/2026"),
            "zero or more": entry(installs=-1),
            "between 0 and 1": entry(criticality={"published": 41}),
        }
        for words, bad in cases.items():
            with self.subTest(words):
                self.assertTrue(any(words in p for p in adoptable.problems(bad, self.path, TODAY)))

    def test_true_is_not_a_number(self):
        self.assertTrue(adoptable.problems(entry(installs=True), self.path, TODAY))


class Collecting(unittest.TestCase):
    plugins = [
        {"name": "alpha", "scm": "https://github.com/jenkinsci/alpha-plugin", "stats": {"currentInstalls": 900},
         "maintainers": [{"id": "a"}], "securityWarnings": [{"active": True}, {"active": False}]},
        {"name": "beta", "scm": {"link": "https://github.com/jenkinsci/beta-plugin.git"}, "stats": None},
        {"name": "../evil", "scm": "https://github.com/x/y"},
        {"name": "nolink", "scm": None},
    ]

    def test_merge_adds_updates_and_delists(self):
        with tempfile.TemporaryDirectory() as temp:
            root = pathlib.Path(temp)
            folder = root / "data/projects/jenkins"
            adoptable.save(folder / "gone.json", entry(name="gone"))
            adoptable.save(folder / "alpha.json", entry(name="alpha", contributors_total=12))
            self.assertEqual(adoptable.merge_official(root, self.plugins, TODAY), (1, 1, 1))
            alpha = json.loads((folder / "alpha.json").read_text())
            self.assertEqual((alpha["installs"], alpha["maintainers_listed"], alpha["active_security_warnings"]), (900, 1, 1))
            self.assertEqual(alpha["contributors_total"], 12, "measured fields must survive a refresh")
            self.assertEqual(json.loads((folder / "beta.json").read_text())["repo"], "https://github.com/jenkinsci/beta-plugin")
            self.assertEqual(json.loads((folder / "gone.json").read_text())["status"], "no-longer-listed")
            self.assertEqual(sorted(p.stem for p in folder.glob("*.json")), ["alpha", "beta", "gone"])
            for path, item in adoptable.load(root):
                self.assertEqual(adoptable.problems(item, path, TODAY), [])

    def test_short_answer_changes_nothing(self):
        with tempfile.TemporaryDirectory() as temp:
            source = pathlib.Path(temp) / "api.json"
            source.write_text(json.dumps({"plugins": self.plugins[:1]}))
            with mock.patch.object(adoptable, "ROOT", pathlib.Path(temp)):
                code, text = quiet(adoptable.main, ["collect", "--from-file", str(source)])
            self.assertEqual(code, 1)
            self.assertIn("nothing changed", text)


class Measuring(unittest.TestCase):
    def test_history_counts_people_not_bots(self):
        with tempfile.TemporaryDirectory() as temp:
            def git(*args, name="Asha", mail="asha@example.com", when="2026-12-01T00:00:00"):
                subprocess.run(["git", "-C", temp, *args], check=True, capture_output=True, env={
                    "PATH": "/usr/bin:/bin:/usr/local/bin", "HOME": temp, "GIT_AUTHOR_NAME": name, "GIT_AUTHOR_EMAIL": mail,
                    "GIT_COMMITTER_NAME": name, "GIT_COMMITTER_EMAIL": mail, "GIT_AUTHOR_DATE": when, "GIT_COMMITTER_DATE": when})
            git("init", "-q")
            git("commit", "-q", "--allow-empty", "-m", "start", when="2020-01-01T00:00:00")
            git("commit", "-q", "--allow-empty", "-m", "fix", name="Ravi", mail="ravi@example.com")
            git("commit", "-q", "--allow-empty", "-m", "bump", name="dependabot[bot]", mail="bot@example.com")
            git("-c", "tag.gpgSign=false", "tag", "-a", "v1", "-m", "v1")
            now = dt.datetime(2026, 12, 22, tzinfo=dt.timezone.utc).timestamp()
            found = adoptable.measure_history(pathlib.Path(temp), now)
            self.assertEqual((found["contributors_total"], found["contributors_12m"], found["releases_12m"]), (2, 1, 1))
            self.assertAlmostEqual(found["age_years"], 7.0, delta=0.1)
            self.assertAlmostEqual(found["estimate_mid"] - found["estimate_low"], adoptable.MEDIAN_UPLIFT, places=3)


class Checking(unittest.TestCase):
    def test_plugins_txt_formats(self):
        text = "git:5.7.0\n# comment\n\ntestng-plugin  # inline\njob-dsl:1.93:https://x\n"
        self.assertEqual(adoptable.plugin_names(text), ["git", "testng-plugin", "job-dsl"])

    def test_check_warns_and_strict_fails(self):
        with tempfile.TemporaryDirectory() as temp:
            root = pathlib.Path(temp)
            (root / "index.json").write_text(json.dumps({"projects": [entry(maintainers_listed=0, active_security_warnings=2)]}))
            (root / "plugins.txt").write_text("demo:1\ngit:2\n")
            with mock.patch.object(adoptable, "ROOT", root):
                code, text = quiet(adoptable.main, ["check", str(root / "plugins.txt"), "--github"])
                self.assertEqual(code, 0)
                self.assertIn("::warning", text)
                self.assertIn("2 open security warnings", text)
                self.assertIn("1 of 2 plugins", text)
                self.assertEqual(quiet(adoptable.main, ["check", str(root / "plugins.txt"), "--strict"])[0], 1)
                self.assertEqual(quiet(adoptable.main, ["check", str(root / "missing.txt")])[0], 2)


class RealData(unittest.TestCase):
    def test_every_shipped_entry_is_valid(self):
        items = adoptable.load()
        self.assertGreater(len(items), 0)
        for path, item in items:
            with self.subTest(path.name):
                self.assertEqual(adoptable.problems(item, path), [])

    def test_index_and_readme_are_up_to_date(self):
        root = adoptable.ROOT
        before = [(root / name).read_text("utf-8") for name in ("index.json", "README.md")]
        self.assertEqual(quiet(adoptable.main, ["render"])[0], 0)
        self.assertEqual(before, [(root / name).read_text("utf-8") for name in ("index.json", "README.md")])


class PublishRows(unittest.TestCase):
    def test_published_score_wins_over_estimate(self):
        e = {"name": "x", "ecosystem": "jenkins", "criticality": {"published": 0.41, "estimate_mid": 0.3}}
        self.assertEqual(adoptable.criticality_value(e), 0.41)

    def test_estimate_used_when_unpublished(self):
        e = {"name": "x", "ecosystem": "jenkins", "criticality": {"published": None, "estimate_mid": 0.37}}
        self.assertEqual(adoptable.criticality_value(e), 0.37)

    def test_rows_follow_columns_and_fill_gaps(self):
        row = adoptable.rows([{"name": "x", "ecosystem": "jenkins"}])[0]
        self.assertEqual(len(row), len(adoptable.COLUMNS))
        self.assertEqual(row[:2], ("x", "jenkins"))
        self.assertIsNone(row[-1])

    def test_publish_without_url_explains(self):
        import os
        saved = os.environ.pop("DATABASE_URL", None)
        try:
            self.assertEqual(adoptable.main(["publish"]), 2)
        finally:
            if saved is not None:
                os.environ["DATABASE_URL"] = saved


if __name__ == "__main__":
    unittest.main()

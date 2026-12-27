# Contributing

Every kind of help counts. Adding one project takes about five minutes.

All contributions are volunteer and unpaid. Please don't ask for payment in claims or pull requests; we can't accept work offered on paid terms.

## Add a project

1. Find a project whose community **officially** says it needs a maintainer. A quiet repository is not enough. You need a public page, label or notice.
2. Create one file: `data/projects/<community>/<project>.json`.
3. Fill it in:

```json
{
  "name": "example-plugin",
  "ecosystem": "jenkins",
  "repo": "https://github.com/jenkinsci/example-plugin",
  "evidence": "https://plugins.jenkins.io/example-plugin/",
  "status": "officially-seeking-maintainer",
  "checked_on": "2026-12-22",
  "notes": "Optional: one line about what kind of help is needed."
}
```

4. Open a pull request. An automatic check tells you if anything is wrong, in plain words.

The file name must match `name` and the folder must match `ecosystem`. Leave the numbers out: the weekly job fills them in.

## Other good contributions

- **Correct an entry.** If a project has found a maintainer, change `status` to `no-longer-listed` and link the proof in your pull request. Jenkins entries refresh themselves every Monday.
- **Adopt something and tell us.** Update its entry and add a note.
- **Connect another community.** See [docs/first-issues.md](docs/first-issues.md).

## Changing how data is published

If your pull request touches `publish` or the database tables, test it on a copy of the data first:

1. Load the list into your own database once (see [docs/self-host.md](docs/self-host.md)).
2. On Neon, create a branch for your pull request (dashboard: **Branches**, then **New branch**). It's a full copy made in about a second.
3. Point `DATABASE_URL` at the branch, run `python adoptable.py publish`, and check the tables.
4. Delete the branch when the pull request is merged.

Any other Postgres works too. Never paste a connection string into an issue or pull request.

## Using AI

AI tools are fine. Two rules:

- Say in the pull request that you used one.
- Open the evidence link yourself and check it says what the entry says. A person has to stand behind every entry.

Pull requests opened by unattended agents will be closed.

## Running the checks

```
python adoptable.py validate
python -m unittest discover -s tests
```

## Be kind

Maintainers of these projects gave their time for free, often for years. Never describe a project or the people behind it as "dead", "abandoned" or "failed".

# adoptable

**Open-source projects that are officially looking for a maintainer, ranked by how many people depend on them.**

Hundreds of projects that companies run every day are asking for someone to look after them. Their communities publish lists, but the lists are scattered and few people read them. `adoptable` pulls them into one place and adds what a volunteer needs to know: how widely the project is used, how many people are still active on it, and how critical it is.

It starts with Jenkins, which had 346 plugins up for adoption on 22 December 2026. The list covers the ones whose code is publicly linked, and it refreshes every Monday. Other communities come next.

## New here? Start with a small task

You don't need to know Jenkins, and most first tasks need no code. Pick one, leave a comment so nobody doubles up, and open a pull request.

- **Read and describe:** say what kind of help [five of these plugins](https://github.com/ARUNNS1/adoptable/issues/1) need.
- **Write:** turn the adoption guide into a [one-page checklist](https://github.com/ARUNNS1/adoptable/issues/6), or translate [Before you adopt](#before-you-adopt-a-project) into your language ([pick a language](https://github.com/ARUNNS1/adoptable/issues?q=is%3Aopen+label%3A%22good+first+issue%22+Translate)). Hindi is done.
- **Code a little:** [show each project's notes](https://github.com/ARUNNS1/adoptable/issues/15) in the table below.
- **Code more:** connect [Debian](https://github.com/ARUNNS1/adoptable/issues/7), [Fedora](https://github.com/ARUNNS1/adoptable/issues/8), [WordPress](https://github.com/ARUNNS1/adoptable/issues/9) or [RubyGems](https://github.com/ARUNNS1/adoptable/issues/10).

[All open tasks](https://github.com/ARUNNS1/adoptable/issues) · [How to contribute](CONTRIBUTING.md)

## Where help is needed most

<!-- table:start -->
| Project | Installs | Listed maintainers | People active in 12 months | Months since last commit | Criticality |
|---|---:|---:|---:|---:|---|
| [run-condition](https://github.com/jenkinsci/run-condition-plugin) | 51,431 | 5 | 4 | 0.7 | about 0.36 |
| [conditional-buildstep](https://github.com/jenkinsci/conditional-buildstep-plugin) | 46,908 | 7 | 2 | 0.7 | about 0.37 |
| [copyartifact](https://github.com/jenkinsci/copyartifact-plugin) | 39,784 | 4 | 2 | 0.3 | 0.35 published |
| [mercurial](https://github.com/jenkinsci/mercurial-plugin) | 36,329 | 7 | 1 | 1.6 | about 0.40 |
| [job-dsl](https://github.com/jenkinsci/job-dsl-plugin) | 35,822 | 2 | 5 | 0.6 | 0.41 published |
| [nodelabelparameter](https://github.com/jenkinsci/nodelabelparameter-plugin) | 15,966 | 2 | 2 | 0.3 | about 0.39 |
| [commons-httpclient3-api](https://github.com/jenkinsci/commons-httpclient3-api-plugin) | 15,842 | 1 | 1 | 0.7 | about 0.30 |
| [build-pipeline-plugin](https://github.com/jenkinsci/build-pipeline-plugin) | 14,572 | 5 | 4 | 0.0 | about 0.41 |
| [build-timestamp](https://github.com/jenkinsci/build-timestamp-plugin) | 13,324 | 3 | 4 | 0.7 | about 0.37 |
| [ivy](https://github.com/jenkinsci/ivy-plugin) | 12,484 | 1 | 2 | 1.3 | about 0.39 |
| [icon-shim](https://github.com/jenkinsci/icon-shim-plugin) | 12,067 | 0 | 0 | 70.7 | about 0.32 |
| [cvs](https://github.com/jenkinsci/cvs-plugin) | 12,044 | 2 | 3 | 2.7 | about 0.39 |
| [description-setter](https://github.com/jenkinsci/description-setter-plugin) | 8,303 | 2 | 0 | 1.3 | about 0.36 |
| [promoted-builds](https://github.com/jenkinsci/promoted-builds-plugin) | 7,950 | 9 | 4 | 1.3 | 0.34 published |
| [jquery-ui](https://github.com/jenkinsci/jquery-ui-plugin) | 6,779 | 0 | 0 | 74.9 | about 0.32 |
| [m2release](https://github.com/jenkinsci/m2release-plugin) | 6,772 | 2 | 3 | 3.9 | about 0.38 |
| [nexus-artifact-uploader](https://github.com/jenkinsci/nexus-artifact-uploader-plugin) | 6,547 | 2 | 1 | 0.5 | about 0.36 |
| [testng-plugin](https://github.com/jenkinsci/testng-plugin-plugin) | 6,185 | 3 | 3 | 1.3 | 0.41 published |
| [permissive-script-security](https://github.com/jenkinsci/permissive-script-security-plugin) | 6,157 | 1 | 0 | 44.1 | about 0.31 |
| [discard-old-build](https://github.com/jenkinsci/discard-old-build-plugin) | 5,687 | 1 | 1 | 0.7 | about 0.36 |
| [flexible-publish](https://github.com/jenkinsci/flexible-publish-plugin) | 5,148 | 1 | 2 | 4.4 | about 0.35 |
| [plot](https://github.com/jenkinsci/plot-plugin) | 4,607 | 4 | 2 | 1.3 | about 0.39 |
| [preSCMbuildstep](https://github.com/jenkinsci/pre-scm-buildstep-plugin) | 4,564 | 1 | 0 | 1.3 | about 0.33 |
| [versionnumber](https://github.com/jenkinsci/versionnumber-plugin) | 4,541 | 4 | 1 | 1.7 | about 0.36 |
| [ssh2easy](https://github.com/jenkinsci/ssh2easy-plugin) | 4,463 | 1 | 0 | 28.5 | about 0.33 |
<!-- table:end -->

Installs come from the Jenkins plugin site. People and commit dates come from each project's git history. "Published" criticality is OpenSSF's own score from 25 July 2025. "About" means our estimate, explained [below](#how-criticality-is-estimated).

The full list is in [`index.json`](index.json).

## Do you depend on one of these?

If your repository has a Jenkins `plugins.txt`, this Action tells you which of your plugins need a maintainer. It reads that one file, sends nothing anywhere and never fails your build unless you ask it to.

```yaml
name: Plugins needing a maintainer
on:
  schedule: [{cron: "17 6 * * 1"}]
  workflow_dispatch:
jobs:
  check:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v6
      - uses: ARUNNS1/adoptable@main
        with:
          file: plugins.txt
```

Or run it yourself:

```
python adoptable.py check plugins.txt
```

## Planning to apply to Google Summer of Code?

Read this first. GSoC 2027 is only open to students and open source beginners, and its FAQ says regular contributors to an open source project are not beginners ([GSoC FAQ](https://developers.google.com/open-source/gsoc/faq)). Becoming a plugin's maintainer can make you ineligible. If you plan to apply, check with the GSoC organisation before you adopt. Thanks to Kris Stern of the Jenkins project for flagging this.

## Run your own index

Want to query the list, join it with your own systems or track changes week by week? `python adoptable.py publish` loads it into any Postgres database. We recommend [Neon](https://neon.com)'s free plan, and the [setup guide](docs/self-host.md) takes about five minutes.

## Before you adopt a project
Read it in: [日本語](docs/before-you-adopt.ja.md) · [हिंदी](docs/before-you-adopt.hi.md) · [Português (Brasil)](docs/before-you-adopt.pt-BR.md) · [Español](docs/before-you-adopt.es.md)

Adoption is a promise to the people who run that software.

- **Start with a pull request, not a request for access.** Fix a build, close a bug, update a dependency. Then offer to help maintain it.
- **Use your real identity.** The `xz` backdoor found in 2024 came from a volunteer who had spent about two years earning trust. Communities are right to be careful with new accounts.
- **Keep the people already there.** Ask to join them before you ask to replace them.
- **Be reachable for security reports.** If you can't be, don't take the project.
- **Step down in public** when you run out of time, so the next person can find it.

## Add a project

One project is one small file, and you don't need to write code. See [CONTRIBUTING.md](CONTRIBUTING.md). For other ways to help, pick a [`good first issue`](https://github.com/ARUNNS1/adoptable/labels/good%20first%20issue) or see [where to start](docs/first-issues.md).

## How criticality is estimated

OpenSSF's [criticality score](https://github.com/ossf/criticality_score) runs from 0 to 1 and combines ten signals. Five of them can be read from a project's git history: age, last commit, contributors, commit rate and releases. The other five (organisations, issues updated, issues closed, comments and mentions) can't.

So we compute the part git can show and add 0.097. That was the median gap between the two on the 154 Jenkins repositories OpenSSF scored in July 2025. Half of them fell between 0.059 and 0.132, so treat an estimate as right to within about 0.04. For an official figure, run OpenSSF's own tool.

## Commands

| Command | What it does |
|---|---|
| `python adoptable.py collect` | Refresh entries from the official Jenkins list |
| `python adoptable.py measure` | Read each project's history (needs git and a connection) |
| `python adoptable.py validate` | Check every data file |
| `python adoptable.py render` | Rebuild `index.json` and the table above |
| `python adoptable.py check plugins.txt` | Find your own plugins on the list |
| `python adoptable.py publish` | Load the list into Postgres ([setup](docs/self-host.md)) |

It needs Python 3.9 or newer and nothing else. Only `publish` also needs `psycopg` and a database.

## Contributors

Thank you to everyone who has helped:

- [@pawanshrivas7](https://github.com/pawanshrivas7): Hindi translation of [Before you adopt](docs/before-you-adopt.hi.md)

Your name goes here when your first pull request is merged.

## Licence

[MIT](LICENSE), for the code and the data.

Before offering to adopt a listed project, check the project's own repository for recent maintainer activity and confirm that it is still looking for help. Listings can change between refreshes, so this avoids duplicate offers.


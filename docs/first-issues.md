# First issues, ready to open

Paste each one as its own GitHub issue with the label `good first issue`. They don't overlap, so many people can work at once.

## No code needed

1. **Confirm ten Jenkins entries.** Open the evidence link for ten projects, check the adoption notice is still there, and update `checked_on`.
2. **Add a one-line `notes` field to five entries.** Say what kind of help the project needs, from its README or open issues.
3. **Write "How I adopted a project".** One page in `docs/stories/` about a real adoption: what you did first, how long it took, what surprised you.
4. **Translate "Before you adopt a project".** Add `docs/before-you-adopt.<language>.md` in a language you speak well.
5. **Explain the Jenkins adoption steps in plain words.** Turn the official guide into a one-page checklist, with links to the original.

## A little code

Each of these connects one more community. Copy the shape of `merge_official` in `adoptable.py`, add a small saved sample of the source for tests, and keep to the standard library.

6. **Debian:** packages marked "orphaned" or "request for adoption" in the Work-Needing and Prospective Packages list.
7. **Fedora:** the orphaned packages report.
8. **Nixpkgs:** packages with an empty maintainer list.
9. **WordPress:** plugins tagged `adopt-me`.
10. **RubyGems:** gems whose owners have posted an adoption notice.
11. **GitHub topics:** repositories tagged `maintainer-wanted`.
12. **conda-forge:** package repositories whose maintainers have asked for help in an open issue.

## Make the check useful to more teams

13. **Read `plugins.yaml`** as well as `plugins.txt`.
14. **Read `package.json`, `requirements.txt` and `Gemfile`** once a matching community is connected.
15. **Write the result to the GitHub job summary** as a table.

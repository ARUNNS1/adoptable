# Adopting a Jenkins plugin: one page checklist

This checklist summarises, in plain steps, what adopting an unmaintained Jenkins plugin involves. It is a starting point only. Read the [official Jenkins adoption guide](https://www.jenkins.io/doc/developer/plugin-governance/adopt-a-plugin/) before you begin, and follow it where this page and the guide differ.

## 1. Decide whether the plugin is right for you

- [ ] Check that the plugin really is up for adoption, and look at when it was last released. See the [official guide](https://www.jenkins.io/doc/developer/plugin-governance/adopt-a-plugin/).
- [ ] Read its recent issues and pull requests to gauge how much work is waiting.
- [ ] Make sure you understand the tools it integrates with well enough to review changes.

## 2. Say that you want to adopt it

- [ ] Open or comment on the adoption request so the community can see your intent. See the [official guide](https://www.jenkins.io/doc/developer/plugin-governance/adopt-a-plugin/).
- [ ] Introduce yourself briefly: who you are, why this plugin, and how much time you can give it.
- [ ] Wait for a maintainer or the Jenkins team to confirm before you start changing things.

## 3. Get access

- [ ] Ask for the repository and release permissions you need, following the [official guide](https://www.jenkins.io/doc/developer/plugin-governance/adopt-a-plugin/).
- [ ] Confirm you can push to the repository and that continuous integration runs on your changes.
- [ ] Check who else has access, and whether previous maintainers want to stay involved.

## 4. Bring the plugin up to date

- [ ] Build the plugin locally and run its tests. See the [official guide](https://www.jenkins.io/doc/developer/plugin-governance/adopt-a-plugin/).
- [ ] Update the parent POM and dependencies where it is safe to do so.
- [ ] Fix anything that blocks a release, such as failing tests or a broken build.

## 5. Make a first release

- [ ] Prepare release notes that say the plugin has a new maintainer. See the [official guide](https://www.jenkins.io/doc/developer/plugin-governance/adopt-a-plugin/).
- [ ] Publish a release so users can see the plugin is active again.
- [ ] Announce the adoption where the plugin's users will see it, such as its issue tracker.

## 6. Keep it healthy

- [ ] Triage new issues and review pull requests regularly. See the [official guide](https://www.jenkins.io/doc/developer/plugin-governance/adopt-a-plugin/).
- [ ] Keep dependencies and the Jenkins baseline reasonably current.
- [ ] If you can no longer maintain it, say so early so someone else can adopt it.

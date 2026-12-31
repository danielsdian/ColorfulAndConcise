# Governance

Colorful & Concise is a small, single-maintainer project. This document explains who decides what, how decisions are made, and how the project continues if the maintainer becomes unavailable.

## Roles and Responsibilities

| Role | Who | Responsibilities |
| :---- | :---- | :---- |
| **Maintainer** | [@danielsdian](https://github.com/danielsdian) (Daniel Sterzeck Dian) | Sets the direction and [roadmap](ROADMAP.md), reviews and merges every pull request (see [`CODEOWNERS`](.github/CODEOWNERS)), triages issues, handles security reports per [SECURITY.md](SECURITY.md), manages repository settings, secrets and integrations. |
| **Contributors** | Anyone who opens an issue, discussion or pull request | Follow the [Contributing Guidelines](CONTRIBUTING.md) and the [Code of Conduct](CODE_OF_CONDUCT.md); keep the automated checks green. |
| **AI coding assistants** | Claude Code, Copilot, Codex, Cursor, Gemini CLI | Work only under a human's direction and follow [`AGENTS.md`](AGENTS.md). Their changes go through the same pull request, CI and maintainer review as any human contribution; they never merge on their own. |
| **Review bots** | CodeRabbit, Copilot code review and other installed GitHub Apps | Comment on pull requests. CodeRabbit may request changes or approve; the maintainer decides and merges. |

## Access to Sensitive Resources

| Member | Access |
| :---- | :---- |
| [@danielsdian](https://github.com/danielsdian) | Repository owner and admin: settings and rulesets, Actions secrets (`CHANGELOG_APP_TOKEN`, `CODACY_PROJECT_TOKEN`), private vulnerability reports and security advisories, code scanning and Dependabot alerts, and the OpenSSF Best Practices entry. |

No other person or team has write or admin access. Automated accounts are limited to their own permissions: Dependabot opens pull requests, GitHub Actions uses the minimal `permissions` each job declares, and installed GitHub Apps (such as SonarQube Cloud, CodeRabbit, Gitar, PR Quorum and Socket Security) check or comment on pull requests with the permissions granted at installation. This list is updated in the same pull request that grants or removes access.

## Decision Making

- The maintainer makes final decisions (a "benevolent dictator" model), after discussion in the relevant issue, Discussion or pull request.
- Changes reach `main` only through squash-merged pull requests that pass the required checks of the `Protect main` ruleset (`Validate JSON & YAML`, `Dependency review`, the SonarQube Cloud quality gate and CodeQL code scanning) and have every review conversation resolved; force pushes and branch deletion are blocked. A copy of the ruleset is kept in [`.github/rulesets/main.json`](.github/rulesets/main.json).
- Larger changes (a new skin, a new formatter section, a new `mpv` profile) should start as an issue or Discussion so the approach can be agreed before the work is done.
- Disagreements are resolved by discussion on the merits; the Code of Conduct applies to every exchange.

## Becoming a Maintainer

Contributors who make sustained, high-quality contributions may be invited by the maintainer to become co-maintainers with write access. Before anyone is granted escalated permissions (write, maintain or admin access, access to secrets or to private vulnerability reports), the maintainer reviews their contribution history and conduct in the project and confirms that their GitHub account uses two-factor authentication. Access is granted with the lowest role that fits the work, recorded in [Access to Sensitive Resources](#access-to-sensitive-resources) in the same pull request, and removed when no longer needed. New maintainers are listed in the table above.

## Access Continuity

The project must be able to keep accepting changes, closing issues and publishing updates within a week if the maintainer is unable to continue:

- **Repository ownership:** the maintainer has designated a successor through GitHub's [account successor setting](https://docs.github.com/en/account-and-profile/setting-up-and-managing-your-personal-account-on-github/managing-access-to-your-personal-repositories/maintaining-ownership-continuity-of-your-personal-accounts-repositories), who can take over the repository if the maintainer can no longer manage it.
- **No unique secrets:** everything needed to work on the project is in this
  repository. Both secrets are replaceable: for `CHANGELOG_APP_TOKEN`, a new
  owner creates a new fine-grained token (see
  [`AGENTS.md`](AGENTS.md#3-automated-files-do-not-edit-manually)); for
  `CODACY_PROJECT_TOKEN`, a new API token in the Codacy repository settings.
  Each is stored under the same name.
- **Forkable by design:** the content is MIT-licensed and every update is served from `main`, so anyone can fork it and continue publishing with no loss of history.

## Changes to This Document

Changes to governance are made by pull request and approved by the maintainer.

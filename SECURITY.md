# Security Policy

## Supported Versions

This repository provides continuous updates directly on the `main` branch rather than traditional versioned releases. Security fixes and updates apply exclusively to the latest files on `main`.

| Branch / Version | Supported          |
| ---------------- | ------------------ |
| `main` (latest)  | :white_check_mark: |
| Older commits    | :x:                |

## Reporting a Vulnerability

Although this project primarily consists of JSON configurations, CSS themes, and mpv Lua scripts, any security concerns (such as unsafe Lua execution, CSS injection vectors, or malicious external references) are taken seriously.

Please **do not** report security vulnerabilities through public GitHub issues. Instead, report them privately using [GitHub Security Advisories](https://github.com/danielsdian/ColorfulAndConcise/security/advisories/new). The same contact is published in machine-readable form in [`.well-known/security.txt`](.well-known/security.txt) (RFC 9116).

### What to Expect

- **Acknowledgment:** You will receive an initial response within **72 hours** confirming receipt of your report.
- **Evaluation & Updates:** Reports are reviewed to verify reproducibility and impact, with status updates provided at least once a week until resolution.
- **Resolution:** If accepted, a fix is merged into `main` through a pull request (the branch is protected) and credited if desired. If declined, you will receive a clear explanation of why the behavior is expected or out of scope.
- **Disclosure and credit:** Once a fix is merged, the vulnerability is disclosed in a GitHub Security Advisory and in the affected component's changelog. Reporters are credited by name (or handle) in the advisory unless they ask to stay anonymous.

## Remediation Thresholds

These thresholds apply to findings from software composition analysis (Dependabot alerts and updates for GitHub Actions, Python tools and npm tools), static analysis (CodeQL code scanning of workflows, Python and JavaScript via `codeql.yml`) and license review:

| Severity | Remediation target |
| :---- | :---- |
| Critical or High | Fixed, or documented as not exploitable, within **14 days** |
| Medium | Within **60 days** |
| Low or informational | With the next routine update |

- **Before merge:** a pull request must not introduce a dependency or code with a known Medium-or-higher vulnerability or an open Medium-or-higher CodeQL finding. Such a change is fixed before merge or, if the finding does not affect the project, dismissed with a written justification.
- **Licenses:** new third-party code must use an OSI-approved license compatible with MIT and be recorded in [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) and [`REUSE.toml`](REUSE.toml); anything else is rejected.
- **Not affected (VEX):** when a reported dependency vulnerability does not affect the project (for example, a CI-only tool path that is never reached), the alert is dismissed as not exploitable with the reason, and the status is recorded as an [OpenVEX](https://openvex.dev) statement in [`.openvex.json`](.openvex.json) at the repository root and referenced in the security advisory.

## Secrets and Credentials

- **Storage:** secrets live only in GitHub Actions repository secrets, never in files, commit messages, issues or logs. Secret scanning with push protection blocks accidental commits.
- **Inventory:** the project has two secrets. `CHANGELOG_APP_TOKEN` is a
  fine-grained token limited to this repository with `contents: write` and
  `pull-requests: write`, used only by `update-changelogs.yml`.
  `CODACY_PROJECT_TOKEN` is the Codacy API token of this repository, with full
  access to it through the Codacy API v2; only `sonarqube.yml` uses it, to
  upload coverage. Workflows otherwise use the
  short-lived `GITHUB_TOKEN` with the minimal `permissions` each job declares.
- **Access:** only the maintainer (see [GOVERNANCE.md](GOVERNANCE.md#access-to-sensitive-resources)) can read or change secrets. Workflows triggered by pull requests from forks never receive secrets.
- **Rotation:** tokens are created with an expiry of at most one year and rotated before they expire, immediately when a leak is suspected, and whenever someone with access leaves the project. A suspected leak is handled as a security incident under this policy.

## Security Documentation

The project's threat model, trust boundaries, secure design and countered weaknesses are described in the [Security Assurance Case](ASSURANCE_CASE.md), which also records the latest security review.

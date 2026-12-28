# Security Assurance Case

This document argues why Colorful & Concise meets its security requirements. It covers the threat model, the trust boundaries, how secure design principles are applied, and which common weaknesses are countered and how. Vulnerability reporting is described in [SECURITY.md](SECURITY.md).

## What the Project Delivers

The project results are configuration files that users import into other software. Nothing here runs as a service or handles user accounts or secrets.

| Result | Consumed by | Executes code? |
| :---- | :---- | :---- |
| `Formatter/*.json` | AIOStreams custom formatter (template strings rendered by AIOStreams) | No; AIOStreams interprets the template language |
| `SEL/trash-guides-ptbr.json` | AIOStreams Stream Expression Language | No; expressions are evaluated by AIOStreams |
| `QuickFilters/*.json`, `Badges/*.json` | AIOStreams web app quick filters and version badges | No; names, patterns and colours |
| `Regex/preferred-ptbr.json` | AIOStreams preferred regex list | No; patterns are evaluated by AIOStreams |
| `Templates/colorful-concise-ptbr.json` | AIOStreams template import | No; settings, with optional links to this repository's SEL and regex lists |
| `CSS Skins/*.css` | AIOStreams / SELection web app (custom CSS) | No; plain CSS, with script-running CSS rejected by CI |
| `mpvconf/*/mpv.conf`, `input.conf` | `mpv` / `libmpv` | No; option and key-binding files |
| `mpvconf/*/scripts/*.lua` | `mpv` Lua scripting | Yes, inside `mpv`'s Lua sandbox, using only the `mp` API |
| `mpvconf/*/shaders/*.glsl` | `mpv` GPU renderer | Yes, on the GPU, as `mpv` user shaders |

Supporting tooling (`.github/scripts/`, GitHub Actions workflows) runs only in CI or on a contributor's machine and is not delivered to users.

## Security Requirements

1. **Integrity:** what users download must be exactly what the maintainer merged to `main`.
2. **No unexpected code execution:** importing a formatter, SEL or skin must not run scripts in the user's browser or AIOStreams instance; `mpv` scripts may only control playback settings.
3. **No data exfiltration:** no result may send user data to, or load resources from, third-party servers.
4. **Supply-chain safety:** CI and dependencies must not be a path to tamper with the results.
5. **Confidentiality of reports:** vulnerability reports stay private until fixed.

## Threat Model

| Threat actor | Goal | Main controls |
| :---- | :---- | :---- |
| Malicious contributor | Sneak in script-running CSS, tracking URLs or harmful Lua | Every PR is reviewed by the maintainer ([`CODEOWNERS`](.github/CODEOWNERS)); `validate.py` rejects `behavior`, proprietary font references and invalid syntax; `main` accepts only PRs with green required checks |
| Compromised dependency or GitHub Action | Inject code into CI to alter files or steal tokens | Actions pinned by full commit SHA; Python tools installed with `--require-hashes` and npm tools with `npm ci` from a lock file; Dependabot with a seven-day cooldown; `zizmor` audits the workflows; workflows default to read-only `permissions`; `persist-credentials: false` on checkout |
| Network attacker | Tamper with files in transit | All distribution is HTTPS-only from `github.com` and `raw.githubusercontent.com` |
| Account takeover | Push malicious changes as the maintainer | GitHub-enforced 2FA; secret scanning and push protection; `Protect main` ruleset blocks force pushes and deletion |
| Third-party shader or font origin | Ship altered upstream files | Origin and license of every bundled file recorded in [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md); license headers checked by `validate.py`; each shader pinned by SHA-256 in [`upstream.json`](.github/scripts/upstream.json), and newer versions arrive only as draft pull requests to review |

Out of scope: vulnerabilities in AIOStreams, `mpv`, browsers or GPU drivers themselves (report those upstream), and the security of the user's own AIOStreams instance.

## Trust Boundaries

1. **Contributor → repository:** untrusted input crosses into the project through pull requests. Review, CI validation and the branch ruleset guard this boundary.
2. **Repository → CI runner:** workflows run third-party actions and packages. SHA pinning, hash-locked installs and least-privilege tokens guard this boundary.
3. **Repository → user's software:** users import files over HTTPS into AIOStreams or `mpv`. The files are data for those programs; the CSS has no script-running constructs or external URLs, and the Lua script uses only `mpv`'s `mp` API with no file, network or shell access.

## Secure Design Principles Applied

- **Least privilege:** workflows default to read-only or no `permissions`; write access is granted only to the jobs that need it (Dependabot auto-merge, the code scanning uploads of CodeQL and Scorecard, and the OIDC sign-in of Scorecard and SonarQube Cloud, which stores no token), and `CHANGELOG_APP_TOKEN` is a fine-grained token limited to contents and pull requests.
- **Economy of mechanism:** the results are plain data files, with no compiler or packaging chain to attack. The only build steps join the CSS sources into the committed skins (`build_skins.py`) and copy the PT-BR formatter into the template (`sync_template.py`); CI fails when the outputs differ from their sources.
- **Fail-safe defaults:** `validate.py` treats a missing tool as an error in CI (`--strict`), so a check cannot silently skip.
- **Complete mediation:** every change, including automated changelog and Dependabot updates, goes through a pull request and the same required checks.
- **Open design:** everything is public and MIT-licensed; security does not depend on secrecy.
- **Separation of privilege:** contributors propose, CI validates, the maintainer merges.
- **Psychological acceptability:** the same checks run locally with one command (`python .github/scripts/validate.py` or **Ctrl+Shift+B**).

## Common Weaknesses Countered

| Weakness | Where it could appear | Countermeasure |
| :---- | :---- | :---- |
| CWE-79 / CSS injection (script-running CSS such as `behavior`, `expression()`) | CSS skins | `validate.py` rejects the word `behavior` anywhere in a skin; CSS parsed with `css-tree` |
| CWE-829 (inclusion of functionality from an untrusted control sphere) | External `@import` or `url()` in skins; unpinned actions | Fonts embedded as `data:` URLs; actions pinned by SHA |
| CWE-200 (exposure of information) via tracking resources | Skins loading remote images or fonts | No external resource loads in skins; reviewed in every PR |
| CWE-78 (command injection) | Lua scripts, workflow `run:` steps | Lua uses only the `mp` API with no `os`/`io` calls; workflows do not interpolate untrusted event data into shell commands; CodeQL (`codeql.yml`) analyzes workflows, Python and JavaScript on every pull request |
| CWE-798 / CWE-312 (hard-coded or exposed credentials) | Any file | No credentials in the repository; secret scanning with push protection |
| CWE-1104 (unmaintained third-party components) | Actions, Python and npm tools, shaders | Dependabot daily updates; `update-upstream.yml` checks the shaders' upstreams weekly |
| CWE-20 (improper input validation) | Regex in formatter and SEL expressions | Malformed regex or JSON is rejected by CI; `recheck` rejects catastrophic backtracking; patterns are tested against sample release names before merge |

## Security Review

| Date | Scope | Reviewer | Result |
| :---- | :---- | :---- | :---- |
| 2026-12-12 | Whole repository: results listed above, workflows, CI scripts, repository settings, against the requirements and trust boundaries in this document | Maintainer (with AI-assisted analysis) | No open issues. Follow-ups: extend CodeQL default setup to Python for `.github/scripts/` (done since, in `codeql.yml`) |

This review is repeated at least once a year and whenever a new kind of result (for example, a new script type) is added.

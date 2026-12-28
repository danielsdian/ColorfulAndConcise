# Contributing to Colorful & Concise

Thank you for your interest in contributing to **Colorful & Concise**! Contributions involving AIOStreams formatters, PT-BR release group rankings, CSS skins, and `mpv` configurations are always welcome.

## Repository Structure

Before making changes, please keep edits aligned with the project's existing layout:

- **Formatters (`Formatter/`):** `Sterzeck_formatter.json`, `Sterzeck_formatter_ptbr.json` and the emoji-free `Sterzeck_formatter_mono.json`
- **TRaSH Guides PT-BR (`SEL/`):** `trash-guides-ptbr.json`
- **Quick Filters (`QuickFilters/`):** web app quick filter packs: `quick-filters-ptbr.json`, built on the SEL tiers, and the English `quick-filters-en.json`
- **Regex (`Regex/`):** `preferred-ptbr.json`, a preferred regex list for PT-BR dual audio and dubs
- **CSS Skins (`CSS Skins/`):** every top-level `.css` file is a skin (one per service, listed in the README), built from `CSS Skins/src/` (base, shared blocks and themes) with `python .github/scripts/build_skins.py` (edit the sources, then commit both), plus font licenses
- **mpv Configurations (`mpvconf/`):** Hardware-specific `mpv.conf`, `input.conf`, Lua scripts, and GLSL shaders
- **Badges (`Badges/`):** the core and PT-BR badge packs for the AIOStreams web app
- **Templates (`Templates/`):** `colorful-concise-ptbr.json`, which embeds the PT-BR formatter (update it with `python .github/scripts/sync_template.py`)
- **Documentation (`docs/`):** features, recommended profiles, mpv and development notes, linked from the short README
- **Screenshots (`Screenshots/`):** images and silent videos of each item; refresh them when its look changes

## How to Contribute

1. **Fork the repository** and create a new branch from `main` (e.g., `fix/ptbr-release-regex` or `feat/netflix-css-mobile`).
2. **Follow the formatting and testing guidelines** for the component you are updating:
   - **JSON Files:** Keep valid JSON syntax with 2-space indentation and UTF-8 encoding. Test regex expressions against varied release titles (4K Remux, WEB-DL, HDR/Dolby Vision, dual-audio, and PT-BR release groups) to prevent false positives or truncation issues.
   - **CSS Skins:** Test visual changes in AIOStreams / SELection across desktop and mobile viewports, verifying compatibility with `top-tabs` navigation and the skin's recommended palette (see the README compatibility guide).
   - **mpv Configurations & Scripts:** Specify the target GPU/display environment and confirm that Lua scripts and GLSL shader paths load without console errors.
3. **Validate locally:** in VS Code press **Ctrl+Shift+B** (task "Validate repository"), or run `pwsh -File .\.github\scripts\validate-all.ps1`. CI runs the same `validate.py` checks.
4. **Do not edit changelog files manually:** Files matching `*_changelog.md` (created automatically for every `.json` file in the item folders and every `.css` skin in `CSS Skins/`) are updated automatically by the `update-changelogs.yml` GitHub Actions workflow on push to `main`.
5. **Open a Pull Request** targeting `main` with a clear summary of your changes and before/after screenshots whenever visual output is affected. Use a [Conventional Commits](https://www.conventionalcommits.org/) title (`fix: …`, `feat: …`): with squash merge it becomes the changelog entry for formatter, SEL, quick filter and skin changes.

## Developer Certificate of Origin (DCO)

Every commit must be signed off to certify the [Developer Certificate of Origin 1.1](https://developercertificate.org/): that you wrote the change or otherwise have the right to submit it under the project's license. Sign off by committing with `git commit -s`, which adds a trailer like:

```text
Signed-off-by: Your Name <you@example.com>
```

CI rejects pull requests with unsigned commits (`python .github/scripts/validate.py dco` runs the same check locally). To fix existing commits on your branch, run `git rebase --signoff origin/main` and force-push the branch. Commits made in the GitHub web interface, Dependabot pull requests and the automated changelog pull request are signed off automatically.

## Testing Policy

Every change must keep the automated checks green, and new functionality must come with automated checks that cover it:

- **New validation rules or scripts:** when you add or change behaviour in `.github/scripts/validate.py` or `.github/scripts/update_changelogs.py`, add or update a pytest test in `.github/scripts/tests/` in the same pull request.
- **New kinds of files:** a new skin, formatter field, SEL tier or `mpv` profile must be covered by the matching `validate.py` check (extend the check if it does not reach the new file yet).
- **Bug fixes:** when a bug could have been caught automatically, add a test or validation rule that fails without the fix.

Run the whole suite with `python .github/scripts/validate.py` (or the VS Code task described above); `python .github/scripts/validate.py tests` runs only the pytest suite. CI runs the same checks on every pull request and blocks the merge if any of them fails.

## Code Review

Every pull request is reviewed by the maintainer before merge (see [`CODEOWNERS`](.github/CODEOWNERS) and [GOVERNANCE.md](GOVERNANCE.md)). A change is acceptable when:

- **CI is green:** the required checks (`Validate JSON & YAML`, `Dependency review`, the SonarQube Cloud quality gate and CodeQL code scanning) pass on a branch that is up to date with `main`, and every review conversation, bots' included, is resolved.
- **It is correct:** formatter and SEL regex were tested against varied release names; skins were checked in AIOStreams / SELection on desktop and mobile; `mpv` changes load without console errors on the stated hardware.
- **It is safe:** no script-running CSS, no external resource loads, no new third-party code without its license and origin in [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md), an annotation in [`REUSE.toml`](REUSE.toml) and its license text in `LICENSES/`, and nothing that weakens the points in the [Security Assurance Case](ASSURANCE_CASE.md).
- **It is complete:** tests follow the Testing Policy above, documentation (README, `docs/`, `AGENTS.md`) matches the change, the PR template checklist is filled in, and visual changes include before/after screenshots.
- **It is focused:** one topic per pull request, with a Conventional Commits title.

Reviewers comment on the pull request; the author addresses each comment or explains why not. The maintainer merges with squash merge once the points above hold.

## Static Analysis and Security Checks

- **CI checks (`validate.yml`):** CSS syntax via `css-tree`, Lua syntax via `luac`, JSON and YAML parsing, Markdown linting with `markdownlint-cli2`, ReDoS analysis of the regexes with `recheck`, a workflow and Dependabot audit with `zizmor`, and project-specific rules (for example, rejecting script-running CSS such as `behavior`).
- **Upstream engine (same workflow, not a required check):** renders the formatters and tries every SEL expression on AIOStreams' own engine, from its latest `main`.
- **CodeQL (`codeql.yml`):** code scanning analyzes the workflows, the Python scripts and the JavaScript helpers in `.github/scripts/` on every pull request and push to `main` (no path filter) and weekly; findings appear under the repository's Security tab and must be fixed or triaged before merge. The ruleset blocks the merge on errors and on security alerts of medium severity or higher.
- **SonarQube Cloud (`sonarqube.yml`):** analyzes the code, with the script tests' coverage, on every pull request and push to `main`. Its quality gate (`SonarCloud Code Analysis`) is a required check. The workflow skips pull requests from forks.
- **Review bots:** CodeRabbit (configured in `.coderabbit.yaml`), Copilot code review and other installed apps comment on pull requests. CodeRabbit runs in strict mode: it requests changes while findings or failed pre-merge checks remain and approves once they are resolved, which does not merge the pull request. Every bot conversation must be resolved before the merge.
- **Dependency review (`dependency-review.yml`):** every pull request that adds or updates a GitHub Action, Python tool or npm tool with a known vulnerability of moderate severity or higher fails this check and cannot be merged.
- **OpenSSF Scorecard and Dependabot:** `scorecard.yml` scores the repository's supply-chain practices weekly, and Dependabot keeps pinned actions and hash-locked Python and npm tools up to date.

## Dependencies

The shipped files (formatters, SEL, skins, `mpv` profiles) have no package dependencies; they run inside AIOStreams and `mpv`. Dependencies exist only for tooling and bundled third-party files:

- **Selection:** prefer the standard tool for the job (official GitHub Actions, PyPI packages already common in the ecosystem) and add nothing that the checks do not need. New third-party code needs an OSI-approved license.
- **Obtaining:** GitHub Actions are pinned by full commit SHA in `.github/workflows/`; Python tools (PyYAML, pytest) are declared in `.github/scripts/requirements.in` and installed from the hash-locked `.github/scripts/requirements.txt` with `pip install --require-hashes` (the coverage tool that only `sonarqube.yml` needs is in `requirements-coverage.in`, locked the same way); `css-tree`, `esbuild`, `pnpm` and `recheck` are declared in `tools/npm/package.json` and installed from `package-lock.json` with `npm ci --ignore-scripts`; `markdownlint-cli2` comes with its pinned GitHub Action. The upstream engine check also installs AIOStreams' dependencies from its own lock file, without package scripts.
- **Tracking:** Dependabot (`.github/dependabot.yml`) proposes updates daily for actions, Python tools and npm tools, with a seven-day cooldown, and Dependabot security updates are enabled. Bundled shaders and the embedded Inter font record their upstream source and license in [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md). The shaders are also pinned by revision and SHA-256 in [`.github/scripts/upstream.json`](.github/scripts/upstream.json) (checked by `validate.py upstream`, so do not edit them here): once a week `update-upstream.yml` opens a draft pull request when upstream has newer files, and an issue when Inter or the PT-BR release group source changes.

## Reporting Bugs or Suggesting Improvements

- **Bugs & Visual Glitches:** Open an issue using the [Bug Report](https://github.com/danielsdian/ColorfulAndConcise/issues/new?template=bug_report.yml) template with sample release names, error logs, or screenshots.
- **New Features & PT-BR Release Groups:** Submit suggestions via the [Feature or Release Group Request](https://github.com/danielsdian/ColorfulAndConcise/issues/new?template=feature_request.yml) template, including examples of the release naming pattern when proposing new groups.

## Code of Conduct

Please note that this project follows our [Code of Conduct](CODE_OF_CONDUCT.md). By participating, you are expected to uphold a respectful and constructive environment.

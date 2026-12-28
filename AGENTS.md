# Repository Guidelines for AI Agents

This file defines architecture rules, conventions, and guardrails for AI coding assistants working in `danielsdian/ColorfulAndConcise`.

## 1. Scope & Retired Components

- **Active Modules:**
  - `Formatter/Sterzeck_formatter.json` & `Formatter/Sterzeck_formatter_ptbr.json` (AIOStreams custom stream formatters)
  - `Formatter/Sterzeck_formatter_mono.json` (emoji-free English variant, outside EN/PT-BR parity)
  - `Templates/colorful-concise-ptbr.json` (PT-BR AIOStreams template; embeds the PT-BR formatter)
  - `Badges/colorful-concise-*.json` (AIOStreams web app badge packs; see [`Badges/AGENTS.md`](Badges/AGENTS.md))
  - `SEL/trash-guides-ptbr.json` (PT-BR release group Ranked Stream Expressions)
  - `Regex/preferred-ptbr.json` (AIOStreams preferred regex list for PT-BR dual audio and dubs)
  - `QuickFilters/quick-filters-ptbr.json` (AIOStreams web app quick filter pack; its tier filters match the SEL expression names)
  - `QuickFilters/quick-filters-en.json` (English quick filter pack, without SEL tiers)
  - `CSS Skins/netflix.css` (Dark Crimson theme for AIOStreams / SELection)
  - `CSS Skins/apple-tv.css` (charcoal and white theme inspired by Apple TV)
  - `CSS Skins/prime-video.css` (theme inspired by Prime Video)
  - `CSS Skins/disney-plus.css` (theme inspired by Disney+)
  - `CSS Skins/hbo-max.css` (theme inspired by HBO Max)
  - `CSS Skins/globoplay.css` (theme inspired by Globoplay)
  - `CSS Skins/paramount-plus.css` (theme inspired by Paramount+)
  - `CSS Skins/src/` (shared base, blocks several skins include, and one theme per skin; `.github/scripts/build_skins.py` writes the top-level skins, so edit the sources, not the outputs)
  - **Rule:** every top-level `.css` file in `CSS Skins/` is an active skin. `.github/scripts/validate.py` (used by CI and local runs) and `update-changelogs.yml` discover skins by this rule — there is no per-skin list to update in scripts or workflows.
  - `mpvconf/alienware/` & `mpvconf/lenovo/` (`mpv` / `libmpv` profiles, GLSL shaders, and Lua scripts)
  - `Screenshots/` (images and silent videos of each item; see [`Screenshots/AGENTS.md`](Screenshots/AGENTS.md))
- **Planned Expansion:** more CSS skins emulating other streaming services, each faithful to its real UI. Follow the same rules as the existing skins (see [`CSS Skins/AGENTS.md`](CSS%20Skins/AGENTS.md)).
- **Retired Components (DO NOT RE-ADD):**
  - Legacy third-party app integrations and `Sterzeck_badge.json` have been permanently removed from this repository. Never mention them in code, documentation, issue templates, or commit messages. The packs in `Badges/` are new ones for the AIOStreams web app only, not a return of them.

## 2. Upstream Documentation (AIOStreams & mpv)

- Do not guess syntax, selectors, option names or web-app behavior. When this file, the domain `AGENTS.md` and the code around your change do not settle it, check the official docs: fetch only the page you need and search it for the section, because some pages cost tens of thousands of tokens.
- AIOStreams: <https://aiostreams.org/> (`reference/custom-formatter/`, `reference/web-app-css/`, `reference/stream-expressions/`, `reference/version-badges/`).
- mpv manual: <https://mpv.io/manual/stable/> (very large; search for `#options`, `#lua-scripting` or `#glsl-user-shaders`). Profile examples: <https://deepwiki.com/dyphire/mpv-config/2.1-mpv-configuration-(mpv.conf)>.
- The bundled GLSL shaders are third-party (CfL Prediction & ArtCNN by João Chrisóstomo, FSRCNNX by igv, SGSR by Qualcomm/agyild, SSimDownscaler). Preserve their license headers.

## 3. Automated Files (Do Not Edit Manually)

- Never modify `*_changelog.md` files. `.github/workflows/update-changelogs.yml` generates them from source changes on `main` and opens a pull request with them (it needs the repository secret `CHANGELOG_APP_TOKEN`, with `contents: write` and `pull-requests: write`). Every file matching `SOURCE_PATTERNS` in `.github/scripts/update_changelogs.py` (the JSON files of each item folder and the CSS skins) has one; a new file's changelog is created from its history, starting at `## 1.0.0`. Version numbers follow AIOStreams Community, not semantic versioning: a published item takes the number Community gave the change (read from its public API), and any other file keeps the number at the top of its changelog (a `[vX.Y.Z]` tag in a commit subject moves it, for an item first shared with another number). `metadata.version` in the template is separate: the app uses it to offer updates, so keep bumping it. Never use `[skip ci]`. To recover missed entries or preview a run, see [`.github/instructions/changelogs.instructions.md`](.github/instructions/changelogs.instructions.md).

## 4. Domain Routing & Validation

Claude Code, Codex and Cursor read these `AGENTS.md` files natively (Codex loads a subfolder's file on its own only when started there); Gemini CLI is pointed at them by `.gemini/settings.json`, and Copilot by `.github/copilot-instructions.md`. Keep rules here rather than in tool-specific files. Read only the domain `AGENTS.md` for the area you are editing — do not load every domain for a single task. Copilot also injects the matching `.github/instructions/*.instructions.md` file by its `applyTo` frontmatter; other tools read it when the table points there.

| Area | Domain rules | Instruction file |
| :---- | :---- | :---- |
| `Badges/` | [`Badges/AGENTS.md`](Badges/AGENTS.md) | — |
| `Formatter/` | [`Formatter/AGENTS.md`](Formatter/AGENTS.md) | `.github/instructions/formatters.instructions.md` |
| `SEL/` | [`SEL/AGENTS.md`](SEL/AGENTS.md) | `.github/instructions/sel.instructions.md` |
| `Regex/` | [`Regex/AGENTS.md`](Regex/AGENTS.md) | `.github/instructions/regex.instructions.md` |
| `QuickFilters/` | [`QuickFilters/AGENTS.md`](QuickFilters/AGENTS.md) | `.github/instructions/quickfilters.instructions.md` |
| `CSS Skins/` | [`CSS Skins/AGENTS.md`](CSS%20Skins/AGENTS.md) | `.github/instructions/css-skins.instructions.md` |
| `mpvconf/` | [`mpvconf/AGENTS.md`](mpvconf/AGENTS.md) | `.github/instructions/mpvconf.instructions.md` (GLSL: `mpvshaders.instructions.md`) |
| `Screenshots/` | [`Screenshots/AGENTS.md`](Screenshots/AGENTS.md) | — |
| `*_changelog.md` | — (auto-generated, never edit) | `.github/instructions/changelogs.instructions.md` |
| `.github/workflows/*.yml` | — | `.github/instructions/workflows.instructions.md` |
| `.vscode/**/*`, `.mcp.json` | — | `.github/instructions/vscode.instructions.md` |

Validate locally before committing with `python .github/scripts/validate.py --quiet` (Windows: `pwsh -File .\.github\scripts\validate-all.ps1`, a thin wrapper around it). With no check names it runs every offline check, exactly like CI on push/PR; `--quiet` prints only errors, skipped checks and the summary. Run a subset with `python .github/scripts/validate.py formatters sel`, check external URLs (the weekly CI job) with `python .github/scripts/validate.py external-links`, render both formatters with upstream AIOStreams' own engine with `python .github/scripts/validate.py render` (network; checks `.github/scripts/formatter-cases.json`), and list the checks with `--list`. CI runs this same script, so do not add checks to `validate.yml` or to PowerShell — add them to `validate.py`.

- Optional tools: Lua 5.4 (`luac`), Node.js/npm (CSS syntax, ReDoS and engine checks; versions locked in `tools/npm/package-lock.json`, installed to the temp folder on first run), PyYAML, pytest, reuse and zizmor (`pip install --require-hashes -r .github/scripts/requirements.txt`). That file is a hash-locked output: change versions in `.github/scripts/requirements.in` and regenerate it with the `uv pip compile` command in its header. Locally a missing tool only skips its check with a warning; CI installs all of them and treats a missing tool as an error.

A pull request that changes how a shipped item looks also refreshes its folder in `Screenshots/`.

## 5. Tools for AI Agents

- **Large files (keep them out of context):** `CSS Skins/netflix.css` and its source `CSS Skins/src/themes/netflix.css` end in a ~48 KB Base64 line (section 12). Search it with `rg -M 200` (or pipe `grep` through `cut -c1-200`) and read it by line range, stopping before section 12. The ArtCNN and FSRCNNX shaders in `mpvconf/alienware/shaders/` are third-party weights: `.rgignore` hides them from `rg` searches and `.claude/settings.json` blocks reading them.
- **Command-line tools:** `git`, Python 3 with PyYAML, pytest and reuse (`pip install -r .github/scripts/requirements.txt`, or the VS Code task **Install validation tools**), Node.js/npm (CSS syntax and `npx -y markdownlint-cli2 "**/*.md"`), and Lua 5.4 (`luac`). Nothing else needs installing.
- **Commands an agent may run freely:** `python .github/scripts/validate.py [--quiet] [checks]`, `python .github/scripts/update_changelogs.py --dry-run` (never without `--dry-run`: the workflow owns changelogs) and `npx -y markdownlint-cli2 "**/*.md"`.
- **Per-tool configuration:** `.claude/settings.json` (permissions and the `/review-security` command in `.claude/commands/`; personal overrides in the gitignored `.claude/settings.local.json`), `.mcp.json` (Playwright on Edge for live CSS skin checks; no other MCP server is needed), `.gemini/settings.json`, and, for VS Code terminal auto-approval, the user-settings snippet in `.github/instructions/vscode.instructions.md`.

## 6. Formatting & CI Checks

- Respect `.editorconfig` and `.gitattributes`: always use **UTF-8**, **`LF` (`\n`)** line endings, 2-space indentation (4 spaces for `.lua`), and trailing newline.
- Markdown files (`.md`) must follow `markdownlint` conventions (fenced code blocks with language tags, `< >` around bare URLs, blank lines around lists and headings). CI lints them with the rules in `.markdownlint-cli2.jsonc`.
- All changes must pass `.github/workflows/validate.yml` (`Validate JSON & YAML`), which runs every `validate.py` check (`validate.py --list` names them). The `Protect main` ruleset (copy in `.github/rulesets/main.json`) also requires `Dependency review`, the SonarQube Cloud quality gate and CodeQL code scanning. Add or update a test in `.github/scripts/tests/` whenever you change a script. Pull requests also run `validate.py dco`: every commit must carry a DCO `Signed-off-by:` trailer, so AI agents always commit with `git commit -s`.

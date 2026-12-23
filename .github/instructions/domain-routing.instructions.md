---
applyTo: "**"
---

# Domain Routing Guide

Use these guidelines to load only the domain rules relevant to the current task — never engage every domain for a single change.

## 1. File-Level Context (Current Architecture)

- The `.github/instructions/*.instructions.md` files with `applyTo` ensure only relevant domain rules are loaded.
- Example: Editing `CSS Skins/netflix.css` loads only `css-skins.instructions.md` plus the CSS domain rules.
- This minimizes token usage for free-tier models with small context windows.

## 2. Domain-Specific Routing

Read the domain `AGENTS.md` for the area you are editing:

| Domain | Files | Domain rules |
| ------ | ----- | ------------ |
| **Formatters** | `Formatter/**/*.json` | Read [`Formatter/AGENTS.md`](../../Formatter/AGENTS.md) |
| **SEL** | `SEL/**/*.json` | Read [`SEL/AGENTS.md`](../../SEL/AGENTS.md) |
| **Regex** | `Regex/**/*.json` | Read [`Regex/AGENTS.md`](../../Regex/AGENTS.md) |
| **Quick Filters** | `QuickFilters/**/*.json` | Read [`QuickFilters/AGENTS.md`](../../QuickFilters/AGENTS.md) |
| **CSS Skins** | `CSS Skins/**/*.css` | Read [`CSS Skins/AGENTS.md`](../../CSS%20Skins/AGENTS.md) |
| **mpvconf** | `mpvconf/**` | Read [`mpvconf/AGENTS.md`](../../mpvconf/AGENTS.md) |
| **Workflows** | `.github/workflows/*.yml` | Read `.github/instructions/workflows.instructions.md` |
| **VS Code Setup** | `.vscode/**`, `.mcp.json` | Read `.github/instructions/vscode.instructions.md` |

## 3. Best Practices for Free-Tier Models

- **Never open entire large files** — use `grep`/`view_range` for bounded sections.
- **Skip base64 `@font-face`** in `netflix.css` (~48 KB alone, in section 12 at the end of the file).
- **Run validation locally** via scripts instead of reading workflow YAML.
- **Prefer Ask/Edit mode** when tool calling is unreliable.
- **Pin tool-capable free models** (BYOK Google AI Studio / Groq) for autonomous tasks.

## 4. Validation Scripts

`.github/scripts/validate.py` is the single validation entry point, shared by CI and local runs. Pick the checks for the domain you touched:

- `formatters` — EN vs PT-BR parity (keys, sections, `{stream.*}`/`{service.*}` tokens) and the Community size budget (file under 16 KiB, template up to 15000 characters); `json` covers syntax, duplicate keys and 2-space layout.
- `sel` — 10000/5000/1000 group tier hierarchy, track tiers (`audioTrack()`/`subtitleTrack()`, score 1–5000, after the group tiers), unique names and duplicate groups (warns on short Tier 1 groups).
- `css` — css-tree syntax, no proprietary Netflix Sans or `NetflixSans-Icon` in any skin, `netflix.css` size limit and single `@font-face`.
- `mpv` — Lua 5.4 syntax and GLSL `HOOK`/`BIND`/`DESC` and license headers.
- `tests` — pytest suite in `.github/scripts/tests/` for `validate.py` and `update_changelogs.py`, plus `node --test` files (`*.test.js`) for the `css-syntax.js` and `formatter-render.mjs` helpers; add or update a test whenever you change any of these scripts.
- `coverage` — runs the same tests under coverage and writes `coverage/coverage.xml` and `coverage/lcov.info` for SonarQube Cloud (`.github/workflows/sonarqube.yml`); runs only when named and needs `.github/scripts/requirements-coverage.txt`.
- `hygiene`, `yaml`, `links` — repository-wide; `external-links` (network) runs only when named, weekly in CI.
- `render` (network) — renders both formatters with upstream AIOStreams' engine against `.github/scripts/formatter-cases.json`; runs only when named, in its own CI job.

Run `python .github/scripts/validate.py <checks>` (no arguments = every offline check, same as CI on push/PR). On Windows, `pwsh -File .\.github\scripts\validate-all.ps1` forwards to it.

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
| **CSS Skins** | `CSS Skins/**/*.css` | Read [`CSS Skins/AGENTS.md`](../../CSS%20Skins/AGENTS.md) |
| **mpvconf** | `mpvconf/**` | Read [`mpvconf/AGENTS.md`](../../mpvconf/AGENTS.md) |
| **Workflows** | `.github/workflows/*.yml` | Read `.github/instructions/workflows.instructions.md` |
| **VS Code Setup** | `.vscode/**`, `.mcp.json` | Read `.github/instructions/vscode.instructions.md` |

## 3. Best Practices for Free-Tier Models

- **Never open entire large files** — use `grep`/`view_range` for bounded sections.
- **Skip base64 `@font-face`** in `netflix.css` (196 KB alone).
- **Run validation locally** via scripts instead of reading workflow YAML.
- **Prefer Ask/Edit mode** when tool calling is unreliable.
- **Pin tool-capable free models** (BYOK Google AI Studio / Groq) for autonomous tasks.

## 4. Validation Scripts

`.github/scripts/validate.py` is the single validation entry point, shared by CI and local runs. Pick the checks for the domain you touched:

- `formatters` — EN vs PT-BR parity (keys, sections, `{stream.*}`/`{service.*}` tokens); `json` covers syntax, duplicate keys and 2-space layout.
- `sel` — 10000/5000/1000 tier hierarchy and duplicate groups (warns on short Tier 1 groups).
- `css` — css-tree syntax, `netflix.css` size limit, single `@font-face`, no `NetflixSans-Icon`.
- `mpv` — Lua 5.4 syntax and GLSL `HOOK`/`BIND`/`DESC` and license headers.
- `hygiene`, `yaml`, `links` — repository-wide.

Run `python .github/scripts/validate.py <checks>` (no arguments = everything; `--offline` skips external URLs). On Windows, `pwsh -File .\.github\scripts\validate-all.ps1` forwards to it.

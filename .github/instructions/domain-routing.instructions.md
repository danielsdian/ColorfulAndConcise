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
- **Skip base64 `@font-face`** in `netflix.css` (~48 KB alone).
- **Run validation locally** via scripts instead of reading workflow YAML.
- **Prefer Ask/Edit mode** when tool calling is unreliable.
- **Pin tool-capable free models** (BYOK Google AI Studio / Groq) for autonomous tasks.

## 4. Validation Scripts

Scripts live in `.github/scripts/` and validate domain-specific rules:

- `validate-formatters.ps1` — Validates JSON structure and expression syntax.
- `validate-sel.ps1` — Validates 3-tier scoring hierarchy and regex patterns.
- `validate-css.ps1` — Validates Netflix size limits and font-face rules.
- `validate-mpv.ps1` — Validates Lua 5.4 compilation and shader hooks.

Run them with `pwsh -File .\.github\scripts\validate-all.ps1` (or the per-domain script).

---
applyTo: "*.md"
---

# Domain Routing Guide for OpenRouter Free

When working with `openrouter/free` models, use these guidelines to engage expert agents selectively:

## 1. File-Level Context (Current Architecture)
- The `.github/instructions/*.instructions.md` files with `applyTo` ensure only relevant domain rules are loaded
- Example: Editing `CSS Skins/netflix.css` loads only `css-skins.instructions.md` + `css-skins` rules
- This minimizes token usage for `openrouter/free` (small context windows)

## 2. Domain-Specific Agent Routing
When requesting work, specify which domain to engage:

| Domain | Files | Recommended Agent | How to Engage |
|--------|-------|-------------------|---------------|
| **Formatters** | `Formatter/**/*.json`, `Formatter/AGENTS.md` | Formatter Expert | Request "formatter-agent" task |
| **SEL** | `SEL/**/*.json`, `SEL/AGENTS.md` | SEL Expert | Request "sel-agent" task |
| **CSS Skins** | `CSS Skins/**/*.css`, `CSS Skins/AGENTS.md` | CSS Expert | Request "css-agent" task |
| **mpvconf** | `mpvconf/**`, `mpvconf/AGENTS.md` | mpv Expert | Request "mpv-agent" task |
| **Workflows** | `.github/workflows/*.yml` | Workflow Expert | Request "workflow-agent" task |
| **VS Code Setup** | `.vscode/**`, `.mcp.json` | VS Code Expert | Request "vscode-agent" task |

## 3. Best Practices for `openrouter/free`
- **Never open entire large files** - use `grep`/`view_range` for bounded sections
- **Skip base64 `@font-face`** in `netflix.css` (196 KB alone)
- **Run validation locally** via scripts instead of reading workflow YAML
- **Prefer Ask/Edit mode** when tool calling is unreliable
- **Pin tool-capable free models** (BYOK Google AI Studio / Groq) for autonomous tasks

## 3. Validation Scripts (Add to .github/scripts)
Create these scripts to validate domain-specific rules:

- `validate-formatters.ps1` - Validates JSON structure and expression syntax
- `validate-sel.ps1` - Validates 3-tier scoring hierarchy and regex patterns
- `validate-css.ps1` - Validates Netflix size limits and font-face rules
- `validate-mpv.ps1` - Validates Lua 5.4 compilation and shader hooks

Place in `.github/scripts/` and call via `npx ts-node` or `python`.
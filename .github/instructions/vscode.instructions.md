---
applyTo: ".vscode/**/*,.mcp.json"
---

Follow [`AGENTS.md`](../../AGENTS.md) for VS Code setup with OpenRouter Free auto-router and Playwright/Edge test prerequisites. Key points:

- Model: `openrouter/free` via custom endpoint `https://openrouter.ai/api/v1` (key in `OPENROUTER_API_KEY` or VS Code secret storage, never committed; `.env` files are gitignored)
- `toolCalling: true` required in `chatLanguageModels.json` for Agent mode
- Free-model fallback: use Ask/Edit with `openrouter/free` or pin a tool-capable free model (BYOK Google AI Studio / Groq)
- Playwright MCP is configured in the root `.mcp.json`, which both Claude Code and VS Code read: `cmd /c npx -y @playwright/mcp@latest --browser msedge --user-data-dir ${USERPROFILE}\.playwright-mcp-profile`. Use real environment variables such as `${USERPROFILE}` (not VS Code variables such as `${userHome}`) and keep `@latest`: the maintainer always runs the newest release (Dependabot cannot update `.mcp.json`)
- Edge path: `%ProgramFiles(x86)%\Microsoft\Edge\Application\msedge.exe`
- Recommended extensions (`.vscode/extensions.json`): EditorConfig, markdownlint, YAML (schemas for workflows, Dependabot and issue forms), Lua (5.4 + `mp` global), Python (Test Explorer), GitHub Actions, GitHub Pull Requests, Claude Code, Playwright, Edge DevTools, Error Lens and GitLens
- `.vscode/tasks.json`: run **Install validation tools** once, then **Ctrl+Shift+B** runs `validate.py` (every offline check, the same as CI on push/PR; external links only via `validate.py external-links`); other tasks run single checks, the script tests and a changelog preview. Keep format-on-save off for CSS and YAML in `.vscode/settings.json`; the Python extension's Test Explorer runs `.github/scripts/tests`, and the reference/screenshot folders are excluded from search and file watching
- Screenshots only under `%TEMP%`, never in workspace
- Copilot terminal auto-approval belongs in **user** settings: current Copilot sessions do not read it from the workspace. To let Agent mode run the repository's checks without prompts, add this to your user `settings.json`:

  ```json
  "chat.tools.terminal.autoApprove": {
    "/^python3? \\.github/scripts/validate\\.py( [a-z -]+)?$/": true,
    "/^python3? \\.github/scripts/update_changelogs\\.py --dry-run$/": true,
    "/^npx -y markdownlint-cli2 /": true
  }
  ```

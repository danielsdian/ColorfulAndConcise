---
applyTo: ".vscode/**/*,.mcp.json"
---

Follow [`AGENTS.md`](../../AGENTS.md) for VS Code setup with OpenRouter Free auto-router and Playwright/Edge test prerequisites. Key points:

- Model: `openrouter/free` via custom endpoint `https://openrouter.ai/api/v1` (key in `OPENROUTER_API_KEY` or VS Code secret storage, never committed; `.env` files are gitignored)
- `toolCalling: true` required in `chatLanguageModels.json` for Agent mode
- Free-model fallback: use Ask/Edit with `openrouter/free` or pin a tool-capable free model (BYOK Google AI Studio / Groq)
- Playwright MCP is configured in the root `.mcp.json`, which both Claude Code and VS Code read: `cmd /c npx -y @playwright/mcp@<pinned version> --browser msedge --user-data-dir ${USERPROFILE}\.playwright-mcp-profile`. Use real environment variables such as `${USERPROFILE}` (not VS Code variables such as `${userHome}`) and keep the version pinned instead of `@latest`
- Edge path: `%ProgramFiles(x86)%\Microsoft\Edge\Application\msedge.exe`
- Required extensions: EditorConfig, markdownlint, YAML, Lua (5.4 + `mp` global), Playwright
- `.vscode/tasks.json`: **Ctrl+Shift+B** runs `validate.py` (every offline check, the same as CI on push/PR; external links only via `validate.py external-links`); keep format-on-save off for CSS and YAML in `.vscode/settings.json`
- Screenshots only under `%TEMP%`, never in workspace

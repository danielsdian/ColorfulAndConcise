---
applyTo: ".vscode/**/*,.mcp.json"
---

Follow [`AGENTS.md`](../../AGENTS.md) §5 for VS Code setup with OpenRouter Free auto-router and Playwright/Edge test prerequisites. Key points:
- Model: `openrouter/free` via custom endpoint `https://openrouter.ai/api/v1` (key in `OPENROUTER_API_KEY` or VS Code secret storage, never committed)
- `toolCalling: true` required in `chatLanguageModels.json` for Agent mode
- Free-model fallback: use Ask/Edit with `openrouter/free` or pin a tool-capable free model (BYOK Google AI Studio / Groq)
- Playwright MCP: `npx -y @playwright/mcp@latest --browser msedge --user-data-dir ${userHome}\.playwright-mcp-profile`
- Edge path: `%ProgramFiles(x86)%\Microsoft\Edge\Application\msedge.exe`
- Required extensions: EditorConfig, markdownlint, YAML, Lua (5.4 + `mp` global), Playwright
- Screenshots only under `%TEMP%`, never in workspace
Follow all architecture, formatting, and domain rules defined in [`AGENTS.md`](../AGENTS.md).

Copilot / OpenRouter-specific notes:

- VS Code model: OpenRouter free auto-router `openrouter/free` via custom endpoint `https://openrouter.ai/api/v1` (key only in `OPENROUTER_API_KEY`, never committed).
- Agent mode requires `toolCalling: true` in the model definition in `chatLanguageModels.json`; if the routed free model lacks tool support, fall back to Ask/Edit or pin a tool-capable free model.
- When reading `CSS Skins/netflix.css`, skip the base64 `@font-face` block (it dominates the file size) and use targeted search / bounded ranges instead of reading the whole file.

Follow all architecture, formatting, and domain rules defined in [`AGENTS.md`](../AGENTS.md).

Key reminders:
- Consult Viren's official AIOStreams documentation at <https://aiostreams.org/> before changing formatters or CSS (see `AGENTS.md` §2).
- Consult the official mpv manual at <https://mpv.io/manual/stable/> before changing `mpvconf/` options, profiles, Lua scripts, or GLSL shaders (see `AGENTS.md` §2).
- VS Code model: OpenRouter free auto-router `openrouter/free` via custom endpoint `https://openrouter.ai/api/v1` (key only in `OPENROUTER_API_KEY`, never committed); live UI tests use Playwright on Edge (`--browser msedge`) — see `AGENTS.md` §5. Recommended extensions are listed in `.vscode/extensions.json` (required vs. optional classification in `AGENTS.md` §5).
- `CSS Skins/netflix.css` goal: emulate the real Netflix UI as faithfully as possible (see `AGENTS.md` §4). Reference screenshots: `CSS Skins/References/Netflix/` — compare live SELection screenshots against them.
- Planned skins: Prime Video, HBO (Max), Apple TV+ emulations under `CSS Skins/` with references in `CSS Skins/References/<service>/` (see `AGENTS.md` §1/§4).
- Never re-introduce **Nuvio** or `Sterzeck_badge.json`.
- Never manually edit `*_changelog.md` files.
- Keep JSON files valid UTF-8 with 2-space indentation, zero duplicate keys, and `LF` line endings.
- Ensure any changes to `mpvconf/**/*.lua` pass `luac -p` (Lua 5.4).

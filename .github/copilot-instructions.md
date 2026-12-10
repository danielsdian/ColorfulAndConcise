Follow all architecture, formatting, and domain rules defined in [`AGENTS.md`](../AGENTS.md).

Key reminders:
- Consult Viren's official AIOStreams documentation at <https://aiostreams.org/> before changing formatters or CSS (see `AGENTS.md` §2).
- Consult the official mpv manual at <https://mpv.io/manual/stable/> before changing `mpvconf/` options, profiles, Lua scripts, or GLSL shaders (see `AGENTS.md` §2).
- Never re-introduce **Nuvio** or `Sterzeck_badge.json`.
- Never manually edit `*_changelog.md` files.
- Keep JSON files valid UTF-8 with 2-space indentation, zero duplicate keys, and `LF` line endings.
- Ensure any changes to `mpvconf/**/*.lua` pass `luac -p` (Lua 5.4).

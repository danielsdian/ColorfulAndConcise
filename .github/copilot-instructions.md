Follow all architecture, formatting, and domain rules defined in [`AGENTS.md`](../AGENTS.md).

Key reminders:
- Never re-introduce **Nuvio** or `Sterzeck_badge.json`.
- Never manually edit `*_changelog.md` files.
- Keep JSON files valid UTF-8 with 2-space indentation, zero duplicate keys, and `LF` line endings.
- Ensure any changes to `mpvconf/**/*.lua` pass `luac -p` (Lua 5.4).

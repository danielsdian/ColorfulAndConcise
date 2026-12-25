# Formatter Instructions

These rules apply to all files in this directory.

## AIOStreams Formatters (`Formatter/Sterzeck_formatter*.json`)

- Preserve AIOStreams expression syntax: `{tools.removeLine}`, optional groups `{? ?}`, array modifiers `::pluck`, `::where`, `::unique`, `::lsort`, and `::sort`.
- Maintain identical structure between English and Brazilian Portuguese versions (`Formatter/Sterzeck_formatter.json` and `Formatter/Sterzeck_formatter_ptbr.json`) for equivalent functionality.
- Ensure valid UTF-8 JSON with 2-space indentation and zero duplicate keys (enforced by `.github/workflows/validate.yml`).
- Consult <https://aiostreams.org/reference/custom-formatter/> for detailed syntax documentation and examples of expression usage.
- When modifying tags, preserve the exact syntax structure to maintain compatibility with AIOStreams parsing engine.
- Each formatter file must stay under 16 KiB (AIOStreams Community shows a blank preview and disables Install above that) and each template under 15000 characters; `python .github/scripts/validate.py formatters` enforces both.
- When you change what a formatter shows, add or update a case in `.github/scripts/formatter-cases.json` and run `python .github/scripts/validate.py render`, which renders both files with upstream AIOStreams' own engine (latest `main`). A case gives stream fields and, per variant (`en`, `ptbr` or `all`), whole `lines` the description must contain and `absent` text that must not appear.
- `Templates/colorful-concise-ptbr.json` embeds the PT-BR formatter: after changing it run `python .github/scripts/sync_template.py` and bump the template's `metadata.version` (`validate.py formatters` fails while they differ).
- **Parity exception:** `Sterzeck_formatter_mono.json` is an English-only variant without emojis, built from the EN formatter: same sections, `{tools.removeLine}` layout and stream tokens, short text instead of icons, no redundant labels. Port every EN change to it. CI checks its size, template length, engine diagnostics and token counts against EN, and that no rendered case shows an emoji (`mono` in `formatter-cases.json`). The emoji left inside `stream.message::replace(...)` match the add-on's own text.

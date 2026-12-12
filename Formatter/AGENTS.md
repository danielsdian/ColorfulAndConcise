# Formatter Instructions

These rules apply to all files in this directory.

## AIOStreams Formatters (`Formatter/Sterzeck_formatter*.json`)

- Preserve AIOStreams expression syntax: `{tools.removeLine}`, optional groups `{? ?}`, array modifiers `::pluck`, `::where`, `::unique`, `::lsort`, and `::sort`.
- Maintain identical structure between English and Brazilian Portuguese versions (`Formatter/Sterzeck_formatter.json` and `Formatter/Sterzeck_formatter_ptbr.json`) for equivalent functionality.
- Ensure valid UTF-8 JSON with 2-space indentation and zero duplicate keys (enforced by `.github/workflows/validate.yml`).
- Consult <https://aiostreams.org/reference/custom-formatter/> for detailed syntax documentation and examples of expression usage.
- When modifying tags, preserve the exact syntax structure to maintain compatibility with AIOStreams parsing engine.

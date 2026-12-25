# Quick Filter Instructions

These rules apply to all files in this directory.

## PT-BR Quick Filter Pack (`QuickFilters/quick-filters-ptbr.json`)

- The file is an AIOStreams web app quick filter **pack**: `{"quickFilters": [{"name", "query", "fields"?}]}`. Users link it by its raw `main` address in **Settings → Playback → Versions**, and the app fetches it again from time to time, so every merged change reaches them.
- A `query` is either words that must all appear or a regular expression between slashes (`/2160p/`). Matching is always case-insensitive. Anchored patterns (`^`, `$`) are tried line by line, which is how per-value fields such as `visualTags` and `rseMatched` work.
- `fields` limits a filter to the parts of a version named as the formatter names them (`rseMatched`, `languages`, `resolution`, …). Keep the list in sync with `QUICK_FILTER_FIELDS` in `.github/scripts/validate.py`, which mirrors the web app's `VERSION_FIELDS`.
- Filters on `rseMatched` must name a ranked expression of `SEL/trash-guides-ptbr.json` exactly, as `/^<name>$/` (for a tier split into parts, one anchored pattern that matches all of them). The name is the first block comment of the expression that does not start with `#` (for example `/*PT-BR Tier 1*/`). If you rename a tier in the SEL file, update the filter in the same pull request; CI rejects a filter that names a tier that no longer exists.
- Prefer AIOStreams' own fields over formatter text, so the pack works with any formatter. `⚡ Em cache` is the exception: it reads the `⚡` that `Formatter/Sterzeck_formatter*.json` writes in the stream name.
- Filter names are the pills users tap on a TV: keep them short, in PT-BR, and starting with the emoji the formatter uses for the same thing.
- Consult <https://aiostreams.org/reference/version-badges/> for the pack format, fields and matching rules.

## English Quick Filter Pack (`QuickFilters/quick-filters-en.json`)

- Same format and rules as the PT-BR pack, with English pill names. It must work without any SEL, so it has no `rseMatched` filters (the only tier names live in the PT-BR SEL).
- `⚡ Cached` and `📰 Usenet` read the icons that `Formatter/Sterzeck_formatter*.json` writes in the stream name; keep the other filters on AIOStreams' own fields.

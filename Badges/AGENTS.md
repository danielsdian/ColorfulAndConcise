# Badge Pack Instructions

These rules apply to all files in this directory.

## AIOStreams Badge Packs (`Badges/colorful-concise-*.json`)

- A pack is `{"badges": [{"label", "match", "color", "background", "border", "group", "fields"}]}`. Users link it by its raw `main` address in **Settings → Playback → Versions**, so every merged change reaches them. Check <https://aiostreams.org/reference/version-badges/> before using a key.
- `core` is English and universal. `ptbr` is an add-on: do not repeat core badges in it.
- Match structured `fields` (`resolution`, `visualTags`, `audioTags`, `quality`, `encode`), not formatter text. PT-BR badges match `/^<name>$/` against the ranked expression names of `SEL/trash-guides-ptbr.json` in `rseMatched`: rename a tier and its badge in the same pull request.
- Badges in one `group` are alternatives and only the first match shows, so list the best first.
- No lookbehind, atomic groups or possessive quantifiers: older TVs cannot compile them.
- Text badges with colours, no image files. No official Dolby or DTS logos.

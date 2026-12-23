# Regex Instructions

These rules apply to all files in this directory.

## PT-BR Preferred Regex List (`Regex/preferred-ptbr.json`)

- The file is an AIOStreams **Preferred Regex Patterns** list: `[{"name", "pattern"}]`. Users import it or link it by its raw `main` address, so every merged change reaches the linked ones. It is for users who rank by regex instead of `SEL/trash-guides-ptbr.json`.
- Patterns are JavaScript regexes written as `/source/i`. AIOStreams tries them in file order against the file name, folder name, release group and indexer, and the first match wins, so dual audio stays above dub only.
- A match must point to Portuguese **audio**: a dub word (`Dublado`, `Dublagem`), `Áudio` with its accent after `Dual`, a Portuguese tag next to an audio word, or a bare `DUAL` tag (after a year, episode, resolution or source, or right before one). A bare `PT-BR`, Portuguese subtitles, `Dual Audio` with no Portuguese tag, `Dual` as a title word and a `DUAL` that names other languages must not match.
- Add positive and negative release names to `.github/scripts/tests/preferred-regex.test.js` with every change.
- Consult <https://aiostreams.org/reference/stream-expressions/> and the upstream AIOStreams source for how regex filters behave; do not guess flags or matched fields.

# SEL Instructions

These rules apply to all files in this directory.

## PT-BR Release Group Rankings (`SEL/trash-guides-ptbr.json`)

- Maintain the 3-tier scoring hierarchy: Tier 1 (`10000`) for curated Brazilian P2P/private tracker groups, dual-audio encoders, and PT-BR anime fansubs; Tier 2 (`5000`) for trusted international/multi-language groups with reliable PT-BR support; Tier 3 (`1000`) for common public web re-encodes kept as fallback.
- `releaseGroup()` compares the release group AIOStreams parsed from the file name exactly and case-sensitively. It is not a regex and does not match words elsewhere in the title, so list every spelling a group uses (for example `BJ-Share` and `BJSHARE`).
- Short tags (two or three characters) can collide with unrelated groups that use the same name. Before adding one, confirm the tag belongs to the PT-BR group, and keep each group in exactly one tier.
- Consult <https://aiostreams.org/reference/stream-expressions/> for Stream Expression Language syntax, operators, and examples.

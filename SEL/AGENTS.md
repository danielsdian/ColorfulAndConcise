# SEL Instructions

These rules apply to all files in this directory.

### PT-BR Release Group Rankings (`SEL/trash-guides-ptbr.json`)
- Maintain the 3-tier scoring hierarchy: Tier 1 (`10000`) for curated Brazilian P2P/private tracker groups, dual-audio encoders, and PT-BR anime fansubs; Tier 2 (`5000`) for trusted international/multi-language groups with reliable PT-BR support; Tier 3 (`1000`) for common public web re-encodes kept as fallback.
- Anchor regex patterns carefully so release group tags do not falsely match movie/show titles.
- Consult <https://aiostreams.org/reference/stream-expressions/> for Stream Expression Language syntax, operators, and examples.
- When adding new groups, ensure regex patterns are specific enough to avoid false positives on movie/show titles.

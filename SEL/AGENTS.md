# SEL Instructions

These rules apply to all files in this directory.

## PT-BR Release Group Rankings (`SEL/trash-guides-ptbr.json`)

- Maintain the 3-tier scoring hierarchy: Tier 1 (`10000`) for curated Brazilian P2P/private tracker groups, dual-audio encoders, and PT-BR anime fansubs; Tier 2 (`5000`) for trusted international/multi-language groups with reliable PT-BR support; Tier 3 (`1000`) for common public web re-encodes kept as fallback.
- Keep every expression within 3000 characters: AIOStreams' default `MAX_SEL_LENGTH` rejects the whole configuration otherwise. A tier that outgrows it is split into consecutive parts with the same score and their own names (`PT-BR Tier 1 B`), and every filter that names the tier matches all parts.
- After the three group tiers, the file may hold **track tiers**: named ranked expressions (`/*#Sterzeck*/ /*PT-BR Audio Track*/ …`) that use `audioTrack()`, `subtitleTrack()` or `keyword()` instead of `releaseGroup()`, scored between 1 and 5000 so they add to a group tier without outranking a better group on their own. Exclude commentary and audio description (`'!commentary'`, `'!visualImpaired'`, and a `'!title~…'` for files that only say so in the track title). Every expression needs a unique name comment, which is what `stream.rseMatched` and the quick filters show.
- `PT-BR Dual Audio` must outscore `PT-BR Dub Only`, and the two must stay mutually exclusive (Dub Only is `negate(<Dual Audio>, <any Portuguese>)`), so keep both copies of the Dual Audio sub-expression identical. Dub Only returns `[]` when `originalLanguage` is Portuguese, so national productions are never labelled as dubs.
- `keyword()` matches whole words in the file or folder name (case-insensitive). Use it only for source tags that no release group shares, such as `GLBO` for Globoplay.
- `releaseGroup()` compares the release group AIOStreams parsed from the file name exactly and case-sensitively. It is not a regex and does not match words elsewhere in the title, so list every spelling a group uses (for example `BJ-Share` and `BJSHARE`).
- Short tags (two or three characters) can collide with unrelated groups that use the same name. Before adding one, confirm the tag belongs to the PT-BR group, and keep each group in exactly one tier.
- Consult <https://aiostreams.org/reference/stream-expressions/> for Stream Expression Language syntax, operators, and examples.

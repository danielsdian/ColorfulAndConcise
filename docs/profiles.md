# Recommended profiles (with Tamtaro's Complete SEL Setup)

The PT-BR SEL is meant to sit on top of a general-purpose ranking such as [Tamtaro's Complete SEL Setup](https://github.com/Tam-Taro/SEL-Filtering-and-Sorting), not to replace it.

* **Stacking:** import Tamtaro's template first, then add the PT-BR SEL URL from [Add the PT-BR ranking](../README.md#add-the-pt-br-ranking) to **Ranked Stream Expressions → Synced URLs**. After re-importing or updating the template, check that the URL is still there. AIOStreams adds up the scores of every ranked expression a stream matches.
* **Score scale:** the English ranked expressions Tamtaro's template syncs ([Vidhin05/Releases-Regex](https://github.com/Vidhin05/Releases-Regex)) score up to about 2000 per match (negative for unwanted releases), while the PT-BR group tiers here score 10000 / 5000 / 1000. With `Stream Expression Score` in the sort, a listed PT-BR group therefore outranks any English-tier release. That is the point in a PT-BR-first profile; in an English-first profile, keep `Language` above `Stream Expression Score` or leave the PT-BR SEL out.
* **Media info:** `PT-BR Audio Track`, `PT-BR Subtitle Track`, and the track half of `PT-BR Dual Audio`, only fire when AIOStreams has probed the file's tracks (ffprobe). Without probing, Dual Audio and Dub Only still work from the languages parsed from the file name.
* **Media info from the Community site (self-hosted):** whoever runs the instance can turn on `COMMUNITY_MEDIA_INFO_LOOKUPS=true` (dashboard: **Look up media info on the community site**; off by default, needs `COMMUNITY_URL`, which is set by default). Files with no stored media info are then looked up there, so `PT-BR Audio Track`, `PT-BR Subtitle Track` and `🔬` can fire more often without local probing. Only files the site holds get tracks. The trade-off: your instance asks an external site about the files it lists, sending only the keys the site says it has.
* **One base, several people:** if you keep a base config with per-person child profiles, put services, Tamtaro's template and the PT-BR SEL in the base, and each person's languages, sort order and formatter in their profile.

| | English first, PT-BR fallback | PT-BR first |
| :---- | :---- | :---- |
| **Preferred languages** | `English`, then `Portuguese (Brazil)` | `Portuguese (Brazil)`, `Portuguese`, `Dual Audio`, `Multi`, then `Original` / `English` with subtitles |
| **Sort (top to bottom)** | `SeaDex` → `Resolution` → `Quality` → `Library` → `Encode` → `Stream Type` | `Language` → `Subtitle` → `Stream Expression Score` → `Stream Type` → `Resolution` → `Quality` |
| **Stream type order** | Usenet → Debrid → P2P → HTTP → Live | Usenet → Debrid → P2P → HTTP → Live |
| **Formatter** | `Sterzeck_formatter.json` | `Sterzeck_formatter_ptbr.json` |
| **Quick filters** | optional | `quick-filters-ptbr.json` (`👥 Dual Áudio`, `🎙️ Só Dublado`, `🟠 Globoplay`, …) |
| **What the PT-BR SEL does here** | labels releases (`rseMatched`) and feeds the quick filters; the sort ignores its score | ranks Tier 1 groups, then dual audio (+2000) over dub only (+500), Globoplay originals (+1000), PT-BR subtitle tracks (+250) |

Both formatters list the original-language audio first and then your preferred languages, so the same release reads `🎧 EN TrueHD Atmos 7.1 • PT-BR DD 5.1` in either profile; `.github/scripts/formatter-cases.json` checks both language setups.

**Optional, for devices without Dolby Vision (PT-BR-first profile):** Dolby Vision profile 5 has no HDR10-compatible base layer, so it shows wrong colours where Dolby Vision is not supported. In that profile, open **Filters → Stream Expression → Excluded Stream Expressions** (**Advanced** mode) and add:

```text
dvProfile(streams, 5)
```

It needs AIOStreams 2.39.0 or later. Only probed releases have a known profile, so unprobed ones are not excluded.

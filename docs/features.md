# Features

What each AIOStreams item does. Setup steps and addresses are in the [README](../README.md#-installation--setup).

## AIOStreams Custom Formatters

Screenshots: [English](../Screenshots/formatters/en/README.md) · [PT-BR](../Screenshots/formatters/pt-br/README.md) · [Mono](../Screenshots/formatters/mono/README.md)

Transforms raw torrent and Usenet release names into structured, scannable metadata cards. Available in **English** (`Formatter/Sterzeck_formatter.json`) and **Brazilian Portuguese** (`Formatter/Sterzeck_formatter_ptbr.json`).

* **Emoji-free variant:** `Formatter/Sterzeck_formatter_mono.json` shows the English formatter's information in plain text (`Cached`, `4K`, `Audio`, `Subs`), for screens or fonts where emojis render poorly. The icons below describe the other two, and the quick filters `⚡` and `📰` do not match it.
* **Icon guide:** what every icon means, in [English and PT-BR](icon-guide.md).
* **Zero Empty Lines (`{tools.removeLine}`):** Organizes stream information into clean, logical sections without blank-line gaps when tags are absent.
* **Stream Source & Quality Badges:** Displays cached/uncached status (`⚡` / `⏳`), stream protocol (`Debrid`, `Usenet`, `P2P`, `HTTP`, `YouTube`, `Live`), SeaDex rankings (`🥇` / `🥈`), and nSe star ratings.
* **PT-BR Dubbed & Dual-Audio Detection:** Automatically flags dual-audio PT-BR releases (`👥 🇧🇷`) and dubbed-only tracks (`🇧🇷 Só Dublado` / `🇧🇷 Dub Only`), alongside localized special editions, forced/SDH marks on each subtitle language (`📌 Forced Only` when a language has no full track), an `🖼️ Open Matte` tag read from the file name, full season packs, and NZB health statuses.
* **Dolby Vision Profile:** Shows the probed Dolby Vision profile in place of the plain `DV` tag (`🔷 DV P8.1 L6 • HDR10`), with the base-layer compatibility ID for profile 8 and later (`🔷 DV P8.1` HDR10, `DV P8.4` HLG) and the DV level when reported (`DV P8.1 L6`, `DV P7 L6`, `DV P5`), so you can tell before playback whether a TV or the `mpv` pipeline handles the stream.
* **No Repeated Tags:** Shows only the best HDR format next to Dolby Vision (`HDR10+` over `HDR10` over `HDR`), drops `10bit` when `DV` or an HDR tag already says it, and hides the addon name when the indexer is shown, or the `Library` one when `📚` already says it. On probed releases the language line (`🗣️`) lists only preferred languages the audio line leaves out.
* **Probed Audio & Clean Runtimes:** Shows at most two probed audio tracks, one per language: the best track in the title's original language (or, when there is none, in your AIOStreams preferred languages) and the best Portuguese one, PT-BR before European Portuguese (`🎧 EN TrueHD Atmos 7.1 • PT-BR DD+ 5.1`). The best track is picked by Atmos/DTS:X, then lossless, then DD+/DTS-HD, then channel count. Commentary and audio description tracks are skipped; without a track in those languages it shows the single best one (`🎧 DD+ 5.1`). Unprobed results read the same way, from the file name: best codec, Atmos or DTS:X, and the highest channel layout (`🎧 TrueHD Atmos 7.1`), with no language. Also shows compact runtimes (`1h 47m` / `23m`, only when the file reports one), release age in years past one year (`3y` / `3a`, capped at `10y+`), binary file sizes (`GiB` / `MiB`), bitrates (`ᴹᵇᵖˢ` / `ᴷᵇᵖˢ`), anime absolute episode numbers (`🌸`), and `<48h` release indicators (`🔥`).
* **Verified Media Info:** Marks results read from the file itself (`🔬`, after the container), files with chapters (`📑`), and how many failover links stand behind a result (`🔁 +2`, at the end of the last line).

## PT-BR Release Group Rankings

Screenshots: [ranking](../Screenshots/sel/trash-guides-ptbr/README.md)

Curated **Ranked Stream Expressions** (`SEL/trash-guides-ptbr.json`) adapted from [marcosviniciusi/trash-guides-ptbr](https://github.com/marcosviniciusi/trash-guides-ptbr) and expanded with community indexer data, designed to elevate high-quality Brazilian Portuguese releases and fansubs over low-bitrate web re-encodes:

* **Tier 1 (`Score: 10000`):** Curated Brazilian P2P and private tracker groups, dedicated dual-audio encoders, and established PT-BR anime fansubs (`AlfaHD`, `BiOMA`, `BRHD`, `FileHD`, `MakingOff`, `BJ-Share`, `CapybaraBR`, `MDAN`, `PunchFansub`, `Anbient`, `DarkMahou`, and others). The tier is split into three expressions (`PT-BR Tier 1`, `Tier 1 B` and `Tier 1 Fansubs`) to stay within AIOStreams' default `MAX_SEL_LENGTH` of 3000 characters.
* **Tier 2 (`Score: 5000`):** Trusted international and multi-language release groups with reliable PT-BR or multi-subtitle support (`ToonsHub`, `Yatogam1`, `Tsundere-Raws`, `Erai-raws`, `SubsPlease`, `EMBER`, `Judas`, `ASW`, `VARYG`).
* **Tier 3 (`Score: 1000`):** Common public web re-encodes (`BLudV`, `Wolverdon`, `LaPumia`, `Comando`, `Brazukas`, `StarckFilmes`, etc.), kept accessible as a fallback without outranking higher-tier sources.
* **PT-BR Audio Track (`Score: 3000`, adds to the group tier):** releases whose probed tracks include a Portuguese or Portuguese (Brazil) audio track that is not commentary or audio description. Only media info fills tracks in, so this rewards a confirmed dub rather than a name that claims one: a Tier 1 release with the track scores 13000, and a release from an unlisted group with a confirmed PT-BR track (3000) outranks a Tier 3 re-encode without one (1000).
* **PT-BR Dual Audio (`Score: 2000`) vs. PT-BR Dub Only (`Score: 500`):** a release with Portuguese **and** the original audio beats one that only has the dub. Dual Audio means the file name lists Portuguese together with `Original`, `Dual Audio` or `Multi`, or the probed tracks hold a Portuguese track plus a track flagged as original. Dub Only is any other Portuguese release (by name, `Dubbed`, or probed track). When the title's original language is Portuguese, Dub Only never fires, so national productions are not marked as dubs.
* **PT-BR Subtitle Track (`Score: 250`):** releases whose probed tracks include a Portuguese or Portuguese (Brazil) subtitle track that is not forced or commentary, by flag or by track title. Only media info fills tracks in, so a subtitle claimed by the file name alone does not count.
* **Globoplay Original (`Score: 1000`):** releases whose file or folder name carries the `GLBO` / `Globoplay` source tag, so Globoplay's own WEB-DLs of its originals rank above re-encodes of them.

## Quick Filters

Screenshots: [PT-BR](../Screenshots/quick-filters/pt-br/README.md) · [English](../Screenshots/quick-filters/en/README.md)

A quick filter **pack** (`QuickFilters/quick-filters-ptbr.json`) for the AIOStreams web app's version list. Each filter is a pill above the versions, which is how you narrow a long list on a TV:

* **SEL tiers:** `🇧🇷 Tier 1`, `🇧🇷 Multi`, `🔬 Faixa PT` (confirmed PT-BR audio track), `👥 Dual Áudio`, `🎙️ Só Dublado`, `💬 Legenda PT` (confirmed PT-BR subtitle track) and `🟠 Globoplay` show only the releases the PT-BR SEL ranked in those tiers (field `rseMatched`), not anything that merely mentions the name.
* **Audio, source & quality:** `🗣️ Áudio PT`, `⚡ Em cache`, `📰 Usenet`, `📀 4K`, `💿 1080p`, `🔷 DV/HDR`, `💎 Remux` and `🔊 Atmos`, read from AIOStreams' own fields so they work with any formatter (`⚡` and `📰` read this repository's formatter).
* **English pack:** `QuickFilters/quick-filters-en.json` has `⚡ Cached`, `📰 Usenet`, `📀 4K`, `💿 1080p`, `💎 Remux`, `🔷 DV/HDR`, `🔊 Atmos` and `🥇 SeaDex`. It does not need the PT-BR SEL. `⚡ Cached` and `📰 Usenet` only match this repository's formatter.

## Badge Packs

Screenshots: [core](../Screenshots/badges/core/README.md) · [PT-BR](../Screenshots/badges/pt-br/README.md)

Small labels on each version in the AIOStreams apps.

* **Core (English):** `Badges/colorful-concise-core.json`, with resolution, Dolby Vision and HDR, TrueHD Atmos, DTS:X, DTS-HD MA, Remux and video codec.
* **PT-BR add-on:** `Badges/colorful-concise-ptbr.json`, with `🇧🇷 Dual Áudio`, `🇧🇷 Dublado`, `🔬 Faixa PT-BR`, `💬 Legenda PT` and `Globoplay`. They read the names matched by the PT-BR SEL, so they only show when that SEL is in use.

## PT-BR Preferred Regex List

Screenshots: [regex list](../Screenshots/regex/preferred-ptbr/README.md)

A two-entry **Preferred Regex Patterns** list (`Regex/preferred-ptbr.json`) for those who rank by regex instead of the PT-BR SEL:

* **`PT-BR Dual Áudio`** first, then **`PT-BR Dublado`**. A bare `DUAL` tag counts as dual audio. `Dual Audio` with no Portuguese tag, a bare `PT-BR`, other languages and Portuguese subtitles do not match.

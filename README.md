# 🌈 Colorful & Concise — AIOStreams & mpv Suite

[![Validate Repository Files](https://github.com/danielsdian/ColorfulAndConcise/actions/workflows/validate.yml/badge.svg)](https://github.com/danielsdian/ColorfulAndConcise/actions/workflows/validate.yml) [![Update Changelogs](https://github.com/danielsdian/ColorfulAndConcise/actions/workflows/update-changelogs.yml/badge.svg)](https://github.com/danielsdian/ColorfulAndConcise/actions/workflows/update-changelogs.yml) [![License: MIT](https://img.shields.io/badge/License-MIT-crimson.svg)](LICENSE) [![Last Commit](https://img.shields.io/github/last-commit/danielsdian/ColorfulAndConcise?color=blue)](https://github.com/danielsdian/ColorfulAndConcise/commits/main) [![CodeQL](https://github.com/danielsdian/ColorfulAndConcise/actions/workflows/codeql.yml/badge.svg)](https://github.com/danielsdian/ColorfulAndConcise/actions/workflows/codeql.yml) [![OpenSSF Scorecard](https://api.scorecard.dev/projects/github.com/danielsdian/ColorfulAndConcise/badge)](https://scorecard.dev/viewer/?uri=github.com/danielsdian/ColorfulAndConcise) [![OpenSSF Best Practices](https://www.bestpractices.dev/projects/18074/badge)](https://www.bestpractices.dev/projects/18074) [![OpenSSF Baseline](https://www.bestpractices.dev/projects/18074/baseline)](https://www.bestpractices.dev/projects/18074)

**Colorful & Concise** is a high-performance customization and configuration suite for [AIOStreams](https://github.com/Viren070/AIOStreams) and **AIOStreams Desktop (`libmpv`)**.

From decluttering stream metadata, styling web player interfaces, and ranking Brazilian Portuguese release groups to hardware-adaptive neural upscaling and HDR tone-mapping pipelines, this repository provides everything needed for a clean, responsive, and reference-grade streaming setup.

**Quick links:** [Structure](#-repository-structure) · [Features](#-features) · [CSS skins](#-css-skins) · [Installation](#-installation--setup) · [mpv keybindings](#-mpv-keybindings) · [Credits](#-credits--acknowledgments) · [Contributing](#-community-security--contributing)

---

## 📦 Repository Structure

| File / Directory | Description |
| :---- | :---- |
| `Formatter/Sterzeck_formatter.json` | Custom AIOStreams stream formatter in **English** ([Changelog](Formatter/Sterzeck_formatter_changelog.md)). |
| `Formatter/Sterzeck_formatter_ptbr.json` | Custom AIOStreams stream formatter localized for **Brazilian Portuguese (PT-BR)** ([Changelog](Formatter/Sterzeck_formatter_ptbr_changelog.md)). |
| `Formatter/Sterzeck_formatter_mono.json` | English stream formatter **without emojis**, in short text. |
| `SEL/trash-guides-ptbr.json` | Tiered **Ranked Stream Expressions** prioritizing PT-BR release groups, dual-audio encodes, and fansubs ([Changelog](SEL/trash-guides-ptbr_changelog.md)). |
| `Badges/` | **Badge packs** for the AIOStreams web app: an English core pack and a PT-BR add-on. |
| `QuickFilters/quick-filters-ptbr.json` | PT-BR **quick filter pack** for the AIOStreams web app, with pills for the SEL tiers, PT audio, dual audio vs. dub only, Globoplay, Usenet, 4K, 1080p, HDR, Remux, Atmos and PT subtitles ([Changelog](QuickFilters/quick-filters-ptbr_changelog.md)). |
| `QuickFilters/quick-filters-en.json` | English **quick filter pack** for the AIOStreams web app: cached, Usenet, 4K, 1080p, Remux, DV/HDR, Atmos and SeaDex. |
| `Templates/colorful-concise-ptbr.json` | **AIOStreams template** that sets up the PT-BR formatter, ranking and sort order in one import. |
| `Regex/preferred-ptbr.json` | PT-BR **preferred regex list** for dual-audio and dubbed releases, for setups that rank by regex instead of Stream Expressions ([Changelog](Regex/preferred-ptbr_changelog.md)). |
| `CSS Skins/*.css` | Seven ready-to-use **CSS skins** for AIOStreams / SELection, each with its own changelog ([CSS Skins](#-css-skins)). |
| `CSS Skins/src/` | Sources the skins are built from: shared base, shared blocks and one theme per skin. |
| `mpvconf/alienware/` | Dedicated GPU (`RTX 4070 8GB`) `mpv` / `libmpv` configuration with GLSL shaders, conditional display profiles, and Lua frame-drop supervisor. |
| `mpvconf/lenovo/` | Lightweight `mpv` / `libmpv` profile for laptops with integrated graphics (CfL + SGSR shaders, 4K and high-FPS bypass). |
| `Screenshots/` | Screenshots and silent videos of each item, ready to upload to AIOStreams Community ([index](Screenshots/README.md)). |
| `LICENSE` | MIT License for the repository's original content. |
| `THIRD_PARTY_NOTICES.md`, `LICENSES/` | Origin and license of the bundled third-party files (shaders, embedded Inter font) and their license texts. |

---

## ✨ Features

Screenshots of the formatters, quick filters, badges, ranking lists and skins are in [`Screenshots/`](Screenshots/README.md). The web skins have [their own section](#-css-skins).

<a id="1-aiostreams-custom-formatters"></a>

### AIOStreams Custom Formatters

Transforms raw torrent and Usenet release names into structured, scannable metadata cards. Available in **English** (`Formatter/Sterzeck_formatter.json`) and **Brazilian Portuguese** (`Formatter/Sterzeck_formatter_ptbr.json`).

* **Emoji-free variant:** `Formatter/Sterzeck_formatter_mono.json` shows the English formatter's information in plain text (`Cached`, `4K`, `Audio`, `Subs`), for screens or fonts where emojis render poorly. The icons below describe the other two, and the quick filters `⚡` and `📰` do not match it.
* **Zero Empty Lines (`{tools.removeLine}`):** Organizes stream information into clean, logical sections without blank-line gaps when tags are absent.
* **Stream Source & Quality Badges:** Displays cached/uncached status (`⚡` / `⏳`), stream protocol (`Debrid`, `Usenet`, `P2P`, `HTTP`, `YouTube`, `Live`), SeaDex rankings (`🥇` / `🥈`), and nSe star ratings.
* **PT-BR Dubbed & Dual-Audio Detection:** Automatically flags dual-audio PT-BR releases (`👥 🇧🇷`) and dubbed-only tracks (`🇧🇷 Só Dublado` / `🇧🇷 Dub Only`), alongside localized special editions, forced/SDH subtitles, full season packs, and NZB health statuses.
* **Dolby Vision Profile:** Shows the probed Dolby Vision profile in place of the plain `DV` tag (`🔷 DV P8.1 L6 • HDR10`), with the base-layer compatibility ID for profile 8 and later (`🔷 DV P8.1` HDR10, `DV P8.4` HLG) and the DV level when reported (`DV P8.1 L6`, `DV P7 L6`, `DV P5`), so you can tell before playback whether a TV or the `mpv` pipeline handles the stream.
* **No Repeated Tags:** Shows only the best HDR format next to Dolby Vision (`HDR10+` over `HDR10` over `HDR`), drops `10bit` when `DV` or an HDR tag already says it, and hides the addon name when the indexer is shown, or the `Library` one when `📚` already says it. On probed releases the language line (`🗣️`) lists only preferred languages the audio line leaves out.
* **Probed Audio & Clean Runtimes:** Shows at most two probed audio tracks, one per language: the best track in the title's original language (or, when there is none, in your AIOStreams preferred languages) and the best Portuguese one, PT-BR before European Portuguese (`🎧 EN TrueHD Atmos 7.1 • PT-BR DD+ 5.1`). The best track is picked by Atmos/DTS:X, then lossless, then DD+/DTS-HD, then channel count. Commentary and audio description tracks are skipped; without a track in those languages it shows the single best one (`🎧 DD+ 5.1`). Unprobed results read the same way, from the file name: best codec, Atmos or DTS:X, and the highest channel layout (`🎧 TrueHD Atmos 7.1`), with no language. Also shows compact runtimes (`1h 47m` / `23m`, only when the file reports one), release age in years past one year (`3y` / `3a`, capped at `10y+`), binary file sizes (`GiB` / `MiB`), bitrates (`ᴹᵇᵖˢ` / `ᴷᵇᵖˢ`), anime absolute episode numbers (`🌸`), and `<48h` release indicators (`🔥`).
* **Verified Media Info:** Marks results read from the file itself (`🔬`, after the container), files with chapters (`📑`), and how many failover links stand behind a result (`🔁 +2`, at the end of the last line).

<a id="4-pt-br-release-group-rankings"></a>

### PT-BR Release Group Rankings

Curated **Ranked Stream Expressions** (`SEL/trash-guides-ptbr.json`) adapted from [marcosviniciusi/trash-guides-ptbr](https://github.com/marcosviniciusi/trash-guides-ptbr) and expanded with community indexer data, designed to elevate high-quality Brazilian Portuguese releases and fansubs over low-bitrate web re-encodes:

* **Tier 1 (`Score: 10000`):** Curated Brazilian P2P and private tracker groups, dedicated dual-audio encoders, and established PT-BR anime fansubs (`AlfaHD`, `BiOMA`, `BRHD`, `FileHD`, `MakingOff`, `BJ-Share`, `CapybaraBR`, `MDAN`, `PunchFansub`, `Anbient`, `DarkMahou`, and others). The tier is split into three expressions (`PT-BR Tier 1`, `Tier 1 B` and `Tier 1 Fansubs`) to stay within AIOStreams' default `MAX_SEL_LENGTH` of 3000 characters.
* **Tier 2 (`Score: 5000`):** Trusted international and multi-language release groups with reliable PT-BR or multi-subtitle support (`ToonsHub`, `Yatogam1`, `Tsundere-Raws`, `Erai-raws`, `SubsPlease`, `EMBER`, `Judas`, `ASW`, `VARYG`).
* **Tier 3 (`Score: 1000`):** Common public web re-encodes (`BLudV`, `Wolverdon`, `LaPumia`, `Comando`, `Brazukas`, `StarckFilmes`, etc.), kept accessible as a fallback without outranking higher-tier sources.
* **PT-BR Audio Track (`Score: 3000`, adds to the group tier):** releases whose probed tracks include a Portuguese or Portuguese (Brazil) audio track that is not commentary or audio description. Only media info fills tracks in, so this rewards a confirmed dub rather than a name that claims one: a Tier 1 release with the track scores 13000, and a release from an unlisted group with a confirmed PT-BR track (3000) outranks a Tier 3 re-encode without one (1000).
* **PT-BR Dual Audio (`Score: 2000`) vs. PT-BR Dub Only (`Score: 500`):** a release with Portuguese **and** the original audio beats one that only has the dub. Dual Audio means the file name lists Portuguese together with `Original`, `Dual Audio` or `Multi`, or the probed tracks hold a Portuguese track plus a track flagged as original. Dub Only is any other Portuguese release (by name, `Dubbed`, or probed track). When the title's original language is Portuguese, Dub Only never fires, so national productions are not marked as dubs.
* **PT-BR Subtitle Track (`Score: 250`):** releases whose probed tracks include a Portuguese or Portuguese (Brazil) subtitle track that is not forced or commentary, by flag or by track title. Only media info fills tracks in, so a subtitle claimed by the file name alone does not count.
* **Globoplay Original (`Score: 1000`):** releases whose file or folder name carries the `GLBO` / `Globoplay` source tag, so Globoplay's own WEB-DLs of its originals rank above re-encodes of them.

<a id="5-pt-br-quick-filters"></a>

### Quick Filters

A quick filter **pack** (`QuickFilters/quick-filters-ptbr.json`) for the AIOStreams web app's version list. Each filter is a pill above the versions, which is how you narrow a long list on a TV:

* **SEL tiers:** `🇧🇷 Tier 1`, `🇧🇷 Multi`, `🔬 Faixa PT` (confirmed PT-BR audio track), `👥 Dual Áudio`, `🎙️ Só Dublado`, `💬 Legenda PT` (confirmed PT-BR subtitle track) and `🟠 Globoplay` show only the releases the PT-BR SEL ranked in those tiers (field `rseMatched`), not anything that merely mentions the name.
* **Audio, source & quality:** `🗣️ Áudio PT`, `⚡ Em cache`, `📰 Usenet`, `📀 4K`, `💿 1080p`, `🔷 DV/HDR`, `💎 Remux` and `🔊 Atmos`, read from AIOStreams' own fields so they work with any formatter (`⚡` and `📰` read this repository's formatter).
* **English pack:** `QuickFilters/quick-filters-en.json` has `⚡ Cached`, `📰 Usenet`, `📀 4K`, `💿 1080p`, `💎 Remux`, `🔷 DV/HDR`, `🔊 Atmos` and `🥇 SeaDex`. It does not need the PT-BR SEL. `⚡ Cached` and `📰 Usenet` only match this repository's formatter.

### Badge packs

Small labels on each version in the AIOStreams apps.

* **Core (English):** `Badges/colorful-concise-core.json`, with resolution, Dolby Vision and HDR, TrueHD Atmos, DTS:X, DTS-HD MA, Remux and video codec.
* **PT-BR add-on:** `Badges/colorful-concise-ptbr.json`, with `🇧🇷 Dual Áudio`, `🇧🇷 Dublado`, `🔬 Faixa PT-BR`, `💬 Legenda PT` and `Globoplay`. They read the names matched by the PT-BR SEL, so they only show when that SEL is in use.

<a id="6-pt-br-preferred-regex-list"></a>

### PT-BR Preferred Regex List

A two-entry **Preferred Regex Patterns** list (`Regex/preferred-ptbr.json`) for those who rank by regex instead of the PT-BR SEL:

* **`PT-BR Dual Áudio`** first, then **`PT-BR Dublado`**. A bare `DUAL` tag counts as dual audio. `Dual Audio` with no Portuguese tag, a bare `PT-BR`, other languages and Portuguese subtitles do not match.

<a id="7-hardware-adaptive-mpv--libmpv-pipeline"></a>

### Hardware-Adaptive mpv / libmpv Pipeline

Complete `mpv` configuration profiles tailored for **AIOStreams Desktop** (`0.26.1+` / `libmpv` + `mpv 0.42.0-dev`):

* **`mpvconf/alienware/` (Dedicated GPU — RTX 4070 8GB):**
  * **Default GLSL Chain:** `01_CfL_Prediction.glsl` (Chroma from Luma) → `02_FSRCNNX_x2_16-0-4-1.glsl` (neural luma upscaling) → `03_SSimDownscaler.glsl` (perceptual downscaling), backed by `ewa_lanczos4sharpest` residual scaling and `burkes` 8-bit error-diffusion dithering.
  * **Dynamic Performance Guard (`auto-shader-fallback.lua`):** Monitors frame drops outside seek/buffering grace windows and automatically steps down shader complexity (`Full` → `SGSR + Spline36` → `CfL Only` with the default FSRCNNX chain or ArtCNN C4F16; the heavier ArtCNN C4F32 chain steps to `ArtCNN C4F16` first), while switching to a lightweight pipeline on `≥48fps` streams.
  * **Multi-Display Conditional Profiles:** Automatically adapts HDR tone mapping to each display: the internal QHD+ 240Hz SDR panel (`[panel-hdr-to-sdr]`, 300 nits), the external 1080p SDR monitor (`[philips-236v4-hdr-to-sdr]`, 250 nits), dynamic HDR10+ metadata (`[auto-hdr10plus]`), and the 4K 120Hz TV, which receives HDR output at its own reported peak (`[lg-tv-hdr-atmos]` / `[lg-tv-sdr]`). SDR content keeps mpv's default peak.
* **`mpvconf/lenovo/` (Integrated GPU — Intel Iris Xe):**
  * **Lightweight GLSL Chain:** `01_CfL_Prediction.glsl` → `02_SGSR.glsl` (Snapdragon Game Super Resolution), with `spline36` scaling, single-pass debanding and blue-noise (`fruit`) dithering.
  * **Load Guards:** `[4k-native]` and `[high-fps-guard]` drop shaders and debanding on 4K or `≥48fps` streams; `[hdr-to-sdr]` tone-maps HDR to a 210-nit SDR target, and `[auto-hdr10plus]` uses HDR10+ metadata when present.
* **Third-party shaders:** authors and licenses are listed under [Credits & Acknowledgments](#-credits--acknowledgments) and in [`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md).

---

## 🎨 CSS Skins

Seven dark themes for the **AIOStreams / SELection** web app, each inspired by one streaming service. All of them are built from the same base, so they install the same way and share:

* **Filter bar and phone navigation:** restyled title picker and filter bar (AIOStreams builds newer than 2.39.2) and a bottom bar on phones.
* **TV side rail:** styles the TV apps' default side navigation, docked or floating.
* **Accessibility:** a visible focus ring on every control reached by keyboard or remote, and no animations or hover zooms when the system asks for reduced motion (see the [Accessibility Statement](ACCESSIBILITY.md)).
* **No borrowed branding:** no official logos or artwork, and the AIOStreams brand stays in place.

Netflix, Apple TV, Prime Video, Disney+ and HBO Max were compared side by side with the services' web apps. Globoplay and Paramount+ are first versions that have not been compared yet.

### Install a skin

The steps are the same for all seven:

1. **Add the stylesheet:** open **Settings → Theme → CSS from the community or an address**, paste the address listed under [your skin](#skin-by-skin) and press **Add**. Netflix and Apple TV can also be imported from AIOStreams Community.
2. **Set the palette:** in **Settings → Theme**, choose what the [compatibility guide](#-css-skin-compatibility-guide) lists for your skin. For a **Custom** palette, leave the presets unselected and set **Accent** and **Background**.
3. **Set the catalog shape:** use the primary shape from the same table. AIOStreams shows the shape that the catalog addon sends, so change it in that addon ([AIOMetadata steps](#poster-shape-in-aiometadata)).
4. **Set the navigation:** in **Settings → Interface → Navigation**, set **On wide screens** to **Top tabs**, then **Top bar** to **Bar**.
5. **Update:** when an update is available, click **Update** on the theme page.

> [!TIP]
> If a skin ever hides the page, add `?safe` to the app's address to turn custom CSS off for that visit.

### 🎨 CSS Skin Compatibility Guide

Each skin is tuned for one app palette and catalog card shape. Other combinations still work, but spacing, artwork cropping and accent colors may differ. The skins set the main colors (`--brand`, `--background`, `--paper`) themselves, so the app palette only shows where a skin does not set a color. Netflix uses the **Crimson** preset (`#8c1d1d` on `#0c0d10`).

| Skin | App palette (Settings → Theme) | Catalog shape | Navigation |
| :---- | :---- | :---- | :---- |
| **Netflix** (`CSS Skins/netflix.css`) | **Crimson** preset; the skin sets its own `#E50914` on `#141414` background, `#181818`/`#232323` surfaces | **Landscape** on desktop (wide 16:9 cards); **Poster** on mobile (2:3 cards) — both shapes are styled | Top tabs, Top bar: **Bar** |
| **Apple TV** (`CSS Skins/apple-tv.css`) | Custom (no preset): Accent `#1f1f1f`, Background `#050a0d` | **Poster** primary (2:3 cards, generous radius); **Landscape** secondary (wide 3:2 cards) | Top tabs, Top bar: **Bar** |
| **Prime Video** (`CSS Skins/prime-video.css`) | Custom (no preset): Accent `#1a98ff`, Background `#00050d` | **Landscape** primary (16:9); **Poster** on mobile (2:3) | Top tabs, Top bar: **Bar** |
| **Disney+** (`CSS Skins/disney-plus.css`) | Custom (no preset): Accent `#0063e5`, Background `#17171b` | **Landscape** primary (16:9); **Poster** secondary (2:3) | Top tabs, Top bar: **Bar** |
| **HBO Max** (`CSS Skins/hbo-max.css`) | Custom (no preset): Accent `#ffffff`, Background `#000000` | **Poster** primary (2:3); **Landscape** secondary (16:9) | Top tabs, Top bar: **Bar** |
| **Globoplay** (`CSS Skins/globoplay.css`) | Custom (no preset): Accent `#fb4a1f`, Background `#0d0d0d` | **Poster** primary (2:3); **Landscape** secondary (16:9) | Top tabs, Top bar: **Bar** |
| **Paramount+** (`CSS Skins/paramount-plus.css`) | Custom (no preset): Accent `#0064ff`, Background `#000000` | **Landscape** primary (16:9); **Poster** secondary (2:3) | Top tabs, Top bar: **Bar** |

When a new skin is added, extend this table with its palette, catalog shape, and navigation instead of guessing, mirror the same row in [`CSS Skins/AGENTS.md`](CSS%20Skins/AGENTS.md), and give it a block under [Skin by skin](#skin-by-skin) with the same fields as the others.

### Poster shape in AIOMetadata

If your catalogs come from [AIOMetadata](https://github.com/cedya77/aiometadata) (3.3.0 or later), each catalog has a **Poster Shape**, either **Poster** (2:3, the default) or **Landscape** (16:9):

| Skin | Poster Shape |
| :---- | :---- |
| Netflix, Prime Video, Disney+, Paramount+ | **Landscape** |
| Apple TV, HBO Max, Globoplay | **Poster** |

1. Open your AIOMetadata configuration page and go to **Catalogs**.
2. To change several at once, tick the catalogs and choose **Landscape Shape** or **Poster Shape** in the bar that appears (**Landscape** or **Poster** on a phone). To change one, open its settings (gear icon) and set **Poster Shape**. A merged catalog can also stay on **Match sources**.
3. Save the configuration. If AIOMetadata says **Reinstall Required**, or the rows keep the old shape, reinstall the addon in AIOStreams.

The shape is saved per catalog, so it is the same on every device. The Netflix skin styles both, so pick **Poster** there if you mostly watch on a phone.

<a id="-css-skin-gallery"></a>

### Skin by skin

The pictures are layout illustrations drawn for this project. Each one links to real screenshots and two short videos.

[Netflix](#netflix) · [Apple TV](#apple-tv) · [Prime Video](#prime-video) · [Disney+](#disney) · [HBO Max](#hbo-max) · [Globoplay](#globoplay) · [Paramount+](#paramount)

<a id="2-netflix-inspired-css-skin"></a><a id="2-netflix-css-skin"></a>

#### Netflix

[![Netflix skin](Screenshots/art/netflix.svg)](Screenshots/skins/netflix/README.md)

* **File:** `CSS Skins/netflix.css`
* **Look:** deep charcoal with Crimson `#E50914` accents, landscape rows on desktop and poster rows on phones, a rounded full-bleed hero where the trailer plays inside the artwork area, and Inter (SIL OFL 1.1) standing in for Netflix Sans.
* **Player:** red timeline, centered title and episode details, clean controls and unboxed subtitles where the web player supports CSS subtitles.
* **Links:** [Screenshots](Screenshots/skins/netflix/README.md) · [Changelog](CSS%20Skins/netflix_changelog.md) · [AIOStreams Community](https://community.aiostreams.org/i/ghdgxvxa9c/netflix-theme)

```text
https://raw.githubusercontent.com/danielsdian/ColorfulAndConcise/main/CSS%20Skins/netflix.css
```

<a id="3-apple-tv-inspired-css-skin"></a><a id="3-apple-tv-css-skin"></a>

#### Apple TV

[![Apple TV skin](Screenshots/art/apple-tv.svg)](Screenshots/skins/apple-tv/README.md)

* **File:** `CSS Skins/apple-tv.css`
* **Look:** charcoal pages with a black top bar, centered tabs and an outlined search field, an inset home hero with wide title backdrops, rounded catalog cards and the system font.
* **Player:** episode line above the title, white timeline with a pill thumb and the times under it, and large back, play and forward buttons in the middle of the picture (from 1024px).
* **Links:** [Screenshots](Screenshots/skins/apple-tv/README.md) · [Changelog](CSS%20Skins/apple-tv_changelog.md) · [AIOStreams Community](https://community.aiostreams.org/i/as0240fep2/apple-tv-theme)

```text
https://raw.githubusercontent.com/danielsdian/ColorfulAndConcise/main/CSS%20Skins/apple-tv.css
```

<a id="prime-video-disney-hbo-max-globoplay-and-paramount-css-skins"></a><a id="prime-video-disney-hbo-max-globoplay-and-paramount-skins"></a>

#### Prime Video

[![Prime Video skin](Screenshots/art/prime-video.svg)](Screenshots/skins/prime-video/README.md)

* **File:** `CSS Skins/prime-video.css`
* **Look:** dark navy with a blue accent, a lit tile on the open tab, white rounded buttons and the system font.
* **Player:** white timeline; back, play and forward in the middle of the picture (from 1440px); title above the timeline.
* **Links:** [Screenshots](Screenshots/skins/prime-video/README.md) · [Changelog](CSS%20Skins/prime-video_changelog.md)

```text
https://raw.githubusercontent.com/danielsdian/ColorfulAndConcise/main/CSS%20Skins/prime-video.css
```

#### Disney+

[![Disney+ skin](Screenshots/art/disney-plus.svg)](Screenshots/skins/disney-plus/README.md)

* **File:** `CSS Skins/disney-plus.css`
* **Look:** dark grey, centered tabs, an inset rounded hero with left-aligned content, uppercase pill buttons, a light card outline on focus and the system font.
* **Player:** white timeline; back, play and forward in the middle of the picture (from 1440px); title above the timeline.
* **Links:** [Screenshots](Screenshots/skins/disney-plus/README.md) · [Changelog](CSS%20Skins/disney-plus_changelog.md)

```text
https://raw.githubusercontent.com/danielsdian/ColorfulAndConcise/main/CSS%20Skins/disney-plus.css
```

#### HBO Max

[![HBO Max skin](Screenshots/art/hbo-max.svg)](Screenshots/skins/hbo-max/README.md)

* **File:** `CSS Skins/hbo-max.css`
* **Look:** black and white, plain tabs, square artwork with a white outline on focus, a light grey play button and the system font.
* **Player:** white timeline; back, play and forward in the middle of the picture (from 1440px); title above the timeline.
* **Links:** [Screenshots](Screenshots/skins/hbo-max/README.md) · [Changelog](CSS%20Skins/hbo-max_changelog.md)

```text
https://raw.githubusercontent.com/danielsdian/ColorfulAndConcise/main/CSS%20Skins/hbo-max.css
```

#### Globoplay

[![Globoplay skin](Screenshots/art/globoplay.svg)](Screenshots/skins/globoplay/README.md)

* **File:** `CSS Skins/globoplay.css`
* **Look:** near-black, an orange line under the open tab, a red-orange gradient play button and the system font.
* **Player:** red-orange timeline and title above the timeline.
* **Links:** [Screenshots](Screenshots/skins/globoplay/README.md) · [Changelog](CSS%20Skins/globoplay_changelog.md)

```text
https://raw.githubusercontent.com/danielsdian/ColorfulAndConcise/main/CSS%20Skins/globoplay.css
```

#### Paramount+

[![Paramount+ skin](Screenshots/art/paramount-plus.svg)](Screenshots/skins/paramount-plus/README.md)

* **File:** `CSS Skins/paramount-plus.css`
* **Look:** black and navy, blue pill tabs and buttons and the system font.
* **Player:** blue timeline and title above the timeline.
* **Links:** [Screenshots](Screenshots/skins/paramount-plus/README.md) · [Changelog](CSS%20Skins/paramount-plus_changelog.md)

```text
https://raw.githubusercontent.com/danielsdian/ColorfulAndConcise/main/CSS%20Skins/paramount-plus.css
```

---

## 🚀 Installation & Setup

<a id="1-aiostreams-formatter"></a>

### Set up the formatter

#### Option A — AIOStreams Community (Recommended)

1. Open the formatter page on **AIOStreams Community** and copy the Name/Description templates (or import directly into your instance):
   * **🇺🇸 English:** [https://community.aiostreams.org/i/m8f2dqpbgj/colorful-concise](https://community.aiostreams.org/i/m8f2dqpbgj/colorful-concise)
   * **🇧🇷 Português (PT-BR):** [https://community.aiostreams.org/i/7z44r22cb4/colorful-concise-pt-br](https://community.aiostreams.org/i/7z44r22cb4/colorful-concise-pt-br)
2. Paste into **Formatter → Custom** in your AIOStreams dashboard, save, and sync.

#### Option B — Direct Raw URL (GitHub)

1. Open your **AIOStreams** configuration dashboard and go to **Formatter → Custom**.
2. Import the raw URL for your preferred language:

   **🇺🇸 English:**

   ```text
   https://raw.githubusercontent.com/danielsdian/ColorfulAndConcise/main/Formatter/Sterzeck_formatter.json
   ```

   **🇧🇷 Português (PT-BR):**

   ```text
   https://raw.githubusercontent.com/danielsdian/ColorfulAndConcise/main/Formatter/Sterzeck_formatter_ptbr.json
   ```

3. Save and reinstall/sync your AIOStreams add-on.

### Install a CSS skin

Follow [Install a skin](#install-a-skin); each skin's address is under [Skin by skin](#skin-by-skin).

<a id="4-pt-br-ranked-stream-expressions"></a>

### Add the PT-BR ranking

1. In **AIOStreams**, switch to **Advanced** mode and open **Filters → Stream Expression → Ranked Stream Expressions → Synced URLs**.
2. Add [TRaSH Guides PT-BR (Release Groups)](https://community.aiostreams.org/i/9agg72ezrp/trash-guides-pt-br-release-groups) from AIOStreams Community, or add the raw GitHub URL below to keep the PT-BR release group rankings automatically synced:

   ```text
   https://raw.githubusercontent.com/danielsdian/ColorfulAndConcise/main/SEL/trash-guides-ptbr.json
   ```

3. Ensure `Stream Expression Score` is enabled in your **Sorting** criteria, then save your configuration.

### Add the quick filters

In the web app open **Settings → Playback → Versions → Quick filters → Import** and paste one address. The app fetches the pack again from time to time, so updates arrive on their own.

**🇧🇷 PT-BR** (the tier pills need the PT-BR SEL):

```text
https://raw.githubusercontent.com/danielsdian/ColorfulAndConcise/main/QuickFilters/quick-filters-ptbr.json
```

**🇺🇸 English:**

```text
https://raw.githubusercontent.com/danielsdian/ColorfulAndConcise/main/QuickFilters/quick-filters-en.json
```

### Link the badge packs

In **Settings → Playback → Versions**, link the packs by address. Link both for the full PT-BR set.

**Core (English):**

```text
https://raw.githubusercontent.com/danielsdian/ColorfulAndConcise/main/Badges/colorful-concise-core.json
```

**PT-BR add-on:**

```text
https://raw.githubusercontent.com/danielsdian/ColorfulAndConcise/main/Badges/colorful-concise-ptbr.json
```

### Add the preferred regex list

In **Advanced** mode, under **Filters → Regex → Preferred Regex Patterns**, link or import the list below, and keep **Regex Patterns** in your sort criteria.

```text
https://raw.githubusercontent.com/danielsdian/ColorfulAndConcise/main/Regex/preferred-ptbr.json
```

**Instance limits:** by default AIOStreams allows regex only for trusted users (`REGEX_FILTER_ACCESS`), so a public instance may skip patterns it has not approved. Use the SEL in that case.

<a id="5-pt-br-template-one-import"></a>

### Import the PT-BR template

`Templates/colorful-concise-ptbr.json` applies the PT-BR formatter, the PT-BR ranking (SEL, or the regex list), preferred languages and subtitles, stream type order and the "PT-BR first" sort below. In AIOStreams' template browser, import it from `https://raw.githubusercontent.com/danielsdian/ColorfulAndConcise/main/Templates/colorful-concise-ptbr.json`.

* Your addons are left alone. Each option you keep on **replaces** that field: the formatter (saved formatters included), and the Synced URLs list (a previously linked SEL or regex URL, such as Tamtaro's, has to be added again).
* When the wizard asks for services, tick every one you use: unticked ones are dropped from the configuration.
* Quick filters are a web app setting, so a template cannot install them: import [`quick-filters-ptbr.json`](QuickFilters/quick-filters-ptbr.json) by its raw address as in [Add the quick filters](#add-the-quick-filters).

<a id="6-recommended-profiles-with-tamtaros-complete-sel-setup"></a>

### Recommended profiles (with Tamtaro's Complete SEL Setup)

The PT-BR SEL is meant to sit on top of a general-purpose ranking such as [Tamtaro's Complete SEL Setup](https://github.com/Tam-Taro/SEL-Filtering-and-Sorting), not to replace it.

* **Stacking:** import Tamtaro's template first, then add the PT-BR SEL URL from [Add the PT-BR ranking](#add-the-pt-br-ranking) to **Ranked Stream Expressions → Synced URLs**. After re-importing or updating the template, check that the URL is still there. AIOStreams adds up the scores of every ranked expression a stream matches.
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

<a id="7-mpv-configuration-aiostreams-desktop"></a>

### Set up mpv (AIOStreams Desktop)

1. Copy the files from `mpvconf/alienware/` (including `mpv.conf`, `input.conf`, `scripts/`, and `shaders/`) or `mpvconf/lenovo/` (including `mpv.conf`, `input.conf`, and `shaders/`) into your **AIOStreams Desktop** `mpv` folder (**Settings → Player → mpv → mpv configuration** opens it), replacing the default `mpv.conf` the app creates there.
2. Under **Settings → Player → Video**, keep the built-in **Super resolution** and **Anime upscaling** disabled so they do not conflict with the custom GLSL shader chain.
3. _(NVIDIA Control Panel)_ Set **Monitor Technology = Fixed Refresh** for `aiostreams-desktop.exe` to prevent VRR brightness flicker during 24/25fps cinema playback.

---

## 🎮 mpv Keybindings

### Alienware Profile

`mpvconf/alienware/input.conf` provides instant runtime shader switching and A/B testing without restarting playback. `Ctrl+<digit>` works on any layout. `Ctrl+Shift+<digit>` is bound through the US layout symbols; on ABNT2, `Shift+6` is a dead key, so use `Ctrl+6`.

| Shortcut | Action | Description |
| :---- | :---- | :---- |
| `Ctrl+Shift+1` | **FSRCNNX 16-0-4-1** _(Default)_ | Activates `CfL_Prediction` + `FSRCNNX_x2_16-0-4-1` + `SSimDownscaler`. |
| `Ctrl+Shift+2` | **ArtCNN C4F16** | Switches to `CfL_Prediction` + `ArtCNN_C4F16` + `SSimDownscaler`. |
| `Ctrl+Shift+3` | **ArtCNN C4F32** | Switches to `CfL_Prediction` + `ArtCNN_C4F32` + `SSimDownscaler`. |
| `Ctrl+Shift+5` | **Purist Baseline (A/B)** | Applies `[purist-reference]` (bilinear scaling, no shaders, no deband, no dither). |
| `Ctrl+Shift+6` | **Restore Custom Pipeline** | Restores the active custom shader and post-processing chain. |
| `Ctrl+Shift+7` | **Reset Auto-Fallback** | Restores the optimal shader tier (`Full` or `High FPS`) after a frame-drop downgrade. |
| `Ctrl+Shift+8` | **Toggle Auto-Fallback** | Enables or disables `auto-shader-fallback.lua` runtime monitoring. |
| `Ctrl+Shift+0` | **HDR Diagnostics** | Shows the active tone mapping, target peak, gamma, HDR10+ detection and Dolby Vision profile (confirms `[auto-hdr10plus]`). |

### Lenovo Profile

`mpvconf/lenovo/input.conf` has no shader switching (the Lenovo chain is fixed); the A/B comparison and diagnostics use the same keys as the Alienware profile:

| Shortcut | Action | Description |
| :---- | :---- | :---- |
| `Ctrl+Shift+5` | **Purist Baseline (A/B)** | Applies `[purist-reference]` (no shaders, no deband). |
| `Ctrl+Shift+6` | **Restore Custom Pipeline** | Restores the custom shader and post-processing chain. |
| `Ctrl+Shift+0` | **HDR Diagnostics** | Same overlay as the Alienware profile (confirms `[auto-hdr10plus]`). |

---

## 🔧 Under the Hood

* **AIOStreams Expression Engine:** Combines `{tools.removeLine}`, optional groups (`{? ?}`), and array modifiers (`::pluck`, `::where`, `::unique`, `::lsort`) to keep stream cards compact across mobile and TV interfaces.
* **Adaptive Lua Supervisor (`auto-shader-fallback.lua`):** Tracks `frame-drop-count` deltas outside `2.5s` seek/buffering grace windows, detects `≥48fps` streams via `estimated-vf-fps`, and syncs manual shader switches via `shader-baseline-updated` messages so user-selected chains (`Ctrl+Shift+1/2/3`) remain the active fallback baseline.
* **Automated CI & Changelogs:** Pull Requests and pushes to `main` run `.github/scripts/validate.py` (via `.github/workflows/validate.yml`): text hygiene, JSON syntax and layout, EN/PT-BR formatter parity, SEL tiers, quick filter and badge packs, regex backtracking (ReDoS), YAML, the workflow audit (`zizmor`), CSS syntax, Lua 5.4, GLSL headers, local Markdown links, REUSE licensing and the script tests; pull requests also check DCO sign-off. Meanwhile `*_changelog.md` files are maintained automatically by `.github/workflows/update-changelogs.yml`. Each changelog regenerates every entry pending since it was last updated, so pushes that land before the changelog PR is merged are not lost; to recover missed entries, run the workflow manually via `workflow_dispatch`.

---

## 🙏 Credits & Acknowledgments

* [**marcosviniciusi/trash-guides-ptbr**](https://github.com/marcosviniciusi/trash-guides-ptbr)**:** Primary reference and source dataset for the Brazilian Portuguese release groups, encoders, and fansubs categorized in `SEL/trash-guides-ptbr.json`.
* [**Viren070/AIOStreams**](https://github.com/Viren070/AIOStreams)**:** Core add-on platform, custom formatter engine, and Stream Expression syntax.
* **GLSL shaders (`mpvconf/alienware/shaders/`):** `01_CfL_Prediction.glsl` by [Artoriuz](https://github.com/Artoriuz/glsl-chroma-from-luma-prediction); `02_ArtCNN_C4F32.glsl` / `02_ArtCNN_C4F16.glsl` by [Artoriuz/ArtCNN](https://github.com/Artoriuz/ArtCNN) (João Chrisóstomo and Kacper Michajłow, MIT License); `02_FSRCNNX_x2_16-0-4-1.glsl` by [igv/FSRCNN-TensorFlow](https://github.com/igv/FSRCNN-TensorFlow) (GNU LGPL v3.0); `02_SGSR.glsl` by [agyild](https://gist.github.com/agyild/7715b6b1f38427839d58f80884902cab) (Qualcomm Snapdragon GSR v1, BSD 3-Clause License); `03_SSimDownscaler.glsl` by [igv](https://gist.github.com/igv/36508af3ffc84410fe39761d6969be10), via [iwalton3/default-shader-pack](https://github.com/iwalton3/default-shader-pack/blob/master/shaders/SSimDownscaler.glsl) (GNU LGPL v3.0). Full copyright and license notices are preserved in each shader file header and listed in [`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md).
* [**Inter**](https://github.com/rsms/inter)**:** Typeface by The Inter Project Authors (SIL OFL 1.1), embedded in `CSS Skins/netflix.css`; license in [`CSS Skins/fonts/Inter-OFL.txt`](CSS%20Skins/fonts/Inter-OFL.txt).

---

## 📚 Reference & Agent Architecture

Rules for AI coding assistants (Claude Code, Codex, Copilot, Cursor and Gemini CLI) live in plain `AGENTS.md` files, so every tool reads the same guidance:

* **Root [`AGENTS.md`](AGENTS.md)** — global rules, always loaded.
* **Domain `AGENTS.md` files** — expert knowledge per domain, loaded only when relevant:
  * [`Badges/AGENTS.md`](Badges/AGENTS.md)
  * [`Formatter/AGENTS.md`](Formatter/AGENTS.md)
  * [`SEL/AGENTS.md`](SEL/AGENTS.md)
  * [`Regex/AGENTS.md`](Regex/AGENTS.md)
  * [`QuickFilters/AGENTS.md`](QuickFilters/AGENTS.md)
  * [`CSS Skins/AGENTS.md`](CSS%20Skins/AGENTS.md)
  * [`mpvconf/AGENTS.md`](mpvconf/AGENTS.md)
  * [`Screenshots/AGENTS.md`](Screenshots/AGENTS.md)
* **`.github/instructions/*.instructions.md`** with `applyTo` — domain rules inject only for matching files (Copilot), and `.gemini/settings.json` points Gemini CLI at `AGENTS.md`.
* **`.github/scripts/`** — `validate.py`, the validation used by both CI and local runs (`python .github/scripts/validate.py`; `validate-all.ps1` is a Windows wrapper; in VS Code, **Ctrl+Shift+B**).

The routing table in [`AGENTS.md`](AGENTS.md#4-domain-routing--validation) says which rules to load for each area.

---

## 🤝 Community, Security & Contributing

* **Questions & Show-and-Tell:** [Open an issue](https://github.com/danielsdian/ColorfulAndConcise/issues/new) to ask setup questions, share screenshots, or suggest new PT-BR release groups ([where to get help](SUPPORT.md)).
* **Contributing:** Read our [Contributing Guidelines](CONTRIBUTING.md) and [Code of Conduct](CODE_OF_CONDUCT.md) before opening a Pull Request.
* **Accessibility & Security:** Review our [Accessibility Statement](ACCESSIBILITY.md) and [Security Assurance Case](ASSURANCE_CASE.md), or report vulnerabilities privately via our [Security Policy](SECURITY.md).
* **Governance & Roadmap:** See who maintains the project and how decisions are made in [GOVERNANCE.md](GOVERNANCE.md), and what is planned in the [Roadmap](ROADMAP.md).
* **License:** Original content is distributed under the [MIT License](LICENSE); bundled third-party files keep their own licenses (see [`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md)).

# 🌈 Colorful & Concise — AIOStreams & mpv Suite

[![Validate Repository Files](https://github.com/danielsdian/ColorfulAndConcise/actions/workflows/validate.yml/badge.svg)](https://github.com/danielsdian/ColorfulAndConcise/actions/workflows/validate.yml)
[![CodeQL](https://github.com/danielsdian/ColorfulAndConcise/actions/workflows/codeql.yml/badge.svg)](https://github.com/danielsdian/ColorfulAndConcise/actions/workflows/codeql.yml)
[![OpenSSF Scorecard](https://api.scorecard.dev/projects/github.com/danielsdian/ColorfulAndConcise/badge)](https://scorecard.dev/viewer/?uri=github.com/danielsdian/ColorfulAndConcise)
[![OpenSSF Best Practices](https://www.bestpractices.dev/projects/18074/badge)](https://www.bestpractices.dev/projects/18074)
[![OpenSSF Baseline](https://www.bestpractices.dev/projects/18074/baseline)](https://www.bestpractices.dev/projects/18074)
[![Quality Gate](https://sonarcloud.io/api/project_badges/measure?project=danielsdian_ColorfulAndConcise&metric=alert_status)](https://sonarcloud.io/summary/new_code?id=danielsdian_ColorfulAndConcise)
[![CodeFactor](https://www.codefactor.io/repository/github/danielsdian/colorfulandconcise/badge)](https://www.codefactor.io/repository/github/danielsdian/colorfulandconcise)
[![Codacy](https://app.codacy.com/project/badge/Grade/8e77ec3eb05a4e28b56e2ac682aa5d12)](https://app.codacy.com/gh/danielsdian/ColorfulAndConcise/dashboard)
[![CodeRabbit](https://img.shields.io/coderabbit/prs/github/danielsdian/ColorfulAndConcise?label=CodeRabbit+reviews)](https://coderabbit.ai)
[![License: MIT](https://img.shields.io/badge/License-MIT-crimson.svg)](LICENSE)
[![Update Changelogs](https://github.com/danielsdian/ColorfulAndConcise/actions/workflows/update-changelogs.yml/badge.svg)](https://github.com/danielsdian/ColorfulAndConcise/actions/workflows/update-changelogs.yml)
[![Last Commit](https://img.shields.io/github/last-commit/danielsdian/ColorfulAndConcise?color=blue)](https://github.com/danielsdian/ColorfulAndConcise/commits/main)

**Colorful & Concise** is a high-performance customization and configuration suite for [AIOStreams](https://github.com/Viren070/AIOStreams) and **AIOStreams Desktop (`libmpv`)**.

**Quick links:** [Structure](#-repository-structure) · [Features](#-features) · [CSS skins](#-css-skins) · [Installation](#-installation--setup) · [mpv](docs/mpv.md) · [Credits](#-credits--acknowledgments) · [Contributing](#-community-security--contributing)

---

## 📦 Repository Structure

| Path | Contents |
| :---- | :---- |
| `Formatter/` | AIOStreams formatters: English, PT-BR and emoji-free. |
| `SEL/`, `Regex/` | PT-BR Ranked Stream Expressions and preferred regex list. |
| `QuickFilters/`, `Badges/` | Quick filter and badge packs for the AIOStreams web app. |
| `Templates/` | PT-BR template that sets everything up in one import. |
| `CSS Skins/` | Seven web app skins ([index](CSS%20Skins/README.md)), built from `CSS Skins/src/`. |
| `mpvconf/` | `mpv` / `libmpv` profiles for AIOStreams Desktop. |
| `Screenshots/` | Screenshots and silent videos of each item ([index](Screenshots/README.md)). |
| `docs/` | [Features](docs/features.md), [profiles](docs/profiles.md), [mpv](docs/mpv.md) and [development](docs/development.md). |
| `LICENSE`, `THIRD_PARTY_NOTICES.md`, `LICENSES/` | MIT for original content; third-party origins and licenses. |

---

## ✨ Features

<a id="1-aiostreams-custom-formatters"></a><a id="4-pt-br-release-group-rankings"></a><a id="5-pt-br-quick-filters"></a><a id="badge-packs"></a><a id="6-pt-br-preferred-regex-list"></a><a id="7-hardware-adaptive-mpv--libmpv-pipeline"></a>

* **[Formatters](docs/features.md#aiostreams-custom-formatters):** clean result cards with cache status, PT-BR dub and dual audio, Dolby Vision profile and probed audio tracks, with no repeated tags.
* **[PT-BR rankings](docs/features.md#pt-br-release-group-rankings):** three tiers of release groups, plus points for confirmed PT-BR audio and subtitles.
* **[Quick filters](docs/features.md#quick-filters) and [badge packs](docs/features.md#badge-packs):** one-tap pills and small labels on the version list.
* **[Preferred regex](docs/features.md#pt-br-preferred-regex-list):** PT-BR dual audio and dubs for setups that rank by regex.
* **[CSS skins](CSS%20Skins/README.md):** seven dark themes inspired by streaming services.
* **[mpv profiles](docs/mpv.md):** neural upscaling and HDR handling for an RTX 4070, and a light profile for integrated graphics.

---

## 🎨 CSS Skins

Each skin's look, player, screenshots and **address** are in [`CSS Skins/README.md`](CSS%20Skins/README.md). Click a skin in the table below to go to it.

### Install a skin

The steps are the same for all seven:

1. **Add the stylesheet:** open **Settings → Theme → CSS from the community or an address**, paste the address of [your skin](CSS%20Skins/README.md) and press **Add**. Netflix and Apple TV can also be imported from AIOStreams Community.
2. **Set the palette:** in **Settings → Theme**, choose what the [compatibility guide](#-css-skin-compatibility-guide) lists for your skin. For a **Custom** palette, leave the presets unselected and set **Accent** and **Background**.
3. **Set the catalog shape:** use the primary shape from the same table. AIOStreams shows the shape that the catalog addon sends, so change it in that addon ([AIOMetadata steps](#poster-shape-in-aiometadata)).
4. **Set the navigation:** in **Settings → Interface → Navigation**, set **On wide screens** to **Top tabs**, then **Top bar** to **Bar**.
5. **Update:** when an update is available, click **Update** on the theme page.

> [!TIP]
> If a skin ever hides the page, add `?safe` to the app's address to turn custom CSS off for that visit.

<a id="-css-skin-gallery"></a><a id="2-netflix-inspired-css-skin"></a><a id="2-netflix-css-skin"></a><a id="3-apple-tv-inspired-css-skin"></a><a id="3-apple-tv-css-skin"></a><a id="prime-video-disney-hbo-max-globoplay-and-paramount-css-skins"></a><a id="prime-video-disney-hbo-max-globoplay-and-paramount-skins"></a>

### 🎨 CSS Skin Compatibility Guide

Other combinations still work, but spacing, artwork cropping and accent colors may differ. The skins set their main colors themselves, so the app palette only shows where a skin sets none.

| Skin | App palette (Settings → Theme) | Catalog shape | Navigation |
| :---- | :---- | :---- | :---- |
| [**Netflix**](CSS%20Skins/README.md#netflix) | **Crimson** preset; the skin sets its own `#E50914` on `#141414` background, `#181818`/`#232323` surfaces | **Landscape** on desktop (wide 16:9 cards); **Poster** on mobile (2:3 cards) — both shapes are styled | Top tabs, Top bar: **Bar** |
| [**Apple TV**](CSS%20Skins/README.md#apple-tv) | Custom (no preset): Accent `#1f1f1f`, Background `#050a0d` | **Poster** primary (2:3 cards, generous radius); **Landscape** secondary (wide 3:2 cards) | Top tabs, Top bar: **Bar** |
| [**Prime Video**](CSS%20Skins/README.md#prime-video) | Custom (no preset): Accent `#1a98ff`, Background `#00050d` | **Landscape** primary (16:9); **Poster** on mobile (2:3) | Top tabs, Top bar: **Bar** |
| [**Disney+**](CSS%20Skins/README.md#disney) | Custom (no preset): Accent `#0063e5`, Background `#17171b` | **Landscape** primary (16:9); **Poster** secondary (2:3) | Top tabs, Top bar: **Bar** |
| [**HBO Max**](CSS%20Skins/README.md#hbo-max) | Custom (no preset): Accent `#ffffff`, Background `#000000` | **Poster** primary (2:3); **Landscape** secondary (16:9) | Top tabs, Top bar: **Bar** |
| [**Globoplay**](CSS%20Skins/README.md#globoplay) | Custom (no preset): Accent `#d1022b`, Background `#1f1f1f` | **Poster** primary (2:3); **Landscape** secondary (16:9) | Top tabs, Top bar: **Bar** |
| [**Paramount+**](CSS%20Skins/README.md#paramount) | Custom (no preset): Accent `#0064ff`, Background `#000000` | **Landscape** primary (16:9); **Poster** secondary (2:3) | Top tabs, Top bar: **Bar** |

### Poster shape in AIOMetadata

If your catalogs come from [AIOMetadata](https://github.com/cedya77/aiometadata) (3.3.0 or later), set **Poster Shape** there: **Landscape** for Netflix, Prime Video, Disney+ and Paramount+; **Poster** (the default) for Apple TV, HBO Max and Globoplay.

1. Open your AIOMetadata configuration page and go to **Catalogs**.
2. Tick the catalogs and choose **Landscape Shape** or **Poster Shape** (**Landscape** or **Poster** on a phone). For one catalog, open its settings (gear icon). A merged catalog can also stay on **Match sources**.
3. Save. If it says **Reinstall Required**, or rows keep the old shape, reinstall the addon in AIOStreams.

The shape is the same on every device. The Netflix skin styles both, so pick **Poster** there if you mostly watch on a phone.

---

## 🚀 Installation & Setup

<a id="1-aiostreams-formatter"></a><a id="option-a--aiostreams-community-recommended"></a><a id="option-b--direct-raw-url-github"></a>

### Set up the formatter

In **Formatter → Custom**, import an address below and save, or copy the templates from AIOStreams Community: [English](https://community.aiostreams.org/i/m8f2dqpbgj/colorful-concise) · [Português (PT-BR)](https://community.aiostreams.org/i/7z44r22cb4/colorful-concise-pt-br). [Screenshots](Screenshots/README.md#formatters).

**🇺🇸 English:**

```text
https://raw.githubusercontent.com/danielsdian/ColorfulAndConcise/main/Formatter/Sterzeck_formatter.json
```

**🇧🇷 Português (PT-BR):**

```text
https://raw.githubusercontent.com/danielsdian/ColorfulAndConcise/main/Formatter/Sterzeck_formatter_ptbr.json
```

<a id="4-pt-br-ranked-stream-expressions"></a>

### Add the PT-BR ranking

In **Advanced** mode, open **Filters → Stream Expression → Ranked Stream Expressions → Synced URLs** and add the address below (or import [from Community](https://community.aiostreams.org/i/9agg72ezrp/trash-guides-pt-br-release-groups)). Keep `Stream Expression Score` in your **Sorting** criteria. [Screenshots](Screenshots/sel/trash-guides-ptbr/README.md).

```text
https://raw.githubusercontent.com/danielsdian/ColorfulAndConcise/main/SEL/trash-guides-ptbr.json
```

### Add the quick filters

In the web app, open **Settings → Playback → Versions → Quick filters → Import** and paste one address. The PT-BR tier pills need the PT-BR ranking. Screenshots: [PT-BR](Screenshots/quick-filters/pt-br/README.md) · [English](Screenshots/quick-filters/en/README.md).

**🇧🇷 PT-BR:**

```text
https://raw.githubusercontent.com/danielsdian/ColorfulAndConcise/main/QuickFilters/quick-filters-ptbr.json
```

**🇺🇸 English:**

```text
https://raw.githubusercontent.com/danielsdian/ColorfulAndConcise/main/QuickFilters/quick-filters-en.json
```

### Link the badge packs

In **Settings → Playback → Versions**, link the core pack, and also the add-on for the PT-BR set. Screenshots: [core](Screenshots/badges/core/README.md) · [PT-BR](Screenshots/badges/pt-br/README.md).

**Core (English):**

```text
https://raw.githubusercontent.com/danielsdian/ColorfulAndConcise/main/Badges/colorful-concise-core.json
```

**PT-BR add-on:**

```text
https://raw.githubusercontent.com/danielsdian/ColorfulAndConcise/main/Badges/colorful-concise-ptbr.json
```

### Add the preferred regex list

Only if you rank by regex instead of the PT-BR ranking: in **Advanced** mode, add it under **Filters → Regex → Preferred Regex Patterns** and keep **Regex Patterns** in the sort. Public instances may skip patterns they have not approved. [Screenshots](Screenshots/regex/preferred-ptbr/README.md).

```text
https://raw.githubusercontent.com/danielsdian/ColorfulAndConcise/main/Regex/preferred-ptbr.json
```

<a id="5-pt-br-template-one-import"></a>

### Import the PT-BR template

Sets up the PT-BR formatter, ranking, languages and sort order in AIOStreams' template browser. Your addons are left alone, but each option you keep on **replaces** that field, including a linked SEL such as Tamtaro's. Tick every service you use, and add the quick filters separately. [Screenshots](Screenshots/templates/pt-br/README.md).

```text
https://raw.githubusercontent.com/danielsdian/ColorfulAndConcise/main/Templates/colorful-concise-ptbr.json
```

<a id="6-recommended-profiles-with-tamtaros-complete-sel-setup"></a><a id="7-mpv-configuration-aiostreams-desktop"></a><a id="-mpv-keybindings"></a><a id="alienware-profile"></a><a id="lenovo-profile"></a>

**Next:** [recommended profiles with Tamtaro's SEL](docs/profiles.md) · [mpv setup and keybindings](docs/mpv.md)

---

## 🙏 Credits & Acknowledgments

* [**marcosviniciusi/trash-guides-ptbr**](https://github.com/marcosviniciusi/trash-guides-ptbr)**:** Primary reference and source dataset for the Brazilian Portuguese release groups, encoders, and fansubs categorized in `SEL/trash-guides-ptbr.json`.
* [**thetoadsage/toadformatter**](https://github.com/thetoadsage/toadformatter)**:** Idea for marking forced/SDH subtitles on each language and for the Open Matte tag; no code was copied.
* [**Viren070/AIOStreams**](https://github.com/Viren070/AIOStreams)**:** Core add-on platform, custom formatter engine, and Stream Expression syntax.
* **GLSL shaders (`mpvconf/alienware/shaders/`):** `01_CfL_Prediction.glsl` by [Artoriuz](https://github.com/Artoriuz/glsl-chroma-from-luma-prediction); `02_ArtCNN_C4F32.glsl` / `02_ArtCNN_C4F16.glsl` by [Artoriuz/ArtCNN](https://github.com/Artoriuz/ArtCNN) (João Chrisóstomo and Kacper Michajłow, MIT License); `02_FSRCNNX_x2_16-0-4-1.glsl` by [igv/FSRCNN-TensorFlow](https://github.com/igv/FSRCNN-TensorFlow) (GNU LGPL v3.0); `02_SGSR.glsl` by [agyild](https://gist.github.com/agyild/7715b6b1f38427839d58f80884902cab) (Qualcomm Snapdragon GSR v1, BSD 3-Clause License); `03_SSimDownscaler.glsl` by [igv](https://gist.github.com/igv/36508af3ffc84410fe39761d6969be10), via [iwalton3/default-shader-pack](https://github.com/iwalton3/default-shader-pack/blob/master/shaders/SSimDownscaler.glsl) (GNU LGPL v3.0). Full copyright and license notices are preserved in each shader file header and listed in [`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md).
* [**Inter**](https://github.com/rsms/inter)**:** Typeface by The Inter Project Authors (SIL OFL 1.1), embedded in `CSS Skins/netflix.css`; license in [`CSS Skins/fonts/Inter-OFL.txt`](CSS%20Skins/fonts/Inter-OFL.txt).

---

## 🤝 Community, Security & Contributing

<a id="-under-the-hood"></a><a id="-reference--agent-architecture"></a>

* **Questions & Show-and-Tell:** [Open an issue](https://github.com/danielsdian/ColorfulAndConcise/issues/new) to ask setup questions, share screenshots, or suggest new PT-BR release groups ([where to get help](SUPPORT.md)).
* **Contributing:** Read our [Contributing Guidelines](CONTRIBUTING.md) and [Code of Conduct](CODE_OF_CONDUCT.md) before opening a Pull Request.
* **Accessibility & Security:** Review our [Accessibility Statement](ACCESSIBILITY.md) and [Security Assurance Case](ASSURANCE_CASE.md), or report vulnerabilities privately via our [Security Policy](SECURITY.md).
* **Governance & Roadmap:** See who maintains the project and how decisions are made in [GOVERNANCE.md](GOVERNANCE.md), and what is planned in the [Roadmap](ROADMAP.md).
* **License:** Original content is distributed under the [MIT License](LICENSE); bundled third-party files keep their own licenses (see [`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md)).
* **Development:** [how validation, changelogs and agent rules work](docs/development.md).

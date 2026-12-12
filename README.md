# 🌈 Colorful & Concise — AIOStreams & mpv Suite

[![Validate Repository Files](https://github.com/danielsdian/ColorfulAndConcise/actions/workflows/validate.yml/badge.svg)](https://github.com/danielsdian/ColorfulAndConcise/actions/workflows/validate.yml) [![Update Changelogs](https://github.com/danielsdian/ColorfulAndConcise/actions/workflows/update-changelogs.yml/badge.svg)](https://github.com/danielsdian/ColorfulAndConcise/actions/workflows/update-changelogs.yml) [![License: MIT](https://img.shields.io/badge/License-MIT-crimson.svg)](LICENSE) [![Last Commit](https://img.shields.io/github/last-commit/danielsdian/ColorfulAndConcise?color=blue)](https://github.com/danielsdian/ColorfulAndConcise/commits/main) [![Discussions](https://img.shields.io/github/discussions/danielsdian/ColorfulAndConcise?color=purple)](https://github.com/danielsdian/ColorfulAndConcise/discussions) [![OpenSSF Scorecard](https://api.scorecard.dev/projects/github.com/danielsdian/ColorfulAndConcise/badge)](https://scorecard.dev/viewer/?uri=github.com/danielsdian/ColorfulAndConcise)

**Colorful & Concise** is a high-performance customization and configuration suite for [AIOStreams](https://github.com/Viren070/AIOStreams) and **AIOStreams Desktop (`libmpv`)**.

From decluttering stream metadata, styling web player interfaces, and ranking Brazilian Portuguese release groups to hardware-adaptive neural upscaling and HDR tone-mapping pipelines, this repository provides everything needed for a clean, responsive, and reference-grade streaming setup.

---

## 📦 Repository Structure

| File / Directory | Description |
| :---- | :---- |
| `Formatter/Sterzeck_formatter.json` | Custom AIOStreams stream formatter in **English** ([Changelog](Formatter/Sterzeck_formatter_changelog.md)). |
| `Formatter/Sterzeck_formatter_ptbr.json` | Custom AIOStreams stream formatter localized for **Brazilian Portuguese (PT-BR)** ([Changelog](Formatter/Sterzeck_formatter_ptbr_changelog.md)). |
| `SEL/trash-guides-ptbr.json` | Tiered **Ranked Stream Expressions** prioritizing PT-BR release groups, dual-audio encodes, and fansubs ([Changelog](SEL/trash-guides-ptbr_changelog.md)). |
| `CSS Skins/netflix.css` | Netflix-inspired dark **Crimson** CSS skin for AIOStreams / SELection ([Changelog](CSS%20Skins/netflix_changelog.md)). |
| `CSS Skins/apple-tv.css` | Apple TV-inspired charcoal CSS skin for AIOStreams / SELection ([Changelog](CSS%20Skins/apple-tv_changelog.md)). |
| `mpvconf/alienware/` | Dedicated GPU (`RTX 4070 8GB`) `mpv` / `libmpv` configuration with GLSL shaders, conditional display profiles, and Lua frame-drop supervisor. |
| `mpvconf/lenovo/` | Lightweight `mpv.conf` profile tuned for laptops with integrated graphics. |
| `LICENSE` | MIT License for the repository's original content. |
| `THIRD_PARTY_NOTICES.md`, `LICENSES/` | Origin and license of the bundled third-party files (shaders, embedded Inter font) and their license texts. |

---

## ✨ Features

### 1. AIOStreams Custom Formatters

Transforms raw torrent and Usenet release names into structured, scannable metadata cards. Available in **English** (`Formatter/Sterzeck_formatter.json`) and **Brazilian Portuguese** (`Formatter/Sterzeck_formatter_ptbr.json`).

* **Zero Empty Lines (`{tools.removeLine}`):** Organizes stream information into clean, logical sections without blank-line gaps when tags are absent.
* **Stream Source & Quality Badges:** Displays cached/uncached status (`⚡` / `⏳`), stream protocol (`Debrid`, `Usenet`, `P2P`, `HTTP`, `YouTube`, `Live`), SeaDex rankings (`🥇` / `🥈`), and nSe star ratings.
* **PT-BR Dubbed & Dual-Audio Detection:** Automatically flags dual-audio PT-BR releases (`👥 🇧🇷`) and dubbed-only tracks (`🇧🇷 Só Dublado` / `🇧🇷 Dub Only`), alongside localized special editions, forced/SDH subtitles, full season packs, and NZB health statuses.
* **Dolby Vision Profile:** Shows the probed Dolby Vision profile (`🔷 DV P5` / `DV P7` / `DV P8`) next to the visual tags, so you can tell before playback whether a TV or the `mpv` pipeline handles the stream.
* **Probed Audio & Clean Runtimes:** Extracts real probed audio codec tags (`::pluck('tags')`) with automatic fallback and deduplication (`::unique`), compact runtimes (`1h 47m` / `23m`), binary file sizes (`GiB` / `MiB`), bitrates (`ᴹᵇᵖˢ` / `ᴷᵇᵖˢ`), anime absolute episode numbers (`🌸`), and `<48h` release indicators (`🔥`).

### 2. Netflix-Inspired CSS Skin

Custom dark theme (`CSS Skins/netflix.css`) designed for **AIOStreams / SELection**:

* **Dark Crimson Aesthetic:** Combines deep charcoal surfaces with high-contrast Crimson accents (`#E50914`) for clear visual hierarchy.
* **Netflix-Inspired Layout:** Uses top-tab navigation, landscape catalog rows on desktop and poster rows on mobile, with responsive spacing across viewports. The dark palette pairs best with the **Crimson** app theme.
* **Full-Bleed Hero & Title Artwork:** Artwork fills the rounded hero or title card. When available, the trailer replaces the artwork inside that same area.
* **Typography:** Inter (SIL OFL 1.1) stands in for the proprietary Netflix Sans, with a size adjustment that keeps line wrapping close to the original.
* **Player Styling:** Adds a red timeline, centered title and episode details, clean OSD controls, and unboxed subtitles where the web player supports CSS subtitles.

![Netflix skin: home hero on desktop](CSS%20Skins/Screenshots/Netflix/Netflix%20Desktop%20Hero.jpeg)

<details>
<summary>More Netflix skin screenshots (catalog, title page, player)</summary>

![Netflix skin: catalog rows](CSS%20Skins/Screenshots/Netflix/Netflix%20Desktop%20Catalog.jpeg)
![Netflix skin: title page](CSS%20Skins/Screenshots/Netflix/Netflix%20Desktop%20Title.jpeg)
![Netflix skin: player](CSS%20Skins/Screenshots/Netflix/Netflix%20Desktop%20Player.jpeg)
![Netflix skin: player while buffering](CSS%20Skins/Screenshots/Netflix/Netflix%20Desktop%20Player%20Buffering.jpeg)

</details>

### 3. Apple TV-Inspired CSS Skin

Custom dark theme (`CSS Skins/apple-tv.css`) designed for **AIOStreams / SELection**:

* **Apple TV Navigation:** Centers the app tabs and uses an outlined search field while keeping the native settings and profile controls.
* **Apple TV Palette:** Uses charcoal page surfaces, a black glass navigation bar, bright white controls, and the system font stack. Pairs with a custom app theme (Accent `#1f1f1f`, Background `#050a0d`).
* **Full-Bleed Featured Artwork:** Gives the home hero and title backdrops an edge-to-edge presentation.
* **Rounded Catalog Cards:** Uses generous image corners with poster-shaped rows as the primary layout (wide landscape rows also styled), inspired by the Apple TV catalog.
* **Player Styling:** Keeps the OSD minimal with white playback accents and rounded actions.

### 4. PT-BR Release Group Rankings

Curated **Ranked Stream Expressions** (`SEL/trash-guides-ptbr.json`) adapted from [marcosviniciusi/trash-guides-ptbr](https://github.com/marcosviniciusi/trash-guides-ptbr) and expanded with community indexer data, designed to elevate high-quality Brazilian Portuguese releases and fansubs over low-bitrate web re-encodes:

* **Tier 1 (`Score: 10000`):** Curated Brazilian P2P and private tracker groups, dedicated dual-audio encoders, and established PT-BR anime fansubs (`AlfaHD`, `BiOMA`, `BRHD`, `FileHD`, `MakingOff`, `BJ-Share`, `CapybaraBR`, `MDAN`, `PunchFansub`, `Anbient`, `DarkMahou`, and others).
* **Tier 2 (`Score: 5000`):** Trusted international and multi-language release groups with reliable PT-BR or multi-subtitle support (`ToonsHub`, `Yatogam1`, `Tsundere-Raws`, `Erai-raws`, `SubsPlease`, `EMBER`, `Judas`, `ASW`, `VARYG`).
* **Tier 3 (`Score: 1000`):** Common public web re-encodes (`BLudV`, `Wolverdon`, `LaPumia`, `Comando`, `Brazukas`, `StarckFilmes`, etc.), kept accessible as a fallback without outranking higher-tier sources.

### 5. Hardware-Adaptive mpv / libmpv Pipeline

Complete `mpv` configuration profiles tailored for **AIOStreams Desktop** (`0.26.1+` / `libmpv` + `mpv 0.42.0-dev`):

* **`mpvconf/alienware/` (Dedicated GPU — RTX 4070 8GB):**
  * **Default GLSL Chain:** `01_CfL_Prediction.glsl` (Chroma from Luma) → `02_FSRCNNX_x2_16-0-4-1.glsl` (neural luma upscaling) → `03_SSimDownscaler.glsl` (perceptual downscaling), backed by `ewa_lanczos4sharpest` residual scaling and `burkes` 8-bit error-diffusion dithering.
  * **Dynamic Performance Guard (`auto-shader-fallback.lua`):** Monitors frame drops outside seek/buffering grace windows and automatically steps down shader complexity (`Full` → `ArtCNN C4F16` → `SGSR + Spline36` → `CfL Only`), while switching to a lightweight pipeline on `≥48fps` streams.
  * **Multi-Display Conditional Profiles:** Automatically adapts tone-mapping and audio output across internal QHD+ 240Hz HDR panels, external 1080p SDR monitors (`[philips-236v4-hdr-to-sdr]`), dynamic HDR10+ metadata (`[auto-hdr10plus]`), and 4K 120Hz HDR/SDR TVs (`[lg-tv-hdr-atmos]` / `[lg-tv-sdr]`).
* **`mpvconf/lenovo/` (Integrated GPU / Lightweight):**
  * Streamlined `mpv.conf` tuned for lower-power laptops without heavy neural shader overhead.
* **Third-Party GLSL Shader Credits (`mpvconf/alienware/shaders/`):**
  * `01_CfL_Prediction.glsl` — Chroma-from-Luma prediction shader by **Artoriuz** ([Artoriuz/glsl-chroma-from-luma-prediction](https://github.com/Artoriuz/glsl-chroma-from-luma-prediction)).
  * `02_ArtCNN_C4F32.glsl` (and `02_ArtCNN_C4F16.glsl`) — ArtCNN upscaling shaders by **Artoriuz** (João Chrisóstomo) and **Kacper Michajłow** ([Artoriuz/ArtCNN](https://github.com/Artoriuz/ArtCNN)), distributed under the MIT License (see the header of each shader file for the full license text).
  * `02_FSRCNNX_x2_16-0-4-1.glsl` — FSRCNNX neural upscaling shader by **igv** ([igv/FSRCNN-TensorFlow](https://github.com/igv/FSRCNN-TensorFlow)), distributed under the GNU Lesser General Public License v3.0 (notice in the shader header; full text in [`LICENSES/LGPL-3.0-or-later.txt`](LICENSES/LGPL-3.0-or-later.txt)).
  * `02_SGSR.glsl` — Qualcomm Snapdragon Game Super Resolution (GSR) v1 for mpv by **agyild** ([agyild's Gist](https://gist.github.com/agyild/7715b6b1f38427839d58f80884902cab)), distributed under the BSD 3-Clause License (Qualcomm Innovation Center; full text in [`LICENSES/BSD-3-Clause.txt`](LICENSES/BSD-3-Clause.txt)).
  * `03_SSimDownscaler.glsl` — SSimDownscaler perceptual downscaling shader by **igv** ([gist](https://gist.github.com/igv/36508af3ffc84410fe39761d6969be10)), as packaged in **iwalton3/default-shader-pack** ([SSimDownscaler.glsl](https://github.com/iwalton3/default-shader-pack/blob/master/shaders/SSimDownscaler.glsl)), distributed under the GNU Lesser General Public License v3.0 (full text in [`LICENSES/LGPL-3.0-or-later.txt`](LICENSES/LGPL-3.0-or-later.txt)).
  * Every bundled third-party file, with its copyright holder: [`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md).

---

## 🎨 CSS Skin Compatibility Guide

Each skin is tuned for a specific AIOStreams app palette and catalog card shape. Using the recommended combination below gives the closest match to the real service; other combinations still work, but spacing, artwork cropping, and accent colors may diverge.

| Skin | App palette (Settings → Theme) | Catalog shape | Navigation |
| :---- | :---- | :---- | :---- |
| **Netflix** (`CSS Skins/netflix.css`) | **Crimson** preset (`#E50914`) on `#141414` background, `#181818`/`#232323` surfaces | **Landscape** on desktop (wide 16:9 cards); **Poster** on mobile (2:3 cards) — both shapes are styled | Top tabs, Top bar: **Bar** |
| **Apple TV** (`CSS Skins/apple-tv.css`) | Custom (no preset): Accent `#1f1f1f`, Background `#050a0d` | **Poster** primary (2:3 cards, generous radius); **Landscape** secondary (wide 3:2 cards) | Top tabs, Top bar: **Bar** |
| _Future skins (Prime Video, HBO/Max, …)_ | _Record the exact preset or custom Accent/Background hex values used for validation_ | _Record the primary shape from the service references (poster vs. landscape) and any secondary shape_ | _Top tabs, Top bar: Bar (unless the service uses another pattern)_ |

**How to choose:**

* **Palette:** open **Settings → Theme** and pick the palette listed for your skin. The skin's CSS variables (`--brand`, `--background`, `--paper`) are tuned to that palette — e.g. Netflix expects the **Crimson** preset (red `#E50914`), while Apple TV uses a **custom** setup with Accent `#1f1f1f` and Background `#050a0d` (no preset selected).
* **Catalog shape:** match the primary shape in the table — **Landscape** for Netflix on desktop, **Poster** for Netflix on mobile and for Apple TV. The skins also style the secondary shape, but artwork cropping and row density follow the primary reference.
* **Navigation:** set **Settings → Interface → Navigation → On wide screens** to **Top tabs**, then **Top bar** to **Bar** for every skin.

When a new skin is added, extend this table with its palette, catalog shape, and navigation instead of guessing — and mirror the same row in [`CSS Skins/AGENTS.md`](CSS%20Skins/AGENTS.md).

---

## 🚀 Installation & Setup

### 1. AIOStreams Formatter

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

### 2. Netflix CSS Skin

1. Open the [Netflix Theme on AIOStreams Community](https://community.aiostreams.org/i/ghdgxvxa9c/netflix-theme), or add the stylesheet URL through **Settings → Theme → CSS from the community / URL**:

   ```text
   https://raw.githubusercontent.com/danielsdian/ColorfulAndConcise/main/CSS%20Skins/netflix.css
   ```

2. If prompted, click **Keep** within 15 seconds. Add `?safe` to the URL to bypass the confirmation.
3. For the closest match, open **Settings → Interface → Navigation**, set **On wide screens** to **Top tabs**, then set **Top bar** to **Bar**. Choose the **Crimson** palette and **Landscape** catalogs on desktop (**Poster** on mobile) — see the [CSS Skin Compatibility Guide](#-css-skin-compatibility-guide).
4. When a linked Community update is available, click **Update** on the theme page.

### 3. Apple TV CSS Skin

In **AIOStreams**, open **Settings → Theme → CSS from the community / URL** and add the stylesheet URL:

```text
https://raw.githubusercontent.com/danielsdian/ColorfulAndConcise/main/CSS%20Skins/apple-tv.css
```

1. If prompted, click **Keep** within 15 seconds. Add `?safe` to the URL to bypass the confirmation.
2. For the closest match, open **Settings → Interface → Navigation**, set **On wide screens** to **Top tabs**, then set **Top bar** to **Bar**. In **Settings → Theme**, leave the presets unselected and set **Accent** to `#1f1f1f` and **Background** to `#050a0d`; use **Poster** catalogs (see the [CSS Skin Compatibility Guide](#-css-skin-compatibility-guide)).
3. When a linked CSS update is available, click **Update** on the theme page.

### 4. PT-BR Ranked Stream Expressions

1. In **AIOStreams**, navigate to **Filters → Stream Expressions → Ranked Stream Expressions** (or **Synced URLs**).
2. Search for **TRaSH Guides PT-BR (Release Groups)** on **AIOStreams Community** or add the raw GitHub URL below to keep the PT-BR release group rankings automatically synced:

   ```text
   https://raw.githubusercontent.com/danielsdian/ColorfulAndConcise/main/SEL/trash-guides-ptbr.json
   ```

3. Ensure `Stream Expression Score` is enabled in your **Sorting** criteria, then save your configuration.

### 5. mpv Configuration (AIOStreams Desktop)

1. Copy the files from `mpvconf/alienware/` (including `mpv.conf`, `input.conf`, `scripts/`, and `shaders/`) or `mpvconf/lenovo/` (including `mpv.conf`, `input.conf`, and `shaders/`) into your **AIOStreams Desktop** `mpv` configuration directory.
2. In **AIOStreams Desktop Settings**, keep built-in **Super Resolution** and **Anime upscaling** disabled so they do not conflict with the custom GLSL shader chain.
3. _(NVIDIA Control Panel)_ Set **Monitor Technology = Fixed Refresh** for `aiostreams-desktop.exe` to prevent VRR brightness flicker during 24/25fps cinema playback.

---

## 🎮 mpv Keybindings

### Alienware Profile

`mpvconf/alienware/input.conf` provides instant runtime shader switching and A/B testing without restarting playback:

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
* **Automated CI & Changelogs:** Pull Requests and pushes to `main` are automatically validated for JSON syntax, duplicate keys, and YAML structure via `.github/workflows/validate.yml`, while `*_changelog.md` files are maintained automatically by `.github/workflows/update-changelogs.yml`. Each changelog regenerates every entry pending since it was last updated, so pushes that land before the changelog PR is merged are not lost; to recover missed entries, run the workflow manually via `workflow_dispatch`.

---

## 🙏 Credits & Acknowledgments

* [**marcosviniciusi/trash-guides-ptbr**](https://github.com/marcosviniciusi/trash-guides-ptbr)**:** Primary reference and source dataset for the Brazilian Portuguese release groups, encoders, and fansubs categorized in `SEL/trash-guides-ptbr.json`.
* [**Viren070/AIOStreams**](https://github.com/Viren070/AIOStreams)**:** Core add-on platform, custom formatter engine, and Stream Expression syntax.
* **GLSL shaders (`mpvconf/alienware/shaders/`):** `01_CfL_Prediction.glsl` by [Artoriuz](https://github.com/Artoriuz/glsl-chroma-from-luma-prediction); `02_ArtCNN_C4F32.glsl` / `02_ArtCNN_C4F16.glsl` by [Artoriuz/ArtCNN](https://github.com/Artoriuz/ArtCNN) (João Chrisóstomo and Kacper Michajłow, MIT License); `02_FSRCNNX_x2_16-0-4-1.glsl` by [igv/FSRCNN-TensorFlow](https://github.com/igv/FSRCNN-TensorFlow) (GNU LGPL v3.0); `02_SGSR.glsl` by [agyild](https://gist.github.com/agyild/7715b6b1f38427839d58f80884902cab) (Qualcomm Snapdragon GSR v1, BSD 3-Clause License); `03_SSimDownscaler.glsl` by [igv](https://gist.github.com/igv/36508af3ffc84410fe39761d6969be10), via [iwalton3/default-shader-pack](https://github.com/iwalton3/default-shader-pack/blob/master/shaders/SSimDownscaler.glsl) (GNU LGPL v3.0). Full copyright and license notices are preserved in each shader file header and listed in [`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md).
* [**Inter**](https://github.com/rsms/inter)**:** Typeface by The Inter Project Authors (SIL OFL 1.1), embedded in `CSS Skins/netflix.css`; license in [`CSS Skins/fonts/Inter-OFL.txt`](CSS%20Skins/fonts/Inter-OFL.txt).

---

## 📚 Reference & Agent Architecture

This repository uses a modular agent architecture optimized for free-tier AI models (Codex, Copilot, OpenRouter Free):

* **Root `AGENTS.md`** — Global rules always loaded
* **Domain `AGENTS.md` files** — Expert knowledge per domain, loaded only when relevant:
  * [`Formatter/AGENTS.md`](Formatter/AGENTS.md)
  * [`SEL/AGENTS.md`](SEL/AGENTS.md)
  * [`CSS Skins/AGENTS.md`](CSS%20Skins/AGENTS.md)
  * [`mpvconf/AGENTS.md`](mpvconf/AGENTS.md)
* **`.github/instructions/*.instructions.md`** with `applyTo` — Domain rules inject only for matching files
* **`.github/scripts/`** — `validate.py`, the validation used by both CI and local runs (`python .github/scripts/validate.py`; `validate-all.ps1` is a Windows wrapper; in VS Code, **Ctrl+Shift+B**)

See [Domain Routing Guide](.github/instructions/domain-routing.instructions.md) for how to engage expert agents selectively.

---

## 🤝 Community, Security & Contributing

* **Questions & Show-and-Tell:** Join [GitHub Discussions](https://github.com/danielsdian/ColorfulAndConcise/discussions) to ask setup questions, share screenshots, or suggest new PT-BR release groups ([where to get help](SUPPORT.md)).
* **Contributing:** Read our [Contributing Guidelines](CONTRIBUTING.md) and [Code of Conduct](CODE_OF_CONDUCT.md) before opening a Pull Request.
* **Accessibility & Security:** Review our [Accessibility Statement](ACCESSIBILITY.md) or report vulnerabilities privately via our [Security Policy](SECURITY.md).
* **AI Coding Assistants:** [`AGENTS.md`](AGENTS.md) and one `AGENTS.md` per folder hold the rules for Claude Code, Codex, Copilot, Cursor and Gemini CLI (via `.gemini/settings.json`).
* **License:** Original content is distributed under the [MIT License](LICENSE); bundled third-party files keep their own licenses (see [`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md)).

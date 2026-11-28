# 🌈 Colorful & Concise: Ultimate AIOStreams, Nuvio & mpv Config

Welcome to **Colorful & Concise**, a complete, high-performance configuration suite for [AIOStreams](https://github.com/Viren070/AIOStreams), [Nuvio](https://github.com/NuvioMedia/NuvioMobile), and **AIOStreams Desktop (`libmpv`)**.

From decluttering stream lists and ranking Brazilian Portuguese release groups to hardware-adaptive neural upscaling and tone-mapping pipelines, this repository provides everything needed for a clean, responsive, and reference-grade streaming setup.

## 📑 Table of Contents

* [Features](#-features)
  * [1. The Ultimate Nuvio Badges (`Sterzeck_badge.json`)](#️-1-the-ultimate-nuvio-badges-sterzeck_badgejson)
  * [2. AIOStreams Formatter (English & PT-BR)](#-2-aiostreams-formatter-english--pt-br)
  * [3. PT-BR Release Group Rankings (`trash-guides-ptbr.json`)](#-3-pt-br-release-group-rankings-trash-guides-ptbrjson)
  * [4. Hardware-Adaptive mpv / libmpv Pipeline (`mpvconf/`)](#️-4-hardware-adaptive-mpv--libmpv-pipeline-mpvconf)
* [Installation Instructions](#️-installation-instructions)
  * [Installing the Nuvio Badges](#installing-the-nuvio-badges)
  * [Installing the AIOStreams Formatter](#installing-the-aiostreams-formatter)
  * [Importing the PT-BR Ranked Stream Expressions](#importing-the-pt-br-ranked-stream-expressions)
  * [Setting Up the mpv Configuration (AIOStreams Desktop)](#setting-up-the-mpv-configuration-aiostreams-desktop)
* [mpv Keybindings & Shader Pipeline (`alienware/`)](#-mpv-keybindings--shader-pipeline-alienware)
* [Under the Hood (For Regex & Shader Nerds)](#️-under-the-hood-for-regex--shader-nerds)
* [Contributing](#-contributing)

---

## ✨ Features

### 🛡️ 1. The Ultimate Nuvio Badges (`Sterzeck_badge.json`)

The Nuvio badge configuration is powered by a custom-built, bulletproof Regex engine designed to be 100% crash-proof and extremely fast.

* **Airtight Hierarchy (No Double Badges):** If a superior format is detected, lower-tier formats are instantly suppressed to save screen space. *(Example: If a file is 4K, the 1080p badge hides. If a file has TrueHD, the DD+ badge hides).*
* **Bulletproof Boundaries:** Captures tags flawlessly whether the ripper used spaces, dots, underscores, or brackets (e.g., `[1080p]`, `.HEVC.`, `_DTS-HD_`).
* **Sticky Audio Tags:** Perfectly parses audio codecs that are directly attached to their channel numbers (e.g., `DDP5.1`, `AAC2.0`).
* **Aesthetic Polish:** Custom-designed image badges and official brand hex colors for streaming platforms (Netflix Red, Prime Blue, Max Purple, etc.).

### 🍿 2. AIOStreams Formatter (English & PT-BR)

Transforms raw, ugly torrent names into a neat, easily scannable format optimized with advanced AIOStreams features. Available in both **English** (`Sterzeck_formatter.json`) and **Brazilian Portuguese** (`Sterzeck_formatter_ptbr.json`).

* **Multi-Language Support:** Full localization for Brazilian Portuguese users (translating tags like *Season Pack*, *Dubbed*, *Forced*, and NZB health statuses) while keeping universal scene terms intact.
* **Emoji Integration:** Uses intuitive emojis to quickly identify video quality, audio codecs, file size, and release groups.
* **Clean Layout & Minimal Runtimes:** Organizes stream data into logical lines and strips unnecessary seconds from runtimes (e.g., displaying `1h 47m` or `23m`) to reduce visual clutter.
* **Anime & Absolute Numbering Support:** Automatically detects anime releases (`🌸`) and translates standard Western episode strings into precise Japanese absolute episode numbers.
* **Real Audio Probing & Fallbacks:** Pulls actual probed audio tags (`TrueHD`, `DD+`, etc.) directly from media info with smart fallbacks and duplicate removal (`::unique`).
* **Precise Storage & Smart Badging:** Displays file sizes in accurate binary format (`GiB`/`MiB`), alongside dynamic indicators like `🔥` (<48h releases) and `✅ Proper` fixes.

### 🇧🇷 3. PT-BR Release Group Rankings (`trash-guides-ptbr.json`)

Curated **Ranked Stream Expressions** designed for AIOStreams to prioritize high-quality Brazilian Portuguese releases, dual-audio encodes, and fansubs over low-bitrate re-encodes.

* **Tier 1 (`Score: 10000`):** Curated Brazilian P2P/private tracker groups, dedicated dual-audio encoders, and established PT-BR anime fansubs (e.g., `AlfaHD`, `BiOMA`, `BRHD`, `FileHD`, `MDAN`, `PunchFansub`, `Anbient`, `DarkMahou`, `CapybaraBR`, `MakingOff`, `BJ-Share`).
* **Tier 2 (`Score: 5000`):** Trusted multi-language and international anime release groups with reliable PT-BR/multi-sub tracks (e.g., `ToonsHub`, `Erai-raws`, `SubsPlease`, `EMBER`, `Judas`, `VARYG`).
* **Tier 3 (`Score: 1000`):** Common public web re-encodes and watermarked/compressed releases (`BLudV`, `Wolverdon`, `Comando`, `Lapumia`, etc.), ensuring they remain accessible when needed without outranking higher-quality sources.

### 🖥️ 4. Hardware-Adaptive mpv / libmpv Pipeline (`mpvconf/`)

Complete `mpv` configuration profiles tailored for **AIOStreams Desktop** (`0.26.1+` / `libmpv` + `mpv 0.42.0-dev`), split into two hardware tiers:

* **`mpvconf/alienware/` (Enthusiast / Dedicated GPU — RTX 4070 8GB):**
  * **Live-Action Default GLSL Chain:** `01_CfL_Prediction.glsl` (Chroma from Luma) → `02_FSRCNNX_x2_16-0-4-1.glsl` (neural luma upscaling) → `03_SSimDownscaler.glsl` (perceptual downscaling), backed by `ewa_lanczos4sharpest` residual scaling and `burkes` 8-bit error-diffusion dithering.
  * **Dynamic Performance Guard (`auto-shader-fallback.lua`):** Real-time frame-drop monitor that automatically steps down shader and scaler complexity (`Full` → `ArtCNN C4F16` → `SGSR + Spline36` → `CfL Only`) if frame drops occur, and switches automatically to a lightweight pipeline on `≥48fps` streams.
  * **Multi-Display Conditional Profiles:** Automatic switching between the integrated 300-nit QHD+ 240Hz panel (`spline` HDR tone-mapping), external 250-nit 1080p monitors (`[philips-236v4-hdr-to-sdr]`), ST 2094-40 dynamic HDR10+ metadata (`[auto-hdr10plus]`), and 4K 120Hz HDR/SDR TVs (`[lg-tv-hdr-atmos]` / `[lg-tv-sdr]`).
* **`mpvconf/lenovo/` (Lightweight / Integrated GPU):**
  * Optimized `mpv.conf` tuned for lower-power laptops and integrated graphics without heavy neural shader overhead.

---

## ⚙️ Installation Instructions

### Installing the Nuvio Badges

1. Open your Nuvio Dashboard.
2. Navigate to **Settings** > **Badges**.
3. Look for the **Import/Export** section.
4. Paste the raw URL of the `Sterzeck_badge.json` file below to import it:

```text
[https://raw.githubusercontent.com/danielsdian/ColorfulAndConcise/main/Sterzeck_badge.json](https://raw.githubusercontent.com/danielsdian/ColorfulAndConcise/main/Sterzeck_badge.json)

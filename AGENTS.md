# Repository Guidelines for AI Agents

This file defines architecture rules, conventions, and guardrails for AI coding assistants working in `danielsdian/ColorfulAndConcise`.

## 1. Scope & Retired Components

- **Active Modules:**
  - `Sterzeck_formatter.json` & `Sterzeck_formatter_ptbr.json` (AIOStreams custom stream formatters)
  - `trash-guides-ptbr.json` (PT-BR release group Ranked Stream Expressions)
  - `CSS Skins/netflix.css` (Dark Crimson theme for AIOStreams / SELection)
  - `mpvconf/alienware/` & `mpvconf/lenovo/` (`mpv` / `libmpv` profiles, GLSL shaders, and Lua scripts)
- **Retired Components (DO NOT RE-ADD):**
  - **Nuvio** and **`Sterzeck_badge.json`** have been permanently removed from this repository. Never mention Nuvio or `Sterzeck_badge.json` in code, documentation, issue templates, or commit messages.

## 2. Upstream Documentation (AIOStreams & mpv)

- Viren maintains the full official AIOStreams documentation at <https://aiostreams.org/>. Consult it before changing AIOStreams formatters or the CSS skin — do not guess syntax, selectors, or web-app behavior.
- Key references:
  - Introduction / getting started: <https://aiostreams.org/getting-started/>
  - Web app themes and custom CSS: <https://aiostreams.org/reference/web-app-css/>
- The official mpv manual is at <https://mpv.io/manual/stable/>. Consult it before changing `mpvconf/` (`mpv.conf`, `input.conf`, Lua scripts, GLSL shaders) — do not guess option names, profile syntax, or shader hooks.
- Key mpv references:
  - Options & profiles (`profile-cond`, `profile-restore`, `glsl-shaders`): <https://mpv.io/manual/stable/#options>
  - Lua scripting (`mp.*` API used by `scripts/auto-shader-fallback.lua`): <https://mpv.io/manual/stable/#lua-scripting>
  - GLSL shaders (user shaders, hooks, `HOOKED`/`BIND`/`DESC`): <https://mpv.io/manual/stable/#glsl-user-shaders>
- The bundled GLSL shaders are third-party (CfL Prediction & ArtCNN by João Chrisóstomo, FSRCNNX by igv, SGSR by Qualcomm/agyild, SSimDownscaler). Their headers carry license/attribution — preserve them; treat the mpv GLSL user-shader docs above as their format reference.

## 3. Automated Files (Do Not Edit Manually)

- Never modify `*_changelog.md` files (`Sterzeck_formatter_changelog.md`, `Sterzeck_formatter_ptbr_changelog.md`, `trash-guides-ptbr_changelog.md`, `CSS Skins/netflix_changelog.md`).
- Changelogs are generated automatically by `.github/workflows/update-changelogs.yml` on push to `main`.

## 4. Domain-Specific Rules

### AIOStreams Formatters (`Sterzeck_formatter*.json`)
- Preserve AIOStreams expression syntax (`{tools.removeLine}`, optional groups `{? ?}`, array modifiers `::pluck`, `::where`, `::unique`, `::lsort`).
- Keep structural and feature parity between English (`Sterzeck_formatter.json`) and Brazilian Portuguese (`Sterzeck_formatter_ptbr.json`) whenever adding or modifying tags.
- Ensure valid UTF-8 JSON with 2-space indentation and zero duplicate keys (enforced by `.github/workflows/validate.yml`).

### PT-BR Release Group Rankings (`trash-guides-ptbr.json`)
- Maintain the 3-tier scoring hierarchy:
  - **Tier 1 (`10000`):** Curated Brazilian P2P/private tracker groups, dual-audio encoders, and PT-BR anime fansubs.
  - **Tier 2 (`5000`):** Trusted international/multi-language release groups with reliable PT-BR support.
  - **Tier 3 (`1000`):** Common public web re-encodes kept as fallback.
- Anchor regex patterns carefully so release group tags do not falsely match movie/show titles.

### Netflix CSS Skin (`CSS Skins/netflix.css`)
- Design targets AIOStreams / SELection with **`top-tabs`** navigation and a dark **Crimson (`#E50914`)** palette.
- Verify selector specificity and avoid clipping interactive controls on both desktop and mobile viewports.

### mpv / libmpv Profiles (`mpvconf/`)
- Consult the official mpv manual (<https://mpv.io/manual/stable/>) before changing options, conditional profiles, or shaders (see §2) — do not guess option names or values.
- **`mpvconf/alienware/`:** Tuned for dedicated GPU (`RTX 4070 8GB`, `vo=gpu-next`, `gpu-api=d3d11`), custom GLSL shader chain (`01_CfL_Prediction.glsl` → `02_FSRCNNX_x2_16-0-4-1.glsl` → `03_SSimDownscaler.glsl`), multi-display conditional profiles, and `scripts/auto-shader-fallback.lua`.
- **`mpvconf/lenovo/`:** Keep lightweight for integrated graphics without heavy neural shader overhead.
- All `.lua` scripts must compile cleanly under **Lua 5.4** (`luac -p`).

## 5. Formatting & CI Checks

- Respect `.editorconfig` and `.gitattributes`: always use **UTF-8**, **`LF` (`\n`)** line endings, 2-space indentation (4 spaces for `.lua`), and trailing newline.
- Markdown files (`.md`) must follow `markdownlint` conventions (fenced code blocks with language tags, `< >` around bare URLs, blank lines around lists and headings).
- All changes must pass `.github/workflows/validate.yml` (`Validate JSON & YAML`, including JSON duplicate-key checks and Lua 5.4 syntax validation).

# Repository Guidelines for AI Agents

This file defines architecture rules, conventions, and guardrails for AI coding assistants working in `danielsdian/ColorfulAndConcise`.

## 1. Scope & Retired Components

- **Active Modules:**
  - `Sterzeck_formatter.json` & `Sterzeck_formatter_ptbr.json` (AIOStreams custom stream formatters)
  - `trash-guides-ptbr.json` (PT-BR release group Ranked Stream Expressions)
  - `CSS Skins/netflix.css` (Dark Crimson theme for AIOStreams / SELection)
  - `CSS Skins/References/` (reference screenshots of the real services, e.g. `References/Netflix/` — visual targets for the skins)
  - `mpvconf/alienware/` & `mpvconf/lenovo/` (`mpv` / `libmpv` profiles, GLSL shaders, and Lua scripts)
- **Planned Expansion:** new CSS skins emulating other streaming services — **Prime Video, HBO (Max), Apple TV+**, and similar — each faithful to its real UI, with reference screenshots under `CSS Skins/References/<service>/`. Follow the same rules as the Netflix skin (§4).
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
- **Goal: emulate the real Netflix UI as faithfully as possible** — palette (`#141414` background, `#181818/#232323` surfaces, `#E50914` red), typography, hero, rows/cards, title page, player/OSD, and dialogs should match Netflix's look and behavior, not merely "look dark". When in doubt, compare against Netflix itself and prefer the Netflix-faithful choice over a generic dark theme.
- Design targets AIOStreams / SELection with **`top-tabs`** navigation (Top bar style: **Bar**) and a dark **Crimson (`#E50914`)** palette.
- Verify selector specificity and avoid clipping interactive controls on both desktop and mobile viewports.
- The Netflix Sans font is embedded directly in `CSS Skins/netflix.css` as Base64 `@font-face` data for weights **400, 500, 700 and 900**. Keep these declarations before the rest of the stylesheet and keep `--nflx-font` pointed at `"Netflix Sans"`. The CSS is self-contained at runtime; do not add a filesystem font URL or duplicate the embedded faces.
- Only add or replace embedded font files when the license explicitly permits web embedding and redistribution with this repository. Preserve the licensed source files/terms when available. Do not embed `NetflixSans-Icon.ttf`, change `[data-ui="brand-logo"]`, or otherwise replace the original AIOStreams logo with Netflix branding.
- When reviewing typography changes, inject the CSS in Edge and verify that `document.fonts` loads weights 400, 500, 700 and 900. Confirm the computed page font uses `"Netflix Sans"`, then compare typography and wrapping against the Netflix references on desktop and mobile.
- Before live validation in SELection (see §6), open Settings → Interface → Navigation and set **On wide screens** to **Top tabs**, then **Top bar** to **Bar**. The Top bar choice appears after selecting Top tabs. This preference is kept on the device, so use the designated test browser/profile and avoid changing the maintainer's normal profile when possible.
- Validate changes live in the SELection web app before considering them done.
- **Visual comparison:** reference screenshots of the real Netflix UI live in `CSS Skins/References/Netflix/`. When validating, capture SELection screenshots (skin injected, saved under `%TEMP%` per §5) and compare them side-by-side with those references — palette, hero treatment, card shape/radius, typography, spacing, and player/OSD. Report concrete divergences (e.g. hero corner radius, button shape) rather than a generic "looks close".

### mpv / libmpv Profiles (`mpvconf/`)
- Consult the official mpv manual (<https://mpv.io/manual/stable/>) before changing options, conditional profiles, or shaders (see §2) — do not guess option names or values.
- **`mpvconf/alienware/`:** Tuned for dedicated GPU (`RTX 4070 8GB`, `vo=gpu-next`, `gpu-api=d3d11`), custom GLSL shader chain (`01_CfL_Prediction.glsl` → `02_FSRCNNX_x2_16-0-4-1.glsl` → `03_SSimDownscaler.glsl`), multi-display conditional profiles, and `scripts/auto-shader-fallback.lua`.
- **`mpvconf/lenovo/`:** Keep lightweight for integrated graphics without heavy neural shader overhead.
- All `.lua` scripts must compile cleanly under **Lua 5.4** (`luac -p`).

## 5. VS Code Setup — OpenRouter Free Auto-Router & Test Prerequisites

> **Portability goal:** this setup must be reproducible on the maintainer's other machine ("VS Code at home") from this section alone — same OpenRouter model, same Playwright/Edge test stack, same extensions. Keep machine-specific values (paths, profile dirs) parameterized or clearly marked as examples, and never commit secrets.

### OpenRouter Free Auto-Router (`openrouter/free`)

- The free auto-router model is **`openrouter/free`** on OpenRouter's OpenAI-compatible API: `POST https://openrouter.ai/api/v1/chat/completions` with header `Authorization: Bearer $OPENROUTER_API_KEY`. Model page: <https://openrouter.ai/openrouter/free>; create a key at <https://openrouter.ai/settings/keys>. Never commit the key — keep it in the environment variable `OPENROUTER_API_KEY` (user/machine scope) or in VS Code's secret storage.
- **VS Code (Copilot Chat custom endpoint):** open the model picker in Copilot Chat → **Manage Models… / Configure Custom Endpoint** (customendpoint provider) → set the endpoint to `https://openrouter.ai/api/v1` and the model id to `openrouter/free`, then select it as the chat model. Equivalent manual config (User `settings.json`, not committed): `"chat.customEndpoint": { "openrouter": { "url": "https://openrouter.ai/api/v1", "apiKey": "${env:OPENROUTER_API_KEY}", "models": ["openrouter/free"] } }` — exact key names vary by VS Code/Copilot version; prefer the model-picker UI and verify with a test prompt. Do not hard-code keys in workspace `.vscode/settings.json`.
- Notes: `openrouter/free` routes each request to an available free model (no fixed model, no own price); expect variable latency/quality and possible `429` rate limits — retry with backoff. It is not available via EU in-region routing.

### Prerequisites for live UI tests (Playwright + Edge)

- **Microsoft Edge** must be installed (this machine: `C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe`). Chrome is **not** required — the Playwright MCP is configured for Edge in [`.mcp.json`](./.mcp.json) (`--browser msedge`); without that flag it looks for Chrome and fails. If Edge is missing, install it before running browser tests.
- **Node.js LTS + npm** (for `npx playwright` / `@playwright/mcp`): verify with `node --version` and `npm --version`. If missing, install Node.js LTS from <https://nodejs.org/>.
- **Playwright MCP server:** declared in [`.mcp.json`](./.mcp.json) (`npx -y @playwright/mcp@latest --browser msedge --user-data-dir C:\Users\danie\.playwright-mcp-profile`). The persistent profile keeps the Authelia/Jellyfin login between runs — do not delete it casually. After editing `.mcp.json`, restart the MCP server / reload the window for the change to take effect.
- **Playwright npm package (ad-hoc scripts):** `npm install --no-save playwright` in the repo root, run the script, then remove `node_modules/`, `package-lock.json`, and the temp script. Use `channel: 'msedge'` with `launchPersistentContext` and the same profile dir above; do **not** run `npx playwright install chrome` (no admin rights needed for Edge).
- **VS Code extensions:** recommended in [`.vscode/extensions.json`](./.vscode/extensions.json). Install any missing recommendation before lint/test work. Classification for this repo:
  - **Required:** `EditorConfig.EditorConfig` (enforces `.editorconfig`: UTF-8/LF/2-space, 4-space Lua), `DavidAnson.vscode-markdownlint` (13 `.md` files; CI checks links), `redhat.vscode-yaml` (8 workflow YAML files), `sumneko.lua` (Lua 5.4 + `mp` global for `mpvconf/**/*.lua`), `ms-playwright.playwright` (live SELection/CSS tests on Edge).
  - **Recommended (quality of life):** `usernamehw.errorlens` (inline diagnostics), `eamodio.gitlens` + `donjayamanne.githistory` (blame/history), `github.vscode-github-actions` (run/validate workflows locally), `github.vscode-pull-request-github` (PRs/issues in-editor), `ms-edgedevtools.vscode-edge-devtools` (debug the skin in Edge), `mikestead.dotenv` (`.env` highlighting for `OPENROUTER_API_KEY`), `ms-ceintl.vscode-language-pack-pt-br` (PT-BR UI).
  - **Not needed for this repo** (installed on the maintainer machine for other work; do not add to recommendations): Python/Pylance/debugpy, C/C++ toolchains, CMake, Containers, Remote-SSH/Explorer, PowerShell, XML, Notepad++ keybindings, chat-customizations-evaluations. The repo has no Python/C++/CMake code — CI validation runs on GitHub runners, not locally.
- **Lua 5.4** for `mpvconf/**/*.lua` validation (`luac -p`); the Lua extension in `.vscode/settings.json` is already pinned to 5.4 with the `mp` global.
- **Screenshots:** save test screenshots only under `%TEMP%` (e.g. `%TEMP%\nflx-audit-*.png`) and delete them afterwards — never leave ad-hoc `.png` files in the workspace. Exception: intentional reference screenshots under `CSS Skins/References/<service>/` (see §4).

## 6. Formatting & CI Checks

- Respect `.editorconfig` and `.gitattributes`: always use **UTF-8**, **`LF` (`\n`)** line endings, 2-space indentation (4 spaces for `.lua`), and trailing newline.
- Markdown files (`.md`) must follow `markdownlint` conventions (fenced code blocks with language tags, `< >` around bare URLs, blank lines around lists and headings).
- All changes must pass `.github/workflows/validate.yml` (`Validate JSON & YAML`, including JSON duplicate-key checks and Lua 5.4 syntax validation).

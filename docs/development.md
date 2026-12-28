# Development reference

## Under the Hood

* **AIOStreams Expression Engine:** Combines `{tools.removeLine}`, optional groups (`{? ?}`), and array modifiers (`::pluck`, `::where`, `::unique`, `::lsort`) to keep stream cards compact across mobile and TV interfaces.
* **Adaptive Lua Supervisor (`auto-shader-fallback.lua`):** Tracks `frame-drop-count` deltas outside `2.5s` seek/buffering grace windows, detects `≥48fps` streams via `estimated-vf-fps`, and syncs manual shader switches via `shader-baseline-updated` messages so user-selected chains (`Ctrl+Shift+1/2/3`) remain the active fallback baseline.
* **Automated CI & Changelogs:** Pull Requests and pushes to `main` run `.github/scripts/validate.py` (via `.github/workflows/validate.yml`): text hygiene, JSON syntax and layout, EN/PT-BR formatter parity, SEL tiers, quick filter and badge packs, regex backtracking (ReDoS), YAML, the workflow audit (`zizmor`), CSS syntax, Lua 5.4, GLSL headers, vendored files against `upstream.json`, local Markdown links, REUSE licensing and the script tests; pull requests also check DCO sign-off. The same workflow renders the formatters and tries every SEL expression on AIOStreams' latest `main` (not a required check). CodeQL (`codeql.yml`) and SonarQube Cloud (`sonarqube.yml`) run on pull requests and pushes to `main`, dependency review on pull requests, and OpenSSF Scorecard on `main`; CodeRabbit (`.coderabbit.yaml`) and Copilot review pull requests. `update-upstream.yml` runs weekly and proposes newer shaders in a draft pull request. Meanwhile `*_changelog.md` files are maintained automatically by `.github/workflows/update-changelogs.yml`. Each changelog regenerates every entry pending since it was last updated, so pushes that land before the changelog PR is merged are not lost; to recover missed entries, run the workflow manually via `workflow_dispatch`.

## Reference & Agent Architecture

Rules for AI coding assistants (Claude Code, Codex, Copilot, Cursor and Gemini CLI) live in plain `AGENTS.md` files, so every tool reads the same guidance:

* **Root [`AGENTS.md`](../AGENTS.md)** — global rules, always loaded.
* **Domain `AGENTS.md` files** — expert knowledge per domain, loaded only when relevant:
  * [`Badges/AGENTS.md`](../Badges/AGENTS.md)
  * [`Formatter/AGENTS.md`](../Formatter/AGENTS.md)
  * [`SEL/AGENTS.md`](../SEL/AGENTS.md)
  * [`Regex/AGENTS.md`](../Regex/AGENTS.md)
  * [`QuickFilters/AGENTS.md`](../QuickFilters/AGENTS.md)
  * [`CSS Skins/AGENTS.md`](../CSS%20Skins/AGENTS.md)
  * [`mpvconf/AGENTS.md`](../mpvconf/AGENTS.md)
  * [`Screenshots/AGENTS.md`](../Screenshots/AGENTS.md)
* **`.github/instructions/*.instructions.md`** with `applyTo` — domain rules inject only for matching files (Copilot), and `.gemini/settings.json` points Gemini CLI at `AGENTS.md`.
* **`.github/scripts/`** — `validate.py`, the validation used by both CI and local runs (`python .github/scripts/validate.py`; `validate-all.ps1` is a Windows wrapper; in VS Code, **Ctrl+Shift+B**).

The routing table in [`AGENTS.md`](../AGENTS.md#4-domain-routing--validation) says which rules to load for each area.

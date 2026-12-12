---
applyTo: ".github/workflows/*.yml"
---

Follow `.github/workflows/validate.yml` for CI checks (JSON duplicate keys, formatter parity, PT-BR tiers, CSS size/@font-face, Lua 5.4, local markdown links on push/PR; external links in the weekly scheduled `external-links` job, also runnable via `workflow_dispatch`). Follow `.github/workflows/update-changelogs.yml` for changelog generation (English PR title/body, `before_sha` recovery, `CHANGELOG_APP_TOKEN` secret). Never use `[skip ci]` on changelog commits.

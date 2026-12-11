---
applyTo: ".github/workflows/*.yml"
---

Follow `.github/workflows/validate.yml` for CI checks (JSON duplicate keys, formatter parity, PT-BR tiers, CSS size/@font-face, Lua 5.4, markdown links). Follow `.github/workflows/update-changelogs.yml` for changelog generation (English PR title/body, `before_sha` recovery, `CHANGELOG_APP_TOKEN` secret). Never use `[skip ci]` on changelog commits.

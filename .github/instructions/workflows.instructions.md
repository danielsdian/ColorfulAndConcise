---
applyTo: ".github/workflows/*.yml"
---

`.github/workflows/validate.yml` only installs tools and calls `.github/scripts/validate.py <check>`; put check logic in that script (never inline in YAML) so CI and local runs stay identical. Push/PR runs every offline check (the `Validate JSON & YAML` job); external links run only in the weekly scheduled `external-links` job (`validate.py external-links`), also runnable via `workflow_dispatch`. Follow `.github/workflows/update-changelogs.yml` for changelog generation (English PR title/body, `before_sha` recovery, `CHANGELOG_APP_TOKEN` secret). Never use `[skip ci]` on changelog commits.

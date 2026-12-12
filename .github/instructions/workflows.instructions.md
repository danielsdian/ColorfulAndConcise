---
applyTo: ".github/workflows/*.yml"
---

`.github/workflows/validate.yml` only installs tools and calls `.github/scripts/validate.py <check>`; put check logic in that script (never inline in YAML) so CI and local runs stay identical. Push/PR runs every offline check (the `Validate JSON & YAML` job); external links run only in the weekly scheduled `external-links` job (`validate.py external-links`), also runnable via `workflow_dispatch`. Changelog generation logic lives in `.github/scripts/update_changelogs.py` (preview with `--dry-run`); `.github/workflows/update-changelogs.yml` only runs it and opens the PR (English PR title/body, per-changelog ranges with manual `workflow_dispatch` recovery, `CHANGELOG_APP_TOKEN` secret). Pin every `uses:` to a full commit SHA with the version in a trailing comment (Dependabot keeps them current), set `persist-credentials: false` on checkouts, and grant the narrowest `permissions`. Never use `[skip ci]` on changelog commits.

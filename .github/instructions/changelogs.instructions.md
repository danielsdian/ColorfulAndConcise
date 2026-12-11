---
applyTo: "Formatter/**/*_changelog.md,SEL/**/*_changelog.md,CSS Skins/*_changelog.md"
---

**DO NOT edit these files manually.**

Follow `.github/workflows/update-changelogs.yml` for auto-generation rules. PR title: `docs(changelog): automatically updates changelogs`; body: `Automatic changelog updates generated from changes to active files.` Never use `[skip ci]` on changelog commits. Set `before_sha` to the commit immediately before the first missed source change for full range recovery.

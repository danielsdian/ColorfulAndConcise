---
title: "Workflows, scripts and changelogs"
description: "Checks pinned actions, script tests and generated changelogs."
when: "Pull requests that change .github/, tools/ or a *_changelog.md file"
actions: "Comment on the offending line; do not change code, labels, reviewers, approval or merge"
type: check
---

## What to check

- Every `uses:` is pinned to a full commit SHA with the version in a comment, unless the file itself notes an exception and why.
- Least-privilege permissions, lockfile installs, no untrusted input in `run:` and no skip-CI marker.
- A script change adds or updates a test in `.github/scripts/tests/`.
- `*_changelog.md` files are written only by the changelog workflow.

Source: `AGENTS.md` (sections 3 and 6).

---
title: "mpv options and shaders"
description: "Checks mpv options, Lua and third-party shader headers."
when: "Pull requests that change mpvconf/"
actions: "Comment on the offending line; do not change code, labels, reviewers, approval or merge"
type: check
---

## What to check

- Only options from the official mpv manual.
- Lua compiles under 5.4.
- Third-party shader license headers stay.
- The lenovo profile stays lightweight.

Source: `AGENTS.md` and `.coderabbit.yaml`.

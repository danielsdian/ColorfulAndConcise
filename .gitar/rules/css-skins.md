---
title: "CSS skins are built from sources"
description: "Checks that skins keep accessibility and stay free of third-party assets."
when: "Pull requests that change CSS Skins/"
actions: "Comment on the offending line; do not change code, labels, reviewers, approval or merge"
type: check
---

## What to check

- Edit `CSS Skins/src/`, not the generated top-level files.
- Keep the accessibility block (visible `:focus-visible`, `prefers-reduced-motion`).
- No script-running CSS, no external resource loads, no proprietary fonts or logos.
- A change in how a shipped item looks also refreshes its folder in `Screenshots/`.

Source: `AGENTS.md`, `CONTRIBUTING.md` and `.coderabbit.yaml`.

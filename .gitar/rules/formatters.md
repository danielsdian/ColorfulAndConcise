---
title: "Formatters stay in step"
description: "Checks structure parity and size of the formatters."
when: "Pull requests that change Formatter/ or Templates/"
actions: "Comment on the offending line; do not change code, labels, reviewers, approval or merge"
type: check
---

## What to check

- The English and PT-BR formatters stay structurally identical; the mono variant follows the English one without emojis.
- Valid JSON without duplicate keys, under 16 KiB per formatter.

Source: `.coderabbit.yaml` and `Formatter/AGENTS.md`.

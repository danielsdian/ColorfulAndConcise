---
title: "Expressions, regexes and badges"
description: "Checks names, size limits and regex safety."
when: "Pull requests that change SEL/, QuickFilters/, Regex/ or Badges/"
actions: "Comment on the offending line; do not change code, labels, reviewers, approval or merge"
type: check
---

## What to check

- Expression names used by filters and badges match `SEL/trash-guides-ptbr.json`.
- SEL expressions stay within 3000 characters.
- Regexes are JavaScript and do not risk catastrophic backtracking; badges avoid lookbehind, atomic groups and possessive quantifiers.

Source: `.coderabbit.yaml`.

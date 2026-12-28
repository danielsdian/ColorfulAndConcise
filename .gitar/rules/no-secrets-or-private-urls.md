---
title: "No secrets or private instance URLs"
description: "Checks that nothing private reaches the public repository."
when: "Every pull request, including documentation, screenshots, title and description"
actions: "Comment on the offending line; do not change code, labels, reviewers, approval or merge"
type: check
---

## What to check

- No credential, token, account name or private instance URL.
- Retired components listed in `AGENTS.md` are not mentioned or added back.
- When commenting, name the file and line without repeating the value.

Source: `AGENTS.md` and `.coderabbit.yaml`.

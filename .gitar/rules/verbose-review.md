---
title: "Verbose review"
description: "Keeps the Gitar comment in verbose mode on every pull request."
when: "Every pull request"
actions: "Apply the existing gitar-verbose label to the pull request with the built-in label action, not with shell commands, if it is not there yet; do nothing else"
type: automation
---

## What to do

- Apply the `gitar-verbose` label, which makes the Gitar comment show the verification details.
- Do not remove or change other labels.

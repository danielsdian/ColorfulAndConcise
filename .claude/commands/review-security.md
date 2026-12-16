---
description: Security checklist for the pending changes (CSS, Lua, workflows, secrets, licenses)
---

Review the pending changes on the current branch (`git diff main...HEAD` and `git diff`) against this checklist and reply with findings per file (`file:line`):

1. **CSS skins:** no script-running CSS (`behavior`, `expression(`, `-moz-binding`, `javascript:`), no remote `@import` or `url()` (fonts and images stay embedded as `data:` URLs), no proprietary Netflix Sans.
2. **Lua scripts:** only the `mp` API; no `os.execute`, `io.popen`, `io.open`, `loadstring`, `load` or `dofile`, and no paths or commands built from stream titles or other external input.
3. **Workflows:** every `uses:` pinned to a full commit SHA with the version in a trailing comment, `persist-credentials: false` on checkouts, the narrowest `permissions` per job, no `${{ github.event.* }}` text interpolated straight into `run:` (pass it through `env:`), and no `pull_request_target` with a checkout of the PR head.
4. **Python tools:** new or changed versions go in `.github/scripts/requirements.in` and the hash-locked `requirements.txt` is regenerated; installs keep `--require-hashes`.
5. **Regexes in formatters, SEL and quick filters:** no catastrophic backtracking (nested quantifiers such as `(a+)+` over release names).
6. **Secrets and personal data:** no token, `.env`, private IP or domain, or real account data in the diff.
7. **Third-party content:** new third-party files keep their license header and are listed in `THIRD_PARTY_NOTICES.md` with a license file under `LICENSES/`.

Do not fix anything automatically; list the findings and ask before changing files.

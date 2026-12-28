# Review strictness

## Critical findings

- A credential, token, account name or private instance URL. Name the file and line without repeating the value.
- Script-running CSS, an external resource load, or third-party code without its license and origin.
- A broken JSON, formatter or regex that users would receive from the raw `main` address.

## How to review

- Treat as important: a script change without a test, EN and PT-BR files out of step, and documentation or screenshots that no longer match.
- Check edge cases against varied release names, and the effect of the change outside the edited lines.
- Check that the Conventional Commits title and the description match the diff.
- Do not give an approved verdict while a critical or important finding has no fix or written justification.

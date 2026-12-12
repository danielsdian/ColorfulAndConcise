# Security Policy

## Supported Versions

This repository provides continuous updates directly on the `main` branch rather than traditional versioned releases. Security fixes and updates apply exclusively to the latest files on `main`.

| Branch / Version | Supported          |
| ---------------- | ------------------ |
| `main` (latest)  | :white_check_mark: |
| Older commits    | :x:                |

## Reporting a Vulnerability

Although this project primarily consists of JSON configurations, CSS themes, and mpv Lua scripts, any security concerns (such as unsafe Lua execution, CSS injection vectors, or malicious external references) are taken seriously.

Please **do not** report security vulnerabilities through public GitHub issues. Instead, report them privately using [GitHub Security Advisories](https://github.com/danielsdian/ColorfulAndConcise/security/advisories/new).

### What to Expect

- **Acknowledgment:** You will receive an initial response within **72 hours** confirming receipt of your report.
- **Evaluation & Updates:** Reports are reviewed to verify reproducibility and impact, with status updates provided at least once a week until resolution.
- **Resolution:** If accepted, a fix is merged into `main` through a pull request (the branch is protected) and credited if desired. If declined, you will receive a clear explanation of why the behavior is expected or out of scope.
- **Disclosure and credit:** Once a fix is merged, the vulnerability is disclosed in a GitHub Security Advisory and in the affected component's changelog. Reporters are credited by name (or handle) in the advisory unless they ask to stay anonymous.

## Security Documentation

The project's threat model, trust boundaries, secure design and countered weaknesses are described in the [Security Assurance Case](ASSURANCE_CASE.md), which also records the latest security review.

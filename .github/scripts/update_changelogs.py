#!/usr/bin/env python3
"""Generate changelog entries from commits to the active source files.

Used by `.github/workflows/update-changelogs.yml`, which opens a pull request
with the result. Run it locally to preview what the workflow would write:

    python .github/scripts/update_changelogs.py --dry-run
    python .github/scripts/update_changelogs.py --dry-run --before abc1234

Each changelog's range starts at the commit that last updated it (or at
`--before`, which applies to every changelog), so entries from earlier pushes
are regenerated instead of dropped while the changelog PR is still open.
"""

from __future__ import annotations

import argparse
import os
import pathlib
import re
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]

# Fixed targets: only update an existing changelog.
FIXED_TARGETS = {
    "Formatter/Sterzeck_formatter.json": "Formatter/Sterzeck_formatter_changelog.md",
    "Formatter/Sterzeck_formatter_ptbr.json": "Formatter/Sterzeck_formatter_ptbr_changelog.md",
    "Formatter/Sterzeck_formatter_mono.json": "Formatter/Sterzeck_formatter_mono_changelog.md",
    "Badges/colorful-concise-core.json": "Badges/colorful-concise-core_changelog.md",
    "Badges/colorful-concise-ptbr.json": "Badges/colorful-concise-ptbr_changelog.md",
    "SEL/trash-guides-ptbr.json": "SEL/trash-guides-ptbr_changelog.md",
    "QuickFilters/quick-filters-ptbr.json": "QuickFilters/quick-filters-ptbr_changelog.md",
    "Regex/preferred-ptbr.json": "Regex/preferred-ptbr_changelog.md",
    "QuickFilters/quick-filters-en.json": "QuickFilters/quick-filters-en_changelog.md",
    "Templates/colorful-concise-ptbr.json": "Templates/colorful-concise-ptbr_changelog.md",
}

# Targets whose changelog may not exist yet: the script creates it from their history.
CREATE_IF_MISSING = {"Regex/preferred-ptbr.json", "QuickFilters/quick-filters-en.json",
                     "Formatter/Sterzeck_formatter_mono.json",
                     "Badges/colorful-concise-core.json", "Badges/colorful-concise-ptbr.json",
                     "Templates/colorful-concise-ptbr.json"}


def git(*args: str) -> str:
    return subprocess.check_output(["git", *args], text=True, cwd=ROOT).strip()


def targets() -> tuple[dict[str, str], set[str]]:
    """All source -> changelog pairs, and the sources whose changelog may be created.

    CSS skins are discovered automatically: every top-level
    "CSS Skins/<name>.css" is active and maps to
    "CSS Skins/<name>_changelog.md", created on its first change.
    """
    skins = {
        css.relative_to(ROOT).as_posix(): css.with_name(css.stem + "_changelog.md").relative_to(ROOT).as_posix()
        for css in sorted((ROOT / "CSS Skins").glob("*.css"))
    }
    return {**FIXED_TARGETS, **skins}, CREATE_IF_MISSING | set(skins)


def is_commit_sha(value: str) -> bool:
    """True for a 7-40 character hexadecimal git commit ID."""
    return re.fullmatch(r"[0-9a-fA-F]{7,40}", value) is not None


def start_commit(md_file: str, after: str, manual_before: str, push_before: str) -> str:
    """First commit (exclusive) of a changelog's pending range."""
    if manual_before:
        return manual_before
    if (ROOT / md_file).exists():
        last = git("log", "-1", "--format=%H", after, "--", md_file)
        if last:
            return last
    if push_before and set(push_before) != {"0"}:
        return push_before
    return f"{after}~1"


def next_version(content: str, commits: list[str]) -> str:
    match = re.search(r"^##\s+(\d+)\.(\d+)\.(\d+)", content, re.MULTILINE)
    major, minor, patch = map(int, match.groups()) if match else (1, 0, 0)

    explicit = None
    for c in commits:
        m = re.search(r"\[v?(\d+\.\d+\.\d+)\]", c)
        if m:
            explicit = m.group(1)
    if explicit:
        return explicit
    if any(re.match(r"^[a-z]+(\([^)]+\))?!:", c, re.I) or "BREAKING" in c for c in commits):
        return f"{major + 1}.0.0"
    if any(re.match(r"^feat(\([^)]+\))?:", c, re.I) for c in commits):
        return f"{major}.{minor + 1}.0"
    return f"{major}.{minor}.{patch + 1}"


def bullet(subject: str) -> str | None:
    clean = re.sub(r"\[v?\d+\.\d+\.\d+\]\s*", "", subject).strip()
    clean = re.sub(r"^(feat|fix|chore|refactor|perf|docs)(\([^)]+\))?!?:\s*", "", clean, flags=re.I).strip()
    if not clean:
        return None
    clean = clean[0].upper() + clean[1:]
    if not clean.endswith("."):
        clean += "."
    return f"- {clean}"


def initial_history(source: str, after: str) -> str:
    """Content of a changelog that does not exist yet, built from the source's history.

    The commit that added the source is 1.0.0, the version AIOStreams Community
    gives a newly shared item; each later commit gets its own section above it.
    """
    subjects = git("log", "--reverse", "--no-merges", "--format=%s", after, "--", source)
    commits = [line.strip() for line in subjects.splitlines() if line.strip()]
    if not commits:
        return ""
    content = "## 1.0.0\n\n- Initial release.\n"
    for commit in commits[1:]:
        entry = None if "[skip ci]" in commit else bullet(commit)
        if entry:
            content = f"## {next_version(content, [commit])}\n\n{entry}\n\n{content}"
    return content


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--before", default=os.environ.get("MANUAL_BEFORE_SHA", ""),
                        help="start every changelog at this commit (default: the commit that last updated it)")
    parser.add_argument("--after", default=os.environ.get("AFTER_SHA") or "HEAD",
                        help="last commit to include (default: HEAD)")
    parser.add_argument("--dry-run", action="store_true", help="print the new sections instead of writing them")
    args = parser.parse_args(argv)

    manual_before = args.before.strip()
    push_before = os.environ.get("PUSH_BEFORE_SHA", "").strip()
    # The SHAs come from workflow inputs and event data: accept only hex commit
    # IDs so nothing else (e.g. a value starting with "-") ever reaches git.
    for name, value in (
        ("--before / MANUAL_BEFORE_SHA", manual_before),
        ("PUSH_BEFORE_SHA", push_before),
        ("--after / AFTER_SHA", "" if args.after == "HEAD" else args.after),
    ):
        if value and not is_commit_sha(value):
            parser.error(f"{name} must be a 7-40 character hex commit SHA, got {value!r}")
    all_targets, create_if_missing = targets()
    changed = 0

    for target_file, md_file in all_targets.items():
        md_path = ROOT / md_file
        if not md_path.exists() and target_file not in create_if_missing:
            continue

        if not md_path.exists() and not manual_before:
            history = initial_history(target_file, args.after)
            if history:
                changed += 1
                if args.dry_run:
                    print(f"--- {md_file}\n{history}", end="")
                else:
                    md_path.write_text(history, encoding="utf-8", newline="\n")
            continue

        # Merge commits (e.g. "Merge branch 'main' into ...") are not changes
        # of their own and must not become entries.
        log_output = git(
            "log", "--reverse", "--no-merges", "--format=%s",
            f"{start_commit(md_file, args.after, manual_before, push_before)}..{args.after}", "--", target_file,
        )
        commits = [line.strip() for line in log_output.splitlines() if line.strip() and "[skip ci]" not in line]
        if not commits:
            continue

        content = md_path.read_text(encoding="utf-8").lstrip() if md_path.exists() else ""
        bullets = [b for b in map(bullet, commits) if b]
        if not bullets:
            continue

        new_section = f"## {next_version(content, commits)}\n\n" + "\n".join(bullets) + "\n\n"
        changed += 1
        if args.dry_run:
            print(f"--- {md_file}\n{new_section}", end="")
        else:
            md_path.write_text((new_section + content).rstrip("\n") + "\n", encoding="utf-8", newline="\n")

    if args.dry_run and not changed:
        print("No pending changelog entries.")
    return 0


if __name__ == "__main__":
    sys.exit(main())

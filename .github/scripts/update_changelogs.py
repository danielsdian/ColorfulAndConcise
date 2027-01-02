#!/usr/bin/env python3
"""Generate changelog entries from commits to the active source files.

Used by `.github/workflows/update-changelogs.yml`, which opens a pull request
with the result. Version numbers follow AIOStreams Community: an item that is
published there takes the number Community gave the change (read from its public
API); any other file keeps the number at the top of its changelog, because
Community does not give an item under review a new one.

Run it locally (it needs to reach Community) to preview what the workflow would
write:

    python .github/scripts/update_changelogs.py --dry-run
    python .github/scripts/update_changelogs.py --dry-run --before abc1234

Each changelog's range starts at the commit that last updated it (or at
`--before`, which applies to every changelog), so entries from earlier pushes
are regenerated instead of dropped while the changelog PR is still open.
"""

from __future__ import annotations

import argparse
import datetime
import json
import os
import pathlib
import re
import subprocess
import sys
import urllib.parse
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parents[2]

COMMUNITY_API = "https://community.aiostreams.org/v1"
COMMUNITY_AUTHOR = "sterzeck"
RAW_URL = "https://raw.githubusercontent.com/danielsdian/ColorfulAndConcise/"
# A check this long after a commit has seen it, whatever GitHub's raw cache held.
CHECK_MARGIN = 600
VERSION_HEADING = re.compile(r"^##\s+(\d+)\.(\d+)\.(\d+)\s*$", re.MULTILINE)

# Every file these patterns match is shared on AIOStreams Community or imported by
# URL, so it has a changelog: "<name>_changelog.md" next to it. A new file is
# picked up on its own; keep the workflow's push paths in step.
SOURCE_PATTERNS = (
    "Formatter/*.json",
    "SEL/*.json",
    "QuickFilters/*.json",
    "Regex/*.json",
    "Badges/*.json",
    "Templates/*.json",
    "CSS Skins/*.css",
)


def git(*args: str) -> str:
    """Run git in the repository and return its stripped output."""
    return subprocess.check_output(["git", *args], text=True, cwd=ROOT).strip()


def targets() -> dict[str, str]:
    """All source -> changelog pairs."""
    return {
        source.relative_to(ROOT).as_posix(): source.with_name(source.stem + "_changelog.md").relative_to(ROOT).as_posix()
        for pattern in SOURCE_PATTERNS
        for source in sorted(ROOT.glob(pattern))
    }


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


def bullet(subject: str) -> str | None:
    """Turn a commit subject into a changelog bullet, or None when empty."""
    clean = re.sub(r"\[v?\d+\.\d+\.\d+\]\s*", "", subject).strip()
    clean = re.sub(r"^(feat|fix|chore|refactor|perf|docs)(\([^)]+\))?!?:\s*", "", clean, flags=re.I).strip()
    if not clean:
        return None
    clean = clean[0].upper() + clean[1:]
    if not clean.endswith("."):
        clean += "."
    return f"- {clean}"


def community_get(path: str) -> dict:
    """Read a path of the AIOStreams Community public API."""
    # Always the https COMMUNITY_API above: only the path and query vary.
    request = urllib.request.Request(
        f"{COMMUNITY_API}{path}",
        headers={"Accept": "application/json", "User-Agent": "ColorfulAndConcise-changelogs"},
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        return json.load(response)


def epoch(timestamp: str) -> float:
    """Convert an ISO 8601 timestamp to seconds since the epoch."""
    return datetime.datetime.fromisoformat(timestamp.replace("Z", "+00:00")).timestamp()


def source_path(url: str) -> str | None:
    """Repository path of a Community item's linked file, if it is one of ours."""
    if not url.startswith(RAW_URL):
        return None
    ref_and_path = url[len(RAW_URL):].removeprefix("refs/heads/")
    return urllib.parse.unquote(ref_and_path.partition("/")[2]) or None


def published_items() -> dict[str, dict]:
    """Source path -> versions (oldest first) and last check of each published item.

    Items under review are not in the public API.
    """
    ids, cursor = [], 0
    while cursor is not None:
        page = community_get(f"/items?author={COMMUNITY_AUTHOR}&cursor={int(cursor)}")
        ids += [item["id"] for item in page["items"] if item["author"]["handle"] == COMMUNITY_AUTHOR]
        cursor = page.get("next")

    published = {}
    for item_id in ids:
        detail = community_get(f"/items/{urllib.parse.quote(item_id, safe='')}")
        source = detail.get("source") or {}
        path = source_path(source.get("url") or "")
        versions = sorted(
            (tuple(map(int, v["version"].split("."))), epoch(v["createdAt"])) for v in detail["versions"]
        )
        if path and versions:
            checked = source.get("checkedAt")
            published[path] = {"versions": versions, "checked": epoch(checked) if checked else 0}
    return published


def community_version(landed: float, item: dict) -> tuple[int, ...]:
    """Version a published item gave, or will give, a change that reached main then."""
    for version, created in item["versions"]:
        if created >= landed:
            return version
    major, minor, patch = item["versions"][-1][0]
    # Checked since the change without a new version: there was nothing new for it.
    if item["checked"] >= landed + CHECK_MARGIN:
        return major, minor, patch
    return major, minor, patch + 1


def unpublished_version(current: tuple[int, ...], subject: str) -> tuple[int, ...]:
    """Version of a change to a file Community has not published.

    It stays put; a [vX.Y.Z] tag moves it, for an item first shared with another number.
    """
    tag = re.search(r"\[v?(\d+)\.(\d+)\.(\d+)\]", subject)
    return max(current, tuple(map(int, tag.groups()))) if tag else current


def landed_commits(source: str, revisions: str) -> list[tuple[int, str]]:
    """(time it reached main, subject) of each change to the source, oldest first."""
    log_output = git("log", "--reverse", "--first-parent", "--format=%H%x09%ct%x09%P%x09%s", revisions, "--", source)
    commits = []
    for line in log_output.splitlines():
        sha, landed, parents, subject = line.split("\t", 3)
        subjects = [subject]
        first_parent, *merged = parents.split() or [""]
        if merged:
            # A merge commit is not a change of its own: take what it brought in.
            subjects = git(
                "log", "--reverse", "--no-merges", "--format=%s", f"{first_parent}..{sha}", "--", source,
            ).splitlines()
        commits += [(int(landed), s.strip()) for s in subjects if s.strip()]
    return commits


def top_version(content: str) -> tuple[int, ...]:
    """Return the newest version heading of a changelog."""
    match = VERSION_HEADING.search(content)
    return tuple(map(int, match.groups())) if match else (1, 0, 0)


def add_bullet(content: str, version: tuple[int, ...], line: str) -> str:
    """Add one entry to the version's section, creating it in version order."""
    headings = list(VERSION_HEADING.finditer(content))
    for index, heading in enumerate(headings):
        found = tuple(map(int, heading.groups()))
        if found > version:
            continue
        head = content[:heading.start()]
        if found < version:
            return f"{head}## {'.'.join(map(str, version))}\n\n{line}\n\n{content[heading.start():]}"
        end = headings[index + 1].start() if index + 1 < len(headings) else len(content)
        section = content[heading.start():end].rstrip("\n")
        if line in section.splitlines():
            return content
        tail = content[end:]
        return f"{head}{section}\n{line}\n" + (f"\n{tail}" if tail else "")
    older = f"{content.rstrip()}\n\n" if content.strip() else ""
    return f"{older}## {'.'.join(map(str, version))}\n\n{line}\n"


def parse_args(argv: list[str] | None) -> argparse.Namespace:
    """Options, with `before` stripped and `push_before` read from the environment."""
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--before", default=os.environ.get("MANUAL_BEFORE_SHA", ""),
                        help="start every changelog at this commit (default: the commit that last updated it)")
    parser.add_argument("--after", default=os.environ.get("AFTER_SHA") or "HEAD",
                        help="last commit to include (default: HEAD)")
    parser.add_argument("--dry-run", action="store_true", help="print the new sections instead of writing them")
    args = parser.parse_args(argv)

    args.before = args.before.strip()
    args.push_before = os.environ.get("PUSH_BEFORE_SHA", "").strip()
    # The SHAs come from workflow inputs and event data: accept only hex commit
    # IDs so nothing else (e.g. a value starting with "-") ever reaches git.
    for name, value in (
        ("--before / MANUAL_BEFORE_SHA", args.before),
        ("PUSH_BEFORE_SHA", args.push_before),
        ("--after / AFTER_SHA", "" if args.after == "HEAD" else args.after),
    ):
        if value and not is_commit_sha(value):
            parser.error(f"{name} must be a 7-40 character hex commit SHA, got {value!r}")
    return args


def pending_entries(source: str, md_file: str, args: argparse.Namespace) -> list[tuple[int, str, str]]:
    """(time it reached main, subject, bullet) of each change the changelog is missing."""
    new_file = not (ROOT / md_file).exists()
    if new_file:
        # A replay from --before would leave a partial first changelog that
        # no later run completes; a run without it builds the whole history.
        if args.before:
            return []
        revisions = args.after
    else:
        revisions = f"{start_commit(md_file, args.after, args.before, args.push_before)}..{args.after}"
    entries = []
    for index, (landed, subject) in enumerate(landed_commits(source, revisions)):
        # The commit that added the file is its release, whatever its subject says.
        if new_file and index == 0:
            entries.append((landed, subject, "- Initial release."))
        elif "[skip ci]" not in subject and (line := bullet(subject)):
            entries.append((landed, subject, line))
    return entries


def add_entries(
    content: str, entries: list[tuple[int, str, str]], item: dict | None,
) -> tuple[str, dict[tuple[int, ...], list[str]]]:
    """The changelog with the entries in it, and the lines that were new, by version."""
    added: dict[tuple[int, ...], list[str]] = {}
    for landed, subject, line in entries:
        if item:
            version = community_version(landed, item)
        else:
            version = unpublished_version(top_version(content), subject)
        updated = add_bullet(content, version, line)
        if updated != content:
            content = updated
            added.setdefault(version, []).append(line)
    return content, added


def print_preview(md_file: str, added: dict[tuple[int, ...], list[str]]) -> None:
    """Print the entries a changelog would receive."""
    print(f"--- {md_file}")
    for version, lines in sorted(added.items(), reverse=True):
        print(f"## {'.'.join(map(str, version))}\n\n" + "\n".join(lines) + "\n")


def main(argv: list[str] | None = None) -> int:
    """Update the changelog of every item that has new commits."""
    args = parse_args(argv)
    changed = 0
    published = None

    for target_file, md_file in targets().items():
        entries = pending_entries(target_file, md_file, args)
        if not entries:
            continue

        # Only ask Community once there is something to write.
        if published is None:
            published = published_items()
        md_path = ROOT / md_file
        original = md_path.read_text(encoding="utf-8").lstrip() if md_path.exists() else ""
        content, added = add_entries(original, entries, published.get(target_file))

        if content == original:
            continue
        changed += 1
        if args.dry_run:
            print_preview(md_file, added)
        else:
            md_path.write_text(content.rstrip("\n") + "\n", encoding="utf-8", newline="\n")

    if args.dry_run and not changed:
        print("No pending changelog entries.")
    return 0


if __name__ == "__main__":
    sys.exit(main())

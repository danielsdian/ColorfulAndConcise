#!/usr/bin/env python3
"""Validate links in the repository's Markdown files.

Usage:
    python3 .github/scripts/check_markdown_links.py --local      # relative links only (fast, offline)
    python3 .github/scripts/check_markdown_links.py --external   # http(s) URLs only (network)

`validate.yml` runs `--local` on every push/PR and `--external` on a weekly
schedule (or manually via workflow_dispatch), so a flaky third-party site never
blocks an unrelated change.
"""
import argparse
import concurrent.futures
import pathlib
import re
import sys
import urllib.error
import urllib.parse
import urllib.request

LINK_RE = re.compile(r"\[([^\[\]]*(?:\[[^\[\]]*\][^\[\]]*)*)\]\(([^)]+)\)")
URL_RE = re.compile(r"https?://[^\s<>)\"']+")
FENCE_RE = re.compile(r"```[\s\S]*?```|`[^`\n]*`")
# Statuses that mean "the server is up, it just doesn't like bots".
TOLERATED_HTTP_CODES = (200, 206, 401, 403, 429)


def markdown_files():
    return sorted(p for p in pathlib.Path(".").rglob("*.md") if ".git" not in p.parts)


def collect(md_files):
    """Return (broken local links, external URLs) found in the given files."""
    broken = []
    external_urls = set()

    for md_path in md_files:
        text = FENCE_RE.sub("", md_path.read_text(encoding="utf-8"))

        for match in LINK_RE.finditer(text):
            raw = match.group(2).strip()
            target = re.sub(r"""\s+["'].*$""", "", raw).strip("<>")
            if not target or target.startswith(("mailto:", "#")):
                continue
            if target.startswith(("http://", "https://")):
                external_urls.add(target)
                continue
            file_part = target.split("#", 1)[0]
            if not file_part:
                continue
            resolved = (md_path.parent / urllib.parse.unquote(file_part)).resolve()
            if not resolved.exists():
                broken.append((md_path, target))

        for match in URL_RE.finditer(text):
            external_urls.add(match.group(0).rstrip(".,;:"))

    return broken, external_urls


def check_url(url):
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": "Mozilla/5.0 (compatible; LinkChecker/1.0)",
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            return url, resp.status, None
    except urllib.error.HTTPError as exc:
        if exc.code in TOLERATED_HTTP_CODES:
            return url, exc.code, None
        return url, exc.code, str(exc)
    except Exception as exc:  # noqa: BLE001 - report any network failure
        return url, None, str(exc)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--local", action="store_true", help="check relative file links only")
    mode.add_argument("--external", action="store_true", help="check http(s) URLs only")
    args = parser.parse_args()

    md_files = markdown_files()
    broken, external_urls = collect(md_files)
    errors = 0

    if args.local:
        for md_path, target in broken:
            print(f"ERROR in {md_path}: broken local link '{target}'", file=sys.stderr)
            errors += 1
        if errors:
            sys.exit(1)
        print(f"OK: Verified local links across {len(md_files)} Markdown files.")
        return

    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:
        for url, status, err in pool.map(check_url, sorted(external_urls)):
            if err:
                print(f"ERROR checking {url}: {err}", file=sys.stderr)
                errors += 1
            else:
                print(f"OK ({status}): {url}")

    if errors:
        sys.exit(1)
    print(f"OK: Verified {len(external_urls)} external links across {len(md_files)} Markdown files.")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Keep the third-party files in step with the projects they come from.

`upstream.json` records, for every bundled file, where it comes from, the
revision it was taken at and its SHA-256.

    python .github/scripts/upstream.py verify   # offline: files match the manifest
    python .github/scripts/upstream.py update   # network: copy newer upstream files
    python .github/scripts/upstream.py watch    # network: open issues for watched sources

`validate.py upstream` runs `verify` in CI. `update-upstream.yml` runs `update`,
which only writes files (the workflow opens a draft pull request with them),
and `watch`, for sources that cannot be copied as they are. Nothing fetched
from upstream is ever executed. Standard library only.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import pathlib
import re
import subprocess
import sys
import tempfile
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parents[2]
MANIFEST = ".github/scripts/upstream.json"
SHADER_GLOB = "mpvconf/*/shaders/*.glsl"
BRANCH = "automation/update-upstream"
MAX_BYTES = 5 * 1024 * 1024


class UpstreamError(Exception):
    """A source that cannot be fetched or no longer looks like what we copy."""


def normalize(data: bytes) -> bytes:
    """LF line endings and a final newline, as the hygiene check requires."""
    data = data.replace(b"\r\n", b"\n")
    return data if data.endswith(b"\n") else data + b"\n"


def digest(data: bytes) -> str:
    """Return the SHA-256 of the data in hex."""
    return hashlib.sha256(data).hexdigest()


def load(root: pathlib.Path) -> dict:
    """Read the manifest of bundled third-party files."""
    return json.loads((root / MANIFEST).read_text(encoding="utf-8"))


def destinations(manifest: dict):
    """(source entry, file entry, repository path) for every bundled copy."""
    for source in manifest.get("vendored", []):
        for file in source["files"]:
            for dest in file["dest"]:
                yield source, file, dest


def verify(root: pathlib.Path) -> list[tuple[str, str]]:
    """(path, problem) for every copy that differs from the manifest."""
    shaders = sorted(p.relative_to(root).as_posix() for p in root.glob(SHADER_GLOB))
    if not (root / MANIFEST).is_file():
        return [(path, f"no {MANIFEST}: the origin of this file is not recorded") for path in shaders]
    problems, listed = [], set()
    for _, file, dest in destinations(load(root)):
        listed.add(dest)
        path = root / dest
        if not path.is_file():
            problems.append((dest, f"listed in {MANIFEST} but missing"))
        elif digest(path.read_bytes()) != file["sha256"]:
            problems.append((dest, f"differs from the SHA-256 in {MANIFEST}: third-party files are not edited here"))
    problems += [(path, f"not listed in {MANIFEST}") for path in shaders if path not in listed]
    return problems


def git(*args: str, cwd: pathlib.Path | None = None) -> bytes:
    """Run git and return its output, raising UpstreamError on failure."""
    try:
        return subprocess.run(["git", *args], cwd=cwd, capture_output=True, check=True).stdout
    except (OSError, subprocess.CalledProcessError) as exc:
        detail = getattr(exc, "stderr", b"") or str(exc).encode()
        raise UpstreamError(f"git {args[0]} failed: {detail.decode(errors='replace').strip()}") from exc


def download(url: str) -> bytes:
    """Fetch an HTTPS URL, reading at most one byte past the size limit."""
    if not url.startswith("https://"):
        raise UpstreamError(f"refusing a download that is not HTTPS: {url}")
    try:
        with urllib.request.urlopen(url, timeout=60) as response:  # noqa: S310 - HTTPS only, checked above
            return response.read(MAX_BYTES + 1)
    except OSError as exc:
        raise UpstreamError(f"cannot download {url}: {exc}") from exc


def latest_tag(repo: str, pattern: str) -> str:
    """The highest tag matching `pattern`, compared number by number."""
    listing = git("ls-remote", "--tags", "--refs", repo).decode()
    tags = [line.split("refs/tags/", 1)[1] for line in listing.splitlines() if "refs/tags/" in line]
    matching = [tag for tag in tags if re.fullmatch(pattern, tag)]
    if not matching:
        raise UpstreamError(f"{repo} has no tag matching {pattern}")
    return max(matching, key=lambda tag: [int(n) for n in re.findall(r"\d+", tag)])


def clone(repo: str, folder: pathlib.Path) -> pathlib.Path:
    """History and trees only, no checkout: blobs are read one by one."""
    git("clone", "--quiet", "--filter=blob:none", "--no-checkout", repo, str(folder))
    return folder


def web(repo: str) -> str:
    """Return the web address of a repository URL."""
    return repo.removesuffix(".git")


def compare_url(source: dict, new: str) -> str:
    """Link the changes between the pinned revision and a new one."""
    base = web(source["repo"])
    if base.startswith("https://gist.github.com/"):
        return f"{base}/revisions"
    return f"{base}/compare/{source['revision']}...{new}"


def fetch_source(source: dict, folder: pathlib.Path) -> tuple[str, dict[str, bytes]]:
    """The newest upstream revision of a source and the content of its files."""
    if source["type"] == "release-asset":
        revision = latest_tag(source["repo"], source["tag_pattern"])
        contents = {
            file["source"]: download(f"{web(source['repo'])}/releases/download/{revision}/{file['source']}")
            for file in source["files"]
        }
        return revision, contents
    clone(source["repo"], folder)
    revision = latest_tag(source["repo"], source["tag_pattern"]) if source["track"] == "latest-tag" else None
    commit = git("rev-parse", f"{revision or 'HEAD'}^{{commit}}", cwd=folder).decode().strip()
    contents = {file["source"]: git("cat-file", "blob", f"{commit}:{file['source']}", cwd=folder) for file in source["files"]}
    return revision or commit, contents


def checked(source: dict, name: str, data: bytes) -> bytes:
    """The new content, unless it is too big, binary or lost its license notice."""
    if len(data) > MAX_BYTES:
        raise UpstreamError(f"{name} is larger than {MAX_BYTES} bytes")
    if b"\0" in data:
        raise UpstreamError(f"{name} is not a text file")
    if source["license_marker"].encode() not in data:
        raise UpstreamError(f"{name} no longer contains '{source['license_marker']}': review its license by hand")
    return normalize(data)


def update(root: pathlib.Path) -> tuple[list[dict], list[str]]:
    """Copy newer upstream files and record them; returns (changes, errors)."""
    manifest = load(root)
    changes, errors, writes = [], [], {}
    with tempfile.TemporaryDirectory() as temp:
        for number, source in enumerate(manifest["vendored"]):
            try:
                revision, contents = fetch_source(source, pathlib.Path(temp) / str(number))
                new = {name: checked(source, name, data) for name, data in contents.items()}
            except UpstreamError as exc:
                errors.append(f"{source['name']}: {exc}")
                continue
            changed = [file for file in source["files"] if digest(new[file["source"]]) != file["sha256"]]
            if not changed:
                continue
            changes.append({
                "name": source["name"],
                "old": source["revision"],
                "new": revision,
                "url": compare_url(source, revision),
                "files": [(dest, digest(new[file["source"]])) for file in changed for dest in file["dest"]],
            })
            for file in changed:
                file["sha256"] = digest(new[file["source"]])
                for dest in file["dest"]:
                    writes[dest] = new[file["source"]]
            source["revision"] = revision
    allowed = {path.relative_to(root).as_posix() for path in root.glob(SHADER_GLOB)}
    if set(writes) - allowed:
        raise UpstreamError(f"{MANIFEST} points outside the bundled shaders: {sorted(set(writes) - allowed)}")
    for dest, data in writes.items():
        (root / dest).write_bytes(data)
    if changes:
        (root / MANIFEST).write_bytes((json.dumps(manifest, indent=2, ensure_ascii=False) + "\n").encode("utf-8"))
    return changes, errors


def title_for(changes: list[dict]) -> str:
    """Build the pull request title, fingerprinted by the new content."""
    fingerprint = digest("".join(sorted(sha for change in changes for _, sha in change["files"])).encode())[:8]
    return f"chore(mpv): update vendored shaders ({fingerprint})"


def body_for(changes: list[dict]) -> str:
    """Build the pull request description for the updated files."""
    lines = [
        "Newer versions of bundled third-party files, copied by `update-upstream.yml`.",
        "",
        "Before merging: read the upstream changes, try the shaders in `mpv`, then sign off the commit (DCO).",
    ]
    for change in changes:
        lines += ["", f"## {change['name']}", "", f"`{change['old']}` to `{change['new']}`: <{change['url']}>", ""]
        lines += [f"- `{dest}`: SHA-256 `{sha}`" for dest, sha in change["files"]]
        if change["old"] == change["new"]:
            lines += ["", "**Warning:** the content changed under the same release tag."]
    return "\n".join(lines) + "\n"


def gh(*args: str) -> str:
    """Call the GitHub API through gh and return its output."""
    return subprocess.run(["gh", "api", *args], capture_output=True, text=True, encoding="utf-8", check=True).stdout


def already_proposed(repository: str, title: str) -> bool:
    """An update pull request is open, or this exact one was opened before."""
    owner = repository.split("/")[0]
    listing = gh(
        "--paginate", f"repos/{repository}/pulls?state=all&head={owner}:{BRANCH}&per_page=100",
        "--jq", ".[] | [.state, .title] | @tsv",
    )
    pulls = [line.split("\t", 1) for line in listing.splitlines() if line]
    return any(state == "open" or name == title for state, name in pulls)


def set_output(**values: str) -> None:
    """Write step outputs when running under GitHub Actions."""
    target = os.environ.get("GITHUB_OUTPUT")
    if target:
        with open(target, "a", encoding="utf-8") as handle:
            handle.writelines(f"{key.replace('_', '-')}={value}\n" for key, value in values.items())


def run_update(root: pathlib.Path, repository: str | None) -> int:
    """Update the bundled files and prepare the pull request outputs."""
    before = {path: path.read_bytes() for path in [root / MANIFEST, *root.glob(SHADER_GLOB)]}
    changes, errors = update(root)
    for error in errors:
        print(f"::error::{error}")
    if not changes:
        print("Bundled files are up to date")
    else:
        title = title_for(changes)
        if repository and already_proposed(repository, title):
            # Leave the open branch (and its sign-off) alone.
            for path, data in before.items():
                path.write_bytes(data)
            print("An update pull request is open or was already proposed: nothing to do")
        else:
            body = pathlib.Path(os.environ.get("RUNNER_TEMP") or tempfile.gettempdir()) / "upstream-pr.md"
            body.write_text(body_for(changes), encoding="utf-8")
            set_output(changed="true", title=title, body_path=str(body))
            print(body_for(changes))
    return 1 if errors else 0


def watched_revision(source: dict, folder: pathlib.Path) -> str | None:
    """The new revision of a watched source, or None while nothing relevant changed."""
    if source["track"] == "latest-tag":
        tag = latest_tag(source["repo"], source["tag_pattern"])
        return None if tag == source["revision"] else tag
    clone(source["repo"], folder)
    found = git("log", "-1", "--format=%H", f"{source['revision']}..HEAD", "--", *source["paths"], cwd=folder)
    return found.decode().strip() or None


def run_watch(root: pathlib.Path, repository: str | None) -> int:
    """Open an issue for each watched source that has a new revision."""
    status = 0
    existing: list[list[str]] = []
    if repository:
        listing = gh(
            "--paginate", f"repos/{repository}/issues?state=all&creator=github-actions%5Bbot%5D&per_page=100",
            "--jq", ".[] | [.state, .title] | @tsv",
        )
        existing = [line.split("\t", 1) for line in listing.splitlines() if line]
    with tempfile.TemporaryDirectory() as temp:
        for number, source in enumerate(load(root).get("watched", [])):
            try:
                revision = watched_revision(source, pathlib.Path(temp) / str(number))
            except UpstreamError as exc:
                print(f"::error::{source['name']}: {exc}")
                status = 1
                continue
            if revision is None:
                print(f"{source['name']}: no change")
                continue
            prefix = f"upstream: {source['name']} "
            title = f"{prefix}changed ({revision[:12]})"
            if any(name == title or (state == "open" and name.startswith(prefix)) for state, name in existing):
                print(f"{source['name']}: already reported")
                continue
            body = (
                f"`{source['revision']}` to `{revision}`: <{compare_url(source, revision)}>\n\n"
                f"{source['action']}\n\nWhen done, set `revision` to `{revision}` in `{MANIFEST}`.\n"
            )
            if repository:
                gh("-X", "POST", f"repos/{repository}/issues", "-f", f"title={title}", "-f", f"body={body}")
            print(f"{title}\n{body}")
    return status


def main(argv: list[str] | None = None) -> int:
    """Run the verify, update or watch command."""
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("command", choices=["verify", "update", "watch"])
    args = parser.parse_args(argv)
    # Set by GitHub Actions; without it nothing is read from or posted to GitHub.
    repository = os.environ.get("GITHUB_REPOSITORY")
    if args.command == "verify":
        problems = verify(ROOT)
        for path, problem in problems:
            print(f"{path}: {problem}", file=sys.stderr)
        return 1 if problems else 0
    return (run_update if args.command == "update" else run_watch)(ROOT, repository)


if __name__ == "__main__":
    sys.exit(main())

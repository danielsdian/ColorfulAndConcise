"""Tests for upstream.py, with local git repositories standing in for upstream.

No network: `download` and `gh` are replaced by fakes.
"""

from __future__ import annotations

import json
import pathlib
import subprocess

import pytest

import upstream
import validate

SHADER = "mpvconf/alienware/shaders/a.glsl"
ASSET = "mpvconf/alienware/shaders/b.glsl"
OLD = b"// MIT License\nold\n"


def git(folder: pathlib.Path, *args: str) -> str:
    return subprocess.run(
        ["git", "-c", "user.name=t", "-c", "user.email=t@example.com", "-c", "commit.gpgsign=false",
         "-c", "tag.gpgsign=false", *args],
        cwd=folder, capture_output=True, text=True, check=True,
    ).stdout.strip()


def commit(folder: pathlib.Path, name: str, data: bytes, tag: str | None = None) -> str:
    folder.mkdir(exist_ok=True)
    if not (folder / ".git").exists():
        git(folder, "init", "-q")
    (folder / name).parent.mkdir(parents=True, exist_ok=True)
    (folder / name).write_bytes(data)
    git(folder, "add", "-A")
    git(folder, "commit", "-q", "--allow-empty", "-m", "change")
    if tag:
        git(folder, "tag", tag)
    return git(folder, "rev-parse", "HEAD")


@pytest.fixture
def world(tmp_path, monkeypatch):
    """A repository with one git-sourced and one release-asset file."""
    source = tmp_path / "source"
    start = commit(source, "a.glsl", OLD, tag="v1.0")
    root = tmp_path / "repo"
    (root / SHADER).parent.mkdir(parents=True)
    (root / SHADER).write_bytes(OLD)
    (root / ASSET).write_bytes(OLD)
    manifest = {
        "vendored": [
            {
                "name": "A", "type": "git", "repo": source.as_uri(), "track": "head", "revision": start,
                "license_marker": "MIT License",
                "files": [{"source": "a.glsl", "sha256": upstream.digest(OLD), "dest": [SHADER]}],
            },
            {
                "name": "B", "type": "release-asset", "repo": source.as_uri(), "track": "latest-tag",
                "tag_pattern": r"v\d+\.\d+", "revision": "v1.0", "license_marker": "MIT License",
                "files": [{"source": "b.glsl", "sha256": upstream.digest(OLD), "dest": [ASSET]}],
            },
        ],
        "watched": [
            {"name": "Font", "repo": source.as_uri(), "track": "latest-tag", "tag_pattern": r"v\d+\.\d+",
             "revision": "v1.0", "action": "Look."},
            {"name": "Groups", "repo": source.as_uri(), "track": "head", "revision": start,
             "paths": ["lists/*"], "action": "Compare."},
        ],
    }
    path = root / upstream.MANIFEST
    path.parent.mkdir(parents=True)
    path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    assets = {"v1.0": OLD}
    monkeypatch.setattr(upstream, "download", lambda url: assets[url.split("/")[-2]])
    monkeypatch.setattr(upstream, "ROOT", root)
    monkeypatch.delenv("GITHUB_REPOSITORY", raising=False)
    monkeypatch.delenv("GITHUB_OUTPUT", raising=False)
    monkeypatch.setenv("RUNNER_TEMP", str(tmp_path))
    return type("World", (), {"root": root, "source": source, "assets": assets, "tmp": tmp_path})


def test_the_repository_files_match_their_manifest():
    assert upstream.verify(upstream.ROOT) == []


def test_verify_reports_edited_missing_and_unlisted_files(world):
    (world.root / SHADER).write_bytes(b"edited\n")
    (world.root / ASSET).unlink()
    (world.root / SHADER).with_name("c.glsl").write_bytes(OLD)
    problems = dict(upstream.verify(world.root))
    assert "differs" in problems[SHADER]
    assert "missing" in problems[ASSET]
    assert "not listed" in problems["mpvconf/alienware/shaders/c.glsl"]
    assert upstream.main(["verify"]) == 1


def test_verify_without_manifest(world):
    (world.root / upstream.MANIFEST).unlink()
    assert [path for path, _ in upstream.verify(world.root)] == [SHADER, ASSET]


def test_validate_check_reports_problems(world, monkeypatch):
    monkeypatch.setattr(validate, "ROOT", world.root)
    reporter = validate.Reporter(strict=False)
    validate.check_upstream(reporter, None)
    assert reporter.errors == 0
    (world.root / SHADER).write_bytes(b"edited\n")
    validate.check_upstream(reporter, None)
    assert reporter.errors == 1


def test_update_does_nothing_when_up_to_date(world):
    before = (world.root / upstream.MANIFEST).read_bytes()
    assert upstream.main(["update"]) == 0
    assert upstream.main(["verify"]) == 0
    assert (world.root / upstream.MANIFEST).read_bytes() == before


def test_update_copies_newer_files_and_records_them(world, monkeypatch):
    head = commit(world.source, "a.glsl", b"// MIT License\r\nnew", tag="v1.10")
    world.assets["v1.10"] = b"// MIT License\nasset\n"
    output = world.tmp / "output"
    monkeypatch.setenv("GITHUB_OUTPUT", str(output))
    assert upstream.main(["update"]) == 0
    assert (world.root / SHADER).read_bytes() == b"// MIT License\nnew\n"
    assert (world.root / ASSET).read_bytes() == b"// MIT License\nasset\n"
    vendored = upstream.load(world.root)["vendored"]
    assert [source["revision"] for source in vendored] == [head, "v1.10"]
    assert upstream.verify(world.root) == []
    values = dict(line.split("=", 1) for line in output.read_text(encoding="utf-8").splitlines())
    assert values["changed"] == "true"
    assert values["title"].startswith("chore(mpv): update vendored shaders (")
    body = pathlib.Path(values["body-path"]).read_text(encoding="utf-8")
    assert f"/compare/v1.0...v1.10" in body and SHADER in body


def test_update_warns_when_a_release_asset_changes_under_its_tag(world):
    world.assets["v1.0"] = b"// MIT License\nswapped\n"
    changes, errors = upstream.update(world.root)
    assert errors == []
    assert "same release tag" in upstream.body_for(changes)


@pytest.mark.parametrize("content, message", [
    (b"no notice\n", "no longer contains"),
    (b"// MIT License\n\0", "not a text file"),
    (b"// MIT License\n" + b"x" * upstream.MAX_BYTES, "larger than"),
])
def test_update_refuses_suspicious_content(world, capsys, content, message):
    world.assets["v1.0"] = content
    assert upstream.main(["update"]) == 1
    assert message in capsys.readouterr().out
    assert (world.root / ASSET).read_bytes() == OLD


def test_update_refuses_destinations_outside_the_shaders(world):
    manifest = upstream.load(world.root)
    manifest["vendored"][1]["files"][0]["dest"] = [".github/scripts/validate.py"]
    (world.root / upstream.MANIFEST).write_text(json.dumps(manifest), encoding="utf-8")
    world.assets["v1.0"] = b"// MIT License\nnew\n"
    with pytest.raises(upstream.UpstreamError, match="outside"):
        upstream.update(world.root)


@pytest.mark.parametrize("state, title", [("open", "anything"), ("closed", "same")])
def test_update_leaves_an_earlier_proposal_alone(world, monkeypatch, state, title):
    world.assets["v1.0"] = b"// MIT License\nnew\n"
    proposed = upstream.title_for(upstream.update(world.root)[0]) if title == "same" else title
    (world.root / ASSET).write_bytes(OLD)
    manifest = upstream.load(world.root)
    manifest["vendored"][1]["files"][0]["sha256"] = upstream.digest(OLD)
    (world.root / upstream.MANIFEST).write_text(json.dumps(manifest), encoding="utf-8")
    monkeypatch.setenv("GITHUB_REPOSITORY", "me/repo")
    monkeypatch.setattr(upstream, "gh", lambda *args: f"{state}\t{proposed}\n")
    assert upstream.main(["update"]) == 0
    assert (world.root / ASSET).read_bytes() == OLD
    assert upstream.load(world.root) == manifest


def test_closed_pull_request_with_another_title_does_not_block(monkeypatch):
    monkeypatch.setattr(upstream, "gh", lambda *args: "closed\told one\n")
    assert not upstream.already_proposed("me/repo", "new one")


def test_watch_stays_quiet_without_relevant_changes(world, capsys):
    commit(world.source, "unrelated.txt", b"x\n")
    assert upstream.main(["watch"]) == 0
    assert capsys.readouterr().out.count("no change") == 2


def test_watch_opens_issues_once(world, monkeypatch):
    head = commit(world.source, "lists/one.json", b"{}\n", tag="v2.0")
    posted, existing = [], []

    def fake_gh(*args):
        if args[0] == "-X":
            posted.append(args)
            return ""
        return "".join(f"{state}\t{title}\n" for state, title in existing)

    monkeypatch.setattr(upstream, "gh", fake_gh)
    monkeypatch.setenv("GITHUB_REPOSITORY", "me/repo")
    assert upstream.main(["watch"]) == 0
    titles = [args[4].removeprefix("title=") for args in posted]
    assert titles == ["upstream: Font changed (v2.0)", f"upstream: Groups changed ({head[:12]})"]

    posted.clear()
    existing += [("closed", titles[0]), ("open", "upstream: Groups changed (older)")]
    assert upstream.main(["watch"]) == 0
    assert posted == []


def test_watch_and_update_report_unreachable_sources(world, capsys):
    manifest = upstream.load(world.root)
    for source in manifest["vendored"] + manifest["watched"]:
        source["repo"] = (world.tmp / "gone").as_uri()
    (world.root / upstream.MANIFEST).write_text(json.dumps(manifest), encoding="utf-8")
    assert upstream.main(["watch"]) == 1
    assert upstream.main(["update"]) == 1
    assert "::error::A: git clone failed" in capsys.readouterr().out


def test_latest_tag_needs_a_match(world):
    with pytest.raises(upstream.UpstreamError, match="no tag matching"):
        upstream.latest_tag(world.source.as_uri(), r"\d+")


def test_compare_url_for_a_gist():
    source = {"repo": "https://gist.github.com/x/abc.git", "revision": "1"}
    assert upstream.compare_url(source, "2") == "https://gist.github.com/x/abc/revisions"


def test_download_accepts_only_https(monkeypatch):
    with pytest.raises(upstream.UpstreamError, match="not HTTPS"):
        upstream.download("file:///etc/passwd")

    def fail(url, timeout):
        raise OSError("offline")

    monkeypatch.setattr(upstream.urllib.request, "urlopen", fail)
    with pytest.raises(upstream.UpstreamError, match="cannot download"):
        upstream.download("https://example.invalid/a")


def test_download_reads_the_response(monkeypatch):
    class Response:
        def __enter__(self):
            return self

        def __exit__(self, *args):
            return False

        def read(self, limit):
            return b"data"

    monkeypatch.setattr(upstream.urllib.request, "urlopen", lambda url, timeout: Response())
    assert upstream.download("https://example.invalid/a") == b"data"


def test_gh_calls_the_rest_api(monkeypatch):
    seen = {}

    def fake_run(command, **kwargs):
        seen["command"] = command
        return subprocess.CompletedProcess(command, 0, stdout="ok")

    monkeypatch.setattr(upstream.subprocess, "run", fake_run)
    assert upstream.gh("repos/me/repo") == "ok"
    assert seen["command"] == ["gh", "api", "repos/me/repo"]

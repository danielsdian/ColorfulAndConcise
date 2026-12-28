"""Tests for update_changelogs.py: version bumps, bullets and a real git history."""

from __future__ import annotations

import subprocess

import pytest

import update_changelogs as uc


@pytest.mark.parametrize("commits, expected", [
    (["fix: a"], "1.2.4"),
    (["docs: a", "feat(css): b"], "1.3.0"),
    (["feat!: drop old layout"], "2.0.0"),
    (["refactor: x BREAKING"], "2.0.0"),
    (["fix: a [v5.0.0]"], "5.0.0"),
    (["fix: a [v2.0.0]", "fix: b [v1.0.5]"], "2.0.0"),
])
def test_next_version(commits, expected):
    assert uc.next_version("## 1.2.3\n\n- old\n", commits) == expected


@pytest.mark.parametrize("tag", ["1.0.0", "1.2.3"])
def test_next_version_ignores_a_tag_that_does_not_move_forward(tag):
    assert uc.next_version("## 1.2.3\n\n- old\n", [f"fix: a [v{tag}]"]) == "1.2.4"


def test_next_version_starts_new_changelogs_at_1_0_1():
    assert uc.next_version("", ["fix: first"]) == "1.0.1"


@pytest.mark.parametrize("subject, expected", [
    ("fix(css): keep trailer in card", "- Keep trailer in card."),
    ("feat: Add dark mode.", "- Add dark mode."),
    ("Update netflix.css [1.2.3]", "- Update netflix.css."),
    ("chore: ", None),
])
def test_bullet(subject, expected):
    assert uc.bullet(subject) == expected


@pytest.fixture
def repo(tmp_path, monkeypatch):
    monkeypatch.setattr(uc, "ROOT", tmp_path)
    for var in ("MANUAL_BEFORE_SHA", "PUSH_BEFORE_SHA", "AFTER_SHA"):
        monkeypatch.delenv(var, raising=False)
    git = lambda *a: subprocess.run(["git", *a], cwd=tmp_path, check=True, capture_output=True)  # noqa: E731
    git("init", "-q", "-b", "main")
    git("config", "user.email", "test@example.com")
    git("config", "user.name", "Test")
    (tmp_path / "CSS Skins").mkdir()
    return tmp_path, git


def commit(repo, rel, text, message):
    root, git = repo
    (root / rel).write_text(text, encoding="utf-8")
    git("add", "-A")
    git("commit", "-q", "-m", message)


def test_regenerates_every_entry_since_the_last_changelog_update(repo):
    root, _ = repo
    commit(repo, "CSS Skins/demo.css", "a {}\n", "feat: initial skin")
    commit(repo, "CSS Skins/demo_changelog.md", "## 1.0.0\n\n- Initial skin.\n", "docs(changelog): update")
    commit(repo, "CSS Skins/demo.css", "a { color: red; }\n", "fix(css): red links")
    commit(repo, "CSS Skins/demo.css", "a { color: blue; }\n", "fix(css): blue links [skip ci]")
    commit(repo, "CSS Skins/demo.css", "a { color: green; }\n", "Green links")

    assert uc.main([]) == 0

    text = (root / "CSS Skins/demo_changelog.md").read_text(encoding="utf-8")
    assert text == "## 1.0.1\n\n- Red links.\n- Green links.\n\n## 1.0.0\n\n- Initial skin.\n"


def test_dry_run_writes_nothing(repo, capsys):
    root, _ = repo
    commit(repo, "CSS Skins/demo.css", "a {}\n", "feat: initial skin")
    commit(repo, "CSS Skins/demo.css", "a { color: red; }\n", "fix: red links")

    assert uc.main(["--dry-run"]) == 0

    assert "--- CSS Skins/demo_changelog.md" in capsys.readouterr().out
    assert not (root / "CSS Skins/demo_changelog.md").exists()


@pytest.mark.parametrize("value, ok", [
    ("abc1234", True),
    ("0" * 40, True),
    ("abc12", False),
    ("--output=/tmp/x", False),
    ("HEAD~1", False),
    ("abc1234; rm -rf /", False),
])
def test_is_commit_sha(value, ok):
    assert uc.is_commit_sha(value) is ok


def test_main_rejects_non_sha_before(monkeypatch):
    monkeypatch.delenv("PUSH_BEFORE_SHA", raising=False)
    with pytest.raises(SystemExit):
        uc.main(["--dry-run", "--before", "--output=/tmp/x"])


def test_main_rejects_a_before_value_that_is_not_a_sha(monkeypatch):
    monkeypatch.delenv("PUSH_BEFORE_SHA", raising=False)
    with pytest.raises(SystemExit):
        uc.main(["--dry-run", "--before", "HEAD~1"])


def test_main_rejects_a_push_before_value_that_is_not_a_sha(monkeypatch):
    monkeypatch.setenv("PUSH_BEFORE_SHA", "main")
    with pytest.raises(SystemExit):
        uc.main(["--dry-run", "--before", ""])


@pytest.mark.parametrize("after", ["--output=/tmp/x", "main", "HEAD~1"])
def test_main_rejects_an_after_value_that_is_not_a_sha(monkeypatch, after):
    monkeypatch.delenv("PUSH_BEFORE_SHA", raising=False)
    monkeypatch.delenv("AFTER_SHA", raising=False)
    with pytest.raises(SystemExit):
        uc.main(["--dry-run", "--before", "", "--after", after])


def test_main_rejects_an_after_sha_env_that_is_not_a_sha(monkeypatch):
    monkeypatch.delenv("PUSH_BEFORE_SHA", raising=False)
    monkeypatch.setenv("AFTER_SHA", "-p")
    with pytest.raises(SystemExit):
        uc.main(["--dry-run", "--before", ""])


def head(repo, ref="HEAD"):
    root, _ = repo
    return subprocess.run(["git", "rev-parse", ref], cwd=root, check=True, capture_output=True, text=True).stdout.strip()


def test_start_commit_order(repo, monkeypatch):
    root, _ = repo
    commit(repo, "CSS Skins/demo.css", "a {}\n", "feat: initial skin")
    first = head(repo)
    # --before wins over everything.
    assert uc.start_commit("CSS Skins/demo_changelog.md", "HEAD", "abc1234", first) == "abc1234"
    # No changelog yet: the push's before SHA, unless it is the all-zero "new branch" SHA.
    assert uc.start_commit("CSS Skins/demo_changelog.md", "HEAD", "", first) == first
    assert uc.start_commit("CSS Skins/demo_changelog.md", "HEAD", "", "0" * 40) == "HEAD~1"
    # A changelog that exists but was never committed has no last update either.
    (root / "CSS Skins/demo_changelog.md").write_text("## 1.0.0\n", encoding="utf-8")
    assert uc.start_commit("CSS Skins/demo_changelog.md", "HEAD", "", "") == "HEAD~1"


def test_new_changelog_covers_the_whole_history_whatever_was_pushed(repo, monkeypatch):
    root, _ = repo
    commit(repo, "CSS Skins/demo.css", "a {}\n", "feat: initial skin")
    base = head(repo)
    commit(repo, "CSS Skins/demo.css", "a { color: red; }\n", "fix: red links")
    commit(repo, "CSS Skins/demo.css", "a { color: blue; }\n", "fix: blue links")
    monkeypatch.setenv("PUSH_BEFORE_SHA", base)

    assert uc.main([]) == 0

    text = (root / "CSS Skins/demo_changelog.md").read_text(encoding="utf-8")
    assert text == "## 1.0.2\n\n- Blue links.\n\n## 1.0.1\n\n- Red links.\n\n## 1.0.0\n\n- Initial release.\n"


def test_replay_with_before_does_not_start_a_changelog(repo):
    root, _ = repo
    commit(repo, "CSS Skins/demo.css", "a {}\n", "feat: initial skin")
    commit(repo, "CSS Skins/demo.css", "a { color: red; }\n", "fix: red links")

    assert uc.main(["--before", head(repo, "HEAD~1")]) == 0

    assert not (root / "CSS Skins/demo_changelog.md").exists()


def test_new_changelog_skips_commits_without_an_entry(repo):
    root, _ = repo
    commit(repo, "CSS Skins/demo.css", "a {}\n", "feat: initial skin")
    commit(repo, "CSS Skins/demo.css", "a { color: red; }\n", "chore:")
    commit(repo, "CSS Skins/demo.css", "a { color: blue; }\n", "fix: hidden [skip ci]")
    commit(repo, "CSS Skins/demo.css", "a { color: green; }\n", "feat: green links")

    assert uc.main([]) == 0

    text = (root / "CSS Skins/demo_changelog.md").read_text(encoding="utf-8")
    assert text == "## 1.1.0\n\n- Green links.\n\n## 1.0.0\n\n- Initial release.\n"


def test_commits_without_a_usable_subject_write_nothing(repo, capsys):
    root, _ = repo
    commit(repo, "CSS Skins/demo.css", "a {}\n", "feat: initial skin")
    commit(repo, "CSS Skins/demo_changelog.md", "## 1.0.0\n\n- Initial release.\n", "docs(changelog): update")
    commit(repo, "CSS Skins/demo.css", "a { color: red; }\n", "chore:")

    assert uc.main(["--dry-run"]) == 0

    # The pending range holds only "chore:", which has no text left for a bullet.
    assert capsys.readouterr().out == "No pending changelog entries.\n"


def test_script_entry_point(repo, monkeypatch, capsys):
    import pathlib
    import runpy
    import sys

    # runpy runs a fresh copy of the script, whose ROOT is this repository;
    # an empty range (HEAD..HEAD) in --dry-run mode only reads its history.
    sha = subprocess.run(["git", "rev-parse", "HEAD"], cwd=pathlib.Path(uc.__file__).parent,
                         check=True, capture_output=True, text=True).stdout.strip()
    monkeypatch.setattr(sys, "argv", ["update_changelogs.py", "--dry-run", "--before", sha, "--after", sha])
    with pytest.raises(SystemExit) as exit_info:
        runpy.run_path(uc.__file__, run_name="__main__")
    assert exit_info.value.code == 0
    assert capsys.readouterr().out == "No pending changelog entries.\n"


def test_regex_list_changelog_is_created_on_its_first_change(repo):
    root, _ = repo
    (root / "Regex").mkdir()
    commit(repo, "CSS Skins/demo.css", "a {}\n", "chore: before the list")
    commit(repo, "Regex/preferred-ptbr.json", "[]\n", "feat: add regex list")

    assert uc.main([]) == 0

    text = (root / "Regex/preferred-ptbr_changelog.md").read_text(encoding="utf-8")
    assert text == "## 1.0.0\n\n- Initial release.\n"


@pytest.mark.parametrize("pattern", uc.SOURCE_PATTERNS)
def test_every_matching_file_is_a_target(repo, pattern):
    root, _ = repo
    folder, name = pattern.split("/")
    (root / folder).mkdir(exist_ok=True)
    source = f"{folder}/{name.replace('*', 'new')}"
    commit(repo, source, "x\n", "feat: add a new item")

    assert uc.main([]) == 0

    text = (root / f"{folder}/new_changelog.md").read_text(encoding="utf-8")
    assert text == "## 1.0.0\n\n- Initial release.\n"


def test_workflow_runs_for_every_source_pattern():
    import pathlib

    workflow = pathlib.Path(uc.__file__).parents[1] / "workflows" / "update-changelogs.yml"
    text = workflow.read_text(encoding="utf-8")
    for pattern in uc.SOURCE_PATTERNS:
        assert f"- '{pattern}'" in text

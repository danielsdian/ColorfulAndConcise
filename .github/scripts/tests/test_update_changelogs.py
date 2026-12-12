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
])
def test_next_version(commits, expected):
    assert uc.next_version("## 1.2.3\n\n- old\n", commits) == expected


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


def test_fixed_targets_need_an_existing_changelog(repo):
    root, _ = repo
    (root / "SEL").mkdir()
    commit(repo, "SEL/trash-guides-ptbr.json", "[]\n", "feat: first")
    commit(repo, "SEL/trash-guides-ptbr.json", "[1]\n", "fix: second")

    assert uc.main([]) == 0

    assert not (root / "SEL/trash-guides-ptbr_changelog.md").exists()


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

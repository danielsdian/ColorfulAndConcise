"""Tests for the PT-BR template check and sync_template.py."""

from __future__ import annotations

import json
import shutil

import pytest

import sync_template
import validate as v

REPO = v.ROOT


@pytest.fixture
def repo(tmp_path, monkeypatch):
    for rel in (v.TEMPLATE, v.FORMATTERS[1]):
        (tmp_path / rel).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(REPO / rel, tmp_path / rel)
    for rel in ("SEL/trash-guides-ptbr.json", "Regex/preferred-ptbr.json", "QuickFilters/quick-filters-ptbr.json"):
        (tmp_path / rel).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(REPO / rel, tmp_path / rel)
    monkeypatch.setattr(v, "ROOT", tmp_path)
    monkeypatch.setattr(sync_template, "ROOT", tmp_path)
    return tmp_path


def check():
    reporter = v.Reporter(strict=False)
    v.check_template(reporter)
    return reporter.errors


def edit(repo, change):
    path = repo / v.TEMPLATE
    data = json.loads(path.read_text(encoding="utf-8"))
    change(data)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def test_the_committed_template_passes(repo):
    assert check() == 0


@pytest.mark.parametrize("change, errors", [
    (lambda t: t["metadata"].update(author="x" * 21), 1),
    (lambda t: t["metadata"].update(version="1.0"), 1),
    (lambda t: t["metadata"].update(tags=["a"] * 6), 1),
    (lambda t: t["config"].update(presets=[]), 1),
    (lambda t: t["config"].update(apiKey="x"), 1),
    (lambda t: t["config"].update(extra=v.RAW_MAIN + "SEL/missing.json"), 1),
    (lambda t: t.pop("config"), 1),
])
def test_rejects_a_bad_template(repo, change, errors):
    edit(repo, change)
    assert check() == errors


def test_sync_copies_a_changed_formatter(repo, capsys):
    (repo / v.FORMATTERS[1]).write_text('{\n  "name": "novo",\n  "description": "d"\n}\n', encoding="utf-8")
    assert check() == 1
    assert sync_template.main() == 0
    assert "bump metadata.version" in capsys.readouterr().out
    assert check() == 0
    assert sync_template.main() == 0
    assert "up to date" in capsys.readouterr().out


def test_nothing_to_check_without_a_template(repo):
    (repo / v.TEMPLATE).unlink()
    assert check() == 0

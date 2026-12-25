"""Tests for the checks of the emoji-free formatter variant."""

from __future__ import annotations

import json

import pytest

import validate as v


def formatter(token, extra=""):
    return json.dumps({"name": "n", "description": "{tools.removeLine}Video\n{stream." + token + "}" + extra}, indent=2) + "\n"


def write(root, rel, text):
    path = root / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


@pytest.fixture
def repo(tmp_path, monkeypatch):
    monkeypatch.setattr(v, "ROOT", tmp_path)
    write(tmp_path, v.FORMATTERS[0], formatter("resolution"))
    write(tmp_path, v.FORMATTERS[1], formatter("resolution"))
    return tmp_path


@pytest.mark.parametrize("mono, errors", [
    (formatter("resolution"), 0),
    (formatter("quality"), 2),
    ('{"name": "n"}\n', 2),
    ("{oops}\n", 1),
])
def test_mono_formatter_follows_the_english_tokens(repo, mono, errors):
    write(repo, v.MONO_FORMATTER, mono)
    reporter = v.Reporter(strict=False)
    v.check_formatters(reporter, None)
    assert reporter.errors == errors


@pytest.mark.parametrize("line, errors", [("4K Remux ★½ • ᴹᵇᵖˢ", 0), ("📀 4K", 1), ("⚡ Cached", 1)])
def test_mono_renders_may_not_contain_emoji(repo, line, errors):
    reporter = v.Reporter(strict=False)
    result = {"renders": {v.MONO_FORMATTER: {"case": {"name": ["n"], "description": [line]}}}}
    v.evaluate_renders(reporter, [{"label": "case", "expect": {}}], result)
    assert reporter.errors == errors

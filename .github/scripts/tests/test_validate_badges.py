"""Tests for the badge pack check."""

from __future__ import annotations

import json

import pytest

import validate as v

GOOD = {"label": "A", "match": "^PT-BR Tier 1$", "color": "#ffffff", "fields": ["rseMatched"]}


@pytest.fixture
def repo(tmp_path, monkeypatch):
    monkeypatch.setattr(v, "ROOT", tmp_path)
    (tmp_path / "SEL").mkdir()
    (tmp_path / "Badges").mkdir()
    (tmp_path / "SEL/trash-guides-ptbr.json").write_text(
        json.dumps([{"expression": "/*PT-BR Tier 1*/ streams"}]), encoding="utf-8")
    return tmp_path


def check(repo, pack):
    (repo / "Badges/p.json").write_text(pack if isinstance(pack, str) else json.dumps({"badges": pack}), encoding="utf-8")
    reporter = v.Reporter(strict=False)
    v.check_badges(reporter)
    return reporter.errors


def test_accepts_a_good_badge(repo):
    assert check(repo, [GOOD]) == 0


@pytest.mark.parametrize("change", [
    {"label": ""},
    {"extra": 1},
    {"fields": ["nope"]},
    {"color": "red"},
    {"match": "(?<!a)b"},
    {"match": "a++"},
    {"match": "("},
    {"match": "^PT-BR Tier 9$"},
])
def test_rejects_a_bad_badge(repo, change):
    assert check(repo, [{**GOOD, **change}]) >= 1


def test_rejects_a_file_that_is_not_a_pack(repo):
    assert check(repo, "{oops}") == 1


def test_badge_patterns_are_checked_for_redos(repo):
    check(repo, [GOOD])
    assert {"file": "Badges/p.json", "name": "A", "pattern": GOOD["match"], "flags": ""} in v._collect_regexes()


def test_a_pattern_for_a_split_tier_must_name_every_part():
    names = {"PT-BR Tier 1", "PT-BR Tier 1 B", "PT-BR Tier 1 Fansubs"}
    assert v.names_an_expression("PT-BR Tier 1", names)
    assert v.names_an_expression("PT-BR Tier 1( B| Fansubs)?", names)
    assert not v.names_an_expression("PT-BR Tier 1( B| Anime)?", names)
    assert not v.names_an_expression("PT-BR Tier 9", names)

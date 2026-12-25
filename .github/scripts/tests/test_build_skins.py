"""Tests for build_skins.py: tokens, slots, errors and the validator hook."""

from __future__ import annotations

import pytest

import build_skins as bs
import validate as v

BASE = "/* head */\n/* @slot top */\n\na { color: {{ink}}; }\n/* @slot end */\n"
THEME = "/* @token ink: red */\n\n/* @slot end */\n\nb { x: {{ink}}; }\n/* @end */\n"


def write(root, rel, text):
    path = root / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(text.encode("utf-8"))
    return path


@pytest.fixture
def skins(tmp_path, monkeypatch):
    write(tmp_path, "CSS Skins/src/base/01-a.css", BASE + "\n")
    write(tmp_path, "CSS Skins/src/themes/demo.css", THEME)
    monkeypatch.setattr(bs, "ROOT", tmp_path)
    return tmp_path


def test_fills_tokens_and_slots_and_empties_the_ones_left_out():
    assert bs.build(BASE, THEME) == "/* head */\n\na { color: red; }\nb { x: red; }\n"


@pytest.mark.parametrize("base, theme, message", [
    (BASE, "/* @token ink: red */\n/* @slot nope */\nx\n/* @end */\n", "no slot named nope"),
    (BASE, "", "no value for token ink"),
    (BASE, THEME + THEME, "filled twice"),
    (BASE + "/* @slot top */\n", THEME, "repeated slots: top"),
])
def test_rejects_what_cannot_be_built(base, theme, message):
    with pytest.raises(bs.SkinError, match=message):
        bs.build(base, theme)


def test_includes_shared_blocks_and_fills_their_tokens():
    theme = "/* @token ink: red */\n\n/* @slot end */\n\n/* @include blue */\n/* @end */\n"
    built = bs.build(BASE, theme, {"blue": "b { x: {{ink}}; }"})
    assert built == "/* head */\n\na { color: red; }\nb { x: red; }\n"
    # An include on the slot's first line still expands.
    assert "b { x: red; }" in bs.build(BASE, theme.replace("\n\n/* @include", "\n/* @include"), {"blue": "b { x: {{ink}}; }"})


def test_rejects_an_include_that_shares_its_line():
    with pytest.raises(bs.SkinError, match="line of its own"):
        bs.build("a {} /* @include blue */\n", "", {"blue": "b {}"})


@pytest.mark.parametrize("shared, message", [
    ({}, "no shared block named blue"),
    ({"blue": "/* @include blue */"}, "include of its own"),
])
def test_rejects_includes_that_cannot_be_filled(shared, message):
    with pytest.raises(bs.SkinError, match=message):
        bs.build("/* @include blue */\n", "", shared)


def test_reads_shared_files_and_reports_unused_ones(skins):
    theme = "/* @token ink: red */\n\n/* @slot end */\n\n/* @include blue */\n/* @end */\n"
    write(skins, "CSS Skins/src/themes/demo.css", theme)
    write(skins, "CSS Skins/src/shared/blue.css", "b { x: {{ink}}; }\n")
    assert "b { x: red; }" in bs.build_all(skins)[skins / "CSS Skins/demo.css"]
    write(skins, "CSS Skins/src/shared/green.css", "c {}\n")
    with pytest.raises(bs.SkinError, match="no skin includes the shared block green"):
        bs.build_all(skins)


def test_writes_stale_skins_and_reports_them_in_check_mode(skins, capsys):
    out = skins / "CSS Skins/demo.css"
    assert bs.main(["--check"]) == 1
    assert not out.exists()
    assert bs.main([]) == 0
    assert out.read_text(encoding="utf-8") == bs.build(BASE, THEME)
    assert bs.main(["--check"]) == 0
    assert "up to date" in capsys.readouterr().out


def test_reports_build_errors(skins, capsys):
    write(skins, "CSS Skins/src/themes/demo.css", "")
    assert bs.main([]) == 1
    assert "demo.css: no value for token ink" in capsys.readouterr().err


def test_needs_base_files(skins):
    (skins / "CSS Skins/src/base/01-a.css").unlink()
    with pytest.raises(bs.SkinError, match="no .css files"):
        bs.build_all(skins)


def test_validator_flags_stale_and_sourceless_skins(skins, monkeypatch, capsys):
    monkeypatch.setattr(v, "ROOT", skins)
    out = write(skins, "CSS Skins/demo.css", "edited by hand\n")
    extra = write(skins, "CSS Skins/extra.css", "a {}\n")
    reporter = v.Reporter(strict=False)
    v.check_skin_sources(reporter, [out, extra])
    assert reporter.errors == 2
    captured = capsys.readouterr()
    text = captured.out + captured.err
    assert "differs from its sources" in text and "no theme" in text


def test_validator_accepts_built_skins(skins, monkeypatch):
    monkeypatch.setattr(v, "ROOT", skins)
    bs.main([])
    reporter = v.Reporter(strict=False)
    v.check_skin_sources(reporter, [skins / "CSS Skins/demo.css"])
    assert reporter.errors == 0


def test_the_committed_skins_match_their_sources():
    assert bs.stale(bs.build_all(bs.ROOT)) == []

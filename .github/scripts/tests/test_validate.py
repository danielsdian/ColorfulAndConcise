"""Tests for validate.py: each check run against a small temporary repository."""

from __future__ import annotations

import json
import pathlib

import pytest

import validate


@pytest.fixture
def repo(tmp_path, monkeypatch):
    """A temporary ROOT without git, so tracked_files() walks the folder."""
    monkeypatch.setattr(validate, "ROOT", tmp_path)
    return tmp_path


def write(root: pathlib.Path, rel: str, text: str) -> pathlib.Path:
    path = root / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(text.encode("utf-8"))
    return path


def run(check, strict=False) -> validate.Reporter:
    reporter = validate.Reporter(strict=strict)
    check(reporter, None)
    return reporter


# --- hygiene ----------------------------------------------------------------

def test_hygiene_accepts_clean_files(repo):
    write(repo, "a.json", "{}\n")
    write(repo, "b.md", "Line with a Markdown break  \n")
    assert run(validate.check_hygiene).errors == 0


@pytest.mark.parametrize("text", ["{}", "{}\r\n", "﻿{}\n", "{} \n"])
def test_hygiene_rejects_missing_newline_crlf_bom_and_trailing_space(repo, text):
    write(repo, "a.json", text)
    assert run(validate.check_hygiene).errors == 1


# --- json -------------------------------------------------------------------

def test_json_accepts_canonical_layout(repo):
    write(repo, "a.json", json.dumps({"a": [1, 2]}, indent=2) + "\n")
    assert run(validate.check_json).errors == 0


@pytest.mark.parametrize("text", ['{"a": 1, "a": 2}\n', '{"a":1}\n', "{\n    \"a\": 1\n}\n", "{oops}\n"])
def test_json_rejects_duplicates_layout_and_syntax(repo, text):
    write(repo, "a.json", text)
    assert run(validate.check_json).errors == 1


# --- sel --------------------------------------------------------------------

def sel(*tiers):
    return json.dumps(
        [{"score": score, "expression": f"/*#Sterzeck*/ /*Tier {score}*/ " + " || ".join(f"releaseGroup('{g}')" for g in groups)}
         for score, groups in tiers],
        indent=2,
    ) + "\n"


def test_sel_accepts_valid_tiers(repo):
    write(repo, "SEL/trash-guides-ptbr.json", sel((10000, ["Alpha"]), (5000, ["Beta"]), (1000, ["Gamma"])))
    assert run(validate.check_sel).errors == 0


def test_sel_rejects_wrong_scores(repo):
    write(repo, "SEL/trash-guides-ptbr.json", sel((10000, ["Alpha"]), (4000, ["Beta"]), (1000, ["Gamma"])))
    assert run(validate.check_sel).errors == 1


def test_sel_rejects_groups_repeated_in_or_across_tiers(repo):
    write(repo, "SEL/trash-guides-ptbr.json", sel((10000, ["Alpha", "alpha"]), (5000, ["Beta"]), (1000, ["BETA"])))
    assert run(validate.check_sel).errors == 2


def test_sel_accepts_a_tier_split_into_parts(repo):
    tiers = json.loads(sel((10000, ["Alpha"]), (10000, ["Delta"]), (5000, ["Beta"]), (1000, ["Gamma"])))
    tiers[1]["expression"] = tiers[1]["expression"].replace("/*Tier 10000*/", "/*Tier 10000 B*/")
    write(repo, "SEL/trash-guides-ptbr.json", json.dumps(tiers, indent=2) + "\n")
    assert run(validate.check_sel).errors == 0


def test_sel_rejects_a_group_repeated_across_parts_of_a_tier(repo):
    tiers = json.loads(sel((10000, ["Alpha"]), (10000, ["alpha"]), (5000, ["Beta"]), (1000, ["Gamma"])))
    tiers[1]["expression"] = tiers[1]["expression"].replace("/*Tier 10000*/", "/*Tier 10000 B*/")
    write(repo, "SEL/trash-guides-ptbr.json", json.dumps(tiers, indent=2) + "\n")
    assert run(validate.check_sel).errors == 1


def test_sel_rejects_an_expression_over_the_default_limit(repo):
    groups = [f"Group{i}" for i in range(200)]
    write(repo, "SEL/trash-guides-ptbr.json", sel((10000, groups), (5000, ["Beta"]), (1000, ["Gamma"])))
    assert run(validate.check_sel).errors == 1


TRACK = {"score": 3000, "expression": "/*#Sterzeck*/ /*PT-BR Audio Track*/ audioTrack(streams, 'lang=Portuguese', '!commentary')"}


def with_tracks(*extra):
    tiers = json.loads(sel((10000, ["Alpha"]), (5000, ["Beta"]), (1000, ["Gamma"])))
    return json.dumps(tiers + list(extra), indent=2) + "\n"


def test_sel_accepts_a_track_tier_after_the_group_tiers(repo):
    write(repo, "SEL/trash-guides-ptbr.json", with_tracks(TRACK))
    assert run(validate.check_sel).errors == 0


def test_sel_accepts_a_keyword_tier(repo):
    keyword = {"score": 1000, "expression": "/*#Sterzeck*/ /*Globoplay Original*/ keyword(streams, 'filename,folderName', 'GLBO')"}
    write(repo, "SEL/trash-guides-ptbr.json", with_tracks(TRACK, keyword))
    assert run(validate.check_sel).errors == 0


def test_sel_track_tier_strings_are_not_groups(repo):
    # 'lang=Portuguese' is not a release group, so it never counts as a duplicate.
    write(repo, "SEL/trash-guides-ptbr.json", with_tracks(TRACK, dict(TRACK, expression=TRACK["expression"].replace("Audio", "Other"))))
    assert run(validate.check_sel).errors == 0


@pytest.mark.parametrize("bad", [
    dict(TRACK, score=6000),                                              # above TRACK_TIER_MAX
    dict(TRACK, score=True),                                              # a boolean is not a score
    dict(TRACK, expression="/*#Sterzeck*/ /*Cached*/ cached(streams)"),  # neither groups nor tracks
    dict(TRACK, expression="audioTrack(streams, 'lang=Portuguese')"),     # no name comment
    TRACK | {"expression": TRACK["expression"].replace("PT-BR Audio Track", "Tier 1000")},  # duplicate name
])
def test_sel_rejects_bad_track_tiers(repo, bad):
    write(repo, "SEL/trash-guides-ptbr.json", with_tracks(bad))
    assert run(validate.check_sel).errors == 1


def test_sel_requires_group_tiers_first(repo):
    tiers = json.loads(with_tracks(TRACK))
    write(repo, "SEL/trash-guides-ptbr.json", json.dumps([tiers[-1]] + tiers[:-1], indent=2) + "\n")
    assert run(validate.check_sel).errors == 1


def test_sel_warns_about_short_tier_one_groups(repo):
    write(repo, "SEL/trash-guides-ptbr.json", sel((10000, ["AB"]), (5000, ["Beta"]), (1000, ["Gamma"])))
    reporter = run(validate.check_sel)
    assert (reporter.errors, reporter.warnings) == (0, 1)


# --- formatters -------------------------------------------------------------

def formatter(*sections):
    body = "".join(f"{{tools.removeLine}}{name}\n{{stream.{token}}}\n" for name, token in sections)
    return json.dumps({"name": "x", "description": body}, indent=2) + "\n"


def test_formatters_accept_matching_translations(repo):
    write(repo, "Formatter/Sterzeck_formatter.json", formatter(("Video", "resolution")))
    write(repo, "Formatter/Sterzeck_formatter_ptbr.json", formatter(("Vídeo", "resolution")))
    assert run(validate.check_formatters).errors == 0


def test_formatters_reject_missing_token(repo):
    write(repo, "Formatter/Sterzeck_formatter.json", formatter(("Video", "resolution")))
    write(repo, "Formatter/Sterzeck_formatter_ptbr.json", formatter(("Vídeo", "quality")))
    assert run(validate.check_formatters).errors == 2


def test_formatters_enforce_community_file_budget(repo, monkeypatch):
    monkeypatch.setattr(validate, "FORMATTER_FILE_LIMIT", 40)
    write(repo, "Formatter/Sterzeck_formatter.json", formatter(("Video", "resolution")))
    write(repo, "Formatter/Sterzeck_formatter_ptbr.json", formatter(("Vídeo", "resolution")))
    assert run(validate.check_formatters).errors == 2  # one per file


def test_formatters_enforce_template_length(repo, monkeypatch):
    monkeypatch.setattr(validate, "FORMATTER_TEMPLATE_LIMIT", 20)
    write(repo, "Formatter/Sterzeck_formatter.json", formatter(("Video", "resolution")))
    write(repo, "Formatter/Sterzeck_formatter_ptbr.json", formatter(("Vídeo", "resolution")))
    assert run(validate.check_formatters).errors == 2  # each description is over 20 chars


# --- render (expectations; the network part needs node, npm and git) -------

EN, PT = validate.FORMATTERS


def rendered(en_lines, pt_lines=None, name=("⚡ RD",)):
    pt_lines = en_lines if pt_lines is None else pt_lines
    return {
        "diagnostics": {EN: {"name": [], "description": []}, PT: {"name": [], "description": []}},
        "renders": {
            EN: {"c": {"name": list(name), "description": en_lines}},
            PT: {"c": {"name": list(name), "description": pt_lines}},
        },
    }


def test_render_expectations_met():
    cases = [{"label": "c", "expect": {"all": {"lines": ["📀 4K"], "absent": ["{"]},
                                         "ptbr": {"lines": ["🗣️ Dublado"]}}}]
    reporter = validate.Reporter(strict=False)
    validate.evaluate_renders(reporter, cases, rendered(["📀 4K"], ["📀 4K", "🗣️ Dublado"]))
    assert reporter.errors == 0


def test_render_rejects_missing_line_and_forbidden_text():
    cases = [{"label": "c", "expect": {"en": {"lines": ["📀 4K"], "absent": ["RD"]}}}]
    reporter = validate.Reporter(strict=False)
    validate.evaluate_renders(reporter, cases, rendered(["📀 4K UHD"]))
    assert reporter.errors == 2  # the line is not whole, and the name has "RD"


def test_render_reports_engine_diagnostics_and_unrendered_cases():
    result = rendered(["x"])
    result["diagnostics"][EN]["description"] = ["unclosed {"]
    cases = [{"label": "other", "expect": {"en": {"lines": ["x"]}}}]
    reporter = validate.Reporter(strict=False)
    validate.evaluate_renders(reporter, cases, result)
    assert reporter.errors == 2


def test_render_without_node_is_a_missing_tool(repo, no_node):
    reporter = run(validate.check_render)
    assert (reporter.errors, reporter.warnings) == (0, 1)
    assert run(validate.check_render, strict=True).errors == 1


def test_render_is_opt_in():
    assert "render" in validate.OPT_IN_CHECKS


def test_render_cases_cover_both_formatters():
    cases = validate.load_json_strict(validate.read_text(validate.RENDER_CASES))["cases"]
    labels = [case["label"] for case in cases]
    assert len(labels) == len(set(labels)), "case labels must be unique"
    variants = {variant for case in cases for variant in case["expect"]}
    assert variants <= {"all", "en", "ptbr", "mono"}
    assert variants & {"all", "ptbr"} and variants & {"all", "en"}


# --- css (Netflix Sans guard and Netflix limits; syntax needs node) ----------

@pytest.fixture
def no_node(monkeypatch):
    monkeypatch.setattr(validate.shutil, "which", lambda name: None)


NETFLIX_OK = '@font-face { font-family: "Inter"; }\n:root { --nflx-font: "Inter", sans-serif; }\n'


def test_css_accepts_inter(repo, no_node):
    write(repo, "CSS Skins/netflix.css", NETFLIX_OK)
    reporter = run(validate.check_css)
    assert (reporter.errors, reporter.warnings) == (0, 1)  # the warning is "node missing"


@pytest.mark.parametrize("declaration", [
    'body { font-family: "Netflix Sans", sans-serif; }',
    'body { font: 400 16px Netflix_Sans; }',
    ':root { --nflx-font: "NetflixSans", sans-serif; }',
])
def test_css_rejects_netflix_sans_in_any_declaration(repo, no_node, declaration):
    write(repo, "CSS Skins/netflix.css", NETFLIX_OK + declaration + "\n")
    assert run(validate.check_css).errors == 1


def test_css_ignores_netflix_sans_in_comments(repo, no_node):
    write(repo, "CSS Skins/netflix.css", "/* Inter stands in for Netflix Sans */\n" + NETFLIX_OK)
    assert run(validate.check_css).errors == 0


@pytest.mark.parametrize("snippet", [
    "html { scroll-behavior: auto; }",
    "/* IE behavior */",
    "a { width: expression(1); }",
    "a { -moz-binding: url(x.xml); }",
    'a { background: url("javascript:x"); }',
])
def test_css_rejects_script_running_css_anywhere(repo, no_node, snippet):
    write(repo, "CSS Skins/apple-tv.css", snippet + "\n")
    write(repo, "CSS Skins/netflix.css", NETFLIX_OK)
    assert run(validate.check_css).errors == 1


def test_css_requires_exactly_one_font_face_in_netflix(repo, no_node):
    write(repo, "CSS Skins/netflix.css", NETFLIX_OK + '@font-face { font-family: "Inter"; }\n')
    assert run(validate.check_css).errors == 1


def test_css_enforces_netflix_size_limit(repo, no_node, monkeypatch):
    monkeypatch.setattr(validate, "NETFLIX_CSS_LIMIT", 10)
    write(repo, "CSS Skins/netflix.css", NETFLIX_OK)
    assert run(validate.check_css).errors == 1


def test_missing_tool_is_an_error_when_strict(repo, no_node):
    write(repo, "CSS Skins/netflix.css", NETFLIX_OK)
    assert run(validate.check_css, strict=True).errors == 1


@pytest.mark.parametrize(("returncode", "lines", "errors", "reported"), [
    (0, ["OK\t{path}"], 0, "OK: CSS Skins/netflix.css syntax (css-tree)"),
    (1, ["ERROR\t{path}\t3\tunexpected token"], 1, "ERROR: CSS Skins/netflix.css:3: CSS syntax: unexpected token"),
    (2, [], 1, "ERROR: css-syntax.js failed: boom"),
])
def test_css_reports_what_the_syntax_helper_prints(repo, monkeypatch, capsys, returncode, lines, errors, reported):
    path = write(repo, "CSS Skins/netflix.css", NETFLIX_OK)
    stdout = "".join(line.format(path=path) + "\n" for line in lines)
    monkeypatch.setattr(validate, "IN_CI", False)  # plain lines, also on GitHub Actions
    monkeypatch.setattr(validate.shutil, "which", lambda name: name)
    monkeypatch.setattr(validate, "_css_tree_node_path", lambda: str(repo))
    monkeypatch.setattr(
        validate.subprocess, "run",
        lambda cmd, **kwargs: validate.subprocess.CompletedProcess(cmd, returncode, stdout, "boom"),
    )
    assert run(validate.check_css).errors == errors
    output = capsys.readouterr()
    assert reported in (output.out + output.err).splitlines()


def test_css_without_the_npm_tools_is_a_missing_tool(repo, monkeypatch):
    write(repo, "CSS Skins/netflix.css", NETFLIX_OK)
    monkeypatch.setattr(validate.shutil, "which", lambda name: name)
    monkeypatch.setattr(validate, "_css_tree_node_path", lambda: None)
    assert run(validate.check_css, strict=True).errors == 1


# --- links ------------------------------------------------------------------

def test_links_find_broken_local_links_but_skip_code_and_urls(repo):
    write(repo, "docs/ok.md", "x\n")
    write(repo, "README.md", (
        "[ok](docs/ok.md) [space](CSS%20Skins/a.css) [anchor](#top) [web](https://example.com)\n"
        "`[code](missing.md)`\n[broken](missing.md)\n"
    ))
    write(repo, "CSS Skins/a.css", "a {}\n")
    _, broken, external = validate.scan_markdown()
    assert [target for _, target in broken] == ["missing.md"]
    assert list(external) == ["https://example.com"]


def test_cli_rejects_unknown_check():
    with pytest.raises(SystemExit):
        validate.main(["nope"])


# --- dco --------------------------------------------------------------------


@pytest.mark.parametrize("message", [
    "fix: thing\n\nSigned-off-by: Jane Doe <jane@example.com>\n",
    "feat: x\n\nCo-Authored-By: A <a@b.c>\nSigned-off-by: dependabot[bot] <support@github.com>",
])
def test_has_signoff_accepts_trailer(message):
    assert validate.has_signoff(message)


@pytest.mark.parametrize("message", [
    "fix: thing\n",
    "fix: thing\n\nSigned-off-by: Jane Doe\n",
    "fix: mention Signed-off-by: Jane <jane@example.com> inline\n",
])
def test_has_signoff_rejects_missing_or_malformed_trailer(message):
    assert not validate.has_signoff(message)


def _git(root, *args):
    import subprocess

    subprocess.run(["git", *args], cwd=root, check=True, capture_output=True,
                   env={"GIT_AUTHOR_NAME": "T", "GIT_AUTHOR_EMAIL": "t@example.com",
                        "GIT_COMMITTER_NAME": "T", "GIT_COMMITTER_EMAIL": "t@example.com",
                        "HOME": str(root), "PATH": __import__("os").environ["PATH"]})


@pytest.mark.skipif(__import__("shutil").which("git") is None, reason="git not installed")
def test_dco_flags_only_unsigned_commits(repo, monkeypatch):
    _git(repo, "init", "-q", "-b", "main")
    _git(repo, "commit", "-q", "--allow-empty", "-m", "base")
    _git(repo, "branch", "base")
    _git(repo, "commit", "-q", "--allow-empty", "-s", "-m", "signed")
    monkeypatch.setenv("DCO_BASE", "base")
    assert run(validate.check_dco).errors == 0
    _git(repo, "commit", "-q", "--allow-empty", "-m", "unsigned")
    assert run(validate.check_dco).errors == 1


# --- quick filters ----------------------------------------------------------

def pack(*filters):
    return json.dumps({"quickFilters": list(filters)}, ensure_ascii=False, indent=2) + "\n"


def test_quickfilters_accepts_valid_pack_naming_real_sel_tiers(repo):
    write(repo, "SEL/trash-guides-ptbr.json", json.dumps([{"score": 10000, "expression": "/*#Me*/ /*Tier A*/ x"}], indent=2) + "\n")
    write(repo, "QuickFilters/p.json", pack(
        {"name": "A", "query": "/^Tier A$/", "fields": ["rseMatched"]},
        {"name": "4K", "query": "/2160p/", "fields": ["resolution"]},
        {"name": "Words", "query": "remux atmos"},
    ))
    assert run(validate.check_quickfilters).errors == 0


def test_quickfilters_rejects_unknown_fields_bad_regex_missing_query_and_unknown_sel_name(repo):
    write(repo, "SEL/trash-guides-ptbr.json", json.dumps([{"score": 10000, "expression": "/*Tier A*/ x"}], indent=2) + "\n")
    write(repo, "QuickFilters/p.json", pack(
        {"name": "Bad field", "query": "x", "fields": ["nope"]},
        {"name": "Bad regex", "query": "/(/"},
        {"name": "No query"},
        {"name": "Ghost tier", "query": "/^Tier B$/", "fields": ["rseMatched"]},
    ))
    assert run(validate.check_quickfilters).errors == 4


def test_quickfilters_rejects_wrong_shape(repo):
    write(repo, "QuickFilters/p.json", json.dumps([{"name": "A", "query": "a"}], indent=2) + "\n")
    assert run(validate.check_quickfilters).errors == 1


# --- reuse ------------------------------------------------------------------

def test_reuse_accepts_annotated_files(repo):
    pytest.importorskip("reuse")
    write(repo, "LICENSES/MIT.txt", "MIT License\n")
    write(repo, "REUSE.toml", 'version = 1\n\n[[annotations]]\npath = "**"\nSPDX-FileCopyrightText = "2026 Someone"\nSPDX-License-Identifier = "MIT"\n')
    write(repo, "a.json", "{}\n")
    assert run(validate.check_reuse).errors == 0


def test_reuse_flags_files_without_licensing(repo):
    pytest.importorskip("reuse")
    write(repo, "LICENSES/MIT.txt", "MIT License\n")
    write(repo, "REUSE.toml", 'version = 1\n\n[[annotations]]\npath = "a.json"\nSPDX-FileCopyrightText = "2026 Someone"\nSPDX-License-Identifier = "MIT"\n')
    write(repo, "a.json", "{}\n")
    write(repo, "b.css", "a {}\n")
    reporter = run(validate.check_reuse)
    assert reporter.errors >= 1


def test_reuse_without_tool_is_a_missing_tool(repo, monkeypatch):
    import importlib.util

    real_find_spec = importlib.util.find_spec
    monkeypatch.setattr(importlib.util, "find_spec", lambda name, *a: None if name == "reuse" else real_find_spec(name, *a))
    assert run(validate.check_reuse).warnings == 1
    assert run(validate.check_reuse, strict=True).errors == 1

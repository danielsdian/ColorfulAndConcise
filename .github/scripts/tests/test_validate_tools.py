"""Tests for validate.py's tool handling, error paths and command line.

test_validate.py covers each check's rules on a small repository; this file
covers what happens around them: external tools (git, node, npm, luac,
esbuild) present, missing or failing, unreadable files, CI annotations and
`main()`. External tools are replaced by fakes, so nothing is installed or
fetched and the tests run offline.
"""

from __future__ import annotations

import io
import json
import pathlib
import runpy
import subprocess
import sys
import urllib.error

import pytest

import validate


@pytest.fixture(autouse=True)
def local_run(monkeypatch):
    """Report as a local run, even when the suite itself runs in GitHub Actions."""
    monkeypatch.delenv("GITHUB_ACTIONS", raising=False)
    monkeypatch.setattr(validate, "IN_CI", False)


@pytest.fixture
def repo(tmp_path, monkeypatch):
    """A temporary ROOT without git, so tracked_files() walks the folder."""
    root = tmp_path / "repo"
    root.mkdir()
    monkeypatch.setattr(validate, "ROOT", root)
    return root


@pytest.fixture
def temp(tmp_path, monkeypatch):
    """A private temp folder for the tool caches (esbuild, css-tree, AIOStreams)."""
    folder = tmp_path / "tmp"
    folder.mkdir()
    monkeypatch.setattr(validate.tempfile, "gettempdir", lambda: str(folder))
    return folder


def write(root: pathlib.Path, rel: str, text: str | bytes) -> pathlib.Path:
    path = root / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(text if isinstance(text, bytes) else text.encode("utf-8"))
    return path


def run(check, strict=False) -> validate.Reporter:
    reporter = validate.Reporter(strict=strict)
    check(reporter, None)
    return reporter


def done(returncode=0, stdout="", stderr=""):
    return subprocess.CompletedProcess([], returncode, stdout, stderr)


def which(*available):
    """A shutil.which that finds only the named tools, at /bin/<name>."""
    return lambda name: f"/bin/{name}" if name in available else None


class FakeRun:
    """Stands in for subprocess.run: answers by the program's name, records calls."""

    def __init__(self, **answers):
        self.answers = answers
        self.calls: list[list[str]] = []

    def __call__(self, cmd, *args, **kwargs):
        cmd = [str(part) for part in cmd]
        self.calls.append(cmd)
        answer = self.answers.get(pathlib.Path(cmd[0]).name, done())
        return answer(cmd, **kwargs) if callable(answer) else answer


# --- Reporter ---------------------------------------------------------------

def test_reporter_prints_ci_annotations(repo, monkeypatch, capsys):
    monkeypatch.setattr(validate, "IN_CI", True)
    reporter = validate.Reporter(strict=True)
    reporter.error("100% broken\nsecond line", repo / "a.json", 3)
    reporter.warning("careful", repo / "b.json")
    out = capsys.readouterr().out
    assert "::error file=a.json,line=3::100%25 broken%0Asecond line" in out
    assert "::warning file=b.json::careful" in out
    assert (reporter.errors, reporter.warnings) == (1, 1)


def test_reporter_keeps_paths_outside_the_repository(repo, tmp_path, capsys):
    validate.Reporter(strict=False).error("odd", tmp_path / "elsewhere.txt")
    assert f"{(tmp_path / 'elsewhere.txt').as_posix()}: odd" in capsys.readouterr().err


def test_reporter_without_a_path(capsys):
    validate.Reporter(strict=False).warning("plain")
    assert "WARNING: plain" in capsys.readouterr().err


# --- tracked_files ----------------------------------------------------------

@pytest.mark.skipif(validate.shutil.which("git") is None, reason="git not installed")
def test_tracked_files_lists_only_git_files(repo):
    write(repo, "tracked.json", "{}\n")
    write(repo, "untracked.json", "{}\n")
    git = lambda *a: subprocess.run(["git", *a], cwd=repo, check=True, capture_output=True)  # noqa: E731
    git("init", "-q")
    git("add", "tracked.json")
    assert validate.tracked_files() == [repo / "tracked.json"]


# --- hygiene ----------------------------------------------------------------

def test_hygiene_skips_binary_and_empty_files_and_rejects_bad_utf8(repo):
    write(repo, "image.bin", b"\x00\xff")
    write(repo, "empty.json", b"")
    write(repo, "latin1.md", b"caf\xe9\n")
    reporter = run(validate.check_hygiene)
    assert reporter.errors == 1


# --- formatters -------------------------------------------------------------

def test_formatters_report_unreadable_files(repo):
    write(repo, "Formatter/Sterzeck_formatter.json", "{oops}\n")
    assert run(validate.check_formatters).errors == 1


def test_formatters_report_different_keys_and_section_counts(repo):
    write(repo, "Formatter/Sterzeck_formatter.json", json.dumps({"name": "{tools.removeLine}A\n{tools.removeLine}B\n"}))
    write(repo, "Formatter/Sterzeck_formatter_ptbr.json", json.dumps({"title": "{tools.removeLine}A\n"}))
    assert run(validate.check_formatters).errors == 2


# --- render: fetching the engine ---------------------------------------------

def test_fetch_engine_uses_aiostreams_src(repo, tmp_path, monkeypatch):
    src = tmp_path / "aiostreams"
    write(src, validate.ENGINE_ENTRY, "export {};\n")
    monkeypatch.setenv("AIOSTREAMS_SRC", str(src))
    assert validate._fetch_engine(validate.Reporter(strict=False)) == src


def test_fetch_engine_rejects_aiostreams_src_without_engine(tmp_path, monkeypatch):
    monkeypatch.setenv("AIOSTREAMS_SRC", str(tmp_path))
    reporter = validate.Reporter(strict=True)
    assert validate._fetch_engine(reporter) is None
    assert reporter.errors == 1


def test_fetch_engine_needs_git(monkeypatch):
    monkeypatch.delenv("AIOSTREAMS_SRC", raising=False)
    monkeypatch.setattr(validate.shutil, "which", which())
    reporter = validate.Reporter(strict=True)
    assert validate._fetch_engine(reporter) is None
    assert reporter.errors == 1


def fake_git(entry=True):
    """A git that 'checks out' the engine entry into the -C folder (or the clone target)."""
    def answer(cmd, **kwargs):
        if "checkout" in cmd and entry:
            write(pathlib.Path(cmd[cmd.index("-C") + 1]), validate.ENGINE_ENTRY, "export {};\n")
        return done()
    return answer


def test_fetch_engine_clones_then_reuses_the_cache(temp, monkeypatch):
    monkeypatch.delenv("AIOSTREAMS_SRC", raising=False)
    monkeypatch.setattr(validate.shutil, "which", which("git"))
    fake = FakeRun(git=fake_git())
    monkeypatch.setattr(validate.subprocess, "run", fake)
    cache = temp / "colorfulandconcise-aiostreams"

    assert validate._fetch_engine(validate.Reporter(strict=True)) == cache
    assert fake.calls[0][1] == "clone" and fake.calls[-1][-1] == "HEAD"

    (cache / ".git").mkdir()
    fake.calls.clear()
    assert validate._fetch_engine(validate.Reporter(strict=True)) == cache
    assert "fetch" in fake.calls[0] and fake.calls[-1][-1] == "FETCH_HEAD"


def test_fetch_engine_reports_a_failed_git_step(temp, monkeypatch):
    monkeypatch.delenv("AIOSTREAMS_SRC", raising=False)
    monkeypatch.setattr(validate.shutil, "which", which("git"))
    monkeypatch.setattr(validate.subprocess, "run", FakeRun(git=done(128, stderr="network down")))
    reporter = validate.Reporter(strict=True)
    assert validate._fetch_engine(reporter) is None
    assert reporter.errors == 1


def test_fetch_engine_notices_a_moved_engine(temp, monkeypatch):
    monkeypatch.delenv("AIOSTREAMS_SRC", raising=False)
    monkeypatch.setattr(validate.shutil, "which", which("git"))
    monkeypatch.setattr(validate.subprocess, "run", FakeRun(git=fake_git(entry=False)))
    reporter = validate.Reporter(strict=True)
    assert validate._fetch_engine(reporter) is None
    assert reporter.errors == 1


# --- the locked npm tools ----------------------------------------------------

def npm_cache(temp: pathlib.Path) -> pathlib.Path:
    lock = (validate.NPM_DIR / "package-lock.json").read_bytes()
    return temp / f"colorfulandconcise-npm-{validate.hashlib.sha256(lock).hexdigest()[:12]}"


def test_npm_modules_reuses_a_finished_install(temp):
    write(npm_cache(temp), ".installed", "")
    assert validate._npm_modules() == str(npm_cache(temp) / "node_modules")


def test_npm_modules_needs_npm(temp, monkeypatch):
    monkeypatch.setattr(validate.shutil, "which", which())
    assert validate._npm_modules() is None
    assert validate._esbuild() is None


def test_npm_modules_reports_a_failed_install_and_tries_again(temp, monkeypatch, capsys):
    monkeypatch.setattr(validate.shutil, "which", which("npm"))
    monkeypatch.setattr(validate.subprocess, "run", FakeRun(npm=done(1, "", "E404")))
    assert validate._npm_modules() is None
    assert "E404" in capsys.readouterr().err
    assert not (npm_cache(temp) / ".installed").exists()


def test_npm_modules_installs_the_locked_versions_without_scripts(temp, monkeypatch):
    def npm(cmd, **kwargs):
        assert cmd[1:3] == ["ci", "--ignore-scripts"]
        assert cmd[-1] == str(npm_cache(temp))
        for name in validate.NPM_PACKAGE_FILES:
            assert (npm_cache(temp) / name).read_bytes() == (validate.NPM_DIR / name).read_bytes()
        return done()

    monkeypatch.setattr(validate.shutil, "which", which("npm"))
    monkeypatch.setattr(validate.subprocess, "run", FakeRun(npm=npm))
    assert validate._npm_modules() == str(npm_cache(temp) / "node_modules")
    assert validate._esbuild() == validate._npm_bin(str(npm_cache(temp) / "node_modules"), "esbuild")


# --- render: the whole check --------------------------------------------------

@pytest.fixture
def render_tools(repo, tmp_path, monkeypatch):
    """node and esbuild found, and an AIOStreams checkout given by AIOSTREAMS_SRC."""
    src = tmp_path / "aiostreams"
    write(src, validate.ENGINE_ENTRY, "export {};\n")
    monkeypatch.setenv("AIOSTREAMS_SRC", str(src))
    monkeypatch.setattr(validate.shutil, "which", which("node"))
    monkeypatch.setattr(validate, "_esbuild", lambda: "/bin/esbuild")
    cases = {"cases": [{"label": "c", "expect": {"all": {"lines": ["4K"]}}}]}
    monkeypatch.setattr(validate, "RENDER_CASES", write(tmp_path, "cases.json", json.dumps(cases)))
    return src


def render_output(line="4K"):
    files = validate.FORMATTERS
    return json.dumps({
        "diagnostics": {f: {} for f in files},
        "renders": {f: {"c": {"name": ["RD"], "description": [line]}} for f in files},
    })


def test_render_passes_with_the_engine_output(render_tools, monkeypatch, capsys):
    fake = FakeRun(git=done(0, "abc1234\n"), esbuild=done(), node=done(0, render_output()))
    monkeypatch.setattr(validate.subprocess, "run", fake)
    reporter = run(validate.check_render, strict=True)
    assert (reporter.errors, reporter.warnings) == (0, 0)
    assert "abc1234" in capsys.readouterr().out
    assert fake.calls[-1][1].endswith("formatter-render.mjs")


def test_render_reports_failed_expectations(render_tools, monkeypatch):
    monkeypatch.setattr(validate.subprocess, "run", FakeRun(node=done(0, render_output("HD"))))
    assert run(validate.check_render, strict=True).errors == 2  # one per formatter


def test_render_reports_a_failed_bundle(render_tools, monkeypatch):
    monkeypatch.setattr(validate.subprocess, "run", FakeRun(esbuild=done(1, stderr="syntax error")))
    assert run(validate.check_render, strict=True).errors == 1


def test_render_reports_a_failed_helper(render_tools, monkeypatch):
    monkeypatch.setattr(validate.subprocess, "run", FakeRun(node=done(2, stderr="cannot load")))
    assert run(validate.check_render, strict=True).errors == 1


def test_render_needs_esbuild(render_tools, monkeypatch):
    monkeypatch.setattr(validate, "_esbuild", lambda: None)
    assert run(validate.check_render, strict=True).errors == 1


def test_render_stops_without_an_engine(render_tools, monkeypatch):
    monkeypatch.setenv("AIOSTREAMS_SRC", str(render_tools.parent / "missing"))
    assert run(validate.check_render, strict=True).errors == 1


# --- sel and quick filters ----------------------------------------------------

def test_sel_reports_an_unreadable_file(repo):
    write(repo, "SEL/trash-guides-ptbr.json", "[oops]\n")
    assert run(validate.check_sel).errors == 1


def test_sel_without_group_tiers_skips_the_short_group_warning(repo):
    write(repo, "SEL/trash-guides-ptbr.json", "[]\n")
    reporter = run(validate.check_sel)
    assert (reporter.errors, reporter.warnings) == (1, 0)  # scores [] instead of the three tiers


def test_quickfilters_without_packs_does_nothing(repo, capsys):
    assert run(validate.check_quickfilters).errors == 0
    assert capsys.readouterr().out == ""


def test_quickfilters_report_unreadable_packs_and_duplicate_names(repo):
    write(repo, "QuickFilters/bad.json", "{oops}\n")
    write(repo, "QuickFilters/dupes.json", json.dumps({"quickFilters": [{"name": "A", "query": "a"}, {"name": "A", "query": "b"}]}))
    assert run(validate.check_quickfilters).errors == 2


# --- yaml -------------------------------------------------------------------

def test_yaml_accepts_valid_and_points_at_the_bad_line(repo):
    write(repo, "ok.yml", "a: 1\n")
    write(repo, "bad.yaml", "a: 1\nb: [\n")
    assert run(validate.check_yaml).errors == 1


def test_yaml_error_without_a_position(repo, monkeypatch):
    yaml = pytest.importorskip("yaml")
    write(repo, "a.yml", "a: 1\n")

    def broken(text):
        raise yaml.YAMLError("no position")

    monkeypatch.setattr(yaml, "safe_load", broken)
    assert run(validate.check_yaml).errors == 1


def test_yaml_without_pyyaml_is_a_missing_tool(repo, monkeypatch):
    monkeypatch.setitem(sys.modules, "yaml", None)  # import yaml raises ImportError
    reporter = run(validate.check_yaml)
    assert (reporter.errors, reporter.warnings) == (0, 1)


# --- css: css-tree ------------------------------------------------------------

def test_css_tree_from_node_path(tmp_path, monkeypatch):
    (tmp_path / "css-tree").mkdir()
    monkeypatch.setenv("NODE_PATH", str(tmp_path))
    assert validate._css_tree_node_path() == str(tmp_path)


def test_css_tree_otherwise_comes_from_the_locked_install(tmp_path, monkeypatch):
    monkeypatch.setenv("NODE_PATH", str(tmp_path))  # no css-tree there
    monkeypatch.setattr(validate, "_npm_modules", lambda: "/locked")
    assert validate._css_tree_node_path() == "/locked"


# --- css: the syntax helper's output --------------------------------------------

NETFLIX = '@font-face { font-family: "Inter"; }\n'


def test_css_reads_the_syntax_helper_output(repo, monkeypatch):
    skin = write(repo, "CSS Skins/netflix.css", NETFLIX)
    output = f"OK\t{skin}\nERROR\t{skin}\t7\tUnexpected token\nERROR\t{skin}\t\tNo line\nnoise\n"
    monkeypatch.setattr(validate.shutil, "which", which("node"))
    monkeypatch.setattr(validate, "_css_tree_node_path", lambda: "/modules")
    fake = FakeRun(node=done(1, output))
    monkeypatch.setattr(validate.subprocess, "run", fake)
    assert run(validate.check_css, strict=True).errors == 2
    assert fake.calls[0][1].endswith("css-syntax.js")


def test_css_reports_a_crashed_syntax_helper(repo, monkeypatch):
    write(repo, "CSS Skins/netflix.css", NETFLIX)
    monkeypatch.setattr(validate.shutil, "which", which("node"))
    monkeypatch.setattr(validate, "_css_tree_node_path", lambda: "/modules")
    monkeypatch.setattr(validate.subprocess, "run", FakeRun(node=done(2, "", "css-tree not found")))
    assert run(validate.check_css, strict=True).errors == 1


def test_css_without_css_tree_is_a_missing_tool(repo, monkeypatch):
    write(repo, "CSS Skins/netflix.css", NETFLIX)
    monkeypatch.setattr(validate.shutil, "which", which("node"))
    monkeypatch.setattr(validate, "_css_tree_node_path", lambda: None)
    reporter = run(validate.check_css)
    assert (reporter.errors, reporter.warnings) == (0, 1)


def test_css_rejects_the_embedded_netflix_icon_font(repo, monkeypatch):
    monkeypatch.setattr(validate.shutil, "which", which())
    write(repo, "CSS Skins/netflix.css", NETFLIX + "/* NetflixSans-Icon */\n")
    assert run(validate.check_css).errors == 1


def test_css_without_netflix_skips_its_limits(repo, monkeypatch, capsys):
    monkeypatch.setattr(validate.shutil, "which", which())
    write(repo, "CSS Skins/apple-tv.css", "a { color: red; }\n")
    assert run(validate.check_css).errors == 0
    assert "@font-face" not in capsys.readouterr().out


# --- mpv --------------------------------------------------------------------

def test_find_luac_wants_lua_5_4(monkeypatch):
    versions = {"luac5.4": "Lua 5.3.6", "luac": "Lua 5.4.7  Copyright (C) 1994-2024"}
    monkeypatch.setattr(validate.shutil, "which", which("luac5.4", "luac"))
    monkeypatch.setattr(validate.subprocess, "run", lambda cmd, **kw: done(0, versions[pathlib.Path(cmd[0]).name]))
    assert validate._find_luac() == "/bin/luac"


def test_find_luac_without_lua(monkeypatch):
    monkeypatch.setattr(validate.shutil, "which", which())
    assert validate._find_luac() is None


SHADER = "// SPDX-License-Identifier: MIT\n//!HOOK MAIN\n//!BIND HOOKED\n//!DESC demo\n"


def test_mpv_checks_lua_syntax_and_shader_headers(repo, monkeypatch):
    write(repo, "mpvconf/ok.lua", "print(1)\n")
    write(repo, "mpvconf/bad.lua", "print(\n")
    write(repo, "mpvconf/ok.glsl", SHADER)
    write(repo, "mpvconf/no-hook.glsl", SHADER.replace("//!HOOK MAIN\n", ""))
    write(repo, "mpvconf/no-license.glsl", SHADER.replace("// SPDX-License-Identifier: MIT\n", ""))
    monkeypatch.setattr(validate, "_find_luac", lambda: "/bin/luac")

    def luac(cmd, **kwargs):
        if cmd[0] == "git":  # tracked_files(): no git here, walk the folder
            raise OSError("git not found")
        return done(1, "", "luac: bad.lua:2: unexpected symbol") if cmd[-1].endswith("bad.lua") else done()

    monkeypatch.setattr(validate.subprocess, "run", luac)
    assert run(validate.check_mpv).errors == 3  # bad.lua, no-hook.glsl, no-license.glsl


def test_mpv_without_luac_is_a_missing_tool(repo, monkeypatch):
    write(repo, "mpvconf/ok.lua", "print(1)\n")
    monkeypatch.setattr(validate, "_find_luac", lambda: None)
    reporter = run(validate.check_mpv)
    assert (reporter.errors, reporter.warnings) == (0, 1)


# --- links ------------------------------------------------------------------

def test_links_check_reports_each_broken_link(repo):
    write(repo, "README.md", "[a](missing.md) [b](also-missing.md)\n")
    assert run(validate.check_links).errors == 2


def test_links_check_passes(repo, capsys):
    write(repo, "README.md", "[self](README.md)\n")
    assert run(validate.check_links).errors == 0
    assert "Local links across 1 Markdown files" in capsys.readouterr().out


def test_external_links(repo, monkeypatch):
    write(repo, "README.md", "\n".join([
        "<https://ok.example>",
        "<https://bots.example>",
        "<https://gone.example>",
        "<https://down.example>",
    ]) + "\n")

    class Response:
        status = 200

        def __enter__(self):
            return self

        def __exit__(self, *exc):
            return False

    def urlopen(req, timeout):
        url = req.full_url
        if "bots" in url:
            raise urllib.error.HTTPError(url, 403, "Forbidden", {}, None)
        if "gone" in url:
            raise urllib.error.HTTPError(url, 404, "Not Found", {}, None)
        if "down" in url:
            raise OSError("connection refused")
        return Response()

    monkeypatch.setattr(validate.urllib.request, "urlopen", urlopen)
    assert run(validate.check_external_links).errors == 2  # 404 and the network error


def test_external_links_all_alive(repo, monkeypatch, capsys):
    write(repo, "README.md", "\n")
    assert run(validate.check_external_links).errors == 0
    assert "0 external links" in capsys.readouterr().out


# --- tests ------------------------------------------------------------------

@pytest.fixture
def node_tests_pass(monkeypatch):
    """check_tests() also runs the node tests; these tests are about pytest."""
    monkeypatch.setattr(validate, "_run_node_tests", lambda r, *extra: True)


def test_tests_check_passes(node_tests_pass, monkeypatch):
    monkeypatch.setattr(validate.subprocess, "run", lambda *a, **kw: done(0, "....\n4 passed in 0.1s\n"))
    assert run(validate.check_tests).errors == 0


def test_tests_check_fails(node_tests_pass, monkeypatch, capsys):
    monkeypatch.setattr(validate.subprocess, "run", lambda *a, **kw: done(1, "", ""))
    assert run(validate.check_tests).errors == 1
    assert "no output" in capsys.readouterr().err


def test_tests_check_without_pytest_is_a_missing_tool(node_tests_pass, monkeypatch):
    import importlib.util

    monkeypatch.setattr(importlib.util, "find_spec", lambda name, *a: None)
    reporter = run(validate.check_tests, strict=True)
    assert reporter.errors == 1


TAP = "TAP version 13\nok 1 - a\n1..9\n# tests 9\n# pass 9\n# fail 0\n"


def test_node_tests_pass(repo, monkeypatch):
    monkeypatch.setattr(validate.shutil, "which", which("node"))
    fake = FakeRun(node=done(0, TAP))
    monkeypatch.setattr(validate.subprocess, "run", fake)
    reporter = validate.Reporter(strict=True)
    assert validate._run_node_tests(reporter, "--extra") is True
    assert reporter.errors == 0
    command = fake.calls[0]
    assert command[1:5] == ["--test", "--test-reporter=tap", "--test-reporter-destination=stdout", "--extra"]
    assert {pathlib.Path(c).name for c in command[5:]} == {
        "css-syntax.test.js", "formatter-render.test.js", "preferred-regex.test.js",
        "regex-redos.test.js", "sel-validate.test.js",
    }


def test_node_tests_fail(monkeypatch, capsys):
    monkeypatch.setattr(validate.shutil, "which", which("node"))
    monkeypatch.setattr(validate.subprocess, "run", FakeRun(node=done(1, "not ok 1 - a\n# tests 9\n# fail 1\n")))
    reporter = validate.Reporter(strict=True)
    assert validate._run_node_tests(reporter) is False
    assert "node helper tests failed: 9 test(s), 1 failed" in capsys.readouterr().err


def test_node_tests_without_node(monkeypatch):
    monkeypatch.setattr(validate.shutil, "which", which())
    reporter = validate.Reporter(strict=False)
    assert validate._run_node_tests(reporter) is False
    assert reporter.warnings == 1


# --- coverage -----------------------------------------------------------------

def lcov_record(path: str, line: int = 1) -> str:
    return f"TN:\nSF:{path}\nDA:{line},1\nLF:1\nLH:1\nend_of_record\n"


def test_script_lcov_keeps_only_the_helpers(monkeypatch, tmp_path):
    monkeypatch.setattr(validate, "ROOT", tmp_path)
    monkeypatch.setattr(validate, "SCRIPTS", tmp_path / ".github" / "scripts")
    raw = (
        lcov_record(".github/scripts/css-syntax.js", 3)
        + lcov_record(".github/scripts/tests/css-syntax.test.js")
        + lcov_record("../../tmp/css-syntax-test-x/css-tree/index.js")
        + lcov_record("./.github/scripts/formatter-render.mjs", 5)
        + "garbage without a source\n"
    )
    assert validate._script_lcov(raw) == (
        lcov_record(".github/scripts/css-syntax.js", 3) + lcov_record(".github/scripts/formatter-render.mjs", 5)
    )


@pytest.fixture
def coverage_tools(repo, monkeypatch):
    """coverage.py, pytest and node found; subprocess.run faked per program."""
    import importlib.util

    monkeypatch.setattr(importlib.util, "find_spec", lambda name, *a: object())
    monkeypatch.setattr(validate.shutil, "which", which("node"))
    return repo


def python_coverage(results):
    """A fake `python -m coverage ...`: answers run/xml/report from `results`."""
    def answer(cmd, **kwargs):
        assert kwargs["env"]["COVERAGE_RCFILE"].endswith("coveragerc")
        step = cmd[3]
        if step == "xml":
            pathlib.Path(cmd[cmd.index("-o") + 1]).write_text("<coverage/>\n", encoding="utf-8")
        return results[step]
    return answer


def node_coverage(cmd, **kwargs):
    destination = next(c.split("=", 1)[1] for c in reversed(cmd) if c.startswith("--test-reporter-destination="))
    pathlib.Path(destination).write_text(
        lcov_record(".github/scripts/css-syntax.js") + lcov_record(".github/scripts/tests/a.test.js"), encoding="utf-8",
    )
    return done(0, TAP)


def test_coverage_writes_both_reports(coverage_tools, monkeypatch, capsys):
    monkeypatch.setattr(validate, "SCRIPTS", coverage_tools / ".github" / "scripts")
    results = {"run": done(0, "141 passed"), "xml": done(), "report": done(0, "100\n")}
    monkeypatch.setattr(validate.subprocess, "run", FakeRun(
        **{pathlib.Path(validate.sys.executable).name: python_coverage(results), "node": node_coverage},
    ))
    reporter = run(validate.check_coverage, strict=True)
    assert reporter.errors == 0
    out = coverage_tools / "coverage"
    assert (out / "coverage.xml").read_text(encoding="utf-8") == "<coverage/>\n"
    assert (out / "lcov.info").read_text(encoding="utf-8") == lcov_record(".github/scripts/css-syntax.js")
    assert "relative_files = True" in (out / "coveragerc").read_text(encoding="utf-8")
    printed = capsys.readouterr().out
    assert "Python coverage 100% (coverage/coverage.xml)" in printed
    assert "Node helper coverage for 1 file(s)" in printed


def test_coverage_reports_failing_tests(coverage_tools, monkeypatch):
    results = {"run": done(1, "1 failed")}
    monkeypatch.setattr(validate.subprocess, "run", FakeRun(
        **{pathlib.Path(validate.sys.executable).name: python_coverage(results), "node": done(1, "# fail 1\n")},
    ))
    reporter = run(validate.check_coverage, strict=True)
    assert reporter.errors == 2  # pytest and node
    assert not (coverage_tools / "coverage" / "coverage.xml").exists()
    assert not (coverage_tools / "coverage" / "lcov.info").exists()


def test_coverage_without_tools_is_a_missing_tool(repo, monkeypatch):
    import importlib.util

    monkeypatch.setattr(importlib.util, "find_spec", lambda name, *a: None)
    monkeypatch.setattr(validate.shutil, "which", which())
    reporter = run(validate.check_coverage)
    assert (reporter.errors, reporter.warnings) == (0, 2)


def test_coverage_is_opt_in():
    assert "coverage" in validate.OPT_IN_CHECKS


# --- dco --------------------------------------------------------------------

def test_dco_without_a_base_is_a_missing_tool(repo, monkeypatch):
    monkeypatch.setattr(validate.subprocess, "run", lambda *a, **kw: done(128, "", "unknown revision"))
    monkeypatch.setenv("DCO_BASE", "nope")
    assert run(validate.check_dco, strict=True).errors == 1


def test_dco_names_a_commit_without_a_message(repo, monkeypatch):
    def git(cmd, **kwargs):
        return done(0, "abcdef1234\n") if "rev-list" in cmd else done(0, "\n")

    monkeypatch.setattr(validate.subprocess, "run", git)
    reporter = validate.Reporter(strict=False)
    validate.check_dco(reporter, None)
    assert reporter.errors == 1


# --- main -------------------------------------------------------------------

def test_main_lists_the_checks(capsys):
    assert validate.main(["--list"]) == 0
    out = capsys.readouterr().out
    assert "hygiene" in out and "render" in out and "[only when named]" in out


def test_main_runs_the_named_checks(repo, monkeypatch, capsys):
    write(repo, "a.json", "{}\n")
    monkeypatch.chdir(repo)
    assert validate.main(["json"]) == 0
    assert "Validation passed: 0 error(s)" in capsys.readouterr().out


def test_main_quiet_prints_only_errors_skipped_checks_and_summary(repo, monkeypatch, capsys):
    def noisy(reporter, args):
        reporter.ok("fine")
        reporter.warning("routine note")
        reporter.missing_tool("tool is not installed")

    monkeypatch.setattr(validate, "CHECKS", {"noisy": noisy})
    monkeypatch.setattr(validate, "IN_CI", False)
    monkeypatch.chdir(repo)
    assert validate.main(["--quiet", "noisy"]) == 0
    captured = capsys.readouterr()
    assert captured.out == "\nValidation passed: 0 error(s), 2 warning(s)\n"
    assert "tool is not installed" in captured.err and "routine note" not in captured.err


def test_main_fails_on_errors_with_ci_groups(repo, monkeypatch, capsys):
    write(repo, "a.json", "{oops}\n")
    monkeypatch.chdir(repo)
    monkeypatch.setattr(validate, "IN_CI", True)
    assert validate.main(["json"]) == 1
    captured = capsys.readouterr()
    assert "::group::json" in captured.out and "::endgroup::" in captured.out
    assert "Validation FAILED" in captured.err


def test_main_runs_every_offline_check_by_default(repo, monkeypatch):
    called = []
    fakes = {name: (lambda n: lambda r, a: called.append(n))(name) for name in validate.CHECKS}
    monkeypatch.setattr(validate, "CHECKS", fakes)
    monkeypatch.chdir(repo)
    assert validate.main([]) == 0
    assert called == [name for name in fakes if name not in validate.OPT_IN_CHECKS]


def test_main_tolerates_streams_without_reconfigure(monkeypatch):
    monkeypatch.setattr(sys, "stdout", io.StringIO())
    monkeypatch.setattr(sys, "stderr", io.StringIO())
    assert validate.main(["--list"]) == 0
    assert "hygiene" in sys.stdout.getvalue()


def test_script_entry_point(monkeypatch, capsys):
    monkeypatch.setattr(sys, "argv", ["validate.py", "--list"])
    with pytest.raises(SystemExit) as exit_info:
        runpy.run_path(validate.__file__, run_name="__main__")
    assert exit_info.value.code == 0
    assert "hygiene" in capsys.readouterr().out



# --- redos --------------------------------------------------------------------

@pytest.fixture
def redos_tools(repo, monkeypatch):
    write(repo, "Regex/list.json", json.dumps([{"name": "a", "pattern": "/a+/i"}, {"name": "b", "pattern": "(?i)b"}]))
    write(repo, "QuickFilters/pack.json", json.dumps({"quickFilters": [
        {"name": "re", "query": "/c/"}, {"name": "plain text", "query": "c++"},
    ]}))
    write(repo, "QuickFilters/broken.json", "{oops}\n")
    monkeypatch.setattr(validate.shutil, "which", which("node"))
    monkeypatch.setattr(validate, "_npm_modules", lambda: "/locked")


def redos_answer(**by_name):
    def node(cmd, **kwargs):
        asked = json.loads(kwargs["input"])
        return done(0, json.dumps([{**item, **by_name.get(item["name"], {"status": "safe"})} for item in asked]))

    return node


def test_redos_collects_every_regex_with_its_flags(redos_tools):
    assert [(r["name"], r["pattern"], r["flags"]) for r in validate._collect_regexes()] == [
        ("a", "a+", "i"), ("b", "b", "i"), ("re", "c", ""),
    ]


def test_redos_reads_a_bare_pattern_without_flags():
    assert validate._regex_parts("a|b") == ("a|b", "")


def test_redos_passes_safe_regexes(redos_tools, monkeypatch, capsys):
    monkeypatch.setattr(validate.subprocess, "run", FakeRun(node=redos_answer()))
    reporter = run(validate.check_redos)
    assert (reporter.errors, reporter.warnings) == (0, 0)
    assert "3 regex(es)" in capsys.readouterr().out


def test_redos_warns_on_quadratic_and_undecided_regexes(redos_tools, monkeypatch):
    fake = FakeRun(node=redos_answer(
        a={"status": "vulnerable", "type": "polynomial", "degree": 2},
        b={"status": "unknown", "detail": "timeout"},
    ))
    monkeypatch.setattr(validate.subprocess, "run", fake)
    reporter = run(validate.check_redos)
    assert (reporter.errors, reporter.warnings) == (0, 2)


def test_redos_fails_on_catastrophic_backtracking(redos_tools, monkeypatch):
    fake = FakeRun(node=redos_answer(
        a={"status": "vulnerable", "type": "exponential"},
        b={"status": "vulnerable", "type": "polynomial", "degree": 3},
    ))
    monkeypatch.setattr(validate.subprocess, "run", fake)
    assert run(validate.check_redos).errors == 2


def test_redos_reports_a_crashed_helper(redos_tools, monkeypatch):
    monkeypatch.setattr(validate.subprocess, "run", FakeRun(node=done(1, "", "boom")))
    assert run(validate.check_redos).errors == 1


def test_redos_without_node_or_npm_tools_is_a_missing_tool(redos_tools, monkeypatch):
    monkeypatch.setattr(validate, "_npm_modules", lambda: None)
    assert run(validate.check_redos, strict=True).errors == 1
    monkeypatch.setattr(validate.shutil, "which", which())
    assert run(validate.check_redos, strict=True).errors == 1


# --- workflows: zizmor --------------------------------------------------------

def test_workflows_pass_when_zizmor_finds_nothing(repo, monkeypatch):
    fake = FakeRun(zizmor=done())
    monkeypatch.setattr(validate.shutil, "which", which("zizmor"))
    monkeypatch.setattr(validate.subprocess, "run", fake)
    assert run(validate.check_workflows).errors == 0
    assert "--offline" in fake.calls[0] and "--format=plain" in fake.calls[0]


def test_workflows_fail_on_findings_with_ci_annotations(repo, monkeypatch, capsys):
    fake = FakeRun(zizmor=done(13, "::warning file=x::finding", "log"))
    monkeypatch.setattr(validate, "IN_CI", True)
    monkeypatch.setattr(validate.shutil, "which", which("zizmor"))
    monkeypatch.setattr(validate.subprocess, "run", fake)
    assert run(validate.check_workflows).errors == 1
    assert "--format=github" in fake.calls[0]
    assert "::warning file=x::finding" in capsys.readouterr().out


def test_workflows_without_zizmor_is_a_missing_tool(monkeypatch):
    monkeypatch.setattr(validate.shutil, "which", which())
    assert run(validate.check_workflows, strict=True).errors == 1


# --- sel-engine ---------------------------------------------------------------

@pytest.fixture
def sel_tools(repo, tmp_path, monkeypatch):
    """node, the npm tools and a fetched AIOStreams checkout, all faked."""
    write(repo, "SEL/trash-guides-ptbr.json", json.dumps([{"expression": "/*Tier*/ x", "score": 1}]))
    checkout = tmp_path / "aiostreams"
    (checkout / "packages/core").mkdir(parents=True)
    monkeypatch.delenv("AIOSTREAMS_SRC", raising=False)
    monkeypatch.setenv("CHANGELOG_APP_TOKEN", "do-not-pass")
    monkeypatch.setattr(validate.shutil, "which", which("node"))
    monkeypatch.setattr(validate, "_npm_modules", lambda: "/locked")
    monkeypatch.setattr(validate, "_fetch_engine", lambda *a: checkout)
    return checkout


def sel_fake(results, **answers):
    def node(cmd, **kwargs):
        assert "CHANGELOG_APP_TOKEN" not in kwargs["env"]
        assert json.loads(kwargs["input"])[-1] == validate.SEL_CANARY
        return done(0, "engine log\nSEL-RESULT:" + json.dumps(results) + "\n")

    return FakeRun(**{"git": done(0, "abc1234\n"), "node": node, **answers})


def test_sel_engine_passes_and_leaves_no_files(sel_tools, monkeypatch, capsys):
    fake = sel_fake([None, "rejected canary"])
    monkeypatch.setattr(validate.subprocess, "run", fake)
    assert run(validate.check_sel_engine).errors == 0
    assert "accepts all 1 expression(s)" in capsys.readouterr().out
    assert list((sel_tools / "packages/core").iterdir()) == []
    install = fake.calls[0]
    assert "--frozen-lockfile" in install and "--ignore-scripts" in install


def test_sel_engine_reports_a_rejected_expression(sel_tools, monkeypatch, capsys):
    monkeypatch.setattr(validate.subprocess, "run", sel_fake(["unexpected EOF", "rejected canary"]))
    assert run(validate.check_sel_engine).errors == 1
    assert "'Tier': unexpected EOF" in capsys.readouterr().err


def test_sel_engine_notices_a_tester_that_accepts_anything(sel_tools, monkeypatch):
    monkeypatch.setattr(validate.subprocess, "run", sel_fake([None, None]))
    assert run(validate.check_sel_engine).errors == 1


@pytest.mark.parametrize("answers", [
    {"esbuild": done(1, stderr="syntax error")},
    {"node": done(2, stderr="cannot load")},
])
def test_sel_engine_reports_a_failed_bundle_or_helper(sel_tools, monkeypatch, answers):
    monkeypatch.setattr(validate.subprocess, "run", sel_fake([], **answers))
    assert run(validate.check_sel_engine).errors == 1


def test_sel_engine_needs_the_dependencies(sel_tools, monkeypatch):
    monkeypatch.setattr(validate.subprocess, "run", sel_fake([], pnpm=done(1, stderr="ERR_PNPM")))
    assert run(validate.check_sel_engine, strict=True).errors == 1


def test_sel_engine_never_installs_into_a_local_checkout(sel_tools, monkeypatch):
    fake = sel_fake([None, "rejected canary"])
    monkeypatch.setenv("AIOSTREAMS_SRC", str(sel_tools))
    monkeypatch.setattr(validate.subprocess, "run", fake)
    assert run(validate.check_sel_engine, strict=True).errors == 1
    assert fake.calls == []
    (sel_tools / "packages/core/node_modules").mkdir()
    assert run(validate.check_sel_engine, strict=True).errors == 0
    assert not any(pathlib.Path(call[0]).name.startswith("pnpm") for call in fake.calls)


def test_sel_engine_stops_without_tools_checkout_or_file(sel_tools, repo, monkeypatch):
    monkeypatch.setattr(validate, "_fetch_engine", lambda *a: None)
    assert run(validate.check_sel_engine).errors == 0
    (repo / "SEL/trash-guides-ptbr.json").write_text("{oops}", encoding="utf-8")
    assert run(validate.check_sel_engine).errors == 1
    monkeypatch.setattr(validate, "_npm_modules", lambda: None)
    assert run(validate.check_sel_engine, strict=True).errors == 1
    monkeypatch.setattr(validate.shutil, "which", which())
    assert run(validate.check_sel_engine, strict=True).errors == 1

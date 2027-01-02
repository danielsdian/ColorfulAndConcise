#!/usr/bin/env python3
"""Single source of truth for repository validation.

Both `.github/workflows/validate.yml` and local runs call this script, so a
check that passes locally passes in CI (and vice versa).

Usage (from anywhere inside the repository):

    python .github/scripts/validate.py                  # same as CI on push/PR
    python .github/scripts/validate.py formatters sel   # only these checks
    python .github/scripts/validate.py --quiet          # only errors, skipped checks and the summary
    python .github/scripts/validate.py external-links   # same as the weekly CI job
    python .github/scripts/validate.py render           # formatters rendered by upstream's engine
    python .github/scripts/validate.py sel-engine       # expressions tried on upstream's engine
    python .github/scripts/validate.py dco              # DCO sign-off since origin/main
    python .github/scripts/validate.py coverage         # coverage reports for SonarQube Cloud
    python .github/scripts/validate.py --list           # list the checks

The default run is every offline check. `external-links` and `render` need
the network, so they only run when named (CI runs each in its own job).
`render` fetches AIOStreams' latest `main` (or uses `AIOSTREAMS_SRC`), bundles
its formatter engine with esbuild and checks `formatter-cases.json`.
`dco` compares HEAD with a base branch (`DCO_BASE`, default `origin/main`), so
it also runs only when named (CI runs it on every pull request). `coverage`
runs the script tests under coverage.py and Node's test runner and writes
`coverage/coverage.xml` and `coverage/lcov.info`, which the SonarQube Cloud
workflow uploads; it only runs when named.

Optional tools: `node`/`npm` (CSS syntax, ReDoS and the upstream engine checks;
versions locked in `tools/npm/package-lock.json`), `luac` 5.4 (Lua
syntax), PyYAML, pytest and zizmor (`pip install -r .github/scripts/requirements.txt`),
coverage.py for `coverage` (`.github/scripts/requirements-coverage.txt`).
Locally a missing tool is a warning; in CI (or with `--strict`) it is an error.
"""

from __future__ import annotations

import argparse
import collections
import itertools
import concurrent.futures
import hashlib
import json
import os
import pathlib
import re
import secrets
import shutil
import subprocess
import sys
import tempfile
import urllib.error
import urllib.parse
import urllib.request
from typing import Callable

SCRIPTS_DIR = pathlib.Path(__file__).resolve().parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))
import build_skins  # noqa: E402
import upstream  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[2]
SCRIPTS = pathlib.Path(__file__).resolve().parent
IN_CI = os.environ.get("GITHUB_ACTIONS") == "true"

# package.json and package-lock.json: every npm tool the checks run. They live
# outside .github/, where Dependabot could not open npm update pull requests.
NPM_DIR = SCRIPTS.parents[1] / "tools" / "npm"
NPM_PACKAGE_FILES = ("package.json", "package-lock.json")
NETFLIX_CSS_LIMIT = 262144  # AIOStreams Community upload limit (bytes)
TIER_SCORES = [10000, 5000, 1000]
# AIOStreams' default MAX_SEL_LENGTH: a longer expression makes it reject the whole
# configuration, so a tier that outgrows it is split into parts with the same score.
SEL_EXPRESSION_LIMIT = 3000
# Ranked expressions that read probed tracks or file-name keywords instead of
# release groups; they add to a group tier's score (a Tier 1 release with a
# PT-BR track gets 13000).
TRACK_TIER_FUNCTIONS = ("audioTrack(", "subtitleTrack(", "keyword(")
TRACK_TIER_MAX = 5000
# AIOStreams Community: a formatter file over 16 KiB gets a blank preview and a
# disabled Install button; AIOStreams' default limit per template is 15000 chars.
FORMATTER_FILE_LIMIT = 16 * 1024
FORMATTER_TEMPLATE_LIMIT = 15000
FORMATTERS = ["Formatter/Sterzeck_formatter.json", "Formatter/Sterzeck_formatter_ptbr.json"]
# The emoji-free English variant: same stream tokens as EN, outside EN/PT-BR parity.
MONO_FORMATTER = "Formatter/Sterzeck_formatter_mono.json"
EMOJI = re.compile(r"[\U0001F000-\U0001FAFF\u2300-\u23FF\u2600-\u2604\u2606-\u27BF\u2B00-\u2B55]")
# The render check bundles upstream's formatter engine with esbuild.
AIOSTREAMS_REPO = "https://github.com/Viren070/AIOStreams.git"
ENGINE_ENTRY = "packages/core/src/formatters/engine/index.ts"
# Only these upstream paths are checked out (the engine and what it imports).
ENGINE_PATHS = ("packages/core/src/formatters/engine/", "packages/core/src/formatters/utils.ts", "packages/core/src/utils/")
# The expression engine needs the whole core package and its locked dependencies.
SEL_ENGINE_ENTRY = "packages/core/src/parser/streamExpression.ts"
SEL_ENGINE_PATHS = ("/*.json", "/*.yaml", "/.npmrc", "/patches/", "/packages/*/package.json", "/packages/core/")
# An expression no engine may accept, to notice a tester that stopped testing.
SEL_CANARY = "releaseGroup(streams, 'canary'"
RENDER_CASES = SCRIPTS / "formatter-cases.json"

# Extensions treated as text for the hygiene check (UTF-8, LF, final newline).
TEXT_EXTS = {
    ".json", ".css", ".lua", ".conf", ".glsl", ".md", ".yml", ".yaml",
    ".py", ".js", ".mjs", ".ps1", ".txt",
}
# Trailing whitespace is not allowed in these (Markdown uses it for line
# breaks; GLSL shaders are third-party and kept byte-for-byte).
NO_TRAILING_WS_EXTS = {".json", ".css", ".lua", ".conf", ".yml", ".yaml", ".py", ".js", ".mjs", ".ps1"}


class Reporter:
    """Collects errors/warnings and prints them (as annotations in CI)."""

    def __init__(self, strict: bool, quiet: bool = False) -> None:
        self.strict = strict
        self.quiet = quiet
        self.errors = 0
        self.warnings = 0

    @staticmethod
    def _where(path: pathlib.Path | str | None, line: int | None) -> tuple[str, str]:
        if path is None:
            return "", ""
        rel = pathlib.Path(path)
        try:
            rel = rel.resolve().relative_to(ROOT)
        except ValueError:
            pass
        rel_s = rel.as_posix()
        props = f" file={rel_s}" + (f",line={line}" if line else "")
        prefix = f"{rel_s}:{line}: " if line else f"{rel_s}: "
        return props, prefix

    @staticmethod
    def _escape(msg: str) -> str:
        """Encode a message for a GitHub workflow command (keeps multi-line text)."""
        return msg.replace("%", "%25").replace("\r", "%0D").replace("\n", "%0A")

    def ok(self, msg: str) -> None:
        """Report a passed check unless quiet."""
        if not self.quiet:
            print(f"OK: {msg}")

    def error(self, msg: str, path=None, line=None) -> None:
        """Report and count an error."""
        self.errors += 1
        props, prefix = self._where(path, line)
        if IN_CI:
            print(f"::error{props}::{self._escape(msg)}")
        else:
            print(f"ERROR: {prefix}{msg}", file=sys.stderr)

    def warning(self, msg: str, path=None, line=None, *, always: bool = False) -> None:
        """Report and count a warning."""
        self.warnings += 1
        if self.quiet and not always:
            return
        props, prefix = self._where(path, line)
        if IN_CI:
            print(f"::warning{props}::{self._escape(msg)}")
        else:
            print(f"WARNING: {prefix}{msg}", file=sys.stderr)

    def missing_tool(self, msg: str) -> None:
        """A required tool is unavailable: error in CI/--strict, else warning."""
        if self.strict:
            self.error(msg)
        else:
            self.warning(f"{msg} (check skipped locally; CI enforces it)", always=True)


def rel(path: pathlib.Path) -> str:
    """Return the path relative to the repository root, with forward slashes."""
    return path.relative_to(ROOT).as_posix()


def tracked_files() -> list[pathlib.Path]:
    """Files tracked by git (falls back to a filesystem walk without git)."""
    try:
        out = subprocess.run(
            ["git", "ls-files", "-z"], cwd=ROOT, capture_output=True, check=True
        ).stdout.decode("utf-8")
        files = [ROOT / p for p in out.split("\0") if p]
    except (OSError, subprocess.CalledProcessError):
        files = [p for p in ROOT.rglob("*") if p.is_file() and ".git" not in p.relative_to(ROOT).parts]
    return sorted(p for p in files if p.is_file())


def files_with_ext(*exts: str) -> list[pathlib.Path]:
    """Return the tracked files that have one of the extensions."""
    return [p for p in tracked_files() if p.suffix.lower() in exts]


def read_text(path: pathlib.Path) -> str:
    """Read a file as UTF-8."""
    return path.read_text(encoding="utf-8")


def load_json_strict(text: str):
    """Parse JSON, rejecting duplicate keys."""
    def no_duplicates(pairs):
        """Build a dict from the pairs, raising on a repeated key."""
        seen = set()
        for key, _ in pairs:
            if key in seen:
                raise ValueError(f"Duplicate key found: '{key}'")
            seen.add(key)
        return dict(pairs)

    return json.loads(text, object_pairs_hook=no_duplicates)


# --------------------------------------------------------------------------
# Checks
# --------------------------------------------------------------------------

def check_hygiene(r: Reporter, args) -> None:
    """UTF-8 without BOM, LF line endings, final newline, no trailing spaces."""
    count = 0
    before = r.errors
    for path in tracked_files():
        if path.suffix.lower() not in TEXT_EXTS and path.name not in {".editorconfig", ".gitattributes", ".gitignore", "LICENSE"}:
            continue
        count += 1
        raw = path.read_bytes()
        if not raw:
            continue
        if raw.startswith(b"\xef\xbb\xbf"):
            r.error("file starts with a UTF-8 BOM", path)
        try:
            text = raw.decode("utf-8")
        except UnicodeDecodeError as exc:
            r.error(f"not valid UTF-8: {exc}", path)
            continue
        if "\r" in text:
            r.error("contains CR characters (use LF line endings)", path)
        if not text.endswith("\n"):
            r.error("missing final newline", path)
        # CRLF already failed above; do not report each CR again as trailing whitespace.
        if path.suffix.lower() in NO_TRAILING_WS_EXTS and "\r" not in text:
            for n, line in enumerate(text.split("\n"), 1):
                if line != line.rstrip():
                    r.error("trailing whitespace", path, n)
                    break
    if r.errors == before:
        r.ok(f"Text hygiene (UTF-8, LF, final newline) across {count} files")


def check_json(r: Reporter, args) -> None:
    """Every JSON file: valid, no duplicate keys, canonical 2-space layout."""
    for path in files_with_ext(".json"):
        try:
            text = read_text(path)
            data = load_json_strict(text)
        except Exception as exc:  # noqa: BLE001 - report any parse failure
            r.error(str(exc), path)
            continue
        canonical = json.dumps(data, indent=2, ensure_ascii=False) + "\n"
        if text.replace("\r\n", "\n") != canonical:
            line = next(
                (i for i, (a, b) in enumerate(zip(text.split("\n"), canonical.split("\n")), 1) if a != b),
                None,
            )
            r.error("not in canonical 2-space JSON layout (json.dumps(indent=2))", path, line)
            continue
        r.ok(rel(path))


TEMPLATE = "Templates/colorful-concise-ptbr.json"
TEMPLATE_LIMITS = {"name": 100, "description": 1000, "author": 20, "category": 20}
RAW_MAIN = "https://raw.githubusercontent.com/danielsdian/ColorfulAndConcise/main/"


def check_template(r: Reporter) -> None:
    """The PT-BR template: metadata limits, embedded formatter in sync, links, nothing personal."""
    path = ROOT / TEMPLATE
    if not path.exists():
        return
    before = r.errors
    try:
        template = load_json_strict(read_text(path))
        metadata, config = template["metadata"], template["config"]
        embedded = config["formatter"]["__value"]["definitions"]["custom"]
        formatter = load_json_strict(read_text(ROOT / FORMATTERS[1]))
    except Exception as exc:  # noqa: BLE001
        r.error(f"cannot load the template or its formatter: {exc!r}", path)
        return
    for key, limit in TEMPLATE_LIMITS.items():
        if not 1 <= len(metadata.get(key, "")) <= limit:
            r.error(f"metadata.{key} must have 1 to {limit} characters", path)
    if not re.fullmatch(r"\d+\.\d+\.\d+", metadata.get("version", "")):
        r.error("metadata.version must be x.y.z", path)
    tags = metadata.get("tags", [])
    if len(tags) > 5 or any(len(tag) > 20 for tag in tags):
        r.error("metadata.tags takes up to 5 tags of up to 20 characters", path)
    if embedded != formatter:
        r.error(f"embedded formatter differs from {FORMATTERS[1]}: run python .github/scripts/sync_template.py", path)
    for key in ("presets", "services"):
        if key in config:
            r.error(f"config.{key} would replace the user's own {key}", path)
    text = read_text(path)
    if re.search(r'"(?:apiKey|password|credentials)"', text):
        r.error("a template must not carry keys or login fields", path)
    for target in re.findall(re.escape(RAW_MAIN) + r"([\w./-]*\w)", text):
        if not (ROOT / target).is_file():
            r.error(f"links to a file this repository does not have: {target}", path)
    if r.errors == before:
        r.ok(f"{rel(path)} metadata, links and embedded formatter")


def _check_formatter_size(r: Reporter, path: pathlib.Path, data: dict) -> None:
    """One formatter against the Community file budget and the template limit."""
    size = len(path.read_bytes())
    if size >= FORMATTER_FILE_LIMIT:
        r.error(
            f"{size} bytes: AIOStreams Community needs a formatter under {FORMATTER_FILE_LIMIT} bytes "
            "(larger ones get a blank preview and a disabled Install button)", path,
        )
    for key, value in data.items():
        if isinstance(value, str) and len(value) > FORMATTER_TEMPLATE_LIMIT:
            r.error(
                f"template '{key}' has {len(value)} characters, over AIOStreams' default "
                f"limit of {FORMATTER_TEMPLATE_LIMIT}", path,
            )


def _section_headers(data: dict) -> list[str]:
    return [h for v in data.values() for h in re.findall(r"\{tools\.removeLine\}([^\n{]+)", v)]


def _formatter_tokens(data: dict) -> collections.Counter:
    counter: collections.Counter = collections.Counter()
    for value in data.values():
        for m in re.finditer(r"\{(stream|service)\.([A-Za-z0-9_]+)", value):
            counter[f"{m.group(1)}.{m.group(2)}"] += 1
    return counter


def _compare_tokens(r: Reporter, en: collections.Counter, other: collections.Counter, label: str, path: pathlib.Path) -> None:
    for key in sorted(set(en) | set(other)):
        if en[key] != other[key]:
            r.error(f"Token count differs for {key}: EN={en[key]} {label}={other[key]}", path)


def check_formatters(r: Reporter, args) -> None:
    """EN vs PT-BR formatter parity (keys, sections, tokens), Community size budget and the PT-BR template."""
    check_template(r)
    en_path = ROOT / FORMATTERS[0]
    pt_path = ROOT / FORMATTERS[1]
    before = r.errors
    try:
        en = load_json_strict(read_text(en_path))
        pt = load_json_strict(read_text(pt_path))
    except Exception as exc:  # noqa: BLE001
        r.error(f"cannot load formatters: {exc}")
        return

    files = [(en_path, en), (pt_path, pt)]
    mono_path, mono = ROOT / MONO_FORMATTER, None
    if mono_path.exists():
        try:
            mono = load_json_strict(read_text(mono_path))
        except Exception as exc:  # noqa: BLE001
            r.error(f"cannot load formatter: {exc}", mono_path)
            return
        files.append((mono_path, mono))

    for path, data in files:
        _check_formatter_size(r, path, data)

    if set(en) != set(pt):
        r.error(f"Formatter keys differ: EN={sorted(en)} PT-BR={sorted(pt)}", pt_path)

    en_headers, pt_headers = _section_headers(en), _section_headers(pt)
    if len(en_headers) != len(pt_headers):
        r.error(f"Section count differs: EN={len(en_headers)} PT-BR={len(pt_headers)}", pt_path)

    en_tokens = _formatter_tokens(en)
    _compare_tokens(r, en_tokens, _formatter_tokens(pt), "PT-BR", pt_path)

    if mono is not None:
        if set(mono) != set(en):
            r.error(f"Formatter keys differ: EN={sorted(en)} mono={sorted(mono)}", mono_path)
        _compare_tokens(r, en_tokens, _formatter_tokens(mono), "mono", mono_path)

    if r.errors == before:
        sizes = ", ".join(f"{len(path.read_bytes())}/{FORMATTER_FILE_LIMIT} bytes" for path, _ in files)
        r.ok(f"Formatter parity ({len(en_headers)} sections, {sum(en_tokens.values())} tokens); size {sizes}")


def evaluate_renders(r: Reporter, cases: list[dict], result: dict) -> None:
    """Compare the render helper's output with each case's expectations.

    A case's `expect` maps a formatter variant (`en`, `ptbr`, `mono`, or `all`
    for `en` and `ptbr`) to `lines` (each must be one whole rendered line of the description) and
    `absent` (substrings that must not appear in the name or description).
    Every case also has to render without emoji in the mono formatter.
    """
    variants = {"en": FORMATTERS[0], "ptbr": FORMATTERS[1], "mono": MONO_FORMATTER}
    for file, templates in result.get("diagnostics", {}).items():
        for key, messages in templates.items():
            for message in messages:
                r.error(f"engine diagnostic in '{key}': {message}", ROOT / file)
    renders = result.get("renders", {})
    passed = 0
    for case in cases:
        label = case["label"]
        for variant, expect in case.get("expect", {}).items():
            targets = ["en", "ptbr"] if variant == "all" else [variant]
            for target in targets:
                file = variants[target]
                rendered = renders.get(file, {}).get(label)
                if rendered is None:
                    r.error(f"case '{label}' was not rendered", ROOT / file)
                    continue
                description = rendered.get("description", [])
                text = "\n".join(rendered.get("name", []) + description)
                ok = True
                for line in expect.get("lines", []):
                    if line not in description:
                        ok = False
                        r.error(f"case '{label}': expected the line {line!r}, got {description}", ROOT / file)
                for needle in expect.get("absent", []):
                    if needle in text:
                        ok = False
                        r.error(f"case '{label}': {needle!r} should not appear, got {text.splitlines()}", ROOT / file)
                passed += ok
    for label, rendered in renders.get(MONO_FORMATTER, {}).items():
        found = EMOJI.findall("\n".join(rendered.get("name", []) + rendered.get("description", [])))
        if found:
            r.error(f"case '{label}': the mono formatter rendered emoji {sorted(set(found))}", ROOT / MONO_FORMATTER)
    if passed:
        r.ok(f"{passed} formatter render expectation(s) met with upstream's engine")


def _fetch_engine(
    r: Reporter,
    entry: str = ENGINE_ENTRY,
    paths: tuple[str, ...] = ENGINE_PATHS,
    cache_name: str = "colorfulandconcise-aiostreams",
) -> pathlib.Path | None:
    """Return an AIOStreams checkout holding `entry` (default: the formatter engine).

    `AIOSTREAMS_SRC` points at a local checkout; otherwise the latest upstream
    `main` is fetched (sparse, shallow) into a temporary cache, matching the
    always-latest (nightly) way this repository is used.
    """
    if os.environ.get("AIOSTREAMS_SRC"):
        src = pathlib.Path(os.environ["AIOSTREAMS_SRC"])
        if (src / entry).exists():
            return src
        r.missing_tool(f"AIOSTREAMS_SRC={src} has no {entry}")
        return None
    git = shutil.which("git")
    if not git:
        r.missing_tool("git is not installed: cannot fetch AIOStreams' engine")
        return None
    cache = pathlib.Path(tempfile.gettempdir()) / cache_name
    if (cache / ".git").exists():
        steps = [[git, "-C", str(cache), "fetch", "--quiet", "--depth", "1", "origin", "HEAD"]]
        target = "FETCH_HEAD"
    else:
        steps = [[git, "clone", "--quiet", "--depth", "1", "--filter=blob:none", "--no-checkout", AIOSTREAMS_REPO, str(cache)]]
        target = "HEAD"
    steps.append([git, "-C", str(cache), "sparse-checkout", "set", "--no-cone", *paths])
    steps.append([git, "-C", str(cache), "checkout", "--quiet", "--force", target])
    for step in steps:
        result = subprocess.run(step, capture_output=True, text=True, encoding="utf-8", check=False)
        if result.returncode != 0:
            r.missing_tool(f"cannot fetch AIOStreams' engine: {(result.stderr or result.stdout).strip()}")
            return None
    if not (cache / entry).exists():
        r.missing_tool(f"upstream has no {entry}: the engine moved, update its paths in validate.py")
        return None
    return cache


def _npm_modules() -> str | None:
    """Return the node_modules of tools/npm/package-lock.json, installing it if needed.

    `npm ci` installs exactly the locked versions, checks their integrity
    hashes and runs no package scripts. The install goes to a temporary cache
    keyed by the lock file, never into the repository.
    """
    lock = (NPM_DIR / "package-lock.json").read_bytes()
    cache = pathlib.Path(tempfile.gettempdir()) / f"colorfulandconcise-npm-{hashlib.sha256(lock).hexdigest()[:12]}"
    modules = cache / "node_modules"
    installed = cache / ".installed"
    if installed.exists():
        return str(modules)
    npm = shutil.which("npm")
    if not npm:
        return None
    cache.mkdir(parents=True, exist_ok=True)
    for name in NPM_PACKAGE_FILES:
        shutil.copyfile(NPM_DIR / name, cache / name)
    print(f"Installing the locked npm tools into {cache} ...")
    result = subprocess.run(
        [npm, "ci", "--ignore-scripts", "--no-audit", "--no-fund", "--prefix", str(cache)],
        capture_output=True, text=True,
        check=False,
    )
    if result.returncode != 0:
        print(result.stdout + result.stderr, file=sys.stderr)
        return None
    installed.touch()
    return str(modules)


def _npm_bin(modules: str, name: str) -> str:
    return str(pathlib.Path(modules) / ".bin" / (f"{name}.cmd" if os.name == "nt" else name))


def _esbuild() -> str | None:
    """Return the locked esbuild binary, installing the npm tools if needed."""
    modules = _npm_modules()
    return _npm_bin(modules, "esbuild") if modules else None


def check_render(r: Reporter, args) -> None:
    """Formatters rendered by upstream AIOStreams' own engine (network: fetches its latest main)."""
    node = shutil.which("node")
    if not node:
        r.missing_tool("node is not installed: formatters not rendered")
        return
    esbuild = _esbuild()
    if not esbuild:
        r.missing_tool("could not install the npm tools (npm ci): formatters not rendered")
        return
    checkout = _fetch_engine(r)
    if checkout is None:
        return
    commit = subprocess.run(
        ["git", "-C", str(checkout), "rev-parse", "--short", "HEAD"],
        capture_output=True, text=True, check=False,
    ).stdout.strip()
    with tempfile.TemporaryDirectory() as tmp:
        bundle = pathlib.Path(tmp) / "engine.mjs"
        built = subprocess.run(
            [esbuild, str(checkout / ENGINE_ENTRY), "--bundle", "--format=esm", "--platform=node",
             f"--outfile={bundle}", "--log-level=warning"],
            capture_output=True, text=True, encoding="utf-8",
            check=False,
        )
        if built.returncode != 0:
            r.error(f"cannot bundle AIOStreams' formatter engine ({commit}): {built.stderr.strip()}")
            return
        rendered = subprocess.run(
            [node, str(SCRIPTS / "formatter-render.mjs"), str(bundle), str(RENDER_CASES), *FORMATTERS,
             *([MONO_FORMATTER] if (ROOT / MONO_FORMATTER).exists() else [])],
            cwd=ROOT, capture_output=True, text=True, encoding="utf-8",
            check=False,
        )
    if rendered.returncode != 0:
        r.error(f"render helper failed with AIOStreams {commit}: {rendered.stderr.strip()}")
        return
    print(f"Rendered with AIOStreams' engine at {commit or 'unknown commit'}")
    evaluate_renders(r, load_json_strict(read_text(RENDER_CASES))["cases"], json.loads(rendered.stdout))


def check_sel_engine(r: Reporter, args) -> None:
    """SEL expressions accepted by upstream AIOStreams' own engine (network: fetches its latest main)."""
    node = shutil.which("node")
    if not node:
        r.missing_tool("node is not installed: SEL expressions not tried on the engine")
        return
    modules = _npm_modules()
    if not modules:
        r.missing_tool("could not install the npm tools (npm ci): SEL expressions not tried on the engine")
        return
    path = ROOT / "SEL/trash-guides-ptbr.json"
    try:
        expressions = [item["expression"] for item in load_json_strict(read_text(path))]
    except Exception as exc:  # noqa: BLE001
        r.error(f"cannot load SEL file: {exc}", path)
        return
    checkout = _fetch_engine(r, SEL_ENGINE_ENTRY, SEL_ENGINE_PATHS, "colorfulandconcise-aiostreams-sel")
    if checkout is None:
        return
    core = checkout / "packages/core"
    if os.environ.get("AIOSTREAMS_SRC"):
        # A local checkout belongs to the user: never install into it.
        if not (core / "node_modules").exists():
            r.missing_tool(f"{core} has no node_modules (run pnpm install there): SEL expressions not tried")
            return
    else:
        # The versions upstream locked, without running any package script.
        installed = subprocess.run(
            [_npm_bin(modules, "pnpm"), "install", "--filter", "@aiostreams/core",
             "--frozen-lockfile", "--ignore-scripts"],
            cwd=checkout, capture_output=True, text=True, encoding="utf-8",
            check=False,
        )
        if installed.returncode != 0:
            print(installed.stdout + installed.stderr, file=sys.stderr)
            r.missing_tool("could not install AIOStreams' dependencies (pnpm install): SEL expressions not tried")
            return
    commit = subprocess.run(
        ["git", "-C", str(checkout), "rev-parse", "--short", "HEAD"],
        capture_output=True, text=True, check=False,
    ).stdout.strip() or "unknown commit"
    # Both files sit inside the core package so that Node finds its node_modules.
    entry = core / ".cc-sel-entry.ts"
    bundle = core / ".cc-sel-engine.mjs"
    try:
        entry.write_text(
            "export { StreamSelector } from './src/parser/streamExpression.ts';\n", encoding="utf-8",
        )
        built = subprocess.run(
            [_npm_bin(modules, "esbuild"), str(entry), "--bundle", "--format=esm", "--platform=node",
             "--packages=external", f"--outfile={bundle}", "--log-level=warning"],
            capture_output=True, text=True, encoding="utf-8",
            check=False,
        )
        if built.returncode != 0:
            r.error(f"cannot bundle AIOStreams' expression engine ({commit}): {built.stderr.strip()}")
            return
        # Upstream code gets no CI variables: only what it needs to start.
        env = {k: os.environ[k] for k in ("PATH", "SystemRoot", "HOME", "TEMP", "TMP") if k in os.environ}
        env.update(BASE_URL="http://localhost:3000", SECRET_KEY=secrets.token_hex(32))
        tested = subprocess.run(
            [node, str(SCRIPTS / "sel-validate.mjs"), str(bundle)],
            # The engine writes its data/ folder into the working directory.
            input=json.dumps([*expressions, SEL_CANARY]), cwd=checkout, env=env, timeout=300,
            capture_output=True, text=True, encoding="utf-8",
            check=False,
        )
    finally:
        entry.unlink(missing_ok=True)
        bundle.unlink(missing_ok=True)
    results = [line for line in tested.stdout.splitlines() if line.startswith("SEL-RESULT:")]
    if tested.returncode != 0 or not results:
        r.error(f"SEL helper failed with AIOStreams {commit}: {(tested.stderr or tested.stdout).strip()}")
        return
    *errors, canary = json.loads(results[-1].removeprefix("SEL-RESULT:"))
    if canary is None:
        r.error(f"AIOStreams {commit} accepted a broken expression: its tester changed, update sel-validate.mjs")
        return
    before = r.errors
    for expression, message in zip(expressions, errors, strict=True):
        if message is not None:
            name = (comment_names(expression) or [expression[:80]])[0]
            r.error(f"AIOStreams {commit} rejects the expression {name!r}: {message}", path)
    if r.errors == before:
        r.ok(f"SEL: AIOStreams {commit} accepts all {len(expressions)} expression(s)")


def _regex_parts(text: str) -> tuple[str, str]:
    """Split "/pattern/flags" (or "(?i)pattern") the way AIOStreams reads it."""
    literal = re.fullmatch(r"/(.*)/([a-z]*)", text, re.S)
    if literal:
        return literal.group(1), literal.group(2)
    if text.startswith("(?i)"):
        return text[4:], "i"
    return text, ""


def _collect_regexes() -> list[dict]:
    """Every regex this repository asks AIOStreams to run (unreadable files fail in `json`)."""
    found = []
    for folder in ("Regex", "QuickFilters", "Badges"):
        for path in sorted((ROOT / folder).glob("*.json")):
            try:
                data = load_json_strict(read_text(path))
            except Exception:  # noqa: BLE001
                continue
            if isinstance(data, list):
                entries = [(item.get("name"), item.get("pattern")) for item in data if isinstance(item, dict)]
            elif "badges" in data:
                entries = [(item.get("label"), item.get("match")) for item in data["badges"] if isinstance(item, dict)]
            else:
                # A quick filter query is a regex only when written as /.../.
                entries = [
                    (item.get("name"), item.get("query"))
                    for item in data.get("quickFilters", [])
                    if isinstance(item, dict) and re.fullmatch(r"/.*/[a-z]*", str(item.get("query")), re.S)
                ]
            for name, text in entries:
                if isinstance(text, str) and text:
                    pattern, flags = _regex_parts(text)
                    found.append({"file": rel(path), "name": name, "pattern": pattern, "flags": flags})
    return found


def check_redos(r: Reporter, args) -> None:
    """Regexes of Regex/ and QuickFilters/ free of catastrophic backtracking (recheck)."""
    node = shutil.which("node")
    if not node:
        r.missing_tool("node is not installed: regexes not checked for ReDoS")
        return
    modules = _npm_modules()
    if not modules:
        r.missing_tool("could not install the npm tools (npm ci): regexes not checked for ReDoS")
        return
    regexes = _collect_regexes()
    result = subprocess.run(
        [node, str(SCRIPTS / "regex-redos.mjs"), modules],
        input=json.dumps(regexes), capture_output=True, text=True, encoding="utf-8",
        check=False,
    )
    if result.returncode != 0:
        r.error(f"ReDoS helper failed: {result.stderr.strip()}")
        return
    before = r.errors
    for item in json.loads(result.stdout):
        label = f"{item['name']!r}"
        if item["status"] == "safe":
            continue
        if item["status"] != "vulnerable":
            r.warning(f"{label}: recheck could not decide ({item.get('detail') or item['status']})", ROOT / item["file"])
        elif item.get("type") == "polynomial" and item.get("degree") == 2:
            # Quadratic only matters on inputs far longer than a release name.
            r.warning(f"{label}: quadratic backtracking on long crafted input", ROOT / item["file"])
        else:
            r.error(
                f"{label}: catastrophic backtracking ({item.get('type')}, degree {item.get('degree', 'n/a')}): "
                "it can freeze AIOStreams on a crafted name", ROOT / item["file"],
            )
    if r.errors == before:
        r.ok(f"ReDoS: {len(regexes)} regex(es), none exponential or above quadratic")


def check_workflows(r: Reporter, args) -> None:
    """GitHub Actions workflows and dependabot.yml audited by zizmor (offline)."""
    zizmor = shutil.which("zizmor")
    if not zizmor:
        r.missing_tool("zizmor is not installed (pip install -r .github/scripts/requirements.txt, Python 3.11+): "
                       "workflows not audited")
        return
    result = subprocess.run(
        [zizmor, "--offline", "--no-progress", f"--format={'github' if IN_CI else 'plain'}", "."],
        cwd=ROOT, capture_output=True, text=True, encoding="utf-8",
        check=False,
    )
    if result.returncode == 0:
        r.ok("zizmor: no findings in the workflows and dependabot.yml")
        return
    print(result.stdout)
    if result.stderr:
        print(result.stderr, file=sys.stderr)
    r.error(f"zizmor found problems (exit code {result.returncode}, see above)")


def comment_names(expression: str) -> list[str]:
    """Names from /*...*/ comments, stripped, skipping comments that start with # or are empty.

    Linear-time equivalent of
    [m.strip() for m in re.findall(r"/\\*\\s*([^#*][^*]*?)\\s*\\*/", expression)].
    """
    names: list[str] = []
    start = expression.find("/*")
    while start != -1:
        close = expression.find("*", start + 2)
        content = expression[start + 2:close] if close != -1 else ""
        if content and content[0] != "#" and expression.startswith("/", close + 1):
            names.append(content.strip())
            start = expression.find("/*", close + 2)
        else:
            start = expression.find("/*", start + 1)
    return names


def _check_sel_lengths(r: Reporter, path: pathlib.Path, everything: list) -> None:
    for item in everything:
        expression = item.get("expression", "")
        if len(expression) > SEL_EXPRESSION_LIMIT:
            name = (comment_names(expression) or [expression[:80]])[0]
            r.error(f"{name!r} has {len(expression)} characters; "
                    f"AIOStreams rejects more than {SEL_EXPRESSION_LIMIT} by default", path)


def _check_track_tier(r: Reporter, path: pathlib.Path, item: dict) -> None:
    expression, score = item.get("expression", ""), item.get("score")
    if not any(fn in expression for fn in TRACK_TIER_FUNCTIONS):
        r.error("a ranked expression without releaseGroup() must use "
                f"{' or '.join(TRACK_TIER_FUNCTIONS)}: {expression[:80]}", path)
    if isinstance(score, bool) or not isinstance(score, int) or not 0 < score <= TRACK_TIER_MAX:
        r.error(f"track tier score must be 1..{TRACK_TIER_MAX}, got {score!r}: {expression[:80]}", path)


def _check_sel_names(r: Reporter, path: pathlib.Path, everything: list) -> None:
    names = [name for item in everything for name in comment_names(item.get("expression", ""))[:1]]
    if len(names) != len(everything):
        r.error("every ranked expression needs a name comment such as /*PT-BR Tier 1*/", path)
    for dupe in sorted(n for n, c in collections.Counter(names).items() if c > 1):
        r.error(f"duplicate ranked expression name: {dupe}", path)


def _groups_by_score(tiers: list) -> list[tuple[int, list[str]]]:
    """(score, release groups as spelled); a tier may be split into consecutive parts with the same score."""
    return [(score, [g for item in parts for g in re.findall(r"'([^']+)'", item.get("expression", ""))])
            for score, parts in itertools.groupby(tiers, key=lambda item: item.get("score"))]


def _check_sel_groups(r: Reporter, path: pathlib.Path, by_score: list) -> None:
    """No release group twice in a tier or in two tiers."""
    tier_groups = []
    for idx, (score, spelled) in enumerate(by_score):
        groups = [g.lower() for g in spelled]
        dupes = sorted(g for g, n in collections.Counter(groups).items() if n > 1)
        if dupes:
            r.error(f"Tier {idx} (score={score}) has duplicate groups: {dupes}", path)
        tier_groups.append(set(groups))

    for (i, first), (j, second) in itertools.combinations(enumerate(tier_groups), 2):
        overlap = first & second
        if overlap:
            r.error(f"Groups duplicated across tiers {i} and {j}: {sorted(overlap)}", path)


def _warn_short_groups(r: Reporter, path: pathlib.Path, by_score: list) -> None:
    """Warning only: many legitimate PT-BR groups have 2-3 letters."""
    if not by_score:
        return
    short = sorted({g for g in by_score[0][1] if len(g) <= 3})
    if short:
        r.warning(
            f"Tier 1 (score=10000) contains {len(short)} group(s) with <= 3 characters: "
            f"{', '.join(short)}. releaseGroup() matches the parsed group name exactly, "
            "so make sure no unrelated group uses the same tag.",
            path,
        )


def check_sel(r: Reporter, args) -> None:
    """trash-guides-ptbr.json: 10000/5000/1000 group tiers, track tiers, no duplicates."""
    path = ROOT / "SEL/trash-guides-ptbr.json"
    before = r.errors
    try:
        everything = load_json_strict(read_text(path))
    except Exception as exc:  # noqa: BLE001
        r.error(f"cannot load SEL file: {exc}", path)
        return

    tiers = [item for item in everything if "releaseGroup(" in item.get("expression", "")]
    track_tiers = [item for item in everything if item not in tiers]
    if everything[: len(tiers)] != tiers:
        r.error("release group tiers must come first, before the track tiers", path)

    _check_sel_lengths(r, path, everything)

    scores = [score for score, _ in itertools.groupby(item.get("score") for item in tiers)]
    if scores != TIER_SCORES:
        r.error(f"group tier scores must be {TIER_SCORES}, got {scores}", path)

    for item in track_tiers:
        _check_track_tier(r, path, item)

    _check_sel_names(r, path, everything)
    by_score = _groups_by_score(tiers)
    _check_sel_groups(r, path, by_score)

    if r.errors == before:
        r.ok(f"trash-guides-ptbr.json tier hierarchy (10000/5000/1000, no duplicate groups; {len(track_tiers)} track tier(s))")

    _warn_short_groups(r, path, by_score)


# Fields a quick filter may name, as the AIOStreams web app lists them
# (packages/web/src/lib/versions.ts VERSION_FIELDS upstream).
QUICK_FILTER_FIELDS = {
    "name", "description", "filename", "folderName", "resolution", "quality", "encode",
    "visualTags", "audioTags", "audioChannels", "languages", "editions", "releaseGroup",
    "indexer", "addon", "service", "seMatched", "rseMatched", "regexMatched",
    "rankedRegexMatched", "seadex",
}


BADGE_KEYS = {"label", "match", "image", "color", "background", "border", "group", "fields"}
BADGE_COLOR = re.compile(r"#(?:[0-9a-f]{3,4}|[0-9a-f]{6}|[0-9a-f]{8})|transparent|rgba?\([\d\s.,%/]+\)", re.IGNORECASE)


def names_an_expression(pattern: str, names: set[str]) -> bool:
    """Whether the text between ^ and $ is a SEL name, or names every part of a split tier.

    A split tier is written Name( B| Fansubs)?, and each of those names must exist. The text
    is compared, never compiled, so a pack cannot feed the checker a slow regex.
    """
    if pattern in names:
        return True
    base, opened, rest = pattern.partition("(")
    if not opened or not rest.endswith(")?"):
        return False
    return all(name in names for name in [base, *(base + suffix for suffix in rest[:-2].split("|"))])


def _sel_names() -> set[str]:
    """Names of the SEL expressions; empty when the file cannot be read (check_sel reports that)."""
    try:
        sel = load_json_strict(read_text(ROOT / "SEL/trash-guides-ptbr.json"))
        return {name for item in sel for name in comment_names(item.get("expression", ""))}
    except Exception:  # noqa: BLE001
        return set()


def _check_fields(r: Reporter, path: pathlib.Path, label: str, item: dict) -> None:
    unknown = sorted(set(item.get("fields", [])) - QUICK_FILTER_FIELDS)
    if unknown:
        r.error(f"{label}: unknown fields {unknown}", path)


def _check_pattern(r: Reporter, path: pathlib.Path, label: str, pattern: str, shown: str) -> None:
    """Compile a regex; `shown` is how the pack wrote it."""
    try:
        re.compile(pattern)
    except re.error as exc:
        r.error(f"{label}: invalid regex {shown}: {exc}", path)


def _check_sel_reference(r: Reporter, path: pathlib.Path, label: str, pattern: str, sel_names: set[str]) -> None:
    """A ^...$ pattern over matched expressions must name expressions that exist."""
    anchored = re.fullmatch(r"\^(.+)\$", pattern)
    if anchored and sel_names and not names_an_expression(anchored.group(1), sel_names):
        r.error(f"{label}: no SEL expression is named {anchored.group(1)!r}", path)


def _check_badge(r: Reporter, path: pathlib.Path, idx: int, badge: dict, sel_names: set[str]) -> None:
    if not badge.get("label") or not badge.get("match"):
        r.error(f"badge {idx} needs a label and a match", path)
        return
    label, pattern = badge["label"], badge["match"]
    if unknown := sorted(set(badge) - BADGE_KEYS):
        r.error(f"{label}: unknown keys {unknown}", path)
    _check_fields(r, path, label, badge)
    for key in ("color", "background", "border"):
        if key in badge and not BADGE_COLOR.fullmatch(badge[key]):
            r.error(f"{label}: {key} is not a colour the app reads: {badge[key]}", path)
    if re.search(r"\(\?<[=!]|\(\?>|[*+?}]\+", pattern):
        r.error(f"{label}: older TVs cannot compile lookbehind, atomic groups or possessive quantifiers", path)
    _check_pattern(r, path, label, pattern, pattern)
    if badge.get("fields") == ["rseMatched"]:
        _check_sel_reference(r, path, label, pattern, sel_names)


def check_badges(r: Reporter) -> None:
    """Badges/*.json: keys, colours, fields, regexes old TVs compile, SEL names that exist."""
    packs = sorted((ROOT / "Badges").glob("*.json"))
    if not packs:
        return
    sel_names = _sel_names()
    before = r.errors
    for path in packs:
        try:
            badges = load_json_strict(read_text(path))["badges"]
        except Exception as exc:  # noqa: BLE001
            r.error(f"cannot load badge pack: {exc!r}", path)
            continue
        for idx, badge in enumerate(badges):
            _check_badge(r, path, idx, badge, sel_names)
    if r.errors == before:
        r.ok(f"{len(packs)} badge pack(s)")


def _check_quick_filter(r: Reporter, path: pathlib.Path, idx: int, item, sel_names: set[str]) -> None:
    if not isinstance(item, dict) or not item.get("name") or not item.get("query"):
        r.error(f"filter {idx} needs a name and a query", path)
        return
    label, query = item["name"], item["query"]
    _check_fields(r, path, label, item)
    m = re.fullmatch(r"/(.*)/([a-z]*)", query, re.S)
    if not m:
        return
    _check_pattern(r, path, label, m.group(1), query)
    if {"seMatched", "rseMatched"} & set(item.get("fields", [])):
        _check_sel_reference(r, path, label, m.group(1), sel_names)


def _check_quick_filter_pack(r: Reporter, path: pathlib.Path, sel_names: set[str]) -> None:
    try:
        data = load_json_strict(read_text(path))
    except Exception as exc:  # noqa: BLE001
        r.error(f"cannot load quick filter pack: {exc}", path)
        return
    filters = data.get("quickFilters") if isinstance(data, dict) else None
    if not isinstance(filters, list) or not filters:
        r.error('pack must be {"quickFilters": [ ... ]} with at least one filter', path)
        return
    names = [f.get("name") for f in filters if isinstance(f, dict)]
    for dupe in sorted(n for n, c in collections.Counter(names).items() if n and c > 1):
        r.error(f"duplicate quick filter name: {dupe}", path)
    for idx, item in enumerate(filters):
        _check_quick_filter(r, path, idx, item, sel_names)


def check_quickfilters(r: Reporter, args) -> None:
    """QuickFilters/*.json and Badges/*.json: pack shape, known fields, valid regexes, SEL names that exist."""
    check_badges(r)
    packs = sorted((ROOT / "QuickFilters").glob("*.json"))
    if not packs:
        return
    sel_names = _sel_names()
    before = r.errors
    for path in packs:
        _check_quick_filter_pack(r, path, sel_names)
    if r.errors == before:
        r.ok(f"Quick filter packs ({len(packs)} file(s))")


def check_yaml(r: Reporter, args) -> None:
    """Every tracked YAML file parses (workflows, issue templates, configs)."""
    try:
        import yaml  # type: ignore
    except ImportError:
        r.missing_tool("PyYAML is not installed (pip install -r .github/scripts/requirements.txt)")
        return
    for path in files_with_ext(".yml", ".yaml"):
        try:
            yaml.safe_load(read_text(path))
            r.ok(rel(path))
        except yaml.YAMLError as exc:
            line = getattr(getattr(exc, "problem_mark", None), "line", None)
            r.error(f"invalid YAML: {exc}", path, line + 1 if line is not None else None)


def _css_tree_node_path() -> str | None:
    """Return a NODE_PATH where css-tree is installed, installing it if needed."""
    if os.environ.get("NODE_PATH"):
        candidate = pathlib.Path(os.environ["NODE_PATH"]) / "css-tree"
        if candidate.exists():
            return os.environ["NODE_PATH"]
    return _npm_modules()


LEGACY_SCRIPT_CSS = re.compile(r"behavior|expression\s*\(|-moz-binding|javascript:", re.IGNORECASE)


def check_skin_sources(r: Reporter, skins: list[pathlib.Path]) -> None:
    """Skins match what build_skins.py makes of CSS Skins/src (skipped without that folder)."""
    try:
        outputs = build_skins.build_all(ROOT)
    except build_skins.SkinError as exc:
        r.error(f"skin sources: {exc}")
        return
    if not outputs:
        return
    stale = build_skins.stale(outputs)
    for path in stale:
        r.error("differs from its sources: edit CSS Skins/src and run python .github/scripts/build_skins.py", path)
    for path in skins:
        if path not in outputs:
            r.error("has no theme in CSS Skins/src/themes", path)
    if not stale:
        r.ok(f"{len(outputs)} skin(s) match CSS Skins/src")


def _check_css_syntax(r: Reporter, skins: list[pathlib.Path]) -> None:
    """Parse every skin with css-tree (css-syntax.js)."""
    node = shutil.which("node")
    if not node:
        r.missing_tool("node is not installed: CSS syntax not checked")
        return
    node_path = _css_tree_node_path()
    if not node_path:
        r.missing_tool("could not install the npm tools (npm ci): CSS syntax not checked")
        return
    env = dict(os.environ, NODE_PATH=node_path)
    result = subprocess.run(
        [node, str(SCRIPTS / "css-syntax.js"), *map(str, skins)],
        capture_output=True, text=True, encoding="utf-8", env=env,
        check=False,
    )
    for line in result.stdout.splitlines():
        _report_css_syntax_line(r, line)
    if result.returncode not in (0, 1):
        r.error(f"css-syntax.js failed: {result.stderr.strip()}")


def _report_css_syntax_line(r: Reporter, line: str) -> None:
    status, _, rest = line.partition("\t")
    file_s, _, detail = rest.partition("\t")
    if status == "OK":
        r.ok(f"{rel(pathlib.Path(file_s))} syntax (css-tree)")
    elif status == "ERROR":
        lineno, _, msg = detail.partition("\t")
        r.error(f"CSS syntax: {msg}", file_s, int(lineno) if lineno.isdigit() else None)


def _check_netflix_sans(r: Reporter, path: pathlib.Path) -> None:
    """Netflix Sans (Netflix/Dalton Maag) has no redistribution license.

    No skin may reference it in a declaration (comments are ignored) or embed
    its icon font.
    """
    content = read_text(path)
    code = re.sub(r"/\*[\s\S]*?\*/", "", content)
    # Any declaration value naming it (font-family, font shorthand or a
    # custom property such as --nflx-font) counts, not only font-family.
    if re.search(r":[^;{}]*netflix[\s_-]*sans", code, re.IGNORECASE):
        r.error("proprietary Netflix Sans must not be used or embedded; use the OFL-licensed Inter face", path)
    elif "NetflixSans-Icon" in content:
        r.error("NetflixSans-Icon font must not be embedded", path)
    else:
        r.ok(f"{rel(path)} uses no proprietary Netflix Sans font")


def _check_script_css(r: Reporter, path: pathlib.Path) -> None:
    """AIOStreams Community rejects an upload that contains a legacy script-running CSS feature.

    Its check matches the word anywhere: "scroll-behavior" or a comment saying
    "behavior" fails as "behavior".
    """
    found = sorted({m.group(0).lower() for m in LEGACY_SCRIPT_CSS.finditer(read_text(path))})
    if found:
        r.error(f"AIOStreams Community rejects script-running CSS ({', '.join(found)}), "
                "even inside a longer name or a comment", path)
    else:
        r.ok(f"{rel(path)} has no script-running CSS (behavior, expression(), -moz-binding, javascript:)")


def _check_netflix_budget(r: Reporter) -> None:
    """netflix.css: Community upload size and a single @font-face."""
    netflix = ROOT / "CSS Skins/netflix.css"
    if not netflix.exists():
        return
    content = read_text(netflix)
    size = len(content.encode("utf-8"))
    if size > NETFLIX_CSS_LIMIT:
        r.error(f"{size} bytes exceeds the {NETFLIX_CSS_LIMIT}-byte AIOStreams Community upload limit", netflix)
    else:
        r.ok(f"{rel(netflix)} is {size}/{NETFLIX_CSS_LIMIT} bytes")
    font_faces = content.count("@font-face")
    if font_faces != 1:
        r.error(f"expected exactly 1 @font-face block, found {font_faces}", netflix)
    else:
        r.ok(f"{rel(netflix)} has exactly 1 @font-face block")


def check_css(r: Reporter, args) -> None:
    """CSS skins: built from sources, css-tree syntax, no Netflix Sans or script-running CSS, Netflix size, @font-face."""
    skins = sorted((ROOT / "CSS Skins").glob("*.css"))
    check_skin_sources(r, skins)
    _check_css_syntax(r, skins)
    for path in skins:
        _check_netflix_sans(r, path)
    for path in skins:
        _check_script_css(r, path)
    _check_netflix_budget(r)


def _find_luac() -> str | None:
    for name in ("luac5.4", "luac54", "luac"):
        exe = shutil.which(name)
        if not exe:
            continue
        probe = subprocess.run([exe, "-v"], capture_output=True, text=True, check=False)
        if "Lua 5.4" in (probe.stdout + probe.stderr):
            return exe
    return None


def check_upstream(r: Reporter, args) -> None:
    """Bundled third-party files match the SHA-256 recorded in upstream.json."""
    problems = upstream.verify(ROOT)
    for path, problem in problems:
        r.error(problem, ROOT / path)
    if not problems:
        r.ok("Bundled third-party files match upstream.json")


def check_mpv(r: Reporter, args) -> None:
    """mpv: Lua 5.4 syntax (luac -p) and GLSL shader headers."""
    luac = _find_luac()
    lua_files = files_with_ext(".lua")
    if not luac:
        r.missing_tool("luac 5.4 not found (install Lua 5.4): Lua syntax not checked")
    else:
        for path in lua_files:
            result = subprocess.run([luac, "-p", str(path)], capture_output=True, text=True, check=False)
            if result.returncode != 0:
                r.error(f"Lua 5.4 syntax: {(result.stderr or result.stdout).strip()}", path)
            else:
                r.ok(f"{rel(path)} (Lua 5.4)")

    for path in files_with_ext(".glsl"):
        text = read_text(path)
        missing = [d for d in ("//!HOOK", "//!BIND", "//!DESC") if d not in text]
        if missing:
            r.error(f"GLSL shader missing directive(s): {', '.join(missing)}", path)
        header = "\n".join(text.splitlines()[:40])
        if not re.search(r"copyright|license|SPDX-License-Identifier", header, re.IGNORECASE):
            r.error("GLSL shader missing copyright/license header in its first 40 lines", path)
        if not missing:
            r.ok(f"{rel(path)} (HOOK/BIND/DESC + license header)")


MD_LINK_RE = re.compile(r"\[([^\[\]]*(?:\[[^\[\]]*\][^\[\]]*)*)\]\(([^)]+)\)")
# Allows balanced parentheses, e.g. .../2.1-mpv-configuration-(mpv.conf), and stops
# at brackets so a link written as [url](url) is not read as one URL.
MD_URL_RE = re.compile(r"https?://(?:[^\s<>()\[\]\"']|\([^\s<>()\[\]\"']*\))+")
MD_CODE_RE = re.compile(r"```[\s\S]*?```|`[^`\n]*`")


def strip_link_title(target: str) -> str:
    """Drop an optional "title" after a Markdown link target.

    Linear-time equivalent of re.sub with the pattern \\s+["'].*$ and an empty
    replacement, for a target without trailing whitespace: cut at the first
    whitespace run that is followed by a quote with no newline after it.
    """
    last_newline = target.rfind("\n")
    n = len(target)
    i = 0
    while i < n:
        if not target[i].isspace():
            i += 1
            continue
        end = i
        while end < n and target[end].isspace():
            end += 1
        if end < n and target[end] in "\"'" and end > last_newline:
            return target[:i]
        i = end
    return target


def scan_markdown() -> tuple[list[pathlib.Path], list[tuple[pathlib.Path, str]], set[str]]:
    """Return (Markdown files, broken local links, external URLs)."""
    md_files = files_with_ext(".md")
    broken: list[tuple[pathlib.Path, str]] = []
    external: set[str] = set()
    for md in md_files:
        text = MD_CODE_RE.sub("", read_text(md))
        for match in MD_LINK_RE.finditer(text):
            target = strip_link_title(match.group(2).strip()).strip("<>")
            if not target or target.startswith(("mailto:", "#")):
                continue
            if target.startswith(("http://", "https://")):
                external.add(target)
                continue
            file_part = target.split("#", 1)[0]
            if file_part and not (md.parent / urllib.parse.unquote(file_part)).resolve().exists():
                broken.append((md, target))
        for match in MD_URL_RE.finditer(text):
            external.add(match.group(0).rstrip(".,;:"))
    return md_files, broken, external


def check_links(r: Reporter, args) -> None:
    """Markdown: every relative link points to an existing file (offline)."""
    md_files, broken, external = scan_markdown()
    for md, target in broken:
        r.error(f"broken local link '{target}'", md)
    if not broken:
        r.ok(f"Local links across {len(md_files)} Markdown files ({len(external)} external URLs: see external-links)")


def check_external_links(r: Reporter, args) -> None:
    """Markdown: every external http(s) URL responds (network; weekly in CI)."""
    md_files, _, external = scan_markdown()

    def probe(url):
        """Request a URL and return what the link check needs."""
        req = urllib.request.Request(url, headers={
            "User-Agent": "Mozilla/5.0 (compatible; LinkChecker/1.0)",
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        })
        try:
            with urllib.request.urlopen(req, timeout=15) as resp:
                return url, resp.status, None
        except urllib.error.HTTPError as exc:
            if exc.code in (401, 403, 429):  # alive, but blocks bots / rate-limits
                return url, exc.code, None
            return url, exc.code, str(exc)
        except Exception as exc:  # noqa: BLE001 - report any network failure
            return url, None, str(exc)

    before = r.errors
    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:
        for url, status, err in pool.map(probe, sorted(external)):
            if err:
                r.error(f"checking {url}: {err}")
            else:
                print(f"OK ({status}): {url}")
    if r.errors == before:
        r.ok(f"{len(external)} external links across {len(md_files)} Markdown files")


# Node's built-in test runner covers the two helpers validate.py runs with node
# (css-syntax.js, formatter-render.mjs); pytest covers the Python scripts.
NODE_TEST_GLOB = "*.test.js"
TAP_COUNT_RE = re.compile(r"^# (tests|fail) (\d+)$", re.MULTILINE)
COVERAGE_RC = """\
[run]
branch = True
relative_files = True
source = .github/scripts
omit = .github/scripts/tests/*
"""


def _run_node_tests(r: Reporter, *extra: str) -> bool:
    """Run the node:test files in .github/scripts/tests; True when they pass."""
    node = shutil.which("node")
    if not node:
        r.missing_tool("node is not installed: tests of the Node helpers not run")
        return False
    tests = sorted((SCRIPTS / "tests").glob(NODE_TEST_GLOB))
    result = subprocess.run(
        [node, "--test", "--test-reporter=tap", "--test-reporter-destination=stdout", *extra, *map(str, tests)],
        cwd=ROOT, capture_output=True, text=True, encoding="utf-8",
        check=False,
    )
    counts = dict(TAP_COUNT_RE.findall(result.stdout))
    summary = f"{counts.get('tests', '?')} test(s), {counts.get('fail', '?')} failed"
    if result.returncode == 0:
        r.ok(f"Node helper tests: {summary}")
        return True
    print(result.stdout + result.stderr)
    r.error(f"node helper tests failed: {summary}")
    return False


def _script_lcov(text: str) -> str:
    """Keep only the lcov records of .github/scripts' own files, with repository paths.

    Node's coverage also lists the test files and the stand-in modules the
    tests write to the temp folder; SonarQube Cloud only needs the helpers.
    """
    kept = []
    for record in text.split("end_of_record"):
        match = re.search(r"^SF:(.+)$", record, re.MULTILINE)
        if not match:
            continue
        path = (ROOT / match.group(1).strip()).resolve()
        if path.parent != SCRIPTS.resolve():
            continue
        source = f"SF:{path.relative_to(ROOT.resolve()).as_posix()}"
        kept.append(record.strip("\n").replace(match.group(0), source, 1) + "\nend_of_record\n")
    return "".join(kept)


def check_coverage(r: Reporter, args) -> None:
    """Coverage of the script tests for SonarQube Cloud (coverage/coverage.xml, coverage/lcov.info)."""
    import importlib.util

    out = ROOT / "coverage"
    out.mkdir(exist_ok=True)

    if importlib.util.find_spec("coverage") is None or importlib.util.find_spec("pytest") is None:
        r.missing_tool(
            "coverage.py and pytest are not installed (pip install -r .github/scripts/requirements.txt "
            "-r .github/scripts/requirements-coverage.txt): Python coverage not measured"
        )
    else:
        rcfile = out / "coveragerc"
        rcfile.write_text(COVERAGE_RC, encoding="utf-8")
        env = dict(os.environ, COVERAGE_RCFILE=str(rcfile), COVERAGE_FILE=str(out / ".coverage"))
        coverage = [sys.executable, "-m", "coverage"]
        tests = subprocess.run(
            [*coverage, "run", "-m", "pytest", "-q", "-p", "no:cacheprovider", str(SCRIPTS / "tests")],
            cwd=ROOT, env=env, capture_output=True, text=True, encoding="utf-8",
            check=False,
        )
        if tests.returncode != 0:
            print(tests.stdout + tests.stderr)
            r.error("script tests failed under coverage.py: no Python coverage report")
        else:
            subprocess.run([*coverage, "xml", "-q", "-o", str(out / "coverage.xml")], cwd=ROOT, env=env, check=True)
            report = subprocess.run(
                [*coverage, "report", "--format=total"], cwd=ROOT, env=env,
                capture_output=True, text=True, encoding="utf-8", check=True,
            )
            r.ok(f"Python coverage {report.stdout.strip()}% (coverage/coverage.xml)")

    raw = out / "lcov-raw.info"
    if _run_node_tests(
        r, "--experimental-test-coverage", "--test-reporter=lcov", f"--test-reporter-destination={raw}",
    ):
        lcov = _script_lcov(raw.read_text(encoding="utf-8"))
        (out / "lcov.info").write_text(lcov, encoding="utf-8", newline="\n")
        r.ok(f"Node helper coverage for {lcov.count('end_of_record')} file(s) (coverage/lcov.info)")


def check_tests(r: Reporter, args) -> None:
    """Unit tests of these scripts (pytest and node --test, .github/scripts/tests)."""
    import importlib.util

    _run_node_tests(r)
    if importlib.util.find_spec("pytest") is None:
        r.missing_tool("pytest is not installed (pip install -r .github/scripts/requirements.txt): tests not run")
        return
    result = subprocess.run(
        [sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", str(SCRIPTS / "tests")],
        cwd=ROOT, capture_output=True, text=True, encoding="utf-8",
        check=False,
    )
    output = (result.stdout + result.stderr).strip()
    summary = output.splitlines()[-1] if output else "no output"
    if result.returncode == 0:
        r.ok(f"Script tests: {summary}")
    else:
        print(output)
        r.error(f"script tests failed: {summary}")


def parse_reuse_line(line: str) -> tuple[str, str | None, str] | None:
    """Split a `reuse lint --lines` line into (path, line number or None, message).

    Linear-time equivalent of re.match(r"^(.+?):(?:(\\d+):)? (.+)$", line).groups():
    the path is the shortest prefix that lets the rest parse, and None means no match.
    """
    if line.endswith("\n"):
        line = line[:-1]
    if "\n" in line:
        return None
    n = len(line)
    for colon in range(1, n):
        if line[colon] != ":":
            continue
        end = colon + 1
        while end < n and line[end].isdecimal():
            end += 1
        if end > colon + 1 and line.startswith(": ", end) and end + 2 < n:
            return line[:colon], line[colon + 1:end], line[end + 2:]
        if line.startswith(" ", colon + 1) and colon + 2 < n:
            return line[:colon], None, line[colon + 2:]
    return None


def check_reuse(r: Reporter, args) -> None:
    """REUSE 3.3: every file has copyright and license info (REUSE.toml, LICENSES/)."""
    import importlib.util

    if importlib.util.find_spec("reuse") is None:
        r.missing_tool("reuse is not installed (pip install -r .github/scripts/requirements.txt): licensing not checked")
        return
    result = subprocess.run(
        [sys.executable, "-m", "reuse", "--root", str(ROOT), "lint", "--lines"],
        cwd=ROOT, capture_output=True, text=True, encoding="utf-8",
        check=False,
    )
    if result.returncode == 0:
        r.ok("REUSE 3.3: every file has copyright and license information")
        return
    problems = [line for line in (result.stdout + result.stderr).splitlines() if line.strip()]
    for line in problems:
        parsed = parse_reuse_line(line)
        if parsed and (ROOT / parsed[0]).exists():
            file_part, line_part, message = parsed
            lineno = int(line_part) if line_part else None
            r.error(f"REUSE: {message} (annotate it in REUSE.toml)", ROOT / file_part, lineno)
        else:
            r.error(f"REUSE: {line}")
    if not problems:
        r.error(f"reuse lint failed with exit code {result.returncode}")


SIGNOFF_RE = re.compile(r"^Signed-off-by: .+ <[^<>@\s]+@[^<>\s]+>\s*$", re.MULTILINE)


def has_signoff(message: str) -> bool:
    """True when a commit message carries a DCO `Signed-off-by: Name <email>` trailer."""
    return bool(SIGNOFF_RE.search(message))


def check_dco(r: Reporter, args) -> None:
    """DCO: every non-merge commit since DCO_BASE (default origin/main) is signed off."""
    base = os.environ.get("DCO_BASE", "origin/main")
    listing = subprocess.run(
        ["git", "rev-list", "--no-merges", f"{base}..HEAD"],
        cwd=ROOT, capture_output=True, text=True, encoding="utf-8",
        check=False,
    )
    if listing.returncode != 0:
        r.missing_tool(f"cannot list commits since {base}: {listing.stderr.strip() or 'git failed'}")
        return
    shas = listing.stdout.split()
    unsigned = []
    for sha in shas:
        message = subprocess.run(
            ["git", "log", "-1", "--format=%B", sha],
            cwd=ROOT, capture_output=True, text=True, encoding="utf-8", check=True,
        ).stdout
        if not has_signoff(message):
            subject = message.strip().splitlines()[0] if message.strip() else "(no message)"
            unsigned.append(f"{sha[:7]} {subject}")
    if unsigned:
        r.error(
            "commits without a DCO sign-off (use `git commit -s`, or `git rebase --signoff "
            f"{base}` to fix existing ones): " + "; ".join(unsigned)
        )
    else:
        r.ok(f"DCO sign-off on {len(shas)} commit(s) since {base}")


CHECKS: dict[str, Callable[[Reporter, argparse.Namespace], None]] = {
    "hygiene": check_hygiene,
    "json": check_json,
    "formatters": check_formatters,
    "sel": check_sel,
    "quickfilters": check_quickfilters,
    "redos": check_redos,
    "yaml": check_yaml,
    "workflows": check_workflows,
    "css": check_css,
    "mpv": check_mpv,
    "upstream": check_upstream,
    "links": check_links,
    "reuse": check_reuse,
    "tests": check_tests,
    "external-links": check_external_links,
    "render": check_render,
    "sel-engine": check_sel_engine,
    "dco": check_dco,
    "coverage": check_coverage,
}
# Run only when named: external-links, render and sel-engine need the network
# (CI: their own jobs); dco needs a base branch to compare with (CI: pull requests);
# coverage repeats the tests for SonarQube Cloud (CI: its own workflow).
OPT_IN_CHECKS = {"external-links", "render", "sel-engine", "dco", "coverage"}


def main(argv: list[str] | None = None) -> int:
    """Run the selected checks and return the exit status."""
    for stream in (sys.stdout, sys.stderr):  # Windows consoles default to cp1252
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")

    parser = argparse.ArgumentParser(description="Validate ColorfulAndConcise files (CI and local).")
    parser.add_argument(
        "checks", nargs="*", metavar="CHECK",
        help=f"checks to run (default: all except {', '.join(sorted(OPT_IN_CHECKS))}): {', '.join(CHECKS)}",
    )
    parser.add_argument("--strict", action="store_true", help="treat missing tools as errors (default in CI)")
    parser.add_argument("--list", action="store_true", help="list available checks and exit")
    parser.add_argument(
        "--quiet", action="store_true",
        help="print only errors, skipped checks and the summary (for AI agents)",
    )
    args = parser.parse_args(argv)

    if args.list:
        for name, fn in CHECKS.items():
            note = "  [only when named]" if name in OPT_IN_CHECKS else ""
            print(f"{name:<15} {fn.__doc__.strip().splitlines()[0]}{note}")
        return 0

    unknown = [c for c in args.checks if c not in CHECKS]
    if unknown:
        parser.error(f"unknown check(s): {', '.join(unknown)}. Use --list.")

    os.chdir(ROOT)
    reporter = Reporter(strict=args.strict or IN_CI, quiet=args.quiet)
    selected = args.checks or [name for name in CHECKS if name not in OPT_IN_CHECKS]
    for name in selected:
        if args.quiet:
            pass
        elif IN_CI:
            print(f"::group::{name}")
        else:
            print(f"\n--- {name} ---")
        CHECKS[name](reporter, args)
        if IN_CI and not args.quiet:
            print("::endgroup::")

    summary = f"{reporter.errors} error(s), {reporter.warnings} warning(s)"
    if reporter.errors:
        print(f"\nValidation FAILED: {summary}", file=sys.stderr)
        return 1
    print(f"\nValidation passed: {summary}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

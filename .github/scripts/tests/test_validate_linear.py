"""The linear-time helpers in validate.py return what the regexes they replaced returned."""

from __future__ import annotations

import random
import re

import pytest

import validate

# The patterns replaced in validate.py (SonarCloud python:S8786), kept here as the reference.
OLD_COMMENT_RE = re.compile(r"/\*\s*([^#*][^*]*?)\s*\*/")
OLD_TITLE_RE = re.compile(r"""\s+["'].*$""")
OLD_REUSE_RE = re.compile(r"^(.+?):(?:(\d+):)? (.+)$")


def old_comment_names(text: str) -> list[str]:
    return [m.strip() for m in OLD_COMMENT_RE.findall(text)]


def old_strip_link_title(text: str) -> str:
    return OLD_TITLE_RE.sub("", text)


def old_parse_reuse_line(text: str):
    match = OLD_REUSE_RE.match(text)
    return match.groups() if match else None


COMMENT_CASES = [
    "", "/**/", "/* */", "/*#x*/", "/* #x*/", "/*x*/", "/* PT-BR Tier 1 */ a and b",
    "/*#x*/*y*/", "/*/*a*/", "/*a*//*b*/", "/*a* /*b*/", "/*\n a \t*/", "/*a", "a*/",
    "/* a */ x /* b */", "/*\u00a0é\u00a0*/", "//**/*x*/", "/*\x1c*/",
]
TITLE_CASES = [
    "", "a", "a 'b'", 'a "b"', "a\t'b", "a \n'b", "a 'b\nc'", "a  ''", " 'x", "'x",
    "a b 'c", "a\u00a0'b", "a 'b' 'c", "a\n b 'c\nd 'e",
]
REUSE_CASES = [
    "", "a", "a:", "a: ", "a: b", "a:1: b", "a:1:b", "a:1: ", "a::1: b", "a:b: c", ":x: y",
    "LICENSES/x.txt:3: missing license", "path/with:colon: msg", "a:12:34: b", "a:٣: b",
    "a:1: b\n", "a\n: b", "a: b\nc",
]


@pytest.mark.parametrize("text", COMMENT_CASES)
def test_comment_names_matches_regex(text):
    assert validate.comment_names(text) == old_comment_names(text)


@pytest.mark.parametrize("text", TITLE_CASES)
def test_strip_link_title_matches_regex(text):
    text = text.strip()  # scan_markdown strips the target first
    assert validate.strip_link_title(text) == old_strip_link_title(text)


@pytest.mark.parametrize("text", REUSE_CASES)
def test_parse_reuse_line_matches_regex(text):
    assert validate.parse_reuse_line(text) == old_parse_reuse_line(text)


def random_texts(alphabet: str, count: int = 4000, max_len: int = 14):
    rng = random.Random(20261222)
    for _ in range(count):
        yield "".join(rng.choice(alphabet) for _ in range(rng.randint(0, max_len)))


def test_random_comment_names():
    for text in random_texts("/*# a\n\t\u00a0"):
        assert validate.comment_names(text) == old_comment_names(text), repr(text)


def test_random_strip_link_title():
    for text in random_texts(" \t\n\u00a0\x1c'\"ab"):
        text = text.strip()
        assert validate.strip_link_title(text) == old_strip_link_title(text), repr(text)


def test_random_parse_reuse_line():
    for text in random_texts(":1٣ a\n"):
        assert validate.parse_reuse_line(text) == old_parse_reuse_line(text), repr(text)


def test_helpers_stay_fast_on_adversarial_input():
    """Inputs that make the old patterns backtrack finish quickly with the helpers."""
    n = 50_000
    assert validate.comment_names("/*" + " " * n) == []
    assert validate.strip_link_title("a" + " '" * n + "\nb") == "a" + " '" * n + "\nb"
    assert validate.parse_reuse_line("a" + ":" * n) is None

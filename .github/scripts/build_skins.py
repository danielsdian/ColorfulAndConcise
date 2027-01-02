#!/usr/bin/env python3
"""Build the CSS skins from a shared base and one theme file each.

    python .github/scripts/build_skins.py            # write CSS Skins/<name>.css
    python .github/scripts/build_skins.py --check    # fail if a skin is stale

`CSS Skins/src/base/*.css` is concatenated in file name order (without each
file's final newline). A theme,
`CSS Skins/src/themes/<name>.css`, fills it in:

- `/* @token name: value */` gives the text that replaces `{{name}}`;
- the lines between `/* @slot name */` and `/* @end */` replace the line
  `/* @slot name */` of the base. A base slot the theme leaves out is empty.

A line `/* @include name */` in a slot (or in the base) is replaced by
`CSS Skins/src/shared/name.css`, so a block that several skins have, but not
all of them, is written once. Shared files may use tokens, not includes.

The result is written to `CSS Skins/<name>.css`, which stays committed so the
published raw addresses keep working.
"""

from __future__ import annotations

import argparse
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]

TOKEN_DEF = re.compile(r"^/\* @token ([\w-]+): (.*?) \*/$", re.MULTILINE)
TOKEN_USE = re.compile(r"\{\{([\w-]+)\}\}")
SLOT_BLOCK = re.compile(r"^/\* @slot ([\w-]+) \*/\n(.*?)\n/\* @end \*/$", re.MULTILINE | re.DOTALL)
# In the base, the marker's line (with the newline before it) is what a slot replaces.
SLOT_MARK = re.compile(r"(?:\A|\n)/\* @slot ([\w-]+) \*/")
INCLUDE = re.compile(r"^/\* @include ([\w-]+) \*/$", re.MULTILINE)


class SkinError(Exception):
    """A theme or the base cannot be built."""


def sources(root: pathlib.Path) -> tuple[pathlib.Path, list[pathlib.Path]]:
    """The source folder and its theme files (none when there is no source folder)."""
    src = root / "CSS Skins" / "src"
    return src, sorted((src / "themes").glob("*.css"))


def read_base(src: pathlib.Path) -> str:
    """Concatenate the shared base rules in file name order."""
    parts = sorted((src / "base").glob("*.css"))
    if not parts:
        raise SkinError("CSS Skins/src/base has no .css files")
    # Each file ends with one newline of its own, which is not part of the skin.
    return "".join(part.read_text(encoding="utf-8").removesuffix("\n") for part in parts)


def read_shared(src: pathlib.Path) -> dict[str, str]:
    """The blocks themes can include, by file name (none without src/shared)."""
    return {
        part.stem: part.read_text(encoding="utf-8").removesuffix("\n")
        for part in sorted((src / "shared").glob("*.css"))
    }


def expand(css: str, shared: dict[str, str]) -> str:
    """`css` with every include line replaced by its shared block."""
    def block(match: re.Match[str]) -> str:
        """Return the shared block named by an include line."""
        name = match.group(1)
        if name not in shared:
            raise SkinError(f"there is no shared block named {name}")
        if INCLUDE.search(shared[name]):
            raise SkinError(f"shared block {name} has an include of its own")
        return shared[name]

    return INCLUDE.sub(block, css)


def build(base: str, theme: str, shared: dict[str, str] | None = None) -> str:
    """The skin that `theme` makes out of `base`."""
    tokens = dict(TOKEN_DEF.findall(theme))
    slots: dict[str, str] = {}
    for name, content in SLOT_BLOCK.findall(theme):
        if name in slots:
            raise SkinError(f"slot {name} is filled twice")
        slots[name] = content
    marks = SLOT_MARK.findall(base)
    twice = sorted({name for name in marks if marks.count(name) > 1})
    if twice:
        raise SkinError(f"the base has repeated slots: {', '.join(twice)}")
    unknown = sorted(set(slots) - set(marks))
    if unknown:
        raise SkinError(f"the base has no slot named {', '.join(unknown)}")
    # Expand before joining: a slot's first line can end up on the line before it.
    filled = {name: expand(content, shared or {}) for name, content in slots.items()}
    css = SLOT_MARK.sub(lambda m: filled.get(m.group(1), ""), expand(base, shared or {}))
    if "@include" in css:
        raise SkinError("an @include is not on a line of its own")
    missing = sorted(set(TOKEN_USE.findall(css)) - set(tokens))
    if missing:
        raise SkinError(f"no value for token {', '.join(missing)}")
    return TOKEN_USE.sub(lambda m: tokens[m.group(1)], css)


def build_all(root: pathlib.Path) -> dict[pathlib.Path, str]:
    """Each output path and its content; errors name the theme."""
    src, themes = sources(root)
    if not themes:
        return {}
    base = read_base(src)
    shared = read_shared(src)
    outputs = {}
    used: set[str] = set()
    for theme in themes:
        text = theme.read_text(encoding="utf-8")
        used.update(INCLUDE.findall(base + "\n" + text))
        try:
            outputs[root / "CSS Skins" / theme.name] = build(base, text, shared)
        except SkinError as exc:
            raise SkinError(f"{theme.name}: {exc}") from exc
    unused = sorted(set(shared) - used)
    if unused:
        raise SkinError(f"no skin includes the shared block {', '.join(unused)}")
    return outputs


def stale(outputs: dict[pathlib.Path, str]) -> list[pathlib.Path]:
    """Return the built skins that are missing or differ on disk."""
    return [
        path for path, css in outputs.items()
        if not path.exists() or path.read_bytes() != css.encode("utf-8")
    ]


def main(argv: list[str] | None = None) -> int:
    """Build the skins, or with --check only report stale ones."""
    parser = argparse.ArgumentParser(description=__doc__.split("\n", 1)[0])
    parser.add_argument("--check", action="store_true", help="only report skins that differ from the build")
    args = parser.parse_args(argv)
    try:
        outputs = build_all(ROOT)
    except SkinError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    changed = stale(outputs)
    for path in changed:
        print(f"{'stale' if args.check else 'wrote'}: {path.relative_to(ROOT).as_posix()}")
        if not args.check:
            path.write_bytes(outputs[path].encode("utf-8"))
    if not changed:
        print(f"{len(outputs)} skin(s) up to date")
    return 1 if args.check and changed else 0


if __name__ == "__main__":
    sys.exit(main())

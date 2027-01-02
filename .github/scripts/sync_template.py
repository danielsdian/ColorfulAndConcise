#!/usr/bin/env python3
"""Copy the PT-BR formatter into the PT-BR AIOStreams template.

    python .github/scripts/sync_template.py

The template embeds the formatter, so run this after changing it (and bump
`metadata.version`); `validate.py templates` fails while they differ.
"""

from __future__ import annotations

import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parents[2]
TEMPLATE = "Templates/colorful-concise-ptbr.json"
FORMATTER = "Formatter/Sterzeck_formatter_ptbr.json"


def embedded(template: dict) -> dict:
    """The template's custom formatter definition (name and description)."""
    return template["config"]["formatter"]["__value"]["definitions"]["custom"]


def main() -> None:
    """Embed the PT-BR formatter in the PT-BR template."""
    path = ROOT / TEMPLATE
    template = json.loads(path.read_text(encoding="utf-8"))
    formatter = json.loads((ROOT / FORMATTER).read_text(encoding="utf-8"))
    if embedded(template) == formatter:
        print(f"{TEMPLATE} is up to date")
        return
    embedded(template).clear()
    embedded(template).update(formatter)
    path.write_bytes((json.dumps(template, indent=2, ensure_ascii=False) + "\n").encode("utf-8"))
    print(f"wrote {TEMPLATE}; bump metadata.version before committing")


if __name__ == "__main__":
    main()

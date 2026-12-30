#!/usr/bin/env python3
"""Fail when an installed dependency uses a non-permissive license.

Allowed (permissive) families: MIT, Apache, BSD, ISC, MPL-2.0, PSF, Python,
Unlicense. Covers the runtime environment created by `uv sync`.
"""

from __future__ import annotations

import importlib.metadata as md
import re
import sys

ALLOWED = re.compile(
    r"(?i)\b(MIT|MIT-0|Apache|BSD|ISC|MPL-2\.0|Mozilla Public License 2\.0|PSF|Python Software Foundation|"
    r"Unlicense|Public Domain|CC0)\b"
)


def license_text(dist: md.Distribution) -> str:
    meta = dist.metadata
    parts = [
        meta.get("License-Expression") or "",
        meta.get("License") or "",
        " ".join(meta.get_all("Classifier") or []),
    ]
    return " ".join(parts).strip()


def main() -> int:
    bad: list[tuple[str, str]] = []
    unknown: list[str] = []
    for dist in md.distributions():
        name = dist.metadata.get("Name") or "?"
        text = license_text(dist)
        if not text:
            unknown.append(name)
            continue
        if not ALLOWED.search(text):
            bad.append((name, text.replace("\n", " ")[:120]))
    if unknown:
        print("No license metadata (review):", ", ".join(sorted(unknown)))
    if bad:
        print("Disallowed or unrecognized licenses:")
        for name, text in sorted(bad):
            print(f"  {name}: {text}")
        return 1
    print("All installed dependency licenses are permissive.")
    return 0


if __name__ == "__main__":
    sys.exit(main())

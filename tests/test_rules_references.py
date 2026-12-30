"""Consistency checks for the bundled orchestration rules."""

from __future__ import annotations

import asyncio
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CURSOR_RULES = ROOT / ".cursor" / "rules" / "trackproof.mdc"
CLAUDE_RULES = ROOT / ".claude" / "rules" / "trackproof.md"
PACKAGE_RULES = ROOT / "src" / "trackproof" / "rules" / "trackproof.md"

BANNED = (
    "TrackProof hosted",
    "get_workspace",
    "draft_connection_toolsets",
    "draft_report_settings",
    "upload_url",
    "trackproof.example",
)


def _body(text: str) -> str:
    if text.startswith("---"):
        end = text.index("---", 3)
        return text[end + 3:].lstrip("\n")
    return text


def test_synced_rules_match_the_canonical_source():
    body = _body(CURSOR_RULES.read_text(encoding="utf-8"))
    assert _body(CLAUDE_RULES.read_text(encoding="utf-8")) == body
    assert PACKAGE_RULES.read_text(encoding="utf-8") == CLAUDE_RULES.read_text(encoding="utf-8")


def test_rules_do_not_reference_hosted_only_features():
    for path in (CURSOR_RULES, CLAUDE_RULES, PACKAGE_RULES):
        text = path.read_text(encoding="utf-8")
        for banned in BANNED:
            assert banned not in text, f"{banned!r} leaked into {path.relative_to(ROOT)}"
    for command in (ROOT / ".claude" / "commands").glob("*.md"):
        text = command.read_text(encoding="utf-8")
        for banned in BANNED:
            assert banned not in text, f"{banned!r} leaked into {command.name}"


def test_every_tool_named_in_a_rules_table_exists():
    from trackproof.server import mcp

    tool_names = {t.name for t in asyncio.run(mcp.list_tools())}
    found: set[str] = set()
    in_tools = False
    for line in CURSOR_RULES.read_text(encoding="utf-8").splitlines():
        if line.startswith("### "):
            in_tools = "Tools" in line or "Reference" in line or "Commands" in line
        if in_tools and line.startswith("| `"):
            match = re.match(r"^\| `([a-z][a-z0-9_]+)`", line)
            if match:
                found.add(match.group(1))
    assert found, "no tool table rows parsed from the rules"
    assert found <= tool_names, f"rules mention missing tools: {sorted(found - tool_names)}"

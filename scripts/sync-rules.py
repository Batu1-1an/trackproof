#!/usr/bin/env python3
"""Sync orchestration rules + slash commands into all canonical locations.

Reads ``.cursor/rules/trackproof.mdc`` (the canonical, Cursor-flavoured source),
strips Cursor frontmatter, prepends Claude Code frontmatter, and writes the
result to:

  - ``.claude/rules/trackproof.md``        — for Claude Code in *this* repo
  - ``src/trackproof/rules/trackproof.md``     — bundled with the wheel for
                                         ``trackproof install-rules`` to install
                                         globally on user machines

Also copies ``.claude/commands/*.md`` into ``src/trackproof/rules/commands/`` so
slash commands ship with the package.

Run this after editing ``trackproof.mdc`` or any command file.
"""

from __future__ import annotations

import shutil
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
CURSOR_RULES = REPO_ROOT / ".cursor" / "rules" / "trackproof.mdc"
CLAUDE_RULES = REPO_ROOT / ".claude" / "rules" / "trackproof.md"
CLAUDE_COMMANDS_DIR = REPO_ROOT / ".claude" / "commands"

PACKAGE_RULES_DIR = REPO_ROOT / "src" / "trackproof" / "rules"
PACKAGE_RULES = PACKAGE_RULES_DIR / "trackproof.md"
PACKAGE_COMMANDS_DIR = PACKAGE_RULES_DIR / "commands"

CLAUDE_FRONTMATTER = """\
---
description: TrackProof MCP orchestration — tracking audit, Google Ads, GA4 and multi-platform ads
---
"""


def extract_body(content: str) -> str:
    """Strip YAML frontmatter (--- ... ---) and return the body."""
    if not content.startswith("---"):
        return content
    end = content.index("---", 3)
    return content[end + 3:].lstrip("\n")


def render_rules() -> str:
    """Render the Claude-format rules from the canonical Cursor source."""
    if not CURSOR_RULES.exists():
        raise FileNotFoundError(f"Canonical rules not found: {CURSOR_RULES}")
    body = extract_body(CURSOR_RULES.read_text(encoding="utf-8"))
    return CLAUDE_FRONTMATTER + "\n" + body


def rules_drift() -> list[Path]:
    """Targets that differ from the rendered canonical rules."""
    rendered = render_rules()
    stale: list[Path] = []
    for target in (CLAUDE_RULES, PACKAGE_RULES):
        if not target.exists() or target.read_text(encoding="utf-8") != rendered:
            stale.append(target)
    return stale


def commands_drift() -> list[str]:
    """Command files missing from or different in the packaged copy."""
    if not CLAUDE_COMMANDS_DIR.is_dir():
        return []
    problems: list[str] = []
    source = {p.name: p for p in CLAUDE_COMMANDS_DIR.glob("*.md")}
    for name, path in source.items():
        target = PACKAGE_COMMANDS_DIR / name
        if not target.exists() or target.read_bytes() != path.read_bytes():
            problems.append(f"stale command: {name}")
    for packaged in PACKAGE_COMMANDS_DIR.glob("*.md"):
        if packaged.name not in source:
            problems.append(f"stale packaged command: {packaged.name}")
    return problems


def sync_rules() -> str:
    """Sync the rules content. Returns the rendered Claude-format content."""
    rendered = render_rules()

    CLAUDE_RULES.parent.mkdir(parents=True, exist_ok=True)
    CLAUDE_RULES.write_text(rendered, encoding="utf-8")

    PACKAGE_RULES_DIR.mkdir(parents=True, exist_ok=True)
    PACKAGE_RULES.write_text(rendered, encoding="utf-8")

    return rendered


def sync_commands() -> int:
    """Mirror .claude/commands/*.md into the package. Returns count copied."""
    if not CLAUDE_COMMANDS_DIR.is_dir():
        return 0

    PACKAGE_COMMANDS_DIR.mkdir(parents=True, exist_ok=True)

    # Remove stale commands that no longer exist in the source
    source_names = {p.name for p in CLAUDE_COMMANDS_DIR.glob("*.md")}
    for stale in PACKAGE_COMMANDS_DIR.glob("*.md"):
        if stale.name not in source_names:
            stale.unlink()

    count = 0
    for cmd in CLAUDE_COMMANDS_DIR.glob("*.md"):
        shutil.copy2(cmd, PACKAGE_COMMANDS_DIR / cmd.name)
        count += 1
    return count


def main() -> None:
    if "--check" in sys.argv[1:]:
        stale = rules_drift()
        problems = commands_drift()
        for path in stale:
            print(f"Out of date: {path.relative_to(REPO_ROOT)}")
        for problem in problems:
            print(problem)
        if stale or problems:
            print("Run: python scripts/sync-rules.py")
            sys.exit(1)
        print("Rules and commands are in sync.")
        return

    sync_rules()
    cmd_count = sync_commands()

    print(f"Synced rules: {CURSOR_RULES.relative_to(REPO_ROOT)}")
    print(f"          -> {CLAUDE_RULES.relative_to(REPO_ROOT)}")
    print(f"          -> {PACKAGE_RULES.relative_to(REPO_ROOT)}")
    print(
        f"Synced {cmd_count} command(s):"
        f" {CLAUDE_COMMANDS_DIR.relative_to(REPO_ROOT)}"
    )
    print(f"            -> {PACKAGE_COMMANDS_DIR.relative_to(REPO_ROOT)}")


if __name__ == "__main__":
    main()

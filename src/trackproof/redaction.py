"""Central secret scrubbing for errors, audit entries and diagnostics."""

from __future__ import annotations

import re
from typing import Any

_PATTERNS: list[tuple[re.Pattern[str], str]] = [
    (re.compile(r"(?i)(bearer\s+)[A-Za-z0-9._~+/=-]{8,}"), r"\1[redacted]"),
    (re.compile(r"\bya29\.[A-Za-z0-9._-]{10,}\b"), "[redacted]"),
    (re.compile(r"\bEAA[A-Za-z0-9]{20,}\b"), "[redacted]"),
    (re.compile(r"\bAIza[0-9A-Za-z_-]{20,}\b"), "[redacted]"),
    (
        re.compile(
            r"(?i)((?:access_token|refresh_token|id_token|token|client_secret|developer_token|"
            r"api_key|password|secret|authorization)\s*[=:]\s*[\"']?)[^\"'\s,}&}]{4,}"
        ),
        r"\1[redacted]",
    ),
    (re.compile(r"(?i)(https?://[^/\s:@]+:)[^@\s/]+@"), r"\1[redacted]@"),
]


def scrub_text(text: str) -> str:
    """Replace token-shaped values in ``text`` with ``[redacted]``."""
    if not text:
        return text
    value = str(text)
    for pattern, replacement in _PATTERNS:
        value = pattern.sub(replacement, value)
    return value


def scrub_obj(value: Any) -> Any:
    """Recursively scrub strings in dicts, lists and tuples."""
    if isinstance(value, str):
        return scrub_text(value)
    if isinstance(value, dict):
        return {k: scrub_obj(v) for k, v in value.items()}
    if isinstance(value, list):
        return [scrub_obj(v) for v in value]
    if isinstance(value, tuple):
        return tuple(scrub_obj(v) for v in value)
    return value

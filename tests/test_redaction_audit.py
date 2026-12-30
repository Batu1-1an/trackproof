"""Secret scrubbing, audit log permissions/rotation and plan-id width."""

from __future__ import annotations

import json
import os
import stat

from trackproof.redaction import scrub_obj, scrub_text
from trackproof.safety.audit import FileAuditSink, MAX_AUDIT_BYTES


def test_scrub_text_removes_common_token_shapes():
    raw = (
        "Bearer abcdefghijklmnop1234 ya29.a0AfH6SMBexampletoken "
        "EAA" + "A" * 40 + " AIzaSyA1234567890abcdefghijklmnopq "
        "client_secret=supersecret123 access_token: tok_123456"
    )
    cleaned = scrub_text(raw)
    for leaked in ("abcdefghijklmnop1234", "ya29.a0AfH6SMBexampletoken", "supersecret123", "tok_123456"):
        assert leaked not in cleaned
    assert cleaned.count("[redacted]") >= 3


def test_scrub_obj_recurses():
    payload = {"error": "Bearer abcdefgh12345678", "nested": [{"note": "api_key=abcd1234"}]}
    cleaned = scrub_obj(payload)
    assert "abcdefgh12345678" not in json.dumps(cleaned)
    assert "abcd1234" not in json.dumps(cleaned)


def test_audit_sink_writes_owner_only_and_scrubs(tmp_path):
    path = tmp_path / "audit.log"
    FileAuditSink().record(
        {"operation": "draft", "error": "Bearer abcdefgh12345678", "changes": {"note": "token=secretvalue"}},
        log_file=str(path),
    )
    text = path.read_text()
    assert "abcdefgh12345678" not in text and "secretvalue" not in text
    if os.name != "nt":
        assert stat.S_IMODE(path.stat().st_mode) == 0o600


def test_audit_sink_rotates_when_large(tmp_path):
    path = tmp_path / "audit.log"
    path.write_text("x" * (MAX_AUDIT_BYTES + 10))
    sink = FileAuditSink()
    sink.record({"operation": "draft"}, log_file=str(path))
    backup = tmp_path / "audit.log.1"
    assert backup.exists()
    assert path.stat().st_size < 1024
    assert json.loads(path.read_text())["operation"] == "draft"
    sink.record({"operation": "draft2"}, log_file=str(path))
    assert "draft2" in path.read_text()


def test_plan_id_is_12_hex_chars():
    from trackproof.safety.preview import ChangePlan

    plan = ChangePlan()
    assert len(plan.plan_id) == 12
    int(plan.plan_id, 16)

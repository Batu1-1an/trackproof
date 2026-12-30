"""Scheduled watch mode: scoring, report files, webhook alerting and log."""

from __future__ import annotations

import json

from trackproof.audit_report import build_report
from trackproof.watch import watch_once


def test_watch_once_alerts_below_threshold_and_writes_reports(tmp_path):
    sent = []

    def fake_audit(**kwargs):
        return build_report({"attribution": {"error": "tracking broken"}})

    result = watch_once(
        min_score=90, webhook_url="https://hooks.example/abc", report_dir=str(tmp_path / "reports"),
        audit_fn=fake_audit, post=lambda url, payload: sent.append((url, payload)),
        log_path=str(tmp_path / "watch.log"),
    )
    assert result["alert"] is True and result["alerted"] is True
    assert sent and sent[0][0] == "https://hooks.example/abc"
    assert "TrackProof alert" in sent[0][1]["text"]
    assert len(result["reports"]) == 2
    for path in result["reports"]:
        assert (tmp_path / "reports").exists() and __import__("pathlib").Path(path).exists()
    log = (tmp_path / "watch.log").read_text().splitlines()
    assert json.loads(log[0])["alert"] is True


def test_watch_once_no_alert_when_healthy(tmp_path):
    sent = []
    result = watch_once(
        min_score=80, webhook_url="https://hooks.example/abc",
        audit_fn=lambda **k: build_report({"attribution": {"insights": []}}),
        post=lambda url, payload: sent.append((url, payload)),
        log_path=str(tmp_path / "watch.log"),
    )
    assert result["alert"] is False and result["alerted"] is False
    assert sent == []


def test_watch_once_records_webhook_failure(tmp_path):
    def broken_post(url, payload):
        raise RuntimeError("timeout")

    result = watch_once(
        min_score=90, webhook_url="https://hooks.example/abc",
        audit_fn=lambda **k: build_report({"attribution": {"error": "x"}}),
        post=broken_post, log_path=str(tmp_path / "watch.log"),
    )
    assert result["alert"] is True and result["alerted"] is False
    assert "timeout" in result["alert_error"]

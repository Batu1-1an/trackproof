"""Scored tracking audit: aggregation, scoring, rendering and CLI export."""

from __future__ import annotations

import json
import sys

from trackproof.audit_report import build_report, render_html, render_markdown, write_report


def test_build_report_scores_errors_and_warnings():
    sections = {
        "attribution": {"insights": ["GA4 sits 30% below Ads"], "status": "warning"},
        "ga4_property": {"checks": [], "insights": []},
        "key_event_imports": {"error": "missing credentials", "hint": "run trackproof init"},
        "consent": {"errors": 1, "warnings": 1, "findings": [
            {"id": "missing-consent-v2-signals", "severity": "error", "title": "Missing v2", "detail": "ad_user_data"},
            {"id": "no-consent-update", "severity": "warning", "title": "No update", "detail": "..."},
        ]},
    }
    report = build_report(sections)
    assert 0 <= report["score"] <= 70
    assert report["status"] == "critical"
    assert report["checked"]["key_event_imports"] == "error"
    assert report["checked"]["attribution"] == "warning"
    assert any(f["section"] == "consent" for f in report["findings"])


def test_build_report_healthy_when_all_ok():
    report = build_report({
        "attribution": {"insights": []},
        "ga4_property": {"insights": []},
        "key_event_imports": {"insights": []},
    })
    assert report["status"] == "healthy"
    assert report["score"] == 100


def test_renderers_and_write_report(tmp_path):
    report = build_report({"attribution": {"error": "bad <script>"}})
    md = render_markdown(report)
    html = render_html(report)
    assert "Tracking Audit" in md and "bad <script>" in md
    assert "&lt;script&gt;" in html and "<script>" not in html
    for fmt in ("md", "html", "json"):
        path = write_report(report, str(tmp_path / f"r.{fmt}"), fmt)
        assert path.exists() and path.stat().st_size > 10
    assert json.loads((tmp_path / "r.json").read_text())["score"] == report["score"]


def test_audit_cli_writes_html_report(tmp_path, monkeypatch, capsys):
    import trackproof
    from trackproof import server

    monkeypatch.setattr(server, "run_tracking_audit", lambda **kwargs: build_report({"attribution": {"insights": []}}))
    out = tmp_path / "audit.html"
    monkeypatch.setattr(sys, "argv", ["trackproof", "audit", "--html", str(out), "--quiet"])
    trackproof.main()
    assert out.exists()
    assert "Tracking Audit" in out.read_text()
    assert "100/100" in capsys.readouterr().out

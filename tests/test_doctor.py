"""`trackproof doctor` offline diagnostics and CLI."""

from __future__ import annotations

import json
import sys

import trackproof
from trackproof.doctor import run_doctor


def test_doctor_reports_warning_without_config(tmp_path, monkeypatch):
    monkeypatch.setenv("HOME", str(tmp_path))
    report = run_doctor()
    assert report["status"] in ("ok", "warning")
    names = {c["name"] for c in report["checks"]}
    assert {"python", "config", "safety", "google_token"} <= names


def test_doctor_flags_world_readable_token(tmp_path, monkeypatch):
    import os

    if os.name == "nt":
        return
    home = tmp_path / ".trackproof"
    home.mkdir(mode=0o700)
    token = home / "token.json"
    token.write_text("{}")
    token.chmod(0o644)
    monkeypatch.setenv("HOME", str(tmp_path))
    report = run_doctor()
    assert any(c["name"] == "token_permissions" and c["status"] == "warning" for c in report["checks"])


def test_doctor_cli_json(tmp_path, monkeypatch, capsys):
    monkeypatch.setenv("HOME", str(tmp_path))
    monkeypatch.setattr(sys, "argv", ["trackproof", "doctor", "--json"])
    trackproof.main()
    data = json.loads(capsys.readouterr().out)
    assert "checks" in data and data["status"] in ("ok", "warning", "error")

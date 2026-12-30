"""`trackproof demo` generates a sample report without credentials."""

from __future__ import annotations

import sys

import trackproof


def test_demo_writes_html(tmp_path, monkeypatch, capsys):
    out = tmp_path / "demo.html"
    monkeypatch.setattr(sys, "argv", ["trackproof", "demo", "--html", str(out)])
    trackproof.main()
    assert out.exists()
    text = out.read_text()
    assert "Tracking Audit" in text and "Demo tracking audit" in capsys.readouterr().out


def test_demo_prints_html_by_default(monkeypatch, capsys):
    monkeypatch.setattr(sys, "argv", ["trackproof", "demo"])
    trackproof.main()
    assert "<!doctype html>" in capsys.readouterr().out

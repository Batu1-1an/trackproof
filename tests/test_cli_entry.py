"""Tests for the top-level CLI dispatch (help, version, unknown commands)."""

import sys

import pytest

import trackproof


def test_help_prints_usage_and_returns(monkeypatch, capsys):
    monkeypatch.setattr(sys, "argv", ["trackproof", "--help"])
    trackproof.main()
    out = capsys.readouterr().out
    assert "Usage:" in out
    assert "trackproof init" in out


def test_short_help_flag(monkeypatch, capsys):
    monkeypatch.setattr(sys, "argv", ["trackproof", "-h"])
    trackproof.main()
    assert "trackproof --version" in capsys.readouterr().out


def test_version_flag(monkeypatch, capsys):
    monkeypatch.setattr(sys, "argv", ["trackproof", "--version"])
    trackproof.main()
    assert capsys.readouterr().out.strip().startswith("trackproof ")


def test_unknown_command_exits_with_error(monkeypatch, capsys):
    monkeypatch.setattr(sys, "argv", ["trackproof", "bogus"])
    with pytest.raises(SystemExit) as exc:
        trackproof.main()
    assert exc.value.code == 2
    err = capsys.readouterr().err
    assert "unknown command: bogus" in err
    assert "trackproof --help" in err

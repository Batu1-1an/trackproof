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


def test_init_config_installs_file_non_interactively(tmp_path, monkeypatch, capsys):
    import trackproof.cli as cli

    source = tmp_path / "my.yaml"
    source.write_text("ga4:\n  property_id: '123'\n", encoding="utf-8")
    target = tmp_path / "home" / "config.yaml"
    monkeypatch.setattr(cli, "_CONFIG_PATH", target)
    monkeypatch.setattr(sys, "argv", ["trackproof", "init", "--config", str(source)])
    trackproof.main()
    assert target.read_text(encoding="utf-8") == source.read_text(encoding="utf-8")
    assert "Config installed" in capsys.readouterr().out


def test_init_config_missing_file_exits_2(tmp_path, monkeypatch):
    monkeypatch.setattr(sys, "argv", ["trackproof", "init", "--config", str(tmp_path / "nope.yaml")])
    with pytest.raises(SystemExit) as exc:
        trackproof.main()
    assert exc.value.code == 2


def test_audit_help_prints_usage_without_starting_an_audit(monkeypatch, capsys):
    monkeypatch.setattr(sys, "argv", ["trackproof", "audit", "--help"])
    from trackproof import main

    main()
    out = capsys.readouterr().out
    assert "Usage: trackproof audit" in out
    assert "--gtm-container" in out

"""Tests for config loading and validation."""

from trackproof.config import TrackProofConfig, load_config


class TestLoadConfig:
    def test_returns_defaults_when_no_file(self, tmp_path):
        config = load_config(str(tmp_path / "nonexistent.yaml"))
        assert isinstance(config, TrackProofConfig)
        assert config.safety.max_daily_budget == 50.0
        assert config.safety.require_dry_run is True

    def test_loads_from_yaml(self, tmp_path):
        config_file = tmp_path / "config.yaml"
        config_file.write_text(
            "safety:\n"
            "  max_daily_budget: 25.0\n"
            "  require_dry_run: false\n"
            "  two_phase_apply: true\n"
            "ads:\n"
            "  customer_id: '123-456-7890'\n"
        )
        config = load_config(str(config_file))
        assert config.safety.max_daily_budget == 25.0
        assert config.safety.require_dry_run is False
        assert config.safety.two_phase_apply is True
        assert config.ads.customer_id == "123-456-7890"

    def test_loads_merchant_default_account(self, tmp_path):
        config_file = tmp_path / "config.yaml"
        config_file.write_text("merchant:\n  account_id: 1234567\n")
        config = load_config(str(config_file))
        assert config.merchant.account_id == "1234567"

    def test_merchant_account_defaults_empty(self, tmp_path):
        config_file = tmp_path / "config.yaml"
        config_file.write_text("merchant:\n")
        assert load_config(str(config_file)).merchant.account_id == ""
        assert TrackProofConfig().merchant.account_id == ""

    def test_two_phase_apply_defaults_on(self, tmp_path):
        config = load_config(str(tmp_path / "nonexistent.yaml"))
        assert config.safety.two_phase_apply is True

    def test_missing_sections_use_defaults(self, tmp_path):
        config_file = tmp_path / "config.yaml"
        config_file.write_text("ga4:\n  property_id: 'properties/123'\n")
        config = load_config(str(config_file))
        assert config.ga4.property_id == "properties/123"
        assert config.ads.developer_token == ""
        assert config.safety.max_daily_budget == 50.0

    def test_source_path_is_recorded_when_file_exists(self, tmp_path):
        config_file = tmp_path / "config.yaml"
        config_file.write_text("safety:\n  require_dry_run: false\n")
        config = load_config(str(config_file))
        assert config.source_path == str(config_file)

    def test_source_path_is_recorded_when_file_missing(self, tmp_path):
        missing = tmp_path / "nope.yaml"
        config = load_config(str(missing))
        assert config.source_path == str(missing)

    def test_source_path_expands_tilde_and_env(self, tmp_path, monkeypatch):
        monkeypatch.setenv("TRACKPROOF_CONFIG", str(tmp_path / "from-env.yaml"))
        config = load_config()
        assert config.source_path == str(tmp_path / "from-env.yaml")


class TestBlankValuesFallBackToDefaults:
    """An explicit empty value must mean "unset", not "use empty" (issue #65)."""

    def _write(self, tmp_path, body):
        path = tmp_path / "config.yaml"
        path.write_text(body)
        return path

    def test_blank_token_path_uses_the_default(self, tmp_path):
        from trackproof.config import load_config

        # Path("") is Path("."), the cwd always exists, so trackproof read the
        # working directory as a token file and died with a message that
        # pointed nowhere near the config.
        path = self._write(tmp_path, 'google:\n  token_path: ""\n')
        assert load_config(str(path)).google.token_path == "~/.trackproof/token.json"

    def test_whitespace_only_token_path_uses_the_default(self, tmp_path):
        from trackproof.config import load_config

        path = self._write(tmp_path, 'google:\n  token_path: "   "\n')
        assert load_config(str(path)).google.token_path == "~/.trackproof/token.json"

    def test_blank_log_file_uses_the_default(self, tmp_path):
        from trackproof.config import load_config

        path = self._write(tmp_path, 'safety:\n  log_file: ""\n')
        assert load_config(str(path)).safety.log_file == "~/.trackproof/audit.log"

    def test_a_real_value_still_wins(self, tmp_path):
        from trackproof.config import load_config

        path = self._write(tmp_path, 'google:\n  token_path: "/tmp/t.json"\n')
        assert load_config(str(path)).google.token_path == "/tmp/t.json"

    def test_numeric_customer_id_arrives_as_text(self, tmp_path):
        from trackproof.config import load_config

        path = self._write(tmp_path, "ads:\n  customer_id: 1234567890\n")
        assert load_config(str(path)).ads.customer_id == "1234567890"


def test_ads_client_omits_the_developer_token_when_none_is_configured(monkeypatch):
    """Access levels belong to the Cloud project since 2026-09-09; a config
    without a token must not send an empty header, and one with a legacy
    token keeps sending it."""
    from trackproof import config as config_module
    from trackproof.ads import client as ads_client

    captured: list[dict] = []

    class FakeClient:
        def __init__(self, credentials=None, **kwargs):
            captured.append(kwargs)

    monkeypatch.setattr("google.ads.googleads.client.GoogleAdsClient", FakeClient)
    monkeypatch.setattr(ads_client, "get_ads_credentials", lambda cfg: object(), raising=False)
    monkeypatch.setattr("trackproof.auth.get_ads_credentials", lambda cfg: object())

    ads_client.get_ads_client(config_module.TrackProofConfig())
    assert "developer_token" not in captured[-1]

    ads_client.get_ads_client(
        config_module.TrackProofConfig(ads=config_module.AdsConfig(developer_token="legacy"))
    )
    assert captured[-1]["developer_token"] == "legacy"


class TestProfiles:
    def test_profile_selects_config_under_profiles_dir(self, tmp_path, monkeypatch):
        from trackproof.config import load_config

        monkeypatch.setenv("HOME", str(tmp_path))
        monkeypatch.delenv("TRACKPROOF_CONFIG", raising=False)
        profiles = tmp_path / ".trackproof" / "profiles"
        profiles.mkdir(parents=True)
        (profiles / "acme.yaml").write_text("ga4:\n  property_id: '42'\n")
        monkeypatch.setenv("TRACKPROOF_PROFILE", "acme")
        cfg = load_config()
        assert cfg.ga4.property_id == "properties/42"
        assert cfg.source_path.endswith("profiles/acme.yaml")

    def test_invalid_profile_name_is_rejected(self, tmp_path, monkeypatch):
        import pytest
        from trackproof.config import load_config

        monkeypatch.setenv("HOME", str(tmp_path))
        monkeypatch.delenv("TRACKPROOF_CONFIG", raising=False)
        monkeypatch.setenv("TRACKPROOF_PROFILE", "../evil")
        with pytest.raises(ValueError):
            load_config()

"""health_check probes the GA4 Data API, not just the Admin API (issue #60)."""

import pytest

from trackproof import runtime, server
from trackproof.config import TrackProofConfig, GA4Config


@pytest.fixture
def stub_other_services(monkeypatch):
    """Keep the Ads and Reddit probes out of the way."""
    import trackproof.ads.gaql as gaql

    monkeypatch.setattr(gaql, "execute_query", lambda *_a, **_k: [])
    yield
    runtime.set_default_config(None)


def _summaries(*properties):
    return {
        "accounts": [{"properties": [{"property": p} for p in properties]}],
        "total_properties": len(properties),
    }


def _health(monkeypatch, *, config, summaries, probe):
    import trackproof.ga4.reports as reports

    runtime.set_default_config(config)
    monkeypatch.setattr(reports, "get_account_summaries", lambda _c: summaries)
    monkeypatch.setattr(reports, "probe_data_api", probe)
    return server.health_check()


def test_hidden_platforms_say_how_to_set_them_up(monkeypatch, stub_other_services):
    monkeypatch.setattr(server, "_HIDDEN_TAGS", {"reddit"})

    status = _health(
        monkeypatch,
        config=TrackProofConfig(),
        summaries=_summaries(),
        probe=lambda _c, _p: None,
    )

    assert status["reddit"] == "not_configured"
    assert "trackproof init" in status["hidden_toolsets"]["reddit"]
    assert "restart" in status["hidden_toolsets_note"]
    assert not [n for n in status["tools_offered"] if "reddit" in n]


def test_nothing_hidden_means_no_note(monkeypatch, stub_other_services):
    status = _health(
        monkeypatch,
        config=TrackProofConfig(),
        summaries=_summaries(),
        probe=lambda _c, _p: None,
    )

    assert "hidden_toolsets" not in status


def test_data_api_disabled_is_not_ok(monkeypatch, stub_other_services):
    def disabled(_config, _prop):
        raise RuntimeError("403 SERVICE_DISABLED: Google Analytics Data API has not been used")

    status = _health(
        monkeypatch,
        config=TrackProofConfig(ga4=GA4Config(property_id="123")),
        summaries=_summaries("properties/123"),
        probe=disabled,
    )

    assert status["ga4"] == "error"
    assert status["ga4_admin"] == "ok"
    assert status["ga4_data"] == "error"
    assert "SERVICE_DISABLED" in status["ga4_error"]


def test_both_surfaces_ok(monkeypatch, stub_other_services):
    probed = []
    status = _health(
        monkeypatch,
        config=TrackProofConfig(),
        summaries=_summaries("properties/987"),
        probe=lambda _c, prop: probed.append(prop),
    )

    assert (status["ga4"], status["ga4_admin"], status["ga4_data"]) == ("ok", "ok", "ok")
    # No configured property: the first accessible one is probed.
    assert probed == ["properties/987"]


def test_no_property_to_probe(monkeypatch, stub_other_services):
    status = _health(
        monkeypatch,
        config=TrackProofConfig(),
        summaries=_summaries(),
        probe=lambda *_a: pytest.fail("nothing to probe"),
    )

    assert status["ga4"] == "ok"
    assert status["ga4_data"] == "not_checked"


def test_health_check_reports_version_and_offered_tools(stub_other_services):
    # The AI compares tools_offered with its own tool list: a mismatch means
    # the client cached an older list (claude.ai, ChatGPT and Perplexity do).
    result = server.health_check()

    assert result["trackproof_version"]
    assert "health_check" in result["tools_offered"]
    assert "run_ga4_report" in result["tools_offered"]
    assert result["tools_offered"] == sorted(result["tools_offered"])
    assert "refresh" in result["tools_note"]
    # ChatGPT's plugin offers the tools OpenAI has published, so a refresh
    # does not bring a missing tool there and must not be the advice.
    assert "not available in ChatGPT yet" in result["tools_note"]
    assert "ChatGPT: the TrackProof plugin's settings" not in result["tools_note"]


def test_offered_tools_follow_the_runtime_visibility_hook():
    seen = {}

    def only_ga4(tools):
        seen.update(tools)
        return [name for name, tags in tools.items() if tags & {"ga4", "core"}]

    runtime.set_tool_visibility(only_ga4)
    try:
        names = server._offered_tool_names()
    finally:
        runtime.set_tool_visibility(None)

    assert "run_ga4_report" in names and "health_check" in names
    assert "get_campaign_performance" not in names
    # The hook gets every enabled tool with its tags.
    assert seen["get_campaign_performance"] == frozenset({"ads", "ads:read"})


def test_offered_tools_respect_trackproof_toolsets(monkeypatch):
    monkeypatch.setattr(server, "_ENABLED_TAGS", {"gsc", "core"})

    names = server._offered_tool_names()

    assert "run_gsc_report" in names and "health_check" in names
    assert "run_ga4_report" not in names


@pytest.mark.asyncio
async def test_server_announces_its_icons_and_website():
    from fastmcp import Client

    async with Client(server.mcp, mode="legacy") as client:
        info = client.initialize_result.server_info

    assert str(info.website_url).startswith("https://github.com/Batu1-1an/trackproof")
    assert not info.icons


def test_hosted_provider_without_an_integration_reports_not_configured(monkeypatch, stub_other_services):
    """Hosted, a provider that does not support an ad platform means the
    platform is not offered, even when shared config names its app."""
    import trackproof.ga4.reports as reports
    from trackproof import auth
    from trackproof.config import MicrosoftAdsConfig

    class OlderProvider:
        pass

    def no_local_files(*_a, **_k):
        raise AssertionError("hosted mode must not read local credential files")

    monkeypatch.setattr("trackproof.runtime.deployment_mode", lambda: "server")
    monkeypatch.setattr("trackproof.microsoft_ads.auth.local_credentials", no_local_files)
    monkeypatch.setattr(reports, "get_account_summaries", lambda _c: _summaries())
    monkeypatch.setattr(reports, "probe_data_api", lambda _c, _p: None)
    previous = auth.get_credentials_provider()
    auth.set_credentials_provider(OlderProvider())
    runtime.set_default_config(TrackProofConfig(
        microsoft_ads=MicrosoftAdsConfig(developer_token="dev-token", client_id="app-id"),
    ))
    try:
        status = server.health_check()
    finally:
        auth.set_credentials_provider(previous)
    assert status["microsoft_ads"] == "not_configured"


def test_a_host_that_does_not_offer_microsoft_does_not_report_it(monkeypatch, stub_other_services):
    """A hosted runtime hiding the Microsoft tools must not send its users
    to set it up; where the tools are offered, not_configured stays."""
    hide_microsoft = lambda tools: {n: t for n, t in tools.items() if "microsoft_ads" not in t}  # noqa: E731
    runtime.set_tool_visibility(hide_microsoft)
    try:
        status = _health(monkeypatch, config=TrackProofConfig(), summaries=_summaries(), probe=lambda _c, _p: None)
    finally:
        runtime.set_tool_visibility(None)
    assert "microsoft_ads" not in status
    assert "list_microsoft_ads_accounts" not in status["tools_offered"]

    status = _health(monkeypatch, config=TrackProofConfig(), summaries=_summaries(), probe=lambda _c, _p: None)
    assert status["microsoft_ads"] == "not_configured"


def test_a_hosted_workspace_without_microsoft_is_not_probed(monkeypatch):
    """Hosted runtimes may offer Microsoft only to workspaces that connected
    it. The others must not get a Microsoft error in their health check."""
    import trackproof.ga4.reports as reports
    from trackproof import auth

    class MicrosoftProvider:
        def microsoft_ads_credentials(self, config):
            raise AssertionError("a workspace without Microsoft must not be probed")

    monkeypatch.setattr("trackproof.runtime.deployment_mode", lambda: "server")
    monkeypatch.setattr(reports, "get_account_summaries", lambda _c: _summaries())
    monkeypatch.setattr(reports, "probe_data_api", lambda _c, _p: None)
    previous = auth.get_credentials_provider()
    auth.set_credentials_provider(MicrosoftProvider())
    runtime.set_default_config(TrackProofConfig())
    runtime.set_tool_visibility(lambda tools: {n: t for n, t in tools.items() if "microsoft_ads" not in t})
    try:
        status = server.health_check()
    finally:
        runtime.set_tool_visibility(None)
        auth.set_credentials_provider(previous)
    assert "microsoft_ads" not in status


def test_health_check_reports_overall_status_and_extra_surfaces(monkeypatch, stub_other_services):
    status = _health(
        monkeypatch,
        config=TrackProofConfig(),
        summaries=_summaries(),
        probe=lambda _c, _p: None,
    )
    assert status["status"] == "ok"
    assert status["gsc"] == "not_configured"
    assert status["gtm"] == "not_configured"
    assert status["merchant"] == "not_configured"
    assert status["pagespeed"] == "keyless"
    assert status["views"] in ("disabled", "enabled", "missing_dependency")

def test_health_check_marks_a_failing_gsc_probe_as_degraded(monkeypatch, stub_other_services):
    from trackproof.config import GscConfig
    import trackproof.gsc.reports as gsc_reports

    def boom(_cfg):
        raise RuntimeError("403 insufficientPermissions")

    monkeypatch.setattr(gsc_reports, "list_gsc_sites", boom)
    status = _health(
        monkeypatch,
        config=TrackProofConfig(gsc=GscConfig(site_url="sc-domain:example.com")),
        summaries=_summaries(),
        probe=lambda _c, _p: None,
    )
    assert status["gsc"] == "error"
    assert status["status"] == "degraded"
    assert "gsc" in status["failing_services"]

def test_health_check_warns_when_core_ids_are_missing(monkeypatch, stub_other_services):
    status = _health(
        monkeypatch,
        config=TrackProofConfig(),
        summaries=_summaries(),
        probe=lambda _c, _p: None,
    )
    assert any("trackproof init" in w for w in status["config_warnings"])

"""MCP result semantics: failures are flagged isError and tool annotations carry hints."""

from __future__ import annotations

import pytest
from fastmcp import Client

from trackproof import server


@pytest.mark.asyncio
async def test_tool_failure_is_flagged_is_error(monkeypatch):
    @server._tool(title="Failing test tool", annotations=server._READONLY, tags={"core"})
    def _always_fails():
        raise RuntimeError("boom")

    async with Client(server.mcp) as client:
        result = await client.call_tool("_always_fails", {}, raise_on_error=False)
    assert result.is_error
    assert "boom" in str(result.content)


def test_annotations_carry_idempotency_and_world_hints():
    assert server._READONLY.idempotent_hint is True
    assert server._WRITE.idempotent_hint is False
    assert server._LOCAL_READONLY.open_world_hint is False
    assert server._READONLY.open_world_hint is True


@pytest.mark.asyncio
async def test_flagship_tools_advertise_output_schemas():
    async with Client(server.mcp) as client:
        tools = {t.name: t for t in await client.list_tools()}
    for name in (
        "run_tracking_audit", "consent_mode_check", "reconcile_orders",
        "get_account_summaries", "run_ga4_report", "run_gsc_report",
        "get_campaign_performance", "get_ad_performance",
        "get_keyword_performance", "get_search_terms",
    ):
        schema = tools[name].output_schema
        assert schema and schema.get("type") == "object", name
        assert "error" in schema.get("properties", {}), name


@pytest.mark.asyncio
async def test_consent_mode_check_validates_against_its_schema():
    async with Client(server.mcp) as client:
        result = await client.call_tool("consent_mode_check", {"html": "<script>gtag('consent','default',{ad_storage:'denied',analytics_storage:'denied',ad_user_data:'denied',ad_personalization:'denied'});</script>"}, raise_on_error=False)
    assert not result.is_error
    assert result.structured_content["status"] in ("ok", "warning", "error")

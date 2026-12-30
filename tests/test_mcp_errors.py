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

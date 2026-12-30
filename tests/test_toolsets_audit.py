"""Toolset behaviour: the audit starter set, tracking self-containment, hidden Google surfaces."""

from __future__ import annotations

import json
import os
import subprocess
import sys


def _tools_with_env(env_extra: dict[str, str]) -> set[str]:
    env = {**os.environ, **env_extra}
    proc = subprocess.Popen(
        [sys.executable, "-m", "trackproof"],
        stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
        text=True, bufsize=1, env=env,
    )
    try:
        def request(payload):
            proc.stdin.write(json.dumps(payload) + "\n")
            proc.stdin.flush()
            return json.loads(proc.stdout.readline())

        request({"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {
            "protocolVersion": "2025-06-18", "capabilities": {},
            "clientInfo": {"name": "t", "version": "0.1"}}})
        proc.stdin.write(json.dumps({"jsonrpc": "2.0", "method": "notifications/initialized"}) + "\n")
        listing = request({"jsonrpc": "2.0", "id": 2, "method": "tools/list"})
        return {tool["name"] for tool in listing["result"]["tools"]}
    finally:
        proc.kill()
        proc.wait(timeout=10)


def test_audit_toolset_bundles_the_tracking_audit_stack(tmp_path):
    names = _tools_with_env({"TRACKPROOF_TOOLSETS": "audit", "HOME": str(tmp_path)})
    for required in ("attribution_check", "validate_tracking", "audit_event_coverage", "run_ga4_report", "health_check"):
        assert required in names, required


def test_tracking_toolset_is_self_contained(tmp_path):
    names = _tools_with_env({"TRACKPROOF_TOOLSETS": "tracking", "HOME": str(tmp_path)})
    assert "audit_event_coverage" in names
    assert "validate_tracking" in names
    assert "draft_campaign" not in names


def test_unconfigured_google_surfaces_are_hidden(tmp_path):
    names = _tools_with_env({"HOME": str(tmp_path)})
    assert "run_gsc_report" not in names
    assert "list_gtm_accounts" not in names
    assert "get_merchant_feed_health" not in names
    assert "audit_event_coverage" in names  # tracking-tagged, not a Google-config surface
    assert "health_check" in names

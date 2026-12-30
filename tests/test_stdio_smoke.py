"""End-to-end smoke test: start the real server over stdio and call tools/list."""

from __future__ import annotations

import json
import subprocess
import sys
import time

import pytest


@pytest.mark.timeout(45) if hasattr(pytest.mark, "timeout") else (lambda f: f)
def test_stdio_initialize_and_tools_list():
    proc = subprocess.Popen(
        [sys.executable, "-m", "trackproof"],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        bufsize=1,
    )
    try:
        def request(payload: dict) -> dict:
            assert proc.stdin and proc.stdout
            proc.stdin.write(json.dumps(payload) + "\n")
            proc.stdin.flush()
            line = proc.stdout.readline()
            assert line, f"server closed stdout; stderr={proc.stderr.read()[:2000] if proc.stderr else ''}"
            return json.loads(line)

        started = time.monotonic()
        init = request({
            "jsonrpc": "2.0",
            "id": 1,
            "method": "initialize",
            "params": {
                "protocolVersion": "2025-06-18",
                "capabilities": {},
                "clientInfo": {"name": "smoke", "version": "0.1"},
            },
        })
        elapsed = time.monotonic() - started
        assert init["result"]["serverInfo"]["name"] == "TrackProof"
        assert elapsed < 30, f"cold start took {elapsed:.1f}s"

        assert proc.stdin
        proc.stdin.write(json.dumps({"jsonrpc": "2.0", "method": "notifications/initialized"}) + "\n")
        listing = request({"jsonrpc": "2.0", "id": 2, "method": "tools/list"})
        names = {tool["name"] for tool in listing["result"]["tools"]}
        assert "health_check" in names
        assert "confirm_and_apply" in names
    finally:
        proc.kill()
        proc.wait(timeout=10)


def test_sync_rules_check_mode_passes():
    result = subprocess.run(
        [sys.executable, "scripts/sync-rules.py", "--check"],
        capture_output=True,
        text=True,
        timeout=30,
    )
    assert result.returncode == 0, result.stdout + result.stderr

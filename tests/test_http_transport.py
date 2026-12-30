"""Streamable HTTP transport: `serve --transport http` opens a port and serves MCP."""

from __future__ import annotations

import os
import socket
import subprocess
import sys
import time


def _free_port() -> int:
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]


def test_http_transport_starts_and_accepts_connections(tmp_path):
    port = _free_port()
    env = {**os.environ, "HOME": str(tmp_path), "TRACKPROOF_TOOLSETS": "tracking"}
    proc = subprocess.Popen(
        [sys.executable, "-m", "trackproof", "serve", "--transport", "http", "--host", "127.0.0.1", "--port", str(port)],
        stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, env=env,
    )
    try:
        deadline = time.time() + 30
        connected = False
        while time.time() < deadline:
            if proc.poll() is not None:
                break
            try:
                with socket.create_connection(("127.0.0.1", port), timeout=1):
                    connected = True
                    break
            except OSError:
                time.sleep(0.3)
        assert connected, f"server did not open port {port}; stderr={proc.stderr.read()[:1000] if proc.stderr else ''}"
    finally:
        proc.terminate()
        try:
            proc.wait(timeout=10)
        except subprocess.TimeoutExpired:
            proc.kill()

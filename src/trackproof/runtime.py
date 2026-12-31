"""Per-request runtime context for an embedded TrackProof server.

TrackProof is a self-hosted MCP server: one user, one process, config loaded
from ``~/.trackproof/config.yaml``. The context helpers here also let an
embedder bind a different config per request (``use_runtime``) and narrow
which tools are offered (``set_tool_visibility``). FastMCP executes sync tools
through anyio's thread offloading, which copies the caller's contextvars into
the worker thread, so values bound here are visible inside tool bodies.
"""

from __future__ import annotations

import threading
from contextlib import contextmanager
from contextvars import ContextVar
from typing import TYPE_CHECKING, Callable, Iterable, Iterator

if TYPE_CHECKING:
    from trackproof.config import TrackProofConfig

LOCAL_TENANT = "local"

_config_var: ContextVar["TrackProofConfig | None"] = ContextVar(
    "trackproof_config", default=None
)
_tenant_var: ContextVar[str | None] = ContextVar("trackproof_tenant", default=None)

_default_config: TrackProofConfig | None = None
_default_config_lock = threading.Lock()


# Which registered tools the current caller is actually offered, given each
# tool's tags. Embedders can install a filter so health_check reports the same
# list the caller's tools/list shows.
ToolVisibility = Callable[[dict[str, frozenset[str]]], Iterable[str]]
_tool_visibility: ToolVisibility | None = None


def set_tool_visibility(fn: ToolVisibility | None) -> None:
    """Install the per-request tool filter. Called once at startup."""
    global _tool_visibility
    _tool_visibility = fn


def tool_visibility() -> ToolVisibility | None:
    return _tool_visibility


def default_setting_hint(config_key: str) -> str:
    """How to set a missing default: a key in the config file."""
    return f"set {config_key} in the config (~/.trackproof/config.yaml)"


def current_config() -> TrackProofConfig:
    """Return the config for the current execution context.

    Resolution order:
    1. A config bound to the current context via :func:`use_runtime`
       (or :func:`set_default_config` in tests).
    2. The process-wide default, loaded lazily from
       ``~/.trackproof/config.yaml`` on first use.
    """
    cfg = _config_var.get()
    if cfg is not None:
        return cfg

    global _default_config
    if _default_config is None:
        with _default_config_lock:
            if _default_config is None:
                from trackproof.config import load_config

                _default_config = load_config()
    return _default_config


def set_default_config(config: TrackProofConfig | None) -> None:
    """Set (or clear with ``None``) the process-wide fallback config.

    The stdio entry point may call this once at startup; tests use it to
    inject fixtures without touching ``~/.trackproof``.
    """
    global _default_config
    _default_config = config


def current_tenant() -> str:
    """Return the tenant id for the current execution context ("local" by default)."""
    return _tenant_var.get() or LOCAL_TENANT


@contextmanager
def use_runtime(
    config: TrackProofConfig, *, tenant: str = LOCAL_TENANT
) -> Iterator[None]:
    """Bind a config (and tenant id) to the current execution context.

    Tests and embedders use this to run tool code against a fixture config.
    """
    config_token = _config_var.set(config)
    tenant_token = _tenant_var.set(tenant)
    try:
        yield
    finally:
        _config_var.reset(config_token)
        _tenant_var.reset(tenant_token)

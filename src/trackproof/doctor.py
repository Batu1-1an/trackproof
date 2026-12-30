"""`trackproof doctor`: offline health checks for config, tokens and dependencies."""

from __future__ import annotations

import os
import stat
import sys
from pathlib import Path
from typing import Any


def _token_status(path_value: str) -> dict[str, Any]:
    path = Path(path_value).expanduser()
    if not path.exists():
        return {"path": str(path), "present": False}
    info: dict[str, Any] = {"path": str(path), "present": True, "size": path.stat().st_size}
    try:
        mode = stat.S_IMODE(path.stat().st_mode)
        info["mode"] = oct(mode)
        if os.name != "nt" and mode & 0o077:
            info["warning"] = "token file is readable by other users; expected 0600"
    except OSError:
        pass
    return info


def run_doctor(config_path: str | None = None) -> dict[str, Any]:
    """Collect local diagnostics without calling any external API."""
    from trackproof.config import load_config, TrackProofConfig

    checks: list[dict[str, Any]] = []
    errors = 0
    warnings = 0

    def add(name: str, status: str, detail: str) -> None:
        nonlocal errors, warnings
        if status == "error":
            errors += 1
        elif status == "warning":
            warnings += 1
        checks.append({"name": name, "status": status, "detail": detail})

    py_ok = sys.version_info >= (3, 11)
    add("python", "ok" if py_ok else "error", f"{sys.version.split()[0]} (needs >=3.11)")

    try:
        config = load_config(config_path) if config_path else load_config()
    except Exception as exc:  # noqa: BLE001
        add("config", "error", f"could not load config: {exc}")
        config = TrackProofConfig()
    else:
        if config.source_path and Path(config.source_path).expanduser().exists():
            add("config", "ok", f"loaded {config.source_path}")
        else:
            add("config", "warning", "no config file found; run `trackproof init`")

    if not config.ga4.property_id and not config.ads.customer_id:
        add("google", "warning", "ga4.property_id and ads.customer_id are both empty")
    else:
        add("google", "ok", f"ga4={config.ga4.property_id or '-'} ads={config.ads.customer_id or '-'}")

    add("google_token", *((lambda s: ("ok", s["path"]) if s["present"] else ("warning", f"missing {s['path']} — run `trackproof init`"))(_token_status(config.google.token_path))))
    add("reddit_token", *((lambda s: ("ok", s["path"]) if s["present"] else ("info", "not configured"))(_token_status(config.reddit.token_path))))
    add("microsoft_token", *((lambda s: ("ok", s["path"]) if s["present"] else ("info", "not configured"))(_token_status(config.microsoft_ads.token_path))))
    add("linkedin_token", *((lambda s: ("ok", s["path"]) if s["present"] else ("info", "not configured"))(_token_status(config.linkedin_ads.token_path))))
    add("meta_token", *((lambda s: ("ok", s["path"]) if s["present"] else ("info", "not configured"))(_token_status(config.meta_ads.token_path))))

    for path_value in (config.google.token_path, config.reddit.token_path, config.microsoft_ads.token_path, config.linkedin_ads.token_path, config.meta_ads.token_path):
        t = _token_status(path_value)
        if t.get("warning"):
            add("token_permissions", "warning", f"{t['path']}: {t['warning']}")

    add("safety", "ok", f"require_dry_run={config.safety.require_dry_run} two_phase_apply={config.safety.two_phase_apply} max_daily_budget={config.safety.max_daily_budget}")
    add("views", "ok" if config.views.enabled else "info", "enabled" if config.views.enabled else "disabled (optional)")
    try:
        import importlib.metadata as md

        add("version", "ok", f"trackproof {md.version('trackproof')}")
    except Exception:  # noqa: BLE001
        add("version", "info", "package metadata not found (source checkout?)")

    return {
        "status": "error" if errors else ("warning" if warnings else "ok"),
        "errors": errors,
        "warnings": warnings,
        "checks": checks,
    }

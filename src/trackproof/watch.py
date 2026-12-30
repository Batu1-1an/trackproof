"""Scheduled tracking audits with webhook alerts (`trackproof watch`)."""

from __future__ import annotations

import json
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable

from trackproof.audit_report import write_report


def _slack_payload(report: dict[str, Any], min_score: int) -> dict[str, Any]:
    findings = report.get("findings") or []
    top = "; ".join(f"[{f['section']}] {f['message']}" for f in findings[:5]) or "no details"
    return {
        "text": (
            f"TrackProof alert: score {report['score']}/100 ({report['status']}, threshold {min_score}). "
            f"Top findings: {top}"
        ),
        "score": report["score"],
        "status": report["status"],
        "findings": findings[:10],
    }


def watch_once(
    *,
    audit_kwargs: dict[str, Any] | None = None,
    min_score: int = 80,
    webhook_url: str = "",
    report_dir: str = "",
    audit_fn: Callable[..., dict[str, Any]] | None = None,
    post: Callable[[str, dict[str, Any]], Any] | None = None,
    log_path: str | None = None,
) -> dict[str, Any]:
    """Run one audit, optionally write reports, alert on low scores, append a log line."""
    if audit_fn is None:
        from trackproof.server import run_tracking_audit as audit_fn  # type: ignore[no-redef]
    if post is None:
        import requests

        def post(url: str, payload: dict[str, Any]):
            response = requests.post(url, json=payload, timeout=15)
            response.raise_for_status()
            return response

    report = audit_fn(**(audit_kwargs or {}))
    timestamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    written: list[str] = []
    if report_dir:
        base = Path(report_dir).expanduser()
        base.mkdir(parents=True, exist_ok=True)
        for fmt in ("json", "html"):
            target = base / f"audit-{timestamp}.{fmt}"
            write_report(report, str(target), fmt)
            written.append(str(target))

    alert = int(report.get("score", 100)) < int(min_score) or report.get("status") == "critical"
    alerted = False
    alert_error = ""
    if alert and webhook_url:
        try:
            post(webhook_url, _slack_payload(report, min_score))
            alerted = True
        except Exception as exc:  # noqa: BLE001
            alert_error = str(exc)

    entry = {
        "timestamp": report.get("generated_at"),
        "score": report.get("score"),
        "status": report.get("status"),
        "alert": alert,
        "alerted": alerted,
        **({"alert_error": alert_error} if alert_error else {}),
        "reports": written,
    }
    log_file = Path(log_path).expanduser() if log_path else Path.home() / ".trackproof" / "watch.log"
    try:
        log_file.parent.mkdir(parents=True, exist_ok=True)
        with log_file.open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(entry) + "\n")
    except OSError:
        pass
    return {**entry, "report": report}


def watch_loop(interval_seconds: int, run_once: Callable[[], dict[str, Any]]) -> None:
    """Call ``run_once`` forever, sleeping ``interval_seconds`` between runs."""
    while True:
        run_once()
        time.sleep(max(60, int(interval_seconds)))

"""Tracking audit report: scoring, normalisation and Markdown/HTML/JSON export."""

from __future__ import annotations

import html as _html
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

SECTION_WEIGHTS = {
    "attribution": 20,
    "ga4_property": 15,
    "key_event_imports": 20,
    "tracking_events": 15,
    "event_coverage": 10,
    "consent": 20,
}


def build_report(sections: dict[str, Any], extra_context: dict[str, Any] | None = None) -> dict[str, Any]:
    """Turn raw section results into a scored report with normalised findings."""
    findings: list[dict[str, str]] = []
    score = 100
    checked: dict[str, str] = {}

    for name, weight in SECTION_WEIGHTS.items():
        result = sections.get(name)
        if result is None:
            checked[name] = "skipped"
            continue
        if not isinstance(result, dict):
            checked[name] = "ok" if result else "skipped"
            continue
        if result.get("error"):
            checked[name] = "error"
            score -= weight
            findings.append({
                "section": name,
                "severity": "error",
                "message": str(result.get("error")),
                "hint": str(result.get("hint") or ""),
            })
            continue
        if name == "consent":
            errors = int(result.get("errors") or 0)
            warnings = int(result.get("warnings") or 0)
            checked[name] = "error" if errors else ("warning" if warnings else "ok")
            score -= min(weight, errors * (weight // 2))
            score -= min(4, warnings)
            for finding in result.get("findings") or []:
                severity = str(finding.get("severity") or "info")
                if severity in ("error", "warning"):
                    findings.append({
                        "section": "consent",
                        "severity": severity,
                        "message": str(finding.get("title") or finding.get("id")),
                        "hint": str(finding.get("detail") or ""),
                    })
            continue

        insights = result.get("insights") or []
        status = str(result.get("status") or "").lower()
        sev = "ok"
        if result.get("warnings") or status in ("warning", "warn", "degraded"):
            sev = "warning"
        if insights or result.get("missing") or result.get("events_missing"):
            sev = "warning"
        checked[name] = sev
        if sev == "warning":
            score -= min(weight // 2, 5 + 2 * len(insights or []))
            for item in (insights or [])[:5]:
                findings.append({
                    "section": name,
                    "severity": "warning",
                    "message": item if isinstance(item, str) else json.dumps(item, ensure_ascii=False),
                    "hint": "",
                })
            for key in ("missing", "events_missing"):
                for item in (result.get(key) or [])[:5]:
                    findings.append({
                        "section": name,
                        "severity": "warning",
                        "message": f"Missing: {item}",
                        "hint": "",
                    })

    score = max(0, min(100, int(round(score))))
    if score >= 80:
        status = "healthy"
    elif score >= 50:
        status = "warning"
    else:
        status = "critical"

    next_steps: list[str] = []
    for finding in findings:
        if finding["severity"] == "error":
            next_steps.append(f"[{finding['section']}] {finding['message']}" + (f" — {finding['hint']}" if finding["hint"] else ""))
    if not next_steps:
        next_steps = ["No blocking problems found. Re-run after major site, tag or consent changes."]

    return {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "score": score,
        "status": status,
        "checked": checked,
        "findings": findings,
        "next_steps": next_steps,
        "context": extra_context or {},
        "sections": sections,
    }


def render_markdown(report: dict[str, Any]) -> str:
    lines = [
        "# TrackProof — Tracking Audit",
        "",
        f"**Generated:** {report['generated_at']}",
        f"**Score:** {report['score']}/100 ({report['status']})",
        "",
        "## Checks",
        "",
        "| Section | Result |",
        "|---|---|",
    ]
    for name, state in report.get("checked", {}).items():
        lines.append(f"| {name} | {state} |")
    lines += ["", "## Findings", ""]
    findings = report.get("findings") or []
    if not findings:
        lines.append("- No warnings or errors.")
    for item in findings:
        hint = f" — {item['hint']}" if item.get("hint") else ""
        lines.append(f"- **{item['severity']}** `{item['section']}`: {item['message']}{hint}")
    lines += ["", "## Next steps", ""]
    for step in report.get("next_steps", []):
        lines.append(f"- {step}")
    lines += ["", "## Raw sections", "", "```json", json.dumps(report.get("sections", {}), indent=2, ensure_ascii=False, default=str), "```", ""]
    return "\n".join(lines)


def render_html(report: dict[str, Any]) -> str:
    esc = _html.escape
    status = esc(str(report["status"]))
    color = {"healthy": "#0f766e", "warning": "#b45309", "critical": "#b91c1c"}.get(report["status"], "#334155")
    rows = "".join(
        f"<tr><td>{esc(name)}</td><td>{esc(str(state))}</td></tr>"
        for name, state in report.get("checked", {}).items()
    )
    findings = "".join(
        f"<li class='{esc(item['severity'])}'><b>{esc(item['section'])}</b>: {esc(item['message'])}"
        + (f"<br><small>{esc(item['hint'])}</small>" if item.get("hint") else "")
        + "</li>"
        for item in report.get("findings") or []
    ) or "<li>No warnings or errors.</li>"
    steps = "".join(f"<li>{esc(step)}</li>" for step in report.get("next_steps", []))
    raw = esc(json.dumps(report.get("sections", {}), indent=2, ensure_ascii=False, default=str))
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>TrackProof Tracking Audit</title>
<style>
body{{font-family:system-ui,-apple-system,Segoe UI,Roboto,sans-serif;max-width:900px;margin:2rem auto;padding:0 1rem;color:#0f172a;line-height:1.5}}
h1{{margin:0 0 .25rem}} .score{{font-size:2.5rem;font-weight:700;color:{color}}}
.badge{{display:inline-block;padding:.15rem .6rem;border-radius:999px;background:#f1f5f9;font-size:.85rem}}
table{{border-collapse:collapse;width:100%;margin:1rem 0}} td,th{{border-bottom:1px solid #e2e8f0;text-align:left;padding:.4rem .5rem}}
li.error{{color:#b91c1c}} li.warning{{color:#92400e}} pre{{background:#0f172a;color:#e2e8f0;padding:1rem;border-radius:.5rem;overflow:auto;font-size:.8rem}}
.meta{{color:#475569;font-size:.9rem}}
</style></head><body>
<h1>TrackProof — Tracking Audit</h1>
<p class="meta">Generated {esc(str(report['generated_at']))}</p>
<p><span class="score">{report['score']}/100</span> <span class="badge">{status}</span></p>
<h2>Checks</h2><table><tr><th>Section</th><th>Result</th></tr>{rows}</table>
<h2>Findings</h2><ul>{findings}</ul>
<h2>Next steps</h2><ol>{steps}</ol>
<details><summary>Raw sections</summary><pre>{raw}</pre></details>
</body></html>
"""


def write_report(report: dict[str, Any], path: str, fmt: str) -> Path:
    target = Path(path).expanduser()
    target.parent.mkdir(parents=True, exist_ok=True)
    if fmt == "json":
        target.write_text(json.dumps(report, indent=2, ensure_ascii=False, default=str), encoding="utf-8")
    elif fmt == "md":
        target.write_text(render_markdown(report), encoding="utf-8")
    elif fmt == "html":
        target.write_text(render_html(report), encoding="utf-8")
    else:
        raise ValueError(f"unknown report format: {fmt}")
    return target

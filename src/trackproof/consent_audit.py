"""Consent Mode diagnostics for a page, URL or local codebase.

Heuristic static analysis (no browser): finds ``gtag('consent', ...)``
defaults/updates, Consent Mode v2 signals, CMP hints and ``gcs``/``gcd``
markers, then reports concrete gaps with evidence snippets.
"""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any

MAX_SOURCE_CHARS = 2_000_000
_SCAN_EXTENSIONS = {".html", ".htm", ".js", ".mjs", ".cjs", ".ts", ".tsx", ".jsx", ".vue", ".svelte", ".liquid", ".php"}

_CMP_PATTERNS: dict[str, re.Pattern[str]] = {
    "OneTrust": re.compile(r"(?i)onetrust|OptanonConsent"),
    "Cookiebot": re.compile(r"(?i)cookiebot|CookieConsent"),
    "CookieYes": re.compile(r"(?i)cookieyes|cookie-law-info"),
    "Complianz": re.compile(r"(?i)complianz|cmplz"),
    "Osano": re.compile(r"(?i)osano"),
    "Klaro": re.compile(r"(?i)klaro\.config|klaroConfig"),
    "Didomi": re.compile(r"(?i)didomi"),
    "Usercentrics": re.compile(r"(?i)usercentrics"),
    "Quantcast": re.compile(r"(?i)quantcast|__tcfapi"),
}

_CONSENT_CALL = re.compile(
    r"gtag\s*\(\s*['\"]consent['\"]\s*,\s*['\"](default|update)['\"]\s*,\s*\{(?P<body>[^}]*)\}",
    re.IGNORECASE | re.DOTALL,
)
_SIGNAL = re.compile(r"['\"]?(ad_storage|analytics_storage|ad_user_data|ad_personalization|functionality_storage|personalization_storage|security_storage)['\"]?\s*:\s*['\"](granted|denied)['\"]", re.IGNORECASE)
_V2_SIGNALS = ("ad_storage", "analytics_storage", "ad_user_data", "ad_personalization")


def _clip(text: str, limit: int = 160) -> str:
    return text if len(text) <= limit else text[: limit - 3] + "..."


def _parse_consent_calls(text: str) -> tuple[dict[str, str] | None, dict[str, str] | None, list[str]]:
    default: dict[str, str] | None = None
    update: dict[str, str] | None = None
    evidence: list[str] = []
    for match in _CONSENT_CALL.finditer(text):
        kind = match.group(1).lower()
        signals = {m.group(1).lower(): m.group(2).lower() for m in _SIGNAL.finditer(match.group("body"))}
        evidence.append(_clip(match.group(0).replace("\n", " ")))
        if kind == "default" and default is None:
            default = signals
        elif kind == "update" and update is None:
            update = signals
    return default, update, evidence


def _analyse_text(text: str) -> dict[str, Any]:
    default, update, evidence = _parse_consent_calls(text)
    has_gtag = bool(re.search(r"googletagmanager\.com/gtag/js|\bgtag\s*\(", text))
    has_gtm = bool(re.search(r"googletagmanager\.com/gtm\.js|\bGTM-[A-Z0-9]+", text))
    has_gcs = bool(re.search(r"\bgcs\s*[=:]|\bgcd\s*[=:]", text))
    cmps = sorted(name for name, pattern in _CMP_PATTERNS.items() if pattern.search(text))

    findings: list[dict[str, str]] = []
    if not (default or update):
        if has_gtag or has_gtm:
            findings.append({
                "id": "no-consent-code",
                "severity": "warning",
                "title": "Google tags found without gtag consent defaults",
                "detail": "The page loads gtag/GTM but no gtag('consent','default') call appears. Consent Mode v2 needs explicit defaults (denied or granted) before tags load.",
            })
        if not cmps:
            findings.append({
                "id": "no-cmp-detected",
                "severity": "info",
                "title": "No common CMP signature detected",
                "detail": "No known consent platform marker was found in the scanned source. A server-side or tag-managed CMP could still be present.",
            })
        return {
            "mode_guess": "no-consent-code" if (has_gtag or has_gtm) else "no-google-tag",
            "consent_default": default,
            "consent_update": update,
            "has_gtag": has_gtag,
            "has_gtm": has_gtm,
            "has_gcs_gcd": has_gcs,
            "cmp_detected": cmps,
            "findings": findings,
            "evidence": evidence,
        }

    default = default or {}
    missing_v2 = [s for s in _V2_SIGNALS if s not in default]
    if missing_v2:
        findings.append({
            "id": "missing-consent-v2-signals",
            "severity": "error" if "ad_user_data" in missing_v2 or "ad_personalization" in missing_v2 else "warning",
            "title": "Consent Mode v2 signals missing from the default",
            "detail": "Missing: " + ", ".join(missing_v2) + ". Advertisers in the EEA/UK need ad_user_data and ad_personalization.",
        })
    denied = sorted(k for k, v in default.items() if v == "denied")
    granted = sorted(k for k, v in default.items() if v == "granted")
    if any(k in granted for k in ("ad_storage", "analytics_storage", "ad_user_data", "ad_personalization")):
        findings.append({
            "id": "default-grants-storage",
            "severity": "warning",
            "title": "Consent defaults grant storage before the user chooses",
            "detail": "Default-granted signals: " + ", ".join(granted) + ". EEA/UK setups usually start denied and update after consent.",
        })
    if not update:
        findings.append({
            "id": "no-consent-update",
            "severity": "warning",
            "title": "Consent default without an update call in this source",
            "detail": "No gtag('consent','update',...) call was found. If the CMP/tag template calls it elsewhere, confirm there; otherwise consent never changes from the default.",
        })
    if has_gcs:
        findings.append({
            "id": "gcs-gcd-markers",
            "severity": "info",
            "title": "gcs/gcd markers present",
            "detail": "The source references gcs/gcd consent-state markers; verify they are populated for consenting and non-consenting sessions alike.",
        })
    if not cmps:
        findings.append({
            "id": "no-cmp-detected",
            "severity": "info",
            "title": "No common CMP signature detected",
            "detail": "No known consent platform marker was found in the scanned source.",
        })
    if default and update:
        mode = "advanced-like" if denied else "basic-like"
    elif default:
        mode = "default-only"
    else:
        mode = "update-only"
    return {
        "mode_guess": mode,
        "consent_default": default,
        "consent_update": update,
        "has_gtag": has_gtag,
        "has_gtm": has_gtm,
        "has_gcs_gcd": has_gcs,
        "cmp_detected": cmps,
        "findings": findings,
        "evidence": evidence,
    }


def _read_url(url: str) -> str:
    import requests

    if not re.match(r"^https?://", url, re.I):
        raise ValueError("url must start with http:// or https://")
    response = requests.get(url, timeout=20, headers={"User-Agent": "TrackProof-consent-audit/1.0"})
    response.raise_for_status()
    return response.text[:MAX_SOURCE_CHARS]


def _read_path(path: str) -> str:
    root = Path(path).expanduser()
    if not root.exists():
        raise ValueError(f"path not found: {path}")
    if root.is_file():
        return root.read_text(encoding="utf-8", errors="ignore")[:MAX_SOURCE_CHARS]
    parts: list[str] = []
    total = 0
    for file in sorted(root.rglob("*")):
        if not file.is_file() or file.suffix.lower() not in _SCAN_EXTENSIONS:
            continue
        if any(part in {".git", "node_modules", ".next", "dist", "build", "vendor", ".venv"} for part in file.parts):
            continue
        text = file.read_text(encoding="utf-8", errors="ignore")
        parts.append(f"\n<!-- {file.relative_to(root)} -->\n{text}")
        total += len(text)
        if total >= MAX_SOURCE_CHARS:
            parts.append("\n<!-- scan truncated -->")
            break
    return "".join(parts)[:MAX_SOURCE_CHARS]


def consent_mode_check(html: str = "", url: str = "", code_path: str = "") -> dict[str, Any]:
    """Inspect a page, URL or code folder for Consent Mode v2 setup gaps."""
    sources = [name for name, value in (("html", html), ("url", url), ("code_path", code_path)) if value]
    if len(sources) != 1:
        return {"error": "Provide exactly one of html, url or code_path."}
    try:
        if html:
            text = html[:MAX_SOURCE_CHARS]
        elif url:
            text = _read_url(url)
        else:
            text = _read_path(code_path)
    except Exception as exc:  # noqa: BLE001
        return {"error": f"Could not read the source: {exc}"}
    result = _analyse_text(text)
    errors = sum(1 for f in result["findings"] if f["severity"] == "error")
    warnings = sum(1 for f in result["findings"] if f["severity"] == "warning")
    result.update({
        "source": "html" if html else "url" if url else "code_path",
        "status": "error" if errors else ("warning" if warnings else "ok"),
        "errors": errors,
        "warnings": warnings,
    })
    return result

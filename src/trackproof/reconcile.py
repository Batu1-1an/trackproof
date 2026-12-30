"""Reconcile platform-reported conversions/revenue against an order export CSV.

Works with exports from Shopify, WooCommerce or any order system that has a
date and total column, compared with a daily conversions/revenue CSV from
Google Ads, GA4 or another platform. No API access needed.
"""

from __future__ import annotations

import csv
import io
from datetime import datetime
from pathlib import Path
from typing import Any

_DATE_HINTS = ("date", "day", "created at", "order date", "date created", "time", "timestamp")
_TOTAL_HINTS = ("total", "order total", "revenue", "conversion value", "value", "sales", "amount")
_CONV_HINTS = ("conversions", "orders", "transactions", "purchases")
_STATUS_HINTS = ("status", "financial status", "fulfillment status", "state")


def _read_csv(path: str = "", text: str = "") -> list[dict[str, str]]:
    if text:
        raw = text
    else:
        file = Path(path).expanduser()
        if not file.exists():
            raise ValueError(f"CSV not found: {path}")
        raw = file.read_text(encoding="utf-8-sig", errors="ignore")
    sample = raw[:4096]
    try:
        dialect = csv.Sniffer().sniff(sample, delimiters=",;\t|")
    except csv.Error:
        dialect = csv.excel
    return list(csv.DictReader(io.StringIO(raw), dialect=dialect))


def _find_column(fields: list[str], hints: tuple[str, ...], explicit: str = "") -> str | None:
    if explicit:
        for field in fields:
            if field.strip().lower() == explicit.strip().lower():
                return field
        return None
    lowered = {f.strip().lower(): f for f in fields}
    for hint in hints:
        if hint in lowered:
            return lowered[hint]
    for hint in hints:
        for low, original in lowered.items():
            if hint in low:
                return original
    return None


def _parse_date(value: str) -> str | None:
    text = str(value or "").strip()
    if not text:
        return None
    text = text.replace("Z", "+00:00")
    for candidate in (text[:10], text):
        for fmt in ("%Y-%m-%d", "%d/%m/%Y", "%m/%d/%Y", "%Y/%m/%d", "%d.%m.%Y", "%Y%m%d"):
            try:
                return datetime.strptime(candidate, fmt).date().isoformat()
            except ValueError:
                continue
    try:
        return datetime.fromisoformat(text).date().isoformat()
    except ValueError:
        return None


def _number(value: str) -> float:
    text = str(value or "").strip().replace(" ", "").replace(",", "")
    text = "".join(ch for ch in text if ch.isdigit() or ch in ".-")
    if not text or text in ("-", ".", "-."):
        return 0.0
    try:
        return float(text)
    except ValueError:
        return 0.0


def reconcile_conversions(
    orders_csv: str = "",
    platform_csv: str = "",
    *,
    orders_text: str = "",
    platform_text: str = "",
    order_date_column: str = "",
    order_total_column: str = "",
    order_status_column: str = "",
    platform_date_column: str = "",
    platform_conversions_column: str = "",
    platform_value_column: str = "",
    exclude_statuses: str = "cancelled,refunded,voided,failed,trash",
) -> dict[str, Any]:
    """Compare order-export totals per day with platform-reported conversions/revenue.

    Column names are auto-detected from common Shopify/WooCommerce/Ads/GA4
    headings; override them with the *_column arguments when needed. Rows
    whose status matches exclude_statuses are ignored. Days present in only
    one file still appear in the daily table with zero on the other side.
    """
    try:
        orders = _read_csv(orders_csv, orders_text)
        platform = _read_csv(platform_csv, platform_text)
    except Exception as exc:  # noqa: BLE001
        return {"error": str(exc)}
    if not orders or not platform:
        return {"error": "Both CSVs must contain at least one data row."}

    o_date = _find_column(list(orders[0].keys()), _DATE_HINTS, order_date_column)
    o_total = _find_column(list(orders[0].keys()), _TOTAL_HINTS, order_total_column)
    o_status = _find_column(list(orders[0].keys()), _STATUS_HINTS, order_status_column)
    p_date = _find_column(list(platform[0].keys()), _DATE_HINTS, platform_date_column)
    p_conv = _find_column(list(platform[0].keys()), _CONV_HINTS, platform_conversions_column)
    p_value = _find_column(list(platform[0].keys()), ("value", "revenue", "conversion value", "sales"), platform_value_column) if not platform_value_column else _find_column(list(platform[0].keys()), (), platform_value_column)
    if not o_date or not o_total:
        return {"error": f"Could not find date/total columns in orders CSV (columns: {list(orders[0].keys())})."}
    if not p_date:
        return {"error": f"Could not find a date column in platform CSV (columns: {list(platform[0].keys())})."}

    excluded = {s.strip().lower() for s in exclude_statuses.split(",") if s.strip()}
    daily: dict[str, dict[str, float]] = {}

    def bucket(day: str) -> dict[str, float]:
        return daily.setdefault(day, {"orders": 0.0, "order_value": 0.0, "platform_conversions": 0.0, "platform_value": 0.0})

    skipped_rows = 0
    for row in orders:
        if o_status and excluded and str(row.get(o_status, "")).strip().lower() in excluded:
            skipped_rows += 1
            continue
        day = _parse_date(row.get(o_date, ""))
        if not day:
            skipped_rows += 1
            continue
        b = bucket(day)
        b["orders"] += 1
        b["order_value"] += _number(row.get(o_total, ""))
    for row in platform:
        day = _parse_date(row.get(p_date, ""))
        if not day:
            continue
        b = bucket(day)
        if p_conv:
            b["platform_conversions"] += _number(row.get(p_conv, ""))
        if p_value:
            b["platform_value"] += _number(row.get(p_value, ""))

    rows: list[dict[str, Any]] = []
    total_orders = total_order_value = total_platform_conv = total_platform_value = 0.0
    for day in sorted(daily):
        b = daily[day]
        conv_gap = b["platform_conversions"] - b["orders"]
        value_gap = b["platform_value"] - b["order_value"]
        rows.append({
            "date": day,
            "orders": int(b["orders"]),
            "order_value": round(b["order_value"], 2),
            "platform_conversions": round(b["platform_conversions"], 2),
            "platform_value": round(b["platform_value"], 2),
            "conversion_gap": round(conv_gap, 2),
            "value_gap": round(value_gap, 2),
            "value_gap_pct": round((value_gap / b["order_value"] * 100), 1) if b["order_value"] else None,
        })
        total_orders += b["orders"]
        total_order_value += b["order_value"]
        total_platform_conv += b["platform_conversions"]
        total_platform_value += b["platform_value"]

    value_gap_total = total_platform_value - total_order_value
    insights: list[str] = []
    if p_value and total_order_value:
        pct = value_gap_total / total_order_value * 100
        if abs(pct) >= 20:
            insights.append(
                f"Platform revenue differs from order export by {pct:+.1f}% "
                f"({total_platform_value:.2f} vs {total_order_value:.2f})."
            )
    if p_conv and total_orders:
        conv_pct = (total_platform_conv - total_orders) / total_orders * 100
        if abs(conv_pct) >= 20:
            insights.append(
                f"Platform conversions differ from order count by {conv_pct:+.1f}% "
                f"({total_platform_conv:.0f} vs {int(total_orders)})."
            )
    if skipped_rows:
        insights.append(f"{skipped_rows} order rows were skipped (missing date or excluded status).")
    if not insights:
        insights.append("Platform totals are within 20% of the order export for this period.")

    return {
        "status": "warning" if any("differ" in i for i in insights) else "ok",
        "totals": {
            "orders": int(total_orders),
            "order_value": round(total_order_value, 2),
            "platform_conversions": round(total_platform_conv, 2),
            "platform_value": round(total_platform_value, 2),
            "conversion_gap": round(total_platform_conv - total_orders, 2),
            "value_gap": round(value_gap_total, 2),
            "value_gap_pct": round(value_gap_total / total_order_value * 100, 1) if total_order_value else None,
        },
        "columns": {
            "orders": {"date": o_date, "total": o_total, "status": o_status},
            "platform": {"date": p_date, "conversions": p_conv, "value": p_value},
        },
        "daily": rows,
        "skipped_rows": skipped_rows,
        "insights": insights,
    }

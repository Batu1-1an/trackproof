"""Order export vs platform CSV reconciliation."""

from __future__ import annotations

from trackproof.reconcile import reconcile_conversions

ORDERS = """Order date,Status,Total
2026-12-01,paid,100.00
2026-12-01,paid,50.00
2026-12-02,paid,200.00
2026-12-02,cancelled,999.00
2026-12-03,refunded,75.00
"""

PLATFORM = """Date,Conversions,Conversion value
2026-12-01,2,150.00
2026-12-02,3,450.00
"""


def test_auto_detects_columns_and_filters_statuses():
    result = reconcile_conversions(orders_text=ORDERS, platform_text=PLATFORM)
    assert result["status"] == "warning"
    totals = result["totals"]
    assert totals["orders"] == 3
    assert totals["order_value"] == 350.0
    assert totals["platform_value"] == 600.0
    assert totals["value_gap_pct"] == round(250 / 350 * 100, 1)
    assert len(result["daily"]) == 2
    assert result["skipped_rows"] == 2
    assert any("differ" in i for i in result["insights"])


def test_healthy_when_totals_match():
    orders = "Date,Total\n2026-12-01,100\n2026-12-02,200\n"
    platform = "Date,Conversions,Value\n2026-12-01,1,100\n2026-12-02,1,200\n"
    result = reconcile_conversions(orders_text=orders, platform_text=platform)
    assert result["status"] == "ok"
    assert result["totals"]["value_gap"] == 0


def test_errors_are_reported():
    assert "error" in reconcile_conversions(orders_text="", platform_text="")
    assert "error" in reconcile_conversions(orders_text="A,B\n1,2\n", platform_text="Date,Value\n2026-12-01,5\n")

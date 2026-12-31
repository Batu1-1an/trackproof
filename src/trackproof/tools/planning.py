"""Planning Tools — extracted from server.py."""

def current_config():
    from trackproof import server

    return server.current_config()


from trackproof.tools.common import (
    _READONLY,
    _StrList,
    _DictList,
    PendingTools,
)

_pending = PendingTools()
_tool = _pending.tool
_safe = _pending.safe

@_tool(title="Budget forecast", annotations=_READONLY, tags={"ads"})
@_safe
def estimate_budget(
    keywords: _DictList,
    daily_budget: float = 0,
    geo_target_id: str = "2276",
    language_id: str = "1000",
    forecast_days: int = 30,
    customer_id: str = "",
) -> dict:
    """Forecast clicks, cost, and conversions for a set of keywords.

    Uses Google Ads Keyword Planner to estimate campaign performance without
    creating anything. Essential for budget planning before launching campaigns.
    Per-keyword max_cpc values are collapsed to a campaign-level manual CPC
    cap (the highest one) — the Ads API forecast takes no per-keyword bids.
    Returns estimated clicks, cost, avg CPC, conversions and avg CPA for the
    forecast period, daily estimates, and insights.

    Args:
        keywords: List of {"text": "keyword", "match_type": "EXACT|PHRASE|BROAD",
            "max_cpc": 1.50}. match_type defaults to BROAD; max_cpc is optional
            (defaults to 1.00 in account currency, not micros). At least one
            keyword is required.
        daily_budget: Daily budget in account currency. If provided, insights
            will show what % of traffic the budget captures. 0 = no budget
            comparison.
        geo_target_id: Geo target constant ID (2276=Germany, 2840=USA, 2826=UK,
            2250=France). Defaults to 2276.
        language_id: Language constant ID (1000=English, 1001=German,
            1002=French, 1003=Spanish). Defaults to 1000.
        forecast_days: Forecast horizon in days, starting tomorrow (default 30).
        customer_id: Google Ads customer ID (digits, dashes allowed). Defaults
            to the configured account.
    """
    from trackproof.ads.forecast import estimate_budget as _impl

    return _impl(
        current_config(),
        keywords=keywords,
        daily_budget=daily_budget,
        geo_target_id=geo_target_id,
        language_id=language_id,
        forecast_days=forecast_days,
        customer_id=customer_id or current_config().ads.customer_id,
    )


@_tool(title="Keyword ideas", annotations=_READONLY, tags={"ads"})
@_safe
def discover_keywords(
    seed_keywords: _StrList = [],  # noqa: B006
    url: str = "",
    geo_target_id: str = "2276",
    language_id: str = "1000",
    page_size: int = 50,
    customer_id: str = "",
    include_monthly_volumes: bool = False,
) -> dict:
    """Discover new keyword ideas using Google Ads Keyword Planner.

    Mirrors the "Discover new keywords" UI in Keyword Planner: start with
    keywords (seed_keywords), start with a website (url), or both together
    for more targeted ideas. At least one of seed_keywords or url is required.

    Returns keyword ideas sorted by avg monthly search volume, with
    competition level (LOW/MEDIUM/HIGH) and top-of-page bid range, plus the
    seeds used and insights.

    Args:
        seed_keywords: Seed terms, e.g. ["running shoes", "trail running"].
        url: A landing page or site URL to extract ideas from, e.g.
            "https://example.com/products".
        geo_target_id: Geo target constant ID (2276=Germany, 2840=USA, 2826=UK).
            Defaults to 2276.
        language_id: Language constant ID (1000=English, 1001=German,
            1002=French). Defaults to 1000.
        page_size: Max keyword ideas to return (default 50, clamped to 1-1000).
        customer_id: Google Ads customer ID (digits, dashes allowed). Defaults
            to the configured account.
        include_monthly_volumes: true adds per-month search history (last 24
            months, top-20 ideas) plus a seasonality insight — relevant to
            questions about demand trends, seasonality, or "when should I ramp
            budget".
    """
    from trackproof.ads.forecast import discover_keywords as _impl

    return _impl(
        current_config(),
        seed_keywords=seed_keywords,
        url=url,
        geo_target_id=geo_target_id,
        language_id=language_id,
        page_size=page_size,
        customer_id=customer_id or current_config().ads.customer_id,
        include_monthly_volumes=include_monthly_volumes,
    )


def register(register_tool, safe):
    return _pending.register(register_tool, safe)

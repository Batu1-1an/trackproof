"""Google Ads Read Tools — extracted from server.py."""

def current_config():
    from trackproof import server

    return server.current_config()


from trackproof.tools.common import (
    _READONLY,
    _WRITE,
    _StrList,
    _StrListOpt,
    PendingTools,
)

_pending = PendingTools()
_tool = _pending.tool
_safe = _pending.safe

_ADS_REPORT_SCHEMA = {
    "type": "object",
    "properties": {
        "campaigns": {"type": "array", "items": {"type": "object"}},
        "ads": {"type": "array", "items": {"type": "object"}},
        "keywords": {"type": "array", "items": {"type": "object"}},
        "search_terms": {"type": "array", "items": {"type": "object"}},
        "total_campaigns": {"type": "integer"},
        "total_ads": {"type": "integer"},
        "total_keywords": {"type": "integer"},
        "total_search_terms": {"type": "integer"},
        "compact": {"type": "boolean"},
        "totals": {"type": "object"},
        "insights": {"type": "array", "items": {"type": "string"}},
        "note": {"type": "string"},
        "error": {"type": "string"},
        "hint": {"type": "string"},
    },
}

@_tool(title="PageSpeed analysis", annotations=_READONLY, tags={"web"})
@_safe
def analyze_page_speed(url: str, strategy: str = "mobile") -> dict:
    """Run PageSpeed Insights for a landing page — Lighthouse + real-user data.

    Returns the performance score (0-100), lab Core Web Vitals (LCP, CLS,
    TBT, FCP), CrUX field data from real Chrome users where available
    (p75 LCP/INP/CLS/FCP/TTFB + FAST/AVERAGE/SLOW ratings), and the top
    improvement opportunities with estimated savings. When the page itself
    has too little traffic for field data, the origin-wide field data is
    returned instead, marked field.scope="origin".

    Typical input is an ad final_url: slow landing pages depress Quality
    Score and waste paid clicks. Takes 10-30s; that is normal for a
    Lighthouse run.

    Args:
        url: Full URL of the page to analyze, e.g. an ad's final_url
            ("https://example.com/landing").
        strategy: "mobile" (default — most paid traffic) or "desktop".
    """
    from trackproof.pagespeed import analyze_page_speed as _impl

    return _impl(current_config(), url=url, strategy=strategy)


@_tool(
    title="List Merchant Center accounts",
    annotations=_READONLY,
    tags={"merchant"},
)
@_safe
def list_merchant_accounts() -> dict:
    """List Google Merchant Center accounts the connected user can access.

    Returns each account's numeric ID, name and whether it is a test
    account. Provides the account_id used by get_merchant_feed_health;
    not needed when merchant.account_id is set in the config.
    """
    from trackproof.merchant.read import list_merchant_accounts as _impl

    return _impl(current_config())


@_tool(title="Merchant Center feed health", annotations=_READONLY, tags={"merchant"})
@_safe
def get_merchant_feed_health(account_id: str = "") -> dict:
    """Merchant Center feed health — disapproved products + account issues.

    Disapproved feed items silently starve Shopping and Performance Max
    campaigns; this reports approved/pending/disapproved/expiring counts
    per reporting context and country, each context marked paid (Shopping,
    display, video ads, ...) or free (free listings), the top item issues
    by affected products (with documentation links), and account-level
    issues — CRITICAL ones stop offers serving entirely. A product counts
    once per reporting context, so contexts are never added together.
    Product-status data lags reality by ~30 minutes.

    Args:
        account_id: Numeric Merchant Center ID from list_merchant_accounts.
            Defaults to merchant.account_id in the config.
    """
    from trackproof.merchant.read import get_merchant_feed_health as _impl

    return _impl(current_config(), account_id=account_id)


@_tool(title="Merchant Center product issues", annotations=_READONLY, tags={"merchant"})
@_safe
def get_merchant_product_issues(
    account_id: str = "",
    status: str = "disapproved",
    issue_code: str = "",
    limit: int = 50,
) -> dict:
    """The products behind the feed-health counts, each with its issues.

    Lists products by status with offer id, title, brand, click potential
    and every item issue: its code, the attribute it concerns, severity per
    reporting context with the affected countries, and whether the
    merchant has to act or Google is still processing. Products with high
    click potential come first, because fixing them recovers the most
    traffic. issues_by_code counts the products per issue. Data lags feed
    changes by about 30 minutes.

    Args:
        account_id: Numeric Merchant Center ID from list_merchant_accounts.
            Defaults to merchant.account_id in the config.
        status: "disapproved" (default, not serving), "limited" (serving
            with restrictions), "pending" (still in review) or "any"
            (every product with at least one issue).
        issue_code: Only products with this issue code (from
            issues_by_code or get_merchant_feed_health).
        limit: Maximum number of products to return (1-200, default 50).
    """
    from trackproof.merchant.read import get_merchant_product_issues as _impl

    return _impl(current_config(), account_id=account_id, status=status, issue_code=issue_code, limit=limit)


@_tool(title="List Google Ads accounts", annotations=_READONLY, tags={"ads"})
@_safe
def list_accounts(limit: int = 200) -> dict:
    """List accessible Google Ads accounts.

    Returns account names, IDs, status, and whether each is a manager account.
    When more accounts exist than `limit`, the response has
    'truncated: true'; a much higher limit (e.g. list_accounts(limit=1000))
    returns the full list. Workflows that target a specific account need no
    enumeration at all: get_campaign_performance, run_gaql, etc. take
    customer_id directly.

    Args:
        limit: Maximum number of accounts listed under the manager (MCC)
            account. The default cap of 200 covers the vast majority of agency
            MCCs in one call.
    """
    from trackproof.ads.read import list_accounts as _impl

    return _impl(current_config(), limit=limit)


@_tool(title="Campaign performance", annotations=_READONLY, tags={"ads"}, output_schema=_ADS_REPORT_SCHEMA)
@_safe
def get_campaign_performance(
    customer_id: str = "",
    date_range_start: str = "",
    date_range_end: str = "",
    compact: bool = False,
) -> dict:
    """Get campaign-level performance metrics for a date range.

    Returns campaign name, status, type, impressions, clicks, cost,
    conversions, CPA, ROAS, CTR for each campaign, plus Search impression
    share and the share lost to budget and to ad rank (fractions with
    matching *_pct percentages; null for campaigns that do not serve on
    Search or had no impressions). Insights flag converting campaigns that
    lose a significant share of impressions to budget.

    Args:
        customer_id: Google Ads customer ID, digits with or without dashes
            (e.g. "123-456-7890"). Defaults to the configured ads.customer_id.
        date_range_start: Start date as "YYYY-MM-DD". Both dates must be set
            to apply a range; if either is empty, the last 30 days are used.
        date_range_end: End date as "YYYY-MM-DD" (inclusive).
        compact: When true (for audits/overviews on large accounts), returns
            account totals, status/type breakdowns, the top-10 spenders,
            zero-conversion offenders and budget-limited converters instead
            of every row (~90% smaller).
    """
    from trackproof.ads.read import get_campaign_performance as _impl

    return _impl(
        current_config(),
        customer_id=customer_id or current_config().ads.customer_id,
        date_range_start=date_range_start,
        date_range_end=date_range_end,
        compact=compact,
    )


@_tool(title="Ad performance", annotations=_READONLY, tags={"ads"}, output_schema=_ADS_REPORT_SCHEMA)
@_safe
def get_ad_performance(
    customer_id: str = "",
    date_range_start: str = "",
    date_range_end: str = "",
    compact: bool = False,
) -> dict:
    """Get ad-level performance data including headlines, descriptions, and metrics.

    Returns ad type, headlines, descriptions, final URL, impressions,
    clicks, CTR, conversions, cost for each ad, plus its policy approval
    status, review status and policy topic names. Disapproved and
    limited-by-policy ads are listed under policy_issues with their spend.

    Args:
        customer_id: Google Ads customer ID, digits with or without dashes
            (e.g. "123-456-7890"). Defaults to the configured ads.customer_id.
        date_range_start: Start date as "YYYY-MM-DD". Both dates must be set
            to apply a range; if either is empty, the last 30 days are used.
        date_range_end: End date as "YYYY-MM-DD" (inclusive).
        compact: When true (for audits/overviews), returns totals, the top-10
            ads with headline/description COUNTS instead of full asset lists,
            plus incomplete-RSA, single-ad ad-group and policy findings with
            approval-status counts (~90% smaller).
    """
    from trackproof.ads.read import get_ad_performance as _impl

    return _impl(
        current_config(),
        customer_id=customer_id or current_config().ads.customer_id,
        date_range_start=date_range_start,
        date_range_end=date_range_end,
        compact=compact,
    )


@_tool(title="Keyword performance", annotations=_READONLY, tags={"ads"}, output_schema=_ADS_REPORT_SCHEMA)
@_safe
def get_keyword_performance(
    customer_id: str = "",
    date_range_start: str = "",
    date_range_end: str = "",
    compact: bool = False,
) -> dict:
    """Get keyword metrics including quality scores and competitive data.

    Returns keyword text, match type, quality score, impressions,
    clicks, CTR, CPC, conversions for each keyword, and the final URL of
    keywords that have a landing page of their own.

    Args:
        customer_id: Google Ads customer ID, digits with or without dashes
            (e.g. "123-456-7890"). Defaults to the configured ads.customer_id.
        date_range_start: Start date as "YYYY-MM-DD". Both dates must be set
            to apply a range; if either is empty, the last 30 days are used.
        date_range_end: End date as "YYYY-MM-DD" (inclusive).
        compact: When true (for audits/overviews), returns totals, match-type
            distribution, the top-10 spenders, low-quality-score keywords, and
            zero-conversion spenders instead of every row (~90% smaller).
    """
    from trackproof.ads.read import get_keyword_performance as _impl

    return _impl(
        current_config(),
        customer_id=customer_id or current_config().ads.customer_id,
        date_range_start=date_range_start,
        date_range_end=date_range_end,
        compact=compact,
    )


@_tool(title="Search terms report", annotations=_READONLY, tags={"ads"}, output_schema=_ADS_REPORT_SCHEMA)
@_safe
def get_search_terms(
    customer_id: str = "",
    date_range_start: str = "",
    date_range_end: str = "",
    compact: bool = False,
) -> dict:
    """Get search terms report — what users actually typed before clicking your ads.

    Critical for finding negative keyword opportunities and understanding user
    intent. Returns search term, campaign, ad group, impressions, clicks,
    conversions.

    Args:
        customer_id: Google Ads customer ID, digits with or without dashes
            (e.g. "123-456-7890"). Defaults to the configured ads.customer_id.
        date_range_start: Start date as "YYYY-MM-DD". Both dates must be set
            to apply a range; if either is empty, the last 30 days are used.
        date_range_end: End date as "YYYY-MM-DD" (inclusive).
        compact: When true (for audits/overviews), returns totals, the top-10
            terms by clicks, ready-made negative-keyword waste candidates
            (5+ clicks, zero conversions), and top converters (~90% smaller).
    """
    from trackproof.ads.read import get_search_terms as _impl

    return _impl(
        current_config(),
        customer_id=customer_id or current_config().ads.customer_id,
        date_range_start=date_range_start,
        date_range_end=date_range_end,
        compact=compact,
    )


@_tool(title="List negative keywords", annotations=_READONLY, tags={"ads"})
@_safe
def get_negative_keywords(
    customer_id: str = "",
    campaign_id: str = "",
) -> dict:
    """List existing negative keywords for a campaign or all campaigns.

    Shows the existing negatives, which reveals duplicates before new
    negative keywords are added. Returns each negative's campaign, keyword
    text, match type, and a resource_id ("campaignId~criterionId") as taken
    by remove_entity, plus the total count.

    Args:
        customer_id: Google Ads customer ID, digits with or without dashes
            (e.g. "123-456-7890"). Defaults to the configured ads.customer_id.
        campaign_id: Numeric campaign ID to filter by. If empty, returns
            negatives across all campaigns.
    """
    from trackproof.ads.read import get_negative_keywords as _impl

    return _impl(
        current_config(),
        customer_id=customer_id or current_config().ads.customer_id,
        campaign_id=campaign_id,
    )


@_tool(
    title="List shared negative keyword lists",
    annotations=_READONLY,
    tags={"ads"},
)
@_safe
def get_negative_keyword_lists(
    customer_id: str = "",
) -> dict:
    """List all shared negative keyword lists (SharedSets) in the account.

    Returns each list's ID, name, status, and keyword count. Useful before
    propose_negative_keyword_list: a suitable list may already exist and
    just need attaching to a campaign.

    Args:
        customer_id: Google Ads customer ID, digits with or without dashes
            (e.g. "123-456-7890"). Defaults to the configured ads.customer_id.
    """
    from trackproof.ads.read import get_negative_keyword_lists as _impl

    return _impl(current_config(), customer_id=customer_id or current_config().ads.customer_id)


@_tool(
    title="Keywords in a negative keyword list",
    annotations=_READONLY,
    tags={"ads"},
)
@_safe
def get_negative_keyword_list_keywords(
    shared_set_id: str,
    customer_id: str = "",
) -> dict:
    """List the keywords inside a shared negative keyword list.

    Returns each negative keyword's text, match type, and a resource_id
    ("sharedSetId~criterionId"), with the total keyword count.

    Args:
        shared_set_id: Numeric ID from get_negative_keyword_lists (shared_set.id).
        customer_id: Google Ads customer ID, digits with or without dashes
            (e.g. "123-456-7890"). Defaults to the configured ads.customer_id.
    """
    from trackproof.ads.read import get_negative_keyword_list_keywords as _impl

    return _impl(
        current_config(),
        customer_id=customer_id or current_config().ads.customer_id,
        shared_set_id=shared_set_id,
    )


@_tool(
    title="Campaigns using a negative keyword list",
    annotations=_READONLY,
    tags={"ads"},
)
@_safe
def get_negative_keyword_list_campaigns(
    shared_set_id: str = "",
    customer_id: str = "",
) -> dict:
    """List which campaigns a shared negative keyword list is attached to.

    Returns each list-to-campaign attachment with the list and campaign IDs
    and names.

    Args:
        shared_set_id: Numeric ID from get_negative_keyword_lists. When
            omitted, returns all list-to-campaign attachments across the account.
        customer_id: Google Ads customer ID, digits with or without dashes
            (e.g. "123-456-7890"). Defaults to the configured ads.customer_id.
    """
    from trackproof.ads.read import get_negative_keyword_list_campaigns as _impl

    return _impl(
        current_config(),
        customer_id=customer_id or current_config().ads.customer_id,
        shared_set_id=shared_set_id,
    )


# ---------------------------------------------------------------------------
# Google Ads — Recommendations, Performance Max & Audience Tools
# ---------------------------------------------------------------------------


@_tool(title="Google Ads recommendations", annotations=_READONLY, tags={"ads"})
@_safe
def get_recommendations(
    customer_id: str = "",
    recommendation_types: _StrListOpt = None,
    campaign_id: str = "",
) -> dict:
    """Retrieve Google's auto-generated recommendations with estimated impact.

    Returns each recommendation's ID, type, associated campaign/ad group,
    current (base) and projected (potential) metrics, and the estimated
    improvement. Includes insights that flag budget-increase recommendations
    (their projected gain comes from spending more) and highlight high-impact
    suggestions. The `recommendation.id` is what draft_dismiss_recommendations
    takes.

    Args:
        customer_id: Google Ads customer ID, digits with or without dashes
            (e.g. "123-456-7890"). Defaults to the configured ads.customer_id.
        recommendation_types: Optional filter of Google Ads RecommendationType
            names, e.g. ["KEYWORD", "TARGET_CPA_OPT_IN",
            "MAXIMIZE_CONVERSIONS_OPT_IN", "RESPONSIVE_SEARCH_AD"].
            Empty = all types.
        campaign_id: Optional numeric campaign ID to scope to a single campaign.
    """
    from trackproof.ads.read import get_recommendations as _impl

    return _impl(
        current_config(),
        customer_id=customer_id or current_config().ads.customer_id,
        recommendation_types=recommendation_types,
        campaign_id=campaign_id,
    )


@_tool(title="Draft dismissing recommendations", annotations=_WRITE, tags={"ads"})
@_safe
def draft_dismiss_recommendations(
    recommendation_ids: _StrList,
    customer_id: str = "",
) -> dict:
    """Dismiss Google Ads recommendations — returns a PREVIEW.

    Turns down recommendations you will not take (e.g. "add broad match" on a
    deliberately narrow account) so they stop reappearing in
    get_recommendations. Nothing in the account changes, and Google can show a
    dismissed recommendation again later, so a single confirmation is enough.

    Each ID must be an active recommendation: unknown or already dismissed
    IDs are refused by name. The preview lists each one's type, campaign and
    estimated improvement, so the user sees what they are turning down.

    DismissRecommendation has no validate-only mode: the dry run re-reads the
    account and checks every recommendation is still active instead of
    sending the call to Google. The returned plan_id is applied with
    confirm_and_apply.

    Args:
        recommendation_ids: `recommendation.id` values from
            get_recommendations, or full resource names
            (customers/{customer_id}/recommendations/{id}). Duplicates are
            collapsed.
        customer_id: Ads account ID. Defaults to the configured account.
    """
    from trackproof.ads.recommendations import draft_dismiss_recommendations as _impl

    return _impl(
        current_config(),
        customer_id=customer_id or current_config().ads.customer_id,
        recommendation_ids=recommendation_ids,
    )


@_tool(title="Auto-apply recommendation subscriptions", annotations=_READONLY, tags={"ads"})
@_safe
def get_recommendation_subscriptions(customer_id: str = "") -> dict:
    """List the recommendation types Google applies automatically (auto-apply).

    A subscription makes Google apply every new recommendation of its type
    without asking, so changes reach the account with no preview. Returns each
    subscription's type, status (ENABLED or PAUSED), create_date_time and
    modify_date_time. A type that is not listed is not auto-applied.
    insights[] names every ENABLED type and flags one modified in the last 30
    days, so a recurring audit can catch auto-apply being switched on.

    Args:
        customer_id: Google Ads customer ID, digits with or without dashes
            (e.g. "123-456-7890"). Defaults to the configured ads.customer_id.
    """
    from trackproof.ads.recommendation_subscriptions import (
        get_recommendation_subscriptions as _impl,
    )

    return _impl(
        current_config(),
        customer_id=customer_id or current_config().ads.customer_id,
    )


@_tool(title="Draft pausing auto-apply recommendations", annotations=_WRITE, tags={"ads"})
@_safe
def draft_recommendation_subscriptions(
    recommendation_types: _StrList,
    customer_id: str = "",
) -> dict:
    """Pause auto-apply for recommendation types — returns a PREVIEW.

    Pausing is the only change this tool can make: it sets each type's
    subscription to PAUSED, so Google stops applying those recommendations on
    its own. Their recommendations still appear in get_recommendations.
    Re-enabling auto-apply is deliberately not supported; it lets Google change
    the account without a preview, so it stays a decision for the Google Ads
    UI. Pausing reduces automation, so a single confirmation is enough.

    Each type must have an ENABLED subscription (see
    get_recommendation_subscriptions); a type with none, or one already
    paused, is refused by name. The dry run sends the request to Google with
    validate_only. The returned plan_id is applied with confirm_and_apply.

    Args:
        recommendation_types: RecommendationType names with an ENABLED
            subscription, e.g. ["KEYWORD", "USE_BROAD_MATCH_KEYWORD"].
            Duplicates are collapsed.
        customer_id: Ads account ID. Defaults to the configured account.
    """
    from trackproof.ads.recommendation_subscriptions import (
        draft_recommendation_subscriptions as _impl,
    )

    return _impl(
        current_config(),
        customer_id=customer_id or current_config().ads.customer_id,
        recommendation_types=recommendation_types,
    )


@_tool(title="Performance Max performance", annotations=_READONLY, tags={"ads"})
@_safe
def get_pmax_performance(
    customer_id: str = "",
    date_range_start: str = "",
    date_range_end: str = "",
) -> dict:
    """Get Performance Max campaign and asset group performance.

    Returns two result sets. campaigns: PMax campaign metrics broken down by
    ad_network_type (SEARCH, CONTENT, YOUTUBE_SEARCH, YOUTUBE_WATCH, MIXED).
    MIXED is a catch-all that Google uses for most PMax traffic — full channel
    splits are not available via the API. asset_groups: per-asset-group
    metrics including ad_strength (EXCELLENT, GOOD, AVERAGE, POOR).

    Includes insights flagging weak ad strength, zero-conversion asset groups,
    and network type distribution.

    Args:
        customer_id: Google Ads customer ID, digits with or without dashes
            (e.g. "123-456-7890"). Defaults to the configured ads.customer_id.
        date_range_start: Start date as "YYYY-MM-DD". Both dates must be set
            to apply a range; if either is empty, the last 30 days are used.
        date_range_end: End date as "YYYY-MM-DD" (inclusive).
    """
    from trackproof.ads.pmax import get_pmax_performance as _impl

    return _impl(
        current_config(),
        customer_id=customer_id or current_config().ads.customer_id,
        date_range_start=date_range_start,
        date_range_end=date_range_end,
    )


@_tool(
    title="Performance Max assets",
    annotations=_READONLY,
    tags={"ads"},
)
@_safe
def get_pmax_assets(
    customer_id: str = "",
    campaign_id: str = "",
) -> dict:
    """List the assets of Performance Max campaigns with type, status and content.

    Returns each asset's field_type (HEADLINE, DESCRIPTION, MARKETING_IMAGE,
    YOUTUBE_VIDEO, etc.), primary_status (ELIGIBLE, NOT_ELIGIBLE, PAUSED,
    PENDING), and content (text or image URL), plus by_status and
    by_field_type summaries.

    Per-asset performance labels (BEST/GOOD/LOW) are not available for
    PMax assets in the Google Ads API. get_detailed_asset_performance reports
    which asset combinations Google selects most — the closest proxy for
    individual asset quality.

    Args:
        customer_id: Google Ads customer ID, digits with or without dashes
            (e.g. "123-456-7890"). Defaults to the configured ads.customer_id.
        campaign_id: Optional numeric ID to filter to a single PMax campaign.
    """
    from trackproof.ads.pmax import get_asset_performance as _impl

    return _impl(
        current_config(),
        customer_id=customer_id or current_config().ads.customer_id,
        campaign_id=campaign_id,
    )


@_tool(
    title="Performance Max asset combinations",
    annotations=_READONLY,
    tags={"ads"},
)
@_safe
def get_detailed_asset_performance(
    customer_id: str = "",
    campaign_id: str = "",
) -> dict:
    """Get top-performing asset combinations for Performance Max campaigns.

    Shows which headline + description + image combinations Google selects
    most often. Returns each combination with the assets used and their field
    types. This data helps identify which creative elements work well together.

    Args:
        customer_id: Google Ads customer ID, digits with or without dashes
            (e.g. "123-456-7890"). Defaults to the configured ads.customer_id.
        campaign_id: Optional numeric ID to filter to a single PMax campaign.
    """
    from trackproof.ads.pmax import get_detailed_asset_performance as _impl

    return _impl(
        current_config(),
        customer_id=customer_id or current_config().ads.customer_id,
        campaign_id=campaign_id,
    )


@_tool(title="Audience performance", annotations=_READONLY, tags={"ads"})
@_safe
def get_audience_performance(
    customer_id: str = "",
    date_range_start: str = "",
    date_range_end: str = "",
    campaign_id: str = "",
) -> dict:
    """Get audience segment performance metrics.

    Returns performance by audience type — remarketing lists (USER_LIST),
    in-market segments (USER_INTEREST), affinity, demographics (AGE_RANGE,
    GENDER), etc. Shows display_name, impressions, clicks, cost, conversions,
    CTR, and CPC for each audience.

    Works for campaigns with explicit audience targeting (Search, Display).
    PMax audience targeting is automatic and may not appear in this report.

    Args:
        customer_id: Google Ads customer ID, digits with or without dashes
            (e.g. "123-456-7890"). Defaults to the configured ads.customer_id.
        date_range_start: Start date as "YYYY-MM-DD". Both dates must be set
            to apply a range; if either is empty, the last 30 days are used.
        date_range_end: End date as "YYYY-MM-DD" (inclusive).
        campaign_id: Optional numeric ID to filter to a single campaign.
    """
    from trackproof.ads.read import get_audience_performance as _impl

    return _impl(
        current_config(),
        customer_id=customer_id or current_config().ads.customer_id,
        date_range_start=date_range_start,
        date_range_end=date_range_end,
        campaign_id=campaign_id,
    )


@_tool(title="Demographic targeting", annotations=_READONLY, tags={"ads"})
@_safe
def get_demographic_targeting(
    ad_group_id: str = "",
    campaign_id: str = "",
    customer_id: str = "",
) -> dict:
    """List demographic targeting criteria (age, gender, parental status, income).

    Takes exactly one of ad_group_id or campaign_id. Returns each
    criterion's value, whether it's negative (excluded) or positive
    (narrowing), status, and a remove_id (composite resource ID) that
    can be passed directly to remove_entity with
    entity_type='ad_group_criterion' or 'campaign_criterion'.

    By default, Google Ads serves ads to ALL demographic segments — a
    criterion only appears here once a segment has been actively excluded
    or narrowed.

    Args:
        ad_group_id: Numeric ad group ID. Mutually exclusive with campaign_id.
        campaign_id: Numeric campaign ID. Mutually exclusive with ad_group_id.
        customer_id: Google Ads customer ID, digits with or without dashes
            (e.g. "123-456-7890"). Defaults to the configured ads.customer_id.
    """
    from trackproof.ads.read import get_demographic_targeting as _impl

    return _impl(
        current_config(),
        customer_id=customer_id or current_config().ads.customer_id,
        ad_group_id=ad_group_id,
        campaign_id=campaign_id,
    )


@_tool(title="Change history", annotations=_READONLY, tags={"ads"})
@_safe
def get_change_history(
    customer_id: str = "",
    date_range_start: str = "",
    date_range_end: str = "",
    campaign_id: str = "",
    resource_types: _StrListOpt = None,
    limit: int = 1000,
) -> dict:
    """List recent account changes: who changed what, when, and through which tool.

    Answers "what changed before the drop?". Returns each change newest
    first with its time, the user's email, the client it came through
    (Google Ads UI, API, Google Ads scripts, Editor, automated rules,
    auto-applied recommendations, ...), the changed resource type, the
    operation (CREATE, UPDATE, REMOVE), the changed field paths, and the
    campaign and ad group names. Also returns counts by resource type,
    client, user and day, plus insights on auto-applied recommendations
    and budget or bidding changes. Google Ads keeps change history for 30
    days, so older start dates are moved to the earliest available day.

    Reads the change_event resource:
    https://developers.google.com/google-ads/api/docs/change-event

    Args:
        customer_id: Google Ads customer ID, digits with or without dashes
            (e.g. "123-456-7890"). Defaults to the configured ads.customer_id.
        date_range_start: Start date as "YYYY-MM-DD", at most 30 days back.
            Empty starts at the oldest day Google Ads still keeps.
        date_range_end: End date as "YYYY-MM-DD" (inclusive). Empty means today.
        campaign_id: Optional numeric campaign ID; only changes attributed to
            that campaign are returned.
        resource_types: Optional filter of ChangeEventResourceType names,
            e.g. ["CAMPAIGN", "CAMPAIGN_BUDGET", "AD_GROUP_AD",
            "AD_GROUP_CRITERION"]. Empty = all types.
        limit: Maximum number of changes returned, newest first (1 to
            10000; default 1000). The response is marked truncated when
            the limit is reached.
    """
    from trackproof.ads.read import get_change_history as _impl

    return _impl(
        current_config(),
        customer_id=customer_id or current_config().ads.customer_id,
        date_range_start=date_range_start,
        date_range_end=date_range_end,
        campaign_id=campaign_id,
        resource_types=resource_types,
        limit=limit,
    )


def register(register_tool, safe):
    return _pending.register(register_tool, safe)

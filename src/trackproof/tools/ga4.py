"""GA4 Read Tools — extracted from server.py."""

def current_config():
    from trackproof import server

    return server.current_config()


from trackproof.tools.common import (
    _READONLY,
    _StrListOpt,
    _DictListOpt,
    _StrOrDictListOpt,
    PendingTools,
)

_pending = PendingTools()
_tool = _pending.tool
_safe = _pending.safe

_GA4_REPORT_SCHEMA = {
    "type": "object",
    "properties": {
        "property": {"type": "string"},
        "dimensions": {"type": "array"},
        "metrics": {"type": "array"},
        "rows": {"type": "array", "items": {"type": "object"}},
        "row_count": {"type": "integer"},
        "total_row_count": {"type": "integer"},
        "date_range": {"type": "object"},
        "insights": {"type": "array", "items": {"type": "string"}},
        "error": {"type": "string"},
        "hint": {"type": "string"},
    },
}

_GA4_ACCOUNTS_SCHEMA = {
    "type": "object",
    "properties": {
        "accounts": {"type": "array", "items": {"type": "object"}},
        "total_accounts": {"type": "integer"},
        "total_properties": {"type": "integer"},
        "error": {"type": "string"},
        "hint": {"type": "string"},
    },
}

@_tool(title="List Analytics properties", annotations=_READONLY, tags={"ga4"}, output_schema=_GA4_ACCOUNTS_SCHEMA)
@_safe
def get_account_summaries() -> dict:
    """List all GA4 accounts and properties accessible by the authenticated user.

    Serves as the discovery step for which GA4 properties are available.
    Returns account names, property names, and property IDs.
    """
    from trackproof.ga4.reports import get_account_summaries as _impl

    return _impl(current_config())


@_tool(title="Analytics report", annotations=_READONLY, tags={"ga4"}, output_schema=_GA4_REPORT_SCHEMA)
@_safe
def run_ga4_report(
    dimensions: _StrListOpt = None,
    metrics: _StrListOpt = None,
    date_range_start: str = "7daysAgo",
    date_range_end: str = "today",
    property_id: str = "",
    limit: int = 100,
    dimension_filter: _DictListOpt = None,
    metric_filter: _DictListOpt = None,
    order_by: _DictListOpt = None,
    offset: int = 0,
    compare_start: str = "",
    compare_end: str = "",
    date_ranges: _DictListOpt = None,
    currency_code: str = "",
) -> dict:
    """Run a custom GA4 report with optional filters, ordering, paging and a comparison period.

    Returns the property, the date range, the dimension and metric headers,
    one row per dimension combination (values as strings), row_count and
    total_row_count (plus next_offset while more rows remain). At least one
    dimension or metric is required. With compare_start/compare_end the
    comparison period is a second date range: every row then carries a
    dateRange value of "current" or "comparison", and date_ranges maps both
    labels to their dates. Invalid filters or ordering return "Validation
    failed" with details, before anything is sent. insights[] says when GA4
    thresholded or sampled the data, grouped rows into "(other)", or the
    property is close to its API quota, because each makes numbers differ
    from the GA4 interface. Reports over time (a date-type dimension) or
    comparing periods also return the property's annotations in those dates,
    which often explain a jump in the rows.

    Queries the GA4 Data API. Dimensions and metrics:
    https://developers.google.com/analytics/devguides/reporting/data/v1/api-schema

    Args:
        dimensions: GA4 dimension API names, e.g. date, pagePath,
            sessionSource, sessionMedium, country, deviceCategory, eventName.
            Custom ones (customEvent:...) and every valid name are listed by
            list_ga4_dimensions_and_metrics.
        metrics: GA4 metric API names, e.g. sessions, totalUsers, newUsers,
            screenPageViews, keyEvents, eventCount, bounceRate.
        date_range_start: Start date: "today", "yesterday", "NdaysAgo" (e.g.
            "7daysAgo", "28daysAgo", "90daysAgo"), or "YYYY-MM-DD".
        date_range_end: End date, same formats as date_range_start.
        property_id: GA4 property as "properties/123456789" (see
            get_account_summaries). If empty, uses the default from config.
        limit: Maximum number of rows returned (positive).
        dimension_filter: Conditions on dimensions, all of which must hold
            (AND). Each is {"field": <dimension>, "op": <match>, "value":
            <string>}; op is EXACT (default), BEGINS_WITH, ENDS_WITH,
            CONTAINS, FULL_REGEXP, PARTIAL_REGEXP, IN_LIST with "values":
            [<strings>], or EMPTY (no value; rows where the dimension is
            empty or "(not set)"). Optional keys: "case_sensitive" (default false) and
            "not": true to exclude matches. Example: [{"field":
            "sessionDefaultChannelGroup", "op": "EXACT", "value": "Paid
            Search"}]. For OR, put a group in the list: {"any_of":
            [<conditions>]} matches when any holds, {"all_of": [...]} when
            all hold; groups take "not" too and nest up to three levels.
            Example: [{"any_of": [{"field": "sessionSource", "value":
            "google"}, {"field": "sessionSource", "value": "bing"}]}].
        metric_filter: Conditions on metrics, applied after aggregation, all
            of which must hold (AND). Each is {"field": <metric>, "op": <op>,
            "value": <number>}; op is EQUAL, LESS_THAN, LESS_THAN_OR_EQUAL,
            GREATER_THAN, GREATER_THAN_OR_EQUAL (or =, <, <=, >, >=), or
            BETWEEN with "value": [from, to]. Optional "not": true. Groups
            work as in dimension_filter.
            Example: [{"field": "sessions", "op": ">", "value": 100}].
        order_by: Sort order as [{"field": <name>, "desc": true|false}]; each
            field must be one of the requested dimensions or metrics.
        offset: Zero-based row offset for paging; pass next_offset from the
            previous result to get the following page.
        compare_start: Start of the comparison period (same formats as
            date_range_start). Set together with compare_end.
        compare_end: End of the comparison period.
        date_ranges: Up to four named periods in one report, replacing
            date_range_start/end (not combinable with compare_start/end):
            [{"start": "2026-10-01", "end": "2026-10-31", "name": "october"},
            {"start": "2025-10-01", "end": "2025-10-31", "name":
            "october_last_year"}]. Rows then carry a dateRange value with the
            name. Names default to range_1, range_2, ...
        currency_code: ISO 4217 code (e.g. "EUR") to report revenue and cost
            metrics in that currency instead of the property's own.
    """
    from trackproof.ga4.reports import run_ga4_report as _impl

    return _impl(
        current_config(),
        property_id=property_id or current_config().ga4.property_id,
        dimensions=dimensions,
        metrics=metrics,
        date_range_start=date_range_start,
        date_range_end=date_range_end,
        limit=limit,
        dimension_filter=dimension_filter,
        metric_filter=metric_filter,
        order_by=order_by,
        offset=offset,
        compare_start=compare_start,
        compare_end=compare_end,
        date_ranges=date_ranges,
        currency_code=currency_code,
        include_annotations=True,
    )


@_tool(title="Analytics realtime report", annotations=_READONLY, tags={"ga4"})
@_safe
def run_realtime_report(
    dimensions: _StrListOpt = None,
    metrics: _StrListOpt = None,
    property_id: str = "",
    dimension_filter: _DictListOpt = None,
    metric_filter: _DictListOpt = None,
    order_by: _DictListOpt = None,
    limit: int = 0,
    minute_ranges: _DictListOpt = None,
) -> dict:
    """Run a GA4 realtime report showing current active users and events.

    Useful for checking if tracking is firing correctly after code changes:
    filter on the event that just shipped, or compare the last few minutes
    with the minutes before. Returns the dimension and metric headers and one
    row per dimension combination over the realtime window (the last 30
    minutes unless minute_ranges says otherwise). When a filter matches
    nothing, insights[] lists the usual causes.

    Args:
        dimensions: GA4 realtime dimension API names, e.g. unifiedScreenName,
            eventName, country, deviceCategory, minutesAgo.
        metrics: GA4 realtime metric API names, e.g. activeUsers, eventCount,
            keyEvents. Defaults to ["activeUsers"].
        property_id: GA4 property as "properties/123456789" (see
            get_account_summaries). If empty, uses the default from config.
        dimension_filter: Same format as in run_ga4_report, e.g.
            [{"field": "eventName", "value": "purchase"}].
        metric_filter: Same format as in run_ga4_report.
        order_by: [{"field": <requested dimension or metric>, "desc": true}].
        limit: Maximum rows; 0 uses GA4's default.
        minute_ranges: Up to two windows, e.g. [{"start_minutes_ago": 4,
            "end_minutes_ago": 0, "name": "last_5"}, {"start_minutes_ago": 29,
            "end_minutes_ago": 5, "name": "before"}]. start_minutes_ago is at
            most 29 on standard properties (59 on 360). With two windows rows
            carry a dateRange value with the window's name.
    """
    from trackproof.ga4.reports import run_realtime_report as _impl

    return _impl(
        current_config(),
        property_id=property_id or current_config().ga4.property_id,
        dimensions=dimensions,
        metrics=metrics,
        dimension_filter=dimension_filter,
        metric_filter=metric_filter,
        order_by=order_by,
        limit=limit,
        minute_ranges=minute_ranges,
    )


@_tool(title="Analytics property overview", annotations=_READONLY, tags={"ga4"})
@_safe
def get_ga4_property(property_id: str = "") -> dict:
    """Show a GA4 property's configuration in one call: details, linked Google Ads accounts, data streams and data retention.

    Returns the property's display name, time zone, currency, industry,
    service level (standard or 360), type and create time; every linked
    Google Ads account (customer ID, whether it is a manager account,
    personalized advertising); every data stream with its measurement ID or
    app ID; how many months event and user data are kept; and the number of
    key events. insights[] flags settings that cost data: two-month
    retention, no Google Ads link while key events exist, the configured Ads
    account not being linked, a property in the trash. A part the user may
    not read is listed under unavailable instead of failing the call. Reads
    the GA4 Admin API (properties.get, googleAdsLinks.list, dataStreams.list,
    getDataRetentionSettings, keyEvents.list).

    Args:
        property_id: GA4 property as "properties/123456789" or the bare
            numeric ID (see get_account_summaries). If empty, uses the
            default from config.
    """
    from trackproof.ga4.admin import get_ga4_property as _impl

    return _impl(
        current_config(),
        property_id=property_id or current_config().ga4.property_id,
    )


@_tool(title="List Analytics events", annotations=_READONLY, tags={"ga4"})
@_safe
def get_tracking_events(
    date_range_start: str = "28daysAgo",
    date_range_end: str = "today",
    property_id: str = "",
) -> dict:
    """List all GA4 events and their volume for the given date range.

    Returns every distinct event name with its total event count, sorted by
    count (highest first). Shows what tracking is configured and active.

    Args:
        date_range_start: Start date: "today", "yesterday", "NdaysAgo" (e.g.
            "28daysAgo"), or "YYYY-MM-DD".
        date_range_end: End date, same formats as date_range_start.
        property_id: GA4 property as "properties/123456789" (see
            get_account_summaries). If empty, uses the default from config.
    """
    from trackproof.ga4.tracking import get_tracking_events as _impl

    return _impl(
        current_config(),
        property_id=property_id or current_config().ga4.property_id,
        date_range_start=date_range_start,
        date_range_end=date_range_end,
    )


@_tool(title="List Analytics key events", annotations=_READONLY, tags={"ga4"})
@_safe
def list_key_events(property_id: str = "") -> dict:
    """List the key events (conversions) configured on a GA4 property.

    Returns each key event's event name, counting method (ONCE_PER_EVENT or
    ONCE_PER_SESSION), create time, whether GA4 allows deleting it, whether
    it is a custom event, and its resource name, sorted by event name, plus
    the total. Reads the GA4 Admin API (keyEvents.list).

    Args:
        property_id: GA4 property as "properties/123456789" or the bare
            numeric ID (see get_account_summaries). If empty, uses the
            default from config.
    """
    from trackproof.ga4.tracking import list_key_events as _impl

    return _impl(
        current_config(),
        property_id=property_id or current_config().ga4.property_id,
    )


@_tool(title="Analytics dimensions and metrics", annotations=_READONLY, tags={"ga4"})
@_safe
def list_ga4_dimensions_and_metrics(
    search: str = "",
    kind: str = "all",
    custom_only: bool = False,
    include_descriptions: bool | None = None,
    property_id: str = "",
) -> dict:
    """List the dimensions and metrics a GA4 property can report on, including custom ones.

    Returns the exact API names valid in run_ga4_report for this property:
    each with its UI name, category, whether it is a custom definition
    (customEvent:..., customUser:...), and deprecated API names; metrics
    also carry their type and, for calculated metrics, the expression.
    Reads the GA4 Data API metadata (properties.getMetadata), which uses no
    report quota.

    Args:
        search: Case-insensitive text matched against API name, UI name,
            category, description and deprecated API names (e.g. "channel",
            "revenue", or the legacy "conversions", which finds keyEvents).
            Empty returns everything.
        kind: "all" (default), "dimensions" or "metrics".
        custom_only: True returns only the property's custom dimensions and
            metrics.
        include_descriptions: Include each field's description. Defaults to
            true when search is set and false otherwise (the full list is
            long).
        property_id: GA4 property as "properties/123456789" or the bare
            numeric ID. If empty, uses the default from config.
    """
    from trackproof.ga4.reports import get_ga4_metadata as _impl

    return _impl(
        current_config(),
        property_id=property_id or current_config().ga4.property_id,
        search=search,
        kind=kind,
        custom_only=custom_only,
        include_descriptions=include_descriptions,
    )


@_tool(title="Analytics funnel report", annotations=_READONLY, tags={"ga4"})
@_safe
def run_ga4_funnel(
    steps: _StrOrDictListOpt = None,
    date_range_start: str = "28daysAgo",
    date_range_end: str = "today",
    open_funnel: bool = False,
    breakdown: str = "",
    breakdown_limit: int = 5,
    next_action: str = "",
    dimension_filter: _DictListOpt = None,
    property_id: str = "",
) -> dict:
    """Run a GA4 funnel report: how many users go from one step to the next, and where they drop off.

    Steps are event names or pages, in order. Returns per step the users,
    completion rate to the next step, abandonments and abandonment rate,
    plus how many started and finished, the overall completion rate and the
    biggest drop (after which step most users leave). With breakdown, the
    same per value of a dimension (e.g. deviceCategory); with next_action,
    the most common next event or page after each step, i.e. what users do
    instead. Uses the GA4 Data API v1alpha (runFunnelReport), the endpoint
    behind GA4's funnel explorations; data reaches back as far as the
    property's data retention.

    Args:
        steps: 2 to 10 steps. Each is an event name ("add_to_cart") or an
            object: {"event": "purchase", "name": "Bought"}, {"page":
            "/checkout"} (page views whose URL contains the text), optional
            "directly_followed": true (no other event in between) and
            "within_minutes": 30 (must follow the previous step within that
            time).
        date_range_start: "today", "yesterday", "NdaysAgo" or "YYYY-MM-DD".
        date_range_end: Same formats.
        open_funnel: False (default) counts only users who start at step 1;
            true lets users enter at any step.
        breakdown: Dimension to split every step by, e.g. deviceCategory,
            sessionDefaultChannelGroup, country.
        breakdown_limit: How many values of the breakdown dimension (1-15).
        next_action: Dimension for "what came next" after each step, e.g.
            eventName or pagePath.
        dimension_filter: Only count users matching these conditions, same
            format as in run_ga4_report, e.g. [{"field": "deviceCategory",
            "value": "mobile"}].
        property_id: GA4 property as "properties/123456789" or the bare
            numeric ID. If empty, uses the default from config.
    """
    from trackproof.ga4.funnels import run_ga4_funnel as _impl

    return _impl(
        current_config(),
        property_id=property_id or current_config().ga4.property_id,
        steps=steps,
        date_range_start=date_range_start,
        date_range_end=date_range_end,
        open_funnel=open_funnel,
        breakdown=breakdown,
        breakdown_limit=breakdown_limit,
        next_action=next_action,
        dimension_filter=dimension_filter,
    )


@_tool(title="Analytics conversion attribution", annotations=_READONLY, tags={"ga4"})
@_safe
def run_ga4_attribution(
    dimensions: _StrListOpt = None,
    metrics: _StrListOpt = None,
    date_range_start: str = "28daysAgo",
    date_range_end: str = "today",
    conversions: _StrListOpt = None,
    attribution_model: str = "DATA_DRIVEN",
    limit: int = 50,
    property_id: str = "",
) -> dict:
    """Show which channels, campaigns or sources get the credit for conversions under GA4's attribution models, or compare data-driven with last click.

    The view of GA4's Advertising workspace: conversions, revenue, ad cost
    and ROAS per channel (or campaign, source, country, device) attributed
    by the model, not by session. attribution_model COMPARE runs data-driven
    and last click side by side and returns each row's share of the credit
    under both and the shift in percentage points, with insights naming the
    channels that gain or lose most. Shares cover every row GA4 has, also
    those beyond limit. Under every model total_row_count says how many rows
    there are, and truncated with truncated_note that some are left out; null
    means not known, not 0. Conversions can be named by key event
    name; empty means all. Uses the GA4 Data API v1alpha (runReport with a
    conversion spec), which Google is still rolling out: a property without
    it gets an explanation and the fallback. Ad cost and ROAS need Google
    Ads linked to the property.

    Args:
        dimensions: Any of campaignName, continent, country,
            defaultChannelGroup (default), deviceCategory, medium, platform,
            primaryChannelGroup, source, sourceMedium, sourcePlatform,
            subcontinent.
        metrics: Any of allConversionsByConversionDate,
            allConversionsByInteractionDate, totalRevenueByConversionDate,
            totalRevenueByInteractionDate, advertiserAdCost,
            advertiserAdClicks, advertiserAdImpressions,
            advertiserAdCostPerClick,
            advertiserAdCostPerAllConversionsByConversionDate,
            advertiserAdCostPerAllConversionsByInteractionDate,
            returnOnAdSpendByConversionDate, returnOnAdSpendByInteractionDate.
            Default: conversions, revenue, ad cost and ROAS by conversion date.
        date_range_start: "today", "yesterday", "NdaysAgo" or "YYYY-MM-DD".
        date_range_end: Same formats.
        conversions: Key event names (e.g. ["purchase"]) or GA4 conversion
            action IDs ("conversionActions/123"); empty for all.
        attribution_model: DATA_DRIVEN (default), LAST_CLICK, or COMPARE.
        limit: Maximum rows returned. COMPARE keeps the rows whose share of
            the credit differs most; under one model GA4 picks the rows, in
            no documented order.
        property_id: GA4 property as "properties/123456789" or the bare
            numeric ID. If empty, uses the default from config.
    """
    from trackproof.ga4.attribution import run_ga4_attribution as _impl

    return _impl(
        current_config(),
        property_id=property_id or current_config().ga4.property_id,
        dimensions=dimensions,
        metrics=metrics,
        date_range_start=date_range_start,
        date_range_end=date_range_end,
        conversions=conversions,
        attribution_model=attribution_model,
        limit=limit,
    )


@_tool(title="Analytics setup audit", annotations=_READONLY, tags={"ga4"})
@_safe
def audit_ga4_property(property_id: str = "") -> dict:
    """Audit a GA4 property's setup in one call: the settings that quietly cost data or conversions.

    Checks data retention (two months is GA4's default and cuts
    explorations short), the Google Ads link (and whether the configured
    Ads account is linked), each data stream's activity in the last 7 days,
    key events that never fired in 28 days or no key events at all,
    enhanced measurement per web stream, Google signals (and the
    thresholding they cause), the custom dimension and metric limits, and a
    property in the trash. Returns checks with status warn, info or ok
    (warnings first), a summary count, and the warnings as insights[]; a
    check the user may not read is listed under unavailable. Reads GA4 only
    (Admin API, part v1alpha, and two small Data API reports); for whether
    Google Ads imports the key events, run check_key_event_imports.

    Args:
        property_id: GA4 property as "properties/123456789" or the bare
            numeric ID. If empty, uses the default from config.
    """
    from trackproof.ga4.audit import audit_ga4_property as _impl

    return _impl(
        current_config(),
        property_id=property_id or current_config().ga4.property_id,
    )


@_tool(title="List Analytics annotations", annotations=_READONLY, tags={"ga4"})
@_safe
def list_ga4_annotations(
    date_range_start: str = "",
    date_range_end: str = "",
    property_id: str = "",
) -> dict:
    """List a GA4 property's annotations, the notes GA4 shows on a date or date range in its charts.

    Returns each annotation's ID (resource name), title, description, color,
    and its date or start and end date, newest first; Google's own
    annotations are marked system_generated. With a date range, only the
    annotations that overlap it. The first stop for "what happened on that
    day?" next to get_change_history in Google Ads. Reads the GA4 Admin API
    v1alpha (reportingDataAnnotations.list).

    Args:
        date_range_start: Optional start: "today", "yesterday", "NdaysAgo" or
            "YYYY-MM-DD". Set together with date_range_end.
        date_range_end: Optional end, same formats.
        property_id: GA4 property as "properties/123456789" or the bare
            numeric ID. If empty, uses the default from config.
    """
    from trackproof.ga4.annotations import list_ga4_annotations as _impl

    return _impl(
        current_config(),
        property_id=property_id or current_config().ga4.property_id,
        date_range_start=date_range_start,
        date_range_end=date_range_end,
    )


@_tool(title="List Analytics audiences", annotations=_READONLY, tags={"ga4"})
@_safe
def list_ga4_audiences(property_id: str = "") -> dict:
    """List a GA4 property's audiences and check whether they reach Google Ads.

    GA4 shares its audiences with every linked Google Ads account that
    allows personalized advertising; there they are remarketing lists
    (get_audience_lists) that draft_audience_attachment puts on a campaign.
    Returns each audience's resource name, display name, description,
    membership duration and what includes or excludes users: events,
    pages (include_pages / exclude_pages: the URL contains the text) or
    a sequence of steps (audiences built with other conditions in GA4's
    editor carry
    custom_conditions and the raw conditions; "All Users" and "Purchasers",
    which GA4 creates itself, carry predefined), the audience slots used
    against the limit (100, or 400 on a 360 property), and
    google_ads_readiness: checks for the Google Ads link, personalized
    advertising on it, Google signals, consent and list size, each with a
    status (ok, warn or info). insights repeats the warnings. Reads the GA4
    Admin API (audiences.list, googleAdsLinks.list, googleSignalsSettings).

    Args:
        property_id: GA4 property as "properties/123456789" or the bare
            numeric ID. If empty, uses the default from config.
    """
    from trackproof.ga4.audiences import list_ga4_audiences as _impl

    return _impl(
        current_config(),
        property_id=property_id or current_config().ga4.property_id,
    )


@_tool(title="List Analytics custom definitions", annotations=_READONLY, tags={"ga4"})
@_safe
def list_ga4_custom_definitions(property_id: str = "") -> dict:
    """List a GA4 property's custom dimensions and custom metrics, with how many slots are left.

    Returns each custom dimension's resource name, parameter name, display
    name, scope (EVENT, USER or ITEM) and description, and each custom
    metric's resource name, parameter name, display name, measurement unit
    and description, plus usage per kind against the property's limit
    (standard: 50 event, 25 user, 10 item dimensions, 50 metrics; 360:
    125, 100, 25, 125). Use it before draft_ga4_custom_dimension or
    draft_ga4_custom_metric. For the field names to use in reports, see
    list_ga4_dimensions_and_metrics. Reads the GA4 Admin API
    (customDimensions.list, customMetrics.list).

    Args:
        property_id: GA4 property as "properties/123456789" or the bare
            numeric ID. If empty, uses the default from config.
    """
    from trackproof.ga4.definitions import list_ga4_custom_definitions as _impl

    return _impl(
        current_config(),
        property_id=property_id or current_config().ga4.property_id,
    )


def register(register_tool, safe):
    return _pending.register(register_tool, safe)

"""Google Search Console Read Tools — extracted from server.py."""

def current_config():
    from trackproof import server

    return server.current_config()


from trackproof.tools.common import (
    _READONLY,
    _DESTRUCTIVE,
    _StrList,
    _StrListOpt,
    _DictListOpt,
    PendingTools,
)

_pending = PendingTools()
_tool = _pending.tool
_safe = _pending.safe

_GSC_REPORT_SCHEMA = {
    "type": "object",
    "properties": {
        "site_url": {"type": "string"},
        "date_range": {"type": "object"},
        "dimensions": {"type": "array"},
        "rows": {"type": "array", "items": {"type": "object"}},
        "total_rows": {"type": "integer"},
        "next_start_row": {"type": "integer"},
        "notes": {"type": "array"},
        "error": {"type": "string"},
        "hint": {"type": "string"},
    },
}

@_tool(title="List Search Console properties", annotations=_READONLY, tags={"gsc"})
@_safe
def list_gsc_sites() -> dict:
    """List all Google Search Console properties the authenticated user can access.

    Serves as the discovery step for the site URLs that search analytics
    reports (run_gsc_report) take. Returns the site URL and permission level
    for each property.
    """
    from trackproof.gsc.reports import list_gsc_sites as _impl

    return _impl(current_config())


@_tool(title="Search Console report", annotations=_READONLY, tags={"gsc"}, output_schema=_GSC_REPORT_SCHEMA)
@_safe
def run_gsc_report(
    site_url: str = "",
    dimensions: _StrListOpt = None,
    date_range_start: str = "7daysAgo",
    date_range_end: str = "today",
    limit: int = 100,
    search_type: str = "web",
    dimension_filter_groups: _DictListOpt = None,
    data_state: str = "final",
    aggregation_type: str = "auto",
    start_row: int = 0,
) -> dict:
    """Run a Google Search Console search analytics report.

    Returns clicks, impressions, CTR, and average position broken down by
    the requested dimensions. Useful for diagnosing organic traffic drops,
    finding keyword opportunities, and cross-referencing with GA4 and Ads data.
    One request returns at most 25,000 rows; a full page carries
    next_start_row for the following request. With data_state "all" the
    response metadata names the first date whose data is still incomplete.

    Queries the Search Console API:
    https://developers.google.com/webmaster-tools/v1/searchanalytics/query

    Args:
        site_url: The GSC property URL (e.g. "https://example.com/" or
            "sc-domain:example.com"), as listed by list_gsc_sites. Defaults to
            the configured Search Console site (gsc.site_url).
        dimensions: One or more of "query", "page", "country", "device",
            "date", "searchAppearance" (search result feature, e.g. rich
            results) or "hour" (hourly rows for roughly the last 10 days;
            switches data_state to "hourly_all"). Defaults to ["query"].
        date_range_start: Start date as ISO "YYYY-MM-DD" or a relative value
            like "7daysAgo", "30daysAgo", "today".
        date_range_end: End date, same formats as date_range_start.
        limit: Maximum rows to return (default 100, max 25000 per request;
            higher values are capped at 25000).
        search_type: "web" (default), "image", "video", "news", "discover",
            or "googleNews".
        dimension_filter_groups: Optional list of GSC DimensionFilterGroup
            objects to filter by query, page, country, or device, e.g.
            [{"filters": [{"dimension": "query", "operator": "contains",
            "expression": "analytics"}]}]. searchAppearance is filterable too.
        data_state: "final" (default) returns finalized data only; "all"
            adds fresh data from the last days that can still change;
            "hourly_all" is the state the hour dimension uses.
        aggregation_type: "auto" (default), "byPage" (aggregate by canonical
            URL) or "byProperty" (aggregate by property; not combinable with
            grouping or filtering by page).
        start_row: Zero-based offset of the first row, for paging past the
            25,000-row cap (pass the previous response's next_start_row).
    """
    from trackproof.gsc.reports import run_gsc_report as _impl

    return _impl(
        current_config(),
        site_url=site_url,
        dimensions=dimensions,
        date_range_start=date_range_start,
        date_range_end=date_range_end,
        limit=limit,
        search_type=search_type,
        dimension_filter_groups=dimension_filter_groups,
        data_state=data_state,
        aggregation_type=aggregation_type,
        start_row=start_row,
    )


@_tool(title="Inspect a URL in Search Console", annotations=_READONLY, tags={"gsc"})
@_safe
def inspect_gsc_url(
    url: str,
    site_url: str = "",
    language_code: str = "",
) -> dict:
    """Inspect one URL's index status in Google Search Console.

    The same data as the URL Inspection tool in Search Console: verdict,
    coverage state ("Submitted and indexed", "Crawled - currently not
    indexed", ...), robots.txt and noindex blocks, the last fetch result and
    crawl time, the canonical Google chose next to the one the page declares,
    the sitemaps and pages that link to it, and rich result issues. Returns
    issue codes and insights. Shows Google's indexed state, not a live test,
    and cannot request indexing. Counts against the property's inspection
    quota (2,000 a day, 600 a minute).

    Queries the URL Inspection API:
    https://developers.google.com/webmaster-tools/v1/urlInspection.index/inspect

    Args:
        url: Full URL of the page, inside the property (e.g.
            "https://example.com/pricing").
        site_url: The GSC property (see list_gsc_sites). Defaults to
            gsc.site_url.
        language_code: Optional IETF language for the issue messages, e.g.
            "en-US" (default) or "de-DE".
            It also translates coverage_state, and alternate pages are only
            recognised in English, so leave it empty unless asked.
    """
    from trackproof.gsc.inspection import inspect_gsc_url as _impl

    return _impl(current_config(), url=url, site_url=site_url, language_code=language_code)


@_tool(title="Check indexing of several URLs", annotations=_READONLY, tags={"gsc"})
@_safe
def check_gsc_indexing(
    urls: _StrList,
    site_url: str = "",
    language_code: str = "",
) -> dict:
    """Inspect up to 25 URLs in Search Console and group them by indexing issue.

    Runs the URL Inspection API once per URL and returns, per URL, the
    verdict, coverage state, fetch result, last crawl, canonicals and issue
    codes, plus counts by verdict and coverage state and the URLs grouped by
    issue: not indexed, blocked by robots.txt, noindex, fetch errors, never
    crawled, canonical mismatch, rich result errors. Stops and lists the URLs
    it did not inspect when the property's inspection quota runs out
    (2,000 a day, 600 a minute). Use inspect_gsc_url for the full detail of
    one URL.

    Queries the URL Inspection API:
    https://developers.google.com/webmaster-tools/v1/urlInspection.index/inspect

    Args:
        urls: Full page URLs inside the property, at most 25 (duplicates are
            dropped). Good candidates: top landing pages, pages that lost
            clicks, new pages.
        site_url: The GSC property (see list_gsc_sites). Defaults to
            gsc.site_url.
        language_code: Optional IETF language for the issue messages. It also
            translates coverage_state, and alternate pages are only recognised
            in English, so leave it empty unless asked.
    """
    from trackproof.gsc.inspection import check_gsc_indexing as _impl

    return _impl(current_config(), urls=urls, site_url=site_url, language_code=language_code)


@_tool(title="List Search Console sitemaps", annotations=_READONLY, tags={"gsc"})
@_safe
def list_gsc_sitemaps(
    site_url: str = "",
    sitemap_index: str = "",
) -> dict:
    """List the sitemaps submitted for a Search Console property.

    Per sitemap: type, whether it is an index, pending, last submitted and
    last downloaded, error and warning counts, and the URLs submitted per
    content type. Insights flag errors, warnings, sitemaps Google never
    downloaded or has not downloaded for 30 days, and a property without
    sitemaps.

    Queries the Search Console API:
    https://developers.google.com/webmaster-tools/v1/sitemaps/list

    Args:
        site_url: The GSC property (see list_gsc_sites). Defaults to
            gsc.site_url.
        sitemap_index: Optional URL of a sitemap index: lists the sitemaps
            inside it instead.
    """
    from trackproof.gsc.sitemaps import list_gsc_sitemaps as _impl

    return _impl(current_config(), site_url=site_url, sitemap_index=sitemap_index)


@_tool(title="Search Console sitemap details", annotations=_READONLY, tags={"gsc"})
@_safe
def get_gsc_sitemap(
    sitemap_url: str,
    site_url: str = "",
) -> dict:
    """Status of one submitted sitemap in Search Console.

    Returns when it was submitted and last downloaded, whether it is pending
    or an index, its error and warning counts and the URLs submitted per
    content type, with insights.

    Queries the Search Console API:
    https://developers.google.com/webmaster-tools/v1/sitemaps/get

    Args:
        sitemap_url: Full URL of the sitemap as submitted (see
            list_gsc_sitemaps).
        site_url: The GSC property (see list_gsc_sites). Defaults to
            gsc.site_url.
    """
    from trackproof.gsc.sitemaps import get_gsc_sitemap as _impl

    return _impl(current_config(), sitemap_url=sitemap_url, site_url=site_url)


@_tool(title="Compare Search Console periods", annotations=_READONLY, tags={"gsc"})
@_safe
def compare_gsc_periods(
    site_url: str = "",
    date_range_start: str = "",
    date_range_end: str = "",
    compare_start: str = "",
    compare_end: str = "",
    dimensions: _StrListOpt = None,
    dimension_filter_groups: _DictListOpt = None,
    search_type: str = "web",
    limit: int = 25,
    data_state: str = "final",
) -> dict:
    """Compare organic search performance between two periods.

    Returns clicks, impressions, CTR and average position for both periods
    with the change, and per dimension value (query, page, country, device,
    searchAppearance or a combination) the rows that lost and gained the most
    clicks, including rows that are new or gone. On large sites only the top
    rows of each period are fetched; a row outside them is marked
    outside_current_rows or outside_previous_rows instead of lost or new.
    Insights say whether the change comes from impressions (demand,
    indexing), ranking or CTR.

    Queries the Search Console API:
    https://developers.google.com/webmaster-tools/v1/searchanalytics/query

    Args:
        site_url: The GSC property (see list_gsc_sites). Defaults to
            gsc.site_url.
        date_range_start: Start of the current period (YYYY-MM-DD,
            "28daysAgo", ...). Default: 28 days ending date_range_end.
        date_range_end: End of the current period. Default: 3 days ago,
            where Search Console's final data ends.
        compare_start: Start of the comparison period. Leave both compare_*
            empty for the same number of days right before the current
            period. For year over year pass dates 364 days earlier, so the
            weekdays line up. Search Console keeps 16 months of data.
        compare_end: End of the comparison period.
        dimensions: Dimensions to break the change down by. Default
            ["query"]; [] compares totals only. The date and hour
            dimensions are not supported here.
        dimension_filter_groups: Optional GSC DimensionFilterGroup objects,
            as in run_gsc_report; applied to both periods.
        search_type: "web" (default), "image", "video", "news", "discover"
            or "googleNews".
        limit: Rows returned per list (losers, gainers); default 25, max 500.
        data_state: "final" (default) or "all" (adds fresh data that can
            still change).
    """
    from trackproof.gsc.analysis import compare_gsc_periods as _impl

    return _impl(
        current_config(),
        site_url=site_url,
        date_range_start=date_range_start,
        date_range_end=date_range_end,
        compare_start=compare_start,
        compare_end=compare_end,
        dimensions=dimensions,
        dimension_filter_groups=dimension_filter_groups,
        search_type=search_type,
        limit=limit,
        data_state=data_state,
    )


@_tool(title="Diagnose an organic traffic drop", annotations=_READONLY, tags={"gsc"})
@_safe
def diagnose_gsc_traffic_drop(
    site_url: str = "",
    days: int = 28,
    search_type: str = "web",
    inspect_top: int = 3,
) -> dict:
    """Diagnose a drop in organic clicks from Google Search Console.

    Compares the last `days` of final data with the `days` before: totals,
    the daily clicks with the day the drop starts (largest step down between
    the week before and after, only when clearly larger than normal
    variation), and the pages, queries, devices and countries
    that lost the most clicks. Inspects the top losing pages with URL
    Inspection for indexing causes (noindex, robots.txt, fetch errors,
    canonical changes). Insights separate ranking loss, lower impressions and
    lower CTR, and say whether the loss is concentrated or spread out.

    Queries the Search Console API:
    https://developers.google.com/webmaster-tools/v1/searchanalytics/query

    Args:
        site_url: The GSC property (see list_gsc_sites). Defaults to
            gsc.site_url.
        days: Length of each period, 7-180 (default 28); dating the drop
            needs more than 7. Both periods end 3 days ago, where Search
            Console's final data ends.
        search_type: "web" (default), "image", "video", "news", "discover"
            or "googleNews".
        inspect_top: How many of the top losing pages to inspect (0-10,
            default 3). Each costs one call of the inspection quota.
    """
    from trackproof.gsc.analysis import diagnose_gsc_traffic_drop as _impl

    return _impl(
        current_config(),
        site_url=site_url,
        days=days,
        search_type=search_type,
        inspect_top=inspect_top,
    )


# ---------------------------------------------------------------------------
# Google Search Console — writes (opt-in: gsc.write_enabled)
# ---------------------------------------------------------------------------


@_tool(title="Draft submitting or removing a sitemap", annotations=_DESTRUCTIVE, tags={"gsc"})
@_safe
def draft_gsc_sitemap(
    sitemap_url: str,
    site_url: str = "",
    action: str = "submit",
) -> dict:
    """Draft submitting a sitemap to Search Console, or removing one — returns a PREVIEW.

    action "submit" asks Google to read the sitemap (a resubmit asks for a
    re-read); the draft checks that the file is reachable and belongs to the
    property. action "delete" removes a submitted sitemap from Search Console
    and its report; pages stay indexed, and it needs a double confirmation.
    Refused unless gsc.write_enabled is set; the Google account needs Owner
    or Full user permission on the property. Returns the current state of
    the sitemap and a plan_id for confirm_and_apply.

    Args:
        sitemap_url: Full URL of the sitemap file, inside the property (e.g.
            "https://example.com/sitemap.xml").
        site_url: The GSC property (see list_gsc_sites). Defaults to
            gsc.site_url.
        action: "submit" (default) or "delete".
    """
    from trackproof.gsc.write import draft_gsc_sitemap as _impl

    return _impl(current_config(), sitemap_url=sitemap_url, site_url=site_url, action=action)


def register(register_tool, safe):
    return _pending.register(register_tool, safe)

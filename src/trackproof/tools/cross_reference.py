"""Cross-Reference Tools (GA4 + Ads Combined) — extracted from server.py."""

def current_config():
    from trackproof import server

    return server.current_config()


from trackproof.tools.common import (
    _READONLY,
    _WRITE,
    _LOCAL_READONLY,
    _StrListOpt,
    _StrOrDictListOpt,
    _gtm_defaults,
    PendingTools,
)

_pending = PendingTools()
_tool = _pending.tool
_safe = _pending.safe

_CONSENT_SCHEMA = {
    "type": "object",
    "properties": {
        "source": {"type": "string"},
        "status": {"type": "string"},
        "mode_guess": {"type": "string"},
        "consent_default": {"type": ["object", "null"]},
        "consent_update": {"type": ["object", "null"]},
        "cmp_detected": {"type": "array", "items": {"type": "string"}},
        "findings": {"type": "array", "items": {"type": "object"}},
        "evidence": {"type": "array", "items": {"type": "string"}},
        "errors": {"type": "integer"},
        "warnings": {"type": "integer"},
        "error": {"type": "string"},
    },
}

_RECONCILE_SCHEMA = {
    "type": "object",
    "properties": {
        "status": {"type": "string", "enum": ["ok", "warning", "error"]},
        "totals": {"type": "object"},
        "columns": {"type": "object"},
        "daily": {"type": "array", "items": {"type": "object"}},
        "skipped_rows": {"type": "integer"},
        "insights": {"type": "array", "items": {"type": "string"}},
        "error": {"type": "string"},
    },
}

@_tool(
    title="Campaign conversions against Analytics",
    annotations=_READONLY,
    tags={"tracking", "ads:read"},
)
@_safe
def analyze_campaign_conversions(
    date_range_start: str = "",
    date_range_end: str = "",
    customer_id: str = "",
    property_id: str = "",
    campaign_name: str = "",
) -> dict:
    """Campaign clicks → GA4 conversions mapping — the real cost-per-conversion.

    Combines Google Ads campaign metrics with GA4 session/conversion data to
    reveal click-to-session ratios (GDPR indicator), compare Ads-reported vs
    GA4-reported conversions, and compute cost-per-GA4-conversion.
    Also returns non-paid channel conversion rates for comparison context.
    GA4 conversions are the property's key events (GA4 metric keyEvents).

    Args:
        date_range_start: Start date as "YYYY-MM-DD". Both dates must be set
            to apply a range; if either is empty, the last 30 days are used.
        date_range_end: End date as "YYYY-MM-DD" (inclusive).
        customer_id: Google Ads customer ID, digits with or without dashes
            (e.g. "123-456-7890"). Defaults to the configured ads.customer_id.
        property_id: GA4 property as "properties/123456789" (see
            get_account_summaries). If empty, uses the default from config.
        campaign_name: Optional case-insensitive substring; only campaigns
            whose name contains it are included. Empty = all campaigns.
    """
    from trackproof.crossref import analyze_campaign_conversions as _impl

    return _impl(
        current_config(),
        customer_id=customer_id or current_config().ads.customer_id,
        property_id=property_id or current_config().ga4.property_id,
        date_range_start=date_range_start,
        date_range_end=date_range_end,
        campaign_name=campaign_name,
    )


@_tool(title="Landing page analysis", annotations=_READONLY, tags={"tracking", "ads:read"})
@_safe
def landing_page_analysis(
    date_range_start: str = "",
    date_range_end: str = "",
    customer_id: str = "",
    property_id: str = "",
) -> dict:
    """Analyze which landing pages convert and which don't.

    Combines the final URLs of ads, and of keywords that have their own, with
    GA4 landing page data. Returns paid traffic
    sessions, conversion rates, bounce rates, and engagement per landing page,
    and identifies pages that get ad clicks but zero conversions and orphaned
    URLs. A conversion counts for the page the visit started on, wherever on
    the site it happened.

    Args:
        date_range_start: Start date as "YYYY-MM-DD". Both dates must be set
            to apply a range; if either is empty, the last 30 days are used.
        date_range_end: End date as "YYYY-MM-DD" (inclusive).
        customer_id: Google Ads customer ID, digits with or without dashes
            (e.g. "123-456-7890"). Defaults to the configured ads.customer_id.
        property_id: GA4 property as "properties/123456789" (see
            get_account_summaries). If empty, uses the default from config.
    """
    from trackproof.crossref import landing_page_analysis as _impl

    return _impl(
        current_config(),
        customer_id=customer_id or current_config().ads.customer_id,
        property_id=property_id or current_config().ga4.property_id,
        date_range_start=date_range_start,
        date_range_end=date_range_end,
    )


@_tool(title="Attribution check", annotations=_READONLY, tags={"tracking", "ads:read"})
@_safe
def attribution_check(
    date_range_start: str = "",
    date_range_end: str = "",
    customer_id: str = "",
    property_id: str = "",
    conversion_events: _StrListOpt = None,
) -> dict:
    """Compare Ads-reported conversions vs GA4 — find tracking discrepancies.

    Checks whether conversions reported by Google Ads match what GA4 records,
    diagnoses GDPR consent gaps, attribution model differences, and missing
    conversion event configuration. Returns both sides' totals with the
    discrepancy and diagnostic insights. GA4 conversions are the property's
    key events (GA4 metric keyEvents).

    Args:
        date_range_start: Start date as "YYYY-MM-DD". Both dates must be set
            to apply a range; if either is empty, the last 30 days are used.
        date_range_end: End date as "YYYY-MM-DD" (inclusive).
        customer_id: Google Ads customer ID, digits with or without dashes
            (e.g. "123-456-7890"). Defaults to the configured ads.customer_id.
        property_id: GA4 property as "properties/123456789" (see
            get_account_summaries). If empty, uses the default from config.
        conversion_events: Optional list of GA4 event names to specifically
            check (e.g. ["sign_up", "purchase"]). If omitted, compares
            aggregate totals only.
    """
    from trackproof.crossref import attribution_check as _impl

    return _impl(
        current_config(),
        customer_id=customer_id or current_config().ads.customer_id,
        property_id=property_id or current_config().ga4.property_id,
        date_range_start=date_range_start,
        date_range_end=date_range_end,
        conversion_events=conversion_events,
    )


@_tool(title="Set up conversion tracking", annotations=_WRITE, tags={"tracking", "ads:write"})
@_safe
def draft_conversion_tracking_setup(
    events: _StrOrDictListOpt = None,
    primary: bool = True,
    data_retention: str = "",
    ads_personalization: bool = False,
    customer_id: str = "",
    property_id: str = "",
) -> dict:
    """Set up conversion tracking from GA4 into Google Ads in one approved plan, returning a PREVIEW of only the missing steps.

    Use it when the user wants their conversions (sign-ups, purchases,
    leads) tracked and used for bidding, or after audit_ga4_property or
    check_key_event_imports found a gap. It reads both products and plans
    what is missing, in order: link the GA4 property to the Google Ads
    account, mark the events as GA4 key events, turn on auto-tagging, import
    the conversion actions Google Ads created for the key events (they start
    hidden and record nothing), make them primary, and use their goal for
    bidding. Steps already in place are listed under already_done. Google
    Ads creates the conversion action for a newly linked property or new key
    event by itself, not instantly: such events come back as "After this"
    warnings, and running the tool again later imports them. NO_CHANGE when
    everything is set up. The website must send the events; this tool
    cannot add tracking code (see generate_tracking_code). Nothing changes
    until confirm_and_apply applies it: the dry run validates the Google Ads
    steps with validate_only and re-reads the GA4 ones, and every step skips
    itself if already done, so confirming again after a failed step
    continues where it stopped.

    Args:
        events: GA4 event names to track as conversions, e.g. ["sign_up"],
            or objects {"event": "generate_lead", "counting_method":
            "ONCE_PER_SESSION"} (counting applies when the event is not a
            key event yet; default ONCE_PER_EVENT). Empty uses the
            property's key events that fired in the last 28 days.
        primary: True (default) makes the imports primary conversions that
            Smart Bidding optimizes toward; False imports them as secondary
            (reported only).
        data_retention: Optional, e.g. 14: also lengthen GA4 event data
            retention (months). Only lengthens; empty leaves it.
        ads_personalization: Only for a new link. False (default) keeps
            personalized advertising off, so GA4 shares no audiences or
            remarketing data with Google Ads.
        customer_id: Google Ads customer ID, digits with or without dashes.
            Defaults to the configured ads.customer_id.
        property_id: GA4 property as "properties/123456789" or the bare
            numeric ID. If empty, uses the default from config.
    """
    from trackproof.conversion_setup import draft_conversion_tracking_setup as _impl

    return _impl(
        current_config(),
        customer_id=customer_id or current_config().ads.customer_id,
        property_id=property_id or current_config().ga4.property_id,
        events=events,
        primary=primary,
        data_retention=data_retention,
        ads_personalization=ads_personalization,
    )


@_tool(title="Key event import check", annotations=_READONLY, tags={"tracking", "ads:read"})
@_safe
def check_key_event_imports(
    date_range_start: str = "",
    date_range_end: str = "",
    customer_id: str = "",
    property_id: str = "",
) -> dict:
    """Check that every GA4 key event reaches Google Ads: imported, used for bidding, and actually receiving conversions.

    Matches the property's key events with the Google Ads conversion actions
    that import them (by GA4 property and event name), and compares GA4's
    key events from Google Ads traffic (google / cpc) with the conversions
    Google Ads recorded for each import. insights[] names key events no
    conversion action imports, imports that are only secondary (reported,
    not bid on), imports that stay at zero while GA4 counts Google Ads
    conversions (a broken link or auto-tagging), and imports of events that
    are no longer key events. Imports from other GA4 properties are listed
    separately.

    Args:
        date_range_start: Start date as "YYYY-MM-DD". Both dates must be set
            to apply a range; if either is empty, the last 30 days are used.
        date_range_end: End date as "YYYY-MM-DD" (inclusive).
        customer_id: Google Ads customer ID, digits with or without dashes.
            Defaults to the configured ads.customer_id.
        property_id: GA4 property as "properties/123456789" or the bare
            numeric ID. If empty, uses the default from config.
    """
    from trackproof.crossref import check_key_event_imports as _impl

    return _impl(
        current_config(),
        customer_id=customer_id or current_config().ads.customer_id,
        property_id=property_id or current_config().ga4.property_id,
        date_range_start=date_range_start,
        date_range_end=date_range_end,
    )


@_tool(title="Reconcile orders with platform conversions", annotations=_LOCAL_READONLY, tags={"tracking"}, output_schema=_RECONCILE_SCHEMA)
@_safe
def reconcile_orders(
    orders_csv_path: str = "",
    platform_csv_path: str = "",
    order_date_column: str = "",
    order_total_column: str = "",
    order_status_column: str = "",
    platform_date_column: str = "",
    platform_conversions_column: str = "",
    platform_value_column: str = "",
) -> dict:
    """Compare a Shopify/WooCommerce order export CSV with a platform conversions CSV by day.

    Local-only cross-check for tracking audits: joins daily order counts and
    revenue (cancelled/refunded rows ignored) with platform-reported
    conversions/value, then reports the per-day gap and an overall warning
    when the difference is 20% or more. Column names are auto-detected;
    override them when your export uses different headings.

    Args:
        orders_csv_path: Path to the order export (Shopify/WooCommerce CSV).
        platform_csv_path: Path to the daily platform CSV (Ads/GA4 export).
        order_date_column: Orders CSV date column (optional override).
        order_total_column: Orders CSV total/revenue column (optional).
        order_status_column: Orders CSV status column to filter cancelled/refunded.
        platform_date_column: Platform CSV date column (optional override).
        platform_conversions_column: Platform CSV conversions column (optional).
        platform_value_column: Platform CSV revenue/value column (optional).
    """
    from trackproof.reconcile import reconcile_conversions as _impl

    return _impl(
        orders_csv=orders_csv_path,
        platform_csv=platform_csv_path,
        order_date_column=order_date_column,
        order_total_column=order_total_column,
        order_status_column=order_status_column,
        platform_date_column=platform_date_column,
        platform_conversions_column=platform_conversions_column,
        platform_value_column=platform_value_column,
    )


@_tool(title="Consent Mode check", annotations=_READONLY, tags={"tracking"}, output_schema=_CONSENT_SCHEMA)
@_safe
def consent_mode_check(html: str = "", url: str = "", code_path: str = "") -> dict:
    """Check Consent Mode v2 gaps in a page snippet, a URL or a local code folder.

    Static heuristic analysis (no browser): finds gtag('consent','default' /
    'update') signals, missing Consent Mode v2 keys (ad_user_data,
    ad_personalization), default-granted storage, missing update calls, gcs/gcd
    markers and common CMP signatures. Provide exactly one of html, url or
    code_path.

    Returns a mode guess ("advanced-like", "basic-like", "no-consent-code", ...),
    parsed consent defaults/updates, detected CMPs, evidence snippets and a
    findings list with severities. This does not replace live tag verification
    in GTM preview or Tag Assistant.

    Args:
        html: Raw HTML or JavaScript source to inspect.
        url: Public page URL to fetch and inspect.
        code_path: Local file or folder to scan (html/js/ts/vue/svelte/liquid/php).
    """
    from trackproof.consent_audit import consent_mode_check as _impl

    return _impl(html=html, url=url, code_path=code_path)


@_tool(title="Tracking coverage audit", annotations=_READONLY, tags={"tracking"})
@_safe
def audit_event_coverage(
    expected_events: list[str],
    gtm_account_id: str = "",
    gtm_container_id: str = "",
    property_id: str = "",
    date_range_start: str = "",
    date_range_end: str = "",
) -> dict:
    """Three-way audit: codebase events ↔ GTM tags ↔ GA4 actual fires.

    Fetches the LIVE GTM container, joins it against GA4 event counts for the
    date range, and returns a per-event matrix with one of these statuses:
      ok                          — tag active and event firing
      ok_auto_collected           — GA4 Enhanced Measurement event, no tag needed
      no_tag_no_fire              — codebase event, no GTM tag, never fires
      tag_paused                  — GTM tag exists but is paused
      tag_active_but_not_firing   — tag is active but no GA4 hits
      gtm_only_firing             — GA4 event from a tag, not in codebase
      gtm_paused_but_firing       — only paused tag(s), not in codebase, yet
                                    GA4 still fires (event comes from elsewhere)
      gtm_only_not_firing         — tag exists, not in codebase, no fires
      ga4_only                    — fires in GA4, no tag, no codebase ref
      ga4_fires_no_tag            — codebase event firing without a GTM tag
      auto_event_only             — Enhanced Measurement event with no codebase ref

    The result also lists dynamic-event tags ({{Event}} variables) and Custom
    HTML tags that the audit cannot interpret automatically.

    Args:
        expected_events: Distinct event names found in the codebase's
            gtag('event', ...) and dataLayer.push({event: ...}) calls.
        gtm_account_id: Numeric GTM account ID (Tag Manager UI → Admin →
            Container Settings, or list_gtm_accounts). Empty uses
            gtm.account_id from the config.
        gtm_container_id: Numeric GTM container ID (not the GTM-XXXXXXX public
            ID; see list_gtm_containers). Empty uses gtm.container_id from the
            config.
        property_id: GA4 property as "properties/123456789". Empty uses the
            default from config.
        date_range_start: Start date "YYYY-MM-DD". Empty (or an empty
            date_range_end) means the last 30 days.
        date_range_end: End date "YYYY-MM-DD". Empty (or an empty
            date_range_start) means the last 30 days.
    """
    from trackproof.crossref import audit_event_coverage as _impl

    gtm_account_id, gtm_container_id = _gtm_defaults(
        gtm_account_id, gtm_container_id
    )

    return _impl(
        current_config(),
        expected_events=expected_events,
        gtm_account_id=gtm_account_id,
        gtm_container_id=gtm_container_id,
        property_id=property_id or current_config().ga4.property_id,
        date_range_start=date_range_start,
        date_range_end=date_range_end,
    )


@_tool(title="List Tag Manager accounts", annotations=_READONLY, tags={"gtm"})
@_safe
def list_gtm_accounts() -> dict:
    """List all GTM accounts the TrackProof service account / OAuth user can read.

    The first-time discovery step: provides the account_id that
    audit_event_coverage takes. Returns each account's ID and name. An empty
    list means the service account hasn't been added to any GTM container
    with at least Read permission.
    """
    from trackproof.gtm.read import list_accounts as _impl

    return _impl(current_config())


@_tool(title="List Tag Manager containers", annotations=_READONLY, tags={"gtm"})
@_safe
def list_gtm_containers(gtm_account_id: str = "") -> dict:
    """List all containers under a GTM account.

    Returns container_id (the numeric ID needed by audit_event_coverage),
    public_id (the GTM-XXXXXXX string shown in the UI), name, and usage
    context (web / iOS / Android / amp / server).

    Args:
        gtm_account_id: Numeric GTM account ID from list_gtm_accounts. Empty
            uses gtm.account_id from the config; the tool errors when neither
            is set.
    """
    from trackproof.gtm.read import list_containers as _impl

    gtm_account_id = gtm_account_id or current_config().gtm.account_id
    if not gtm_account_id:
        from trackproof.runtime import default_setting_hint

        raise ValueError(
            "gtm_account_id is required: call list_gtm_accounts first or "
            + default_setting_hint("gtm.account_id")
            + "."
        )
    return _impl(current_config(), account_id=gtm_account_id)


@_tool(title="List Tag Manager tags", annotations=_READONLY, tags={"gtm"})
@_safe
def list_gtm_tags(
    gtm_account_id: str = "", gtm_container_id: str = "", workspace_id: str = ""
) -> dict:
    """List every tag in the LIVE GTM container, or in one workspace.

    Each tag includes type, status, parsed parameters, the GA4 event name
    (for GA4 event tags), and resolved firing/blocking trigger names.
    Complements audit_event_coverage for inspecting specific tags. With
    workspace_id the list shows that workspace's unpublished state, so a
    just-drafted tag is visible; `source` says which state was read.

    Args:
        gtm_account_id: Numeric GTM account ID (see list_gtm_accounts). Empty
            uses gtm.account_id from the config.
        gtm_container_id: Numeric GTM container ID (see list_gtm_containers),
            not the GTM-XXXXXXX public ID. Empty uses gtm.container_id from
            the config.
        workspace_id: Workspace to read (see list_gtm_workspaces), which
            includes drafted changes that are not published yet. Empty reads
            the live (published) container version.
    """
    from trackproof.gtm.read import list_tags as _impl

    gtm_account_id, gtm_container_id = _gtm_defaults(
        gtm_account_id, gtm_container_id
    )

    return _impl(
        current_config(),
        account_id=gtm_account_id,
        container_id=gtm_container_id,
        workspace_id=workspace_id,
    )


@_tool(title="Tag Manager tag details", annotations=_READONLY, tags={"gtm"})
@_safe
def get_gtm_tag(
    tag_id: str,
    gtm_account_id: str = "",
    gtm_container_id: str = "",
    workspace_id: str = "",
) -> dict:
    """Get the full RAW configuration for a single GTM tag.

    Includes every parameter, firing/blocking triggers (with their filter
    conditions resolved to text), priority, pause status, sampling, and
    monitoring metadata. Suited to inspecting a tag flagged by
    audit_event_coverage. An unknown tag_id returns an error with the
    available tag IDs. Reads the live container, or a workspace's
    unpublished state when workspace_id is set.

    Args:
        tag_id: Numeric GTM tag ID, as listed by list_gtm_tags.
        gtm_account_id: Numeric GTM account ID (see list_gtm_accounts). Empty
            uses gtm.account_id from the config.
        gtm_container_id: Numeric GTM container ID (see list_gtm_containers).
            Empty uses gtm.container_id from the config.
        workspace_id: Workspace to read (see list_gtm_workspaces), which
            includes drafted changes that are not published yet. Empty reads
            the live (published) container version.
    """
    from trackproof.gtm.read import get_tag as _impl

    gtm_account_id, gtm_container_id = _gtm_defaults(
        gtm_account_id, gtm_container_id
    )

    return _impl(
        current_config(),
        account_id=gtm_account_id,
        container_id=gtm_container_id,
        tag_id=tag_id,
        workspace_id=workspace_id,
    )


@_tool(title="List Tag Manager triggers", annotations=_READONLY, tags={"gtm"})
@_safe
def list_gtm_triggers(
    gtm_account_id: str = "", gtm_container_id: str = "", workspace_id: str = ""
) -> dict:
    """List every trigger in the LIVE GTM container, or in one workspace.

    Each trigger has its filter conditions parsed to readable text
    (e.g. "{{Page Path}} matches RegExp ^/service-promotions/"). Helps
    diagnose why a tag fires or doesn't fire on specific pages. With
    workspace_id the list shows that workspace's unpublished state.

    Args:
        gtm_account_id: Numeric GTM account ID (see list_gtm_accounts). Empty
            uses gtm.account_id from the config.
        gtm_container_id: Numeric GTM container ID (see list_gtm_containers).
            Empty uses gtm.container_id from the config.
        workspace_id: Workspace to read (see list_gtm_workspaces), which
            includes drafted changes that are not published yet. Empty reads
            the live (published) container version.
    """
    from trackproof.gtm.read import list_triggers as _impl

    gtm_account_id, gtm_container_id = _gtm_defaults(
        gtm_account_id, gtm_container_id
    )

    return _impl(
        current_config(),
        account_id=gtm_account_id,
        container_id=gtm_container_id,
        workspace_id=workspace_id,
    )


@_tool(title="Tag Manager trigger details", annotations=_READONLY, tags={"gtm"})
@_safe
def get_gtm_trigger(
    trigger_id: str,
    gtm_account_id: str = "",
    gtm_container_id: str = "",
    workspace_id: str = "",
) -> dict:
    """Get the full RAW configuration for a single GTM trigger.

    Includes filters, auto-event filters, custom-event filters, validation
    settings, and a list of every tag that uses this trigger. Helps
    diagnose why a tag with a specific trigger ID does or doesn't fire. An
    unknown trigger_id returns an error with the available trigger IDs.
    Reads the live container, or a workspace's unpublished state when
    workspace_id is set.

    Args:
        trigger_id: Numeric GTM trigger ID, as listed by list_gtm_triggers or
            a tag's firing/blocking triggers.
        gtm_account_id: Numeric GTM account ID (see list_gtm_accounts). Empty
            uses gtm.account_id from the config.
        gtm_container_id: Numeric GTM container ID (see list_gtm_containers).
            Empty uses gtm.container_id from the config.
        workspace_id: Workspace to read (see list_gtm_workspaces), which
            includes drafted changes that are not published yet. Empty reads
            the live (published) container version.
    """
    from trackproof.gtm.read import get_trigger as _impl

    gtm_account_id, gtm_container_id = _gtm_defaults(
        gtm_account_id, gtm_container_id
    )

    return _impl(
        current_config(),
        account_id=gtm_account_id,
        container_id=gtm_container_id,
        trigger_id=trigger_id,
        workspace_id=workspace_id,
    )


@_tool(title="List Tag Manager variables", annotations=_READONLY, tags={"gtm"})
@_safe
def list_gtm_variables(
    gtm_account_id: str = "", gtm_container_id: str = "", workspace_id: str = ""
) -> dict:
    """List GTM variables — both custom and enabled built-in.

    Without workspace_id both come from the live container version (the
    Default Workspace supplies the built-ins only when the live version lists
    none; built_in_source names where they came from). With workspace_id both
    come from that workspace's unpublished state. Variables matter because
    triggers reference them: if a trigger uses {{Form ID}} but Form ID isn't
    enabled, the trigger never matches.

    Args:
        gtm_account_id: Numeric GTM account ID (see list_gtm_accounts). Empty
            uses gtm.account_id from the config.
        gtm_container_id: Numeric GTM container ID (see list_gtm_containers).
            Empty uses gtm.container_id from the config.
        workspace_id: Workspace to read (see list_gtm_workspaces), which
            includes drafted changes that are not published yet. Empty reads
            the live (published) container version.
    """
    from trackproof.gtm.read import list_variables as _impl

    gtm_account_id, gtm_container_id = _gtm_defaults(
        gtm_account_id, gtm_container_id
    )

    return _impl(
        current_config(),
        account_id=gtm_account_id,
        container_id=gtm_container_id,
        workspace_id=workspace_id,
    )


@_tool(title="List Tag Manager workspaces", annotations=_READONLY, tags={"gtm"})
@_safe
def list_gtm_workspaces(gtm_account_id: str = "", gtm_container_id: str = "") -> dict:
    """List workspaces (drafts) under a GTM container.

    Returns each workspace's ID, name and description; the IDs are what
    `get_gtm_workspace_diff` takes. Most containers have a single Default
    Workspace; multiple workspaces appear when the team uses parallel drafts.

    Args:
        gtm_account_id: Numeric GTM account ID (see list_gtm_accounts). Empty
            uses gtm.account_id from the config.
        gtm_container_id: Numeric GTM container ID (see list_gtm_containers).
            Empty uses gtm.container_id from the config.
    """
    from trackproof.gtm.read import list_workspaces as _impl

    gtm_account_id, gtm_container_id = _gtm_defaults(
        gtm_account_id, gtm_container_id
    )

    return _impl(
        current_config(), account_id=gtm_account_id, container_id=gtm_container_id
    )


@_tool(title="Tag Manager workspace changes", annotations=_READONLY, tags={"gtm"})
@_safe
def get_gtm_workspace_diff(
    workspace_id: str, gtm_account_id: str = "", gtm_container_id: str = ""
) -> dict:
    """Show drafted-but-not-published changes in a GTM workspace.

    Returns the list of entities (tags, triggers, variables) added,
    modified, or deleted relative to the live published version, plus
    any merge conflicts. Common cause of "I edited a tag but nothing
    happened" — the workspace was never published. is_clean=true means
    no pending changes and no conflicts.

    Args:
        workspace_id: Numeric GTM workspace ID from list_gtm_workspaces.
        gtm_account_id: Numeric GTM account ID (see list_gtm_accounts). Empty
            uses gtm.account_id from the config.
        gtm_container_id: Numeric GTM container ID (see list_gtm_containers).
            Empty uses gtm.container_id from the config.
    """
    from trackproof.gtm.read import get_workspace_diff as _impl

    gtm_account_id, gtm_container_id = _gtm_defaults(
        gtm_account_id, gtm_container_id
    )

    return _impl(
        current_config(),
        account_id=gtm_account_id,
        container_id=gtm_container_id,
        workspace_id=workspace_id,
    )


@_tool(title="Tag Manager version history", annotations=_READONLY, tags={"gtm"})
@_safe
def list_gtm_versions(
    gtm_account_id: str = "", gtm_container_id: str = "", page_size: int = 50
) -> dict:
    """List GTM container version headers (newest first).

    Version headers include version_id, name, archived flag and entity
    counts. The Tag Manager API returns no creation or publish time and no
    author for a version, and does not mark which versions were published;
    get_gtm_version returns a version's notes and get_gtm_version_diff what
    changed between two versions.

    Args:
        gtm_account_id: Numeric GTM account ID (see list_gtm_accounts). Empty
            uses gtm.account_id from the config.
        gtm_container_id: Numeric GTM container ID (see list_gtm_containers).
            Empty uses gtm.container_id from the config.
        page_size: Maximum number of version headers returned (newest first).
    """
    from trackproof.gtm.read import list_versions as _impl

    gtm_account_id, gtm_container_id = _gtm_defaults(
        gtm_account_id, gtm_container_id
    )

    return _impl(
        current_config(),
        account_id=gtm_account_id,
        container_id=gtm_container_id,
        page_size=page_size,
    )


@_tool(title="Tag Manager version details", annotations=_READONLY, tags={"gtm"})
@_safe
def get_gtm_version(
    container_version_id: str, gtm_account_id: str = "", gtm_container_id: str = ""
) -> dict:
    """Get metadata + entity counts for a single GTM container version.

    Returns name, description (the version notes), fingerprint, and lists of
    tag/trigger/variable names at that point in time. The API returns no
    timestamps or author for a version.

    Args:
        container_version_id: Numeric container version ID from
            list_gtm_versions.
        gtm_account_id: Numeric GTM account ID (see list_gtm_accounts). Empty
            uses gtm.account_id from the config.
        gtm_container_id: Numeric GTM container ID (see list_gtm_containers).
            Empty uses gtm.container_id from the config.
    """
    from trackproof.gtm.read import get_version as _impl

    gtm_account_id, gtm_container_id = _gtm_defaults(
        gtm_account_id, gtm_container_id
    )

    return _impl(
        current_config(),
        account_id=gtm_account_id,
        container_id=gtm_container_id,
        container_version_id=container_version_id,
    )


@_tool(title="Tag Manager version diff", annotations=_READONLY, tags={"gtm"})
@_safe
def get_gtm_version_diff(
    from_version_id: str = "",
    to_version_id: str = "",
    gtm_account_id: str = "",
    gtm_container_id: str = "",
) -> dict:
    """Compare two GTM container versions: what a publish changed.

    Returns added, removed and changed tags, triggers and variables (with
    names, types and the changed fields; parameters and trigger conditions
    are diffed key by key), plus built-in variables enabled or disabled. By
    default compares the live version with the version created before it.
    The Tag Manager API does not mark which versions were published, so that
    default "before" version may never have been live. Makes two or three
    Tag Manager API calls.

    Args:
        from_version_id: Older version ID (see list_gtm_versions). Empty uses
            the newest non-archived version created before to_version_id.
        to_version_id: Newer version ID. Empty uses the live (published)
            version.
        gtm_account_id: Numeric GTM account ID (see list_gtm_accounts). Empty
            uses gtm.account_id from the config.
        gtm_container_id: Numeric GTM container ID (see list_gtm_containers).
            Empty uses gtm.container_id from the config.
    """
    from trackproof.gtm.read import diff_versions as _impl

    gtm_account_id, gtm_container_id = _gtm_defaults(
        gtm_account_id, gtm_container_id
    )

    return _impl(
        current_config(),
        account_id=gtm_account_id,
        container_id=gtm_container_id,
        from_version_id=from_version_id,
        to_version_id=to_version_id,
    )


def register(register_tool, safe):
    return _pending.register(register_tool, safe)

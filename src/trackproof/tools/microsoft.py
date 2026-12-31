"""Microsoft Advertising Tools — extracted from server.py."""

def current_config():
    from trackproof import server

    return server.current_config()


from trackproof.tools.common import (
    _READONLY,
    _WRITE,
    _DESTRUCTIVE,
    _StrList,
    _StrListOpt,
    _DictListOpt,
    _StrOrDictListOpt,
    PendingTools,
)

_pending = PendingTools()
_tool = _pending.tool
_safe = _pending.safe

# Another ad platform (REST API v13). ``ad_account_id`` falls back to
# microsoft_ads.ad_account_id; the CustomerId header comes from
# microsoft_ads.customer_id or the account's manager.


def _microsoft_ads_configured() -> bool:
    """Set up here: the config names a developer token or an app."""
    cfg = current_config().microsoft_ads
    return bool(cfg.developer_token or cfg.client_id)



@_tool(title="List Microsoft Advertising accounts", annotations=_READONLY, tags={"microsoft_ads"})
@_safe
def list_microsoft_ads_accounts() -> dict:
    """List the Microsoft Advertising (Bing) ad accounts the signed-in user can reach.

    Returns the user, their customers (manager accounts) with roles, and per
    ad account the ad_account_id, customer_id, name, number, currency, time
    zone and status that the other Microsoft tools take.
    """
    from trackproof.microsoft_ads.read import list_microsoft_ads_accounts as _impl

    return _impl(current_config())


@_tool(title="Microsoft Advertising campaigns", annotations=_READONLY, tags={"microsoft_ads"})
@_safe
def get_microsoft_campaigns(ad_account_id: str = "", include_targeting: bool = True) -> dict:
    """List Microsoft Advertising campaigns with status, daily budget, bidding, languages and location targeting.

    Location targeting lists the included and excluded locations and the
    location intent (people in the area, or also people searching about it).
    Insights flag an inactive account, budget-paused or suspended campaigns,
    campaigns without locations, intent that reaches beyond the area, and
    shared budgets.

    Args:
        ad_account_id: Microsoft ad account id (from list_microsoft_ads_accounts).
            Empty uses microsoft_ads.ad_account_id from the config.
        include_targeting: Read each campaign's location criteria (three
            calls per campaign); default true.
    """
    from trackproof.microsoft_ads.read import get_microsoft_campaigns as _impl

    return _impl(current_config(), ad_account_id=ad_account_id, include_targeting=include_targeting)


@_tool(title="Microsoft Advertising ad groups", annotations=_READONLY, tags={"microsoft_ads"})
@_safe
def get_microsoft_ad_groups(ad_account_id: str = "", campaign_id: str = "") -> dict:
    """List Microsoft Advertising ad groups with bid, network, language, dates and campaign status.

    Insights flag ad groups that also run on syndicated search partners,
    ad groups that can show on the Microsoft Audience Network, and expired
    ad groups.

    Args:
        ad_account_id: Microsoft ad account id. Empty uses the config default.
        campaign_id: Campaign id (from get_microsoft_campaigns); empty means
            every campaign.
    """
    from trackproof.microsoft_ads.read import get_microsoft_ad_groups as _impl

    return _impl(current_config(), ad_account_id=ad_account_id, campaign_id=campaign_id)


@_tool(title="Microsoft Advertising keywords", annotations=_READONLY, tags={"microsoft_ads"})
@_safe
def get_microsoft_keywords(ad_account_id: str = "", campaign_id: str = "", ad_group_id: str = "") -> dict:
    """List Microsoft Advertising keywords with match type, bid, status and editorial review, plus the status of their ad group and campaign.

    Insights flag disapproved keywords and active broad-match keywords in
    campaigns without conversion-based bidding (manual bids or Maximize Clicks).
    A large account is read in parts: `truncated` with `not_read` names the
    campaigns to ask for next.

    Args:
        ad_account_id: Microsoft ad account id. Empty uses the config default.
        campaign_id: Limit to one campaign; empty means every campaign.
        ad_group_id: Limit to one ad group; empty means every ad group.
    """
    from trackproof.microsoft_ads.read import get_microsoft_keywords as _impl

    return _impl(current_config(), ad_account_id=ad_account_id, campaign_id=campaign_id,
                 ad_group_id=ad_group_id)


@_tool(title="Microsoft Advertising ads", annotations=_READONLY, tags={"microsoft_ads"})
@_safe
def get_microsoft_ads(ad_account_id: str = "", campaign_id: str = "", ad_group_id: str = "") -> dict:
    """List Microsoft Advertising ads with headlines, descriptions, paths, final URLs, status and editorial review.

    Insights flag disapproved ads and ad groups without an active ad. A large
    account is read in parts: `truncated` with `not_read` names the campaigns
    to ask for next.

    Args:
        ad_account_id: Microsoft ad account id. Empty uses the config default.
        campaign_id: Limit to one campaign; empty means every campaign.
        ad_group_id: Limit to one ad group; empty means every ad group.
    """
    from trackproof.microsoft_ads.read import get_microsoft_ads as _impl

    return _impl(current_config(), ad_account_id=ad_account_id, campaign_id=campaign_id,
                 ad_group_id=ad_group_id)


@_tool(title="Microsoft Advertising performance", annotations=_READONLY, tags={"microsoft_ads"})
@_safe
def get_microsoft_performance(
    ad_account_id: str = "",
    level: str = "campaign",
    date_range_start: str = "",
    date_range_end: str = "",
    breakdown: str = "",
    campaign_id: str = "",
    compact: bool = False,
) -> dict:
    """Microsoft Advertising performance: spend, impressions, clicks, CTR, CPC, conversions, CPA, revenue, impression share.

    Rows per entity for the chosen level with the status of each level,
    totals and insights (zero-conversion spenders, converters losing
    impressions to budget, spend under paused levels). Campaign and ad
    group rows without a breakdown include impression share and the share
    lost to budget and to rank. Built from a Microsoft report, which takes a
    few seconds.

    Args:
        ad_account_id: Microsoft ad account id. Empty uses the config default.
        level: "account", "campaign" (default), "ad_group", "keyword" or "ad".
        date_range_start: First day, YYYY-MM-DD, account time zone. Empty
            means 29 days before date_range_end.
        date_range_end: Last day (inclusive). Empty means yesterday.
        breakdown: Optional "date" (daily rows) or "device".
        campaign_id: Limit to one campaign; empty means the whole account.
        compact: Totals, top 10 rows by spend and zero-conversion spenders
            instead of every row.
    """
    from trackproof.microsoft_ads.read import get_microsoft_performance as _impl

    return _impl(current_config(), ad_account_id=ad_account_id, level=level,
                 date_range_start=date_range_start, date_range_end=date_range_end,
                 breakdown=breakdown, campaign_id=campaign_id, compact=compact)


@_tool(title="Microsoft Advertising search terms", annotations=_READONLY, tags={"microsoft_ads"})
@_safe
def get_microsoft_search_terms(
    ad_account_id: str = "",
    date_range_start: str = "",
    date_range_end: str = "",
    campaign_id: str = "",
    min_clicks: int = 2,
    compact: bool = False,
) -> dict:
    """Microsoft Advertising search terms: what people typed, the keyword and match type it matched, clicks, spend and conversions.

    Insights name terms with clicks and no conversion (negative keyword
    candidates) and exact/phrase keywords matching broadly as close
    variants. compact returns the top 25 terms by spend, the waste
    candidates and the top converters.

    Args:
        ad_account_id: Microsoft ad account id. Empty uses the config default.
        date_range_start: First day, YYYY-MM-DD. Empty means 29 days before
            date_range_end.
        date_range_end: Last day (inclusive). Empty means yesterday.
        campaign_id: Limit to one campaign; empty means the whole account.
        min_clicks: Clicks from which a term without conversions counts as a
            waste candidate (default 2).
        compact: Summary instead of every term.
    """
    from trackproof.microsoft_ads.read import get_microsoft_search_terms as _impl

    return _impl(current_config(), ad_account_id=ad_account_id, date_range_start=date_range_start,
                 date_range_end=date_range_end, campaign_id=campaign_id, min_clicks=min_clicks,
                 compact=compact)


@_tool(title="Microsoft Advertising location report", annotations=_READONLY, tags={"microsoft_ads"})
@_safe
def get_microsoft_location_performance(
    ad_account_id: str = "",
    date_range_start: str = "",
    date_range_end: str = "",
    campaign_id: str = "",
    group_by: str = "city",
) -> dict:
    """Where Microsoft Advertising clicks and spend came from, split into people physically there and people searching about the place.

    Rows per location with impressions, clicks, spend and conversions, and
    the share of spend from 'location of interest' traffic (people elsewhere
    searching about the area), which a local service business usually does
    not want.

    Args:
        ad_account_id: Microsoft ad account id. Empty uses the config default.
        date_range_start: First day, YYYY-MM-DD. Empty means 29 days before
            date_range_end.
        date_range_end: Last day (inclusive). Empty means yesterday.
        campaign_id: Limit to one campaign; empty means the whole account.
        group_by: "city" (default), "metro", "state", "postal_code" or
            "most_specific".
    """
    from trackproof.microsoft_ads.read import get_microsoft_location_performance as _impl

    return _impl(current_config(), ad_account_id=ad_account_id, date_range_start=date_range_start,
                 date_range_end=date_range_end, campaign_id=campaign_id, group_by=group_by)


@_tool(title="Microsoft Advertising change history", annotations=_READONLY, tags={"microsoft_ads"})
@_safe
def get_microsoft_change_history(
    ad_account_id: str = "",
    date_range_start: str = "",
    date_range_end: str = "",
    campaign_id: str = "",
    item: str = "",
    how: str = "",
    changed_by: str = "",
    limit: int = 200,
) -> dict:
    """What changed in a Microsoft Advertising account, who changed it and with which tool, newest first.

    Each change has its time (account time zone), the user (an email; "Administrator"
    means Microsoft itself, e.g. an editorial review), the tool (API, web client,
    Editor, scripts, ...), the item and attribute, how (Added, Changed, Removed) and
    the old and new value. Counts by item, user, tool and day, and insights on
    budget, bid and status changes. The first stop for "what changed before the
    drop?". Changes appear about an hour after they are made.

    Built from Microsoft's change history report, which takes a few seconds:
    https://learn.microsoft.com/advertising/reporting-service/searchcampaignchangehistoryreportrequest

    Args:
        ad_account_id: Microsoft ad account id. Empty uses the config default.
        date_range_start: First day, YYYY-MM-DD. Empty means 29 days before the end.
        date_range_end: Last day (inclusive). Empty means today.
        campaign_id: Limit to one campaign; empty means the whole account.
        item: Only one kind: campaign, ad_group, ad, keyword, audience, extension,
            negative_keyword or account.
        how: Only added, changed or removed.
        changed_by: Only changes by users whose name or email contains this text.
        limit: How many changes to return, newest first (at most 2000).
    """
    from trackproof.microsoft_ads.history import get_microsoft_change_history as _impl

    return _impl(current_config(), ad_account_id=ad_account_id, date_range_start=date_range_start,
                 date_range_end=date_range_end, campaign_id=campaign_id, item=item, how=how,
                 changed_by=changed_by, limit=limit)


@_tool(title="Microsoft Advertising conversion setup audit", annotations=_READONLY, tags={"microsoft_ads"})
@_safe
def get_microsoft_conversion_setup(
    ad_account_id: str = "",
    date_range_start: str = "",
    date_range_end: str = "",
    min_clicks: int = 30,
) -> dict:
    """Audit Microsoft Advertising conversion tracking: UET tags, conversion goals, campaign goals and conversions against clicks.

    Returns a verdict (ok, needs attention, broken) with checks[]: a UET tag
    exists and is active; active goals exist, record conversions and count in
    Conversions (not only All conversions); campaign-level goals; campaigns
    with many clicks and no conversion. Also returns the tags, goals and
    per-campaign clicks and conversions.

    Args:
        ad_account_id: Microsoft ad account id. Empty uses the config default.
        date_range_start: First day of the activity window, YYYY-MM-DD.
        date_range_end: Last day (inclusive). Empty means yesterday.
        min_clicks: Clicks from which a campaign without conversions is
            flagged (default 30).
    """
    from trackproof.microsoft_ads.read import get_microsoft_conversion_setup as _impl

    return _impl(current_config(), ad_account_id=ad_account_id, date_range_start=date_range_start,
                 date_range_end=date_range_end, min_clicks=min_clicks)


@_tool(title="Draft a Microsoft Advertising campaign budget", annotations=_WRITE, tags={"microsoft_ads"})
@_safe
def update_microsoft_campaign_budget(ad_account_id: str = "", campaign_id: str = "", daily_budget: float = 0.0) -> dict:
    """Draft a new daily budget for a Microsoft Advertising campaign (preview only; nothing changes yet).

    Shows the current and new budget and the monthly maximum (30.4 × daily).
    Refuses campaigns on a shared budget and amounts above the configured
    safety cap (max_daily_budget). The returned plan_id is applied with
    confirm_and_apply; a dry run re-reads the campaign and sends nothing, and
    the apply refuses if the budget changed since the preview.

    Args:
        ad_account_id: Microsoft ad account id. Empty uses the config default.
        campaign_id: Campaign id (from get_microsoft_campaigns).
        daily_budget: New daily budget in the account currency.
    """
    from trackproof.microsoft_ads.write import draft_microsoft_campaign_budget as _impl

    return _impl(current_config(), ad_account_id=ad_account_id, campaign_id=campaign_id,
                 daily_budget=daily_budget)


@_tool(title="Draft pausing a Microsoft Advertising entity", annotations=_WRITE, tags={"microsoft_ads"})
@_safe
def pause_microsoft_entity(ad_account_id: str = "", entity_type: str = "", entity_id: str = "", parent_id: str = "") -> dict:
    """Draft pausing a Microsoft Advertising campaign, ad group, keyword or ad (preview only).

    The preview names the entity, its campaign and ad group, and its current
    status. The returned plan_id is applied with confirm_and_apply, which
    refuses if the status changed since the preview.

    Args:
        ad_account_id: Microsoft ad account id. Empty uses the config default.
        entity_type: "campaign", "ad_group", "keyword" or "ad".
        entity_id: The entity's id (from the read tools).
        parent_id: Optional: the campaign id of an ad group, or the ad group
            id of a keyword or ad, to find it faster.
    """
    from trackproof.microsoft_ads.write import draft_microsoft_status as _impl

    return _impl(current_config(), action="pause", ad_account_id=ad_account_id,
                 entity_type=entity_type, entity_id=entity_id, parent_id=parent_id)


@_tool(title="Draft enabling a Microsoft Advertising entity", annotations=_WRITE, tags={"microsoft_ads"})
@_safe
def enable_microsoft_entity(ad_account_id: str = "", entity_type: str = "", entity_id: str = "", parent_id: str = "") -> dict:
    """Draft enabling a paused Microsoft Advertising campaign, ad group, keyword or ad (preview only).

    Warnings name a paused parent or an editorial rejection that would still
    keep it from serving. The returned plan_id is applied with
    confirm_and_apply, which refuses if the status changed since the preview.

    Args:
        ad_account_id: Microsoft ad account id. Empty uses the config default.
        entity_type: "campaign", "ad_group", "keyword" or "ad".
        entity_id: The entity's id (from the read tools).
        parent_id: Optional: the campaign id of an ad group, or the ad group
            id of a keyword or ad, to find it faster.
    """
    from trackproof.microsoft_ads.write import draft_microsoft_status as _impl

    return _impl(current_config(), action="enable", ad_account_id=ad_account_id,
                 entity_type=entity_type, entity_id=entity_id, parent_id=parent_id)


@_tool(title="Search Microsoft Advertising locations", annotations=_READONLY, tags={"microsoft_ads"})
@_safe
def search_microsoft_locations(ad_account_id: str = "", query: str = "", location_type: str = "", limit: int = 20) -> dict:
    """Find Microsoft Advertising location ids (countries, states, metros, cities, postal codes) by name.

    Reads Microsoft's geographic location file (cached until Microsoft
    publishes a new version) and returns location_id, name, type and
    status, the ids the targeting and new-campaign tools take.

    Args:
        ad_account_id: Microsoft ad account id. Empty uses the config default.
        query: Name or postal code, e.g. "Chicago" or "60601".
        location_type: Optional filter such as "City", "Metro", "State" or "PostalCode".
        limit: Most results (1–100).
    """
    from trackproof.microsoft_ads.read import search_microsoft_locations as _impl

    return _impl(current_config(), ad_account_id=ad_account_id, query=query, location_type=location_type, limit=limit)


@_tool(title="Microsoft Advertising negative keywords", annotations=_READONLY, tags={"microsoft_ads"})
@_safe
def get_microsoft_negative_keywords(ad_account_id: str = "", campaign_id: str = "") -> dict:
    """List Microsoft Advertising negative keywords: those directly on campaigns and the shared negative keyword lists.

    Each list shows its keywords, the campaigns it is attached to and a
    remove_id per keyword; direct negatives also carry a remove_id.
    Insights flag direct negatives and lists attached to nothing.

    Args:
        ad_account_id: Microsoft ad account id. Empty uses the config default.
        campaign_id: Limit to one campaign and the lists attached to it.
    """
    from trackproof.microsoft_ads.manage import get_microsoft_negative_keywords as _impl

    return _impl(current_config(), ad_account_id=ad_account_id, campaign_id=campaign_id)


@_tool(title="Microsoft Advertising ad extensions", annotations=_READONLY, tags={"microsoft_ads"})
@_safe
def get_microsoft_ad_extensions(ad_account_id: str = "", campaign_id: str = "") -> dict:
    """List sitelinks, callouts, structured snippets, call and image extensions on Microsoft Advertising ad groups, campaigns and the account.

    Each row has the level (account, campaign or ad_group), type, content,
    final URLs, editorial status and the remove_id that unlinks it. Image
    rows add alt_text, display_text, layouts, media_ids and images: each
    image's media type, size and a url that opens the picture, so a photo
    can be checked before its link is removed. Insights flag campaigns
    without sitelinks, disapproved extensions and accounts without image
    extensions.

    Args:
        ad_account_id: Microsoft ad account id. Empty uses the config default.
        campaign_id: Limit to one campaign.
    """
    from trackproof.microsoft_ads.manage import get_microsoft_ad_extensions as _impl

    return _impl(current_config(), ad_account_id=ad_account_id, campaign_id=campaign_id)


@_tool(title="Draft Microsoft Advertising campaign settings", annotations=_WRITE, tags={"microsoft_ads"})
@_safe
def update_microsoft_campaign(
    ad_account_id: str = "",
    campaign_id: str = "",
    name: str = "",
    bidding_strategy: str = "",
    target_cpa: float | None = None,
    max_cpc: float | None = None,
    tracking_url_template: str | None = None,
    final_url_suffix: str | None = None,
) -> dict:
    """Draft Microsoft Advertising campaign setting changes: name, bid strategy and targets, tracking template, final URL suffix.

    Bid strategies: EnhancedCpc, MaxClicks, MaxConversions (with an optional
    target_cpa; TargetCpa is accepted and becomes MaxConversions, as Microsoft
    now does). Microsoft retired manual CPC for search campaigns and stores it
    as EnhancedCpc, so ManualCpc is drafted as EnhancedCpc with a note. Moving to a strategy that is not conversion-based
    (manual bids or MaxClicks) is refused while the campaign has active
    broad-match keywords, and moving to MaxConversions is refused while the
    account has no active conversion goal. The daily budget has its own
    tool, update_microsoft_campaign_budget. The returned plan_id is applied
    with confirm_and_apply, which refuses if a changed setting was edited
    after the preview.

    Args:
        ad_account_id: Microsoft ad account id. Empty uses the config default.
        campaign_id: Campaign id.
        name: New name (at most 128 characters, unique in the account).
        bidding_strategy: EnhancedCpc, MaxClicks or MaxConversions (ManualCpc becomes EnhancedCpc).
        target_cpa: Target cost per conversion for MaxConversions.
        max_cpc: Maximum CPC for MaxClicks / MaxConversions (only changes an existing cap).
        tracking_url_template: New template ({lpurl}...); "" removes it.
        final_url_suffix: New suffix (e.g. utm parameters); "" removes it.
    """
    from trackproof.microsoft_ads.manage import update_microsoft_campaign as _impl

    return _impl(current_config(), ad_account_id=ad_account_id, campaign_id=campaign_id, name=name,
                 bidding_strategy=bidding_strategy, target_cpa=target_cpa, max_cpc=max_cpc,
                 tracking_url_template=tracking_url_template, final_url_suffix=final_url_suffix)


@_tool(title="Draft Microsoft Advertising targeting changes", annotations=_WRITE, tags={"microsoft_ads"})
@_safe
def update_microsoft_campaign_targeting(
    ad_account_id: str = "",
    campaign_id: str = "",
    location_ids: _StrListOpt = None,
    excluded_location_ids: _StrListOpt = None,
    location_intent: str = "",
    ad_schedule: _DictListOpt = None,
) -> dict:
    """Draft Microsoft Advertising campaign targeting: included and excluded locations, location intent, ad schedule.

    Location lists are the full new sets; the preview shows what is added
    and removed. location_intent PeopleIn keeps ads to people in the
    locations. ad_schedule replaces every window ([] serves at all hours);
    the hours follow the account time zone, or each searcher's own when the
    campaign uses AdScheduleUseSearcherTimeZone (the preview says which), and
    a campaign's first schedule needs a double confirmation because it
    switches all other hours off.
    The returned plan_id is applied with confirm_and_apply, which refuses if
    the targeting changed after the preview.

    Args:
        ad_account_id: Microsoft ad account id. Empty uses the config default.
        campaign_id: Campaign id.
        location_ids: Full new list of included location ids (search_microsoft_locations); cannot be empty.
        excluded_location_ids: Full new list of excluded location ids.
        location_intent: PeopleIn or PeopleInOrSearchingForOrViewingPages.
        ad_schedule: Windows like {"day_of_week": "Monday", "start_hour": 8, "end_hour": 17,
            "start_minute": 0, "end_minute": 0} (minutes 0/15/30/45).
    """
    from trackproof.microsoft_ads.manage import update_microsoft_campaign_targeting as _impl

    return _impl(current_config(), ad_account_id=ad_account_id, campaign_id=campaign_id, location_ids=location_ids,
                 excluded_location_ids=excluded_location_ids, location_intent=location_intent, ad_schedule=ad_schedule)


@_tool(title="Microsoft Advertising bid adjustments", annotations=_READONLY, tags={"microsoft_ads"})
@_safe
def get_microsoft_bid_adjustments(ad_account_id: str = "", campaign_id: str = "") -> dict:
    """A Microsoft Advertising campaign's bid adjustments for devices, targeted locations and ad schedule windows.

    Each entry carries adjustment_pct (20 is +20%, -30 is -30%, 0 is none,
    -100 on a device means no ads there) and the id draft_microsoft_bid_adjustments
    takes (device name, location_id, schedule_id). insights say when the
    campaign has no device settings yet and when its bid strategy sets bids
    itself, where Microsoft's documentation does not say whether the
    adjustments are used.

    Reads the campaign's target criteria through the Microsoft Advertising API:
    https://learn.microsoft.com/advertising/campaign-management-service/bidmultiplier

    Args:
        ad_account_id: Microsoft ad account id. Empty uses the config default.
        campaign_id: Campaign id.
    """
    from trackproof.microsoft_ads.manage import get_microsoft_bid_adjustments as _impl

    return _impl(current_config(), ad_account_id=ad_account_id, campaign_id=campaign_id)


@_tool(title="Draft Microsoft Advertising bid adjustments", annotations=_WRITE, tags={"microsoft_ads"})
@_safe
def draft_microsoft_bid_adjustments(ad_account_id: str = "", campaign_id: str = "", adjustments: _DictListOpt = None) -> dict:
    """Draft bid adjustments for a Microsoft Advertising campaign's devices, locations or ad schedule windows (preview only).

    An adjustment raises or lowers bids for one device, one targeted location
    or one schedule window: device -100 to 900 percent, location and schedule
    -90 to 900. A device at -100 gets no ads at all, which needs a double
    confirmation; setting all three devices to -100 is refused. A raise above
    safety.max_bid_increase_pct in one step is refused. Microsoft adds device
    settings only as a set of three, so a campaign without them gets all three
    (0 for the ones not named). The returned plan_id is applied with
    confirm_and_apply, which refuses if the adjustments changed after the preview.

    Changes the campaign's target criteria through the Microsoft Advertising API:
    https://learn.microsoft.com/advertising/campaign-management-service/bidmultiplier

    Args:
        ad_account_id: Microsoft ad account id. Empty uses the config default.
        campaign_id: Campaign id.
        adjustments: List of objects, each naming one target and its adjustment_pct:
            {"device": "Smartphones", "adjustment_pct": -20} (Computers, Smartphones, Tablets),
            {"location_id": "190", "adjustment_pct": 15} (a location the campaign targets) or
            {"schedule_id": "...", "adjustment_pct": 20} (a window from get_microsoft_bid_adjustments).
            0 removes an adjustment.
    """
    from trackproof.microsoft_ads.manage import draft_microsoft_bid_adjustments as _impl

    return _impl(current_config(), ad_account_id=ad_account_id, campaign_id=campaign_id, adjustments=adjustments)


@_tool(title="Microsoft Advertising audiences", annotations=_READONLY, tags={"microsoft_ads"})
@_safe
def get_microsoft_audiences(ad_account_id: str = "") -> dict:
    """The Microsoft Advertising account's own audiences and its UET tags.

    Remarketing lists (with their rule, UET tag and tag status), custom and
    customer lists, similar and combined lists, each with search and
    Audience Network size. insights flag a missing or inactive UET tag and
    lists below the 1,000 members Microsoft needs before it serves them.
    Microsoft's own in-market audiences are not listed; search_microsoft_audiences
    finds them by name.

    Reads audiences and UET tags through the Microsoft Advertising API:
    https://learn.microsoft.com/advertising/campaign-management-service/getaudiencesbyids

    Args:
        ad_account_id: Microsoft ad account id. Empty uses the config default.
    """
    from trackproof.microsoft_ads.manage import get_microsoft_audiences as _impl

    return _impl(current_config(), ad_account_id=ad_account_id)


@_tool(title="Search Microsoft Advertising audiences", annotations=_READONLY, tags={"microsoft_ads"})
@_safe
def search_microsoft_audiences(ad_account_id: str = "", query: str = "", kind: str = "in_market", limit: int = 25) -> dict:
    """Find Microsoft Advertising audiences by name, with the audience_id to attach.

    kind in_market searches Microsoft's predefined in-market audiences
    (English category paths such as "/Software/Business & Productivity
    Software"), own the account's lists, all both. Largest first.

    Reads audiences through the Microsoft Advertising API:
    https://learn.microsoft.com/advertising/campaign-management-service/getaudiencesbyids

    Args:
        ad_account_id: Microsoft ad account id. Empty uses the config default.
        query: Text the name contains, case-insensitive (English).
        kind: in_market (default), own or all.
        limit: How many to return, 1 to 100.
    """
    from trackproof.microsoft_ads.manage import search_microsoft_audiences as _impl

    return _impl(current_config(), ad_account_id=ad_account_id, query=query, kind=kind, limit=limit)


@_tool(title="Microsoft Advertising audience targeting", annotations=_READONLY, tags={"microsoft_ads"})
@_safe
def get_microsoft_audience_targeting(ad_account_id: str = "", campaign_id: str = "", ad_group_id: str = "") -> dict:
    """Audiences attached to a Microsoft Advertising campaign or ad group, with bid adjustments and exclusions.

    For an ad group the campaign's audiences are listed too (exclusions at
    both levels add up), and audience_mode says whether the ad group is bid
    only (Microsoft's default: everyone sees the ads, audiences change bids)
    or target and bid (only the audiences see the ads).

    Reads audience criteria through the Microsoft Advertising API:
    https://learn.microsoft.com/advertising/campaign-management-service/audiencecriterion

    Args:
        ad_account_id: Microsoft ad account id. Empty uses the config default.
        campaign_id: Campaign id (or pass ad_group_id).
        ad_group_id: Ad group id (or pass campaign_id).
    """
    from trackproof.microsoft_ads.manage import get_microsoft_audience_targeting as _impl

    return _impl(current_config(), ad_account_id=ad_account_id, campaign_id=campaign_id, ad_group_id=ad_group_id)


@_tool(title="Draft a Microsoft Advertising remarketing list", annotations=_WRITE, tags={"microsoft_ads"})
@_safe
def draft_microsoft_remarketing_list(
    ad_account_id: str = "",
    name: str = "",
    url_contains: _StrListOpt = None,
    exclude_url_contains: _StrListOpt = None,
    custom_event_action: str = "",
    custom_event_category: str = "",
    custom_event_label: str = "",
    membership_days: int = 30,
    tag_id: str = "",
    description: str = "",
) -> dict:
    """Draft a Microsoft Advertising remarketing list filled by the account's UET tag (preview only).

    Either page visitors (url_contains: any of these, optionally minus
    exclude_url_contains, e.g. visited /pricing but not /signup/thanks) or a
    custom UET event (custom_event_action, _category, _label, each Equals).
    The list fills from now on, serves from 1,000 members, and only counts
    visitors the UET tag sees. The returned plan_id is applied with
    confirm_and_apply; attach the list with draft_microsoft_audience_attachment.

    Creates the list through the Microsoft Advertising API:
    https://learn.microsoft.com/advertising/campaign-management-service/remarketinglist

    Args:
        ad_account_id: Microsoft ad account id. Empty uses the config default.
        name: List name (at most 128 characters, unique among the account's lists).
        url_contains: Page address parts; a visitor of any of them joins.
        exclude_url_contains: Page address parts whose visitors are left out.
        custom_event_action: UET custom event action to match.
        custom_event_category: UET custom event category to match.
        custom_event_label: UET custom event label to match.
        membership_days: How long a visitor stays on the list, 1 to 180 (default 30).
        tag_id: UET tag id; needed only when the account has several.
        description: Optional note.
    """
    from trackproof.microsoft_ads.manage import draft_microsoft_remarketing_list as _impl

    return _impl(current_config(), ad_account_id=ad_account_id, name=name, url_contains=url_contains,
                 exclude_url_contains=exclude_url_contains, custom_event_action=custom_event_action,
                 custom_event_category=custom_event_category, custom_event_label=custom_event_label,
                 membership_days=membership_days, tag_id=tag_id, description=description)


@_tool(title="Draft Microsoft Advertising audience changes", annotations=_WRITE, tags={"microsoft_ads"})
@_safe
def draft_microsoft_audience_attachment(
    ad_account_id: str = "",
    campaign_id: str = "",
    ad_group_id: str = "",
    audience_ids: _StrListOpt = None,
    action: str = "attach",
    bid_adjustment_pct: float = 0,
    mode: str = "",
) -> dict:
    """Draft attaching, excluding or detaching audiences on a Microsoft Advertising campaign or ad group (preview only).

    attach adds the audiences with one bid adjustment (-90 to 900; again on
    an attached audience changes its adjustment), exclude keeps their
    members from the ads, detach removes them. Microsoft allows attached
    audiences on the campaign or on its ad groups, not both. mode (ad groups
    only): bid_only keeps the ads open to everyone, target_and_bid limits them
    to the attached audiences and needs a double confirmation. The returned
    plan_id is applied with confirm_and_apply, which refuses if the
    audiences changed after the preview.

    Changes audience criteria through the Microsoft Advertising API:
    https://learn.microsoft.com/advertising/campaign-management-service/audiencecriterion

    Args:
        ad_account_id: Microsoft ad account id. Empty uses the config default.
        campaign_id: Campaign id (or pass ad_group_id).
        ad_group_id: Ad group id (or pass campaign_id).
        audience_ids: Audience ids from get_microsoft_audiences or search_microsoft_audiences.
        action: attach (default), exclude or detach.
        bid_adjustment_pct: Bid adjustment for attach, e.g. 20 for +20%.
        mode: bid_only or target_and_bid (ad group only); empty leaves it.
    """
    from trackproof.microsoft_ads.manage import draft_microsoft_audience_attachment as _impl

    return _impl(current_config(), ad_account_id=ad_account_id, campaign_id=campaign_id, ad_group_id=ad_group_id,
                 audience_ids=audience_ids, action=action, bid_adjustment_pct=bid_adjustment_pct, mode=mode)


@_tool(title="Draft a Microsoft Advertising campaign", annotations=_WRITE, tags={"microsoft_ads"})
@_safe
def draft_microsoft_campaign(
    ad_account_id: str = "",
    name: str = "",
    daily_budget: float = 0.0,
    bidding_strategy: str = "MaxConversions",
    target_cpa: float | None = None,
    languages: _StrListOpt = None,
    location_ids: _StrListOpt = None,
    excluded_location_ids: _StrListOpt = None,
    location_intent: str = "PeopleIn",
    tracking_url_template: str = "",
    final_url_suffix: str = "",
) -> dict:
    """Draft a new Microsoft Advertising Search campaign, created PAUSED with its locations (preview only).

    Requires a daily budget (capped by max_daily_budget), languages and
    included locations (languages=["All"] is refused). Defaults to
    MaxConversions and PeopleIn; MaxConversions is refused while no active
    conversion goal counts toward Conversions, because Microsoft refuses the
    campaign then (pass MaxClicks or EnhancedCpc; Microsoft stores manual CPC as
    EnhancedCpc, so ManualCpc is drafted as EnhancedCpc). The apply creates the
    campaign, then its location criteria, and names what was created if the
    second step fails. The returned plan_id is applied with confirm_and_apply.

    Args:
        ad_account_id: Microsoft ad account id. Empty uses the config default.
        name: Campaign name (unique, at most 128 characters).
        daily_budget: Daily budget in the account currency.
        bidding_strategy: MaxConversions (default), MaxClicks or EnhancedCpc (ManualCpc becomes EnhancedCpc).
        target_cpa: Optional target cost per conversion.
        languages: Ad languages, e.g. ["English"].
        location_ids: Included location ids (search_microsoft_locations).
        excluded_location_ids: Excluded location ids.
        location_intent: PeopleIn (default) or PeopleInOrSearchingForOrViewingPages.
        tracking_url_template: Optional tracking template.
        final_url_suffix: Optional final URL suffix (e.g. utm parameters).
    """
    from trackproof.microsoft_ads.manage import draft_microsoft_campaign as _impl

    return _impl(current_config(), ad_account_id=ad_account_id, name=name, daily_budget=daily_budget,
                 bidding_strategy=bidding_strategy, target_cpa=target_cpa, languages=languages,
                 location_ids=location_ids, excluded_location_ids=excluded_location_ids,
                 location_intent=location_intent, tracking_url_template=tracking_url_template,
                 final_url_suffix=final_url_suffix)


@_tool(title="Draft a Microsoft Advertising ad group", annotations=_WRITE, tags={"microsoft_ads"})
@_safe
def draft_microsoft_ad_group(
    ad_account_id: str = "",
    campaign_id: str = "",
    name: str = "",
    cpc_bid: float | None = None,
    network: str = "OwnedAndOperatedOnly",
    keywords: _StrOrDictListOpt = None,
) -> dict:
    """Draft a new Microsoft Advertising ad group, optionally with keywords (preview only).

    The ad group is created active but serves only once one of its ads (new
    ads are paused) is enabled. Manual-bid campaigns need cpc_bid; broad
    match is refused unless the campaign uses conversion-based bidding
    (MaxConversions, MaxConversionValue or a target CPA/ROAS). network
    OwnedAndOperatedOnly (default) keeps ads off syndicated partner sites.
    The returned plan_id is applied with confirm_and_apply.

    Args:
        ad_account_id: Microsoft ad account id. Empty uses the config default.
        campaign_id: Parent campaign id.
        name: Ad group name (unique in the campaign).
        cpc_bid: Default max CPC in the account currency.
        network: OwnedAndOperatedOnly or OwnedAndOperatedAndSyndicatedSearch.
        keywords: Keywords as text or {"text", "match_type": Exact|Phrase|Broad, "bid"}; text defaults to Phrase.
    """
    from trackproof.microsoft_ads.manage import draft_microsoft_ad_group as _impl

    return _impl(current_config(), ad_account_id=ad_account_id, campaign_id=campaign_id, name=name,
                 cpc_bid=cpc_bid, network=network, keywords=keywords)


@_tool(title="Draft Microsoft Advertising ad group changes", annotations=_WRITE, tags={"microsoft_ads"})
@_safe
def update_microsoft_ad_group(
    ad_account_id: str = "",
    ad_group_id: str = "",
    name: str = "",
    cpc_bid: float | None = None,
    network: str = "",
    audience_ads_bid_adjustment: int | None = None,
) -> dict:
    """Draft Microsoft Advertising ad group changes: name, default bid, search network, Audience Network adjustment.

    A bid raise is capped by max_bid_increase_pct. audience_ads_bid_adjustment
    -100 keeps the ad group off the Microsoft Audience Network. The returned
    plan_id is applied with confirm_and_apply, which refuses if a changed
    setting was edited after the preview.

    Args:
        ad_account_id: Microsoft ad account id. Empty uses the config default.
        ad_group_id: Ad group id.
        name: New name.
        cpc_bid: New default max CPC.
        network: OwnedAndOperatedOnly or OwnedAndOperatedAndSyndicatedSearch.
        audience_ads_bid_adjustment: -100 (off) to 900 percent.
    """
    from trackproof.microsoft_ads.manage import update_microsoft_ad_group as _impl

    return _impl(current_config(), ad_account_id=ad_account_id, ad_group_id=ad_group_id, name=name,
                 cpc_bid=cpc_bid, network=network, audience_ads_bid_adjustment=audience_ads_bid_adjustment)


@_tool(title="Draft Microsoft Advertising keywords", annotations=_WRITE, tags={"microsoft_ads"})
@_safe
def draft_microsoft_keywords(ad_account_id: str = "", ad_group_id: str = "", keywords: _StrOrDictListOpt = None) -> dict:
    """Draft adding keywords to a Microsoft Advertising ad group (preview only).

    Keywords already in the ad group are skipped; broad match is refused
    unless the campaign uses conversion-based bidding (MaxConversions,
    MaxConversionValue or a target CPA/ROAS). The returned plan_id is
    applied with confirm_and_apply.

    Args:
        ad_account_id: Microsoft ad account id. Empty uses the config default.
        ad_group_id: Ad group id.
        keywords: Text or {"text", "match_type": Exact|Phrase|Broad, "bid"}; text defaults to Phrase.
    """
    from trackproof.microsoft_ads.manage import draft_microsoft_keywords as _impl

    return _impl(current_config(), ad_account_id=ad_account_id, ad_group_id=ad_group_id, keywords=keywords)


@_tool(title="Draft Microsoft Advertising keyword bids", annotations=_WRITE, tags={"microsoft_ads"})
@_safe
def update_microsoft_keyword_bids(ad_account_id: str = "", ad_group_id: str = "", bids: _DictListOpt = None) -> dict:
    """Draft keyword bid changes in one Microsoft Advertising ad group (preview only).

    Each raise is capped by max_bid_increase_pct against the keyword's
    current bid (or the ad group default). A null bid removes the keyword's
    own bid so the ad group default applies. The returned plan_id is applied
    with confirm_and_apply, which refuses if a bid changed after the preview.

    Args:
        ad_account_id: Microsoft ad account id. Empty uses the config default.
        ad_group_id: Ad group id.
        bids: [{"keyword_id", "bid"}].
    """
    from trackproof.microsoft_ads.manage import update_microsoft_keyword_bids as _impl

    return _impl(current_config(), ad_account_id=ad_account_id, ad_group_id=ad_group_id, bids=bids)


@_tool(title="Draft Microsoft Advertising negative keywords", annotations=_WRITE, tags={"microsoft_ads"})
@_safe
def add_microsoft_negative_keywords(
    ad_account_id: str = "",
    campaign_id: str = "",
    ad_group_id: str = "",
    keywords: _StrListOpt = None,
    match_type: str = "Phrase",
) -> dict:
    """Draft negative keywords directly on one Microsoft Advertising campaign or ad group (preview only).

    Negatives already there are skipped, and the preview names active
    keywords they would block. A shared list (propose_microsoft_negative_keyword_list)
    is the reusable alternative. The returned plan_id is applied with
    confirm_and_apply.

    Args:
        ad_account_id: Microsoft ad account id. Empty uses the config default.
        campaign_id: Campaign id (or ad_group_id, not both).
        ad_group_id: Ad group id.
        keywords: Negative keyword texts.
        match_type: Phrase (default) or Exact.
    """
    from trackproof.microsoft_ads.manage import add_microsoft_negative_keywords as _impl

    return _impl(current_config(), ad_account_id=ad_account_id, campaign_id=campaign_id, ad_group_id=ad_group_id,
                 keywords=keywords, match_type=match_type)


@_tool(title="Draft a Microsoft Advertising negative keyword list", annotations=_WRITE, tags={"microsoft_ads"})
@_safe
def propose_microsoft_negative_keyword_list(
    ad_account_id: str = "",
    list_name: str = "",
    keywords: _StrListOpt = None,
    match_type: str = "Phrase",
    campaign_ids: _StrListOpt = None,
) -> dict:
    """Draft a new shared Microsoft Advertising negative keyword list and attach it to campaigns (preview only).

    Refuses a name that already exists (add_to_microsoft_negative_keyword_list
    appends to it) and campaigns already at Microsoft's 20-list limit; the
    preview names active keywords the negatives would block. The returned
    plan_id is applied with confirm_and_apply.

    Args:
        ad_account_id: Microsoft ad account id. Empty uses the config default.
        list_name: List name.
        keywords: Negative keyword texts (up to 5,000).
        match_type: Phrase (default) or Exact.
        campaign_ids: Campaigns to attach the list to.
    """
    from trackproof.microsoft_ads.manage import propose_microsoft_negative_keyword_list as _impl

    return _impl(current_config(), ad_account_id=ad_account_id, list_name=list_name, keywords=keywords,
                 match_type=match_type, campaign_ids=campaign_ids)


@_tool(title="Draft adding to a Microsoft Advertising negative list", annotations=_WRITE, tags={"microsoft_ads"})
@_safe
def add_to_microsoft_negative_keyword_list(
    ad_account_id: str = "", list_id: str = "", keywords: _StrListOpt = None, match_type: str = "Phrase",
) -> dict:
    """Draft appending negatives to an existing Microsoft Advertising negative keyword list (preview only).

    Items already in the list are skipped; the preview names active
    keywords in attached campaigns that the new negatives would block. The
    returned plan_id is applied with confirm_and_apply.

    Args:
        ad_account_id: Microsoft ad account id. Empty uses the config default.
        list_id: Shared list id (get_microsoft_negative_keywords).
        keywords: Negative keyword texts.
        match_type: Phrase (default) or Exact.
    """
    from trackproof.microsoft_ads.manage import add_to_microsoft_negative_keyword_list as _impl

    return _impl(current_config(), ad_account_id=ad_account_id, list_id=list_id, keywords=keywords, match_type=match_type)


@_tool(title="Draft attaching a Microsoft Advertising negative list", annotations=_WRITE, tags={"microsoft_ads"})
@_safe
def attach_microsoft_negative_keyword_list(ad_account_id: str = "", list_id: str = "", campaign_ids: _StrListOpt = None) -> dict:
    """Draft attaching a shared Microsoft Advertising negative keyword list to campaigns (preview only).

    Campaigns already attached are skipped. The returned plan_id is applied
    with confirm_and_apply.

    Args:
        ad_account_id: Microsoft ad account id. Empty uses the config default.
        list_id: Shared list id.
        campaign_ids: Campaign ids.
    """
    from trackproof.microsoft_ads.manage import attach_microsoft_negative_keyword_list as _impl

    return _impl(current_config(), ad_account_id=ad_account_id, list_id=list_id, campaign_ids=campaign_ids)


@_tool(title="Draft detaching a Microsoft Advertising negative list", annotations=_WRITE, tags={"microsoft_ads"})
@_safe
def detach_microsoft_negative_keyword_list(ad_account_id: str = "", list_id: str = "", campaign_ids: _StrListOpt = None) -> dict:
    """Draft detaching a shared Microsoft Advertising negative keyword list from campaigns; the list stays (preview only).

    The returned plan_id is applied with confirm_and_apply.

    Args:
        ad_account_id: Microsoft ad account id. Empty uses the config default.
        list_id: Shared list id.
        campaign_ids: Campaign ids.
    """
    from trackproof.microsoft_ads.manage import detach_microsoft_negative_keyword_list as _impl

    return _impl(current_config(), ad_account_id=ad_account_id, list_id=list_id, campaign_ids=campaign_ids)


@_tool(title="Draft a Microsoft Advertising responsive search ad", annotations=_WRITE, tags={"microsoft_ads"})
@_safe
def draft_microsoft_responsive_search_ad(
    ad_account_id: str = "",
    ad_group_id: str = "",
    headlines: _StrOrDictListOpt = None,
    descriptions: _StrOrDictListOpt = None,
    final_url: str = "",
    path1: str = "",
    path2: str = "",
) -> dict:
    """Draft a Microsoft Advertising responsive search ad, created PAUSED (preview only).

    Checks 3–15 headlines of at most 30 characters, 2–4 descriptions of at
    most 90, display paths of at most 15, pin slots that stay fillable and a
    reachable landing page. The returned plan_id is applied with
    confirm_and_apply; the dry run refuses an identical ad already in the
    ad group.

    Args:
        ad_account_id: Microsoft ad account id. Empty uses the config default.
        ad_group_id: Ad group id.
        headlines: Text or {"text", "pinned_field": HEADLINE_1|HEADLINE_2|HEADLINE_3}.
        descriptions: Text or {"text", "pinned_field": DESCRIPTION_1|DESCRIPTION_2}.
        final_url: Landing page.
        path1: First display path.
        path2: Second display path (needs path1).
    """
    from trackproof.microsoft_ads.manage import draft_microsoft_responsive_search_ad as _impl

    return _impl(current_config(), ad_account_id=ad_account_id, ad_group_id=ad_group_id, headlines=headlines,
                 descriptions=descriptions, final_url=final_url, path1=path1, path2=path2)


@_tool(title="Draft Microsoft Advertising responsive search ad changes", annotations=_WRITE, tags={"microsoft_ads"})
@_safe
def update_microsoft_responsive_search_ad(
    ad_account_id: str = "",
    ad_id: str = "",
    headlines: _StrOrDictListOpt = None,
    descriptions: _StrOrDictListOpt = None,
    final_url: str = "",
    path1: str | None = None,
    path2: str | None = None,
) -> dict:
    """Draft changes to a Microsoft Advertising responsive search ad (preview only).

    headlines or descriptions replace that whole list; paths "" remove
    them. Edited ads go back to editorial review. The returned plan_id is
    applied with confirm_and_apply, which refuses if the ad changed after
    the preview.

    Args:
        ad_account_id: Microsoft ad account id. Empty uses the config default.
        ad_id: Ad id.
        headlines: Full new list (text or {"text", "pinned_field"}).
        descriptions: Full new list.
        final_url: New landing page.
        path1: New first display path; "" removes it.
        path2: New second display path; "" removes it.
    """
    from trackproof.microsoft_ads.manage import update_microsoft_responsive_search_ad as _impl

    return _impl(current_config(), ad_account_id=ad_account_id, ad_id=ad_id, headlines=headlines,
                 descriptions=descriptions, final_url=final_url, path1=path1, path2=path2)


@_tool(title="Draft Microsoft Advertising sitelinks", annotations=_WRITE, tags={"microsoft_ads"})
@_safe
def draft_microsoft_sitelinks(ad_account_id: str = "", campaign_id: str = "", scope: str = "", sitelinks: _DictListOpt = None) -> dict:
    """Draft sitelinks for a Microsoft Advertising campaign or the account (preview only).

    Link text is at most 25 characters with descriptions (35 without);
    descriptions come in pairs of at most 35; every URL is checked.
    Sitelinks already linked are skipped. The returned plan_id is applied
    with confirm_and_apply.

    Args:
        ad_account_id: Microsoft ad account id. Empty uses the config default.
        campaign_id: Campaign id (or scope="account").
        scope: "account" links them to every campaign without its own.
        sitelinks: [{"link_text", "final_url", "description1", "description2"}].
    """
    from trackproof.microsoft_ads.manage import draft_microsoft_sitelinks as _impl

    return _impl(current_config(), ad_account_id=ad_account_id, campaign_id=campaign_id, scope=scope, sitelinks=sitelinks)


@_tool(title="Draft Microsoft Advertising callouts", annotations=_WRITE, tags={"microsoft_ads"})
@_safe
def draft_microsoft_callouts(ad_account_id: str = "", campaign_id: str = "", scope: str = "", callouts: _StrListOpt = None) -> dict:
    """Draft callouts (at most 25 characters each) for a Microsoft Advertising campaign or the account (preview only).

    Callouts already linked are skipped. The returned plan_id is applied
    with confirm_and_apply.

    Args:
        ad_account_id: Microsoft ad account id. Empty uses the config default.
        campaign_id: Campaign id (or scope="account").
        scope: "account" links them account-wide.
        callouts: Callout texts.
    """
    from trackproof.microsoft_ads.manage import draft_microsoft_callouts as _impl

    return _impl(current_config(), ad_account_id=ad_account_id, campaign_id=campaign_id, scope=scope, callouts=callouts)


@_tool(title="Draft a Microsoft Advertising structured snippet", annotations=_WRITE, tags={"microsoft_ads"})
@_safe
def draft_microsoft_structured_snippet(
    ad_account_id: str = "", campaign_id: str = "", scope: str = "", header: str = "", values: _StrListOpt = None,
) -> dict:
    """Draft a structured snippet (a header and 3–10 values) for a Microsoft Advertising campaign or the account (preview only).

    The returned plan_id is applied with confirm_and_apply.

    Args:
        ad_account_id: Microsoft ad account id. Empty uses the config default.
        campaign_id: Campaign id (or scope="account").
        scope: "account" links it account-wide.
        header: Microsoft header such as Services, Brands, Types.
        values: 3–10 values of at most 25 characters.
    """
    from trackproof.microsoft_ads.manage import draft_microsoft_structured_snippet as _impl

    return _impl(current_config(), ad_account_id=ad_account_id, campaign_id=campaign_id, scope=scope, header=header, values=values)


@_tool(title="Draft a Microsoft Advertising call extension", annotations=_WRITE, tags={"microsoft_ads"})
@_safe
def draft_microsoft_call_extension(ad_account_id: str = "", campaign_id: str = "", phone_number: str = "", country_code: str = "") -> dict:
    """Draft a call extension (phone number shown with the ads) for one Microsoft Advertising campaign (preview only).

    Microsoft allows one per campaign; a campaign that already has one is
    refused. The returned plan_id is applied with confirm_and_apply.

    Args:
        ad_account_id: Microsoft ad account id. Empty uses the config default.
        campaign_id: Campaign id.
        phone_number: The number to show (usually a call-tracking number).
        country_code: Two-letter country of the number, e.g. US.
    """
    from trackproof.microsoft_ads.manage import draft_microsoft_call_extension as _impl

    return _impl(current_config(), ad_account_id=ad_account_id, campaign_id=campaign_id, phone_number=phone_number,
                 country_code=country_code)


@_tool(title="Draft Microsoft Advertising image extensions", annotations=_WRITE, tags={"microsoft_ads"})
@_safe
def draft_microsoft_image_extension(
    ad_account_id: str = "",
    campaign_id: str = "",
    ad_group_id: str = "",
    scope: str = "",
    image_paths: _StrList = [],  # noqa: B006
    image_urls: _StrList = [],  # noqa: B006
    upload_ids: _StrList = [],  # noqa: B006
    alt_text: str = "",
    display_text: str = "",
    final_url: str = "",
) -> dict:
    """Draft image extensions (photos shown with Microsoft search ads) for a campaign, an ad group or the account (preview only).

    One image extension per image, up to 10 images. Each image is checked
    now against Microsoft's requirements: JPEG, PNG or non-animated GIF, at
    most 5 MB, a 1.91:1 aspect ratio (e.g. 1200x628), at least 703x368 and
    at most 2592 wide and 2048 high; a bad image is refused with the reason.
    Applying uploads the images to the account's media library, creates the
    extensions and links them; the dry run reads every image again and
    refuses one that changed. Image extensions can also take the ads into
    native placements on the Microsoft Audience Network. The returned
    plan_id is applied with confirm_and_apply.

    Args:
        ad_account_id: Microsoft ad account id. Empty uses the config default.
        campaign_id: Campaign id (or ad_group_id, or scope="account").
        ad_group_id: Ad group id (from get_microsoft_ad_groups).
        scope: "account" links them to the whole account.
        image_paths: Local image files on the machine running TrackProof.
        image_urls: Public http(s) image URLs; private or internal addresses
            are refused.
        upload_ids: Ids of uploaded images (up_..., from upload_images or
            list_uploads), for images without a public URL.
        alt_text: Required, at most 35 characters: describes the image for
            screen readers and shows on hover. Used for every image.
        display_text: Optional caption (at most 35 characters) shown under each
            image in the multi-image layout; passing it makes the extensions
            eligible for that layout too.
        final_url: Optional landing page for clicks on the image (checked);
            empty uses the ad's own final URL.
    """
    from trackproof.microsoft_ads.manage import draft_microsoft_image_extension as _impl

    return _impl(current_config(), ad_account_id=ad_account_id, campaign_id=campaign_id, ad_group_id=ad_group_id,
                 scope=scope, image_paths=image_paths, image_urls=image_urls, upload_ids=upload_ids,
                 alt_text=alt_text, display_text=display_text, final_url=final_url)


@_tool(title="Draft removing a Microsoft Advertising entity", annotations=_DESTRUCTIVE, tags={"microsoft_ads"})
@_safe
def remove_microsoft_entity(ad_account_id: str = "", entity_type: str = "", entity_id: str = "") -> dict:
    """Draft deleting a Microsoft Advertising entity: irreversible, double confirmation (preview only).

    Removes a campaign, ad group, ad or keyword by id, or (by the remove_id
    the read tools return) a direct negative keyword, a negative list item,
    a location or schedule criterion, or an extension link (account,
    campaign or ad group, image extensions included). A criterion is read
    and named first; the last targeted location is refused (the campaign
    would serve everywhere; update_microsoft_campaign_targeting replaces
    the whole list). Pausing keeps
    history and can be undone. The returned plan_id is applied with
    confirm_and_apply.

    Args:
        ad_account_id: Microsoft ad account id. Empty uses the config default.
        entity_type: campaign, ad_group, ad, keyword, negative_keyword,
            negative_list_item, campaign_criterion or extension_association.
        entity_id: The id, or the remove_id for the composite types.
    """
    from trackproof.microsoft_ads.manage import remove_microsoft_entity as _impl

    return _impl(current_config(), ad_account_id=ad_account_id, entity_type=entity_type, entity_id=entity_id)


def register(register_tool, safe):
    return _pending.register(register_tool, safe)

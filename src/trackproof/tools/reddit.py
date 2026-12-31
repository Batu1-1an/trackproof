"""Reddit Ads Tools — extracted from server.py."""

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
    PendingTools,
)

_pending = PendingTools()
_tool = _pending.tool
_safe = _pending.safe

# Second ad platform. Every tool takes ``ad_account_id`` (falls back to
# ``reddit.ad_account_id`` in the config); the name is deliberately not
# ``account_id`` so scope enforcement never confuses it with Merchant Center.


def _reddit_account(ad_account_id: str) -> str:
    return ad_account_id or current_config().reddit.ad_account_id


@_tool(title="List Reddit ad accounts", annotations=_READONLY, tags={"reddit"})
@_safe
def list_reddit_accounts() -> dict:
    """List Reddit businesses and ad accounts the connected Reddit user can access.

    Returns the Reddit username, the businesses, and per ad account the
    ad_account_id values (plus currency, time zone and approval state) that
    every other Reddit tool takes. Requires the Reddit Ads connection
    (trackproof init → Reddit step, or Settings → Reddit Ads in Cloud).
    """
    from trackproof.reddit.read import list_reddit_accounts as _impl

    return _impl(current_config())


@_tool(
    title="Reddit billing + posting profiles", annotations=_READONLY, tags={"reddit"}
)
@_safe
def list_reddit_funding_instruments(ad_account_id: str = "") -> dict:
    """Funding instruments (billing) and posting profiles of a Reddit ad account.

    Returns funding_instruments (funding_instrument_id, currency, is_servable,
    reasons_not_servable, credit limit and billable amount in account
    currency) and profiles (profile_id, username). draft_reddit_campaign needs
    a servable funding_instrument_id; draft_reddit_ad needs the profile_id
    that authors the post. Both come from here.

    Args:
        ad_account_id: Reddit ad account id (from list_reddit_accounts).
            Empty uses reddit.ad_account_id from the config.
    """
    from trackproof.reddit.read import list_reddit_funding_instruments as _impl

    return _impl(current_config(), ad_account_id=_reddit_account(ad_account_id))


@_tool(title="Reddit campaigns", annotations=_READONLY, tags={"reddit"})
@_safe
def get_reddit_campaigns(ad_account_id: str = "", include_archived: bool = False) -> dict:
    """List Reddit campaigns with status, objective, budget mode and bids.

    Returns the account currency, the campaigns, and insights for campaigns
    blocked by account state. Each campaign carries configured_status (what
    was set) and effective_status (what Reddit computes: PENDING_APPROVAL,
    REJECTED, PENDING_BILLING_INFO, ...). Money is in account currency.
    Budgets live on ad groups unless is_campaign_budget_optimization is true.

    Args:
        ad_account_id: Reddit ad account id (from list_reddit_accounts).
            Empty uses reddit.ad_account_id from the config.
        include_archived: Include ARCHIVED and DELETED campaigns, which are
            left out by default.
    """
    from trackproof.reddit.read import get_reddit_campaigns as _impl

    return _impl(
        current_config(),
        ad_account_id=_reddit_account(ad_account_id),
        include_archived=include_archived,
    )


@_tool(title="Reddit ad groups", annotations=_READONLY, tags={"reddit"})
@_safe
def get_reddit_ad_groups(ad_account_id: str = "", campaign_id: str = "") -> dict:
    """List Reddit ad groups (budget, bid, pixel, weekly schedule, targeting summary), optionally per campaign.

    Returns the account currency, the ad groups, and insights. Reddit
    requires conversion_pixel_id on every ad group; insights flag ad groups
    without one and name ad groups that run on a weekly schedule.

    Args:
        ad_account_id: Reddit ad account id (from list_reddit_accounts).
            Empty uses reddit.ad_account_id from the config.
        campaign_id: Reddit campaign id (from get_reddit_campaigns) to limit
            the list to; empty lists every ad group of the account.
    """
    from trackproof.reddit.read import get_reddit_ad_groups as _impl

    return _impl(
        current_config(),
        ad_account_id=_reddit_account(ad_account_id),
        campaign_id=campaign_id,
    )


@_tool(title="Reddit ads", annotations=_READONLY, tags={"reddit"})
@_safe
def get_reddit_ads(
    ad_account_id: str = "",
    ad_group_id: str = "",
    campaign_id: str = "",
    include_copy: bool = False,
) -> dict:
    """List Reddit ads with status, rejection_reason, post and click URL.

    Returns the ads and insights: insights flag REJECTED ads (policy review)
    and ads still PENDING_APPROVAL.

    Args:
        ad_account_id: Reddit ad account id (from list_reddit_accounts).
            Empty uses reddit.ad_account_id from the config.
        ad_group_id: Reddit ad group id (from get_reddit_ad_groups) to limit
            the list to; empty means no ad group filter.
        campaign_id: Reddit campaign id (from get_reddit_campaigns) to limit
            the list to; empty means no campaign filter.
        include_copy: When true, adds each ad's post: type (TEXT, IMAGE,
            VIDEO, CAROUSEL), headline, body, destination and media, one
            request per distinct post (at most 50 posts per call), so creative
            can be reviewed without opening Reddit.
    """
    from trackproof.reddit.read import get_reddit_ads as _impl

    return _impl(
        current_config(),
        ad_account_id=_reddit_account(ad_account_id),
        ad_group_id=ad_group_id,
        campaign_id=campaign_id,
        include_copy=include_copy,
    )


@_tool(title="Reddit performance", annotations=_READONLY, tags={"reddit"})
@_safe
def get_reddit_performance(
    ad_account_id: str = "",
    level: str = "campaign",
    date_range_start: str = "",
    date_range_end: str = "",
    breakdown: str = "",
    compact: bool = False,
) -> dict:
    """Reddit Ads performance: spend, impressions, clicks, CTR, CPC, conversions, CPA, ROAS.

    Returns rows per entity for the chosen level with names joined, plus
    totals and insights[] (zero-conversion spenders, rejected ads, empty
    windows). 'conversions' is the account's key conversion event. Money is
    in account currency. Data lags up to 6 hours.

    Args:
        ad_account_id: Reddit ad account id (from list_reddit_accounts).
            Empty uses reddit.ad_account_id from the config.
        level: Row granularity: "account", "campaign" (default), "ad_group"
            or "ad".
        date_range_start: First day, YYYY-MM-DD, in the account's time zone.
            Empty means 29 days before date_range_end (a 30-day window).
        date_range_end: Last day (inclusive), YYYY-MM-DD, in the account's
            time zone. Empty means today.
        breakdown: Optional extra dimension: "date", "hour", "country",
            "region", "community", "keyword", "interest", "placement",
            "gender" or "os_type". Empty means none.
        compact: When true, returns totals + top-10 rows by spend + offender
            lists instead of every row.
    """
    from trackproof.reddit.read import get_reddit_performance as _impl

    return _impl(
        current_config(),
        ad_account_id=_reddit_account(ad_account_id),
        level=level,
        date_range_start=date_range_start,
        date_range_end=date_range_end,
        breakdown=breakdown,
        compact=compact,
    )


@_tool(title="Raw Reddit report", annotations=_READONLY, tags={"reddit"})
@_safe
def run_reddit_report(
    fields: _StrList,
    breakdowns: _StrListOpt = None,
    ad_account_id: str = "",
    date_range_start: str = "",
    date_range_end: str = "",
    filter: str = "",
    time_zone_id: str = "",
) -> dict:
    """Run a custom Reddit Ads report for metrics get_reddit_performance omits.

    Returns the requested fields per breakdown row, the date range and the
    account currency. Microcurrency and cent fields are converted to
    currency amounts.

    Queries the Reddit Ads API: https://ads-api.reddit.com/docs/v3/

    Args:
        fields: Reddit report field names (required), e.g. ["SPEND",
            "CLICKS", "REACH", "VIDEO_STARTED",
            "CONVERSION_PURCHASE_TOTAL_VALUE", "KEY_CONVERSION_TOTAL_COUNT"].
        breakdowns: Up to 3 of DATE, HOUR, CAMPAIGN_ID, AD_GROUP_ID, AD_ID,
            COUNTRY, REGION, COMMUNITY, KEYWORD, INTEREST, PLACEMENT, GENDER,
            OS_TYPE (4 when COUNTRY and REGION are both included; HOUR and
            DATE cannot be combined).
        ad_account_id: Reddit ad account id (from list_reddit_accounts).
            Empty uses reddit.ad_account_id from the config.
        date_range_start: First day, YYYY-MM-DD (account-local day). Empty
            means 29 days before date_range_end (a 30-day window).
        date_range_end: Last day (inclusive), YYYY-MM-DD (account-local day).
            Empty means today.
        filter: Reddit filter expression (e.g. "campaign_id==abc123"). Empty
            means no filter.
        time_zone_id: IANA time zone for the day boundaries and DATE/HOUR
            rows, e.g. "Europe/Berlin". Empty uses the ad account's time zone.
    """
    from trackproof.reddit.read import run_reddit_report as _impl

    return _impl(
        current_config(),
        ad_account_id=_reddit_account(ad_account_id),
        fields=fields,
        breakdowns=breakdowns,
        date_range_start=date_range_start,
        date_range_end=date_range_end,
        filter=filter,
        time_zone_id=time_zone_id,
    )


@_tool(title="Reddit pixels", annotations=_READONLY, tags={"reddit"})
@_safe
def get_reddit_pixels(ad_account_id: str = "") -> dict:
    """Reddit pixels of the account and when each event (purchase, sign_up, lead, ...) last fired.

    Returns each pixel's pixel_id, name, last_fired_at per standard event,
    custom events and a never_fired flag, plus insights. Relevant before
    conversion-optimized campaigns: insights flag pixels that never fired and
    ad groups optimizing for an event their pixel has never sent. Every new
    ad group needs a conversion_pixel_id from here.

    Args:
        ad_account_id: Reddit ad account id (from list_reddit_accounts).
            Empty uses reddit.ad_account_id from the config.
    """
    from trackproof.reddit.read import get_reddit_pixels as _impl

    return _impl(current_config(), ad_account_id=_reddit_account(ad_account_id))


@_tool(title="Reddit audiences", annotations=_READONLY, tags={"reddit"})
@_safe
def get_reddit_audiences(ad_account_id: str = "") -> dict:
    """Reddit custom and saved audiences of the account, and which ad groups use them.

    Returns each custom audience's audience_id, name, type (PIXEL_RETARGETING,
    ENGAGEMENT_RETARGETING, CUSTOMER_LIST, LOOKALIKE, ...), status, estimated
    size_range, its source (pixel events or campaigns, lookback days) and the
    ad groups that target or exclude it; saved audiences with their
    targeting; and insights that flag audiences Reddit cannot use yet or that
    are too small to deliver. The audience_id goes into custom_audience_ids or
    excluded_custom_audience_ids on an ad group.

    Args:
        ad_account_id: Reddit ad account id (from list_reddit_accounts).
            Empty uses reddit.ad_account_id from the config.
    """
    from trackproof.reddit.read import get_reddit_audiences as _impl

    return _impl(current_config(), ad_account_id=_reddit_account(ad_account_id))


@_tool(title="Search Reddit targeting", annotations=_READONLY, tags={"reddit"})
@_safe
def search_reddit_targeting(
    kind: str, query: str = "", country: str = "", website_url: str = "", limit: int = 25
) -> dict:
    """Look up targeting options for draft_reddit_ad_group.

    Returns ids/names to pass into the targeting lists, with the kind, the
    query and the total number of matches. Communities target by name,
    interests by id, geolocations by id (e.g. "DE" or "DE:2874225"),
    languages by code (e.g. "DE"), carriers by id (e.g. "O2_DEUTSCHLAND").
    Devices come back as make/model pairs for the label_map of a device
    target. Keyword suggestions carry Reddit-wide monthly views, not search
    volume.

    Args:
        kind: What to look up: "communities" (subreddits; query required),
            "interests" (query filters by name), "geolocations" (country ISO
            code and/or city query), "languages" (upper-case ISO 639-1
            codes), "keywords" (comma-separated seed terms → suggestions with
            Reddit-wide monthly views), "community_suggestions" (Reddit's
            related-community picks for seed communities in query and/or a
            website_url), "devices" (device makes and models; query filters
            by make or model) or "carriers" (mobile carrier ids; query
            filters by name, country by country code).
        query: Search text for the chosen kind: a community search term, an
            interest or language name filter, a city name, comma-separated
            seed keywords, comma-separated seed communities for
            community_suggestions (e.g. "PPC,googleads"), a device make or
            model filter, or a carrier name filter.
        country: Country ISO code (e.g. "DE") for kinds "geolocations" and
            "carriers"; ignored for other kinds.
        website_url: Website for kind "community_suggestions"; ignored for
            other kinds.
        limit: Maximum number of results, clamped to 1-100.
    """
    from trackproof.reddit.read import search_reddit_targeting as _impl

    return _impl(
        current_config(), kind=kind, query=query, country=country, website_url=website_url, limit=limit
    )


@_tool(title="Reddit account change history", annotations=_READONLY, tags={"reddit"})
@_safe
def get_reddit_account_history(
    ad_account_id: str = "",
    date_range_start: str = "",
    date_range_end: str = "",
    entity_type: str = "",
    entity_ids: _StrListOpt = None,
    limit: int = 100,
) -> dict:
    """Who changed what in the Reddit ad account: field, before/after, member, time.

    Returns the changes, most recent first, with changed_at, by, entity type,
    id and name, field, and before/after values. The first thing to check
    when performance moves. Child entities are included when filtering by
    entity. Changes made through TrackProof show under the connected Reddit user,
    like changes made in Ads Manager. Money fields are in account currency.

    Args:
        ad_account_id: Reddit ad account id (from list_reddit_accounts).
            Empty uses reddit.ad_account_id from the config.
        date_range_start: First day, YYYY-MM-DD (account-local day). Empty
            means 29 days before date_range_end (default window is the last
            30 days).
        date_range_end: Last day (inclusive), YYYY-MM-DD (account-local day).
            Empty means today.
        entity_type: Optional filter to one entity type: "campaign",
            "ad_group" or "ad". Requires entity_ids.
        entity_ids: Ids of the entities of entity_type to filter to; required
            when entity_type is set.
        limit: Maximum number of changes returned, clamped to 1-500.
    """
    from trackproof.reddit.read import get_reddit_account_history as _impl

    return _impl(
        current_config(),
        ad_account_id=_reddit_account(ad_account_id),
        date_range_start=date_range_start,
        date_range_end=date_range_end,
        entity_type=entity_type,
        entity_ids=entity_ids,
        limit=limit,
    )


@_tool(title="Estimate a Reddit ad group", annotations=_READONLY, tags={"reddit"})
@_safe
def estimate_reddit_ad_group(
    daily_budget: float | None = None,
    lifetime_budget: float | None = None,
    objective: str = "CLICKS",
    bid_type: str = "CPC",
    bid_strategy: str = "",
    bid_value: float | None = None,
    optimization_goal: str = "",
    start_time: str = "",
    end_time: str = "",
    geolocations: _StrListOpt = None,
    excluded_geolocations: _StrListOpt = None,
    communities: _StrListOpt = None,
    excluded_communities: _StrListOpt = None,
    interests: _StrListOpt = None,
    keywords: _StrListOpt = None,
    languages: _StrListOpt = None,
    gender: str = "",
    platforms: _StrListOpt = None,
    devices: _DictListOpt = None,
    carriers: _StrListOpt = None,
    ad_account_id: str = "",
    view_through_conversion_type: str = "",
) -> dict:
    """Audience size, delivery estimate and Reddit's suggested bid for a planned ad group — read-only.

    Reddit's counterpart of estimate_budget: takes the same targeting and
    budget as draft_reddit_ad_group, ahead of drafting. Returns the reachable
    and targetable audience (fixed 30-day basis), estimated
    impressions/clicks/reach for the schedule, the minimum/suggested bid
    range for bid_type in account currency, and insights (audience under
    10,000 people, bid_value below the suggested minimum). Nothing is
    created. At least one of geolocations, communities, interests or keywords
    is required.

    Args:
        daily_budget: Daily budget in account currency (positive). One of
            daily_budget or lifetime_budget is required; daily_budget wins
            when both are given.
        lifetime_budget: Lifetime budget in account currency (positive),
            used when daily_budget is not given.
        objective: Campaign objective the estimate assumes, e.g. CLICKS
            (default), CONVERSIONS, IMPRESSIONS, LEAD_GENERATION,
            APP_INSTALLS, CATALOG_SALES or VIDEO_VIEWABLE_IMPRESSIONS.
        bid_type: CPC (default), CPM, CPV, CPV6 or CPV15; the bid suggestion
            is for this bid type.
        bid_strategy: BIDLESS, MANUAL_BIDDING, MAXIMIZE_VOLUME or TARGET_CPX.
            Empty means BIDLESS.
        bid_value: Planned bid in account currency; compared with Reddit's
            suggested minimum.
        optimization_goal: Pixel event to optimize for (PURCHASE, SIGN_UP,
            LEAD, PAGE_VISIT, ...). Empty means none.
        view_through_conversion_type: SEVEN_DAY_CLICKS or
            SEVEN_DAY_CLICKS_ONE_DAY_VIEW, as draft_reddit_ad_group takes it.
            Empty: Reddit's default for CONVERSIONS and CATALOG_SALES.
        start_time: Schedule start, ISO 8601 (e.g. 2026-10-01T00:00:00Z).
            Empty means tomorrow 00:00 UTC.
        end_time: Schedule end, ISO 8601. Empty means 30 days after the
            default start.
        geolocations: Geolocation ids to target (e.g. "DE" or "DE:2874225",
            from search_reddit_targeting kind "geolocations").
        excluded_geolocations: Geolocation ids to exclude.
        communities: Community (subreddit) names to target.
        excluded_communities: Community names to exclude.
        interests: Interest ids to target (from search_reddit_targeting kind
            "interests").
        keywords: Keywords to target.
        languages: Language codes (ISO 639-1, upper-cased automatically,
            e.g. "DE"). Empty means all languages.
        gender: FEMALE or MALE; empty means all genders.
        platforms: Platforms to target, e.g. ALL, DESKTOP, MOBILE_NATIVE,
            MOBILE_WEB. Empty means no platform restriction.
        devices: Device targets, objects like {"type": "MOBILE", "os":
            "IOS", "min_version": "16"} (type DESKTOP or MOBILE; optional os
            ANDROID or IOS, major OS versions, and label_map {make: [models]}
            with makes/models from search_reddit_targeting kind "devices").
            Empty means every device.
        carriers: Mobile carrier ids (from search_reddit_targeting kind
            "carriers", e.g. "O2_DEUTSCHLAND"). Empty means every carrier.
        ad_account_id: Reddit ad account id (from list_reddit_accounts).
            Empty uses reddit.ad_account_id from the config.
    """
    from trackproof.reddit.read import estimate_reddit_ad_group as _impl

    targeting = {
        "geolocations": geolocations,
        "excluded_geolocations": excluded_geolocations,
        "communities": communities,
        "excluded_communities": excluded_communities,
        "interests": interests,
        "keywords": keywords,
        "languages": languages,
        "gender": gender.upper() if gender else None,
        "platforms": platforms,
        "devices": devices,
        "carriers": carriers,
    }
    return _impl(
        current_config(),
        ad_account_id=_reddit_account(ad_account_id),
        objective=objective,
        daily_budget=daily_budget,
        lifetime_budget=lifetime_budget,
        bid_type=bid_type,
        bid_strategy=bid_strategy,
        bid_value=bid_value,
        optimization_goal=optimization_goal,
        start_time=start_time,
        end_time=end_time,
        targeting=targeting,
        view_through_conversion_type=view_through_conversion_type,
    )


@_tool(title="Draft pausing a Reddit entity", annotations=_WRITE, tags={"reddit"})
@_safe
def pause_reddit_entity(
    entity_type: str, entity_id: str, ad_account_id: str = ""
) -> dict:
    """Draft pausing a Reddit campaign, ad group or ad — returns a PREVIEW.

    Returns a preview with a plan_id, the current and target status (PAUSED)
    and warnings (e.g. already paused); nothing changes until
    confirm_and_apply applies the plan_id.

    Args:
        entity_type: "campaign", "ad_group" or "ad".
        entity_id: Reddit id of the entity, from the read tools
            (get_reddit_campaigns, get_reddit_ad_groups, get_reddit_ads).
        ad_account_id: Reddit ad account id (from list_reddit_accounts).
            Empty uses reddit.ad_account_id from the config.
    """
    from trackproof.reddit.write import pause_reddit_entity as _impl

    return _impl(
        current_config(),
        ad_account_id=_reddit_account(ad_account_id),
        entity_type=entity_type,
        entity_id=entity_id,
    )


@_tool(title="Draft enabling a Reddit entity", annotations=_WRITE, tags={"reddit"})
@_safe
def enable_reddit_entity(
    entity_type: str, entity_id: str, ad_account_id: str = ""
) -> dict:
    """Draft enabling (configured_status=ACTIVE) a Reddit campaign, ad group or ad — PREVIEW.

    Enabling a new ad sends it to Reddit policy review (PENDING_APPROVAL).
    Returns a preview with a plan_id, the current and target status and
    warnings (e.g. an effective_status of REJECTED or PENDING_BILLING_INFO
    that keeps it from serving); nothing changes until confirm_and_apply
    applies the plan_id.

    Args:
        entity_type: "campaign", "ad_group" or "ad".
        entity_id: Reddit id of the entity, from the read tools
            (get_reddit_campaigns, get_reddit_ad_groups, get_reddit_ads).
        ad_account_id: Reddit ad account id (from list_reddit_accounts).
            Empty uses reddit.ad_account_id from the config.
    """
    from trackproof.reddit.write import enable_reddit_entity as _impl

    return _impl(
        current_config(),
        ad_account_id=_reddit_account(ad_account_id),
        entity_type=entity_type,
        entity_id=entity_id,
    )


@_tool(title="Draft archiving a Reddit entity", annotations=_DESTRUCTIVE, tags={"reddit"})
@_safe
def remove_reddit_entity(
    entity_type: str, entity_id: str, ad_account_id: str = ""
) -> dict:
    """Draft ARCHIVING a Reddit campaign, ad group or ad — irreversible, PREVIEW.

    Reddit has no hard delete for entities that ran; ARCHIVED is permanent.
    pause_reddit_entity is the reversible alternative when the entity does
    not need to be gone. Returns a preview with a plan_id that requires
    double confirmation; confirm_and_apply executes it.

    Args:
        entity_type: "campaign", "ad_group" or "ad".
        entity_id: Reddit id of the entity, from the read tools
            (get_reddit_campaigns, get_reddit_ad_groups, get_reddit_ads).
        ad_account_id: Reddit ad account id (from list_reddit_accounts).
            Empty uses reddit.ad_account_id from the config.
    """
    from trackproof.reddit.write import remove_reddit_entity as _impl

    return _impl(
        current_config(),
        ad_account_id=_reddit_account(ad_account_id),
        entity_type=entity_type,
        entity_id=entity_id,
    )


@_tool(title="Draft Reddit campaign changes", annotations=_WRITE, tags={"reddit"})
@_safe
def update_reddit_campaign(
    campaign_id: str,
    ad_account_id: str = "",
    name: str = "",
    daily_budget: float | None = None,
    lifetime_budget: float | None = None,
    spend_cap: float | None = None,
    bid_strategy: str = "",
    bid_type: str = "",
    bid_value: float | None = None,
    start_time: str = "",
    end_time: str = "",
    schedule: _DictListOpt = None,
) -> dict:
    """Draft changes to a Reddit campaign — name, run dates, spend cap, and (CBO only) budget/bid/schedule.

    daily_budget / lifetime_budget / bid_* / schedule apply only when the
    campaign uses campaign budget optimization; otherwise the budget lives on
    its ad groups (changed via update_reddit_ad_group). Budgets are in
    account currency and checked against max_daily_budget; bid_value against
    max_bid_increase_pct. Returns a preview with a plan_id showing old → new
    per field; nothing changes until confirm_and_apply applies it.

    Args:
        campaign_id: Reddit campaign id (from get_reddit_campaigns).
        ad_account_id: Reddit ad account id (from list_reddit_accounts).
            Empty uses reddit.ad_account_id from the config.
        name: New campaign name; empty keeps the current one.
        daily_budget: New daily budget in account currency (positive; CBO
            only). Mutually exclusive with lifetime_budget; the budget type
            (daily vs lifetime) cannot change after publishing.
        lifetime_budget: New lifetime budget in account currency (positive;
            CBO only). Needs an end_time (passed or already set); compared to
            max_daily_budget by its per-day share.
        spend_cap: Campaign spend cap in account currency; 0 removes it.
        bid_strategy: BIDLESS, MAXIMIZE_VOLUME or TARGET_CPX (CBO only).
        bid_type: CPC, CPM, CPV, CPV6 or CPV15 (CBO only).
        bid_value: New bid in account currency (CBO only).
        start_time: New start, ISO 8601 (e.g. 2026-10-01T00:00:00Z); a bare
            YYYY-MM-DD means 00:00 UTC that day.
        end_time: New end, same formats as start_time.
        schedule: Weekly delivery windows ("time of day" in Ads Manager; CBO
            only), a list of blocks like {"days": "MON-FRI", "start_hour": 13,
            "end_hour": 23} (day names, hours 0-23, end_hour inclusive) or the
            native {"start_day": "FRI", "start_hour": 22, "end_day": "SAT",
            "end_hour": 3}. [] clears it (deliver at any time). Hours apply in
            each viewer's local time, not the account time zone. A campaign
            schedule replaces every ad group's.
    """
    from trackproof.reddit.write import update_reddit_campaign as _impl

    return _impl(
        current_config(),
        ad_account_id=_reddit_account(ad_account_id),
        campaign_id=campaign_id,
        name=name,
        daily_budget=daily_budget,
        lifetime_budget=lifetime_budget,
        spend_cap=spend_cap,
        bid_strategy=bid_strategy,
        bid_type=bid_type,
        bid_value=bid_value,
        start_time=start_time,
        end_time=end_time,
        schedule=schedule,
    )


@_tool(title="Draft Reddit ad group changes", annotations=_WRITE, tags={"reddit"})
@_safe
def update_reddit_ad_group(
    ad_group_id: str,
    ad_account_id: str = "",
    name: str = "",
    daily_budget: float | None = None,
    lifetime_budget: float | None = None,
    bid_value: float | None = None,
    bid_strategy: str = "",
    bid_type: str = "",
    start_time: str = "",
    end_time: str = "",
    geolocations: _StrListOpt = None,
    excluded_geolocations: _StrListOpt = None,
    communities: _StrListOpt = None,
    excluded_communities: _StrListOpt = None,
    interests: _StrListOpt = None,
    keywords: _StrListOpt = None,
    excluded_keywords: _StrListOpt = None,
    languages: _StrListOpt = None,
    gender: str = "",
    platforms: _StrListOpt = None,
    expand_targeting: bool | None = None,
    schedule: _DictListOpt = None,
    locations: _StrListOpt = None,
    excluded_interests: _StrListOpt = None,
    devices: _DictListOpt = None,
    carriers: _StrListOpt = None,
    view_modes: _StrListOpt = None,
    custom_audience_ids: _StrListOpt = None,
    excluded_custom_audience_ids: _StrListOpt = None,
) -> dict:
    """Draft changes to a Reddit ad group — budget, bid, run dates, weekly schedule, targeting.

    Budget (daily_budget or lifetime_budget + end_time) is checked against
    max_daily_budget; bid_value against max_bid_increase_pct. Targeting lists
    REPLACE the current value of each key passed (each takes the full list);
    omitted keys are preserved. Ids/names come from search_reddit_targeting.
    Budget and schedule of an ad group in a campaign-budget-optimization
    campaign are set on the campaign (update_reddit_campaign). Returns a
    preview with a plan_id showing old → new per field; nothing changes until
    confirm_and_apply applies it.

    Args:
        ad_group_id: Reddit ad group id (from get_reddit_ad_groups).
        ad_account_id: Reddit ad account id (from list_reddit_accounts).
            Empty uses reddit.ad_account_id from the config.
        name: New ad group name; empty keeps the current one.
        daily_budget: New daily budget in account currency (positive).
            Mutually exclusive with lifetime_budget; the budget type (daily vs
            lifetime) cannot change after publishing.
        lifetime_budget: New lifetime budget in account currency (positive).
            Needs an end_time (passed or already set); compared to
            max_daily_budget by its per-day share.
        bid_value: New bid in account currency.
        bid_strategy: BIDLESS, MANUAL_BIDDING, MAXIMIZE_VOLUME or TARGET_CPX.
        bid_type: CPC, CPM, CPV, CPV6 or CPV15.
        start_time: New start, ISO 8601 (e.g. 2026-10-01T00:00:00Z); a bare
            YYYY-MM-DD means 00:00 UTC that day.
        end_time: New end, same formats as start_time.
        geolocations: Full list of geolocation ids to target (e.g. "DE" or
            "DE:2874225").
        excluded_geolocations: Full list of geolocation ids to exclude.
        communities: Full list of community (subreddit) names to target.
        excluded_communities: Full list of community names to exclude.
        interests: Full list of interest ids to target.
        keywords: Full list of keywords to target.
        excluded_keywords: Full list of keywords to exclude.
        languages: Full list of language codes (ISO 639-1, upper-cased
            automatically, e.g. "DE").
        gender: FEMALE or MALE; empty leaves gender targeting unchanged.
        platforms: Full list of platforms: ALL, DESKTOP, DESKTOP_LEGACY,
            MOBILE_NATIVE, MOBILE_WEB, MOBILE_WEB_3X or SHREDTOP.
        expand_targeting: Whether Reddit may expand delivery beyond the
            targeting; omitted leaves it unchanged.
        schedule: Weekly delivery windows ("time of day" in Ads Manager), a
            list of blocks like {"days": "MON-FRI", "start_hour": 13,
            "end_hour": 23} (day names, hours 0-23, end_hour inclusive) or the
            native {"start_day": "FRI", "start_hour": 22, "end_day": "SAT",
            "end_hour": 3}. [] clears it (deliver at any time). Hours apply in
            each viewer's local time, not the account time zone.
        locations: Placements, FEED and/or COMMENTS_PAGE (conversation
            pages); cannot be an empty list.
        excluded_interests: Full list of interest ids to exclude (Reddit
            marks this field deprecated). [] clears it.
        devices: Full list of device targets, objects like {"type":
            "MOBILE", "os": "IOS", "min_version": "16"} (type DESKTOP or
            MOBILE; optional os ANDROID or IOS, major OS versions with iOS at
            least 14, and label_map {make: [models]} with makes/models from
            search_reddit_targeting kind "devices"). [] clears it (every
            device).
        carriers: Full list of mobile carrier ids (from
            search_reddit_targeting kind "carriers", e.g. "O2_DEUTSCHLAND"),
            checked against Reddit's carrier list. [] clears it.
        view_modes: Full list of feed layouts: ALL, CARD, CLASSIC, COMPACT
            or IMMERSIVE. [] clears it.
        custom_audience_ids: Full list of custom audiences to target (from
            get_reddit_audiences). It narrows the ad group to those people.
            [] clears it.
        excluded_custom_audience_ids: Full list of custom audiences to
            exclude, e.g. existing customers. [] clears it.
    """
    from trackproof.reddit.write import update_reddit_ad_group as _impl

    return _impl(
        current_config(),
        ad_account_id=_reddit_account(ad_account_id),
        ad_group_id=ad_group_id,
        name=name,
        daily_budget=daily_budget,
        lifetime_budget=lifetime_budget,
        bid_value=bid_value,
        bid_strategy=bid_strategy,
        bid_type=bid_type,
        start_time=start_time,
        end_time=end_time,
        geolocations=geolocations,
        excluded_geolocations=excluded_geolocations,
        communities=communities,
        excluded_communities=excluded_communities,
        interests=interests,
        keywords=keywords,
        excluded_keywords=excluded_keywords,
        languages=languages,
        gender=gender,
        platforms=platforms,
        expand_targeting=expand_targeting,
        schedule=schedule,
        locations=locations,
        excluded_interests=excluded_interests,
        devices=devices,
        carriers=carriers,
        view_modes=view_modes,
        custom_audience_ids=custom_audience_ids,
        excluded_custom_audience_ids=excluded_custom_audience_ids,
    )


@_tool(title="Draft Reddit ad changes", annotations=_WRITE, tags={"reddit"})
@_safe
def update_reddit_ad(
    ad_id: str,
    ad_account_id: str = "",
    name: str = "",
    click_url: str = "",
    allow_comments: bool | None = None,
) -> dict:
    """Draft changes to a Reddit ad — name, landing URL (click_url), comments on/off.

    The headline and body of a live Reddit post cannot be edited; new copy
    means a new ad via draft_reddit_ad, with the old ad paused. Returns a
    preview with a plan_id showing old → new; nothing changes until
    confirm_and_apply executes it.

    Args:
        ad_id: Reddit ad id (from get_reddit_ads).
        ad_account_id: Reddit ad account id (from list_reddit_accounts).
            Empty uses reddit.ad_account_id from the config.
        name: New ad name; empty keeps the current one.
        click_url: New landing URL (http:// or https://), verified to be
            reachable. TEXT (free-form) ads open the post itself and take no
            click_url.
        allow_comments: true or false turns comments on the ad's post on or
            off; omitted leaves them unchanged.
    """
    from trackproof.reddit.write import update_reddit_ad as _impl

    return _impl(
        current_config(),
        ad_account_id=_reddit_account(ad_account_id),
        ad_id=ad_id,
        name=name,
        click_url=click_url,
        allow_comments=allow_comments,
    )


@_tool(title="Draft a Reddit retargeting audience", annotations=_WRITE, tags={"reddit"})
@_safe
def draft_reddit_custom_audience(
    name: str,
    audience_type: str,
    ad_account_id: str = "",
    pixel_id: str = "",
    events: _StrListOpt = None,
    custom_events: _StrListOpt = None,
    campaign_ids: _StrListOpt = None,
    engagements: _StrListOpt = None,
    lookback_window_days: int | None = None,
) -> dict:
    """Draft a Reddit retargeting audience (website visitors or engaged people) — PREVIEW.

    Builds the audience from data Reddit already has: people the pixel saw
    on the website, or people who saw or engaged with the account's
    campaigns. No personal data is uploaded. Nothing changes until
    confirm_and_apply applies the plan_id; Reddit then fills the audience
    (status PENDING, up to a day), and an ad group uses it through
    update_reddit_ad_group custom_audience_ids (target) or
    excluded_custom_audience_ids (exclude).

    Args:
        name: Audience name, 3 to 500 characters.
        audience_type: PIXEL_RETARGETING (website visitors, from the pixel)
            or ENGAGEMENT_RETARGETING (people who saw or engaged with
            campaigns).
        ad_account_id: Reddit ad account id (from list_reddit_accounts).
            Empty uses reddit.ad_account_id from the config.
        pixel_id: Pixel to build a website audience from (get_reddit_pixels).
        events: Website audiences: the pixel events that qualify, any of
            PAGE_VISIT (default), VIEW_CONTENT, SEARCH, ADD_TO_CART,
            ADD_TO_WISHLIST, PURCHASE, LEAD, SIGN_UP, CUSTOM.
        custom_events: Website audiences: custom pixel event names to
            include (adds CUSTOM to events), at most 50.
        campaign_ids: Engagement audiences: the campaigns whose audience to
            reuse (get_reddit_campaigns).
        engagements: Engagement audiences: what people did, any of CLICKS
            (default), IMPRESSIONS, UPVOTES, COMMENT_SUBMISSIONS,
            VIDEO_STARTED, VIDEO_WATCHED_50_PERCENT,
            VIDEO_WATCHED_100_PERCENT.
        lookback_window_days: How far back an action counts: 1 to 90 days for
            website audiences (default 30), 1 to 180 for engagement audiences
            (default 90).
    """
    from trackproof.reddit.write import draft_reddit_custom_audience as _impl

    return _impl(
        current_config(),
        ad_account_id=_reddit_account(ad_account_id),
        name=name,
        audience_type=audience_type,
        pixel_id=pixel_id,
        events=events,
        custom_events=custom_events,
        campaign_ids=campaign_ids,
        engagements=engagements,
        lookback_window_days=lookback_window_days,
    )


@_tool(title="Draft a Reddit campaign", annotations=_WRITE, tags={"reddit"})
@_safe
def draft_reddit_campaign(
    campaign_name: str,
    objective: str,
    funding_instrument_id: str,
    ad_account_id: str = "",
    campaign_budget_optimization: bool = False,
    daily_budget: float | None = None,
    lifetime_budget: float | None = None,
    bid_strategy: str = "",
    bid_type: str = "",
    bid_value: float | None = None,
    optimization_goal: str = "",
    conversion_pixel_id: str = "",
    spend_cap: float | None = None,
    start_time: str = "",
    end_time: str = "",
    schedule: _DictListOpt = None,
    view_through_conversion_type: str = "",
) -> dict:
    """Draft a new Reddit campaign (created PAUSED) — returns a PREVIEW.

    By default the budget lives on the ad groups; campaign_budget_optimization
    holds it on the campaign. Budgets are checked against max_daily_budget.
    Ad groups are added with draft_reddit_ad_group. Returns a preview with a
    plan_id, the payload and warnings; nothing changes until
    confirm_and_apply applies it.

    Args:
        campaign_name: Name of the new campaign.
        objective: CLICKS, CONVERSIONS, IMPRESSIONS, LEAD_GENERATION,
            APP_INSTALLS, CATALOG_SALES or VIDEO_VIEWABLE_IMPRESSIONS. Other
            values only produce a warning, since Reddit is rolling out new
            objective enums.
        funding_instrument_id: Servable funding instrument id from
            list_reddit_funding_instruments.
        ad_account_id: Reddit ad account id (from list_reddit_accounts).
            Empty uses reddit.ad_account_id from the config.
        campaign_budget_optimization: true holds the budget on the campaign
            (then daily_budget or lifetime_budget, bid_strategy, bid_type and
            conversion_pixel_id are required). false (default) leaves budget
            and bids to the ad groups, and none of the budget or bid
            parameters may be passed.
        daily_budget: Daily budget in account currency (positive; CBO only).
            Mutually exclusive with lifetime_budget.
        lifetime_budget: Lifetime budget in account currency (positive; CBO
            only); requires end_time and is compared to max_daily_budget by
            its per-day share.
        bid_strategy: BIDLESS, MAXIMIZE_VOLUME or TARGET_CPX (CBO only).
        bid_type: CPC, CPM, CPV, CPV6 or CPV15 (CBO only).
        bid_value: Bid in account currency (CBO only).
        optimization_goal: Pixel event to optimize for (PURCHASE, SIGN_UP,
            LEAD, PAGE_VISIT, ...); used with CBO only.
        conversion_pixel_id: Pixel id from get_reddit_pixels; required with
            CBO, optional otherwise.
        spend_cap: Campaign spend cap in account currency; 0 or empty means
            none.
        start_time: Start, ISO 8601 (e.g. 2026-10-01T00:00:00Z); a bare
            YYYY-MM-DD means 00:00 UTC that day.
        end_time: End, same formats as start_time.
        schedule: Weekly delivery windows ("time of day" in Ads Manager; CBO
            only), a list of blocks like {"days": "MON-FRI", "start_hour": 13,
            "end_hour": 23} (day names, hours 0-23, end_hour inclusive) or the
            native {"start_day": "FRI", "start_hour": 22, "end_day": "SAT",
            "end_hour": 3}. [] clears it (deliver at any time). Hours apply in
            each viewer's local time, not the account time zone. A campaign
            schedule replaces every ad group's.
        view_through_conversion_type: The conversion attribution window of a
            CBO campaign, inherited by its ad groups: SEVEN_DAY_CLICKS or
            SEVEN_DAY_CLICKS_ONE_DAY_VIEW. Empty: Reddit's default
            SEVEN_DAY_CLICKS_ONE_DAY_VIEW for CONVERSIONS and CATALOG_SALES.
            Cannot be changed after publishing. Without CBO, set it on each ad
            group instead.
    """
    from trackproof.reddit.write import draft_reddit_campaign as _impl

    return _impl(
        current_config(),
        ad_account_id=_reddit_account(ad_account_id),
        campaign_name=campaign_name,
        objective=objective,
        funding_instrument_id=funding_instrument_id,
        campaign_budget_optimization=campaign_budget_optimization,
        daily_budget=daily_budget,
        lifetime_budget=lifetime_budget,
        bid_strategy=bid_strategy,
        bid_type=bid_type,
        bid_value=bid_value,
        optimization_goal=optimization_goal,
        conversion_pixel_id=conversion_pixel_id,
        spend_cap=spend_cap,
        start_time=start_time,
        end_time=end_time,
        schedule=schedule,
        view_through_conversion_type=view_through_conversion_type,
    )


@_tool(title="Draft a Reddit ad group", annotations=_WRITE, tags={"reddit"})
@_safe
def draft_reddit_ad_group(
    campaign_id: str,
    ad_group_name: str,
    conversion_pixel_id: str,
    ad_account_id: str = "",
    daily_budget: float | None = None,
    lifetime_budget: float | None = None,
    bid_strategy: str = "",
    bid_type: str = "",
    bid_value: float | None = None,
    optimization_goal: str = "",
    geolocations: _StrListOpt = None,
    excluded_geolocations: _StrListOpt = None,
    communities: _StrListOpt = None,
    excluded_communities: _StrListOpt = None,
    interests: _StrListOpt = None,
    keywords: _StrListOpt = None,
    excluded_keywords: _StrListOpt = None,
    languages: _StrListOpt = None,
    gender: str = "",
    platforms: _StrListOpt = None,
    expand_targeting: bool | None = None,
    start_time: str = "",
    end_time: str = "",
    schedule: _DictListOpt = None,
    locations: _StrListOpt = None,
    excluded_interests: _StrListOpt = None,
    devices: _DictListOpt = None,
    carriers: _StrListOpt = None,
    view_modes: _StrListOpt = None,
    custom_audience_ids: _StrListOpt = None,
    excluded_custom_audience_ids: _StrListOpt = None,
    view_through_conversion_type: str = "",
) -> dict:
    """Draft a new Reddit ad group (created PAUSED) — returns a PREVIEW.

    Required: campaign_id, ad_group_name, conversion_pixel_id and at least
    one targeting list (geolocations, communities, interests or keywords —
    ids/names from search_reddit_targeting). For non-CBO campaigns also
    daily_budget (or lifetime_budget + end_time), bid_strategy and bid_type.
    Budgets are checked against max_daily_budget; keywords and geolocations
    are pre-validated with Reddit. Returns a preview with a plan_id, the
    payload and warnings; nothing changes until confirm_and_apply applies it.

    Args:
        campaign_id: Reddit campaign id (from get_reddit_campaigns).
        ad_group_name: Name of the new ad group.
        conversion_pixel_id: Pixel id (Reddit rule; from get_reddit_pixels).
        ad_account_id: Reddit ad account id (from list_reddit_accounts).
            Empty uses reddit.ad_account_id from the config.
        daily_budget: Daily budget in account currency (positive). Required
            for non-CBO campaigns unless lifetime_budget is given; not allowed
            in CBO campaigns. Mutually exclusive with lifetime_budget.
        lifetime_budget: Lifetime budget in account currency (positive);
            requires end_time and is compared to max_daily_budget by its
            per-day share.
        bid_strategy: BIDLESS, MANUAL_BIDDING, MAXIMIZE_VOLUME or TARGET_CPX.
            Required for non-CBO campaigns; in CBO campaigns it must match the
            campaign's. BIDLESS lets Reddit bid for the lowest cost and needs
            no bid_value.
        bid_type: CPC, CPM, CPV, CPV6 or CPV15. Required for non-CBO
            campaigns.
        bid_value: Bid in account currency; MANUAL_BIDDING, TARGET_CPX
            (target cost per result) and MAXIMIZE_VOLUME with bid_type CPC
            need it.
        optimization_goal: The pixel event to optimize for (PURCHASE,
            SIGN_UP, LEAD, PAGE_VISIT, ...). Empty in a CBO campaign inherits
            the campaign's.
        geolocations: Geolocation ids to target (e.g. "DE" or "DE:2874225").
        excluded_geolocations: Geolocation ids to exclude.
        communities: Community (subreddit) names to target.
        excluded_communities: Community names to exclude.
        interests: Interest ids to target.
        keywords: Keywords to target; Reddit refuses keywords that are not
            brand-safe.
        excluded_keywords: Keywords to exclude.
        languages: Language codes (ISO 639-1, upper-cased automatically,
            e.g. "DE"). Empty means every language.
        gender: FEMALE or MALE; empty means all genders.
        platforms: ALL, DESKTOP, DESKTOP_LEGACY, MOBILE_NATIVE, MOBILE_WEB,
            MOBILE_WEB_3X or SHREDTOP.
        expand_targeting: Whether Reddit may expand delivery beyond the
            targeting; omitted uses Reddit's default.
        start_time: Start, ISO 8601 (e.g. 2026-10-01T00:00:00Z); a bare
            YYYY-MM-DD means 00:00 UTC that day. Empty means now.
        end_time: End, same formats as start_time.
        schedule: Weekly delivery windows ("time of day" in Ads Manager), a
            list of blocks like {"days": "MON-FRI", "start_hour": 13,
            "end_hour": 23} (day names, hours 0-23, end_hour inclusive) or the
            native {"start_day": "FRI", "start_hour": 22, "end_day": "SAT",
            "end_hour": 3}. Omitted means delivery at any time. Hours apply in
            each viewer's local time, not the account time zone. Not allowed
            in CBO campaigns, whose schedule overrides every ad group.
        locations: Placements, FEED and/or COMMENTS_PAGE (conversation
            pages); cannot be an empty list.
        excluded_interests: Interest ids to exclude (Reddit marks this field
            deprecated).
        devices: Device targets, objects like {"type": "MOBILE", "os":
            "IOS", "min_version": "16"} (type DESKTOP or MOBILE; optional os
            ANDROID or IOS, major OS versions with iOS at least 14, and
            label_map {make: [models]} with makes/models from
            search_reddit_targeting kind "devices"). Omitted means every
            device; APP_INSTALLS campaigns take exactly one.
        carriers: Mobile carrier ids (from search_reddit_targeting kind
            "carriers", e.g. "O2_DEUTSCHLAND"), checked against Reddit's
            carrier list. Omitted means every carrier.
        view_modes: Feed layouts: ALL, CARD, CLASSIC, COMPACT or IMMERSIVE.
            Omitted uses Reddit's default.
        custom_audience_ids: Custom audiences to target (from
            get_reddit_audiences), e.g. website visitors for retargeting.
        excluded_custom_audience_ids: Custom audiences to exclude, e.g.
            people who already bought.
        view_through_conversion_type: The conversion attribution window:
            SEVEN_DAY_CLICKS (conversions within 7 days of a click) or
            SEVEN_DAY_CLICKS_ONE_DAY_VIEW (also within 1 day of a view).
            Empty: Reddit's default SEVEN_DAY_CLICKS_ONE_DAY_VIEW for
            CONVERSIONS and CATALOG_SALES campaigns, which require one. Under
            campaign budget optimization the ad group inherits the campaign's.
    """
    from trackproof.reddit.write import draft_reddit_ad_group as _impl

    return _impl(
        current_config(),
        ad_account_id=_reddit_account(ad_account_id),
        campaign_id=campaign_id,
        ad_group_name=ad_group_name,
        daily_budget=daily_budget,
        lifetime_budget=lifetime_budget,
        bid_strategy=bid_strategy,
        bid_type=bid_type,
        bid_value=bid_value,
        optimization_goal=optimization_goal,
        conversion_pixel_id=conversion_pixel_id,
        geolocations=geolocations,
        excluded_geolocations=excluded_geolocations,
        communities=communities,
        excluded_communities=excluded_communities,
        interests=interests,
        keywords=keywords,
        excluded_keywords=excluded_keywords,
        languages=languages,
        gender=gender,
        platforms=platforms,
        expand_targeting=expand_targeting,
        start_time=start_time,
        end_time=end_time,
        schedule=schedule,
        locations=locations,
        excluded_interests=excluded_interests,
        devices=devices,
        carriers=carriers,
        view_modes=view_modes,
        custom_audience_ids=custom_audience_ids,
        excluded_custom_audience_ids=excluded_custom_audience_ids,
        view_through_conversion_type=view_through_conversion_type,
    )


@_tool(title="Draft a Reddit ad", annotations=_WRITE, tags={"reddit"})
@_safe
def draft_reddit_ad(
    ad_group_id: str,
    profile_id: str = "",
    headline: str = "",
    click_url: str = "",
    ad_account_id: str = "",
    ad_name: str = "",
    post_type: str = "TEXT",
    body: str = "",
    image_url: str = "",
    call_to_action: str = "",
    display_url: str = "",
    allow_comments: bool = True,
    post_id: str = "",
    video_url: str = "",
    thumbnail_url: str = "",
    carousel_cards: list[dict] | None = None,
) -> dict:
    """Draft a Reddit ad: creates a post on the profile, then the ad (PAUSED) — PREVIEW.

    click_url and the media URLs are checked before drafting, so ads do not
    point at unverified pages and Reddit gets real image and video files. Comments are public on Reddit
    ads. With post_id an EXISTING post is promoted instead, keeping its
    upvotes and comments: no post is created and the copy arguments are
    ignored. Returns a preview with a plan_id; nothing changes until
    confirm_and_apply applies it. Once enabled, the ad goes through Reddit
    policy review (PENDING_APPROVAL).

    Args:
        ad_group_id: Reddit ad group id (from get_reddit_ad_groups).
        profile_id: Reddit profile that authors the post, from
            list_reddit_funding_instruments (profiles). Required for a new
            post; with post_id it defaults to the post's.
        headline: Post headline, required for a new post, at most 300
            characters.
        click_url: Landing page (http:// or https://). Required for a new
            post. TEXT posts open themselves, so the full click_url must also
            appear in body. With post_id, TEXT posts take no click_url and
            media posts default it to the post's destination.
        ad_account_id: Reddit ad account id (from list_reddit_accounts).
            Empty uses reddit.ad_account_id from the config.
        ad_name: Ad name; empty uses the headline. Truncated to 200
            characters.
        post_type: TEXT (headline + optional body; default), IMAGE
            (public image_url), VIDEO (public video_url + thumbnail_url) or
            CAROUSEL (2 to 6 carousel_cards).
        body: Post body text, up to 40,000 characters. Optional for media
            posts.
        image_url: Publicly reachable image URL, required for IMAGE posts.
        call_to_action: One of Reddit's fixed labels for media posts: Apply
            Now, Book Now, Buy Tickets, Contact Us, Donate Now, Download, Get
            a Quote, Get Directions, Get Showtimes, Install, Learn More,
            Listen Now, Order Now, Play Now, Pre-order Now, Read More, Remind
            Me, See Menu, Shop Now, Sign Up, Subscribe, View More, Visit
            Store, Watch Now. On a carousel it is the default for every card.
        display_url: Optional display URL shown with media posts; must be on
            the click_url's domain.
        allow_comments: Whether Redditors can comment publicly on the ad
            (default true); false disables them.
        post_id: Existing post to promote (t3_...); headline, body, the
            media arguments, call_to_action and display_url are then ignored.
            Empty creates a new post.
        video_url: Direct link to the video file (MP4 or MOV, up to 1 GB),
            required for VIDEO posts. Reddit downloads it when the post is
            created; a page that embeds the video does not work.
        thumbnail_url: Publicly reachable image Reddit shows before the video
            plays, required for VIDEO posts.
        carousel_cards: For CAROUSEL posts, 2 to 6 cards, each
            {"image_url": "...", "caption": "...", "click_url": "...",
            "call_to_action": "..."}. Only image_url is required; caption is
            at most 180 characters, click_url and call_to_action default to
            the ad's.
    """
    from trackproof.reddit.write import draft_reddit_ad as _impl

    return _impl(
        current_config(),
        ad_account_id=_reddit_account(ad_account_id),
        ad_group_id=ad_group_id,
        ad_name=ad_name,
        profile_id=profile_id,
        headline=headline,
        post_type=post_type,
        click_url=click_url,
        body=body,
        image_url=image_url,
        call_to_action=call_to_action,
        display_url=display_url,
        allow_comments=allow_comments,
        post_id=post_id,
        video_url=video_url,
        thumbnail_url=thumbnail_url,
        carousel_cards=carousel_cards,
    )


def register(register_tool, safe):
    return _pending.register(register_tool, safe)

"""Google Ads Write Tools (Safety Layer) — extracted from server.py."""


def current_config():
    from trackproof import server

    return server.current_config()

from trackproof.safety.approval import CARD_URI
from trackproof.tools.common import (
    _READONLY,
    _WRITE,
    _DESTRUCTIVE,
    _StrList,
    _StrListOpt,
    _DictList,
    _DictListOpt,
    _StrOrDictList,
    _StrOrDictListOpt,
    PendingTools,
)

_pending = PendingTools()
_tool = _pending.tool
_safe = _pending.safe

@_tool(title="Audience lists", annotations=_READONLY, tags={"ads"})
@_safe
def get_audience_lists(customer_id: str = "") -> dict:
    """The account's own audiences: remarketing and customer lists, custom segments, combined segments.

    Each user list comes with its type, membership status (OPEN or CLOSED),
    size for Search and Display, eligibility and membership duration;
    custom and combined segments with their id and description. Insights
    flag lists below the 100 active users Search needs and closed lists. Use the
    ids with draft_audience_attachment; for Google's in-market and affinity
    segments use search_audience_segments.

    Args:
        customer_id: Google Ads customer ID (digits, dashes optional).
            Defaults to the configured account.
    """
    from trackproof.ads.audiences import get_audience_lists as _impl

    return _impl(current_config(), customer_id=customer_id or current_config().ads.customer_id)


@_tool(title="Search audience segments", annotations=_READONLY, tags={"ads"})
@_safe
def search_audience_segments(query: str, kind: str = "all", limit: int = 25, customer_id: str = "") -> dict:
    """Find Google's in-market and affinity segments by name, with the segment_id to attach.

    In-market segments are people actively researching a purchase; affinity
    segments are long-term interests. Matching is on the segment name, in
    English, e.g. "running", "insurance", "travel".

    Args:
        query: Part of the segment name to look for (at least 2 characters).
        kind: "in_market", "affinity" or "all" (default).
        limit: Maximum number of segments to return (1-100, default 25).
        customer_id: Google Ads customer ID (digits, dashes optional).
            Defaults to the configured account.
    """
    from trackproof.ads.audiences import search_audience_segments as _impl

    return _impl(current_config(), customer_id=customer_id or current_config().ads.customer_id, query=query, kind=kind, limit=limit)


@_tool(title="Audience targeting", annotations=_READONLY, tags={"ads"})
@_safe
def get_audience_targeting(campaign_id: str = "", ad_group_id: str = "", customer_id: str = "") -> dict:
    """Audiences attached to one campaign or ad group, its exclusions, and the audience mode.

    audience_mode is "observation" (audiences only adjust bids and report),
    "targeting" (ads only reach the audiences) or "not set". Every audience
    and exclusion carries a remove_id for remove_entity (entity_type
    "campaign_criterion" or "ad_group_criterion").

    Args:
        campaign_id: Numeric campaign id. Pass this or ad_group_id.
        ad_group_id: Numeric ad group id. Pass this or campaign_id.
        customer_id: Google Ads customer ID (digits, dashes optional).
            Defaults to the configured account.
    """
    from trackproof.ads.audiences import get_audience_targeting as _impl

    return _impl(
        current_config(),
        customer_id=customer_id or current_config().ads.customer_id,
        campaign_id=campaign_id,
        ad_group_id=ad_group_id,
    )


@_tool(title="Draft a custom segment", annotations=_WRITE, tags={"ads"})
@_safe
def draft_custom_segment(
    name: str,
    urls: _StrList = [],  # noqa: B006
    keywords: _StrList = [],  # noqa: B006
    segment_type: str = "AUTO",
    description: str = "",
    customer_id: str = "",
) -> dict:
    """Draft a custom segment from URLs and search terms — returns a PREVIEW.

    A custom segment reaches people who browse sites like the URLs or who
    search for / are interested in the terms (any of them: members are
    OR-ed). Custom segments cannot be attached to Search campaigns; in
    Demand Gen they are used inside an audience (draft_demand_gen_audience). The applied
    result returns custom_audience_id for draft_demand_gen_audience.

    Args:
        name: Segment name, unique in the account.
        urls: Websites the audience browses, e.g. competitor sites.
        keywords: Terms the audience searches for or is interested in (at
            most 10 words and 80 characters each).
        segment_type: AUTO (default; Google decides between interest and
            search intent) or SEARCH (people who searched the terms on Google).
        description: Optional description.
        customer_id: Google Ads customer ID (digits, dashes optional).
            Defaults to the configured account.
    """
    from trackproof.ads.audience_create import draft_custom_segment as _impl

    return _impl(
        current_config(),
        customer_id=customer_id or current_config().ads.customer_id,
        name=name,
        urls=urls,
        keywords=keywords,
        segment_type=segment_type,
        description=description,
    )



@_tool(title="Draft a lookalike list", annotations=_WRITE, tags={"ads"})
@_safe
def draft_lookalike_list(
    name: str,
    seed_user_list_ids: _StrList,
    expansion_level: str = "BALANCED",
    country_codes: _StrList = [],  # noqa: B006
    description: str = "",
    customer_id: str = "",
) -> dict:
    """Draft a lookalike segment built from seed user lists — returns a PREVIEW.

    Google finds people similar to the members of the seed lists (from
    get_audience_lists). Lookalikes only work in Demand Gen, cannot be edited
    after creation, and stay ineligible while the seeds together have fewer
    than 100 matched people. The applied result returns user_list_id for
    draft_demand_gen_audience.

    Args:
        name: List name, unique in the account.
        seed_user_list_ids: Numeric ids of the "your data" lists to learn from.
        expansion_level: NARROW (most similar, smallest reach), BALANCED
            (default) or BROAD.
        country_codes: Two-letter country codes where to look for similar
            people, e.g. ["IT"].
        description: Optional description.
        customer_id: Google Ads customer ID (digits, dashes optional).
            Defaults to the configured account.
    """
    from trackproof.ads.audience_create import draft_lookalike_list as _impl

    return _impl(
        current_config(),
        customer_id=customer_id or current_config().ads.customer_id,
        name=name,
        seed_user_list_ids=seed_user_list_ids,
        expansion_level=expansion_level,
        country_codes=country_codes,
        description=description,
    )



@_tool(title="Draft a Demand Gen audience", annotations=_WRITE, tags={"ads"})
@_safe
def draft_demand_gen_audience(
    name: str,
    custom_audience_ids: _StrList = [],  # noqa: B006
    user_list_ids: _StrList = [],  # noqa: B006
    ad_group_id: str = "",
    description: str = "",
    customer_id: str = "",
) -> dict:
    """Draft a reusable audience from custom segments and user lists — returns a PREVIEW.

    Combines custom segments (draft_custom_segment) and "your data" lists,
    lookalikes included (get_audience_lists, draft_lookalike_list): a person
    in ANY of them is in the audience. With ad_group_id the audience is also
    attached to that Demand Gen ad group in the same request, which limits
    the ad group to these people. When that ad group is running (campaign and
    ad group enabled), reach shrinks at once, so the plan needs a double
    confirmation. For Search campaigns use draft_audience_attachment instead.

    Args:
        name: Audience name, unique in the account.
        custom_audience_ids: Custom segment ids.
        user_list_ids: User list ids (remarketing, customer and lookalike lists).
        ad_group_id: Optional Demand Gen ad group to attach the audience to.
        description: Optional description.
        customer_id: Google Ads customer ID (digits, dashes optional).
            Defaults to the configured account.
    """
    from trackproof.ads.audience_create import draft_demand_gen_audience as _impl

    return _impl(
        current_config(),
        customer_id=customer_id or current_config().ads.customer_id,
        name=name,
        custom_audience_ids=custom_audience_ids,
        user_list_ids=user_list_ids,
        ad_group_id=ad_group_id,
        description=description,
    )



@_tool(title="Draft audience attachment", annotations=_WRITE, tags={"ads"})
@_safe
def draft_audience_attachment(
    campaign_id: str = "",
    ad_group_id: str = "",
    user_list_ids: _StrList = [],  # noqa: B006
    segment_ids: _StrList = [],  # noqa: B006
    custom_audience_ids: _StrList = [],  # noqa: B006
    combined_audience_ids: _StrList = [],  # noqa: B006
    mode: str = "observation",
    exclude: bool = False,
    customer_id: str = "",
) -> dict:
    """Draft attaching audiences to a campaign or ad group as observation, targeting or exclusion: returns a PREVIEW.

    Observation (the default) keeps the reach: the audiences adjust bids and
    show up in reports. Targeting narrows delivery to the audiences and needs
    a double confirmation. Exclusions keep the people out and leave the mode
    alone. The draft refuses combinations Google does not allow (custom
    segments on Search, combined segments outside Search, audiences at both
    campaign and ad group level) and lists that cannot serve; Performance Max
    is refused with a pointer to draft_asset_group_signals. Nothing changes
    until confirm_and_apply applies the plan_id; a dry run has Google
    validate it.

    Args:
        campaign_id: Numeric campaign id. Pass this or ad_group_id.
        ad_group_id: Numeric ad group id. Pass this or campaign_id.
        user_list_ids: Remarketing or customer lists (user_list_id from
            get_audience_lists).
        segment_ids: In-market or affinity segments (segment_id from
            search_audience_segments).
        custom_audience_ids: Custom segments (custom_audience_id from
            get_audience_lists); Display and Video only.
        combined_audience_ids: Combined segments (combined_audience_id from
            get_audience_lists); Search only.
        mode: "observation" (default) or "targeting". Ignored for exclusions.
        exclude: True to exclude the audiences instead of adding them.
        customer_id: Google Ads customer ID (digits, dashes optional).
            Defaults to the configured account.
    """
    from trackproof.ads.audiences import draft_audience_attachment as _impl

    return _impl(
        current_config(),
        customer_id=customer_id or current_config().ads.customer_id,
        campaign_id=campaign_id,
        ad_group_id=ad_group_id,
        user_list_ids=user_list_ids,
        segment_ids=segment_ids,
        custom_audience_ids=custom_audience_ids,
        combined_audience_ids=combined_audience_ids,
        mode=mode,
        exclude=exclude,
    )


@_tool(title="Shopping product performance", annotations=_READONLY, tags={"ads"})
@_safe
def get_shopping_product_performance(
    date_range_start: str = "",
    date_range_end: str = "",
    campaign_id: str = "",
    limit: int = 50,
    customer_id: str = "",
) -> dict:
    """Spend, clicks, conversions, CPA and ROAS per product across Shopping and Performance Max.

    Each product (item id) is summed over the campaigns it ran in. Returns
    the account totals, the top products by spend, and the products that
    spent without a conversion, with insights on what to do with them.

    Args:
        date_range_start: Start date "YYYY-MM-DD". Both dates empty means
            the last 30 days.
        date_range_end: End date "YYYY-MM-DD" (inclusive).
        campaign_id: Optional numeric campaign id to limit the report to.
        limit: Maximum number of products to return (1-200, default 50).
        customer_id: Google Ads customer ID (digits, dashes optional).
            Defaults to the configured account.
    """
    from trackproof.ads.shopping import get_shopping_product_performance as _impl

    return _impl(
        current_config(),
        customer_id=customer_id or current_config().ads.customer_id,
        date_range_start=date_range_start,
        date_range_end=date_range_end,
        campaign_id=campaign_id,
        limit=limit,
    )


@_tool(title="Asset group signals", annotations=_READONLY, tags={"ads"})
@_safe
def get_asset_group_signals(asset_group_id: str, customer_id: str = "") -> dict:
    """Search themes and the audience signal of a Performance Max asset group, plus the account's audiences.

    Returns each search theme and audience signal with its signal_id and
    approval status, the enabled audiences of the account that can become
    the group's audience signal (audience_id, name), and insights when a
    group has no themes or no audience signal.

    Args:
        asset_group_id: Numeric asset group id (from get_pmax_performance).
        customer_id: Google Ads customer ID (digits, dashes optional).
            Defaults to the configured account.
    """
    from trackproof.ads.pmax import get_asset_group_signals as _impl

    return _impl(current_config(), customer_id=customer_id or current_config().ads.customer_id, asset_group_id=asset_group_id)


@_tool(title="Draft Performance Max signal changes", annotations=_WRITE, tags={"ads"})
@_safe
def draft_asset_group_signals(
    asset_group_id: str,
    add_search_themes: _StrList = [],  # noqa: B006
    audience_id: str = "",
    remove_signal_ids: _StrList = [],  # noqa: B006
    customer_id: str = "",
) -> dict:
    """Draft adding search themes or an audience signal to a Performance Max asset group, or removing signals — PREVIEW.

    Signals are hints that steer Performance Max, not targeting. A group has
    at most one audience signal and up to 50 search themes; replacing the
    audience means removing the current one in the same draft. Themes already
    on the group are skipped. Nothing changes until confirm_and_apply applies
    the plan_id; a dry run has Google validate it.

    Args:
        asset_group_id: Numeric asset group id (from get_pmax_performance).
        add_search_themes: Search themes to add, short phrases people search
            for (at most 80 characters each).
        audience_id: Audience to set as the group's audience signal (from
            get_asset_group_signals available_audiences).
        remove_signal_ids: Signals to remove (signal_id from
            get_asset_group_signals).
        customer_id: Google Ads customer ID (digits, dashes optional).
            Defaults to the configured account.
    """
    from trackproof.ads.pmax import draft_asset_group_signals as _impl

    return _impl(
        current_config(),
        customer_id=customer_id or current_config().ads.customer_id,
        asset_group_id=asset_group_id,
        add_search_themes=add_search_themes,
        audience_id=audience_id,
        remove_signal_ids=remove_signal_ids,
    )


@_tool(title="Draft Performance Max product exclusions", annotations=_WRITE, tags={"ads"})
@_safe
def draft_pmax_product_exclusions(
    asset_group_id: str,
    exclude_values: _StrList,
    dimension: str = "item_id",
    customer_id: str = "",
) -> dict:
    """Draft which products a retail Performance Max asset group excludes — returns a PREVIEW.

    Sets the full list of excluded values on one product dimension (item id,
    brand or a custom label); everything else stays included. Pass the
    complete list each time: values left out are included again, and an
    empty list includes all products. Works on asset groups that advertise
    all products or are already split on that one dimension; more complex
    product filters are refused and stay a job for Google Ads. The filter is
    rebuilt in one atomic request. Nothing changes until confirm_and_apply
    applies the plan_id; a dry run has Google validate it.

    Args:
        asset_group_id: Numeric asset group id of a Performance Max campaign
            with a Merchant Center feed (from get_pmax_performance).
        exclude_values: Every value to exclude, e.g. item ids from the feed,
            brand names or custom label values. [] removes all exclusions.
        dimension: "item_id" (default), "brand", or "custom_label_0" to
            "custom_label_4".
        customer_id: Google Ads customer ID (digits, dashes optional).
            Defaults to the configured account.
    """
    from trackproof.ads.pmax import draft_pmax_product_exclusions as _impl

    return _impl(
        current_config(),
        customer_id=customer_id or current_config().ads.customer_id,
        asset_group_id=asset_group_id,
        dimension=dimension,
        exclude_values=exclude_values,
    )


@_tool(title="Draft a Performance Max asset group", annotations=_WRITE, tags={"ads"})
@_safe
def draft_asset_group(
    campaign_id: str,
    asset_group_name: str,
    final_url: str = "",
    headlines: _StrListOpt = None,
    long_headlines: _StrListOpt = None,
    descriptions: _StrListOpt = None,
    marketing_image_asset_ids: _StrListOpt = None,
    square_image_asset_ids: _StrListOpt = None,
    portrait_image_asset_ids: _StrListOpt = None,
    youtube_video_ids: _StrListOpt = None,
    business_name: str = "",
    logo_asset_ids: _StrListOpt = None,
    landscape_logo_asset_ids: _StrListOpt = None,
    search_themes: _StrListOpt = None,
    product_filter_dimension: str = "",
    product_filter_values: _StrListOpt = None,
    customer_id: str = "",
) -> dict:
    """Draft a further asset group in an existing Performance Max campaign — returns a PREVIEW.

    Creates the asset group PAUSED with its texts, library images, videos,
    search themes and, in a campaign with a Merchant Center feed, its product
    filter, in one request (Google refuses an asset group without its
    minimum assets). Use a second asset group for another product line,
    audience or landing page in the same campaign. A campaign with brand
    guidelines (all newer ones) keeps the business name and logos on the
    campaign: leave them out then; an older campaign without them needs both
    here. In a retail campaign the asset group may have no assets at all
    (Google builds the ads from the feed). Nothing changes until
    confirm_and_apply applies the plan_id; a dry run has Google validate it.

    Args:
        campaign_id: Numeric id of the Performance Max campaign (from
            get_pmax_performance).
        asset_group_name: Name of the new asset group, unique in the campaign.
        final_url: Landing page, checked for reachability. Required unless
            the asset group runs on the feed alone.
        headlines: 3 to 15 headlines, up to 30 characters each.
        long_headlines: 1 to 5 long headlines, up to 90 characters each.
        descriptions: 2 to 5 descriptions, up to 90 characters; one must
            have 60 characters or fewer.
        marketing_image_asset_ids: 1 to 20 landscape images (1.91:1) from
            the asset library (draft_library_image_assets uploads them).
        square_image_asset_ids: 1 to 20 square images (1:1).
        portrait_image_asset_ids: Optional portrait images (4:5).
        youtube_video_ids: Optional YouTube video IDs, up to 5.
        business_name: Only for campaigns without brand guidelines: up to
            25 characters.
        logo_asset_ids: Only for campaigns without brand guidelines: 1 to 5
            square logos.
        landscape_logo_asset_ids: Only for campaigns without brand
            guidelines: optional 4:1 logos.
        search_themes: Optional search themes (up to 50, 80 characters each).
        product_filter_dimension: Retail campaigns only: "item_id", "brand"
            or "custom_label_0" to "custom_label_4" to advertise only some
            products. Empty advertises all products.
        product_filter_values: The values of that dimension whose products
            this asset group advertises, exactly as in the feed.
        customer_id: Google Ads customer ID (digits, dashes optional).
            Defaults to the configured account.
    """
    from trackproof.ads.pmax_asset_group import draft_asset_group as _impl

    return _impl(
        current_config(),
        customer_id=customer_id or current_config().ads.customer_id,
        campaign_id=campaign_id,
        asset_group_name=asset_group_name,
        final_url=final_url,
        headlines=headlines,
        long_headlines=long_headlines,
        descriptions=descriptions,
        business_name=business_name,
        marketing_image_asset_ids=marketing_image_asset_ids,
        square_image_asset_ids=square_image_asset_ids,
        portrait_image_asset_ids=portrait_image_asset_ids,
        logo_asset_ids=logo_asset_ids,
        landscape_logo_asset_ids=landscape_logo_asset_ids,
        youtube_video_ids=youtube_video_ids,
        search_themes=search_themes,
        product_filter_dimension=product_filter_dimension,
        product_filter_values=product_filter_values,
    )


@_tool(title="Shopping product groups", annotations=_READONLY, tags={"ads"})
@_safe
def get_shopping_product_groups(ad_group_id: str = "", campaign_id: str = "", customer_id: str = "") -> dict:
    """The product groups of a Standard Shopping ad group, or of every ad group of a Shopping campaign.

    Each group with its value, max CPC or exclusion, and its last 30 days
    (impressions, clicks, cost, conversions, conversion value), plus the
    "everything else" group. Trees split on one level by item id, brand,
    product type or a custom label are marked editable for
    draft_shopping_product_groups; deeper trees are listed node by node.

    Args:
        ad_group_id: Numeric id of a Shopping product ad group.
        campaign_id: Numeric id of a Standard Shopping campaign, instead of
            ad_group_id.
        customer_id: Google Ads customer ID (digits, dashes optional).
            Defaults to the configured account.
    """
    from trackproof.ads.shopping_groups import get_shopping_product_groups as _impl

    return _impl(
        current_config(),
        customer_id=customer_id or current_config().ads.customer_id,
        ad_group_id=ad_group_id,
        campaign_id=campaign_id,
    )


@_tool(title="Draft Shopping product groups", annotations=_WRITE, tags={"ads"})
@_safe
def draft_shopping_product_groups(
    ad_group_id: str,
    dimension: str = "",
    groups: _DictListOpt = None,
    everything_else_bid: float | None = None,
    everything_else_excluded: bool = False,
    customer_id: str = "",
) -> dict:
    """Draft the product groups of a Standard Shopping ad group — returns a PREVIEW.

    Pass the complete split: one dimension, each value with its own max CPC
    or excluded, and what happens to everything else. Values left out go
    back into "everything else". When the dimension stays, only the groups
    that differ change (bids in place, so their history stays); another
    dimension rebuilds the tree in one request. Bid raises are capped by
    max_bid_increase_pct against the bid those products get now; under
    Maximize clicks or Target ROAS Google sets the bids, so only exclusions
    can change there. Performance Max products are filtered per asset group
    instead (draft_pmax_product_exclusions). Nothing changes until
    confirm_and_apply applies the plan_id; a dry run has Google validate it.

    Args:
        ad_group_id: Numeric id of a Shopping product ad group (from
            get_shopping_product_groups).
        dimension: "brand", "item_id", "product_type" (level 1) or
            "custom_label_0" to "custom_label_4". Empty: one group for all
            products.
        groups: Objects {"value": "Acme", "bid": 0.8} or {"value": "Acme",
            "excluded": true}. A group without a bid keeps the bid its
            products get now. Values exactly as in the feed.
        everything_else_bid: Max CPC for every product not listed. Empty
            keeps the current one.
        everything_else_excluded: True advertises only the listed groups.
        customer_id: Google Ads customer ID (digits, dashes optional).
            Defaults to the configured account.
    """
    from trackproof.ads.shopping_groups import draft_shopping_product_groups as _impl

    return _impl(
        current_config(),
        customer_id=customer_id or current_config().ads.customer_id,
        ad_group_id=ad_group_id,
        dimension=dimension,
        groups=groups,
        everything_else_bid=everything_else_bid,
        everything_else_excluded=everything_else_excluded,
    )


@_tool(title="Conversion value rules", annotations=_READONLY, tags={"ads"})
@_safe
def get_conversion_value_rules(customer_id: str = "") -> dict:
    """The account's conversion value rules: what makes a conversion worth more or less.

    Returns each rule set (the whole account, or one campaign, which then
    ignores the account's rules) with its rules in the order Google checks
    them (the first match wins), each rule as a sentence ("location Austria:
    value x1.3"), rules that belong to no set and do nothing, and the
    enabled campaigns that bid on conversion value, the only ones whose bids
    the rules change.

    Args:
        customer_id: Google Ads customer ID (digits, dashes optional).
            Defaults to the configured account.
    """
    from trackproof.ads.value_rules import get_conversion_value_rules as _impl

    return _impl(current_config(), customer_id=customer_id or current_config().ads.customer_id)


@_tool(title="Draft a conversion value rule", annotations=_WRITE, tags={"ads"})
@_safe
def draft_conversion_value_rule(
    action: str = "create",
    rule_id: str = "",
    scope: str = "",
    campaign_id: str = "",
    devices: _StrListOpt = None,
    location_ids: _StrListOpt = None,
    excluded_location_ids: _StrListOpt = None,
    location_match: str = "ANY",
    audience_ids: _StrListOpt = None,
    multiply_by: float | None = None,
    add_value: float | None = None,
    customer_id: str = "",
) -> dict:
    """Draft a conversion value rule (create, update, pause, enable, remove) — returns a PREVIEW.

    A value rule makes conversions worth more or less when a condition holds
    (a location, a device, an audience): "sales from Austria are worth 1.3x".
    Bids change only in campaigns on target ROAS, Maximize conversion value
    or Performance Max; elsewhere only the reported values change, from now
    on. TrackProof adds the rule to the rule set of its scope (the account, or
    one campaign) or creates that set, in one request; Google allows at most
    two kinds of condition per set and checks rules in order. Account-wide
    rules, factors of 2 or more (or 0.5) and removals need a double
    confirmation. Nothing changes until confirm_and_apply applies the
    plan_id; a dry run has Google validate the whole request.

    Args:
        action: "create" (default), "update" (new value), "pause", "enable"
            or "remove".
        rule_id: For update, pause, enable and remove: the id from
            get_conversion_value_rules.
        scope: "account" for a rule on the whole account (create only).
        campaign_id: Or the one campaign the rule is for (create only).
        devices: Condition: MOBILE, DESKTOP and/or TABLET.
        location_ids: Condition: geo target ids (e.g. 2040 Austria).
        excluded_location_ids: Condition: everywhere except these geo ids.
        location_match: "ANY" (people in or interested in the places,
            default) or "LOCATION_OF_PRESENCE" (people in them).
        audience_ids: Condition: user list ids (get_audience_lists).
        multiply_by: Value factor, 0.5 to 10 (1.3 = 30% more).
        add_value: Amount added to each conversion's value, in the account
            currency.
        customer_id: Google Ads customer ID (digits, dashes optional).
            Defaults to the configured account.
    """
    from trackproof.ads.value_rules import draft_conversion_value_rule as _impl

    return _impl(
        current_config(),
        customer_id=customer_id or current_config().ads.customer_id,
        action=action,
        rule_id=rule_id,
        scope=scope,
        campaign_id=campaign_id,
        devices=devices,
        location_ids=location_ids,
        excluded_location_ids=excluded_location_ids,
        location_match=location_match,
        audience_ids=audience_ids,
        multiply_by=multiply_by,
        add_value=add_value,
    )


@_tool(title="Seasonality adjustments and data exclusions", annotations=_READONLY, tags={"ads"})
@_safe
def get_smart_bidding_events(include_past: bool = False, customer_id: str = "") -> dict:
    """The account's seasonality adjustments and data exclusions, current and upcoming.

    Seasonality adjustments tell Smart Bidding in advance that the
    conversion rate will change for a short period (a sale); data exclusions
    tell it to ignore a period whose conversion data is wrong (a tracking
    outage). Each comes with its id, name, period (account time zone, end
    exclusive), scope (campaigns, channels or the whole account), devices,
    the conversion rate change of a seasonality adjustment, and whether it
    is upcoming, running or past.

    Args:
        include_past: Also list the ones that have ended.
        customer_id: Google Ads customer ID (digits, dashes optional).
            Defaults to the configured account.
    """
    from trackproof.ads.bidding_events import get_smart_bidding_events as _impl

    return _impl(
        current_config(),
        customer_id=customer_id or current_config().ads.customer_id,
        include_past=include_past,
    )


@_tool(title="Draft a seasonality adjustment", annotations=_WRITE, tags={"ads"})
@_safe
def draft_seasonality_adjustment(
    action: str = "create",
    adjustment_id: str = "",
    name: str = "",
    start: str = "",
    end: str = "",
    conversion_rate_change_pct: float | None = None,
    campaign_ids: _StrListOpt = None,
    channels: _StrListOpt = None,
    scope: str = "",
    devices: _StrListOpt = None,
    description: str = "",
    customer_id: str = "",
) -> dict:
    """Draft a seasonality adjustment for Smart Bidding (create, change or remove) — returns a PREVIEW.

    Tells Smart Bidding in advance that the conversion rate will change for
    a short future period, such as a sale or a launch, so it bids for that
    at once and goes back afterwards. Only Smart Bidding uses it (target
    CPA, target ROAS, Maximize conversions, Maximize conversion value). The
    period is at most 14 days (Google recommends one to seven) and must lie
    ahead. A change of 50% or more, or one for whole channels or the whole
    account, needs a double confirmation. Nothing changes until
    confirm_and_apply applies the plan_id; a dry run has Google validate it.

    Args:
        action: "create" (default), "update" or "remove".
        adjustment_id: For update and remove: the id from
            get_smart_bidding_events.
        name: What the period is, e.g. "Black Friday sale".
        start: First moment, YYYY-MM-DD (start of that day) or
            YYYY-MM-DD HH:MM, in the account's time zone.
        end: YYYY-MM-DD (to the end of that day) or YYYY-MM-DD HH:MM
            (exclusive), in the account's time zone.
        conversion_rate_change_pct: Expected change of the conversion rate
            in percent, -90 to 900: 40 for a sale that converts 40% better.
        campaign_ids: Campaigns it applies to. Exactly one of campaign_ids,
            channels or scope="account".
        channels: SEARCH, SHOPPING and/or DISPLAY: every campaign of these
            channels, including ones created during the period.
        scope: "account" for every campaign of the account.
        devices: Optional: DESKTOP, MOBILE, TABLET. Empty: all devices.
        description: Optional note.
        customer_id: Google Ads customer ID (digits, dashes optional).
            Defaults to the configured account.
    """
    from trackproof.ads.bidding_events import draft_seasonality_adjustment as _impl

    return _impl(
        current_config(),
        customer_id=customer_id or current_config().ads.customer_id,
        action=action,
        adjustment_id=adjustment_id,
        name=name,
        start=start,
        end=end,
        conversion_rate_change_pct=conversion_rate_change_pct,
        campaign_ids=campaign_ids,
        channels=channels,
        scope=scope,
        devices=devices,
        description=description,
    )


@_tool(title="Draft a data exclusion", annotations=_WRITE, tags={"ads"})
@_safe
def draft_data_exclusion(
    action: str = "create",
    exclusion_id: str = "",
    name: str = "",
    start: str = "",
    end: str = "",
    campaign_ids: _StrListOpt = None,
    channels: _StrListOpt = None,
    scope: str = "",
    devices: _StrListOpt = None,
    description: str = "",
    customer_id: str = "",
) -> dict:
    """Draft a data exclusion for Smart Bidding (create, change or remove) — returns a PREVIEW.

    Tells Smart Bidding to ignore the conversion data of a period that is
    wrong, such as days when conversion tracking was broken, so it does not
    lower its bids because of missing conversions. Only Smart Bidding uses
    it. The period is at most 14 days and usually lies in the past.
    Removing one lets Smart Bidding learn from that period again. Nothing
    changes until confirm_and_apply applies the plan_id; a dry run has
    Google validate it.

    Args:
        action: "create" (default), "update" or "remove".
        exclusion_id: For update and remove: the id from
            get_smart_bidding_events.
        name: What happened, e.g. "Tracking outage after the site update".
        start: First moment, YYYY-MM-DD (start of that day) or
            YYYY-MM-DD HH:MM, in the account's time zone.
        end: YYYY-MM-DD (to the end of that day) or YYYY-MM-DD HH:MM
            (exclusive), in the account's time zone.
        campaign_ids: Campaigns it applies to. Exactly one of campaign_ids,
            channels or scope="account".
        channels: SEARCH, SHOPPING and/or DISPLAY: every campaign of these
            channels.
        scope: "account" for every campaign of the account.
        devices: Optional: DESKTOP, MOBILE, TABLET. Empty: all devices.
        description: Optional note.
        customer_id: Google Ads customer ID (digits, dashes optional).
            Defaults to the configured account.
    """
    from trackproof.ads.bidding_events import draft_data_exclusion as _impl

    return _impl(
        current_config(),
        customer_id=customer_id or current_config().ads.customer_id,
        action=action,
        exclusion_id=exclusion_id,
        name=name,
        start=start,
        end=end,
        campaign_ids=campaign_ids,
        channels=channels,
        scope=scope,
        devices=devices,
        description=description,
    )


@_tool(title="Experiments", annotations=_READONLY, tags={"ads"})
@_safe
def get_experiments(campaign_id: str = "", customer_id: str = "") -> dict:
    """The account's Google Ads experiments: status, dates, arms and results so far.

    Each experiment with its control and treatment arm (traffic split,
    campaign, bidding), and once it has run, each arm's clicks, cost,
    conversions, CTR, CPC, CPA, conversion rate and ROAS over the run, plus
    the treatment's change against the control. Statuses: SETUP (being
    set up, not serving), INITIATED (being scheduled), ENABLED (scheduled or
    running), HALTED (ended), PROMOTED, GRADUATED.

    Args:
        campaign_id: Optional: only experiments of this base campaign.
        customer_id: Google Ads customer ID (digits, dashes optional).
            Defaults to the configured account.
    """
    from trackproof.ads.experiments import get_experiments as _impl

    return _impl(
        current_config(),
        customer_id=customer_id or current_config().ads.customer_id,
        campaign_id=campaign_id,
    )


@_tool(title="Draft an experiment", annotations=_WRITE, tags={"ads"})
@_safe
def draft_experiment(
    campaign_id: str,
    name: str,
    bidding_strategy: str = "",
    target_cpa: float = 0,
    target_roas: float = 0,
    max_cpc: float = 0,
    traffic_split: int = 50,
    start_date: str = "",
    end_date: str = "",
    suffix: str = "[experiment]",
    description: str = "",
    customer_id: str = "",
) -> dict:
    """Draft a custom experiment that tests a bidding change on part of a campaign's traffic — returns a PREVIEW.

    The control arm keeps the Search or Display campaign as it is; the
    treatment arm is a copy with another bidding strategy or target, and
    gets traffic_split percent of the traffic and budget. Applying creates
    the experiment and its arms, changes the treatment's bidding and
    schedules it; when a step fails the experiment is removed again. Judge
    the result with get_experiments after two to four weeks, then end it or
    promote the treatment with draft_end_experiment. Nothing changes until
    confirm_and_apply applies the plan_id.

    Args:
        campaign_id: Numeric id of the Search or Display campaign to test on.
        name: Experiment name, unique in the account.
        bidding_strategy: The treatment's strategy: MAXIMIZE_CONVERSIONS,
            TARGET_CPA, MAXIMIZE_CONVERSION_VALUE, TARGET_ROAS, TARGET_SPEND
            (Maximize clicks) or MANUAL_CPC. Empty with a target tests that
            target on the matching strategy.
        target_cpa: Target CPA in the account currency (Maximize conversions).
        target_roas: Target ROAS as a factor, 3.5 = 350% (Maximize conversion
            value).
        max_cpc: CPC ceiling for TARGET_SPEND.
        traffic_split: The treatment's share of traffic in percent, 1 to 99
            (default 50, which gives a clear result fastest).
        start_date: Optional first day, YYYY-MM-DD; default as soon as it
            is scheduled.
        end_date: Optional last day, YYYY-MM-DD; without one Google ends
            it about twelve weeks after the start.
        suffix: Appended to the experiment campaign's name, after a space.
        description: Optional description.
        customer_id: Google Ads customer ID (digits, dashes optional).
            Defaults to the configured account.
    """
    from trackproof.ads.experiments import draft_experiment as _impl

    return _impl(
        current_config(),
        customer_id=customer_id or current_config().ads.customer_id,
        campaign_id=campaign_id,
        name=name,
        bidding_strategy=bidding_strategy,
        target_cpa=target_cpa,
        target_roas=target_roas,
        max_cpc=max_cpc,
        traffic_split=traffic_split,
        start_date=start_date,
        end_date=end_date,
        suffix=suffix,
        description=description,
    )


@_tool(title="Draft an AI Max or broad match experiment", annotations=_WRITE, tags={"ads"})
@_safe
def draft_feature_experiment(
    campaign_id: str,
    feature: str,
    name: str,
    start_date: str = "",
    end_date: str = "",
    text_asset_automation: bool = True,
    final_url_expansion: bool = False,
    description: str = "",
    customer_id: str = "",
) -> dict:
    """Draft an experiment that tests AI Max or broad match inside one Search campaign — returns a PREVIEW.

    Google splits the campaign's traffic 50/50 and turns the feature on for
    the treatment half only; no copy of the campaign is made. AI Max adds
    search term matching beyond the keywords, with text customization and
    final URL expansion as chosen; broad match lets the campaign's keywords
    match as broad match. Refused unless the campaign uses Smart Bidding
    (both match far broader searches), and for shared budgets, which Google
    does not allow here. Judge it with get_experiments (Google's significance
    values) after four weeks or more, then end it or promote the feature to
    all traffic with draft_end_experiment. Nothing changes until
    confirm_and_apply applies the plan_id; a dry run has Google validate the
    whole request.

    Args:
        campaign_id: Numeric id of the Search campaign.
        feature: "ai_max" or "broad_match".
        name: Experiment name, unique in the account.
        start_date: Optional first day, YYYY-MM-DD; default right away.
        end_date: Optional last day, YYYY-MM-DD.
        text_asset_automation: AI Max only: let Google write text from the
            landing pages and ads for the treatment (default true, as Google
            sets it up).
        final_url_expansion: AI Max only: let Google send clicks to other
            pages of the site (default false).
        description: Optional description.
        customer_id: Google Ads customer ID (digits, dashes optional).
            Defaults to the configured account.
    """
    from trackproof.ads.experiments import draft_feature_experiment as _impl

    return _impl(
        current_config(),
        customer_id=customer_id or current_config().ads.customer_id,
        campaign_id=campaign_id,
        feature=feature,
        name=name,
        start_date=start_date,
        end_date=end_date,
        text_asset_automation=text_asset_automation,
        final_url_expansion=final_url_expansion,
        description=description,
    )


@_tool(title="Draft ending an experiment", annotations=_WRITE, tags={"ads"})
@_safe
def draft_end_experiment(experiment_id: str, action: str = "end", customer_id: str = "") -> dict:
    """Draft ending a running experiment, or promoting its treatment — returns a PREVIEW.

    "end" stops the experiment campaign; the base campaign gets all its
    traffic again with its own settings. "promote" copies the treatment's
    changes onto the base campaign for all its traffic and ends the
    experiment (double confirmation: going back means changing the campaign
    by hand). Nothing changes until confirm_and_apply applies the plan_id;
    a dry run has Google validate it.

    Args:
        experiment_id: Numeric experiment id (from get_experiments).
        action: "end" (default) or "promote".
        customer_id: Google Ads customer ID (digits, dashes optional).
            Defaults to the configured account.
    """
    from trackproof.ads.experiments import draft_end_experiment as _impl

    return _impl(
        current_config(),
        customer_id=customer_id or current_config().ads.customer_id,
        experiment_id=experiment_id,
        action=action,
    )


@_tool(title="Draft Performance Max asset changes", annotations=_WRITE, tags={"ads"})
@_safe
def draft_asset_group_assets(
    asset_group_id: str,
    headlines: _StrList = [],  # noqa: B006
    long_headlines: _StrList = [],  # noqa: B006
    descriptions: _StrList = [],  # noqa: B006
    business_name: str = "",
    images: _DictList = [],  # noqa: B006
    youtube_video_ids: _StrList = [],  # noqa: B006
    remove_asset_ids: _StrList = [],  # noqa: B006
    customer_id: str = "",
) -> dict:
    """Draft adding and/or removing assets of a Performance Max asset group — returns a PREVIEW.

    Adds new text, image and YouTube assets and unlinks existing ones in one
    atomic request, so an asset is replaced without the group dropping below
    Google's minimums (3 headlines, 1 long headline, 2 descriptions, one of
    them at most 60 characters). Texts already in the group are skipped.
    Images are checked and sorted by aspect ratio; removed assets stay in the
    account's asset library. The preview lists the asset counts per type
    after the change. Nothing changes until confirm_and_apply applies the
    plan_id; a dry run has Google validate it.

    Args:
        asset_group_id: Numeric asset group id (from get_pmax_performance or
            get_pmax_assets).
        headlines: Headlines to add, at most 30 characters each (up to 15 in
            the group).
        long_headlines: Long headlines to add, at most 90 characters (up to 5).
        descriptions: Descriptions to add, at most 90 characters (up to 5).
        business_name: Business name to add, at most 25 characters (one per
            group).
        images: Images to add, each {"url": "..."} or {"upload_id": "up_..."}
            with an optional "role": "marketing" (default; landscape 1.91:1,
            square 1:1 or portrait 4:5 by aspect ratio), "logo" (1:1) or
            "landscape_logo" (4:1). PNG, JPEG or GIF up to 5120 KB.
        youtube_video_ids: YouTube video ids to add (the 11 characters after
            "v=" in the URL), up to 5 per group.
        remove_asset_ids: Asset ids to unlink from the group (from
            get_pmax_assets).
        customer_id: Google Ads customer ID (digits, dashes optional).
            Defaults to the configured account.
    """
    from trackproof.ads.pmax import draft_asset_group_assets as _impl

    return _impl(
        current_config(),
        customer_id=customer_id or current_config().ads.customer_id,
        asset_group_id=asset_group_id,
        headlines=headlines,
        long_headlines=long_headlines,
        descriptions=descriptions,
        business_name=business_name,
        images=images,
        youtube_video_ids=youtube_video_ids,
        remove_asset_ids=remove_asset_ids,
    )


@_tool(title="Draft a Shopping campaign", annotations=_WRITE, tags={"ads"})
@_safe
def draft_shopping_campaign(
    campaign_name: str,
    daily_budget: float,
    merchant_id: str,
    product_bid: float,
    geo_target_ids: _StrList,
    bidding_strategy: str = "MANUAL_CPC",
    target_roas: float = 0,
    max_cpc: float = 0,
    campaign_priority: str = "LOW",
    feed_label: str = "",
    ad_group_name: str = "",
    search_partners_enabled: bool = False,
    customer_id: str = "",
) -> dict:
    """Draft a Standard Shopping campaign that advertises a Merchant Center feed — returns a PREVIEW.

    Creates the budget, the campaign (PAUSED), a product ad group with its
    Shopping ad, and one "All products" product group, in one atomic request.
    The Merchant Center account must be linked to the Google Ads account;
    the draft checks that. Shopping campaigns take no keywords and no
    language targeting (the feed's language applies). Nothing changes until
    confirm_and_apply applies the plan_id; a dry run has Google validate it.

    Args:
        campaign_name: Name of the new campaign.
        daily_budget: Daily budget in account currency, checked against the
            max_daily_budget safety cap.
        merchant_id: Numeric Merchant Center id (from list_merchant_accounts)
            whose products the campaign advertises.
        product_bid: CPC bid of the "All products" group in account currency.
            Google requires it even when the bid strategy sets bids.
        geo_target_ids: Countries or regions as geo target constant ids, e.g.
            ["2276"] for Germany. Required.
        bidding_strategy: MANUAL_CPC (default), TARGET_SPEND (Maximize clicks)
            or TARGET_ROAS.
        target_roas: Target return on ad spend for TARGET_ROAS, e.g. 4.0 for
            400%.
        max_cpc: Optional CPC ceiling for TARGET_SPEND, in account currency.
        campaign_priority: LOW (default), MEDIUM or HIGH. With several
            Shopping campaigns on the same products, the higher priority
            serves first.
        feed_label: Optional feed label to limit the campaign to one feed of
            the Merchant Center account.
        ad_group_name: Optional ad group name; defaults to "<campaign> - All
            products".
        search_partners_enabled: Also serve on Google search partners.
        customer_id: Google Ads customer ID (digits, dashes optional).
            Defaults to the configured account.
    """
    from trackproof.ads.shopping import draft_shopping_campaign as _impl

    return _impl(
        current_config(),
        customer_id=customer_id or current_config().ads.customer_id,
        campaign_name=campaign_name,
        daily_budget=daily_budget,
        merchant_id=merchant_id,
        bidding_strategy=bidding_strategy,
        product_bid=product_bid,
        target_roas=target_roas,
        max_cpc=max_cpc,
        geo_target_ids=geo_target_ids,
        campaign_priority=campaign_priority,
        feed_label=feed_label,
        ad_group_name=ad_group_name,
        search_partners_enabled=search_partners_enabled,
    )


@_tool(title="Draft a campaign", annotations=_WRITE, tags={"ads"})
@_safe
def draft_campaign(
    campaign_name: str,
    daily_budget: float,
    bidding_strategy: str,
    geo_target_ids: _StrListOpt = None,
    language_ids: _StrListOpt = None,
    customer_id: str = "",
    target_cpa: float = 0,
    target_roas: float = 0,
    channel_type: str = "SEARCH",
    ad_group_name: str = "",
    keywords: _DictListOpt = None,
    search_partners_enabled: bool = False,
    display_network_enabled: bool | None = None,
    display_expansion_enabled: bool | None = None,
    max_cpc: float = 0,
    location_option: str = "",
    negative_location_option: str = "",
    tracking_url_template: str | None = None,
    final_url_suffix: str | None = None,
    url_custom_parameters: _DictListOpt = None,
    geo_exclude_ids: _StrListOpt = None,
    ad_schedule: _DictListOpt = None,
    start_date: str = "",
    end_date: str = "",
    channels: _StrListOpt = None,
    optimized_targeting: bool = False,
    radius_targets: _DictListOpt = None,
) -> dict:
    """Draft a full campaign structure — returns a PREVIEW, does NOT create anything.

    Creates: CampaignBudget + Campaign (PAUSED) + AdGroup + optional Keywords
    + geo targeting (places, or a radius around an address) + language
    targeting + optional geo exclusions and ad schedule, all in one atomic
    request.
    Ads are NOT included — draft_responsive_search_ad adds them once the
    campaign exists. SEARCH and DEMAND_GEN campaigns can be created:
    Performance Max needs an asset group with all its assets in one request,
    and DISPLAY, SHOPPING and VIDEO need channel-specific settings and ad
    group types, so the draft refuses them.

    channel_type="DEMAND_GEN" creates budget + campaign (PAUSED) + one Demand
    Gen ad group with the locations and languages on the ad group (where
    Demand Gen targets). It takes campaign_name, daily_budget,
    bidding_strategy (TARGET_SPEND = Maximize clicks, MAXIMIZE_CONVERSIONS or
    TARGET_CPA), target_cpa, max_cpc, ad_group_name, geo_target_ids,
    language_ids, start_date, end_date, channels and optimized_targeting. An
    argument of the Search path that has a value (keywords, geo_exclude_ids,
    ad_schedule, target_roas, the network, location and URL options) is
    refused, not dropped. Next: draft_library_image_assets and
    draft_demand_gen_ad for the ad, and draft_demand_gen_audience to attach
    an audience to the ad group before the campaign is enabled.

    Returns a preview with a plan_id plus any warnings (e.g. a daily budget
    below 5x target CPA, MANUAL_CPC); nothing changes until confirm_and_apply
    applies the returned plan_id.

    Args:
        campaign_name: Name of the new campaign.
        daily_budget: Daily budget in the account's currency (not micros);
            must be greater than 0 and at most the config's max_daily_budget.
        bidding_strategy: MAXIMIZE_CONVERSIONS | TARGET_CPA | TARGET_ROAS |
            MAXIMIZE_CONVERSION_VALUE | TARGET_SPEND | MANUAL_CPC. BROAD
            keywords require a Smart Bidding strategy (MAXIMIZE_CONVERSIONS,
            MAXIMIZE_CONVERSION_VALUE, TARGET_CPA, TARGET_ROAS).
        geo_target_ids: REQUIRED list of geo target constant IDs, unless
            radius_targets is given.
            Common: "2276" Germany, "2040" Austria, "2756" Switzerland, "2840" USA,
            "2826" UK, "2250" France. Full list: Google Ads API geo target constants.
        language_ids: Optional list of language constant IDs. Google retired
            manual language targeting for Search campaigns in late September
            2026 (ads match on the language of the ads and landing page), so
            leave it out; when given it is still sent and the preview warns.
            Common: "1001" German, "1000" English, "1002" French, "1003" Spanish,
            "1004" Italian, "1014" Portuguese. Full list: Google Ads API
            language constants.
        customer_id: Google Ads customer ID (digits, e.g. "1234567890"). Empty
            uses the configured default account.
        target_cpa: Target cost per acquisition in the account's currency;
            required if bidding_strategy is TARGET_CPA, optional target for
            MAXIMIZE_CONVERSIONS. 0 means none.
        target_roas: Target return on ad spend as a ratio (e.g. 4.0 = 400%);
            required if bidding_strategy is TARGET_ROAS, optional target for
            MAXIMIZE_CONVERSION_VALUE. 0 means none.
        channel_type: SEARCH (default) or DEMAND_GEN. DISPLAY, SHOPPING, VIDEO
            and PERFORMANCE_MAX are refused with the reason (see above).
        ad_group_name: Name of the initial ad group. Empty uses campaign_name.
        keywords: Optional list of {"text": "keyword", "match_type":
            "EXACT|PHRASE|BROAD"} added to the initial ad group; an optional
            "final_url" gives a keyword a landing page of its own.
        search_partners_enabled: Include ads on Search partners (SEARCH
            campaigns only).
        display_network_enabled: Enable Search campaign display expansion
            (SEARCH campaigns only). Defaults to off.
        display_expansion_enabled: Alias for display_network_enabled; both must
            match when both are given.
        max_cpc: In the account's currency: the manual CPC bid for the initial
            ad group when bidding_strategy is MANUAL_CPC, or the Maximize Clicks
            CPC cap when bidding_strategy is TARGET_SPEND. Not allowed with
            other strategies; 0 means none.
        location_option: Who the geo targets reach. PRESENCE (people in or
            regularly in the locations), PRESENCE_OR_INTEREST (also people
            elsewhere who show interest in them) or SEARCH_INTEREST (people
            searching for them). Empty leaves Google's default,
            PRESENCE_OR_INTEREST. Anything but PRESENCE adds a warning.
        negative_location_option: Who the location exclusions exclude.
            PRESENCE or PRESENCE_OR_INTEREST; empty leaves Google's default,
            PRESENCE_OR_INTEREST. PRESENCE excludes fewer people (only those
            physically there), so it widens reach and the preview warns.
        tracking_url_template: Campaign tracking template, e.g.
            "{lpurl}?utm_source=google&utm_campaign={campaignid}". Must contain
            {lpurl} or a variant ({lpurl+2}, {unescapedlpurl},
            {escapedlpurl+3}, ...). Omitted leaves it unset.
        final_url_suffix: Parameters appended to the landing page URL, e.g.
            "utm_medium=cpc". Omitted leaves it unset.
        url_custom_parameters: List of {"key": "grp", "value": "b2c"}, used as
            {_grp} in the template. Keys alphanumeric, max 8 characters; values
            up to 250.
        radius_targets: Areas around a point, for a business that serves its
            surroundings: list of {"radius": 20, "unit": "km" (default) or
            "miles", and either "city" and/or "postal_code" with
            "country_code" (two letters), optionally "street_address" and
            "province_code", or "latitude" and "longitude"}. 1 km to 800 km
            (500 miles). Take the address from the user or their website,
            never guess it. Places and radius targets add up, so leave
            geo_target_ids out to serve only within the radius. A radius
            cannot be excluded. SEARCH only.
        geo_exclude_ids: Geo target constant IDs to exclude (negative location
            criteria), e.g. a city inside a targeted state. May not overlap
            geo_target_ids.
        ad_schedule: Windows the campaign serves in: list of {day_of_week
            (MONDAY..SUNDAY), start_hour 0-23, end_hour 0-24, start_minute,
            end_minute (0, 15, 30 or 45)}, whole numbers, in the account time
            zone. No overlaps, at most six a day. Once the campaign is enabled it
            serves only inside them; the preview warns about that. No double
            confirmation, since the campaign is created PAUSED.
        start_date: DEMAND_GEN only. First day the campaign runs, YYYY-MM-DD
            in the account time zone. Empty starts when it is enabled. Refused
            for SEARCH: create the campaign, then set dates with
            draft_update_campaign.
        end_date: DEMAND_GEN only. Last day the campaign runs, YYYY-MM-DD.
            Empty runs indefinitely. Refused for SEARCH, like start_date.
        channels: DEMAND_GEN only. Where the ad group serves, any of
            youtube_in_stream, youtube_in_feed, youtube_shorts, discover,
            gmail, display, maps. Empty serves on all of them, including the
            Display Network (the preview warns).
        optimized_targeting: DEMAND_GEN only. Let Google reach people outside
            the ad group's audience. Off by default. channels and
            optimized_targeting are refused for SEARCH.
    """
    from trackproof.ads.write import draft_campaign as _impl

    return _impl(
        current_config(),
        customer_id=customer_id or current_config().ads.customer_id,
        campaign_name=campaign_name,
        daily_budget=daily_budget,
        bidding_strategy=bidding_strategy,
        target_cpa=target_cpa,
        target_roas=target_roas,
        channel_type=channel_type,
        ad_group_name=ad_group_name,
        keywords=keywords,
        geo_target_ids=geo_target_ids,
        language_ids=language_ids,
        search_partners_enabled=search_partners_enabled,
        display_network_enabled=display_network_enabled,
        display_expansion_enabled=display_expansion_enabled,
        max_cpc=max_cpc,
        location_option=location_option,
        negative_location_option=negative_location_option,
        tracking_url_template=tracking_url_template,
        final_url_suffix=final_url_suffix,
        url_custom_parameters=url_custom_parameters,
        geo_exclude_ids=geo_exclude_ids,
        ad_schedule=ad_schedule,
        start_date=start_date,
        end_date=end_date,
        channels=channels,
        optimized_targeting=optimized_targeting,
        radius_targets=radius_targets,
    )


@_tool(title="Draft an ad group", annotations=_WRITE, tags={"ads"})
@_safe
def draft_ad_group(
    campaign_id: str,
    ad_group_name: str,
    keywords: _DictListOpt = None,
    customer_id: str = "",
    cpc_bid_micros: int = 0,
) -> dict:
    """Draft a new ad group within an existing campaign — returns a PREVIEW, does NOT create.

    Creates an ad group (ENABLED, type SEARCH_STANDARD) in the specified campaign,
    optionally with keywords in the same atomic operation. Only SEARCH campaigns
    are supported. Ads are not included, so the ad group cannot serve until one
    of its ads is created and enabled.

    Returns a preview with a plan_id plus warnings (BROAD keywords on a
    non-Smart-Bidding campaign, a duplicate ad group name, a CPC bid that Smart
    Bidding ignores); nothing changes until confirm_and_apply applies it.

    Args:
        campaign_id: The campaign to add the ad group to (numeric ID as returned
            by get_campaign_performance).
        ad_group_name: Name for the new ad group.
        keywords: Optional list of {"text": "keyword", "match_type":
            "EXACT|PHRASE|BROAD"}; an optional "final_url" gives a keyword a
            landing page of its own.
        customer_id: Google Ads customer ID (digits, e.g. "1234567890"). Empty
            uses the configured default account.
        cpc_bid_micros: Optional ad group CPC bid in micros (1,000,000 = one
            unit of the account's currency); only used by MANUAL_CPC campaigns.
            0 means no ad-group bid; must not be negative.
    """
    from trackproof.ads.write import draft_ad_group as _impl

    return _impl(
        current_config(),
        customer_id=customer_id or current_config().ads.customer_id,
        campaign_id=campaign_id,
        ad_group_name=ad_group_name,
        keywords=keywords,
        cpc_bid_micros=cpc_bid_micros,
    )


@_tool(title="Draft campaign changes", annotations=_WRITE, tags={"ads"})
@_safe
def draft_update_campaign(
    campaign_id: str,
    customer_id: str = "",
    bidding_strategy: str = "",
    target_cpa: float = 0,
    target_roas: float = 0,
    daily_budget: float = 0,
    geo_target_ids: _StrListOpt = None,
    language_ids: _StrListOpt = None,
    search_partners_enabled: bool | None = None,
    display_network_enabled: bool | None = None,
    display_expansion_enabled: bool | None = None,
    max_cpc: float = 0,
    location_option: str = "",
    negative_location_option: str = "",
    tracking_url_template: str | None = None,
    final_url_suffix: str | None = None,
    url_custom_parameters: _DictListOpt = None,
    keyword_match_type: str = "",
    geo_exclude_ids: _StrListOpt = None,
    ad_schedule: _DictListOpt = None,
    end_date: str | None = None,
    start_date: str | None = None,
    radius_targets: _DictListOpt = None,
) -> dict:
    """Draft an update to an existing campaign — returns a PREVIEW, does NOT apply.

    Only the parameters passed are changed; omitted ones stay as they are, and at
    least one change is required. Replacing geo targets keeps the campaign's
    negative geo exclusions (the preview lists them) unless geo_exclude_ids is
    passed too, and its radius targets unless radius_targets is passed. A budget change shows the current amount; when the budget is
    shared with other campaigns, the preview names them and needs a double
    confirmation, because the new amount covers all of them. A bidding change
    on a campaign in a portfolio bid strategy takes it out of the portfolio,
    also with a double confirmation.

    Returns a preview with a plan_id plus any warnings; nothing changes until
    confirm_and_apply applies it.

    Args:
        campaign_id: The numeric ID of the campaign to update (required).
        customer_id: Google Ads customer ID (digits, e.g. "1234567890"). Empty
            uses the configured default account.
        bidding_strategy: MAXIMIZE_CONVERSIONS | TARGET_CPA | TARGET_ROAS |
            MAXIMIZE_CONVERSION_VALUE | TARGET_SPEND | MANUAL_CPC. Empty leaves
            the strategy unchanged.
        target_cpa: Target CPA in the account's currency; required if
            bidding_strategy is TARGET_CPA. Alone, it changes the target of a
            campaign that already bids for conversions. bidding_strategy
            MAXIMIZE_CONVERSIONS without target_cpa REMOVES the current
            target: pass it again to keep it.
        target_roas: Target ROAS as a ratio (e.g. 4.0 = 400%); required if
            bidding_strategy is TARGET_ROAS. Alone, and left out next to
            MAXIMIZE_CONVERSION_VALUE, it works like target_cpa.
        daily_budget: New daily budget in the account's currency (not micros),
            at most the config's max_daily_budget. 0 leaves it unchanged. On a
            shared budget it is the amount for every campaign sharing it.
        geo_target_ids: REPLACES all targeted places; the preview shows the
            current ones (current_geo_target_ids). A place that stays keeps
            its bid adjustment. [] only together with radius_targets, to serve
            only within the radius. Common IDs: "2276" Germany, "2040" Austria, "2756"
            Switzerland, "2840" USA, "2826" UK.
        language_ids: REPLACES all campaign-level language targets; []
            removes them. Not for Search campaigns: Google retired manual
            language targeting there in late September 2026 and documents
            that existing criteria can only be removed; the preview warns.
            Common IDs: "1001" German, "1000" English, "1002" French,
            "1003" Spanish, "1004" Italian.
        search_partners_enabled: Include ads on Search partners. Omitted leaves
            the setting unchanged.
        display_network_enabled: Enable Search campaign display expansion.
            Omitted leaves the setting unchanged.
        display_expansion_enabled: Alias for display_network_enabled; both must
            match when both are given.
        max_cpc: Maximize Clicks CPC cap in the account's currency when
            bidding_strategy is TARGET_SPEND, or when the existing campaign
            already uses TARGET_SPEND. Increases are limited by the config's
            max_bid_increase_pct. 0 leaves it unchanged.
        location_option: PRESENCE | PRESENCE_OR_INTEREST | SEARCH_INTEREST.
            Who the geo targets reach; the preview shows the current value
            (current_location_option) and warns when the new one is anything
            but PRESENCE. Empty leaves it unchanged.
        negative_location_option: PRESENCE | PRESENCE_OR_INTEREST. Who the
            location exclusions exclude; the preview shows the current value.
            PRESENCE excludes fewer people (only those physically there), so
            it widens reach and the preview warns. Empty leaves it unchanged.
        tracking_url_template: Campaign tracking template; must contain {lpurl}
            or a variant. Omitted leaves it unchanged; "" removes it.
        final_url_suffix: Parameters appended to the landing page URL. Omitted
            leaves it unchanged; "" removes it.
        url_custom_parameters: List of {"key", "value"}; REPLACES the
            campaign's custom parameters. Keys alphanumeric, max 8 characters.
            Omitted leaves them unchanged; [] removes them. The preview shows
            each current value (current_tracking_url_template etc.), names any
            removal, and gives example_click: one of the campaign's final URLs
            with the campaign's options applied. It is approximate: a template
            on the ad group, ad or keyword overrides the campaign's.
        keyword_match_type: Campaign-level broad match. BROAD turns it on and
            CONVERTS every existing phrase and exact keyword in the campaign to
            broad match (the originals show as Removed; turning it off does not
            restore them), and since September 2026 Google upgrades such
            campaigns to AI Max. Refused unless the campaign uses Smart Bidding
            (MAXIMIZE_CONVERSIONS, MAXIMIZE_CONVERSION_VALUE, TARGET_CPA,
            TARGET_ROAS), checked again at apply; needs a double confirmation.
            UNSPECIFIED turns it off: no further conversions, but converted
            keywords stay broad. Moving a campaign with broad match on to a
            non-Smart bidding_strategy is refused unless the same call passes
            UNSPECIFIED. The preview shows the current value. Empty leaves it
            unchanged.
        geo_exclude_ids: REPLACES the campaign's negative location criteria.
            Omitted leaves them unchanged; [] removes them. May not overlap
            geo_target_ids. The preview shows the current ones
            (current_geo_exclude_ids); dropping any needs a double confirmation,
            because the campaign can serve there again. A location can move
            between geo_target_ids and geo_exclude_ids in one call: its old
            criterion is removed before the new one is created.
        ad_schedule: REPLACES the campaign's schedule windows (shape as in
            draft_campaign). Omitted leaves them unchanged; [] removes them, so
            the campaign serves at all hours. The preview shows the current ones
            (current_ad_schedule). A first schedule and clearing a schedule both
            need a double confirmation. Only windows that differ are removed or
            added, removals first. Apply refuses if the exclusions or windows
            changed after the preview.
        end_date: Last day the campaign runs, YYYY-MM-DD (it serves until the
            end of that day in the account time zone); must not be in the past.
            Omitted leaves it unchanged; "" removes it, so the campaign runs
            indefinitely, which needs a double confirmation. The preview shows
            the current one (current_end_date).
        start_date: First day the campaign runs, YYYY-MM-DD in the account
            time zone: today or later, e.g. to bring a scheduled start forward
            to today. Omitted leaves it unchanged; it cannot be removed, and
            Google refuses a change once the campaign has started serving.
            "Today" and "in the past" mean the date in the account time zone
            for both dates. A start after the campaign's end date, or an end
            before its start date, is refused.
        radius_targets: REPLACES the campaign's radius targets (shape as in
            draft_campaign): pass the full list you want. Omitted leaves them
            active, also when geo_target_ids changes; [] removes them, which
            is refused when no other location would be left. The preview shows
            the current ones (current_radius_targets) or those that stay
            (kept_radius_targets), and apply refuses if they changed since.
            Places and radius targets add up: to move a campaign from a
            country to a radius, pass geo_target_ids=[] in the same call.
    """
    from trackproof.ads.write import update_campaign as _impl

    return _impl(
        current_config(),
        customer_id=customer_id or current_config().ads.customer_id,
        campaign_id=campaign_id,
        bidding_strategy=bidding_strategy,
        target_cpa=target_cpa,
        target_roas=target_roas,
        daily_budget=daily_budget,
        geo_target_ids=geo_target_ids,
        language_ids=language_ids,
        search_partners_enabled=search_partners_enabled,
        display_network_enabled=display_network_enabled,
        display_expansion_enabled=display_expansion_enabled,
        max_cpc=max_cpc,
        location_option=location_option,
        negative_location_option=negative_location_option,
        tracking_url_template=tracking_url_template,
        final_url_suffix=final_url_suffix,
        url_custom_parameters=url_custom_parameters,
        keyword_match_type=keyword_match_type,
        geo_exclude_ids=geo_exclude_ids,
        ad_schedule=ad_schedule,
        end_date=end_date,
        start_date=start_date,
        radius_targets=radius_targets,
    )


@_tool(title="Draft a responsive search ad", annotations=_WRITE, tags={"ads"})
@_safe
def draft_responsive_search_ad(
    ad_group_id: str,
    headlines: _StrOrDictList,
    descriptions: _StrOrDictList,
    final_url: str,
    customer_id: str = "",
    path1: str = "",
    path2: str = "",
) -> dict:
    """Draft a Responsive Search Ad — returns a PREVIEW, does NOT create the ad.

    The preview shows exactly what will be created; confirm_and_apply executes
    the returned plan_id. The ad is created PAUSED. final_url is checked for
    reachability first and an unreachable URL is refused. Several headlines
    may pin to the same position (Google rotates them there) as long as every
    position stays fillable, by an asset pinned to it or by a distinct
    unpinned one. Mixed plain-string and dict entries are allowed within a
    single call (e.g. brand pinned to HEADLINE_1, the rest unpinned). Warnings note fewer than 8
    headlines or 3 descriptions.

    Args:
        ad_group_id: Numeric ID of the ad group that gets the ad.
        headlines: 3-15 headlines, max 30 chars each. Each entry is a plain
            string (unpinned) or {"text": "...", "pinned_field": "HEADLINE_1"};
            valid pins are HEADLINE_1, HEADLINE_2, HEADLINE_3. Keyword or
            location insertion such as {KeyWord:Drain Cleaning} counts as its
            default text, which is required.
        descriptions: 2-4 descriptions, max 90 chars each. Each entry is a plain
            string (unpinned) or {"text": "...", "pinned_field": "DESCRIPTION_1"};
            valid pins are DESCRIPTION_1, DESCRIPTION_2. Insertion tags count
            as their default text, as for headlines.
        final_url: Landing page URL the ad links to; must be reachable.
        customer_id: Google Ads customer ID (digits, e.g. "1234567890"). Empty
            uses the configured default account.
        path1: Optional first display-URL path segment (Google allows up to 15
            chars).
        path2: Optional second display-URL path segment (Google allows up to 15
            chars).
    """
    from trackproof.ads.write import draft_responsive_search_ad as _impl

    return _impl(
        current_config(),
        customer_id=customer_id or current_config().ads.customer_id,
        ad_group_id=ad_group_id,
        headlines=headlines,
        descriptions=descriptions,
        final_url=final_url,
        path1=path1,
        path2=path2,
    )


@_tool(title="Update a responsive search ad", annotations=_WRITE, tags={"ads"})
@_safe
def update_responsive_search_ad(
    ad_id: str,
    customer_id: str = "",
    headlines: _StrOrDictListOpt = None,
    descriptions: _StrOrDictListOpt = None,
    final_url: str = "",
    path1: str = "",
    path2: str = "",
    clear_path1: bool = False,
    clear_path2: bool = False,
) -> dict:
    """Update mutable fields on an existing RSA in place — returns a PREVIEW.

    Edits an existing RSA without creating a new ad; the ad keeps its ID.
    Google Ads API v23 (``AdService.MutateAds``) permits in-place mutation of
    ``final_urls``, ``path1``, ``path2``, ``headlines``, and ``descriptions``.
    At least one mutation must be requested.

    IMPORTANT: replacing headlines or descriptions is NOT a free in-place
    edit. Even though the ad ID is preserved, swapping the creative text
    RESETS the ad's asset-combination learning and performance history and
    sends the ad BACK THROUGH Google policy review — Google treats the
    creative as new for optimization. URL-only and path-only edits do not
    incur this. When headlines/descriptions change, the returned preview
    includes a ``warnings`` entry stating this trade-off before anything
    is applied.

    Returns a preview with a plan_id; nothing changes until confirm_and_apply
    applies it.

    Args:
        ad_id: Numeric ID of the existing responsive search ad.
        customer_id: Google Ads customer ID (digits, e.g. "1234567890"). Empty
            uses the configured default account.
        headlines: LIST-REPLACE: None or [] means no change; a non-empty list
            fully swaps in for the existing headlines. Google's RSA constraints
            apply: 3-15 headlines, max 30 chars each, every pin position fillable.
            Each entry is a plain string (unpinned) or {"text": "...",
            "pinned_field": "HEADLINE_1"} (HEADLINE_1-3). Insertion tags such as
            {KeyWord:Clogged Drain Service} count as their default text, which
            is required.
        descriptions: LIST-REPLACE: None or [] means no change; a non-empty list
            fully swaps in. 2-4 descriptions, max 90 chars each, pins to
            DESCRIPTION_1 or DESCRIPTION_2 with every position fillable. Same
            entry format and insertion-tag counting as headlines.
        final_url: Empty means no change; non-empty replaces the final URL and
            is checked for reachability.
        path1: Empty means no change; non-empty sets the first display path
            (max 15 chars).
        path2: Empty means no change; non-empty sets the second display path
            (max 15 chars).
        clear_path1: True sets path1 to an empty string (overrides path1).
        clear_path2: True sets path2 to an empty string (overrides path2).
    """
    from trackproof.ads.write import update_responsive_search_ad as _impl

    return _impl(
        current_config(),
        customer_id=customer_id or current_config().ads.customer_id,
        ad_id=ad_id,
        headlines=headlines,
        descriptions=descriptions,
        final_url=final_url,
        path1=path1,
        path2=path2,
        clear_path1=clear_path1,
        clear_path2=clear_path2,
    )


@_tool(title="Draft keywords", annotations=_WRITE, tags={"ads"})
@_safe
def draft_keywords(
    ad_group_id: str,
    keywords: _DictList,
    customer_id: str = "",
) -> dict:
    """Draft keyword additions — returns a PREVIEW, does NOT add keywords.

    Returns a preview with a plan_id, plus a warning when BROAD keywords go into
    a campaign without Smart Bidding; nothing changes until confirm_and_apply
    applies the returned plan_id.

    Args:
        ad_group_id: Numeric ID of the ad group that gets the keywords.
        keywords: List of {"text": "keyword phrase", "match_type":
            "EXACT|PHRASE|BROAD"}; at least one is required. An optional
            "final_url" gives a keyword a landing page of its own instead of
            the ad's; it must be reachable.
        customer_id: Google Ads customer ID (digits, e.g. "1234567890"). Empty
            uses the configured default account.
    """
    from trackproof.ads.write import draft_keywords as _impl

    return _impl(
        current_config(),
        customer_id=customer_id or current_config().ads.customer_id,
        ad_group_id=ad_group_id,
        keywords=keywords,
    )


@_tool(title="Custom conversion goals", annotations=_READONLY, tags={"ads"})
@_safe
def get_custom_conversion_goals(
    campaign_id: str = "",
    customer_id: str = "",
) -> dict:
    """Read the custom conversion goals and the campaign goal configuration.

    Returns every custom goal with its name, status and conversion actions,
    plus — optionally for one campaign — the goal config the campaign uses
    (`goal_config_level` CUSTOMER or CAMPAIGN and the assigned custom goal).

    A custom conversion goal bundles conversion actions into a named set that a
    campaign can be pointed at. Ahead of drafting, this shows which goals
    exist, which actions they contain and what a campaign currently uses.

    Args:
        campaign_id: Numeric campaign ID. When omitted, the campaign config
            is skipped.
        customer_id: Ads account ID. Defaults to the configured account.
    """
    from trackproof.ads.custom_conversion_goals import get_custom_conversion_goals as _impl

    return _impl(
        current_config(),
        customer_id=customer_id or current_config().ads.customer_id,
        campaign_id=campaign_id,
    )


@_tool(
    title="Draft a custom conversion goal",
    annotations=_WRITE,
    tags={"ads"},
)
@_safe
def draft_custom_conversion_goal(
    name: str,
    conversion_action_ids: _StrList,
    customer_id: str = "",
) -> dict:
    """Create a custom conversion goal — returns a PREVIEW.

    The goal bundles conversion actions into a named set that campaigns can
    then be pointed at with draft_assign_custom_conversion_goal. Only the goal
    is created: conversion actions are read for validation and never modified.
    It is always created ENABLED — a goal created as REMOVED would be invisible
    to every other tool, so there is nothing to plan.

    If a goal with the same name and exactly the same conversion actions
    already exists, nothing is planned and the result says `already_exists`
    with that goal's ID (REMOVED goals do not count). A name that exists with
    different actions is changed with draft_update_custom_conversion_goal.

    The returned plan_id is applied with confirm_and_apply.

    Args:
        name: Name for the new goal, e.g. "OHL | Kauf + qualifizierte Anrufe".
        conversion_action_ids: Numeric conversion action IDs. Duplicates are
            collapsed; unknown or REMOVED actions are refused.
        customer_id: Ads account ID. Defaults to the configured account.
    """
    from trackproof.ads.custom_conversion_goals import (
        draft_custom_conversion_goal as _impl,
    )

    return _impl(
        current_config(),
        customer_id=customer_id or current_config().ads.customer_id,
        name=name,
        conversion_action_ids=conversion_action_ids,
    )


@_tool(
    title="Draft changes to a custom conversion goal",
    annotations=_WRITE,
    tags={"ads"},
)
@_safe
def draft_update_custom_conversion_goal(
    custom_conversion_goal_id: str,
    name: str = "",
    conversion_action_ids: _StrList = [],  # noqa: B006
    customer_id: str = "",
) -> dict:
    """Rename and/or re-scope an existing custom conversion goal — PREVIEW.

    conversion_action_ids REPLACES the whole action list, it does not append.
    An empty parameter stays unchanged. The preview shows the action
    list before and after.

    The returned plan_id is applied with confirm_and_apply.

    Args:
        custom_conversion_goal_id: Numeric goal ID from get_custom_conversion_goals.
        name: New name. Empty leaves the name unchanged.
        conversion_action_ids: The complete new action list. Empty leaves the
            actions unchanged.
        customer_id: Ads account ID. Defaults to the configured account.
    """
    from trackproof.ads.custom_conversion_goals import draft_update_custom_conversion_goal as _impl

    return _impl(
        current_config(),
        customer_id=customer_id or current_config().ads.customer_id,
        custom_conversion_goal_id=custom_conversion_goal_id,
        name=name or None,
        conversion_action_ids=conversion_action_ids or None,
    )


@_tool(
    title="Draft assigning a custom conversion goal",
    annotations=_WRITE,
    tags={"ads"},
)
@_safe
def draft_assign_custom_conversion_goal(
    campaign_id: str,
    custom_conversion_goal_id: str,
    customer_id: str = "",
) -> dict:
    """Point a campaign at a custom conversion goal — returns a PREVIEW.

    Sets goal_config_level=CAMPAIGN and the goal on that campaign's conversion
    goal config. Nothing else changes: conversion actions, bidding, budgets and
    the account-level goals stay as they are.

    A campaign must have at least one goal configured when it switches to
    campaign level — Google answers EMPTY_CONVERSION_GOALS otherwise. That is
    why this tool assigns a goal instead of clearing goals;
    draft_clear_custom_conversion_goal goes back to the account level.

    If the campaign already uses exactly this goal, nothing is planned and the
    result says `already_configured`. The preview carries a note that changing
    what a campaign optimises for restarts its Smart Bidding learning period.

    The returned plan_id is applied with confirm_and_apply.

    Args:
        campaign_id: Numeric campaign ID to configure.
        custom_conversion_goal_id: Numeric goal ID from get_custom_conversion_goals.
        customer_id: Ads account ID. Defaults to the configured account.
    """
    from trackproof.ads.custom_conversion_goals import draft_assign_custom_conversion_goal as _impl

    return _impl(
        current_config(),
        customer_id=customer_id or current_config().ads.customer_id,
        campaign_id=campaign_id,
        custom_conversion_goal_id=custom_conversion_goal_id,
    )


@_tool(
    title="Draft clearing a custom conversion goal",
    annotations=_WRITE,
    tags={"ads"},
)
@_safe
def draft_clear_custom_conversion_goal(
    campaign_id: str,
    customer_id: str = "",
) -> dict:
    """Put a campaign back on the account-level goals — returns a PREVIEW.

    Sets goal_config_level=CUSTOMER and clears the custom goal: the rollback for
    draft_assign_custom_conversion_goal. The account-level goals themselves are
    not touched.

    The returned plan_id is applied with confirm_and_apply.

    Args:
        campaign_id: Numeric campaign ID to reset.
        customer_id: Ads account ID. Defaults to the configured account.
    """
    from trackproof.ads.custom_conversion_goals import draft_clear_custom_conversion_goal as _impl

    return _impl(
        current_config(),
        customer_id=customer_id or current_config().ads.customer_id,
        campaign_id=campaign_id,
    )


@_tool(title="Draft negative keywords", annotations=_WRITE, tags={"ads"})
@_safe
def add_negative_keywords(
    campaign_id: str,
    keywords: _StrList,
    customer_id: str = "",
    match_type: str = "EXACT",
) -> dict:
    """Draft negative keyword additions — returns a PREVIEW.

    Negative keywords prevent your ads from showing for irrelevant searches.
    They are added at campaign level. Returns a preview with a plan_id; nothing
    changes until confirm_and_apply applies it.

    Args:
        campaign_id: Numeric ID of the campaign that gets the negatives.
        keywords: Negative keyword texts; at least one is required. All share
            the same match_type.
        customer_id: Google Ads customer ID (digits, e.g. "1234567890"). Empty
            uses the configured default account.
        match_type: "EXACT" (default), "PHRASE", or "BROAD".
    """
    from trackproof.ads.write import add_negative_keywords as _impl

    return _impl(
        current_config(),
        customer_id=customer_id or current_config().ads.customer_id,
        campaign_id=campaign_id,
        keywords=keywords,
        match_type=match_type,
    )


@_tool(title="Draft negative locations", annotations=_WRITE, tags={"ads"})
@_safe
def add_negative_locations(
    campaign_id: str,
    geo_target_ids: _StrList,
    customer_id: str = "",
) -> dict:
    """Draft negative geo location additions — returns a PREVIEW.

    Excludes cities/regions from a campaign while keeping broader positive
    targets such as State of Sao Paulo. Returns a preview with a plan_id;
    nothing changes until confirm_and_apply applies it.

    Args:
        campaign_id: Numeric ID of the campaign to add the location exclusions to.
        geo_target_ids: Numeric Google geo target constant IDs to exclude (e.g.
            "1001773"). Duplicates are collapsed; non-numeric IDs are rejected.
        customer_id: Google Ads customer ID (digits, dashes optional). Defaults to
            the configured account.
    """
    from trackproof.ads.write import add_negative_locations as _impl

    return _impl(
        current_config(),
        customer_id=customer_id or current_config().ads.customer_id,
        campaign_id=campaign_id,
        geo_target_ids=geo_target_ids,
    )


@_tool(
    title="Draft a shared negative keyword list",
    annotations=_WRITE,
    tags={"ads"},
)
@_safe
def propose_negative_keyword_list(
    campaign_id: str,
    list_name: str,
    keywords: _StrList,
    customer_id: str = "",
    match_type: str = "EXACT",
) -> dict:
    """Draft a shared negative keyword list and attach it to a campaign — returns a PREVIEW.

    Creates a reusable negative keyword list (shared set) that can later be
    applied to multiple campaigns, whereas add_negative_keywords adds negatives
    directly to one campaign. Returns a preview with a plan_id; nothing changes
    until confirm_and_apply applies it.

    Args:
        campaign_id: Numeric ID of the campaign the new list is attached to.
        list_name: Name of the new shared negative keyword list.
        keywords: Negative keyword texts to put in the list (at least one).
        customer_id: Google Ads customer ID (digits, dashes optional). Defaults to
            the configured account.
        match_type: Match type applied to every keyword: "EXACT" (default),
            "PHRASE", or "BROAD" (case-insensitive).
    """
    from trackproof.ads.write import propose_negative_keyword_list as _impl

    return _impl(
        current_config(),
        customer_id=customer_id or current_config().ads.customer_id,
        campaign_id=campaign_id,
        list_name=list_name,
        keywords=keywords,
        match_type=match_type,
    )


@_tool(
    title="Draft additions to a negative keyword list",
    annotations=_WRITE,
    tags={"ads"},
)
@_safe
def add_to_negative_keyword_list(
    shared_set_id: str,
    keywords: _StrList,
    customer_id: str = "",
    match_type: str = "EXACT",
) -> dict:
    """Append keywords to an EXISTING shared negative keyword list — returns a PREVIEW.

    Adds terms to a list that already exists (propose_negative_keyword_list
    creates a new list instead); get_negative_keyword_list_keywords shows the
    terms already in a list. Returns a preview with a plan_id; nothing changes
    until confirm_and_apply applies it.

    Args:
        shared_set_id: Numeric ID of the list (shared_set.id from
            get_negative_keyword_lists).
        keywords: Keyword strings to append. Blank entries are dropped and
            duplicates in the input list are collapsed (case-insensitive).
        customer_id: Google Ads customer ID (digits, dashes optional). Defaults to
            the configured account.
        match_type: Match type applied to every keyword: "EXACT" (default),
            "PHRASE", or "BROAD" (case-insensitive).
    """
    from trackproof.ads.write import add_to_negative_keyword_list as _impl

    return _impl(
        current_config(),
        customer_id=customer_id or current_config().ads.customer_id,
        shared_set_id=shared_set_id,
        keywords=keywords,
        match_type=match_type,
    )


@_tool(title="Draft attaching a shared set", annotations=_WRITE, tags={"ads"})
@_safe
def attach_shared_set_to_campaigns(
    shared_set_id: str,
    campaign_ids: _StrList,
    customer_id: str = "",
) -> dict:
    """Attach an existing shared set to one or more campaigns — returns a PREVIEW.

    Creates CampaignSharedSet linkages so the campaigns inherit the shared
    set's criteria (e.g. negative keywords). Most commonly used to attach a
    shared negative keyword list to newly-built campaigns;
    get_negative_keyword_list_campaigns lists existing attachments. Returns a
    preview with a plan_id; nothing changes until confirm_and_apply applies it.

    Args:
        shared_set_id: Numeric ID of the shared set (from
            get_negative_keyword_lists).
        campaign_ids: Numeric campaign IDs to attach the set to (at least one).
            Blank entries are dropped and duplicates collapsed.
        customer_id: Google Ads customer ID (digits, dashes optional). Defaults to
            the configured account.
    """
    from trackproof.ads.write import attach_shared_set_to_campaigns as _impl

    return _impl(
        current_config(),
        customer_id=customer_id or current_config().ads.customer_id,
        shared_set_id=shared_set_id,
        campaign_ids=campaign_ids,
    )


@_tool(title="Draft detaching a shared set", annotations=_WRITE, tags={"ads"})
@_safe
def detach_shared_set_from_campaigns(
    shared_set_id: str,
    campaign_ids: _StrList,
    customer_id: str = "",
) -> dict:
    """Detach a shared set from one or more campaigns — returns a PREVIEW.

    Removes CampaignSharedSet linkages so the campaigns no longer inherit the
    shared set's criteria. The shared set itself is unchanged; only the
    per-campaign attachment is removed. get_negative_keyword_list_campaigns
    lists the existing attachments. Returns a preview with a plan_id; nothing
    changes until confirm_and_apply applies it.

    Args:
        shared_set_id: Numeric ID of the shared set (from
            get_negative_keyword_lists).
        campaign_ids: Numeric campaign IDs to detach the set from (at least one).
            Blank entries are dropped and duplicates collapsed.
        customer_id: Google Ads customer ID (digits, dashes optional). Defaults to
            the configured account.
    """
    from trackproof.ads.write import detach_shared_set_from_campaigns as _impl

    return _impl(
        current_config(),
        customer_id=customer_id or current_config().ads.customer_id,
        shared_set_id=shared_set_id,
        campaign_ids=campaign_ids,
    )


@_tool(title="AI Max settings", annotations=_READONLY, tags={"ads"})
@_safe
def get_ai_max_settings(
    campaign_id: str = "",
    customer_id: str = "",
) -> dict:
    """Read the AI Max controls of Search campaigns, per campaign and ad group.

    Returns for every campaign: id, name, status, advertising channel type,
    campaign.ai_max_setting.enable_ai_max, campaign.ai_max_setting.bundling_required
    (output only) and the full campaign.asset_automation_settings list. Each
    campaign also carries its non-REMOVED ad groups with
    ad_group.ai_max_ad_group_setting.disable_search_term_matching.

    Shows the current state ahead of draft_ai_max_settings, and what the
    account actually looks like after confirm_and_apply.

    Args:
        campaign_id: Numeric campaign ID. When omitted, every non-removed
            Search campaign in the account is listed.
        customer_id: Google Ads customer ID (digits, dashes optional). Defaults to
            the configured account.
    """
    from trackproof.ads.ai_max import get_ai_max_settings as _impl

    return _impl(
        current_config(),
        customer_id=customer_id or current_config().ads.customer_id,
        campaign_id=campaign_id,
    )


@_tool(title="Campaign settings", annotations=_READONLY, tags={"ads"})
@_safe
def get_campaign_settings(
    campaign_id: str = "",
    customer_id: str = "",
) -> dict:
    """Read every setting that decides how far a Search campaign reaches, in one call.

    Returns one flat record per campaign: status, bidding strategy and its
    target or CPC ceiling, daily budget and whether it is shared, the Google
    Search / search partner / Display network flags, where it shows
    (`locations`, `excluded_locations`, `radius_targets` with the point Google
    found for an address, `location_groups` for areas around the business's
    own locations), the location option
    (positive_geo_target_type) and its negative counterpart, campaign-level
    broad match (keyword_match_type), the tracking template, final URL suffix
    and custom parameters, and the AI Max state get_ai_max_settings reports
    (enable_ai_max, asset automation per type). Money is in the account
    currency (`currency`).

    Each campaign lists its `widening_settings`: no location at all (it serves
    worldwide), search partners or Display on,
    a presence-or-interest location option, broad match on, AI Max on, an
    automation opted in. `insights[]` names the campaigns that have any. Made
    for recurring audits: the same call every week diffs cleanly.

    Args:
        campaign_id: Numeric campaign ID of a Search campaign. When omitted,
            every non-removed Search campaign in the account is listed.
        customer_id: Google Ads customer ID (digits, dashes optional). Defaults to
            the configured account.
    """
    from trackproof.ads.campaign_settings import get_campaign_settings as _impl

    return _impl(
        current_config(),
        customer_id=customer_id or current_config().ads.customer_id,
        campaign_id=campaign_id,
    )


@_tool(title="Draft AI Max settings", annotations=_WRITE, tags={"ads"})
@_safe
def draft_ai_max_settings(
    campaign_id: str,
    enable_ai_max: bool | None = None,
    disable_search_term_matching: bool | None = None,
    ad_group_ids: _StrList = [],  # noqa: B006
    include_paused_ad_groups: bool = True,
    text_asset_automation: str = "UNCHANGED",
    final_url_expansion: str = "UNCHANGED",
    customer_id: str = "",
) -> dict:
    """Draft AI Max controls for a Search campaign — returns a PREVIEW.

    AI Max is the container that makes brand exclusions usable in Search:
    Google rejects a brand list on a plain Search campaign ("For search
    advertising channel, brand lists can only be applied to exclusive
    targeting, broad match campaigns for inclusive targeting or PMax generated
    campaigns"). Turning AI Max on while leaving its automations running is the
    trap, so both belong to the same plan. An automation the caller never mentioned is
    refused outright (the plan says which switch to pass); one named explicitly
    (disable_search_term_matching=False, text_asset_automation="OPTED_IN") is
    planned with requires_double_confirm=True, because switching to AI Max with
    its automations is a real configuration some accounts want.

    Reads the campaign and its ad groups first, so the preview names concrete
    ad groups and shows current values per knob. Returns a preview with a
    plan_id; nothing is written until confirm_and_apply runs.

    Args:
        campaign_id: Numeric ID of the Search campaign to prepare.
        enable_ai_max: Value for campaign.ai_max_setting.enable_ai_max. When
            omitted, it stays untouched.
        disable_search_term_matching: Value for
            ad_group.ai_max_ad_group_setting.disable_search_term_matching on the
            selected ad groups. When omitted, they stay untouched.
        ad_group_ids: Explicit ad group IDs. Empty means every non-removed ad
            group of the campaign.
        include_paused_ad_groups: Default true — paused groups are set as well,
            so re-enabling one later cannot silently restore search term
            matching. REMOVED ad groups are never touched.
        text_asset_automation: OPTED_IN, OPTED_OUT or UNCHANGED (default) for
            TEXT_ASSET_AUTOMATION.
        final_url_expansion: OPTED_IN, OPTED_OUT or UNCHANGED (default) for
            FINAL_URL_EXPANSION_TEXT_ASSET_AUTOMATION (the v25 field name for
            final URL expansion).
        customer_id: Google Ads customer ID (digits, dashes optional). Defaults to
            the configured account.
    """
    from trackproof.ads.write import draft_ai_max_settings as _impl

    return _impl(
        current_config(),
        customer_id=customer_id or current_config().ads.customer_id,
        campaign_id=campaign_id,
        enable_ai_max=enable_ai_max,
        disable_search_term_matching=disable_search_term_matching,
        ad_group_ids=ad_group_ids or None,
        include_paused_ad_groups=include_paused_ad_groups,
        text_asset_automation=text_asset_automation,
        final_url_expansion=final_url_expansion,
    )


@_tool(
    title="Prepare a campaign for brand exclusions",
    annotations=_WRITE,
    tags={"ads"},
)

@_safe
def draft_prepare_brand_exclusions(
    campaign_id: str,
    include_paused_ad_groups: bool = True,
    customer_id: str = "",
) -> dict:
    """Draft the safe standard state for brand exclusions — returns a PREVIEW.

    Exactly one combination, nothing else: enable_ai_max = true,
    disable_search_term_matching = true (all non-removed ad groups),
    TEXT_ASSET_AUTOMATION = OPTED_OUT and
    FINAL_URL_EXPANSION_TEXT_ASSET_AUTOMATION = OPTED_OUT.

    No bidding, keyword, match type, ad, URL or budget change, and no brand list
    is attached — attaching stays a separate step with propose_brand_list /
    attach_brand_list_to_campaigns once this state is verified in the account.

    Returns a preview with a plan_id (purpose brand_exclusions); nothing changes
    until confirm_and_apply applies it.

    Args:
        campaign_id: Numeric ID of the Search campaign to prepare.
        include_paused_ad_groups: Default true — paused ad groups are set too,
            so re-enabling one later cannot silently restore search term
            matching.
        customer_id: Google Ads customer ID (digits, dashes optional). Defaults to
            the configured account.
    """
    from trackproof.ads.write import draft_prepare_brand_exclusions as _impl

    return _impl(
        current_config(),
        customer_id=customer_id or current_config().ads.customer_id,
        campaign_id=campaign_id,
        include_paused_ad_groups=include_paused_ad_groups,
    )

@_tool(title="Draft demographic targeting", annotations=_WRITE, tags={"ads"})
@_safe
def draft_demographic_targeting(
    customer_id: str = "",
    ad_group_id: str = "",
    campaign_id: str = "",
    # noqa: B006. Using
    # `_StrList = []` produces a flat `{"type": "array", "default": []}`
    # schema that naive MCP clients handle; `_StrListOpt = None` would
    # produce an `anyOf: [array, null]` form that some clients ignore.
    age_ranges: _StrList = [],  # noqa: B006
    genders: _StrList = [],  # noqa: B006
    parental_statuses: _StrList = [],  # noqa: B006
    income_ranges: _StrList = [],  # noqa: B006
    negative: bool = True,
) -> dict:
    """Draft demographic targeting (age/gender/parental status/income) — returns a PREVIEW.

    By default, Google Ads serves to all demographic segments. This tool adds
    criteria that EXCLUDE a segment (negative=True, default) or NARROW
    targeting to it (negative=False — uncommon). Takes exactly one of
    ad_group_id or campaign_id, and at least one of the four demographic lists
    must contain a value.

    Returns a preview with a plan_id, plus warnings when the change narrows
    targeting, excludes 'undetermined' users, or excludes nearly a whole
    dimension; nothing changes until confirm_and_apply applies it.

    Args:
        customer_id: Google Ads customer ID (digits, dashes optional). Defaults to
            the configured account.
        ad_group_id: Numeric ad group ID to add the criteria to. Mutually
            exclusive with campaign_id.
        campaign_id: Numeric campaign ID to add the criteria to. Mutually
            exclusive with ad_group_id; campaign-level criteria can only be
            exclusions (negative=True).
        age_ranges: Age buckets '18-24', '25-34', '35-44', '45-54', '55-64',
            '65+', 'undetermined' (or canonical names such as AGE_RANGE_18_24).
            Google's buckets are FIXED — 'Exclude 23-35' has no exact mapping
            and needs a choice of buckets.
        genders: 'female', 'male', 'undetermined'.
        parental_statuses: 'parent', 'not_a_parent', 'undetermined'.
        income_ranges: PERCENTILES (not currency): 'top-10', '11-20', '21-30',
            '31-40', '41-50', 'lower-50', 'undetermined'. Available in select
            countries only (US, AU, JP, etc.).
        negative: True (default) excludes the listed segments; False adds
            positive criteria that narrow an ad group's targeting to them.
    """
    from trackproof.ads.write import draft_demographic_targeting as _impl

    return _impl(
        current_config(),
        customer_id=customer_id or current_config().ads.customer_id,
        ad_group_id=ad_group_id,
        campaign_id=campaign_id,
        age_ranges=age_ranges,
        genders=genders,
        parental_statuses=parental_statuses,
        income_ranges=income_ranges,
        negative=negative,
    )


@_tool(title="Draft ad group changes", annotations=_WRITE, tags={"ads"})
@_safe
def update_ad_group(
    ad_group_id: str,
    customer_id: str = "",
    ad_group_name: str = "",
    max_cpc: float = 0,
) -> dict:
    """Draft an ad group update for name and/or manual CPC bid — returns a PREVIEW.

    A bid change applies only when the campaign uses MANUAL_CPC: automated
    bidding strategies ignore ad-group CPC bids, so such a change is refused
    (for Maximize Clicks the campaign cpc_bid_ceiling, set through
    draft_update_campaign, is the active constraint). Bid increases above the
    configured safety.max_bid_increase_pct are refused. Returns a preview with
    a plan_id; nothing changes until confirm_and_apply applies it.

    Args:
        ad_group_id: Numeric ID of the ad group to update.
        customer_id: Google Ads customer ID (digits, dashes optional). Defaults to
            the configured account.
        ad_group_name: New ad group name. Empty leaves the name unchanged.
        max_cpc: New maximum CPC bid in the account's currency (an amount, not
            micros). 0 leaves the bid unchanged; negative values are rejected.
            At least one of ad_group_name or max_cpc is required.
    """
    from trackproof.ads.write import update_ad_group as _impl

    return _impl(
        current_config(),
        customer_id=customer_id or current_config().ads.customer_id,
        ad_group_id=ad_group_id,
        ad_group_name=ad_group_name,
        max_cpc=max_cpc,
    )


@_tool(title="Draft callouts", annotations=_WRITE, tags={"ads"})
@_safe
def draft_callouts(
    callouts: _StrList,
    campaign_id: str = "",
    ad_group_id: str = "",
    scope: str = "",
    customer_id: str = "",
    start_date: str = "",
    end_date: str = "",
) -> dict:
    """Draft callout assets for an ad group, a campaign or the account — returns a PREVIEW.

    Creates callout assets and links them where the id points: ad_group_id
    links to that ad group, campaign_id to that campaign. Account-wide
    linking (every campaign without callouts of its own) needs
    scope="account" and no id. Returns a preview with a plan_id; nothing
    changes until confirm_and_apply applies it.

    Args:
        callouts: Callout texts (at least one), each non-empty and at most 25
            characters after trimming.
        campaign_id: Numeric ID of the campaign to link the callouts to.
        ad_group_id: Numeric ID of the ad group to link them to, instead of a
            campaign.
        scope: Empty (follows the id), "campaign", "ad_group" or "account".
        customer_id: Google Ads customer ID (digits, dashes optional). Defaults to
            the configured account.
        start_date: First day the callouts show, YYYY-MM-DD. Empty: from now.
        end_date: Last day the callouts show, YYYY-MM-DD, so seasonal callouts
            switch off by themselves. Empty: no end.
    """
    from trackproof.ads.assets import draft_callouts as _impl

    return _impl(
        current_config(),
        customer_id=customer_id or current_config().ads.customer_id,
        campaign_id=campaign_id,
        ad_group_id=ad_group_id,
        scope=scope,
        callouts=callouts,
        start_date=start_date,
        end_date=end_date,
    )


@_tool(title="Draft structured snippets", annotations=_WRITE, tags={"ads"})
@_safe
def draft_structured_snippets(
    snippets: _DictList,
    campaign_id: str = "",
    ad_group_id: str = "",
    scope: str = "",
    customer_id: str = "",
) -> dict:
    """Draft structured snippet assets for an ad group, a campaign or the account — returns a PREVIEW.

    Creates structured snippet assets and links them where the id points:
    ad_group_id links to that ad group, campaign_id to that campaign.
    Account-wide linking needs scope="account" and no id. Returns a preview
    with a plan_id; nothing changes until confirm_and_apply applies it.

    Args:
        snippets: At least one dict with "header" and "values". header is one of
            Google's snippet headers, in the language of the values: Amenities,
            Brands, Courses, Degree programs, Destinations, Featured Hotels,
            Insurance coverage, Models, Neighborhoods, Services, Shows, Styles,
            Types, or Google's translation of one (German: Typen, Marken,
            Dienstleistungen, Modelle, Kurse, ...; case does not matter).
            values is a list of 3-10 non-empty strings, each at most 25
            characters.
        campaign_id: Numeric ID of the campaign to link the snippets to.
        ad_group_id: Numeric ID of the ad group to link them to, instead of a
            campaign.
        scope: Empty (follows the id), "campaign", "ad_group" or "account".
        customer_id: Google Ads customer ID (digits, dashes optional). Defaults to
            the configured account.
    """
    from trackproof.ads.assets import draft_structured_snippets as _impl

    return _impl(
        current_config(),
        customer_id=customer_id or current_config().ads.customer_id,
        campaign_id=campaign_id,
        ad_group_id=ad_group_id,
        scope=scope,
        snippets=snippets,
    )


@_tool(title="Draft a call asset", annotations=_WRITE, tags={"ads"})
@_safe
def draft_call_asset(
    phone_number: str,
    country_code: str,
    campaign_id: str = "",
    ad_group_id: str = "",
    scope: str = "",
    call_conversion_action_id: str = "",
    ad_schedule: _DictList = [],  # noqa: B006
    customer_id: str = "",
) -> dict:
    """Draft a call asset (a phone number shown with the ads) — returns a PREVIEW.

    Creates the call asset and links it where the id points: ad_group_id
    links to that ad group, campaign_id to that campaign. Account-wide
    linking needs scope="account" and no id. Google reviews the number
    before it serves. Returns a preview with a plan_id.

    Args:
        phone_number: The number, national ("030 1234567", "(916) 555-0142")
            or international ("+49 30 1234567"). Normalised to E.164.
        country_code: ISO 3166-1 alpha-2 country of the number ("DE", "US").
            Required; it decides how a national number is read and must
            match the country code of an international one.
        campaign_id: Numeric ID of the campaign to link the number to.
        ad_group_id: Numeric ID of the ad group to link it to, instead of a
            campaign.
        scope: Empty (follows the id), "campaign", "ad_group" or "account".
        call_conversion_action_id: Numeric ID of the conversion action that
            counts calls from this number. Empty keeps the account's call
            conversion setting.
        ad_schedule: Optional windows when the number shows, each
            {day_of_week: MONDAY..SUNDAY, start_hour: 0-23, end_hour: 0-24,
            start_minute/end_minute: 0, 15, 30 or 45}. Hours are in the
            account time zone.
        customer_id: Google Ads customer ID (digits, dashes optional). Defaults to
            the configured account.
    """
    from trackproof.ads.assets import draft_call_asset as _impl

    return _impl(
        current_config(),
        customer_id=customer_id or current_config().ads.customer_id,
        phone_number=phone_number,
        country_code=country_code,
        campaign_id=campaign_id,
        ad_group_id=ad_group_id,
        scope=scope,
        call_conversion_action_id=call_conversion_action_id,
        ad_schedule=ad_schedule,
    )


@_tool(title="Draft a call asset edit", annotations=_WRITE, tags={"ads"})
@_safe
def update_call_asset(
    asset_id: str,
    phone_number: str = "",
    country_code: str = "",
    call_conversion_action_id: str = "",
    call_conversion_reporting_state: str = "",
    ad_schedule: _DictList = [],  # noqa: B006
    clear_ad_schedule: bool = False,
    customer_id: str = "",
) -> dict:
    """Draft changing a call asset in place — returns a PREVIEW.

    Only the fields passed change. The asset keeps its ID and its links, so
    the change shows everywhere it is linked. The preview shows the current
    values and pins them; an edit in Google Ads before the apply stops it.

    Args:
        asset_id: Numeric ID of the CALL asset.
        phone_number: New number, national or international; needs
            country_code.
        country_code: ISO 3166-1 alpha-2 country of the new number. Required
            with phone_number, and only accepted together with it.
        call_conversion_action_id: Numeric ID of the conversion action that
            counts calls; sets USE_RESOURCE_LEVEL_CALL_CONVERSION_ACTION.
        call_conversion_reporting_state: DISABLED,
            USE_ACCOUNT_LEVEL_CALL_CONVERSION_ACTION or
            USE_RESOURCE_LEVEL_CALL_CONVERSION_ACTION.
        ad_schedule: Windows that replace the number's whole schedule (same
            shape as draft_call_asset). Empty leaves the schedule as it is.
        clear_ad_schedule: True removes the schedule, so the number shows at
            all hours.
        customer_id: Google Ads customer ID (digits, dashes optional). Defaults to
            the configured account.
    """
    from trackproof.ads.assets import update_call_asset as _impl

    return _impl(
        current_config(),
        customer_id=customer_id or current_config().ads.customer_id,
        asset_id=asset_id,
        phone_number=phone_number,
        country_code=country_code,
        call_conversion_action_id=call_conversion_action_id,
        call_conversion_reporting_state=call_conversion_reporting_state,
        ad_schedule=ad_schedule,
        clear_ad_schedule=clear_ad_schedule,
    )


@_tool(title="Draft a campaign ad schedule", annotations=_WRITE, tags={"ads"})
@_safe
def add_ad_schedule(
    campaign_id: str,
    schedule: _DictList,
    customer_id: str = "",
) -> dict:
    """Draft ad schedule windows for a campaign — returns a PREVIEW.

    Adds the windows; existing ones stay. The preview lists the current
    windows (each with the remove_id that remove_entity takes as a
    campaign_criterion) and the account time zone the hours are in.
    Overlapping windows and more than six a day are refused. A campaign
    without any window serves at all hours, so its first windows restrict it
    to them: that preview needs a double confirmation.

    Args:
        campaign_id: Numeric ID of the campaign.
        schedule: Windows to add, each {day_of_week: MONDAY..SUNDAY,
            start_hour: 0-23, end_hour: 0-24, start_minute/end_minute: 0, 15,
            30 or 45 (default 0)}. Whole numbers only. Hours are in the
            account time zone.
        customer_id: Google Ads customer ID (digits, dashes optional). Defaults to
            the configured account.
    """
    from trackproof.ads.assets import add_ad_schedule as _impl

    return _impl(
        current_config(),
        customer_id=customer_id or current_config().ads.customer_id,
        campaign_id=campaign_id,
        schedule=schedule,
    )


@_tool(title="Draft a promotion asset", annotations=_WRITE, tags={"ads"})
@_safe
def draft_promotion(
    promotion_target: str,
    final_url: str,
    language_code: str,
    money_off: float = 0,
    percent_off: float = 0,
    campaign_id: str = "",
    ad_group_id: str = "",
    scope: str = "",
    currency_code: str = "",
    promotion_code: str = "",
    orders_over_amount: float = 0,
    occasion: str = "",
    discount_modifier: str = "",
    start_date: str = "",
    end_date: str = "",
    redemption_start_date: str = "",
    redemption_end_date: str = "",
    ad_schedule: _DictList = [],  # noqa: B006
    customer_id: str = "",
) -> dict:
    """Draft a promotion asset ("20% off winter tyres") — returns a PREVIEW.

    Creates the promotion and links it where the id points: ad_group_id
    links to that ad group, campaign_id to that campaign. Account-wide
    linking needs scope="account" and no id. The final_url is checked for
    reachability. Returns a preview with a plan_id.

    Args:
        promotion_target: What the promotion is for, shown in the ad (at
            most 20 characters).
        final_url: Landing page of the promotion.
        language_code: Language of the promotion's text ("de", "en").
            Required: Google shows the promotion in that language.
        money_off: Fixed discount, in the account currency unless
            currency_code says otherwise. Pass this or percent_off.
        percent_off: Percentage discount, greater than 0 and at most 100
            (15.5 for 15.5%). Pass this or money_off.
        campaign_id: Numeric ID of the campaign to link the promotion to.
        ad_group_id: Numeric ID of the ad group to link it to, instead of a
            campaign.
        scope: Empty (follows the id), "campaign", "ad_group" or "account".
        currency_code: ISO 4217 code for money_off and orders_over_amount.
            Empty uses the account currency (shown in the preview).
        promotion_code: Optional coupon code (at most 15 characters). Pass
            this or orders_over_amount, not both.
        orders_over_amount: Optional minimum order value that unlocks the
            promotion.
        occasion: Optional occasion such as BLACK_FRIDAY, CHRISTMAS or
            SUMMER_SALE.
        discount_modifier: "UP_TO" shows "Up to 20% off"; empty for none.
        start_date: First day the promotion shows, YYYY-MM-DD.
        end_date: Last day the promotion shows, YYYY-MM-DD.
        redemption_start_date: First day the offer can be redeemed, YYYY-MM-DD.
        redemption_end_date: Last day the offer can be redeemed, YYYY-MM-DD.
        ad_schedule: Optional windows when the promotion shows, each
            {day_of_week: MONDAY..SUNDAY, start_hour: 0-23, end_hour: 0-24,
            start_minute/end_minute: 0, 15, 30 or 45}. Hours are in the
            account time zone.
        customer_id: Google Ads customer ID (digits, dashes optional). Defaults to
            the configured account.
    """
    from trackproof.ads.assets import draft_promotion as _impl

    return _impl(
        current_config(),
        customer_id=customer_id or current_config().ads.customer_id,
        campaign_id=campaign_id,
        ad_group_id=ad_group_id,
        scope=scope,
        language_code=language_code,
        currency_code=currency_code,
        promotion_target=promotion_target,
        final_url=final_url,
        money_off=money_off,
        percent_off=percent_off,
        promotion_code=promotion_code,
        orders_over_amount=orders_over_amount,
        occasion=occasion,
        discount_modifier=discount_modifier,
        start_date=start_date,
        end_date=end_date,
        redemption_start_date=redemption_start_date,
        redemption_end_date=redemption_end_date,
        ad_schedule=ad_schedule,
    )


@_tool(title="Draft a promotion edit", annotations=_WRITE, tags={"ads"})
@_safe
def update_promotion(
    asset_id: str,
    promotion_target: str = "",
    final_url: str = "",
    money_off: float = 0,
    percent_off: float = 0,
    currency_code: str = "",
    promotion_code: str = "",
    orders_over_amount: float = 0,
    occasion: str = "",
    discount_modifier: str = "",
    language_code: str = "",
    start_date: str = "",
    end_date: str = "",
    redemption_start_date: str = "",
    redemption_end_date: str = "",
    clear_fields: _StrList = [],  # noqa: B006
    ad_schedule: _DictList = [],  # noqa: B006
    customer_id: str = "",
) -> dict:
    """Draft changing a promotion asset in place — returns a PREVIEW.

    Only the fields passed change; everything else stays as it is. The
    asset keeps its ID and history, and the change shows everywhere it is
    linked. Passing money_off replaces a percent_off (and the other way
    round); passing promotion_code replaces an orders_over_amount (and the
    other way round). The preview shows old and new values; an edit in
    Google Ads before the apply stops it.

    Args:
        asset_id: Numeric ID of the PROMOTION asset.
        promotion_target: New target text, at most 20 characters.
        final_url: New landing page; must be reachable.
        money_off: New fixed discount.
        percent_off: New percentage discount, at most 100.
        currency_code: ISO 4217 code for the amounts. Empty keeps the
            promotion's currency (or uses the account currency).
        promotion_code: New coupon code, at most 15 characters.
        orders_over_amount: New minimum order value.
        occasion: New occasion such as BLACK_FRIDAY.
        discount_modifier: "UP_TO", or clear it with clear_fields.
        language_code: New language of the promotion's text.
        start_date: First day the promotion shows, YYYY-MM-DD.
        end_date: Last day the promotion shows, YYYY-MM-DD.
        redemption_start_date: First day the offer can be redeemed, YYYY-MM-DD.
        redemption_end_date: Last day the offer can be redeemed, YYYY-MM-DD.
        clear_fields: Optional fields to remove: promotion_code,
            orders_over_amount, occasion, discount_modifier, start_date,
            end_date, redemption_start_date, redemption_end_date,
            ad_schedule.
        ad_schedule: Windows that replace the promotion's whole schedule (same
            shape as draft_promotion). Empty leaves the schedule as it is.
        customer_id: Google Ads customer ID (digits, dashes optional). Defaults to
            the configured account.
    """
    from trackproof.ads.assets import update_promotion as _impl

    return _impl(
        current_config(),
        customer_id=customer_id or current_config().ads.customer_id,
        asset_id=asset_id,
        language_code=language_code,
        currency_code=currency_code,
        clear_fields=clear_fields,
        ad_schedule=ad_schedule,
        promotion_target=promotion_target,
        final_url=final_url,
        money_off=money_off,
        percent_off=percent_off,
        promotion_code=promotion_code,
        orders_over_amount=orders_over_amount,
        occasion=occasion,
        discount_modifier=discount_modifier,
        start_date=start_date,
        end_date=end_date,
        redemption_start_date=redemption_start_date,
        redemption_end_date=redemption_end_date,
    )


@_tool(title="Draft a price asset", annotations=_WRITE, tags={"ads"})
@_safe
def draft_price_asset(
    offerings: _DictList,
    price_type: str,
    language_code: str,
    campaign_id: str = "",
    ad_group_id: str = "",
    scope: str = "",
    price_qualifier: str = "",
    currency_code: str = "",
    customer_id: str = "",
) -> dict:
    """Draft a price asset (the row of prices under an ad) — returns a PREVIEW.

    Creates a price asset with 3-8 offerings and links it where the id
    points: ad_group_id links to that ad group, campaign_id to that
    campaign. Account-wide linking needs scope="account" and no id. Every
    offering URL is checked for reachability. Google disapproves prices that
    differ from the landing page. Returns a preview with a plan_id.

    Args:
        offerings: 3-8 dicts, each with header and description (at most 25
            characters each, headers unique), price (greater than 0),
            final_url, and optional final_mobile_url and unit (PER_HOUR,
            PER_DAY, PER_WEEK, PER_MONTH, PER_YEAR, PER_NIGHT).
        price_type: SERVICES, BRANDS, EVENTS, LOCATIONS, NEIGHBORHOODS,
            PRODUCT_CATEGORIES, PRODUCT_TIERS, SERVICE_CATEGORIES or
            SERVICE_TIERS.
        language_code: Language of the offerings' text ("de", "en").
            Required.
        campaign_id: Numeric ID of the campaign to link the prices to.
        ad_group_id: Numeric ID of the ad group to link them to, instead of
            a campaign.
        scope: Empty (follows the id), "campaign", "ad_group" or "account".
        price_qualifier: FROM ("From 49 EUR"), UP_TO or AVERAGE; empty for
            none.
        currency_code: ISO 4217 code of the prices. Empty uses the account
            currency (shown in the preview).
        customer_id: Google Ads customer ID (digits, dashes optional). Defaults to
            the configured account.
    """
    from trackproof.ads.assets import draft_price_asset as _impl

    return _impl(
        current_config(),
        customer_id=customer_id or current_config().ads.customer_id,
        campaign_id=campaign_id,
        ad_group_id=ad_group_id,
        scope=scope,
        price_type=price_type,
        price_qualifier=price_qualifier,
        language_code=language_code,
        currency_code=currency_code,
        offerings=offerings,
    )


@_tool(title="Draft a business name asset", annotations=_WRITE, tags={"ads"})
@_safe
def draft_business_name_asset(
    business_name: str,
    campaign_id: str = "",
    scope: str = "",
    customer_id: str = "",
) -> dict:
    """Draft a business name asset for a campaign or the account — returns a PREVIEW.

    Creates a text asset and links it as the business name shown with the
    ads. Google links business names at campaign or account level only.
    Account-wide needs scope="account" and no campaign_id. Returns a preview
    with a plan_id.

    Args:
        business_name: The name, at most 25 characters.
        campaign_id: Numeric ID of the campaign to link it to.
        scope: Empty (campaign, from campaign_id), "campaign" or "account".
        customer_id: Google Ads customer ID (digits, dashes optional). Defaults to
            the configured account.
    """
    from trackproof.ads.assets import draft_business_name_asset as _impl

    return _impl(
        current_config(),
        customer_id=customer_id or current_config().ads.customer_id,
        business_name=business_name,
        campaign_id=campaign_id,
        scope=scope,
    )


@_tool(title="Draft account-level asset links", annotations=_WRITE, tags={"ads"})
@_safe
def link_asset_to_customer(
    links: _DictList,
    customer_id: str = "",
) -> dict:
    """Draft linking existing assets at account level — returns a PREVIEW.

    Account-level assets serve on every eligible campaign that has no asset
    of the same type linked at campaign or ad-group level. Each asset is
    checked to exist and to match its field type. Returns a preview with a
    plan_id.

    Args:
        links: Dicts with "asset_id" (numeric) and "field_type", one of
            BUSINESS_NAME, BUSINESS_LOGO, CALL, CALLOUT, HOTEL_CALLOUT,
            MOBILE_APP, PRICE, PROMOTION, SITELINK, STRUCTURED_SNIPPET.
        customer_id: Google Ads customer ID (digits, dashes optional). Defaults to
            the configured account.
    """
    from trackproof.ads.assets import link_asset_to_customer as _impl

    return _impl(
        current_config(),
        customer_id=customer_id or current_config().ads.customer_id,
        links=links,
    )


@_tool(title="Draft asset links", annotations=_WRITE, tags={"ads"})
@_safe
def draft_asset_links(
    asset_ids: _StrList,
    campaign_ids: _StrListOpt = None,
    ad_group_ids: _StrListOpt = None,
    customer_id: str = "",
) -> dict:
    """Draft linking existing assets to campaigns or ad groups — returns a PREVIEW.

    For a phone number, sitelink, callout, structured snippet, price or
    promotion that is already in the account: links it instead of creating a
    copy. Every asset is linked to every campaign (or ad group) given; links
    that exist are left alone and named. The preview shows what each asset
    says and warns about assets of the same type linked further up, which
    may stop showing there. Returns a plan_id; nothing changes until
    confirm_and_apply applies it, in one request.

    For the whole account use link_asset_to_customer. Undo with
    remove_entity(entity_type="campaign_asset", entity_id="<campaign id>~<asset
    id>~<TYPE>"), or "ad_group_asset" with the ad group's ID.

    Changes assets through the Google Ads API:
    https://developers.google.com/google-ads/api/docs/start

    Args:
        asset_ids: Numeric IDs of existing assets. Find them with run_gaql:
            "SELECT asset.id, asset.type, asset.call_asset.phone_number FROM
            asset WHERE asset.type = 'CALL'" (types CALL, CALLOUT, PRICE,
            PROMOTION, SITELINK, STRUCTURED_SNIPPET).
        campaign_ids: Campaigns to link them to. Pass these or ad_group_ids.
        ad_group_ids: Ad groups to link them to.
        customer_id: Google Ads customer ID (digits, dashes optional). Defaults to
            the configured account.
    """
    from trackproof.ads.assets import draft_asset_links as _impl

    return _impl(
        current_config(),
        customer_id=customer_id or current_config().ads.customer_id,
        asset_ids=asset_ids,
        campaign_ids=campaign_ids,
        ad_group_ids=ad_group_ids,
    )


@_tool(title="Draft a callout edit", annotations=_WRITE, tags={"ads"})
@_safe
def update_callout(
    asset_id: str,
    callout_text: str = "",
    customer_id: str = "",
    start_date: str = "",
    end_date: str = "",
    clear_fields: _StrList = [],  # noqa: B006
) -> dict:
    """Draft changing a callout asset in place — returns a PREVIEW.

    Only what is passed changes. The asset keeps its ID and performance
    history, and the change shows everywhere it is linked. The preview pins
    the current values; if someone edits the asset in Google Ads before the
    apply, nothing is sent.

    Args:
        asset_id: Numeric ID of the callout asset.
        callout_text: The new text, at most 25 characters. Empty keeps it.
        customer_id: Google Ads customer ID (digits, dashes optional). Defaults to
            the configured account.
        start_date: First day the callout shows, YYYY-MM-DD. Empty keeps it.
        end_date: Last day the callout shows, YYYY-MM-DD. Empty keeps it.
        clear_fields: "start_date" and/or "end_date" to remove that date.
    """
    from trackproof.ads.assets import update_callout as _impl

    return _impl(
        current_config(),
        customer_id=customer_id or current_config().ads.customer_id,
        asset_id=asset_id,
        callout_text=callout_text,
        start_date=start_date,
        end_date=end_date,
        clear_fields=clear_fields,
    )


@_tool(title="Draft a sitelink edit", annotations=_WRITE, tags={"ads"})
@_safe
def update_sitelink(
    asset_id: str,
    link_text: str = "",
    final_url: str = "",
    description1: str = "",
    description2: str = "",
    customer_id: str = "",
    start_date: str = "",
    end_date: str = "",
    clear_fields: _StrList = [],  # noqa: B006
) -> dict:
    """Draft changing a sitelink asset in place — returns a PREVIEW.

    Only the fields passed change; empty fields stay as they are. The asset
    keeps its ID and performance history everywhere it is linked. A new
    final_url is checked for reachability. The preview pins the current
    values; an edit in Google Ads before the apply stops it.

    Args:
        asset_id: Numeric ID of the sitelink asset.
        link_text: New link text, at most 25 characters.
        final_url: New landing page URL; must be reachable.
        description1: New first description line, at most 35 characters.
        description2: New second description line, at most 35 characters.
            Google needs both description lines or neither.
        customer_id: Google Ads customer ID (digits, dashes optional). Defaults to
            the configured account.
        start_date: First day the sitelink shows, YYYY-MM-DD. Empty keeps it.
        end_date: Last day the sitelink shows, YYYY-MM-DD. Empty keeps it.
        clear_fields: "start_date" and/or "end_date" to remove that date.
    """
    from trackproof.ads.assets import update_sitelink as _impl

    return _impl(
        current_config(),
        customer_id=customer_id or current_config().ads.customer_id,
        asset_id=asset_id,
        link_text=link_text,
        final_url=final_url,
        description1=description1,
        description2=description2,
        start_date=start_date,
        end_date=end_date,
        clear_fields=clear_fields,
    )


@_tool(title="Draft a structured snippet edit", annotations=_WRITE, tags={"ads"})
@_safe
def update_structured_snippet(
    asset_id: str,
    values: _StrList,
    header: str = "",
    customer_id: str = "",
) -> dict:
    """Draft changing a structured snippet asset in place — returns a PREVIEW.

    Replaces the snippet's values (and header, if given). The asset keeps
    its ID and performance history everywhere it is linked. The preview
    pins the current header and values; an edit in Google Ads before the
    apply stops it.

    Args:
        asset_id: Numeric ID of the structured snippet asset.
        values: The complete new list of 3-10 values, each at most 25
            characters.
        header: New header (English or translated, as in
            draft_structured_snippets); empty keeps the current one as Google
            stores it, whatever its language.
        customer_id: Google Ads customer ID (digits, dashes optional). Defaults to
            the configured account.
    """
    from trackproof.ads.assets import update_structured_snippet as _impl

    return _impl(
        current_config(),
        customer_id=customer_id or current_config().ads.customer_id,
        asset_id=asset_id,
        header=header,
        values=values,
    )


@_tool(title="Draft a Demand Gen image ad", annotations=_WRITE, tags={"ads"})
@_safe
def draft_demand_gen_ad(
    ad_group_id: str,
    final_url: str,
    headlines: _StrList,
    descriptions: _StrList,
    business_name: str,
    logo_asset_ids: _StrList,
    marketing_image_asset_ids: _StrList = [],  # noqa: B006
    square_image_asset_ids: _StrList = [],  # noqa: B006
    portrait_image_asset_ids: _StrList = [],  # noqa: B006
    call_to_action: str = "",
    ad_name: str = "",
    generated_videos: bool = False,
    animated_images: bool = False,
    customer_id: str = "",
    tall_portrait_image_asset_ids: _StrList = [],  # noqa: B006
) -> dict:
    """Draft a Demand Gen multi-asset image ad in a Demand Gen ad group — returns a PREVIEW.

    The images and logos must already be in the asset library: upload them
    with draft_library_image_assets and pass the asset ids it returns. The
    draft checks every text length, that the ad group belongs to a Demand Gen
    campaign, that each asset is an image of this account with the ratio its
    slot needs, and that final_url is reachable.
    The ad is created PAUSED. Nothing changes until confirm_and_apply applies
    the plan_id; a dry run has Google validate it.

    Args:
        ad_group_id: Numeric id of the Demand Gen ad group.
        final_url: Landing page. Must be a real, reachable page.
        headlines: 1 to 5 headlines, at most 40 characters each.
        descriptions: 1 to 5 descriptions, at most 90 characters each.
        business_name: Advertiser name shown with the ad, at most 25 characters.
        logo_asset_ids: 1 to 5 square (1:1) logo image asset ids.
        marketing_image_asset_ids: Landscape (1.91:1) image asset ids.
        square_image_asset_ids: Square (1:1) image asset ids. At least one
            landscape or square image is required.
        portrait_image_asset_ids: Portrait (4:5) image asset ids. At most 20
            landscape, square, portrait and tall portrait images in total.
        call_to_action: Optional button text in the ad's language, e.g.
            "Learn more". Empty lets Google choose.
        ad_name: Optional name of the ad in Google Ads.
        generated_videos: Let Google build videos from this ad's images and
            texts and serve them as extra ads. Off by default (Google's own
            default is on).
        animated_images: Same for animated images. Off by default.
        customer_id: Google Ads customer ID (digits, dashes optional).
            Defaults to the configured account.
        tall_portrait_image_asset_ids: Tall portrait (9:16) image asset ids,
            in addition to a landscape or square image.
    """
    from trackproof.ads.demand_gen import draft_demand_gen_ad as _impl

    return _impl(
        current_config(),
        customer_id=customer_id or current_config().ads.customer_id,
        ad_group_id=ad_group_id,
        final_url=final_url,
        headlines=headlines,
        descriptions=descriptions,
        business_name=business_name,
        marketing_image_asset_ids=marketing_image_asset_ids,
        square_image_asset_ids=square_image_asset_ids,
        portrait_image_asset_ids=portrait_image_asset_ids,
        logo_asset_ids=logo_asset_ids,
        call_to_action=call_to_action,
        ad_name=ad_name,
        generated_videos=generated_videos,
        animated_images=animated_images,
        tall_portrait_image_asset_ids=tall_portrait_image_asset_ids,
    )


@_tool(title="Draft library image assets", annotations=_WRITE, tags={"ads"})
@_safe
def draft_library_image_assets(
    image_paths: _StrList = [],  # noqa: B006
    image_urls: _StrList = [],  # noqa: B006
    upload_ids: _StrList = [],  # noqa: B006
    customer_id: str = "",
) -> dict:
    """Draft uploading images and logos to the asset library, linked to nothing — returns a PREVIEW.

    Unlike draft_image_assets, the images are not attached to a campaign or
    the account: they only become assets whose ids an ad can use, e.g.
    draft_demand_gen_ad. The preview gives each image's size and ratio class
    (landscape 1.91:1, square 1:1, portrait 4:5, tall_portrait 9:16, other)
    and warns about ratios or sizes Demand Gen does not accept. The applied
    result lists each asset's resource_name and asset_id. A dry run has
    Google validate the upload and returns placeholder ids only.

    Args:
        image_paths: Local PNG/JPEG/GIF files on this machine.
        image_urls: Public http(s) image links.
        upload_ids: Upload ids (up_...) from upload_images / list_uploads.
        customer_id: Google Ads customer ID (digits, dashes optional).
            Defaults to the configured account.
    """
    from trackproof.ads.image_library import draft_library_image_assets as _impl

    return _impl(
        current_config(),
        customer_id=customer_id or current_config().ads.customer_id,
        image_paths=image_paths,
        image_urls=image_urls,
        upload_ids=upload_ids,
    )



@_tool(title="Draft image assets", annotations=_WRITE, tags={"ads"})
@_safe
def draft_image_assets(
    campaign_id: str = "",
    image_paths: _StrList = [],  # noqa: B006
    image_urls: _StrList = [],  # noqa: B006
    customer_id: str = "",
    upload_ids: _StrList = [],  # noqa: B006
    scope: str = "",
    field_types: _StrListOpt = None,
) -> dict:
    """Draft image assets from local files, public image URLs or uploads — returns a PREVIEW.

    At least one image in total is required across image_paths, image_urls
    and upload_ids.
    Images must be PNG, JPEG or GIF and at most 5120 KB (Google's limit).
    URL images are downloaded now and checked; applying re-downloads them
    and refuses if the image changed since the preview. Returns a preview with
    a plan_id and a per-image summary; nothing changes until confirm_and_apply
    applies it.

    Args:
        campaign_id: Numeric ID of the campaign to attach the images to. Leave
            empty with scope="account".
        image_paths: Local PNG/JPEG/GIF file paths on the machine running
            TrackProof.
        image_urls: Public http(s) URLs of PNG/JPEG/GIF images. Links to
            private, local or internal addresses are refused.
        customer_id: Google Ads customer ID (digits, dashes optional). Defaults to
            the configured account.
        upload_ids: Ids of images the user uploaded (up_..., from
            upload_images or list_uploads). The way to use an image that has
            no public URL.
        scope: Empty follows campaign_id. "account" links the images
            account-wide, which Google allows for BUSINESS_LOGO only and which
            is never inferred from an empty campaign_id. An account takes one
            business logo: while one is linked, the draft is refused and
            names the link to remove first.
        field_types: One per image, in the order upload_ids, image_paths,
            image_urls: AD_IMAGE (campaign links; the default) or BUSINESS_LOGO
            (campaign or account links). Required with scope="account".
    """
    from trackproof.ads.write import draft_image_assets as _impl

    return _impl(
        current_config(),
        customer_id=customer_id or current_config().ads.customer_id,
        campaign_id=campaign_id,
        image_paths=image_paths,
        image_urls=image_urls,
        upload_ids=upload_ids,
        scope=scope,
        field_types=field_types,
    )


@_tool(title="Draft pausing an entity", annotations=_WRITE, tags={"ads"})
@_safe
def draft_pause_entity(
    entity_type: str,
    entity_id: str,
    customer_id: str = "",
) -> dict:
    """Draft pausing a campaign, ad group, ad, or keyword — returns a PREVIEW.

    Pausing is reversible with draft_enable_entity. Returns a preview with a plan_id
    (target status PAUSED); nothing changes until confirm_and_apply applies it.

    Args:
        entity_type: "campaign", "ad_group", "ad", "keyword" or
            "asset_group" (Performance Max).
        entity_id: ID in the format for its type. campaign: campaign ID (e.g.
            "12345678"); ad_group: ad group ID (e.g. "12345678"); ad:
            "adGroupId~adId" (e.g. "12345678~987654"; a bare ad ID is resolved
            to its ad group at apply time); keyword: "adGroupId~criterionId"
            (e.g. "12345678~987654").
        customer_id: Google Ads customer ID (digits, dashes optional). Defaults to
            the configured account.
    """
    from trackproof.ads.write import pause_entity as _impl

    return _impl(
        current_config(),
        customer_id=customer_id or current_config().ads.customer_id,
        entity_type=entity_type,
        entity_id=entity_id,
    )


@_tool(title="Draft enabling an entity", annotations=_WRITE, tags={"ads"})
@_safe
def draft_enable_entity(
    entity_type: str,
    entity_id: str,
    customer_id: str = "",
) -> dict:
    """Draft enabling a paused campaign, ad group, ad, or keyword — returns a PREVIEW.

    Returns a preview with a plan_id (target status ENABLED); nothing changes
    until confirm_and_apply applies it.

    Args:
        entity_type: "campaign", "ad_group", "ad", "keyword" or
            "asset_group" (Performance Max).
        entity_id: ID in the format for its type. campaign: campaign ID (e.g.
            "12345678"); ad_group: ad group ID (e.g. "12345678"); ad:
            "adGroupId~adId" (e.g. "12345678~987654"; a bare ad ID is resolved
            to its ad group at apply time); keyword: "adGroupId~criterionId"
            (e.g. "12345678~987654").
        customer_id: Google Ads customer ID (digits, dashes optional). Defaults to
            the configured account.
    """
    from trackproof.ads.write import enable_entity as _impl

    return _impl(
        current_config(),
        customer_id=customer_id or current_config().ads.customer_id,
        entity_type=entity_type,
        entity_id=entity_id,
    )


@_tool(title="Draft removing an entity", annotations=_DESTRUCTIVE, tags={"ads"})
@_safe
def remove_entity(
    entity_type: str,
    entity_id: str,
    customer_id: str = "",
) -> dict:
    """Draft REMOVING an entity — returns a PREVIEW. This is IRREVERSIBLE.

    Removed entities cannot be re-enabled; draft_pause_entity is the reversible way
    to temporarily disable something. Returns a preview with a plan_id and
    requires_double_confirm=true; nothing changes until confirm_and_apply
    applies it.

    Args:
        entity_type: "campaign", "ad_group", "ad", "keyword", "asset_group",
            "negative_keyword", "shared_criterion", "campaign_asset",
            "ad_group_asset", "asset", "customer_asset", "ad_group_criterion", or
            "campaign_criterion".
        entity_id: The resource ID. campaign / ad_group / asset_group / asset: simple numeric
            ID. ad: "adGroupId~adId" (a bare ad ID is resolved to its ad group).
            keyword and ad_group_criterion: "adGroupId~criterionId".
            negative_keyword and campaign_criterion: "campaignId~criterionId"
            (the resource_id field from get_negative_keywords).
            shared_criterion: "sharedSetId~criterionId" (the resource_id field
            from get_negative_keyword_list_keywords). campaign_asset:
            "campaignId~assetId~fieldType". ad_group_asset:
            "adGroupId~assetId~fieldType". customer_asset: "assetId~fieldType".
        customer_id: Google Ads customer ID (digits, dashes optional). Defaults to
            the configured account.
    """
    from trackproof.ads.write import remove_entity as _impl

    return _impl(
        current_config(),
        customer_id=customer_id or current_config().ads.customer_id,
        entity_type=entity_type,
        entity_id=entity_id,
    )


@_tool(title="Draft sitelinks", annotations=_WRITE, tags={"ads"})
@_safe
def draft_sitelinks(
    sitelinks: _DictList,
    campaign_id: str = "",
    customer_id: str = "",
    scope: str = "",
) -> dict:
    """Draft sitelink extensions for a campaign or the account — returns a PREVIEW.

    Sitelinks appear as additional links below your ad, increasing click area
    and directing users to specific pages. Every final_url is fetched and an
    unreachable URL (HTTP 4xx/5xx) blocks the draft. Google recommends at least
    4 sitelinks per campaign; fewer than 2 may not show. Returns a preview with
    a plan_id and any warnings; nothing changes until confirm_and_apply applies
    it.

    Args:
        sitelinks: List of dicts (at least one), each with link_text (str,
            required, max 25 chars) — the clickable text shown; final_url (str,
            required) — destination URL for this sitelink; description1 (str,
            optional, max 35 chars) — first description line; description2
            (str, optional, max 35 chars) — second description line;
            start_date / end_date (str, optional, YYYY-MM-DD) — first and last
            day the sitelink shows, so seasonal links switch off by themselves.
        campaign_id: Numeric ID of the campaign to attach sitelinks to. Leave
            empty with scope="account".
        customer_id: Google Ads customer ID (digits, dashes optional). Defaults to
            the configured account.
        scope: Empty follows campaign_id. "account" links the sitelinks
            account-wide; they serve on every eligible campaign without sitelinks
            of its own. It is never inferred from an empty campaign_id.
    """
    from trackproof.ads.write import draft_sitelinks as _impl

    return _impl(
        current_config(),
        customer_id=customer_id or current_config().ads.customer_id,
        campaign_id=campaign_id,
        sitelinks=sitelinks,
        scope=scope,
    )


@_tool(title="Apply a previewed change", annotations=_DESTRUCTIVE, tags={"core"})
@_safe
def confirm_and_apply(
    plan_id: str,
    dry_run: bool = True,
) -> dict:
    """Execute a previously previewed change.

    IMPORTANT: Defaults to dry_run=True (validate only). Only an explicit
    dry_run=false applies the change to the ad account (Google Ads or Reddit
    Ads — the plan knows which platform it targets).

    Forced dry runs: when real changes are switched off
    (safety.require_dry_run in the config), dry_run=false is IGNORED and the
    result is still DRY_RUN_SUCCESS, with 'dry_run_forced_by' and
    'remediation' fields. 'remediation' says how the user switches that
    setting; until it is changed, repeated calls with dry_run=false change
    nothing.

    Two-phase apply: if 'safety.two_phase_apply: true' is set, dry_run=false
    is REFUSED with status DRY_RUN_REQUIRED until this plan_id has completed
    one dry_run=true pass. The sequence is: dry run, review of its result,
    then the real apply.

    Google Ads plans: the dry run sends the exact mutates to Google with
    validate_only=True, so Google checks the change and executes nothing
    (`checks` counts the validated calls). Steps that build on an object an
    earlier step would create cannot be validated and are counted as skipped.

    Reddit plans: Reddit has no validate-only mode, so the dry run re-reads
    the target entity and re-checks the safety caps (returned as `checks`).

    When Google refuses an ad or a keyword for a policy reason, the answer
    lists `policy_findings` (the policy, the words, whether an exception is
    possible) and `policy_next_step`.

    A DRY_RUN_FAILED result means the change does not go through as previewed.
    The real apply fails the same way, unless Google rejected only part of the
    request: then it carries out the rest and reports those operations again.

    Returns a status with the plan_id and operation: DRY_RUN_SUCCESS,
    DRY_RUN_FAILED, DRY_RUN_REQUIRED, BLOCKED, APPLIED, PARTIAL_UPLOAD,
    PARTIAL_APPLY, UNKNOWN_OUTCOME or APPLY_IN_PROGRESS. BLOCKED means the
    operation was added to safety.blocked_operations after the draft: nothing
    ran and the plan stays pending. APPLIED results carry the created or changed resource
    names under 'result'. PARTIAL_UPLOAD belongs to the upload tools: the
    batches it lists are already in the account, so the plan is retired.
    'sent_total', 'accepted_total', 'rejected_total' and 'resume_from_line'
    say how far the upload got and at which CSV line a new draft continues;
    when a batch's fate is unknown, 'unknown_status', 'uncertain_lines' and
    'row_errors' name the rows whose outcome has to be checked first.
    PARTIAL_APPLY and UNKNOWN_OUTCOME come from platforms without
    transactional writes: part of the change is in the account ('created'
    names it), or a create was never answered. The plan is retired; read the
    account back and draft only what is missing. APPLY_IN_PROGRESS means an
    earlier call claimed this plan first, so this call executed nothing.

    Approval cards: in AI apps that show TrackProof's approval card with the
    preview, dry_run=false is REFUSED with status APPROVE_ON_CARD, because
    only the user's click on the card applies the change. Dry runs still
    work. The workspace owner can allow approval in chat as well.

    Confirmation dialogs: in apps that show dialogs instead, dry_run=false
    first asks the user in a dialog. A declined dialog returns NOT_CONFIRMED;
    an app that receives the dialog but never answers it gets
    CONFIRMATION_UNANSWERED on the next call, with the ways out. An answer
    after the dialog expired (one hour) returns CONFIRMATION_EXPIRED:
    nothing was changed, and calling again shows a new dialog.

    Args:
        plan_id: The plan_id returned by a prior draft_*, update_*, add_*,
            pause/enable/remove or other preview tool call. An unknown or
            expired plan_id returns an error.
        dry_run: True (default) validates without changing anything; false
            applies the change for real.
    """
    from trackproof.ads.write import confirm_and_apply as _impl
    from trackproof.safety.approval import DIALOG_NOTE, chat_apply_refusal, dialog_expected

    if not dry_run:
        refusal = chat_apply_refusal(plan_id)
        if refusal is not None:
            return refusal
    result = _impl(current_config(), plan_id=plan_id, dry_run=dry_run)
    if (dry_run and isinstance(result, dict) and result.get("status") == "DRY_RUN_SUCCESS"
            and dialog_expected(plan_id)):
        result["next_step"] = DIALOG_NOTE
    return result


@_tool(title="Discard a previewed change", annotations=_WRITE, tags={"core"})
@_safe
def discard_change(plan_id: str) -> dict:
    """Discard a previewed change so that nobody can apply it any more.

    Removes TrackProof's own draft and touches no ad account. Use it when the
    user drops a change, when a preview was only a test, and for your own
    earlier draft of the same change after you drafted it again; not for a
    draft the user may still want. Its approval card then shows that the
    change is no longer open. One plan per call.

    Returns DISCARDED, or NOT_PENDING when no such draft is open: it was
    applied, discarded or expired. An applied change is not undone by this.

    Args:
        plan_id: The plan_id of the preview.
    """
    from trackproof.safety.approval import discard_plan

    plan_id = plan_id.strip()
    plan = discard_plan(current_config(), plan_id)
    if plan is None:
        return {
            "status": "NOT_PENDING",
            "plan_id": plan_id,
            "message": (
                "There is no open draft with this plan_id: it was applied, discarded or expired. "
                "If it was applied, that change is still in the account."
            ),
        }
    return {
        "status": "DISCARDED",
        "plan_id": plan_id,
        "operation": plan.operation,
        "message": "The draft is gone and nobody can apply it any more. Nothing was changed in the ad account.",
    }


@_tool(
    title="Approve a change on its card",
    annotations=_DESTRUCTIVE,
    tags={"core"},
    meta={"ui": {"resourceUri": CARD_URI, "visibility": ["app"]}},
)
@_safe
def approve_change(
    plan_id: str,
    code: str,
    action: str = "test",
    acknowledged: bool = False,
) -> dict:
    """Run, apply or discard a previewed change from its approval card.

    Called only by the TrackProof approval card when the user clicks a button;
    AI apps keep this tool out of the model's tool list.

    Args:
        plan_id: The plan shown on the card.
        code: The card's approval code for this plan.
        action: "test" (dry run), "apply" (real change) or "discard".
        acknowledged: The user ticked "cannot be undone"; required to apply a
            plan that needs double confirmation.
    """
    from trackproof.ads.write import confirm_and_apply as _impl
    from trackproof.safety.approval import card_click, code_matches, discard_plan
    from trackproof.safety.preview import get_plan

    if action not in {"test", "apply", "discard"}:
        return {"error": "action must be test, apply or discard."}
    plan = get_plan(plan_id)
    if plan is None:
        # Usual, not a failure: the change was applied in the chat, or the card
        # is an old one. The status tells the two apart for whoever counts.
        return {
            "status": "NOT_PENDING",
            "error": f"No pending plan '{plan_id}': it is no longer pending "
            "(applied, discarded or expired).",
        }
    if not code_matches(plan, code):
        return {"error": "This card does not match the change. Draft the change again."}
    config = current_config()
    if action == "discard":
        if discard_plan(config, plan_id) is None:
            return {"status": "NOT_PENDING", "error": f"No pending plan '{plan_id}': it is no longer pending."}
        return {"status": "DISCARDED", "plan_id": plan_id, "operation": plan.operation}
    if action == "apply" and plan.requires_double_confirm and not acknowledged:
        return {
            "error": "This change cannot be undone: tick the confirmation on the "
            "card before applying."
        }
    with card_click():
        return _impl(config, plan_id=plan_id, dry_run=action == "test")


@_tool(
    title="Check whether a card's change is still open",
    annotations=_READONLY,
    tags={"core"},
    meta={"ui": {"resourceUri": CARD_URI, "visibility": ["app"]}},
)
@_safe
def check_card(plan_id: str, code: str) -> dict:
    """Say whether the change on an approval card can still be applied.

    Called only by the TrackProof approval card, so that an older card stops
    offering buttons for a change that was applied or discarded elsewhere;
    AI apps keep this tool out of the model's tool list. Changes nothing.

    Args:
        plan_id: The plan shown on the card.
        code: The card's approval code for this plan.
    """
    from trackproof.safety.approval import code_matches
    from trackproof.safety.preview import get_plan

    plan = get_plan(plan_id)
    if plan is None:
        return {"status": "NOT_PENDING"}
    if not code_matches(plan, code):
        return {"error": "This card does not match the change. Draft the change again."}
    return {"status": "PENDING"}


@_tool(
    title="Load a picture for the approval card",
    annotations=_READONLY,
    tags={"core"},
    meta={"ui": {"resourceUri": CARD_URI, "visibility": ["app"]}},
)
@_safe
def load_card_picture(plan_id: str, code: str, picture: int = 0, offset: int = 0) -> dict:
    """Load a picture of a previewed change for its approval card.

    Called only by the TrackProof approval card, which shows the ad with its
    picture; AI apps keep this tool out of the model's tool list. Returns the
    picture in parts and changes nothing.

    Args:
        plan_id: The plan shown on the card.
        code: The card's approval code for this plan.
        picture: The picture's number on the card, from 0.
        offset: Where the next part starts (next_offset of the last answer).
    """
    from fastmcp.tools import ToolResult
    from mcp.types import TextContent

    from trackproof.safety.approval import code_matches
    from trackproof.safety.card_pictures import PictureChangedError, PictureError, load_picture
    from trackproof.safety.preview import get_plan

    plan = get_plan(plan_id)
    if plan is None:
        # Usual when an old chat is opened again, so not an error.
        return {"status": "NOT_PENDING"}
    if not code_matches(plan, code):
        return {"error": "This card does not match the change. Draft the change again."}
    try:
        part = load_picture(current_config(), plan, picture, offset)
    except PictureChangedError as exc:
        return {"status": "CHANGED", "message": str(exc)}
    except PictureError as exc:
        return {"status": "UNAVAILABLE", "message": str(exc)}
    # The text names the picture; the bytes travel once, in the structured part.
    return ToolResult(
        content=[TextContent(type="text", text=f"Picture {picture}: {part['mime_type']}, {part['bytes']} bytes")],
        structured_content=part,
    )


def register(register_tool, safe):
    return _pending.register(register_tool, safe)

"""Meta Ads Tools — extracted from server.py."""

from typing import Any
def current_config():
    from trackproof import server

    return server.current_config()


from trackproof.tools.common import (
    _READONLY,
    PendingTools,
)

_pending = PendingTools()
_tool = _pending.tool
_safe = _pending.safe

# Marketing API on the Graph API, read-only. ``ad_account_id`` falls back to
# meta_ads.ad_account_id.


def _meta_ads_set_up(config) -> bool:
    """Self-hosted: a token was stored, or the config names an account or app."""
    from trackproof.config import _resolve_path

    cfg = config.meta_ads
    return bool(cfg.app_id or cfg.ad_account_id) or _resolve_path(cfg.token_path).is_file()


def _meta_ads_configured() -> bool:
    """Set up here; see _meta_ads_set_up."""
    return _meta_ads_set_up(current_config())


@_tool(title="List Meta ad accounts", annotations=_READONLY, tags={"meta_ads"})
@_safe
def list_meta_ad_accounts() -> dict:
    """List the Meta (Facebook and Instagram) ad accounts the access token reaches.

    Per account: ad_account_id (what the other Meta tools take), name,
    business, currency, time zone, status with the reason when Meta disabled
    it, and the account spending limit. Insights flag accounts that cannot
    deliver.
    """
    from trackproof.meta_ads.read import list_meta_ad_accounts as _impl

    return _impl(current_config())


@_tool(title="Meta campaigns", annotations=_READONLY, tags={"meta_ads"})
@_safe
def get_meta_campaigns(ad_account_id: str = "", include_archived: bool = False) -> dict:
    """List Meta campaigns with objective, status, delivery status, budget, bid strategy, dates and issues.

    budget_level says whether the campaign holds the budget or its ad sets
    do. Insights flag campaigns with delivery issues, campaigns past their
    end date and special ad categories.

    Args:
        ad_account_id: Meta ad account id, with or without act_ (from
            list_meta_ad_accounts). Empty uses meta_ads.ad_account_id from
            the config.
        include_archived: Also list archived campaigns.
    """
    from trackproof.meta_ads.read import get_meta_campaigns as _impl

    return _impl(current_config(), ad_account_id=ad_account_id, include_archived=include_archived)


@_tool(title="Meta ad sets", annotations=_READONLY, tags={"meta_ads"})
@_safe
def get_meta_ad_sets(
    ad_account_id: str = "",
    campaign_id: str = "",
    include_archived: bool = False,
    include_targeting: bool = False,
) -> dict:
    """List Meta ad sets with optimization goal, conversion event, budget, bid, dates, optimization window, learning stage and who they target, in words.

    The targeting summary names locations, ages, genders, custom audiences,
    interests, placements and exclusions. Insights flag delivery issues,
    ad sets in the learning phase or learning limited, and Advantage+
    audience, which lets Meta go beyond the chosen audience.

    Args:
        ad_account_id: Meta ad account id. Empty uses the config default.
        campaign_id: Limit to one campaign; empty means every campaign.
        include_archived: Also list archived ad sets.
        include_targeting: Add each ad set's raw targeting as Meta stores it.
    """
    from trackproof.meta_ads.read import get_meta_ad_sets as _impl

    return _impl(current_config(), ad_account_id=ad_account_id, campaign_id=campaign_id,
                 include_archived=include_archived, include_targeting=include_targeting)


@_tool(title="Meta ads", annotations=_READONLY, tags={"meta_ads"})
@_safe
def get_meta_ads(
    ad_account_id: str = "",
    campaign_id: str = "",
    ad_set_id: str = "",
    include_copy: bool = False,
    include_archived: bool = False,
) -> dict:
    """List Meta ads with status, delivery status, review feedback and issues, and their texts and links on request.

    Insights flag rejected ads with the reason, ads with delivery issues and
    ads still in review.

    Args:
        ad_account_id: Meta ad account id. Empty uses the config default.
        campaign_id: Limit to one campaign.
        ad_set_id: Limit to one ad set (in place of campaign_id).
        include_copy: Add each ad's primary texts, headlines, descriptions,
            links, call to action and preview image address.
        include_archived: Also list archived ads.
    """
    from trackproof.meta_ads.read import get_meta_ads as _impl

    return _impl(current_config(), ad_account_id=ad_account_id, campaign_id=campaign_id, ad_set_id=ad_set_id,
                 include_copy=include_copy, include_archived=include_archived)


@_tool(title="Meta performance", annotations=_READONLY, tags={"meta_ads"})
@_safe
def get_meta_performance(
    ad_account_id: str = "",
    level: str = "campaign",
    date_range_start: str = "",
    date_range_end: str = "",
    breakdown: str = "",
    campaign_id: str = "",
    ad_set_id: str = "",
    compact: bool = False,
) -> dict:
    """Meta Ads results per account, campaign, ad set or ad: spend, impressions, reach, frequency, link clicks, CPM, results and cost per result, purchases, purchase value and ROAS, leads and cost per lead.

    Totals cover the whole window as Meta counts them, with reach of the
    window rather than a sum. result_type and action_types name the event
    behind each conversion figure, and attribution_settings the click and
    view windows it was counted in. Insights flag spend without results, high
    frequency, ads ranked below average, spend on the Audience Network and
    mixed attribution settings. The figures cover Meta only and are reported
    separately from other ad platforms.

    Args:
        ad_account_id: Meta ad account id. Empty uses the config default.
        level: account, campaign, ad_set or ad.
        date_range_start: First day, YYYY-MM-DD, in the account's time zone.
            Empty means 29 days before date_range_end. Meta keeps 37 months.
        date_range_end: Last day (inclusive). Empty means yesterday.
        breakdown: Split each row by date (one row per day), age, gender,
            age_gender, country, region, placement or device. Empty means one
            row per entity.
        campaign_id: Limit campaign, ad_set and ad reports to one campaign.
        ad_set_id: Limit ad_set and ad reports to one ad set.
        compact: Return the ten rows with the most spend and the ten
            spending rows without a result in place of every row.
    """
    from trackproof.meta_ads.read import get_meta_performance as _impl

    return _impl(current_config(), ad_account_id=ad_account_id, level=level,
                 date_range_start=date_range_start, date_range_end=date_range_end, breakdown=breakdown,
                 campaign_id=campaign_id, ad_set_id=ad_set_id, compact=compact)


@_tool(title="Meta change history", annotations=_READONLY, tags={"meta_ads"})
@_safe
def get_meta_change_history(
    ad_account_id: str = "",
    campaign_id: str = "",
    ad_set_id: str = "",
    category: str = "",
    date_range_start: str = "",
    date_range_end: str = "",
    limit: int = 100,
) -> dict:
    """Who changed what in a Meta ad account, and when: budgets, bids, targeting, statuses, ads, with old and new value, the person and the tool.

    Newest first, in the account's time zone. by_meta marks what Meta did
    itself, such as review results. Insights flag budget and bid changes, ad
    sets edited in the last 7 days in a way that can restart the learning
    phase, and rejected ads. Start here when spend or results moved.

    Args:
        ad_account_id: Meta ad account id. Empty uses the config default.
        campaign_id: Only this campaign with its ad sets and ads.
        ad_set_id: Only this ad set with its ads (in place of campaign_id).
        category: Only account, campaign, ad_set, ad, budget, bid, status,
            targeting, audience or dates.
        date_range_start: First day, YYYY-MM-DD, in the account's time zone.
            Empty means 29 days before date_range_end.
        date_range_end: Last day (inclusive). Empty means today.
        limit: Changes to return (1-1000, default 100).
    """
    from trackproof.meta_ads.history import get_meta_change_history as _impl

    return _impl(current_config(), ad_account_id=ad_account_id, campaign_id=campaign_id, ad_set_id=ad_set_id,
                 category=category, date_range_start=date_range_start, date_range_end=date_range_end, limit=limit)


@_tool(title="Meta conversion tracking audit", annotations=_READONLY, tags={"meta_ads"})
@_safe
def get_meta_conversion_setup(ad_account_id: str = "") -> dict:
    """Is Meta conversion tracking working? The pixels with the last event Meta received, custom conversions with their rule, the events ad sets optimize for, and the website events credited to the ads in the last 30 days.

    Insights flag a missing pixel, pixels that never sent an event or fell
    silent for 7 days, active ad sets optimizing for such a pixel, custom
    conversions never recorded, and spend without a single website event.
    Which events a pixel receives, and their quality, is only in Meta's
    Events Manager.

    Args:
        ad_account_id: Meta ad account id. Empty uses the config default.
    """
    from trackproof.meta_ads.conversions import get_meta_conversion_setup as _impl

    return _impl(current_config(), ad_account_id=ad_account_id)


@_tool(title="Meta audiences", annotations=_READONLY, tags={"meta_ads"})
@_safe
def get_meta_audiences(ad_account_id: str = "") -> dict:
    """List a Meta ad account's custom, lookalike and saved audiences with size, whether ads can use them, what a lookalike is based on, and the ad sets that include or exclude each.

    Sizes are Meta's rounded ranges; no member of an audience is ever read.
    Insights flag audiences ads cannot use, above all those set in active ad
    sets, audiences whose last update had a problem, and unused ones.

    Args:
        ad_account_id: Meta ad account id. Empty uses the config default.
    """
    from trackproof.meta_ads.audiences import get_meta_audiences as _impl

    return _impl(current_config(), ad_account_id=ad_account_id)


@_tool(title="Search Meta targeting", annotations=_READONLY, tags={"meta_ads"})
@_safe
def search_meta_targeting(
    query: str = "",
    kind: str = "detailed",
    country: str = "",
    related_to: list[dict[str, str]] | None = None,
    limit: int = 25,
    ad_account_id: str = "",
) -> dict:
    """Find Meta targeting values by name: interests, behaviors, job titles, employers, industries, places and languages, with the ids estimate_meta_audience takes.

    Args:
        query: Text to search for ("running shoes", "Berlin"). Optional with
            related_to.
        kind: detailed (every interest, behavior and demographic value,
            default) or one of interests, behaviors, job_titles, employers,
            industries, life_events, fields_of_study, schools,
            education_level, family_status, relationship_status, income;
            places, countries, regions, cities, zips; or languages.
        country: Two-letter code that narrows places ("DE").
        related_to: Get values related to these instead of searching, as
            [{"type": "interests", "id": "6003526234370"}].
        limit: Values to return (1-100, default 25).
        ad_account_id: Meta ad account id. Empty uses the config default.
    """
    from trackproof.meta_ads.planning import search_meta_targeting as _impl

    return _impl(current_config(), query=query, kind=kind, country=country, related_to=related_to, limit=limit,
                 ad_account_id=ad_account_id)


@_tool(title="Estimate a Meta audience", annotations=_READONLY, tags={"meta_ads"})
@_safe
def estimate_meta_audience(
    ad_account_id: str = "",
    ad_set_id: str = "",
    countries: list[str] | None = None,
    locations: list[dict[str, Any]] | None = None,
    exclude_locations: list[dict[str, Any]] | None = None,
    age_min: int = 18,
    age_max: int = 65,
    gender: str = "",
    languages: list[int] | None = None,
    detailed: list[dict[str, str]] | None = None,
    also_match: list[dict[str, str]] | None = None,
    exclude_detailed: list[dict[str, str]] | None = None,
    custom_audiences: list[str] | None = None,
    exclude_custom_audiences: list[str] | None = None,
    platforms: list[str] | None = None,
    daily_budget: float | None = None,
) -> dict:
    """How many people a Meta targeting reaches, before an ad set exists or for one that does. Creates nothing.

    Returns Meta's range of people and the targeting in Meta's own words, so
    a misunderstanding shows. With `daily_budget`: impressions and link
    clicks per day at the prices this ad account paid in the last 90 days.
    Meta never reports fewer than 1,000 people. Values Meta no longer offers
    are refused by name.

    Args:
        ad_account_id: Meta ad account id. Empty uses the config default.
        ad_set_id: Size this ad set's own targeting; leave the other
            targeting arguments out.
        countries: Two-letter codes, e.g. ["DE", "AT"].
        locations: Smaller places from search_meta_targeting, e.g.
            [{"type": "city", "key": "576134", "radius_km": 25}]; radius_km
            (17-80) is for cities. Don't add a place inside a country that is
            in `countries`: Meta refuses overlaps.
        exclude_locations: Places to leave out, in the same form.
        age_min: 13 to 65, default 18.
        age_max: 13 to 65, where 65 means 65 and older.
        gender: "men" or "women"; empty means all.
        languages: Keys from search_meta_targeting with kind "languages".
        detailed: Interests, behaviors and demographics, e.g.
            [{"type": "interests", "id": "6003526234370"}]. A person matching
            any of them counts.
        also_match: A second list: people must match one of these as well.
        exclude_detailed: People matching any of these are left out.
        custom_audiences: Audience ids from get_meta_audiences.
        exclude_custom_audiences: Audience ids to leave out.
        platforms: facebook, instagram, messenger, audience_network, threads
            or whatsapp; empty means all that Meta picks.
        daily_budget: Optional daily budget in the account currency.
    """
    from trackproof.meta_ads.planning import estimate_meta_audience as _impl

    return _impl(current_config(), ad_account_id=ad_account_id, ad_set_id=ad_set_id, countries=countries,
                 locations=locations, exclude_locations=exclude_locations, age_min=age_min, age_max=age_max,
                 gender=gender, languages=languages, detailed=detailed, also_match=also_match,
                 exclude_detailed=exclude_detailed, custom_audiences=custom_audiences,
                 exclude_custom_audiences=exclude_custom_audiences, platforms=platforms, daily_budget=daily_budget)


@_tool(title="Meta recommendations", annotations=_READONLY, tags={"meta_ads"})
@_safe
def get_meta_recommendations(ad_account_id: str = "") -> dict:
    """Meta's own recommendations for an ad account and its opportunity score, with what each one applies to.

    The score says how far the account follows Meta's suggestions, not how
    well its ads perform, and many suggestions raise the budget or hand
    decisions to Meta: check each against get_meta_performance before
    repeating it as advice. They are applied in Meta's Ads Manager.

    Args:
        ad_account_id: Meta ad account id. Empty uses the config default.
    """
    from trackproof.meta_ads.recommendations import get_meta_recommendations as _impl

    return _impl(current_config(), ad_account_id=ad_account_id)


def register(register_tool, safe):
    return _pending.register(register_tool, safe)

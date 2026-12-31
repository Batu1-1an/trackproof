"""LinkedIn Ads Tools — extracted from server.py."""

def current_config():
    from trackproof import server

    return server.current_config()


from trackproof.tools.common import (
    _READONLY,
    _WRITE,
    PendingTools,
)

_pending = PendingTools()
_tool = _pending.tool
_safe = _pending.safe

# Marketing API (versioned REST), read-only. ``ad_account_id`` falls back to
# linkedin_ads.ad_account_id.


def _linkedin_ads_configured() -> bool:
    """Set up here: the config names an app."""
    return bool(current_config().linkedin_ads.client_id)


@_tool(title="List LinkedIn ad accounts", annotations=_READONLY, tags={"linkedin_ads"})
@_safe
def list_linkedin_ad_accounts() -> dict:
    """List the LinkedIn ad accounts the signed-in LinkedIn member has a role on.

    Per account: ad_account_id (what the other LinkedIn tools take), name,
    currency, status, type, whether it is a test account, and the member's
    role (VIEWER can read only).
    """
    from trackproof.linkedin_ads.read import list_linkedin_ad_accounts as _impl

    return _impl(current_config())


@_tool(title="LinkedIn campaign groups", annotations=_READONLY, tags={"linkedin_ads"})
@_safe
def get_linkedin_campaign_groups(ad_account_id: str = "", include_archived: bool = False) -> dict:
    """List LinkedIn campaign groups with status, objective, budget, schedule and serving status.

    Insights flag active groups that cannot serve (billing, review, ended
    schedule).

    Args:
        ad_account_id: LinkedIn ad account id (from list_linkedin_ad_accounts).
            Empty uses linkedin_ads.ad_account_id from the config.
        include_archived: Also list archived and canceled groups.
    """
    from trackproof.linkedin_ads.read import get_linkedin_campaign_groups as _impl

    return _impl(current_config(), ad_account_id=ad_account_id, include_archived=include_archived)


@_tool(title="LinkedIn campaigns", annotations=_READONLY, tags={"linkedin_ads"})
@_safe
def get_linkedin_campaigns(
    ad_account_id: str = "",
    campaign_group_id: str = "",
    include_archived: bool = False,
    include_targeting: bool = False,
) -> dict:
    """List LinkedIn campaigns with type, objective, cost type, budgets, bid, schedule and serving status.

    Insights flag active campaigns that cannot serve, campaigns on the
    LinkedIn Audience Network (outside LinkedIn) and campaigns with
    audience expansion.

    Args:
        ad_account_id: LinkedIn ad account id. Empty uses the config default.
        campaign_group_id: Limit to one campaign group; empty means all.
        include_archived: Also list archived, completed and canceled campaigns.
        include_targeting: Add each campaign's raw targeting criteria
            (LinkedIn URNs for locations, job functions, industries, ...).
    """
    from trackproof.linkedin_ads.read import get_linkedin_campaigns as _impl

    return _impl(current_config(), ad_account_id=ad_account_id, campaign_group_id=campaign_group_id,
                 include_archived=include_archived, include_targeting=include_targeting)


@_tool(title="LinkedIn creatives", annotations=_READONLY, tags={"linkedin_ads"})
@_safe
def get_linkedin_creatives(
    ad_account_id: str = "",
    campaign_id: str = "",
    include_copy: bool = False,
    include_archived: bool = False,
) -> dict:
    """List LinkedIn creatives (ads) with status, review status, serving holds and the post they promote.

    Insights flag rejected creatives and active creatives held from serving.

    Args:
        ad_account_id: LinkedIn ad account id. Empty uses the config default.
        campaign_id: Limit to one campaign; empty means every campaign.
        include_copy: Also read each creative's headline, introduction text
            and landing page (one call per creative, at most 25).
        include_archived: Also list archived and canceled creatives.
    """
    from trackproof.linkedin_ads.read import get_linkedin_creatives as _impl

    return _impl(current_config(), ad_account_id=ad_account_id, campaign_id=campaign_id,
                 include_copy=include_copy, include_archived=include_archived)


@_tool(title="LinkedIn campaign targeting", annotations=_READONLY, tags={"linkedin_ads"})
@_safe
def get_linkedin_targeting(
    ad_account_id: str = "",
    campaign_id: str = "",
    campaign_group_id: str = "",
    include_archived: bool = False,
) -> dict:
    """Who each LinkedIn campaign targets, in words: locations, job functions, seniorities, titles, skills, industries, company sizes, companies, matched audiences and exclusions, with names.

    Per campaign: a one-sentence summary ("Job functions: Operations,
    Engineering AND Company size: 51-200 employees AND Locations: Germany;
    excluding ..."), the include groups and excludes with each value's
    name, and whether audience expansion or the LinkedIn Audience Network
    widens it. Insights flag campaigns that target only places and
    languages, active campaigns with identical targeting (they bid against
    each other) and campaigns reaching beyond their targeting.

    Args:
        ad_account_id: LinkedIn ad account id. Empty uses the config default.
        campaign_id: One campaign; empty means every active, paused and
            draft campaign.
        campaign_group_id: Limit to one campaign group.
        include_archived: Also list archived, completed and canceled campaigns.
    """
    from trackproof.linkedin_ads.targeting import get_linkedin_targeting as _impl

    return _impl(current_config(), ad_account_id=ad_account_id, campaign_id=campaign_id,
                 campaign_group_id=campaign_group_id, include_archived=include_archived)


@_tool(title="LinkedIn conversion tracking audit", annotations=_READONLY, tags={"linkedin_ads"})
@_safe
def get_linkedin_conversion_setup(
    ad_account_id: str = "",
    date_range_start: str = "",
    date_range_end: str = "",
) -> dict:
    """Is LinkedIn conversion tracking working? The Insight Tag and the sites it was last seen on, every conversion (method, URL rule, attribution windows, value, last recorded, attached campaigns, conversions credited in the window) and the spending campaigns with no conversion attached.

    Insights flag a missing or silent Insight Tag, no conversions defined,
    conversions switched off, never recorded or not recorded for 30 days,
    conversions attached to no campaign, conversions the site sends that no
    ad got credit for, and website campaigns that spent without a
    conversion. Answers whether LinkedIn's conversion figures can be trusted.

    Args:
        ad_account_id: LinkedIn ad account id. Empty uses the config default.
        date_range_start: First day for credited conversions and spend,
            YYYY-MM-DD. Empty means 29 days before date_range_end.
        date_range_end: Last day (inclusive). Empty means yesterday.
    """
    from trackproof.linkedin_ads.conversions import get_linkedin_conversion_setup as _impl

    return _impl(current_config(), ad_account_id=ad_account_id,
                 date_range_start=date_range_start, date_range_end=date_range_end)


@_tool(title="LinkedIn audiences", annotations=_READONLY, tags={"linkedin_ads"})
@_safe
def get_linkedin_audiences(ad_account_id: str = "", include_archived: bool = False) -> dict:
    """List a LinkedIn ad account's own audiences (uploaded lists, website and ad retargeting, predictive ones) with member count, status, and the campaigns that include or exclude each.

    Insights flag failed or expired audiences, above all those in active
    campaigns, audiences under LinkedIn's 300-member minimum, and ready ones
    no campaign uses.

    Args:
        ad_account_id: LinkedIn ad account id. Empty uses the config default.
        include_archived: Also list archived audiences.
    """
    from trackproof.linkedin_ads.audiences import get_linkedin_audiences as _impl

    return _impl(current_config(), ad_account_id=ad_account_id, include_archived=include_archived)


@_tool(title="Search LinkedIn targeting", annotations=_READONLY, tags={"linkedin_ads"})
@_safe
def search_linkedin_targeting(facet: str, query: str = "", limit: int = 25) -> dict:
    """Find LinkedIn targeting values (URNs with names) for one facet: places, job titles, skills, companies, industries, functions, seniorities, company sizes, languages and more.

    Facets with a text search (titles, skills, companies, locations,
    industries, schools, groups, interests) are searched by `query`; small
    facets (job_functions, seniorities, company_sizes, languages,
    years_of_experience, genders, age_ranges, company_revenue,
    company_growth) return their whole list, filtered by `query` when
    given. LinkedIn's title and skill search knows the English names.

    Args:
        facet: locations, profile_locations, languages, job_functions,
            seniorities, titles, past_titles, skills, industries,
            company_sizes, companies, past_companies, followed_companies,
            company_revenue, company_growth, company_category, degrees,
            fields_of_study, schools, member_groups, member_traits,
            interests, years_of_experience, age_ranges or genders.
        query: Text to search for ("Munich", "Construction Manager");
            empty lists a small facet whole.
        limit: Values to return (1-100, default 25).
    """
    from trackproof.linkedin_ads.planning import search_linkedin_targeting as _impl

    return _impl(current_config(), facet=facet, query=query, limit=limit)


@_tool(title="Estimate a LinkedIn audience", annotations=_READONLY, tags={"linkedin_ads"})
@_safe
def estimate_linkedin_audience(
    ad_account_id: str = "",
    campaign_id: str = "",
    targeting: dict[str, list[str]] | None = None,
    exclude: dict[str, list[str]] | None = None,
    campaign_type: str = "sponsored_content",
    daily_budget: float | None = None,
) -> dict:
    """Size a LinkedIn audience and get LinkedIn's bid and budget guidance before launching or changing a campaign. Creates nothing.

    Returns the targeting as a sentence, the audience size, LinkedIn's
    suggested CPM and CPC bids (range and default), bid limits and daily
    budget limits, and the account's own recent CPM, CPC and CTR. With
    `daily_budget`: impressions and clicks per day and how many days the
    budget needs to reach the audience once. Insights flag audiences under
    LinkedIn's 300-member minimum, below its recommended 50,000, very broad
    ones, and budgets large enough to drive frequency up. LinkedIn returns
    its guidance in USD whatever the account currency; it is labelled, not
    converted.

    Args:
        ad_account_id: LinkedIn ad account id. Empty uses the config default.
        campaign_id: Start from this campaign's targeting.
        targeting: Facet → list of URNs from search_linkedin_targeting,
            e.g. {"locations": ["urn:li:geo:101282230"], "seniorities":
            ["urn:li:seniority:5"]}. Values in a facet are OR, facets are
            AND. With campaign_id, each facet given replaces the campaign's
            (an empty list removes it): a what-if. A location is required.
        exclude: Facet → URNs to leave out; with campaign_id it replaces
            that facet's exclusions.
        campaign_type: "sponsored_content" (default), "text_ads" or
            "message_ads" (priced per message sent: the guidance is
            cost_per_send).
        daily_budget: Optional daily budget in the account currency.
    """
    from trackproof.linkedin_ads.planning import estimate_linkedin_audience as _impl

    return _impl(current_config(), ad_account_id=ad_account_id, campaign_id=campaign_id, targeting=targeting,
                 exclude=exclude, campaign_type=campaign_type, daily_budget=daily_budget)


@_tool(title="LinkedIn audience demographics", annotations=_READONLY, tags={"linkedin_ads"})
@_safe
def get_linkedin_demographics(
    ad_account_id: str = "",
    dimension: str = "overview",
    date_range_start: str = "",
    date_range_end: str = "",
    campaign_id: str = "",
    limit: int = 25,
) -> dict:
    """Who saw the LinkedIn ads: impressions, clicks and spend by job function, seniority, industry, company size, company, job title, country, region or county, with readable names.

    "overview" returns the top 5 job functions, seniorities, industries and
    company sizes in one call. Per segment: impressions, share of
    impressions, clicks, landing page clicks, spend, conversions, leads,
    CTR; plus the account totals and how much of them the rows cover.
    LinkedIn's demographics are approximate and attribute spend and clicks
    only in part, so compare segments on impressions and share.

    Args:
        ad_account_id: LinkedIn ad account id. Empty uses the config default.
        dimension: "overview" (default), "job_function", "seniority",
            "industry", "company_size", "company", "job_title", "country",
            "region" or "county".
        date_range_start: First day, YYYY-MM-DD. Empty means 29 days before
            date_range_end.
        date_range_end: Last day (inclusive). Empty means the day before
            yesterday (demographics arrive 24 to 48 hours late).
        campaign_id: Limit to one campaign; empty means the whole account.
        limit: Rows per dimension (1-100, default 25; overview shows 5).
    """
    from trackproof.linkedin_ads.demographics import get_linkedin_demographics as _impl

    return _impl(current_config(), ad_account_id=ad_account_id, dimension=dimension,
                 date_range_start=date_range_start, date_range_end=date_range_end,
                 campaign_id=campaign_id, limit=limit)


@_tool(title="LinkedIn Ads performance", annotations=_READONLY, tags={"linkedin_ads"})
@_safe
def get_linkedin_performance(
    ad_account_id: str = "",
    level: str = "campaign",
    date_range_start: str = "",
    date_range_end: str = "",
    breakdown: str = "",
    campaign_id: str = "",
    compact: bool = False,
) -> dict:
    """LinkedIn Ads performance: spend, impressions, reach, frequency, clicks, CTR, CPC, CPM, conversions, CPA, leads, cost per lead, by day, device, placement or carousel card.

    Rows per entity for the chosen level with names and statuses joined,
    totals and insights (spend without conversions or leads, no conversion
    tracking, spend under paused campaigns, high frequency, spend on
    phones, Audience Network spend and CTR). Rows add average dwell time
    and, where the format ran, video completions, lead form opens and
    completion rate, and message ad sends and opens. Reach and frequency
    exist only for windows of up to 92 days and not per device, placement
    or card; totals carry the window's reach. Days are UTC.

    Args:
        ad_account_id: LinkedIn ad account id. Empty uses the config default.
        level: "account", "campaign_group", "campaign" (default) or "creative".
        date_range_start: First day, YYYY-MM-DD. Empty means 29 days before
            date_range_end.
        date_range_end: Last day (inclusive). Empty means yesterday.
        breakdown: Optional "date" (daily rows), "device", "placement"
            (LinkedIn or the Audience Network) or "carousel_card".
        campaign_id: Limit campaign or creative rows to one campaign.
        compact: Totals, top 10 rows by spend and zero-conversion spenders
            instead of every row.
    """
    from trackproof.linkedin_ads.read import get_linkedin_performance as _impl

    return _impl(current_config(), ad_account_id=ad_account_id, level=level,
                 date_range_start=date_range_start, date_range_end=date_range_end,
                 breakdown=breakdown, campaign_id=campaign_id, compact=compact)


@_tool(title="Draft pausing a LinkedIn Ads entity", annotations=_WRITE, tags={"linkedin_ads"})
@_safe
def pause_linkedin_entity(ad_account_id: str = "", entity_type: str = "", entity_id: str = "") -> dict:
    """Draft pausing a LinkedIn campaign group, campaign or ad (preview only).

    The preview names the entity and its current status. An ad that is in
    LinkedIn's review can't be paused. The returned plan_id is applied with
    confirm_and_apply, which refuses if the status changed since the preview.

    Args:
        ad_account_id: LinkedIn ad account id. Empty uses the config default.
        entity_type: "campaign_group", "campaign" or "creative" (an ad).
        entity_id: The numeric id from the read tools.
    """
    from trackproof.linkedin_ads.write import draft_linkedin_status as _impl

    return _impl(current_config(), action="pause", ad_account_id=ad_account_id,
                 entity_type=entity_type, entity_id=entity_id)


@_tool(title="Draft enabling a LinkedIn Ads entity", annotations=_WRITE, tags={"linkedin_ads"})
@_safe
def enable_linkedin_entity(ad_account_id: str = "", entity_type: str = "", entity_id: str = "") -> dict:
    """Draft enabling a paused LinkedIn campaign group, campaign or ad, or launching a draft (preview only).

    Warnings name a paused parent or a serving hold (billing, review) that
    would still keep it from delivering. Launching a DRAFT campaign or ad
    needs a double confirmation. The returned plan_id is applied with
    confirm_and_apply, which refuses if the status changed since the preview.

    Args:
        ad_account_id: LinkedIn ad account id. Empty uses the config default.
        entity_type: "campaign_group", "campaign" or "creative" (an ad).
        entity_id: The numeric id from the read tools.
    """
    from trackproof.linkedin_ads.write import draft_linkedin_status as _impl

    return _impl(current_config(), action="enable", ad_account_id=ad_account_id,
                 entity_type=entity_type, entity_id=entity_id)


@_tool(title="Draft LinkedIn campaign changes", annotations=_WRITE, tags={"linkedin_ads"})
@_safe
def update_linkedin_campaign(
    ad_account_id: str = "",
    campaign_id: str = "",
    daily_budget: float | None = None,
    total_budget: float | None = None,
    bid: float | None = None,
    end_date: str = "",
    remove_total_budget: bool = False,
    remove_end_date: bool = False,
) -> dict:
    """Draft a new daily budget, total budget, bid or end date for a LinkedIn campaign (preview only).

    Only the fields given change. The daily budget is capped by
    max_daily_budget and LinkedIn may spend up to 150 % of it on a strong
    day. A bid raise is capped by max_bid_increase_pct; campaigns on
    automated bidding (Maximum delivery) have no bid to set. Removing the
    total budget or the end date needs a double confirmation. LinkedIn's
    days are UTC: the campaign runs until the end of end_date in UTC.
    confirm_and_apply refuses if any of these fields changed in LinkedIn
    since the preview.

    Args:
        ad_account_id: LinkedIn ad account id. Empty uses the config default.
        campaign_id: The campaign's id (get_linkedin_campaigns).
        daily_budget: New daily budget in the account currency.
        total_budget: New lifetime budget in the account currency. On a
            campaign without a daily budget, its share per day until the end
            date is checked against the daily cap.
        bid: New bid, target cost or cost cap per the campaign's bidding,
            in the account currency.
        end_date: New last day, YYYY-MM-DD.
        remove_total_budget: Remove the lifetime budget (no lifetime limit).
        remove_end_date: Remove the end date (runs until paused).
    """
    from trackproof.linkedin_ads.write import draft_linkedin_campaign_update as _impl

    return _impl(current_config(), ad_account_id=ad_account_id, campaign_id=campaign_id,
                 daily_budget=daily_budget, total_budget=total_budget, bid=bid, end_date=end_date,
                 remove_total_budget=remove_total_budget, remove_end_date=remove_end_date)


@_tool(title="Draft LinkedIn campaign group changes", annotations=_WRITE, tags={"linkedin_ads"})
@_safe
def update_linkedin_campaign_group(
    ad_account_id: str = "",
    campaign_group_id: str = "",
    total_budget: float | None = None,
    end_date: str = "",
    remove_end_date: bool = False,
) -> dict:
    """Draft a new total budget or end date for a LinkedIn campaign group (preview only).

    The group's total budget caps all its campaigns together; its end date
    stops all of them at the end of that day in UTC. Removing the end date
    needs a double confirmation. confirm_and_apply refuses if the budget or
    schedule changed in LinkedIn since the preview.

    Args:
        ad_account_id: LinkedIn ad account id. Empty uses the config default.
        campaign_group_id: The group's id (get_linkedin_campaign_groups).
        total_budget: New total budget in the account currency. In a group
            with budget optimization, its share per day until the end date is
            checked against the daily cap.
        end_date: New last day, YYYY-MM-DD.
        remove_end_date: Remove the end date.
    """
    from trackproof.linkedin_ads.write import draft_linkedin_campaign_group_update as _impl

    return _impl(current_config(), ad_account_id=ad_account_id, campaign_group_id=campaign_group_id,
                 total_budget=total_budget, end_date=end_date, remove_end_date=remove_end_date)


@_tool(title="Draft a LinkedIn campaign group", annotations=_WRITE, tags={"linkedin_ads"})
@_safe
def draft_linkedin_campaign_group(
    ad_account_id: str = "",
    name: str = "",
    start_date: str = "",
    end_date: str = "",
    total_budget: float | None = None,
) -> dict:
    """Draft a new LinkedIn campaign group (created as a draft; preview only).

    A group bundles campaigns under one schedule and, optionally, one total
    budget (LinkedIn needs an end date with it). It is created in DRAFT and
    runs nothing until it is launched with enable_linkedin_entity.

    Args:
        ad_account_id: LinkedIn ad account id. Empty uses the config default.
        name: The group's name.
        start_date: First day, YYYY-MM-DD (UTC). Empty starts in a few minutes.
        end_date: Optional last day, YYYY-MM-DD; required with total_budget.
        total_budget: Optional total for all the group's campaigns, in the
            account currency.
    """
    from trackproof.linkedin_ads.create import draft_linkedin_campaign_group as _impl

    return _impl(current_config(), ad_account_id=ad_account_id, name=name, start_date=start_date,
                 end_date=end_date, total_budget=total_budget)


@_tool(title="Draft a LinkedIn campaign", annotations=_WRITE, tags={"linkedin_ads"})
@_safe
def draft_linkedin_campaign(
    ad_account_id: str = "",
    campaign_group_id: str = "",
    name: str = "",
    objective: str = "",
    ad_format: str = "single_image",
    targeting: dict | None = None,
    exclude: dict | None = None,
    language: str = "en",
    country: str = "",
    daily_budget: float | None = None,
    total_budget: float | None = None,
    bidding: str = "automated",
    bid: float | None = None,
    cost_type: str = "",
    start_date: str = "",
    end_date: str = "",
    audience_network: bool = False,
    audience_expansion: bool = False,
    organization_id: str = "",
) -> dict:
    """Draft a new LinkedIn campaign with targeting, budget and bidding (created as a draft; preview only).

    Build the targeting with search_linkedin_targeting and size it with
    estimate_linkedin_audience first; a location is required, and the
    LinkedIn interface language targeted is `language`/`country` unless
    targeting sets it. LinkedIn allows one per campaign; members who use
    LinkedIn in English need a second campaign, which the preview says. The campaign is created in DRAFT inside an existing group and
    runs nothing until it and an ad are launched with enable_linkedin_entity.
    The LinkedIn Audience Network and audience expansion stay off unless
    asked for. The daily budget is capped by max_daily_budget. Sponsored
    Content runs under the ad account's company page (organization_id to
    choose another).

    Args:
        ad_account_id: LinkedIn ad account id. Empty uses the config default.
        campaign_group_id: The group (get_linkedin_campaign_groups or
            draft_linkedin_campaign_group).
        name: The campaign's name.
        objective: "brand_awareness", "website_visits", "engagement",
            "lead_generation", "website_conversions" or "video_views".
        ad_format: "single_image" (default), "video", "carousel", "document"
            (Sponsored Content promoting a company page post) or "text_ad".
        targeting: Facet → list of URNs, e.g. {"locations":
            ["urn:li:geo:101282230"], "job_functions": [...], "seniorities": [...]}.
        exclude: Facet → URNs to exclude.
        language: Two-letter language of the ads (de, en).
        country: Two-letter country of the locale (DE, US); empty picks the
            usual one for the language.
        daily_budget: Daily budget in the account currency.
        total_budget: Optional lifetime budget (with an end_date when there
            is no daily budget; its share per day is then checked against the
            daily cap).
        bidding: "automated" (default, LinkedIn bids for the objective),
            "manual" (your bid per click or per 1,000 impressions) or
            "target_cost" (website visits and engagement).
        bid: The bid for manual or target cost bidding.
        cost_type: "CPC" or "CPM" for manual bidding (default CPC, CPM for
            brand awareness).
        start_date: First day, YYYY-MM-DD (UTC). Empty starts in a few minutes
            once launched.
        end_date: Optional last day, YYYY-MM-DD.
        audience_network: Also show in LinkedIn's partner apps and sites.
        audience_expansion: Also reach people similar to the targeting.
        organization_id: Company page id for Sponsored Content when it is not
            the ad account's own.
    """
    from trackproof.linkedin_ads.create import draft_linkedin_campaign as _impl

    return _impl(current_config(), ad_account_id=ad_account_id, campaign_group_id=campaign_group_id, name=name,
                 objective=objective, ad_format=ad_format, targeting=targeting, exclude=exclude,
                 language=language, country=country, daily_budget=daily_budget, total_budget=total_budget,
                 bidding=bidding, bid=bid, cost_type=cost_type, start_date=start_date, end_date=end_date,
                 audience_network=audience_network, audience_expansion=audience_expansion,
                 organization_id=organization_id)


@_tool(title="Draft a LinkedIn ad", annotations=_WRITE, tags={"linkedin_ads"})
@_safe
def draft_linkedin_ad(
    ad_account_id: str = "",
    campaign_id: str = "",
    name: str = "",
    post: str = "",
    headline: str = "",
    description: str = "",
    landing_page: str = "",
    lead_form_id: str = "",
    call_to_action: str = "LEARN_MORE",
) -> dict:
    """Draft a LinkedIn ad (created as a draft; preview only).

    Sponsored Content promotes an existing company page post: give `post`
    as urn:li:share:<id> or urn:li:ugcPost:<id> (or a link containing one);
    its text and link come from the post. In a lead generation campaign the
    ad also opens a lead form (`lead_form_id`, button `call_to_action`). A
    text ad takes `headline` (at most 25 characters), `description` (at
    most 75) and a reachable `landing_page`. The ad is created in DRAFT and
    runs nothing until it is launched with enable_linkedin_entity.

    Args:
        ad_account_id: LinkedIn ad account id. Empty uses the config default.
        campaign_id: The campaign (get_linkedin_campaigns or draft_linkedin_campaign).
        name: Optional name shown in Campaign Manager.
        post: The company page post to promote (Sponsored Content).
        headline: Text ad headline.
        description: Text ad description.
        landing_page: Text ad landing page.
        lead_form_id: Lead form for a lead generation campaign
            (get_linkedin_lead_forms or draft_linkedin_lead_form).
        call_to_action: The form button: APPLY, DOWNLOAD, VIEW_QUOTE,
            LEARN_MORE (default), SIGN_UP, SUBSCRIBE, REGISTER, JOIN, ATTEND
            or REQUEST_DEMO.
    """
    from trackproof.linkedin_ads.create import draft_linkedin_ad as _impl

    return _impl(current_config(), ad_account_id=ad_account_id, campaign_id=campaign_id, name=name, post=post,
                 headline=headline, description=description, landing_page=landing_page,
                 lead_form_id=lead_form_id, call_to_action=call_to_action)


@_tool(title="LinkedIn lead forms", annotations=_READONLY, tags={"linkedin_ads"})
@_safe
def get_linkedin_lead_forms(ad_account_id: str = "", include_archived: bool = False) -> dict:
    """The ad account's lead forms: state, headline, questions, privacy link and thank-you page.

    Submitted leads are not read here; that needs LinkedIn's separate Lead
    Sync product.

    Args:
        ad_account_id: LinkedIn ad account id. Empty uses the config default.
        include_archived: Also list archived forms.
    """
    from trackproof.linkedin_ads.lead_forms import get_linkedin_lead_forms as _impl

    return _impl(current_config(), ad_account_id=ad_account_id, include_archived=include_archived)


@_tool(title="Draft a LinkedIn lead form", annotations=_WRITE, tags={"linkedin_ads"})
@_safe
def draft_linkedin_lead_form(
    ad_account_id: str = "",
    name: str = "",
    headline: str = "",
    description: str = "",
    questions: list | None = None,
    privacy_policy_url: str = "",
    thank_you_message: str = "",
    thank_you_link: str = "",
    language: str = "en",
    country: str = "",
    consent_text: str = "",
) -> dict:
    """Draft a new LinkedIn lead form (preview only).

    Questions are predefined fields LinkedIn fills from the member's
    profile (first_name, last_name, email, work_email, phone, work_phone,
    company, job_title, job_function, seniority, company_size, industry,
    country, city, state, zip_code, linkedin_profile) or custom ones as
    {"text": "...", "options": [...]} (options make it multiple choice),
    at most 12. A privacy policy link is required. The form shows nowhere
    until a launched lead generation ad opens it, and stays fully editable
    until then.

    Args:
        ad_account_id: LinkedIn ad account id. Empty uses the config default.
        name: Internal name (Campaign Manager).
        headline: Shown at the top of the form, at most 60 characters.
        description: Optional text under it, at most 160 characters.
        questions: The questions, in order.
        privacy_policy_url: Your privacy policy.
        thank_you_message: Optional message after submitting, at most 300 characters.
        thank_you_link: Optional link on the thank-you screen.
        language: Two-letter language of the form (de, en).
        country: Two-letter country of the locale; empty picks the usual one.
        consent_text: Optional checkbox text, e.g. agreeing to be contacted.
    """
    from trackproof.linkedin_ads.lead_forms import draft_linkedin_lead_form as _impl

    return _impl(current_config(), ad_account_id=ad_account_id, name=name, headline=headline,
                 description=description, questions=questions, privacy_policy_url=privacy_policy_url,
                 thank_you_message=thank_you_message, thank_you_link=thank_you_link, language=language,
                 country=country, consent_text=consent_text)


@_tool(title="Draft LinkedIn lead form changes", annotations=_WRITE, tags={"linkedin_ads"})
@_safe
def update_linkedin_lead_form(
    ad_account_id: str = "",
    lead_form_id: str = "",
    headline: str = "",
    description: str = "",
    privacy_policy_url: str = "",
    thank_you_message: str = "",
    thank_you_link: str = "",
    archive: bool = False,
) -> dict:
    """Draft changes to a LinkedIn lead form's texts and links, or archive it (preview only).

    These fields stay editable after ads use the form. Archiving stops it
    collecting leads, can't be undone and needs a double confirmation.
    confirm_and_apply refuses if the form changed since the preview.

    Args:
        ad_account_id: LinkedIn ad account id. Empty uses the config default.
        lead_form_id: The form (get_linkedin_lead_forms).
        headline: New headline, at most 60 characters.
        description: New description, at most 160 characters.
        privacy_policy_url: New privacy policy link.
        thank_you_message: New thank-you message.
        thank_you_link: New link on the thank-you screen.
        archive: Archive the form (on its own, without other changes).
    """
    from trackproof.linkedin_ads.lead_forms import draft_linkedin_lead_form_update as _impl

    return _impl(current_config(), ad_account_id=ad_account_id, lead_form_id=lead_form_id, headline=headline,
                 description=description, privacy_policy_url=privacy_policy_url,
                 thank_you_message=thank_you_message, thank_you_link=thank_you_link, archive=archive)


def register(register_tool, safe):
    return _pending.register(register_tool, safe)

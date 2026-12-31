"""Google Ads — Brand Tools — extracted from server.py."""

def current_config():
    from trackproof import server

    return server.current_config()


from trackproof.tools.common import (
    _READONLY,
    _WRITE,
    _DESTRUCTIVE,
    _StrList,
    PendingTools,
)

_pending = PendingTools()
_tool = _pending.tool
_safe = _pending.safe

@_tool(title="Suggest brands", annotations=_READONLY, tags={"ads"})
@_safe
def suggest_brands(
    brand_prefix: str,
    selected_brand_ids: _StrList = [],  # noqa: B006
    customer_id: str = "",
) -> dict:
    """Resolve a brand name to the brands Google recognizes for it.

    Mirrors the brand picker in the Google Ads UI
    (BrandSuggestionService.SuggestBrands): takes a free-text name such as
    "EscapeGame München" or "NoWayOut" and returns the matching brands with
    their ID, display name, state, and associated URLs.

    The returned brand ID is the Commercial Knowledge Graph ID. Brand
    criteria — brand lists, brand exclusions — target that ID, not a display
    name, so a name is resolved here before it can go into a brand list.

    Args:
        brand_prefix: The brand name to look up, free text (e.g. "NoWayOut").
        selected_brand_ids: Commercial Knowledge Graph MIDs already picked,
            handed back so Google keeps them in the suggestion set while the
            prefix narrows. Optional.
        customer_id: Ads account ID. Defaults to the configured account.
    """
    from trackproof.ads.brands import suggest_brands as _impl

    return _impl(
        current_config(),
        brand_prefix=brand_prefix,
        selected_brand_ids=selected_brand_ids,
        customer_id=customer_id or current_config().ads.customer_id,
    )


@_tool(title="Check brand names", annotations=_READONLY, tags={"ads"})
@_safe
def check_brand_names(
    brand_names: _StrList,
    customer_id: str = "",
) -> dict:
    """Check a list of brand names against Google's brand knowledge graph.

    One SuggestBrands call per name, for the case where a shortlist has to be
    triaged instead of a single name resolved: which of these brands does
    Google know at all, and what is the ID of each?

    Returns checked / matched / no_match counts and one result per name with
    status "matched" (with a best-match brand plus all candidates) or
    "no_match" (empty candidate list — a normal answer, not an error).
    exact_match marks a candidate whose name matches the query apart from case
    and punctuation; anything else is a Google suggestion, not a guarantee.

    Args:
        brand_names: The names to triage, at most 25 per call — the API
            resolves one prefix per request, so longer lists take several calls.
        customer_id: Ads account ID. Defaults to the configured account.
    """
    from trackproof.ads.brands import check_brand_names as _impl

    return _impl(
        current_config(),
        brand_names=brand_names,
        customer_id=customer_id or current_config().ads.customer_id,
    )

@_tool(title="List brand lists", annotations=_READONLY, tags={"ads"})
@_safe
def get_brand_lists(
    customer_id: str = "",
) -> dict:
    """List all brand lists (SharedSets of type BRANDS) in the account.

    Returns each list's ID, name, status, and member count, plus the total —
    the basis for reusing an existing list with add_to_brand_list instead of
    duplicating it with propose_brand_list.

    Args:
        customer_id: Ads account ID. Defaults to the configured account.
    """
    from trackproof.ads.brands import get_brand_lists as _impl

    return _impl(
        current_config(),
        customer_id=customer_id or current_config().ads.customer_id,
    )

@_tool(title="Brands in a brand list", annotations=_READONLY, tags={"ads"})
@_safe
def get_brand_list_brands(
    shared_set_id: str,
    customer_id: str = "",
) -> dict:
    """List the brands inside a brand list.

    Returns the brands and their total. Each entry carries brand.entity_id
    (the Commercial KG MID that suggest_brands returns as id), the display
    name, primary URL, status and a criterion_id — the latter is what
    remove_from_brand_list needs.

    Args:
        shared_set_id: Numeric list ID from get_brand_lists (shared_set.id).
        customer_id: Ads account ID. Defaults to the configured account.
    """
    from trackproof.ads.brands import get_brand_list_brands as _impl

    return _impl(
        current_config(),
        customer_id=customer_id or current_config().ads.customer_id,
        shared_set_id=shared_set_id,
    )

@_tool(title="Campaigns using a brand list", annotations=_READONLY, tags={"ads"})
@_safe
def get_brand_list_campaigns(
    shared_set_id: str = "",
    customer_id: str = "",
) -> dict:
    """List which campaigns a brand list is attached to.

    Brand lists attach as CampaignCriterion rows of type BRAND_LIST (not as
    CampaignSharedSet like negative keyword lists). Returns each attachment's
    campaign ID, name and status, the criterion, and `role`: "excluded" when
    the criterion is negative, "targeted" when it restricts targeting to the
    list.

    Args:
        shared_set_id: Numeric list ID from get_brand_lists. When omitted,
            all brand-list attachments in the account are returned.
        customer_id: Ads account ID. Defaults to the configured account.
    """
    from trackproof.ads.brands import get_brand_list_campaigns as _impl

    return _impl(
        current_config(),
        customer_id=customer_id or current_config().ads.customer_id,
        shared_set_id=shared_set_id,
    )

@_tool(title="Draft a brand list", annotations=_WRITE, tags={"ads"})
@_safe
def propose_brand_list(
    list_name: str,
    brand_ids: _StrList,
    campaign_ids: _StrList = [],  # noqa: B006
    negative: bool = True,
    customer_id: str = "",
) -> dict:
    """Draft a brand list and optionally attach it to campaigns — returns a PREVIEW.

    Creates a SharedSet of type BRANDS, fills it with brands, and — when
    campaign_ids is given — attaches it to those campaigns.

    Returns a preview with a plan_id; nothing changes until the returned
    plan_id is applied with confirm_and_apply.

    Args:
        list_name: Name for the new list, as it should appear in Google Ads.
        brand_ids: Commercial Knowledge Graph MIDs — the `id` field from
            suggest_brands / check_brand_names, which resolve names; a
            display name alone cannot be written. Duplicates are dropped.
        campaign_ids: Optional numeric campaign IDs. When omitted, the list is
            created without being used yet; attach_brand_list_to_campaigns
            attaches it later.
        negative: True (default) excludes the brands from those campaigns;
            False restricts targeting to them instead.
        customer_id: Ads account ID. Defaults to the configured account.
    """
    from trackproof.ads.write import propose_brand_list as _impl

    return _impl(
        current_config(),
        customer_id=customer_id or current_config().ads.customer_id,
        list_name=list_name,
        brand_ids=brand_ids,
        campaign_ids=campaign_ids,
        negative=negative,
    )

@_tool(title="Draft additions to a brand list", annotations=_WRITE, tags={"ads"})
@_safe
def add_to_brand_list(
    shared_set_id: str,
    brand_ids: _StrList,
    customer_id: str = "",
) -> dict:
    """Append brands to an EXISTING brand list — returns a PREVIEW.

    For a list that already exists and only needs more brands
    (propose_brand_list creates a new list instead). The shared_set_id comes
    from get_brand_lists; get_brand_list_brands shows the brands already in
    the list, which makes a brand that would be added twice visible.

    Returns a preview with a plan_id; nothing changes until the returned
    plan_id is applied with confirm_and_apply.

    Args:
        shared_set_id: Numeric list ID from get_brand_lists.
        brand_ids: Commercial Knowledge Graph MIDs from suggest_brands.
        customer_id: Ads account ID. Defaults to the configured account.
    """
    from trackproof.ads.write import add_to_brand_list as _impl

    return _impl(
        current_config(),
        customer_id=customer_id or current_config().ads.customer_id,
        shared_set_id=shared_set_id,
        brand_ids=brand_ids,
    )

@_tool(title="Draft removing brands from a list", annotations=_DESTRUCTIVE, tags={"ads"})
@_safe
def remove_from_brand_list(
    shared_set_id: str,
    criterion_ids: _StrList,
    customer_id: str = "",
) -> dict:
    """Remove brands from a brand list — returns a PREVIEW.

    SharedCriteria have no status field, so removal is the only way to take a
    brand out of a list — there is nothing to pause. Removing a brand does not
    detach the list from any campaign.

    Returns a preview with a plan_id; nothing changes until the returned
    plan_id is applied with confirm_and_apply.

    Args:
        shared_set_id: Numeric list ID from get_brand_lists.
        criterion_ids: Numeric criterion_id values from get_brand_list_brands.
            This is irreversible — the brand leaves the list immediately.
        customer_id: Ads account ID. Defaults to the configured account.
    """
    from trackproof.ads.write import remove_from_brand_list as _impl

    return _impl(
        current_config(),
        customer_id=customer_id or current_config().ads.customer_id,
        shared_set_id=shared_set_id,
        criterion_ids=criterion_ids,
    )

@_tool(title="Draft attaching a brand list", annotations=_WRITE, tags={"ads"})
@_safe
def attach_brand_list_to_campaigns(
    shared_set_id: str,
    campaign_ids: _StrList,
    negative: bool = True,
    customer_id: str = "",
) -> dict:
    """Attach an existing brand list to one or more campaigns — returns a PREVIEW.

    Creates a CampaignCriterion.brand_list per campaign. This is NOT the
    CampaignSharedSet linkage used for negative keyword lists — brand lists are
    criteria, and `negative` decides the role. The shared_set_id comes from
    get_brand_lists; get_brand_list_campaigns lists existing attachments.

    Returns a preview with a plan_id; nothing changes until the returned
    plan_id is applied with confirm_and_apply.

    Args:
        shared_set_id: Numeric list ID from get_brand_lists.
        campaign_ids: Numeric campaign IDs to attach the list to.
        negative: True (default) excludes the brands from those campaigns;
            False restricts targeting to them instead.
        customer_id: Ads account ID. Defaults to the configured account.
    """
    from trackproof.ads.write import attach_brand_list_to_campaigns as _impl

    return _impl(
        current_config(),
        customer_id=customer_id or current_config().ads.customer_id,
        shared_set_id=shared_set_id,
        campaign_ids=campaign_ids,
        negative=negative,
    )

@_tool(title="Draft detaching a brand list", annotations=_DESTRUCTIVE, tags={"ads"})
@_safe
def detach_brand_list_from_campaigns(
    shared_set_id: str,
    campaign_ids: _StrList,
    customer_id: str = "",
) -> dict:
    """Detach a brand list from one or more campaigns — returns a PREVIEW.

    Removes the CampaignCriterion rows linking the list to those campaigns; the
    list itself and its brands are unchanged. get_brand_list_campaigns lists
    the existing attachments.

    Returns a preview with a plan_id; nothing changes until the returned
    plan_id is applied with confirm_and_apply.

    Args:
        shared_set_id: Numeric list ID from get_brand_lists.
        campaign_ids: Numeric campaign IDs to detach the list from. Campaigns
            that do not carry the list are reported as `not_attached` in the
            apply result instead of failing the batch.
        customer_id: Ads account ID. Defaults to the configured account.
    """
    from trackproof.ads.write import detach_brand_list_from_campaigns as _impl

    return _impl(
        current_config(),
        customer_id=customer_id or current_config().ads.customer_id,
        shared_set_id=shared_set_id,
        campaign_ids=campaign_ids,
    )


def register(register_tool, safe):
    return _pending.register(register_tool, safe)

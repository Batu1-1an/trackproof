"""Google Tag Manager — writes (opt-in: gtm.write_enabled) — extracted from server.py."""

def current_config():
    from trackproof import server

    return server.current_config()


from trackproof.tools.common import (
    _READONLY,
    _WRITE,
    _DESTRUCTIVE,
    _StrList,
    _StrListOpt,
    _DictList,
    _DictListOpt,
    _gtm_defaults,
    PendingTools,
)

_pending = PendingTools()
_tool = _pending.tool
_safe = _pending.safe

@_tool(title="Draft a Tag Manager tag", annotations=_WRITE, tags={"gtm"})
@_safe
def draft_gtm_tag(
    name: str = "",
    tag_type: str = "",
    parameters: _DictListOpt = None,
    firing_trigger_ids: _StrListOpt = None,
    blocking_trigger_ids: _StrListOpt = None,
    paused: bool | None = None,
    notes: str | None = None,
    tag_id: str = "",
    workspace_id: str = "",
    gtm_account_id: str = "",
    gtm_container_id: str = "",
) -> dict:
    """Draft creating or updating a Tag Manager tag — returns a PREVIEW.

    Without tag_id this creates a tag in a workspace; with tag_id it updates
    the existing tag. The edit lands in the workspace and changes nothing on
    the site until the workspace is published. Refused unless
    gtm.write_enabled is set, and Custom HTML (html) is refused as well
    unless gtm.allow_custom_html is set. Returns the resolved workspace, the
    tag type, the fields that would change and a plan_id.

    Args:
        name: Tag name, 1-200 characters. Required when creating a tag.
        tag_type: Tag type, required when creating a tag because GTM cannot
            change a tag's type later: googtag, gaawe (GA4 event), awct (Ads
            conversion), awcc, awud, sp (Ads remarketing), gclidw, flc, fls,
            img, html (Custom HTML) or cvt_<id> for a Community Gallery
            template.
        parameters: GTM parameter dicts with at least "type" and "key", for
            example gaawe [{"type": "TEMPLATE", "key": "eventName", "value":
            "form_submit"}] or awct [{"type": "TEMPLATE", "key":
            "conversionId", "value": "123456789"}, {"type": "TEMPLATE",
            "key": "conversionLabel", "value": "AbC-dEf"}]. On update they
            merge by key: passed keys replace, other keys stay.
        firing_trigger_ids: Trigger IDs that fire the tag (see
            list_gtm_triggers). The built-in All Pages trigger is
            "2147479553".
        blocking_trigger_ids: Trigger IDs that must not fire the tag.
        paused: True stores the tag paused instead of deleting it. None keeps
            the current state.
        notes: Free-form note stored on the tag. None keeps the current note.
        tag_id: Existing tag ID to update (see list_gtm_tags). Empty creates
            a new tag.
        workspace_id: Workspace to edit (see list_gtm_workspaces). Empty uses
            the Default Workspace, or the only workspace there is.
        gtm_account_id: Numeric GTM account ID (see list_gtm_accounts). Empty
            uses gtm.account_id from the config.
        gtm_container_id: Numeric GTM container ID (see list_gtm_containers).
            Empty uses gtm.container_id from the config.
    """
    from trackproof.gtm.write import draft_gtm_tag as _impl

    gtm_account_id, gtm_container_id = _gtm_defaults(gtm_account_id, gtm_container_id)
    return _impl(
        current_config(),
        account_id=gtm_account_id,
        container_id=gtm_container_id,
        tag_id=tag_id,
        workspace_id=workspace_id,
        name=name,
        tag_type=tag_type,
        parameters=parameters,
        firing_trigger_ids=firing_trigger_ids,
        blocking_trigger_ids=blocking_trigger_ids,
        paused=paused,
        notes=notes,
    )


@_tool(title="Draft a Tag Manager trigger", annotations=_WRITE, tags={"gtm"})
@_safe
def draft_gtm_trigger(
    name: str = "",
    trigger_type: str = "",
    custom_event_name: str = "",
    filters: _DictListOpt = None,
    custom_event_filters: _DictListOpt = None,
    auto_event_filters: _DictListOpt = None,
    parameters: _DictListOpt = None,
    notes: str | None = None,
    trigger_id: str = "",
    workspace_id: str = "",
    gtm_account_id: str = "",
    gtm_container_id: str = "",
) -> dict:
    """Draft creating or updating a Tag Manager trigger — returns a PREVIEW.

    Without trigger_id this creates a trigger in a workspace; with trigger_id
    it updates the existing one. The edit lands in the workspace and changes
    nothing on the site until the workspace is published. Refused unless
    gtm.write_enabled is set. Returns the resolved workspace, the trigger
    fields that would change and a plan_id.

    Args:
        name: Trigger name, 1-200 characters. Required when creating a
            trigger.
        trigger_type: Trigger type, required when creating a trigger and
            rejected on an existing one, because GTM cannot change it later:
            pageview, domReady, windowLoaded, click, linkClick,
            formSubmission, customEvent, elementVisibility, scrollDepth,
            youTubeVideo, historyChange, timer, jsError or triggerGroup.
        custom_event_name: The dataLayer event name. Required for trigger type
            customEvent, rejected for every other type, and rejected on an
            existing trigger, where the event name sits in its custom event
            filter.
        filters: GTM conditions, each a dict with "type" (EQUALS, CONTAINS,
            MATCH_REGEX, ...) and "parameter" (arg0 = variable, arg1 =
            value), for example clicks on tel: links [{"type": "CONTAINS",
            "parameter": [{"type": "TEMPLATE", "key": "arg0", "value":
            "{{Click URL}}"}, {"type": "TEMPLATE", "key": "arg1", "value":
            "tel:"}]}]. On update the list replaces the existing one.
        custom_event_filters: Conditions on custom event parameters, same
            shape as filters. On update the list replaces the existing one.
        auto_event_filters: Conditions on automatic event parameters, same
            shape as filters. On update the list replaces the existing one.
        parameters: GTM parameter dicts with at least "type" and "key". On
            update they merge by key: passed keys replace, other keys stay.
        notes: Free-form note stored on the trigger. None keeps the current
            note.
        trigger_id: Existing trigger ID to update (see list_gtm_triggers).
            Empty creates a new trigger.
        workspace_id: Workspace to edit (see list_gtm_workspaces). Empty uses
            the Default Workspace, or the only workspace there is.
        gtm_account_id: Numeric GTM account ID (see list_gtm_accounts). Empty
            uses gtm.account_id from the config.
        gtm_container_id: Numeric GTM container ID (see list_gtm_containers).
            Empty uses gtm.container_id from the config.
    """
    from trackproof.gtm.write import draft_gtm_trigger as _impl

    gtm_account_id, gtm_container_id = _gtm_defaults(gtm_account_id, gtm_container_id)
    return _impl(
        current_config(),
        account_id=gtm_account_id,
        container_id=gtm_container_id,
        trigger_id=trigger_id,
        workspace_id=workspace_id,
        name=name,
        trigger_type=trigger_type,
        custom_event_name=custom_event_name,
        filters=filters,
        custom_event_filters=custom_event_filters,
        auto_event_filters=auto_event_filters,
        parameters=parameters,
        notes=notes,
    )


@_tool(title="Draft a Tag Manager variable", annotations=_WRITE, tags={"gtm"})
@_safe
def draft_gtm_variable(
    name: str = "",
    variable_type: str = "",
    data_layer_key: str = "",
    default_value: str | None = None,
    parameters: _DictListOpt = None,
    notes: str | None = None,
    variable_id: str = "",
    workspace_id: str = "",
    gtm_account_id: str = "",
    gtm_container_id: str = "",
) -> dict:
    """Draft creating or updating a Tag Manager variable: returns a PREVIEW.

    Without variable_id this creates a variable in a workspace; with
    variable_id it updates the existing one. Data Layer Variables, the usual
    source for GA4 ecommerce values, take data_layer_key (e.g.
    "ecommerce.value") instead of raw parameters. Tags and triggers use a
    variable as {{name}}; renaming one they reference is refused, because
    the references would break (the GTM UI renames safely). Custom
    JavaScript variables run code on the site and are refused unless
    gtm.allow_custom_html is set. The edit lands in the workspace and
    changes nothing on the site until the workspace is published. Refused
    unless gtm.write_enabled is set.

    Args:
        name: Variable name, 1-200 characters without curly braces.
            Required when creating a variable.
        variable_type: Required when creating, fixed afterwards: v (Data
            Layer Variable), c (Constant), u (URL), k (1st-party cookie), j
            (JavaScript Variable, reads a global), aev (Auto-Event
            Variable), d (DOM element), f (HTTP referrer), e (Custom event),
            smm (Lookup table), remm (RegEx table), jsm (Custom JavaScript,
            gated) or cvt_<id> for a custom template.
        data_layer_key: For Data Layer Variables: the dataLayer key to read,
            dot notation for nested values, e.g. "ecommerce.transaction_id".
        default_value: For Data Layer Variables: the value when the key is
            missing. None sets no default.
        parameters: GTM parameter dicts with at least "type" and "key" for
            the other types, e.g. a Constant's [{"type": "TEMPLATE", "key":
            "value", "value": "G-ABC123"}]. On update they merge by key.
        notes: Free-form note stored on the variable. None keeps the current
            note.
        variable_id: Existing variable ID to update (see list_gtm_variables).
            Empty creates a new variable.
        workspace_id: Workspace to edit (see list_gtm_workspaces). Empty uses
            the Default Workspace, or the only workspace there is.
        gtm_account_id: Numeric GTM account ID (see list_gtm_accounts). Empty
            uses gtm.account_id from the config.
        gtm_container_id: Numeric GTM container ID (see list_gtm_containers).
            Empty uses gtm.container_id from the config.
    """
    from trackproof.gtm.write import draft_gtm_variable as _impl

    gtm_account_id, gtm_container_id = _gtm_defaults(gtm_account_id, gtm_container_id)
    return _impl(
        current_config(),
        account_id=gtm_account_id,
        container_id=gtm_container_id,
        variable_id=variable_id,
        workspace_id=workspace_id,
        name=name,
        variable_type=variable_type,
        data_layer_key=data_layer_key,
        default_value=default_value,
        parameters=parameters,
        notes=notes,
    )


@_tool(title="Draft deleting a Tag Manager tag, trigger or variable", annotations=_DESTRUCTIVE, tags={"gtm"})
@_safe
def draft_delete_gtm_entity(
    entity_type: str,
    entity_id: str,
    workspace_id: str = "",
    gtm_account_id: str = "",
    gtm_container_id: str = "",
) -> dict:
    """Draft deleting a Tag Manager tag, trigger or variable — returns a PREVIEW.

    The entity is removed from a workspace and stays on the site until the
    workspace is published. A trigger that any tag still references, or a
    variable that a tag, trigger or other variable uses as {{name}}, is
    refused up front, with the references named. Refused unless
    gtm.write_enabled is set. Returns the entity that would be deleted, the
    resolved workspace and a plan_id.

    Args:
        entity_type: "tag", "trigger" or "variable".
        entity_id: Numeric ID of the entity (see list_gtm_tags,
            list_gtm_triggers and list_gtm_variables).
        workspace_id: Workspace to edit (see list_gtm_workspaces). Empty uses
            the Default Workspace, or the only workspace there is.
        gtm_account_id: Numeric GTM account ID (see list_gtm_accounts). Empty
            uses gtm.account_id from the config.
        gtm_container_id: Numeric GTM container ID (see list_gtm_containers).
            Empty uses gtm.container_id from the config.
    """
    from trackproof.gtm.write import draft_delete_gtm_entity as _impl

    gtm_account_id, gtm_container_id = _gtm_defaults(gtm_account_id, gtm_container_id)
    return _impl(
        current_config(),
        account_id=gtm_account_id,
        container_id=gtm_container_id,
        entity_type=entity_type,
        entity_id=entity_id,
        workspace_id=workspace_id,
    )


@_tool(title="Draft publishing a Tag Manager workspace", annotations=_DESTRUCTIVE, tags={"gtm"})
@_safe
def draft_publish_gtm_workspace(
    version_name: str = "",
    version_notes: str = "",
    workspace_id: str = "",
    gtm_account_id: str = "",
    gtm_container_id: str = "",
) -> dict:
    """Draft publishing a Tag Manager workspace LIVE — returns a PREVIEW.

    Every pending change in the workspace goes live, including changes other
    people made in the GTM UI; the preview lists them all. Apply refuses when
    the workspace changed after the preview, has merge conflicts, or reports
    compiler errors in a quick preview, and it refuses a Custom HTML tag
    being added or changed while gtm.allow_custom_html is off. Refused unless
    gtm.write_enabled is set. Returns the pending changes, the version that
    is live now (for a one-step rollback), the version name that would be
    created and a plan_id. That gate matches the tag type html; a Custom
    JavaScript variable or a custom template tag (cvt_…), which can inject a
    script, is not covered and needs review in the GTM UI.

    Args:
        version_name: Name of the container version created by the publish.
            Empty uses "TrackProof publish <UTC timestamp>".
        version_notes: Notes stored on the created version. Empty leaves them
            out.
        workspace_id: Workspace to publish (see list_gtm_workspaces). Empty
            uses the Default Workspace, or the only workspace there is.
        gtm_account_id: Numeric GTM account ID (see list_gtm_accounts). Empty
            uses gtm.account_id from the config.
        gtm_container_id: Numeric GTM container ID (see list_gtm_containers).
            Empty uses gtm.container_id from the config.
    """
    from trackproof.gtm.write import draft_publish_gtm_workspace as _impl

    gtm_account_id, gtm_container_id = _gtm_defaults(gtm_account_id, gtm_container_id)
    return _impl(
        current_config(),
        account_id=gtm_account_id,
        container_id=gtm_container_id,
        workspace_id=workspace_id,
        version_name=version_name,
        version_notes=version_notes,
    )


@_tool(title="Draft rolling back Tag Manager to a version", annotations=_DESTRUCTIVE, tags={"gtm"})
@_safe
def draft_rollback_gtm_version(
    version_id: str,
    gtm_account_id: str = "",
    gtm_container_id: str = "",
) -> dict:
    """Draft republishing an older Tag Manager version LIVE; returns a PREVIEW.

    A rollback publishes an existing container version again. The preview
    diffs the live version against the target, so it lists every tag,
    trigger and variable that changes on the site, and it pins the live
    version: apply refuses when another version went live after the
    preview, or when the target was modified or archived. Workspaces are not
    changed. Refused unless gtm.write_enabled is set, and refused when the
    target adds or changes a Custom HTML tag while gtm.allow_custom_html is
    off. Returns the diff, previous_live_version_id (the version that
    restores today's state), the target version and a plan_id.

    Args:
        version_id: Container version ID to make live again (see
            list_gtm_versions and get_gtm_version_diff).
        gtm_account_id: Numeric GTM account ID (see list_gtm_accounts). Empty
            uses gtm.account_id from the config.
        gtm_container_id: Numeric GTM container ID (see list_gtm_containers).
            Empty uses gtm.container_id from the config.
    """
    from trackproof.gtm.write import draft_rollback_gtm_version as _impl

    gtm_account_id, gtm_container_id = _gtm_defaults(gtm_account_id, gtm_container_id)
    return _impl(
        current_config(),
        account_id=gtm_account_id,
        container_id=gtm_container_id,
        version_id=version_id,
    )


@_tool(title="Custom Google Ads query", annotations=_READONLY, tags={"ads"})
@_safe
def run_gaql(
    query: str,
    customer_id: str = "",
    format: str = "table",
) -> dict:
    """Execute an arbitrary GAQL (Google Ads Query Language) query.

    For queries beyond the dedicated report tools. Returns the result rows
    in the requested format with the query echoed back; cost fields stay in
    raw micros (cost_micros / 1,000,000 = account currency). A failing query
    returns an error with a hint. An answer holds at most 10,000 rows;
    `truncated` says when there are more.

    Queries the Google Ads API. GAQL syntax and fields:
    https://developers.google.com/google-ads/api/docs/query/overview

    Args:
        query: The GAQL query, e.g. "SELECT campaign.name, metrics.clicks
            FROM campaign WHERE segments.date DURING LAST_7_DAYS".
        customer_id: Google Ads customer ID, digits with or without dashes
            (123-456-7890). Empty uses the configured default account.
        format: Output format: "table" (default, readable), "json"
            (structured), or "csv" (exportable).
    """
    from trackproof.ads.gaql import run_gaql as _impl

    return _impl(
        current_config(),
        customer_id=customer_id or current_config().ads.customer_id,
        query=query,
        format=format,
    )


@_tool(title="Google Ads query reference", annotations=_READONLY, tags={"ads"})
@_safe
def get_gaql_reference() -> dict:
    """Return a quick reference for GAQL, the Google Ads Query Language.

    The syntax, the common resources and fields, date ranges, the rules
    behind the most frequent query errors and ready-made example queries,
    as markdown in `reference`. It is the text run_gaql queries are written
    from. The server returns it from its own files: no account is read.

    Full language reference of the Google Ads API:
    https://developers.google.com/google-ads/api/docs/query/overview
    """
    from trackproof.ads.gaql_reference import gaql_reference as _impl

    return _impl()


@_tool(title="Keyword bids", annotations=_READONLY, tags={"ads"})
@_safe
def get_keyword_bids(ad_group_id: str = "", campaign_id: str = "", customer_id: str = "") -> dict:
    """The keywords of one ad group or campaign with their maximum CPC bids.

    Each keyword carries its keyword_id, its own bid (max_cpc, null when it
    has none), the bid that applies (effective_max_cpc) and where it comes
    from (bid_source: keyword or ad_group), plus the ad group's bid and the
    campaign's bidding strategy. A keyword with a landing page of its own
    also carries final_url. keyword_bids_apply is false when the
    strategy sets bids itself and ignores keyword bids.

    Queries the Google Ads API:
    https://developers.google.com/google-ads/api/docs/start

    Args:
        ad_group_id: Numeric ad group ID. Pass this or campaign_id.
        campaign_id: Numeric campaign ID. Pass this or ad_group_id.
        customer_id: Google Ads customer ID (digits, dashes optional).
            Defaults to the configured account.
    """
    from trackproof.ads.bids import get_keyword_bids as _impl

    return _impl(
        current_config(),
        customer_id=customer_id or current_config().ads.customer_id,
        ad_group_id=ad_group_id,
        campaign_id=campaign_id,
    )


@_tool(title="Draft keyword bids", annotations=_WRITE, tags={"ads"})
@_safe
def draft_update_keyword_bids(bids: _DictList, customer_id: str = "") -> dict:
    """Draft new maximum CPC bids for keywords — returns a PREVIEW.

    Keyword bids apply only in campaigns on MANUAL_CPC: automated strategies
    set bids themselves and ignore them, so such a change is refused. A raise
    above safety.max_bid_increase_pct of the bid that applies now (the
    keyword's own or its ad group's) is refused. The preview shows current
    and new bid per keyword and returns a plan_id; nothing changes until
    confirm_and_apply applies it, which refuses if a bid changed meanwhile.

    Changes bids through the Google Ads API:
    https://developers.google.com/google-ads/api/docs/start

    Args:
        bids: [{"keyword_id", "max_cpc"}]. keyword_id is
            "<ad group id>~<keyword id>" as get_keyword_bids returns it.
            max_cpc is an amount in the account's currency (not micros); 0 or
            null removes the keyword's own bid so the ad group's applies.
            Up to 100 keywords.
        customer_id: Google Ads customer ID (digits, dashes optional).
            Defaults to the configured account.
    """
    from trackproof.ads.bids import update_keyword_bids as _impl

    return _impl(
        current_config(),
        customer_id=customer_id or current_config().ads.customer_id,
        bids=bids,
    )


@_tool(title="Draft landing pages for keywords", annotations=_WRITE, tags={"ads"})
@_safe
def update_keyword_urls(urls: _DictList, customer_id: str = "") -> dict:
    """Draft the landing page of existing keywords — returns a PREVIEW.

    A keyword with a final_url of its own sends its clicks there instead of
    to the ad's page; sitelinks keep their own. The pages are checked like an
    ad's and an unreachable one is refused. The preview shows the current and
    the new page per keyword and returns a plan_id; nothing changes until
    confirm_and_apply applies it, which refuses if a page changed meanwhile.
    A separate address for phones on the keyword is removed with the change,
    so phones go to the same page. For new keywords pass final_url in
    draft_keywords.

    Changes keywords through the Google Ads API:
    https://developers.google.com/google-ads/api/docs/start

    Args:
        urls: [{"keyword_id", "final_url"}]. keyword_id is
            "<ad group id>~<keyword id>" as get_keyword_bids returns it.
            final_url "" removes the keyword's own page, so the ad's applies.
            Up to 100 keywords.
        customer_id: Google Ads customer ID (digits, dashes optional).
            Defaults to the configured account.
    """
    from trackproof.ads.keyword_urls import update_keyword_urls as _impl

    return _impl(
        current_config(),
        customer_id=customer_id or current_config().ads.customer_id,
        urls=urls,
    )


@_tool(title="Draft a policy exception request", annotations=_WRITE, tags={"ads"})
@_safe
def draft_policy_exception(plan_id: str) -> dict:
    """Draft an exception request for a change Google refused — returns a PREVIEW.

    For new keywords (draft_keywords) and responsive search ads that a test
    run or apply answered with policy_findings. The new plan is the same
    change plus a request to review exactly those findings; it needs a double
    confirmation. Google saves the ad or keyword but does not show it unless
    a review, or a Google certificate where one is required, allows it.

    Only on the user's explicit wish, after showing them the policy and the
    words Google named and offering to change the text. Never for text that
    does break the policy. Refused when Google marks a keyword finding as not
    open to an exception, or when Google has not refused the plan.

    Uses the policy exemption of the Google Ads API:
    https://developers.google.com/google-ads/api/docs/policy-exemption/overview

    Args:
        plan_id: The plan Google refused.
    """
    from trackproof.ads.policy import draft_policy_exception as _impl

    return _impl(current_config(), plan_id=plan_id)


@_tool(title="Bid adjustments", annotations=_READONLY, tags={"ads"})
@_safe
def get_bid_adjustments(campaign_id: str = "", customer_id: str = "", ad_group_id: str = "") -> dict:
    """A campaign's bid adjustments for devices, locations and ad schedule windows, or an ad group's for devices and demographics.

    With ad_group_id: the ad group's device adjustments (they replace the
    campaign's for that device) and its age, gender, parental status and
    income adjustments, with how each dimension is targeted today.

    Each entry carries adjustment_pct (20 is +20%, -30 is -30%, 0 is no
    adjustment, -100 on a device means no ads there). `radius_targets` lists
    the areas around an address; their adjustments are changed in Google Ads. adjustments_used says
    what Google does with each kind under the campaign's bidding strategy:
    manual bidding and Maximize clicks use all of them, Smart Bidding uses
    only a device adjustment of -100%, and a target CPA treats device
    adjustments as changes of the target.

    Queries the Google Ads API. Google's rules for bid adjustments:
    https://support.google.com/google-ads/answer/2732132

    Args:
        campaign_id: Numeric campaign ID (or pass ad_group_id).
        customer_id: Google Ads customer ID (digits, dashes optional).
            Defaults to the configured account.
        ad_group_id: Numeric ad group ID, for its device and demographic adjustments.
    """
    if bool(str(campaign_id or "").strip()) == bool(str(ad_group_id or "").strip()):
        return {"error": "Pass exactly one of campaign_id or ad_group_id."}
    customer = customer_id or current_config().ads.customer_id
    if ad_group_id:
        from trackproof.ads.ad_group_bids import get_ad_group_bid_adjustments

        return get_ad_group_bid_adjustments(current_config(), customer_id=customer, ad_group_id=ad_group_id)
    from trackproof.ads.bids import get_bid_adjustments as _impl

    return _impl(current_config(), customer_id=customer, campaign_id=campaign_id)


@_tool(title="Draft bid adjustments", annotations=_WRITE, tags={"ads"})
@_safe
def draft_bid_adjustments(
    campaign_id: str = "", adjustments: _DictListOpt = None, customer_id: str = "", ad_group_id: str = "",
) -> dict:
    """Draft bid adjustments for a campaign's devices, locations or ad schedule windows, or an ad group's devices and demographics — returns a PREVIEW.

    With ad_group_id the adjustments are the ad group's: devices (-100 to 900;
    they replace the campaign's for that device) and demographics (age_range,
    gender, parental_status, income_range; -90 to 900). An ad group without
    criteria of a demographic dimension gets every group of it added once, so
    its reach stays the same and only the named groups change their bid; one
    that already targets a few groups only changes those (an adjustment that
    would widen the reach, or touch an excluded group, is refused).

    An adjustment raises or lowers bids for one device, one targeted location
    or one schedule window: device -100 to 900 percent, location and schedule
    -90 to 900. A device at -100 gets no ads at all, which needs a double
    confirmation. An adjustment the campaign's bidding strategy does not use
    is refused, and a raise above safety.max_bid_increase_pct in one step is
    refused. The preview shows current and new adjustment and returns a
    plan_id; nothing changes until confirm_and_apply applies it.

    Changes bid modifiers through the Google Ads API. Google's rules:
    https://support.google.com/google-ads/answer/2732132

    Args:
        campaign_id: Numeric campaign ID.
        adjustments: List of objects, each naming one target and its
            adjustment_pct: {"device": "MOBILE", "adjustment_pct": -20},
            {"geo_target_id": "2276", "adjustment_pct": 15} (a location the
            campaign targets) or {"schedule_id": "...", "adjustment_pct": 20}
            (a window from get_bid_adjustments). 0 removes an adjustment.
            Devices: DESKTOP, MOBILE, TABLET, CONNECTED_TV. With ad_group_id:
            {"device": "MOBILE", ...}, {"age_range": "AGE_RANGE_18_24", ...},
            {"gender": "FEMALE", ...}, {"parental_status": "PARENT", ...},
            {"income_range": "INCOME_RANGE_90_UP", ...}.
        customer_id: Google Ads customer ID (digits, dashes optional).
            Defaults to the configured account.
        ad_group_id: Numeric ad group ID (instead of campaign_id).
    """
    if bool(str(campaign_id or "").strip()) == bool(str(ad_group_id or "").strip()):
        return {"error": "Pass exactly one of campaign_id or ad_group_id."}
    customer = customer_id or current_config().ads.customer_id
    if ad_group_id:
        from trackproof.ads.ad_group_bids import draft_ad_group_bid_adjustments

        return draft_ad_group_bid_adjustments(current_config(), customer_id=customer, ad_group_id=ad_group_id,
                                              adjustments=adjustments)
    from trackproof.ads.bids import draft_bid_adjustments as _impl

    return _impl(current_config(), customer_id=customer, campaign_id=campaign_id, adjustments=adjustments)


@_tool(title="Labels", annotations=_READONLY, tags={"ads"})
@_safe
def get_labels(label_id: str = "", customer_id: str = "") -> dict:
    """The account's labels and how many campaigns, ad groups, ads and keywords each is on.

    Labels group things for filtering and reports; they do not change how
    anything serves. With label_id the result also lists the entities that
    carry that label.

    Queries the Google Ads API:
    https://developers.google.com/google-ads/api/docs/start

    Args:
        label_id: Numeric label ID to list what it is on. Empty lists every
            label with counts only.
        customer_id: Google Ads customer ID (digits, dashes optional).
            Defaults to the configured account.
    """
    from trackproof.ads.labels import get_labels as _impl

    return _impl(
        current_config(),
        customer_id=customer_id or current_config().ads.customer_id,
        label_id=label_id,
    )


@_tool(title="Draft a label", annotations=_DESTRUCTIVE, tags={"ads"})
@_safe
def draft_label(
    action: str = "create",
    name: str = "",
    description: str = "",
    color: str = "",
    label_id: str = "",
    customer_id: str = "",
) -> dict:
    """Draft creating, changing or removing a Google Ads label — returns a PREVIEW.

    A label is a name with a colour for grouping campaigns, ad groups, ads
    and keywords. Creating one with a name that exists returns that label.
    Removing a label takes it off everything it is on, cannot be undone and
    needs a double confirmation; the labelled entities are not touched. The
    preview returns a plan_id; nothing changes until confirm_and_apply
    applies it.

    Changes labels through the Google Ads API:
    https://developers.google.com/google-ads/api/docs/start

    Args:
        action: "create" (default), "update" or "remove".
        name: Label name, up to 80 characters. Required for create; for
            update the new name (empty keeps it).
        description: Optional description, up to 200 characters.
        color: Optional background colour as hex, e.g. "#1A73E8".
        label_id: Numeric label ID, for update and remove.
        customer_id: Google Ads customer ID (digits, dashes optional).
            Defaults to the configured account.
    """
    from trackproof.ads.labels import draft_label as _impl

    return _impl(
        current_config(),
        customer_id=customer_id or current_config().ads.customer_id,
        action=action,
        name=name,
        description=description,
        color=color,
        label_id=label_id,
    )


@_tool(title="Draft label assignment", annotations=_WRITE, tags={"ads"})
@_safe
def draft_label_assignment(
    label_id: str,
    campaign_ids: _StrListOpt = None,
    ad_group_ids: _StrListOpt = None,
    ad_ids: _StrListOpt = None,
    keyword_ids: _StrListOpt = None,
    remove: bool = False,
    customer_id: str = "",
) -> dict:
    """Draft putting a label on campaigns, ad groups, ads or keywords, or taking it off — returns a PREVIEW.

    Entities that already carry the label (or, when removing, do not) are
    left out and named. All links of one change apply together or not at
    all. Nothing serves differently. The preview returns a plan_id; nothing
    changes until confirm_and_apply applies it.

    Changes label links through the Google Ads API:
    https://developers.google.com/google-ads/api/docs/start

    Args:
        label_id: Numeric label ID (see get_labels).
        campaign_ids: Numeric campaign IDs.
        ad_group_ids: Numeric ad group IDs.
        ad_ids: Ads as "<ad group id>~<ad id>".
        keyword_ids: Keywords as "<ad group id>~<keyword id>", as
            get_keyword_bids returns them.
        remove: False (default) puts the label on; true takes it off.
        customer_id: Google Ads customer ID (digits, dashes optional).
            Defaults to the configured account.
    """
    from trackproof.ads.labels import draft_label_assignment as _impl

    return _impl(
        current_config(),
        customer_id=customer_id or current_config().ads.customer_id,
        label_id=label_id,
        campaign_ids=campaign_ids,
        ad_group_ids=ad_group_ids,
        ad_ids=ad_ids,
        keyword_ids=keyword_ids,
        remove=remove,
    )


@_tool(title="Draft a Performance Max campaign", annotations=_WRITE, tags={"ads"})
@_safe
def draft_pmax_campaign(
    campaign_name: str,
    daily_budget: float,
    geo_target_ids: _StrList,
    final_url: str = "",
    headlines: _StrListOpt = None,
    long_headlines: _StrListOpt = None,
    descriptions: _StrListOpt = None,
    business_name: str = "",
    marketing_image_asset_ids: _StrListOpt = None,
    square_image_asset_ids: _StrListOpt = None,
    logo_asset_ids: _StrListOpt = None,
    portrait_image_asset_ids: _StrListOpt = None,
    landscape_logo_asset_ids: _StrListOpt = None,
    youtube_video_ids: _StrListOpt = None,
    language_ids: _StrListOpt = None,
    bidding_strategy: str = "MAXIMIZE_CONVERSIONS",
    target_cpa: float = 0,
    target_roas: float = 0,
    asset_group_name: str = "",
    search_themes: _StrListOpt = None,
    merchant_id: str = "",
    feed_label: str = "",
    final_url_expansion: bool = False,
    text_customization: bool = False,
    start_date: str = "",
    end_date: str = "",
    customer_id: str = "",
) -> dict:
    """Draft a Performance Max campaign with one asset group — returns a PREVIEW.

    Creates budget, campaign (PAUSED), asset group and its assets in one
    request. Performance Max bids for conversions and serves on Search,
    Shopping, YouTube, Display, Discover, Gmail and Maps; it cannot be
    limited to some of them. Images come from the asset library by ID and
    are checked for their aspect ratio. Final URL expansion and text
    customization stay off unless asked for. With a linked Merchant Center
    account the campaign may run on the product feed alone, without assets
    of its own. The budget is checked against safety.max_daily_budget. The
    preview returns a plan_id; nothing changes until confirm_and_apply
    applies it.

    Creates the campaign through the Google Ads API:
    https://developers.google.com/google-ads/api/performance-max/getting-started

    Args:
        campaign_name: Campaign name.
        daily_budget: Daily budget in the account's currency. Performance
            Max cannot use a shared budget.
        geo_target_ids: Numeric geo target constant IDs of the locations to
            target (2276 Germany, 2840 United States).
        final_url: Landing page of the asset group, checked for
            reachability. Required unless the campaign runs on a feed alone.
        headlines: 3 to 15 headlines, up to 30 characters each.
        long_headlines: 1 to 5 long headlines, up to 90 characters each.
        descriptions: 2 to 5 descriptions, up to 90 characters each; one
            must have 60 characters or fewer.
        business_name: Business name shown with the ads, up to 25
            characters.
        marketing_image_asset_ids: 1 to 20 asset IDs of landscape images
            (1.91:1, at least 600x314) from the asset library.
        square_image_asset_ids: 1 to 20 asset IDs of square images (1:1, at
            least 300x300).
        logo_asset_ids: 1 to 5 asset IDs of square logos (1:1, at least
            128x128).
        portrait_image_asset_ids: Optional asset IDs of portrait images
            (4:5, at least 480x600).
        landscape_logo_asset_ids: Optional asset IDs of landscape logos
            (4:1, at least 512x128).
        youtube_video_ids: Optional YouTube video IDs, up to 5.
        language_ids: Numeric language constant IDs (1000 English, 1001
            German). Empty serves to every language.
        bidding_strategy: MAXIMIZE_CONVERSIONS (default) or
            MAXIMIZE_CONVERSION_VALUE. TARGET_CPA and TARGET_ROAS are taken
            as these with a target.
        target_cpa: Optional target cost per conversion in the account's
            currency, for Maximize conversions.
        target_roas: Optional target return on ad spend as a factor (3.5 =
            350%), for Maximize conversion value.
        asset_group_name: Name of the asset group. Empty uses the campaign
            name.
        search_themes: Optional search themes (what customers search for),
            up to 25, as a signal for the asset group.
        merchant_id: Numeric Merchant Center ID, linked to the Google Ads
            account, to advertise its product feed.
        feed_label: Optional feed label to limit the products; needs
            merchant_id.
        final_url_expansion: True lets Google send traffic to other pages
            of the site than final_url. Needs text_customization.
        text_customization: True lets Google write its own headlines and
            descriptions.
        start_date: Optional first day, YYYY-MM-DD.
        end_date: Optional last day, YYYY-MM-DD.
        customer_id: Google Ads customer ID (digits, dashes optional).
            Defaults to the configured account.
    """
    from trackproof.ads.pmax_create import draft_pmax_campaign as _impl

    return _impl(
        current_config(),
        customer_id=customer_id or current_config().ads.customer_id,
        campaign_name=campaign_name,
        daily_budget=daily_budget,
        bidding_strategy=bidding_strategy,
        target_cpa=target_cpa,
        target_roas=target_roas,
        geo_target_ids=geo_target_ids,
        language_ids=language_ids,
        final_url=final_url,
        asset_group_name=asset_group_name,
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
        merchant_id=merchant_id,
        feed_label=feed_label,
        final_url_expansion=final_url_expansion,
        text_customization=text_customization,
        start_date=start_date,
        end_date=end_date,
    )


@_tool(title="Shared budgets", annotations=_READONLY, tags={"ads"})
@_safe
def get_shared_budgets(customer_id: str = "") -> dict:
    """The account's shared budgets with their daily amount and the campaigns on each.

    A shared budget's amount is what all its campaigns spend together per
    day. A campaign that is not listed under one has a budget of its own.

    Queries the Google Ads API:
    https://developers.google.com/google-ads/api/docs/start

    Args:
        customer_id: Google Ads customer ID (digits, dashes optional).
            Defaults to the configured account.
    """
    from trackproof.ads.shared import get_shared_budgets as _impl

    return _impl(current_config(), customer_id=customer_id or current_config().ads.customer_id)


@_tool(title="Draft a shared budget", annotations=_DESTRUCTIVE, tags={"ads"})
@_safe
def draft_shared_budget(
    action: str = "create",
    name: str = "",
    daily_budget: float = 0,
    budget_id: str = "",
    campaign_ids: _StrListOpt = None,
    customer_id: str = "",
) -> dict:
    """Draft creating, changing or removing a shared budget — returns a PREVIEW.

    A shared budget is one daily amount for several campaigns together.
    Creating one can move campaigns onto it in the same change; they leave
    their own budgets. The amount is checked against safety.max_daily_budget.
    Moving running campaigns, changing the amount of a budget in use and
    removing a budget need a double confirmation; a budget that campaigns
    still use cannot be removed. The preview returns a plan_id; nothing
    changes until confirm_and_apply applies it.

    Changes budgets through the Google Ads API:
    https://developers.google.com/google-ads/api/docs/start

    Args:
        action: "create" (default), "update" or "remove".
        name: Budget name. Required for create; for update the new name
            (empty keeps it).
        daily_budget: Daily amount in the account's currency for all
            campaigns on the budget together. Required for create; for
            update 0 keeps the amount.
        budget_id: Numeric budget ID, for update and remove (see
            get_shared_budgets).
        campaign_ids: For create only: numeric IDs of campaigns to move
            onto the new budget.
        customer_id: Google Ads customer ID (digits, dashes optional).
            Defaults to the configured account.
    """
    from trackproof.ads.shared import draft_shared_budget as _impl

    return _impl(
        current_config(),
        customer_id=customer_id or current_config().ads.customer_id,
        action=action,
        name=name,
        daily_budget=daily_budget,
        budget_id=budget_id,
        campaign_ids=campaign_ids,
    )


@_tool(title="Draft shared budget assignment", annotations=_WRITE, tags={"ads"})
@_safe
def draft_shared_budget_assignment(
    budget_id: str,
    campaign_ids: _StrList,
    remove: bool = False,
    own_daily_budget: float = 0,
    customer_id: str = "",
) -> dict:
    """Draft moving campaigns onto a shared budget, or back to budgets of their own — returns a PREVIEW.

    Joining: the campaigns leave their current budgets and spend from the
    shared amount together. Leaving (remove=true): each campaign gets a new
    budget of its own with own_daily_budget, created in the same change.
    Either way a running campaign's spending changes, so the preview asks
    for a double confirmation. The apply refuses if a campaign's budget
    changed after the preview. The preview returns a plan_id; nothing
    changes until confirm_and_apply applies it.

    Changes campaign budgets through the Google Ads API:
    https://developers.google.com/google-ads/api/docs/start

    Args:
        budget_id: Numeric ID of the shared budget (see get_shared_budgets).
        campaign_ids: Numeric IDs of the campaigns to move.
        remove: False (default) moves them onto the shared budget; true
            takes them off it.
        own_daily_budget: With remove=true: the daily amount each leaving
            campaign gets as its own budget, in the account's currency.
        customer_id: Google Ads customer ID (digits, dashes optional).
            Defaults to the configured account.
    """
    from trackproof.ads.shared import draft_shared_budget_assignment as _impl

    return _impl(
        current_config(),
        customer_id=customer_id or current_config().ads.customer_id,
        budget_id=budget_id,
        campaign_ids=campaign_ids,
        remove=remove,
        own_daily_budget=own_daily_budget,
    )


@_tool(title="Portfolio bid strategies", annotations=_READONLY, tags={"ads"})
@_safe
def get_bid_strategies(customer_id: str = "") -> dict:
    """The account's portfolio bid strategies with type, targets and the campaigns on each.

    A portfolio strategy bids for all its campaigns toward one target. A
    campaign that is not listed under one bids with a strategy of its own.

    Queries the Google Ads API:
    https://developers.google.com/google-ads/api/docs/start

    Args:
        customer_id: Google Ads customer ID (digits, dashes optional).
            Defaults to the configured account.
    """
    from trackproof.ads.shared import get_bid_strategies as _impl

    return _impl(current_config(), customer_id=customer_id or current_config().ads.customer_id)


@_tool(title="Draft a portfolio bid strategy", annotations=_DESTRUCTIVE, tags={"ads"})
@_safe
def draft_bid_strategy(
    action: str = "create",
    name: str = "",
    strategy_type: str = "",
    target_cpa: float = 0,
    target_roas: float = 0,
    max_cpc: float = 0,
    strategy_id: str = "",
    campaign_ids: _StrListOpt = None,
    customer_id: str = "",
) -> dict:
    """Draft creating, changing or removing a portfolio bid strategy — returns a PREVIEW.

    A portfolio strategy is one bid strategy for several campaigns:
    Maximize conversions (optionally with a target CPA), Maximize conversion
    value (optionally with a target ROAS) or Maximize clicks (optionally
    with a maximum CPC). Creating one can move campaigns onto it in the same
    change, which starts Google's learning phase for them. A new target on a
    strategy applies to all its campaigns at once. A strategy that campaigns
    still use cannot be removed. The preview returns a plan_id; nothing
    changes until confirm_and_apply applies it.

    Changes bidding strategies through the Google Ads API:
    https://developers.google.com/google-ads/api/docs/start

    Args:
        action: "create" (default), "update" or "remove".
        name: Strategy name. Required for create; for update the new name
            (empty keeps it).
        strategy_type: For create: MAXIMIZE_CONVERSIONS,
            MAXIMIZE_CONVERSION_VALUE or TARGET_SPEND (Maximize clicks).
            TARGET_CPA and TARGET_ROAS are taken as the first two with a
            target. A strategy's type cannot change later.
        target_cpa: Target cost per conversion in the account's currency,
            for Maximize conversions. 0 means none (create) or unchanged
            (update).
        target_roas: Target return on ad spend as a factor (3.5 = 350%), for
            Maximize conversion value. 0 means none or unchanged.
        max_cpc: Maximum CPC limit in the account's currency, for Maximize
            clicks. 0 means none or unchanged.
        strategy_id: Numeric strategy ID, for update and remove (see
            get_bid_strategies).
        campaign_ids: For create only: numeric IDs of campaigns to move
            onto the new strategy.
        customer_id: Google Ads customer ID (digits, dashes optional).
            Defaults to the configured account.
    """
    from trackproof.ads.shared import draft_bid_strategy as _impl

    return _impl(
        current_config(),
        customer_id=customer_id or current_config().ads.customer_id,
        action=action,
        name=name,
        strategy_type=strategy_type,
        target_cpa=target_cpa,
        target_roas=target_roas,
        max_cpc=max_cpc,
        strategy_id=strategy_id,
        campaign_ids=campaign_ids,
    )


@_tool(title="Draft bid strategy assignment", annotations=_WRITE, tags={"ads"})
@_safe
def draft_bid_strategy_assignment(strategy_id: str, campaign_ids: _StrList, customer_id: str = "") -> dict:
    """Draft moving campaigns onto a portfolio bid strategy — returns a PREVIEW.

    The campaigns give up their current bidding and Google bids for them
    toward the portfolio's target, after a learning phase. A campaign with
    campaign-level broad match is refused for a strategy that is not Smart
    Bidding. Taking a campaign out of a portfolio is done by giving it a
    strategy of its own with draft_update_campaign. The apply refuses if a
    campaign's bidding changed after the preview. The preview returns a
    plan_id; nothing changes until confirm_and_apply applies it.

    Changes campaign bidding through the Google Ads API:
    https://developers.google.com/google-ads/api/docs/start

    Args:
        strategy_id: Numeric ID of the portfolio strategy (see
            get_bid_strategies).
        campaign_ids: Numeric IDs of the campaigns to move onto it.
        customer_id: Google Ads customer ID (digits, dashes optional).
            Defaults to the configured account.
    """
    from trackproof.ads.shared import draft_bid_strategy_assignment as _impl

    return _impl(
        current_config(),
        customer_id=customer_id or current_config().ads.customer_id,
        strategy_id=strategy_id,
        campaign_ids=campaign_ids,
    )


def register(register_tool, safe):
    return _pending.register(register_tool, safe)

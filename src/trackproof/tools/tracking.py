"""Tracking Tools — extracted from server.py."""

def current_config():
    from trackproof import server

    return server.current_config()


from trackproof.tools.common import (
    _READONLY,
    _WRITE,
    _DESTRUCTIVE,
    _StrList,
    _StrListOpt,
    _StrOrDictListOpt,
    PendingTools,
)

_pending = PendingTools()
_tool = _pending.tool
_safe = _pending.safe

@_tool(title="Draft an Analytics key event", annotations=_WRITE, tags={"ga4"})
@_safe
def draft_key_event(
    event_name: str,
    counting_method: str = "ONCE_PER_EVENT",
    property_id: str = "",
    default_value: float | None = None,
    currency_code: str = "",
) -> dict:
    """Draft marking a GA4 event as a key event (conversion), or changing an existing one — returns a PREVIEW.

    The fix for "the event fires but isn't tracked as a conversion":
    attribution_check / validate_tracking diagnose it, this closes the loop.
    When the event already is a key event, the plan changes its counting
    method or default value instead and the preview shows before and after;
    nothing to change returns NO_CHANGE. Applies to future data only.
    Returns a preview with a plan_id and warnings; nothing changes until
    confirm_and_apply applies it.

    Args:
        event_name: Name of the GA4 event to mark as a key event, exactly as it
            fires (e.g. "sign_up", "purchase"). Required.
        counting_method: ONCE_PER_EVENT (counts every occurrence, e.g.
            purchases) or ONCE_PER_SESSION (counts once per session, e.g.
            sign-ups). Defaults to ONCE_PER_EVENT.
        property_id: Numeric GA4 property ID, with or without the "properties/"
            prefix. If empty, uses the default from config.
        default_value: Value GA4 gives each key event when the event sends
            no value parameter, e.g. 20 for a lead. Needs currency_code.
        currency_code: Three-letter currency of default_value, e.g. "EUR".
    """
    from trackproof.ga4.write import draft_key_event as _impl

    return _impl(
        current_config(),
        property_id=property_id or current_config().ga4.property_id,
        event_name=event_name,
        counting_method=counting_method,
        default_value=default_value,
        currency_code=currency_code,
    )


@_tool(title="Draft removing an Analytics key event", annotations=_DESTRUCTIVE, tags={"ga4"})
@_safe
def draft_delete_key_event(
    event_name: str,
    property_id: str = "",
) -> dict:
    """Draft removing a GA4 key event so the event no longer counts as a conversion, returning a PREVIEW.

    The event itself keeps firing and stays in event reports; only its
    key-event status goes, for future data (key events already recorded are
    not reclassified). The draft resolves the event name against the
    property's key events (keyEvents.list), so the preview names the exact
    key event, its counting method and create time; an unknown name returns
    the existing key events, and one GA4 marks as not deletable is refused.
    Returns a preview with a plan_id and warnings; nothing changes until
    confirm_and_apply applies it (GA4 Admin API keyEvents.delete).

    Args:
        event_name: Event name of the key event to remove, exactly as listed
            by list_key_events (e.g. "sign_up"). Required.
        property_id: Numeric GA4 property ID, with or without the "properties/"
            prefix. If empty, uses the default from config.
    """
    from trackproof.ga4.write import draft_delete_key_event as _impl

    return _impl(
        current_config(),
        property_id=property_id or current_config().ga4.property_id,
        event_name=event_name,
    )


@_tool(title="Draft an Analytics annotation", annotations=_DESTRUCTIVE, tags={"ga4"})
@_safe
def draft_ga4_annotation(
    action: str = "create",
    title: str = "",
    date: str = "",
    end_date: str = "",
    description: str | None = None,
    color: str = "",
    annotation: str = "",
    property_id: str = "",
) -> dict:
    """Draft creating, changing or deleting a GA4 annotation (a note on a date or date range in GA4's charts), returning a PREVIEW.

    Use it to mark what explains a change in the data: a site relaunch, a
    price change, a campaign start, a tracking fix. Create needs title and
    date; update and delete need the annotation's ID from
    list_ga4_annotations, and an update changes only the fields passed (the
    preview shows before and after). Annotations Google created itself
    cannot be changed. Nothing changes until confirm_and_apply applies it;
    the dry run re-reads the annotation and refuses if it was changed in
    GA4 after the preview. GA4 Admin API v1alpha (reportingDataAnnotations).

    Args:
        action: "create" (default), "update" or "delete".
        title: Up to 60 characters. Required for create.
        date: The day as YYYY-MM-DD, or the first day of a range together
            with end_date. Required for create.
        end_date: Last day of a range (YYYY-MM-DD); leave empty for one day.
        description: Up to 150 characters. On update, "" clears it.
        color: BLUE (default on create), GREEN, RED, PURPLE, BROWN or CYAN.
        annotation: ID or resource name of the annotation to update or
            delete (list_ga4_annotations).
        property_id: Numeric GA4 property ID, with or without the
            "properties/" prefix. If empty, uses the default from config.
    """
    from trackproof.ga4.annotations import draft_ga4_annotation as _impl

    return _impl(
        current_config(),
        property_id=property_id or current_config().ga4.property_id,
        action=action,
        annotation=annotation,
        title=title,
        date_=date,
        end_date=end_date,
        description=description,
        color=color,
    )


@_tool(title="Draft an Analytics audience", annotations=_DESTRUCTIVE, tags={"ga4"})
@_safe
def draft_ga4_audience(
    action: str = "create",
    display_name: str = "",
    include_events: _StrList = [],  # noqa: B006
    exclude_events: _StrList = [],  # noqa: B006
    membership_duration_days: int = 30,
    exclude_permanently: bool = False,
    description: str | None = None,
    audience: str = "",
    property_id: str = "",
    include_pages: _StrList = [],  # noqa: B006
    exclude_pages: _StrList = [],  # noqa: B006
    sequence: _StrOrDictListOpt = None,
) -> dict:
    """Draft creating, renaming or archiving a GA4 audience — returns a PREVIEW.

    An audience is the users who sent certain events, viewed certain
    pages, or did a sequence of both in order. A linked Google Ads
    account receives it as a remarketing list within one to two days, to
    attach to campaigns with draft_audience_attachment: this is how to
    build a list of site visitors, of buyers, of visitors who did not
    buy, or of people who saw the pricing page without signing up. GA4
    fixes the conditions and the membership duration at creation;
    afterwards only the name and description can change, and archiving is
    permanent (it needs a double confirmation). The draft refuses a taken
    name and a full property, and the preview warns when the property's
    audiences would not reach Google Ads (see list_ga4_audiences). Nothing
    changes until confirm_and_apply applies the plan_id.

    Args:
        action: "create" (default), "update" (name and description only) or
            "archive".
        display_name: Name of the audience; required for create, the new
            name for update.
        include_events: Create only. Users who sent ANY of these events
            join, e.g. ["session_start"] for every visitor, ["purchase"]
            for buyers, ["sign_up", "generate_lead"] for leads. Together
            with include_pages it is still "any of".
        exclude_events: Create only. Users who sent any of these are kept
            out, e.g. include ["session_start"] and exclude ["purchase"]
            for visitors who did not buy.
        include_pages: Create only. Users who viewed a page whose full
            URL contains ANY of these texts join, e.g. ["/pricing"]
            (also matches /pricing/enterprise and /en/pricing). Not case
            sensitive.
        exclude_pages: Create only. Users who viewed such a page are kept
            out, e.g. ["/thank-you"].
        sequence: Create only, instead of include_events / include_pages.
            2 to 10 steps the user must do in this order. Each is an event
            name ("begin_checkout") or an object: {"event": "..."} or
            {"page": "/pricing"}, optionally with "directly_followed": true
            (no other event in between) and "within_minutes": 30 (after
            the step before). Exclusions can be added as usual.
        membership_duration_days: Create only. Days a user stays after
            last meeting the conditions, 1 to 540 (default 30).
        exclude_permanently: Create only. True keeps users out for good
            once they sent an excluded event; False (default) only while
            they keep meeting the exclusion within the membership window.
        description: Optional for create (one is written from the events);
            the new description for update.
        audience: For update and archive: the audience's display name or
            resource name from list_ga4_audiences.
        property_id: GA4 property as "properties/123456789" or the bare
            numeric ID. If empty, uses the default from config.
    """
    from trackproof.ga4.audiences import draft_ga4_audience as _impl

    return _impl(
        current_config(),
        property_id=property_id or current_config().ga4.property_id,
        action=action,
        display_name=display_name,
        description=description,
        include_events=include_events,
        exclude_events=exclude_events,
        membership_duration_days=membership_duration_days,
        exclude_permanently=exclude_permanently,
        audience=audience,
        include_pages=include_pages,
        exclude_pages=exclude_pages,
        sequence=sequence,
    )


@_tool(title="Draft an Analytics custom dimension", annotations=_DESTRUCTIVE, tags={"ga4"})
@_safe
def draft_ga4_custom_dimension(
    action: str = "create",
    parameter_name: str = "",
    scope: str = "EVENT",
    display_name: str = "",
    description: str | None = None,
    disallow_ads_personalization: bool | None = None,
    custom_dimension: str = "",
    property_id: str = "",
) -> dict:
    """Draft registering, changing or archiving a GA4 custom dimension, returning a PREVIEW.

    Registering makes an event parameter (EVENT scope), a user property
    (USER) or an ecommerce item parameter (ITEM) reportable as a dimension.
    Before anything reaches Google the draft refuses a parameter that is
    already registered, a taken display name and a full property (see
    list_ga4_custom_definitions), and the preview warns that GA4 fills the
    dimension only from now on and that parameter_name and scope cannot
    change later. Update changes display_name, description or (USER scope)
    disallow_ads_personalization; archive removes it from reports and frees
    the slot, cannot be undone and needs a double confirmation. Nothing
    changes until confirm_and_apply applies it. GA4 Admin API
    (customDimensions).

    Args:
        action: "create" (default), "update" or "archive".
        parameter_name: The event parameter or user property name exactly as
            sent, e.g. "plan_type". Required for create; identifies the
            dimension for update and archive.
        scope: EVENT (default), USER or ITEM.
        display_name: Name shown in GA4; defaults to parameter_name on create.
        description: Up to 150 characters. On update, "" clears it.
        disallow_ads_personalization: USER scope only: keep this dimension out
            of ads personalization.
        custom_dimension: Resource name, instead of parameter_name, for update
            or archive.
        property_id: Numeric GA4 property ID, with or without the
            "properties/" prefix. If empty, uses the default from config.
    """
    from trackproof.ga4.definitions import draft_ga4_custom_dimension as _impl

    return _impl(
        current_config(),
        property_id=property_id or current_config().ga4.property_id,
        action=action,
        parameter_name=parameter_name,
        scope=scope,
        display_name=display_name,
        description=description,
        disallow_ads_personalization=disallow_ads_personalization,
        custom_dimension=custom_dimension,
    )


@_tool(title="Draft an Analytics custom metric", annotations=_DESTRUCTIVE, tags={"ga4"})
@_safe
def draft_ga4_custom_metric(
    action: str = "create",
    parameter_name: str = "",
    display_name: str = "",
    description: str | None = None,
    measurement_unit: str = "",
    restricted_metric_type: _StrListOpt = None,
    custom_metric: str = "",
    property_id: str = "",
) -> dict:
    """Draft registering, changing or archiving a GA4 custom metric, returning a PREVIEW.

    Registering makes a numeric event parameter reportable as a metric. The
    draft refuses a parameter that is already registered, a taken display
    name and a full property (see list_ga4_custom_definitions), and the
    preview warns that GA4 fills the metric only from now on. Update changes
    display_name, description, measurement_unit or restricted_metric_type;
    archive removes it from reports, cannot be undone and needs a double
    confirmation. Nothing changes until confirm_and_apply applies it. GA4
    Admin API (customMetrics).

    Args:
        action: "create" (default), "update" or "archive".
        parameter_name: The numeric event parameter exactly as sent, e.g.
            "discount_amount". Required for create; identifies the metric for
            update and archive.
        display_name: Name shown in GA4; defaults to parameter_name on create.
        description: Up to 150 characters. On update, "" clears it.
        measurement_unit: STANDARD (default on create), CURRENCY, FEET,
            METERS, KILOMETERS, MILES, MILLISECONDS, SECONDS, MINUTES or HOURS.
        restricted_metric_type: For CURRENCY metrics, required: ["COST_DATA"]
            or ["REVENUE_DATA"] (or both).
        custom_metric: Resource name, instead of parameter_name, for update or
            archive.
        property_id: Numeric GA4 property ID, with or without the
            "properties/" prefix. If empty, uses the default from config.
    """
    from trackproof.ga4.definitions import draft_ga4_custom_metric as _impl

    return _impl(
        current_config(),
        property_id=property_id or current_config().ga4.property_id,
        action=action,
        parameter_name=parameter_name,
        display_name=display_name,
        description=description,
        measurement_unit=measurement_unit,
        restricted_metric_type=restricted_metric_type,
        custom_metric=custom_metric,
    )


@_tool(title="Draft an Analytics data retention change", annotations=_DESTRUCTIVE, tags={"ga4"})
@_safe
def draft_ga4_data_retention(
    event_data_retention: str = "",
    user_data_retention: str = "",
    reset_user_data_on_new_activity: bool | None = None,
    property_id: str = "",
) -> dict:
    """Draft a change to how long GA4 keeps event- and user-level data, returning a PREVIEW.

    GA4 defaults to 2 months, which cuts explorations, funnels and other
    user-level reports short; standard properties allow 14 months, GA4 360
    up to 50. Standard reports are aggregated and not affected. Lengthening
    applies from now on (data already deleted does not come back);
    shortening deletes older data for good and needs a double confirmation.
    The preview shows before and after and reminds the user that a privacy
    policy naming a retention period must match. NO_CHANGE when the settings
    already match. Nothing changes until confirm_and_apply applies it; the
    dry run re-reads the settings and refuses if they changed in GA4 after
    the preview.

    Args:
        event_data_retention: Months to keep event-level data: 2, 14, 26, 38
            or 50 (or TWO_MONTHS, FOURTEEN_MONTHS, ...). Empty leaves it.
        user_data_retention: Months to keep user-level data, same values.
            Empty leaves it.
        reset_user_data_on_new_activity: True restarts a user's retention
            period with each new event from that user. Empty leaves it.
        property_id: Numeric GA4 property ID, with or without the
            "properties/" prefix. If empty, uses the default from config.
    """
    from trackproof.ga4.retention import draft_ga4_data_retention as _impl

    return _impl(
        current_config(),
        property_id=property_id or current_config().ga4.property_id,
        event_data_retention=event_data_retention,
        user_data_retention=user_data_retention,
        reset_user_data_on_new_activity=reset_user_data_on_new_activity,
    )


@_tool(title="Draft a conversion action", annotations=_WRITE, tags={"ads"})
@_safe
def draft_create_conversion_action(
    name: str,
    type_: str,
    category: str = "DEFAULT",
    default_value: float = 0,
    currency_code: str = "USD",
    always_use_default_value: bool = False,
    counting_type: str = "ONE_PER_CLICK",
    phone_call_duration_seconds: int = 0,
    primary_for_goal: bool = True,
    include_in_conversions_metric: bool = True,
    click_through_window_days: int = 0,
    view_through_window_days: int = 0,
    attribution_model: str = "",
    customer_id: str = "",
) -> dict:
    """Draft a new Google Ads ConversionAction — returns a PREVIEW.

    Returns a preview with a plan_id (plus warnings where relevant); nothing
    changes until confirm_and_apply applies it. SMART_CAMPAIGN_* and
    GOOGLE_HOSTED types are auto-managed by Google and rejected with
    MUTATE_NOT_ALLOWED.

    Args:
        name: Conversion action name as it appears in Google Ads. Required.
        type_: ConversionActionType enum value, e.g. AD_CALL, WEBSITE_CALL,
            WEBPAGE, WEBPAGE_CODELESS, GOOGLE_ANALYTICS_4_CUSTOM,
            GOOGLE_ANALYTICS_4_PURCHASE, UPLOAD_CALLS, UPLOAD_CLICKS.
        category: ConversionActionCategory enum value, e.g. PHONE_CALL_LEAD,
            SUBMIT_LEAD_FORM, PURCHASE, ... (default DEFAULT).
        default_value: Value attributed to each conversion, in currency_code
            units (not micros). Must be >= 0. A positive default_value with
            always_use_default_value=False is a legal "fallback" config: the
            preview warns but does NOT flip the flag.
        currency_code: 3-letter ISO 4217 currency code for default_value
            (default USD).
        always_use_default_value: True ignores transaction values from the
            tag/import and always uses default_value; False uses default_value
            only as a fallback when no value is supplied.
        counting_type: ONE_PER_CLICK (default; one conversion per click, typical
            for lead gen) or MANY_PER_CLICK (every conversion counts, typical
            for ecommerce).
        phone_call_duration_seconds: Minimum call length in seconds for a call
            to count; only meaningful for call conversions (PHONE_CALL_LEAD
            category). 0 leaves Google's default.
        primary_for_goal: True (default) makes it a Primary action that Smart
            Bidding optimizes toward; False makes it Secondary (recorded only).
        include_in_conversions_metric: IMMUTABLE — Google derives it from
            primary_for_goal and the category's goal, so this value is not sent.
        click_through_window_days: Click-through attribution window in days,
            1-90. 0 leaves Google's default.
        view_through_window_days: View-through attribution window in days,
            1-30. 0 leaves Google's default.
        attribution_model: AttributionModel enum value, e.g.
            GOOGLE_SEARCH_ATTRIBUTION_DATA_DRIVEN. Empty leaves Google's default.
        customer_id: Google Ads customer ID (digits, dashes allowed). Defaults
            to the configured account.
    """
    from trackproof.ads.conversion_actions import (
        draft_create_conversion_action as _impl,
    )

    return _impl(
        current_config(),
        customer_id=customer_id or current_config().ads.customer_id,
        name=name,
        type_=type_,
        category=category,
        default_value=default_value,
        currency_code=currency_code,
        always_use_default_value=always_use_default_value,
        counting_type=counting_type,
        phone_call_duration_seconds=phone_call_duration_seconds,
        primary_for_goal=primary_for_goal,
        include_in_conversions_metric=include_in_conversions_metric,
        click_through_window_days=click_through_window_days,
        view_through_window_days=view_through_window_days,
        attribution_model=attribution_model,
    )


@_tool(title="Draft conversion action changes", annotations=_WRITE, tags={"ads"})
@_safe
def draft_update_conversion_action(
    conversion_action_id: str,
    name: str = "",
    primary_for_goal: bool | None = None,
    default_value: float = 0,
    currency_code: str = "",
    always_use_default_value: bool | None = None,
    counting_type: str = "",
    phone_call_duration_seconds: int = 0,
    include_in_conversions_metric: bool | None = None,
    click_through_window_days: int = 0,
    view_through_window_days: int = 0,
    attribution_model: str = "",
    customer_id: str = "",
    category: str = "",
) -> dict:
    """Draft a partial UPDATE of an existing ConversionAction — returns PREVIEW.

    Only parameters passed non-empty/non-default are sent to the API.
    Covers renaming, demoting a Primary to Secondary, changing value,
    adjusting the call-duration threshold, changing attribution, or moving
    the action to another goal with category.
    SMART_CAMPAIGN_* and GOOGLE_HOSTED types reject mutations with
    MUTATE_NOT_ALLOWED at apply time. Returns a preview with a plan_id (plus
    warnings where relevant); nothing changes until confirm_and_apply applies
    it.

    Args:
        conversion_action_id: Numeric ConversionAction ID. It comes from:
            SELECT conversion_action.id, conversion_action.name FROM
            conversion_action.
        name: New name. Empty keeps the current name.
        primary_for_goal: True makes it Primary (Smart Bidding optimizes toward
            it); False demotes it to Secondary. Omit to leave unchanged.
        default_value: New default value in the action's currency (not micros),
            >= 0. 0 leaves it unchanged.
        currency_code: New 3-letter ISO 4217 currency code. Empty leaves it
            unchanged.
        always_use_default_value: True always uses default_value; False uses
            it only as a fallback when the tag/import supplies no value (the
            preview warns when combined with a positive default_value). Omit to
            leave unchanged.
        counting_type: ONE_PER_CLICK or MANY_PER_CLICK. Empty leaves it
            unchanged.
        phone_call_duration_seconds: Minimum call length in seconds for a call
            to count. 0 leaves it unchanged.
        include_in_conversions_metric: Refused when passed: Google answers
            IMMUTABLE_FIELD at apply, and a dry run does not catch it. It derives
            the value from primary_for_goal and whether the goal of the action's
            category is biddable; use those instead.
        click_through_window_days: Click-through attribution window in days,
            1-90. 0 leaves it unchanged.
        view_through_window_days: View-through attribution window in days,
            1-30. 0 leaves it unchanged.
        attribution_model: AttributionModel enum value, e.g.
            GOOGLE_SEARCH_ATTRIBUTION_DATA_DRIVEN. Empty leaves it unchanged.
        customer_id: Google Ads customer ID (digits, dashes allowed). Defaults
            to the configured account.
        category: ConversionActionCategory to move the action to, e.g.
            PHONE_CALL_LEAD; that decides which goal it belongs to. The preview
            pins the current one (current_category); if the category is changed
            in Google Ads before the apply, nothing is sent. Empty leaves it
            unchanged.
    """
    from trackproof.ads.conversion_actions import (
        draft_update_conversion_action as _impl,
    )

    return _impl(
        current_config(),
        customer_id=customer_id or current_config().ads.customer_id,
        conversion_action_id=conversion_action_id,
        name=name,
        primary_for_goal=primary_for_goal,
        default_value=default_value,
        currency_code=currency_code,
        always_use_default_value=always_use_default_value,
        counting_type=counting_type,
        phone_call_duration_seconds=phone_call_duration_seconds,
        include_in_conversions_metric=include_in_conversions_metric,
        click_through_window_days=click_through_window_days,
        view_through_window_days=view_through_window_days,
        attribution_model=attribution_model,
        category=category,
    )


@_tool(title="Draft removing a conversion action", annotations=_WRITE, tags={"ads"})
@_safe
def draft_remove_conversion_action(
    conversion_action_id: str,
    customer_id: str = "",
) -> dict:
    """Draft a REMOVAL of a ConversionAction — returns a PREVIEW.

    Removal stops counting and drops the action from goal lists; historical
    data is preserved. TrackProof cannot undo it: a removed action can only be
    re-enabled by hand in the Google Ads interface. SMART_CAMPAIGN_* and
    GOOGLE_HOSTED types reject removal with MUTATE_NOT_ALLOWED. Returns a
    preview with a plan_id; nothing changes until confirm_and_apply applies it.

    Args:
        conversion_action_id: Numeric ConversionAction ID, e.g. from SELECT
            conversion_action.id, conversion_action.name FROM conversion_action.
        customer_id: Google Ads customer ID (digits, dashes allowed). Defaults
            to the configured account.
    """
    from trackproof.ads.conversion_actions import (
        draft_remove_conversion_action as _impl,
    )

    return _impl(
        current_config(),
        customer_id=customer_id or current_config().ads.customer_id,
        conversion_action_id=conversion_action_id,
    )


@_tool(title="Draft call conversion upload", annotations=_DESTRUCTIVE, tags={"ads"})
@_safe
def draft_upload_call_conversions(
    csv_path: str = "",
    upload_id: str = "",
    default_region: str = "",
    consent: dict | None = None,
    customer_id: str = "",
) -> dict:
    """Draft an offline CALL-conversion upload from a CSV — returns a PREVIEW.

    Uploads call conversions via ConversionUploadService.UploadCallConversions,
    matching the call against the ad click by the caller's phone number.
    The CSV must have columns: Caller's Phone Number,
    Call Start Time, Conversion Name, Conversion Time, Conversion Value,
    Conversion Currency. The Conversion Name must match an existing
    UPLOAD_CALLS-type conversion action — verified against the account while
    drafting, so a typo fails here rather than after the upload. Optional
    `Ad User Data` and `Ad Personalization` columns carry consent per row.

    The CSV comes from csv_path (a file on the machine running TrackProof) or
    from upload_id (a file uploaded with upload_conversion_csv). An uploaded
    file is deleted once the draft has read it.

    PII: the caller phone number is required RAW by Google (it cannot be
    hashed), so it lives in the plan's apply-only payload — the preview shows
    redacted ids and counts, the audit log and `plan.changes` show neither.
    Apply uploads exactly what you previewed (no CSV re-read).

    Phone numbers are normalized with libphonenumber semantics: a number
    carries no country code needs ``default_region``, an extension is dropped,
    and the German trunk marker in "+49 (0)89 …" is handled. Rows whose number
    stays unusable are skipped and reported in `skipped_rows` instead of being
    uploaded to no effect.

    Rows that repeat inside one file are named in `dedup_warnings`. A call
    upload has no dedup key at Google, so each of them still goes out as its
    own conversion — the warning is the only place that says so.

    Returns a preview with a plan_id, the row counts, the consent the rows
    actually carry (`consent_summary`) and the skipped rows; nothing is
    uploaded until that preview is confirmed.

    Args:
        csv_path: Path of the CSV file holding the upload rows, read on the
            machine that runs TrackProof.
        upload_id: Id of a CSV uploaded with upload_conversion_csv (up_...),
            instead of csv_path.
        default_region: ISO 3166-1 alpha-2 country assumed for phone numbers
            that carry no country code, e.g. "DE" for "0151 12345678". Empty
            leaves such numbers unusable and the row is skipped.
        consent: Consent signals for GDPR/EEA, as an object with "ad_user_data"
            and/or "ad_personalization", each "GRANTED", "DENIED" or
            "UNSPECIFIED". None sends UNSPECIFIED. A row whose own "Ad User
            Data" / "Ad Personalization" columns are filled in overrides this
            for that row; empty cells fall back to it.
        customer_id: Google Ads customer ID (digits, e.g. "1234567890"). Empty
            uses the configured default account.
    """
    from trackproof.ads.conversion_actions import (
        draft_upload_call_conversions as _impl,
    )

    return _impl(
        current_config(),
        customer_id=customer_id or current_config().ads.customer_id,
        csv_path=csv_path,
        upload_id=upload_id,
        default_region=default_region,
        consent=consent,
    )


@_tool(title="Draft enhanced conversions upload", annotations=_DESTRUCTIVE, tags={"ads"})
@_safe
def draft_upload_enhanced_conversions_for_leads(
    csv_path: str = "",
    upload_id: str = "",
    default_region: str = "",
    consent: dict | None = None,
    customer_id: str = "",
) -> dict:
    """Draft an Enhanced Conversions for LEADS upload from a CSV — PREVIEW.

    Uploads lead conversions via
    ConversionUploadService.UploadClickConversions with user_identifiers,
    matching hashed customer PII back to the Google users who clicked the ads.
    The CSV holds RAW PII in columns: Email, Phone
    Number, First Name, Last Name (plus Conversion Name, Conversion Time,
    Conversion Value, Conversion Currency; optional Order ID dedup key, and
    optional `Ad User Data` / `Ad Personalization` consent columns).

    PII is normalized and SHA-256-hashed AT PREVIEW TIME — only the hashes are
    stored in the plan. Raw email/phone/name never land in the plan or the
    audit log. A cell that already is a SHA-256 hex digest (a CRM export that
    hashes before writing) is used as it is. The target conversion action must
    be UPLOAD_CLICKS-type.

    An Order ID column makes re-uploads dedup instead of double-counting.

    Rows that repeat inside one file are named in `dedup_warnings`. Rows
    sharing an Order ID count once at Google; two rows with different Order
    IDs are two real orders and are not reported.

    The CSV comes from csv_path (a file on the machine running TrackProof) or
    from upload_id (a file uploaded with upload_conversion_csv). An uploaded
    file is deleted once the draft has read it.

    Returns a preview with a plan_id, the row counts, the consent the rows
    actually carry (`consent_summary`) and the skipped rows; nothing is
    uploaded until that preview is confirmed.

    Args:
        csv_path: Path of the CSV file holding the upload rows, read on the
            machine that runs TrackProof.
        upload_id: Id of a CSV uploaded with upload_conversion_csv (up_...),
            instead of csv_path.
        default_region: ISO 3166-1 alpha-2 country assumed for phone numbers
            that carry no country code, e.g. "DE" for "0151 12345678". Empty
            leaves such numbers unusable; the row still uploads when its email
            or its complete address identifies the lead.
        consent: Consent signals for GDPR/EEA, as an object with "ad_user_data"
            and/or "ad_personalization", each "GRANTED", "DENIED" or
            "UNSPECIFIED". None sends UNSPECIFIED. A row whose own "Ad User
            Data" / "Ad Personalization" columns are filled in overrides this
            for that row; empty cells fall back to it.
        customer_id: Google Ads customer ID (digits, e.g. "1234567890"). Empty
            uses the configured default account.
    """
    from trackproof.ads.conversion_actions import (
        draft_upload_enhanced_conversions_for_leads as _impl,
    )

    return _impl(
        current_config(),
        customer_id=customer_id or current_config().ads.customer_id,
        csv_path=csv_path,
        upload_id=upload_id,
        default_region=default_region,
        consent=consent,
    )


@_tool(title="Validate tracking", annotations=_READONLY, tags={"tracking"})
@_safe
def validate_tracking(
    expected_events: _StrList,
    property_id: str = "",
    date_range_start: str = "28daysAgo",
    date_range_end: str = "today",
) -> dict:
    """Compare tracking events found in the codebase against actual GA4 data.

    Takes the event names found in the codebase's gtag('event', ...) or
    dataLayer.push calls and checks which ones actually fire in GA4.

    Returns matched events with their GA4 counts, events missing from GA4,
    unexpected GA4 events, auto-collected events (page_view, session_start,
    etc.), insights on likely causes, and the date range.

    Args:
        expected_events: Event names found in the codebase, e.g. ["sign_up",
            "purchase"].
        property_id: GA4 property as "properties/123456789" (see
            get_account_summaries). If empty, uses the default from config.
        date_range_start: Start date: "today", "yesterday", "NdaysAgo" (e.g.
            "28daysAgo"), or "YYYY-MM-DD".
        date_range_end: End date, same formats as date_range_start.
    """
    from trackproof.tracking import validate_tracking as _impl

    return _impl(
        current_config(),
        expected_events=expected_events,
        property_id=property_id or current_config().ga4.property_id,
        date_range_start=date_range_start,
        date_range_end=date_range_end,
    )


@_tool(title="Generate tracking code", annotations=_READONLY, tags={"tracking"})
@_safe
def generate_tracking_code(
    event_name: str,
    event_params: dict | None = None,
    trigger: str = "",
    property_id: str = "",
    check_existing: bool = True,
) -> dict:
    """Generate a GA4 event tracking JavaScript snippet.

    Produces ready-to-paste gtag code for the specified event. Includes
    recommended parameters for well-known GA4 events (sign_up, purchase, etc.).
    Optionally checks GA4 to warn if the event already fires. Returns the
    javascript snippet, already_exists / existing_count from GA4, and notes
    (duplicates, marking it as a key event, GDPR consent).

    Args:
        event_name: GA4 event name for the snippet, e.g. "sign_up" or
            "generate_lead".
        event_params: Event parameters as a name-to-value object, e.g.
            {"method": "email"}. Missing recommended parameters for well-known
            events are added as typed placeholders.
        trigger: "form_submit", "button_click", or "page_load" — wraps the gtag
            call in an appropriate event listener (with a YOUR_SELECTOR
            placeholder for forms and buttons). Empty = bare gtag call.
        property_id: GA4 property as "properties/123456789" used for the
            existing-event check. If empty, uses the default from config.
        check_existing: When true (default), looks up the last 28 days of GA4
            events to report whether this event already fires.
    """
    from trackproof.tracking import generate_tracking_code as _impl

    return _impl(
        current_config(),
        event_name=event_name,
        event_params=event_params,
        trigger=trigger,
        property_id=property_id or current_config().ga4.property_id,
        check_existing=check_existing,
    )


def register(register_tool, safe):
    return _pending.register(register_tool, safe)

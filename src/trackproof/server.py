"""TrackProof MCP server — FastMCP instance with all tool registrations."""

import functools
import inspect
import json
import math
from typing import Callable

from fastmcp import FastMCP
from fastmcp.server.middleware import Middleware
from fastmcp.utilities.docstring_parsing import parse_docstring
from mcp.types import ToolAnnotations
from pydantic import TypeAdapter

from trackproof import __version__, diagnostics
from trackproof.runtime import current_config
from trackproof.uploads import STORE_UPLOAD_TOOL, UPLOAD_CARD_URI
from trackproof.views import VIEW_MIME_TYPE, VIEW_URI, VIEWS, ViewMeta, view_resource, with_view
from trackproof.safety.approval import (
    APPROVE_TOOL,
    CARD_MIME_TYPE,
    CARD_URI,
    STATE_TOOL,
    card_html,
    client_shows_cards,
    is_app_only,
    with_card,
)
from trackproof.safety.card_pictures import PICTURE_TOOL
from trackproof.tools.common import (
    _coerce_json_string_to_list,  # noqa: F401 (re-exported for tests)
    _LOCAL_READONLY,
    _READONLY,
    _StrList,  # noqa: F401 (re-exported for tests)
    _StrListOpt,  # noqa: F401 (re-exported for tests)
    _WRITE,
)


# Structured output schemas advertised for the flagship audit tools. They are
# permissive at the top level (an {"error": ...} result still validates as an
# object) while documenting the fields every result carries.
_TRACKING_AUDIT_SCHEMA = {
    "type": "object",
    "properties": {
        "generated_at": {"type": "string"},
        "score": {"type": "integer", "minimum": 0, "maximum": 100},
        "status": {"type": "string", "enum": ["healthy", "warning", "critical"]},
        "checked": {"type": "object"},
        "findings": {"type": "array", "items": {"type": "object"}},
        "next_steps": {"type": "array", "items": {"type": "string"}},
        "context": {"type": "object"},
        "sections": {"type": "object"},
        "error": {"type": "string"},
        "hint": {"type": "string"},
    },
}

# Toolset taxonomy: every tool carries exactly one of these tags (or "core",
# which survives every TRACKPROOF_TOOLSETS selection — health_check and
# confirm_and_apply must always be callable). Shared contract with TrackProof
# Cloud: the Laravel dashboard (config/toolsets.php) and the runtime's
# per-key filtering pin this list in their test suites.
TOOLSETS: dict[str, str] = {
    "ads": "Google Ads reads, writes, and planning",
    "ga4": "Google Analytics reads and key events",
    "tracking": "Cross-channel attribution and tracking code",
    "audit": "Recommended tracking-audit starter set (tracking + gtm + ga4 + gsc + web)",
    "gtm": "Google Tag Manager reads and (opt-in) writes",
    "gsc": "Search Console reads",
    "web": "PageSpeed / web performance",
    "merchant": "Merchant Center reads",
    "reddit": "Reddit Ads reads, writes, and planning",
    "microsoft_ads": "Microsoft Advertising (Bing) reads and campaign management",
    "linkedin_ads": "LinkedIn Ads reads and analytics",
    "meta_ads": "Meta Ads (Facebook and Instagram) reads and insights",
}

# Finer selections inside "ads" (issue #56): every ads tool also carries
# exactly one of these, derived in _tool() from its annotations, so "ads"
# keeps its meaning and a smaller session can ask for just the part it
# needs. The cross-reference tools that query Ads carry "ads:read" next to
# their "tracking" tag. Not part of the Cloud contract above.
ADS_SUBSETS: dict[str, str] = {
    "ads:read": "Google Ads reports, GAQL and the Ads/Analytics cross-checks",
    "ads:write": "Google Ads drafts and changes (turns on ads:read too)",
    "ads:plan": "Keyword ideas and budget forecasts",
}
_ADS_PLAN_TOOLS = frozenset({"discover_keywords", "estimate_budget"})


def _build_orchestration_instructions() -> str:
    """Compact orchestration hint sent via MCP ``InitializeResult.instructions``.

    Per the MCP spec, ``instructions`` is described as "a hint to the model" —
    not a place to dump a 50KB manual. So we send a curated, ~500-token subset
    covering the rules that matter most when used **without** the full
    orchestration rules loaded (e.g. in MCP clients that don't pick up project
    rules). The full ruleset stays canonical at:

      - ``.cursor/rules/trackproof.mdc`` (Cursor — auto-loaded as a workspace rule)
      - ``.claude/rules/trackproof.md`` (Claude Code in this repo)
      - ``~/.claude/CLAUDE.md`` (after the user runs ``trackproof install-rules``)

    Clients that honor ``instructions`` (Claude Code, VSCode Copilot, Goose,
    Cursor v1.6+) will inject this hint into the LLM's system prompt
    automatically — so even users running TrackProof without any per-project
    rules file get the absolute must-knows around safety, dry-run defaults,
    and the most common cost-burning mistakes.

    The text itself does not point at those rules files: connector
    directories reject server text that references outside instruction
    sources.
    """
    return (
        "TrackProof connects Google Ads + Google Analytics (GA4) + Reddit Ads + your codebase. "
        "These are the *minimum* orchestration rules. Read these before using "
        "any write tool.\n\n"
        "SAFETY (always):\n"
        "- Every write tool returns a PREVIEW with a `plan_id`. Show the "
        "preview to the user and wait for explicit approval before calling "
        "`confirm_and_apply`.\n"
        "- Default to `dry_run=true` on `confirm_and_apply`. Only set "
        "`dry_run=false` after the user explicitly approves the preview. "
        "`require_dry_run` in config can override this.\n"
        "- Approval cards: in apps that show TrackProof's approval card with a "
        "preview (`approval: \"card\"`), the user approves with Test run and "
        "Apply on the card. The card appears where you call the write tool, "
        "above whatever you write next: say what you will change and why "
        "BEFORE the call, make it the last step of your turn, and follow it "
        "with one short line pointing to the card. "
        "`confirm_and_apply` with `dry_run=false` is refused in those apps "
        "unless the workspace allows approval in chat. In apps without cards that "
        "support confirmation dialogs, TrackProof asks the user in a dialog before a "
        "real apply; `NOT_CONFIRMED` means they declined and nothing changed, so "
        "ask instead of retrying.\n"
        "- Respect the config's `max_daily_budget` cap.\n"
        "- New Google Ads campaigns and RSAs, and every new Reddit campaign, "
        "ad group and ad, are created PAUSED. A new Google Ads ad group is "
        "enabled but cannot serve until one of its (paused) ads is enabled. "
        "The user must enable them after review.\n"
        "- A Google Ads dry run sends the exact change to Google with "
        "validate_only (nothing executes); DRY_RUN_FAILED means Google "
        "rejected the request, so nothing was changed and the apply would be "
        "rejected too. Per-row problems in an upload are not a rejection: they "
        "come back as `row_errors` with DRY_RUN_SUCCESS, and the apply would "
        "carry out the other rows.\n"
        "- One change at a time — don't batch unrelated writes.\n"
        "- Images without a public URL (a file on the user's computer, or one "
        "attached in the chat): call `upload_images`, which shows an upload card "
        "or returns an upload link, then use the upload ids it yields. An image "
        "attached to the chat cannot be passed to any tool, so don't suggest "
        "attaching as the way to get it into an ad; offer the upload or a public "
        "image URL.\n\n"
        "PRE-WRITE CHECKS (before any `draft_*`):\n"
        "- BROAD match keywords require Smart Bidding (MAXIMIZE_CONVERSIONS, "
        "tCPA, tROAS). Refuse BROAD on MANUAL_CPC. This is the #1 cause of "
        "wasted ad spend.\n"
        "- Verify `final_url` exists before creating ads or sitelinks. URLs "
        "to 404 pages destroy quality score.\n"
        "- If a campaign has zero conversions and high spend, fix tracking "
        "before adding more ads/keywords. Don't just throw budget at it.\n"
        "- If keyword quality scores are <5, fix ad relevance and landing "
        "pages before adding more keywords.\n\n"
        "DATA LITERACY:\n"
        "- Ads clicks > GA4 sessions is normal in EU markets due to GDPR "
        "consent rejection (typically 30-70% of users opt out). It's not a "
        "tracking bug. Use `analyze_campaign_conversions` and "
        "`attribution_check` — they factor this in.\n"
        "- `cost_micros / 1,000,000` = actual currency. Read tools "
        "auto-compute `metrics.cost`; only `run_gaql` returns raw micros.\n"
        "- New campaigns MUST have `geo_target_ids` or `radius_targets` set. "
        "Untargeted campaigns waste budget. Search campaigns take no language targeting any more "
        "(Google retired it in late September 2026): write the ads and landing "
        "page in the language you want to reach."
    )


mcp = FastMCP(
    "TrackProof",
    # Without this FastMCP reports its own version as the server's, so a
    # connected app saw the framework's number where the registry entry
    # and the server card say TrackProof's.
    version=__version__,
    instructions=_build_orchestration_instructions(),
    website_url="https://github.com/Batu1-1an/trackproof",
)



# "core": TRACKPROOF_TOOLSETS enables components by tag (only=True), and an
# untagged resource would be switched off while tools still point at it.
@mcp.resource(
    CARD_URI,
    name="approval_card",
    tags={"core"},
    title="TrackProof approval card",
    description="Renders a change preview with Test run and Apply buttons.",
    mime_type=CARD_MIME_TYPE,
    meta={"ui": {"prefersBorder": False}},
)
def approval_card() -> str:
    return card_html()


@mcp.resource(
    UPLOAD_CARD_URI,
    name="upload_card",
    tags={"core"},
    title="TrackProof image upload",
    description="A drop zone that uploads images to TrackProof for use as ad assets.",
    mime_type=CARD_MIME_TYPE,
    meta={"ui": {"prefersBorder": False}},
)
def upload_card() -> str:
    from importlib import resources

    return resources.files("trackproof").joinpath("upload_card.html").read_text(encoding="utf-8")


@mcp.resource(
    VIEW_URI,
    name="trackproof_view",
    tags={"core"},
    title="TrackProof view",
    description="Draws a read result as a dashboard (charts and tables).",
    mime_type=VIEW_MIME_TYPE,
    meta={"ui": {"prefersBorder": False}},
)
def trackproof_view():
    # Inline renderer self-hosted; hosted files plus their CSP when a
    # runtime serves them (set_renderer_base).
    return view_resource()


mcp.add_transform(ViewMeta())


# App-only tools and the card that calls each one.
_APP_ONLY_TOOLS = {
    APPROVE_TOOL: "TrackProof approval card",
    PICTURE_TOOL: "TrackProof approval card",
    STATE_TOOL: "TrackProof approval card",
    STORE_UPLOAD_TOOL: "TrackProof upload card",
}


class _AppOnlyToolsForCardClients(Middleware):
    """List app-only tools only to apps that render cards.

    The MCP Apps spec makes a card-capable app hide app-only tools from its
    model. An app without the extension knows nothing about that rule and
    would hand them to its model, so they are not offered to it at all.

    Calls are a different matter. Some apps send a card's own click without
    the extension declaration (the Claude iOS app does), so refusing every
    call from an "app without cards" breaks the card itself. The approval
    card's tools need no such check: they only act on the plan's one-time
    code, which goes to the card and never into the model's context. The
    upload card's tool passes with the declaration or its own code from
    upload_images.
    """

    async def on_list_tools(self, context, call_next):
        tools = await call_next(context)
        if client_shows_cards():
            return tools
        return [tool for tool in tools if not is_app_only(tool.meta)]

    async def on_call_tool(self, context, call_next):
        from trackproof.uploads import purge_expired_uploads

        purge_expired_uploads()
        card = _APP_ONLY_TOOLS.get(context.message.name)
        if card and context.message.name == STORE_UPLOAD_TOOL:
            from trackproof.safety.approval import upload_code_valid

            arguments = context.message.arguments or {}
            upload_kind = str(arguments.get("kind") or "image")
            if upload_code_valid(arguments.get("code", ""), kind=upload_kind):
                card = None
        if card and context.message.name not in (APPROVE_TOOL, PICTURE_TOOL, STATE_TOOL) and not client_shows_cards():
            from fastmcp.exceptions import ToolError

            raise ToolError(f"{context.message.name} can only be called from the {card}.")
        result = await call_next(context)
        structured = getattr(result, "structured_content", None)
        if isinstance(structured, dict) and structured.get("error"):
            try:
                result.is_error = True
            except Exception:  # noqa: BLE001
                pass
        return result


mcp.add_middleware(_AppOnlyToolsForCardClients())


_DRY_RUN_FLAG = TypeAdapter(bool)


def _wants_real_apply(arguments: dict | None) -> bool:
    """Whether a confirm_and_apply call asks for a real apply.

    Only a clear dry run skips the dialog. The tool reads ``dry_run`` with
    pydantic's lax booleans, which take more spellings of "no" than any
    list kept here ("off", "f", "n", ...), so the value is read the same
    way, and anything that is not a plain yes counts as a real apply.
    """
    args = arguments or {}
    if "dry_run" not in args:
        return False  # the tool's default is a dry run
    value = args["dry_run"]
    if isinstance(value, str):
        value = value.strip()
    try:
        return _DRY_RUN_FLAG.validate_python(value) is not True
    except ValueError:
        return True


class _ConfirmationDialog(Middleware):
    """Ask the user in a dialog before a real apply, in apps without cards.

    Apps that declared elicitation get the question from the server itself,
    so the AI cannot answer it on the user's behalf. Apps with cards keep
    the card, apps with neither keep the chat flow.
    """

    async def on_call_tool(self, context, call_next):
        message = context.message
        if message.name == "confirm_and_apply" and _wants_real_apply(message.arguments):
            from trackproof.safety.approval import confirm_in_dialog

            outcome = await confirm_in_dialog(
                context.fastmcp_context, str((message.arguments or {}).get("plan_id") or "")
            )
            if outcome is not None:
                return outcome
        return await call_next(context)


mcp.add_middleware(_ConfirmationDialog())


# How long a confirmation dialog may stay open before its answer is refused.
# The SDK's default is ten minutes, and an answer after that comes back as a
# bare "Invalid or expired requestState": someone who stepped away from the
# screen has to be asked again. An hour covers that; the plan itself is
# applied at most once either way.
DIALOG_ANSWER_SECONDS = 3600


def _late_dialog_answer(ctx) -> str | None:
    """The plan_id when *ctx* answers a confirm_and_apply dialog, else None."""
    params = ctx.params or {}
    if ctx.method != "tools/call" or params.get("requestState") is None:
        return None
    if params.get("name") != "confirm_and_apply":
        return None
    return str((params.get("arguments") or {}).get("plan_id") or "")


def _boundary_class():
    """The SDK's request-state boundary, explaining a late dialog answer.

    An answer after DIALOG_ANSWER_SECONDS (or one the server can no longer
    unseal, after a key change) is refused by the SDK with the bare protocol
    error "Invalid or expired requestState". For confirm_and_apply that
    becomes a normal result saying the dialog expired and nothing changed.
    The state is still refused: nothing runs on an answer that failed the
    check, and every other method keeps the SDK's error.
    """
    import mcp_types
    from mcp.server.request_state import RequestStateBoundary
    from mcp.shared.exceptions import MCPError
    from mcp_types import INVALID_PARAMS

    class _ExplainingBoundary(RequestStateBoundary):
        async def __call__(self, ctx, call_next):
            plan_id = _late_dialog_answer(ctx)
            if plan_id is not None:
                try:
                    self._unseal(ctx)
                except MCPError as error:
                    if error.code != INVALID_PARAMS:
                        raise
                    from trackproof.safety.approval import dialog_answer_expired

                    result = dialog_answer_expired(plan_id)
                    return mcp_types.CallToolResult(
                        content=[mcp_types.TextContent(type="text", text=json.dumps(result))],
                        structured_content=result,
                        is_error=False,
                    )
            return await super().__call__(ctx, call_next)

    return _ExplainingBoundary


def _seal_request_state(security) -> None:
    """Use *security* for the state a tool hands to the app between rounds."""
    from mcp.server.request_state import RequestStateBoundary

    mcp._request_state_security = security
    low_level = mcp._mcp_server
    boundary = _boundary_class()
    low_level.middleware[:] = [
        boundary(security, default_audience=low_level.name)
        if isinstance(m, RequestStateBoundary)
        else m
        for m in low_level.middleware
    ]


def set_request_state_keys(keys: list[bytes]) -> None:
    """Seal multi-round-trip state (confirmation dialogs) with stable keys.

    FastMCP seals the state a tool hands to the app between rounds with a
    per-process key unless told otherwise. A hosted runtime whose next round
    can reach another worker, or land after a restart, passes shared keys
    here (``keys[0]`` seals, every key unseals, for rotation).
    """
    from mcp.server.request_state import RequestStateSecurity

    _seal_request_state(RequestStateSecurity(keys=keys, ttl=DIALOG_ANSWER_SECONDS))


def _use_dialog_lifetime() -> None:
    """Give the per-process key the same answer time as the stable keys."""
    from mcp.server.request_state import RequestStateSecurity

    _seal_request_state(RequestStateSecurity.ephemeral(ttl=DIALOG_ANSWER_SECONDS))


_use_dialog_lifetime()

# name -> tags of every registered tool, so health_check can say which tools
# this server offers without reaching into FastMCP internals.
_TOOL_TAGS: dict[str, frozenset[str]] = {}
# Tags enabled by TRACKPROOF_TOOLSETS (None: the full catalog).
_ENABLED_TAGS: set[str] | None = None
# Toolsets the local server hid at startup because their platform is not
# set up (see hide_unconfigured_platforms), so health_check can say why.
_HIDDEN_TAGS: set[str] = set()


# The API each toolset calls, linked at the end of every tool description:
# directory reviews ask descriptions to reference the API they target.
_API_DOCS: dict[str, str] = {
    "ads": "Google Ads API: https://developers.google.com/google-ads/api/docs/start",
    "ga4": (
        "Google Analytics Data API: "
        "https://developers.google.com/analytics/devguides/reporting/data/v1 "
        "and Admin API: https://developers.google.com/analytics/devguides/config/admin/v1"
    ),
    "tracking": (
        "Google Analytics Data API: "
        "https://developers.google.com/analytics/devguides/reporting/data/v1 "
        "and Google Ads API: https://developers.google.com/google-ads/api/docs/start"
    ),
    "gtm": "Tag Manager API: https://developers.google.com/tag-platform/tag-manager/api/v2",
    "gsc": "Search Console API: https://developers.google.com/webmaster-tools",
    "web": "PageSpeed Insights API: https://developers.google.com/speed/docs/insights/v5/about",
    "merchant": "Merchant API: https://developers.google.com/merchant/api/overview",
    "reddit": "Reddit Ads API: https://ads-api.reddit.com/docs/v3/",
    "microsoft_ads": "Microsoft Advertising API: https://learn.microsoft.com/advertising/guides/",
    "linkedin_ads": "LinkedIn Marketing API: https://learn.microsoft.com/linkedin/marketing/",
    "meta_ads": "Meta Marketing API: https://developers.facebook.com/docs/marketing-api/",
    # health_check and confirm_and_apply act on whichever platform is set up.
    "core": (
        "Google Ads API: https://developers.google.com/google-ads/api/docs/start, "
        "Google Analytics Data API: "
        "https://developers.google.com/analytics/devguides/reporting/data/v1 "
        "and Reddit Ads API: https://ads-api.reddit.com/docs/v3/"
    ),
}


# Write tools that do not produce a preview of their own.
_NO_CARD_TOOLS = frozenset({"confirm_and_apply", "discard_change", APPROVE_TOOL, STORE_UPLOAD_TOOL})


def _with_approval_card(fn: Callable) -> Callable:
    """Hand a write tool's preview to the approval card when the app shows one."""

    @functools.wraps(fn)
    def wrapper(*args, **kwargs):
        return with_card(fn(*args, **kwargs))

    return wrapper


def _tool(*, title: str, annotations: ToolAnnotations, tags: set[str], **kwargs):
    """Register a tool with its title in both places MCP defines one, and
    with a link to the API it calls.

    The tool's own ``title`` is what clients display; ``annotations.title``
    is what directory reviews (Claude's connector portal) check. One title,
    copied into the shared annotation preset, keeps them from drifting.
    Descriptions that already link their API (the free-form query tools,
    which point at the query reference) keep their own link.
    """
    annotations = annotations.model_copy(update={"title": title})
    docs = " ".join(_API_DOCS[tag] for tag in sorted(tags) if tag in _API_DOCS)

    def register(fn):
        # FastMCP's own parser: it moves an Args: section into the
        # parameter schema, so the description must not repeat it.
        description = parse_docstring(fn).description or inspect.cleandoc(fn.__doc__ or "")
        if docs and "https://" not in description:
            description = f"{description}\n\n{docs}"
        name = kwargs.get("name") or fn.__name__
        options = dict(kwargs)
        tool_tags = set(tags)
        if "ads" in tool_tags and not tool_tags & set(ADS_SUBSETS):
            if name in _ADS_PLAN_TOOLS:
                tool_tags.add("ads:plan")
            elif annotations.read_only_hint:
                tool_tags.add("ads:read")
            else:
                tool_tags.add("ads:write")
        if not annotations.read_only_hint and name not in _NO_CARD_TOOLS:
            # Write tools return a preview; apps with MCP Apps support
            # render it as the approval card.
            options["meta"] = {**(options.get("meta") or {}), "ui": {"resourceUri": CARD_URI}}
            fn = _with_approval_card(fn)
        if name in VIEWS:
            # Read tools with a view: apps that show MCP Apps also get it
            # as a dashboard while views are on (see trackproof.views).
            fn = with_view(name, fn)
        if not is_app_only(options.get("meta")):
            _TOOL_TAGS[name] = frozenset(tool_tags)
        return mcp.tool(
            title=title,
            annotations=annotations,
            tags=tool_tags,
            description=description,
            **options,
        )(fn)

    return register


def _reddit_structured_error(exc: Exception) -> dict | None:
    """Reddit-specific translations; keyed on exception type so Reddit's
    ``invalid_grant`` never gets the "Reconnect Google" hint below."""
    from trackproof.reddit.auth import RedditApiError, RedditAuthError

    if isinstance(exc, RedditAuthError):
        if exc.error_code == "invalid_grant":
            return {
                "error": "Reddit authentication failed — the refresh token was revoked or expired.",
                "hint": (
                    "Run `trackproof init` and redo the Reddit Ads step (the old "
                    "token at ~/.trackproof/reddit_token.json was discarded)."
                ),
                "auth_error": "REDDIT_INVALID_GRANT",
            }
        if exc.error_code in ("missing_refresh_token", "missing_client"):
            return {
                "error": str(exc),
                "hint": (
                    "Run `trackproof init` and complete the Reddit Ads step, or set "
                    "reddit.client_id / reddit.client_secret / reddit.token_path in the config."
                ),
                "auth_error": "REDDIT_NOT_CONNECTED",
            }
        if exc.error_code == "insufficient_scope":
            return {
                "error": str(exc),
                "hint": "Re-run the Reddit step of `trackproof init`; it requests adsread and adsedit.",
                "auth_error": "REDDIT_INSUFFICIENT_SCOPES",
            }
        return {
            "error": str(exc),
            "hint": "Check reddit.client_id / reddit.client_secret and re-run `trackproof init`.",
            "auth_error": "REDDIT_AUTH_FAILED",
        }
    if isinstance(exc, RedditApiError):
        if exc.status == 429:
            return {
                "error": str(exc),
                "hint": (
                    "Reddit rate-limits per user and endpoint group (reporting: 60 "
                    "requests/min). Wait for the reset before calling again; do "
                    "not retry in a loop."
                ),
                "auth_error": "REDDIT_RATE_LIMITED",
                "reset_seconds": exc.reset_seconds,
            }
        if exc.status == 403:
            return {
                "error": str(exc),
                "hint": (
                    "The authorizing Reddit user needs a role on this ad account "
                    "(Business Manager → Ad accounts → Members) and the token needs "
                    "the adsedit scope for writes. Check ad_account_id against "
                    "list_reddit_accounts."
                ),
                "auth_error": "REDDIT_FORBIDDEN",
            }
        if exc.status == 404:
            return {
                "error": str(exc),
                "hint": "The entity or ad account id does not exist or is not visible to this user.",
            }
        return {"error": str(exc), "reddit_status": exc.status}
    return None


def _microsoft_ads_structured_error(exc: Exception) -> dict | None:
    """Microsoft Advertising translations, keyed on exception type."""
    from trackproof.microsoft_ads.auth import MicrosoftAdsApiError, MicrosoftAdsAuthError

    if isinstance(exc, MicrosoftAdsAuthError):
        hints = {
            "missing_developer_token": (
                "Request a developer token in Microsoft Advertising (Settings → Developer "
                "settings, or https://developers.ads.microsoft.com/Account) and set "
                "microsoft_ads.developer_token."
            ),
            "missing_client": "Set microsoft_ads.client_id to the Entra app id, then run `trackproof microsoft-login`.",
            "not_an_account_user": (
                "Invite a Microsoft account or a work (Entra) user to the ad account in Microsoft "
                "Advertising, then run `trackproof microsoft-login` as that user. Signing in with Google "
                "is not supported yet."
            ),
            "google_identity": (
                "This account's users sign in with Google, which TrackProof does not support yet. Invite a "
                "Microsoft account or a work (Entra) user to the ad account, then run "
                "`trackproof microsoft-login` as that user."
            ),
        }
        return {
            "error": str(exc),
            "hint": hints.get(
                exc.error_code,
                "Run `trackproof microsoft-login` and sign in with the account that has access "
                "to the Microsoft Advertising accounts, then restart the MCP server.",
            ),
            "auth_error": "MICROSOFT_ADS_" + (exc.error_code or "auth").upper(),
        }
    if isinstance(exc, MicrosoftAdsApiError):
        if exc.status == 429:
            return {
                "error": str(exc),
                "hint": (
                    f"Wait {exc.retry_after or 60} seconds before calling Microsoft Advertising again; "
                    "do not retry in a loop."
                ),
                "auth_error": "MICROSOFT_ADS_RATE_LIMITED",
                "retry_after": exc.retry_after,
            }
        result = {"error": str(exc), "microsoft_ads_codes": exc.codes or None}
        if exc.tracking_id:
            result["tracking_id"] = exc.tracking_id
        if set(exc.codes) & {"106", "UserIsNotAuthorized", "1102", "CampaignServiceInvalidAccountId"}:
            result["hint"] = (
                "The signed-in user has no access to this account, or the account or customer id "
                "is wrong. Check list_microsoft_ads_accounts."
            )
        return result
    return None


def _linkedin_ads_structured_error(exc: Exception) -> dict | None:
    """LinkedIn Ads translations, keyed on exception type."""
    from trackproof.linkedin_ads.auth import LinkedInAdsApiError, LinkedInAdsAuthError

    if isinstance(exc, LinkedInAdsAuthError):
        code = "LINKEDIN_ADS_" + (exc.error_code or "auth").upper()
        hints = {
            "missing_client": (
                "Set linkedin_ads.client_id and client_secret (LinkedIn developer portal → your app → "
                "Auth), then run `trackproof linkedin-login`."
            ),
            "missing_scope": "Add the Advertising API product to the LinkedIn app, then run `trackproof linkedin-login`.",
        }
        return {
            "error": str(exc),
            "hint": hints.get(
                exc.error_code,
                "Run `trackproof linkedin-login` and sign in as the LinkedIn member who has access to the "
                "ad accounts, then restart the MCP server.",
            ),
            "auth_error": code,
        }
    if isinstance(exc, LinkedInAdsApiError):
        if exc.status == 429:
            result = {
                "error": str(exc),
                "hint": "Wait before calling LinkedIn again; do not retry in a loop.",
                "auth_error": "LINKEDIN_ADS_RATE_LIMITED",
            }
            if exc.retry_after:
                result["retry_after"] = exc.retry_after
            return result
        result = {"error": str(exc), "linkedin_ads_code": exc.code or None, "linkedin_ads_status": exc.status}
        if exc.status == 403 and "account management list" in str(exc).lower():
            # Development tier: changes only on the ad accounts the app lists.
            result["hint"] = (
                "LinkedIn lets an app on the Development tier change only the ad accounts on its list. "
                "Add this ad account in the LinkedIn developer portal (your app → Products → Advertising "
                "API → View Ad Accounts → Add Ad Account; up to 5 on the Development tier), then draft "
                "the change again. Reading works without it."
            )
            result["auth_error"] = "LINKEDIN_ADS_ACCOUNT_NOT_MAPPED"
        elif exc.status == 403:
            result["hint"] = (
                "The signed-in LinkedIn member has no role on this ad account (or not one that allows "
                "this). Check list_linkedin_ad_accounts and the account's users in Campaign Manager."
            )
        elif exc.status == 404:
            result["hint"] = "The id does not exist in this ad account. Check list_linkedin_ad_accounts and get_linkedin_campaigns."
        return result
    return None


def _meta_ads_structured_error(exc: Exception) -> dict | None:
    """Meta Ads translations, keyed on exception type."""
    from trackproof.meta_ads.auth import MetaAdsApiError, MetaAdsAuthError

    if isinstance(exc, MetaAdsAuthError):
        code = "META_ADS_" + (exc.error_code or "auth").upper()
        if exc.error_code == "network":
            hint = "Meta could not be reached; try again in a moment."
        elif exc.error_code == "wrong_app_secret":
            hint = (
                "Set meta_ads.app_id and app_secret to the Meta app the token was created with, or leave both "
                "empty (developers.facebook.com → your app → App settings → Basic)."
            )
        else:
            hint = (
                "Run `trackproof meta-login` and paste a new token with the ads_read permission. A system user "
                "token from Meta's business settings does not expire."
            )
        return {"error": str(exc), "hint": hint, "auth_error": code}
    if isinstance(exc, MetaAdsApiError):
        result = {"error": str(exc), "meta_ads_code": exc.code or None, "meta_ads_status": exc.status or None}
        if exc.trace_id:
            result["trace_id"] = exc.trace_id
        if exc.kind == "rate_limited":
            result["auth_error"] = "META_ADS_RATE_LIMITED"
            result["hint"] = (
                "Wait before calling Meta again; do not retry in a loop. An app without full access to the "
                "Marketing API has a low limit, so a few reports in a row can reach it."
            )
            if exc.retry_after:
                result["retry_after"] = exc.retry_after
        elif exc.kind == "permission":
            result["auth_error"] = "META_ADS_PERMISSION_DENIED"
            result["hint"] = (
                "The token may not read this ad account. It needs the ads_read permission and access to the "
                "account: for a system user, assign the ad account to it in Meta's business settings. "
                "list_meta_ad_accounts shows what the token reaches."
            )
        elif exc.kind == "not_found":
            result["hint"] = (
                "The id does not exist or the token may not see it. list_meta_ad_accounts and "
                "get_meta_campaigns show the ids it reaches."
            )
        elif exc.kind == "too_much_data":
            result["hint"] = "Ask for a shorter date range, one campaign, a higher level or no breakdown."
        elif exc.kind in ("temporary", "timeout"):
            result["hint"] = "Meta had a temporary problem or was too slow; try once more in a minute."
        return result
    return None


def _structured_error_unscrubbed(fn_name: str, exc: Exception) -> dict:
    """Translate common auth failures into actionable structured errors."""
    reddit = _reddit_structured_error(exc)
    if reddit is not None:
        reddit.setdefault("tool", fn_name)
        return reddit
    microsoft = _microsoft_ads_structured_error(exc)
    if microsoft is not None:
        microsoft.setdefault("tool", fn_name)
        return microsoft
    linkedin = _linkedin_ads_structured_error(exc)
    if linkedin is not None:
        linkedin.setdefault("tool", fn_name)
        return linkedin
    meta = _meta_ads_structured_error(exc)
    if meta is not None:
        meta.setdefault("tool", fn_name)
        return meta

    err = str(exc)
    err_lower = err.lower()

    # Access levels belong to the Google Cloud project that owns the OAuth
    # client (developer tokens were sunset on 2026-09-09). v25+ names the
    # project; older API versions still answer with the token wording.
    if (
        "cloud_project_not_approved_for_production" in err_lower
        or "developer_token_not_approved" in err_lower
        or "only approved for use with test accounts" in err_lower
    ):
        return {
            "error": (
                "Google Ads authorization failed — your Google Cloud project's "
                "API access level (Test) cannot reach production accounts."
            ),
            "hint": (
                "Open the project's Google Ads API Overview page "
                "(https://console.cloud.google.com/google/ads-apis/overview) and "
                "apply for Explorer access (usually granted automatically) or "
                "Basic access (needs the OAuth consent screen brand-verified: "
                "External and In production). Or switch TrackProof to a test account."
            ),
            "auth_error": "CLOUD_PROJECT_NOT_APPROVED_FOR_PRODUCTION",
        }

    if "developer_token_invalid" in err_lower or "developer token is not valid" in err_lower:
        return {
            "error": "Google Ads authentication failed — the configured developer token is invalid.",
            "hint": (
                "Since September 2026 no developer token is needed: remove "
                "`ads.developer_token` from `~/.trackproof/config.yaml`. API access "
                "belongs to the Google Cloud project that owns your OAuth client. "
                "OAuth is working if GA4 tools succeed."
            ),
            "auth_error": "DEVELOPER_TOKEN_INVALID",
        }

    if "invalid_grant" in err_lower or "revoked" in err_lower:
        return {
            "error": "Authentication failed — OAuth token expired or revoked.",
            "hint": (
                "Delete ~/.trackproof/token.json and re-run any tool to "
                "trigger re-authorization. If this keeps happening, "
                "publish the GCP consent screen to 'In production'."
            ),
            "auth_error": "INVALID_GRANT",
        }

    if "deleted_client" in err_lower or "invalid_client" in err_lower:
        return {
            "error": (
                "Authentication failed — the OAuth client behind your stored "
                "credentials no longer exists or is invalid."
            ),
            "hint": (
                "If you set up TrackProof before v0.10 with its bundled "
                "credentials: that shared Google Cloud project has been "
                "retired. Run `trackproof init` and supply your own OAuth "
                "credentials. If you already use your own project, verify "
                "client id/secret in ~/.trackproof/credentials.json."
            ),
            "auth_error": "OAUTH_CLIENT_DELETED_OR_INVALID",
        }

    if (
        "insufficient authentication scopes" in err_lower
        or "insufficient_scope" in err_lower
        or "act_insufficient_permission" in err_lower
    ):
        return {
            "error": (
                "Authorization failed — the stored OAuth token lacks a "
                "required scope."
            ),
            "hint": (
                "This token was granted before a newer API scope was "
                "added (e.g. Tag Manager or Search Console). Delete "
                "~/.trackproof/token.json and re-run any tool to re-consent "
                "with the full scope set. Also ensure the corresponding "
                "API is enabled in your GCP project."
            ),
            "auth_error": "INSUFFICIENT_SCOPES",
        }

    if "statuscode.unauthenticated" in err_lower:
        return {
            "error": "Authentication failed — Google rejected the request as unauthenticated.",
            "hint": (
                "If GA4 tools work but Ads tools fail, check `ads.developer_token`. "
                "Otherwise delete ~/.trackproof/token.json and re-run any tool to "
                "trigger re-authorization."
            ),
            "details": err,
        }

    return {"error": err, "tool": fn_name}


def _finite(value):
    """Return *value* with NaN and Infinity replaced by None.

    JSON has no such numbers. FastMCP up to 4.1 sent them as null; from 4.2
    a result that holds one fails the whole call ("Tool result contains a
    non-finite float"). TrackProof computes none itself, but an upstream API can
    hand one over (a ratio with nothing below the line), and one such cell
    must not cost the user the other rows. Containers are only rebuilt when
    something in them changed.
    """
    if isinstance(value, float):
        return value if math.isfinite(value) else None
    if isinstance(value, dict):
        cleaned = {key: _finite(item) for key, item in value.items()}
        return cleaned if any(cleaned[key] is not value[key] for key in value) else value
    if isinstance(value, (list, tuple)):
        cleaned = [_finite(item) for item in value]
        if all(new is old for new, old in zip(cleaned, value)):
            return value
        return cleaned if isinstance(value, list) else tuple(cleaned)
    return value


def _structured_error(fn_name: str, exc: Exception) -> dict:
    """Structured error with every returned string scrubbed of secrets."""
    from trackproof.redaction import scrub_obj

    return scrub_obj(_structured_error_unscrubbed(fn_name, exc))


def _safe(fn: Callable) -> Callable:
    """Wrap a tool function so exceptions return structured error dicts.

    When ``TRACKPROOF_DEBUG`` is set, the resulting callable is additionally
    instrumented via :mod:`trackproof.diagnostics` to emit tool_start/tool_end
    events and update the last-activity timestamp.
    """

    @functools.wraps(fn)
    def wrapper(*args, **kwargs):
        try:
            return _finite(fn(*args, **kwargs))
        except RuntimeError as e:
            from trackproof.redaction import scrub_text

            return {"error": scrub_text(str(e))}
        except Exception as e:
            return _structured_error(fn.__name__, e)

    return diagnostics.wrap_tool(wrapper)

# ---------------------------------------------------------------------------
# Health Check
# ---------------------------------------------------------------------------


@_tool(title="Connection health check", annotations=_READONLY, tags={"core"})
@_safe
def health_check() -> dict:
    """Test TrackProof connectivity — checks OAuth token, GA4 API, Google Ads API,
    and every other configured surface (GSC, GTM, Merchant Center, PageSpeed,
    Reddit Ads, Microsoft Advertising, LinkedIn Ads, Meta Ads) plus views.

    Returns the status of each service, an overall ``status`` ("ok" or
    "degraded") and actionable guidance when something is broken. This is the
    diagnostic to call first when another tool fails.
    """
    from trackproof.ads.client import GOOGLE_ADS_API_VERSION

    status = {
        "ga4": "unknown",
        "ads": "unknown",
        "config": "ok",
        "google_ads_api_version": GOOGLE_ADS_API_VERSION,
    }
    cfg = current_config()
    if cfg.source_path:
        status["config_path"] = cfg.source_path

    try:
        from google.ads.googleads.client import _DEFAULT_VERSION
        if _DEFAULT_VERSION != GOOGLE_ADS_API_VERSION:
            status["ads_version_note"] = (
                f"TrackProof is pinned to {GOOGLE_ADS_API_VERSION} but the "
                f"google-ads library defaults to {_DEFAULT_VERSION}. "
                f"A newer API version is available — update "
                f"GOOGLE_ADS_API_VERSION in ads/client.py when ready to migrate."
            )
    except ImportError:
        pass

    def _ga4_failed(surface: str, e: Exception) -> None:
        parsed = _structured_error("health_check", e)
        status["ga4"] = "error"
        status[surface] = "error"
        status["ga4_error"] = parsed["error"]
        if "hint" in parsed:
            status["ga4_hint"] = parsed["hint"]
        if "auth_error" in parsed:
            status["ga4_auth_error"] = parsed["auth_error"]
        if "details" in parsed:
            status["ga4_error_details"] = parsed["details"]

    # Two surfaces: the Admin API lists properties, the Data API serves every
    # report. A project can have one enabled and not the other, so "ok" means
    # both answered.
    try:
        from trackproof.ga4.reports import get_account_summaries as _ga4_test

        result = _ga4_test(current_config())
        status["ga4_admin"] = "ok"
        status["ga4_properties"] = result.get("total_properties", 0)
    except Exception as e:
        _ga4_failed("ga4_admin", e)
    else:
        from trackproof.ga4.reports import first_property, probe_data_api

        prop = current_config().ga4.property_id or first_property(result)
        if not prop:
            status["ga4"] = "ok"
            status["ga4_data"] = "not_checked"
        else:
            try:
                probe_data_api(current_config(), prop)
                status["ga4"] = "ok"
                status["ga4_data"] = "ok"
            except Exception as e:
                _ga4_failed("ga4_data", e)

    try:
        from trackproof.ads.gaql import execute_query

        # Minimal probe — one row is enough to confirm OAuth, developer token,
        # and API reachability. We deliberately avoid enumerating customer_client
        # here: on large MCCs (100+ accounts) that call can take multiple seconds
        # and its size/latency is the likely culprit when the MCP host kills the
        # connection shortly after health_check. Call list_accounts explicitly
        # if a count or listing is actually needed.
        mcc_id = current_config().ads.login_customer_id or current_config().ads.customer_id
        execute_query(
            current_config(),
            mcc_id,
            "SELECT customer.id, customer.descriptive_name FROM customer LIMIT 1",
        )
        status["ads"] = "ok"
    except Exception as e:
        parsed = _structured_error("health_check", e)
        status["ads"] = "error"
        status["ads_error"] = parsed["error"]
        if "hint" in parsed:
            status["ads_hint"] = parsed["hint"]
        if "auth_error" in parsed:
            status["ads_auth_error"] = parsed["auth_error"]
        if "details" in parsed:
            status["ads_error_details"] = parsed["details"]

    reddit_cfg = current_config().reddit
    if _reddit_configured(current_config()):
        try:
            from trackproof.reddit.client import data_of, reddit_get

            me = data_of(reddit_get(current_config(), "me"))
            status["reddit"] = "ok"
            status["reddit_username"] = me.get("reddit_username")
            status["reddit_ad_account_id"] = reddit_cfg.ad_account_id or None
        except Exception as e:
            parsed = _structured_error("health_check", e)
            status["reddit"] = "error"
            status["reddit_error"] = parsed["error"]
            if "hint" in parsed:
                status["reddit_hint"] = parsed["hint"]
            if "auth_error" in parsed:
                status["reddit_auth_error"] = parsed["auth_error"]
    else:
        status["reddit"] = "not_configured"

    ms_cfg = current_config().microsoft_ads
    if _microsoft_ads_configured():
        try:
            from trackproof.microsoft_ads.read import account_meta as ms_account_meta

            if ms_cfg.ad_account_id:
                meta = ms_account_meta(current_config(), "", fresh=True)
                status["microsoft_ads"] = "ok"
                status["microsoft_ads_account"] = meta["ad_account_id"]
                status["microsoft_ads_account_name"] = meta["name"]
                status["microsoft_ads_account_status"] = meta["status"]
            else:
                from trackproof.microsoft_ads.client import ms_request

                ms_request(current_config(), "customer", "User/Query", {"UserId": None})
                status["microsoft_ads"] = "ok"
                status["microsoft_ads_note"] = (
                    "Signed in; set microsoft_ads.ad_account_id (see list_microsoft_ads_accounts)."
                )
        except Exception as e:
            parsed = _structured_error("health_check", e)
            status["microsoft_ads"] = "error"
            status["microsoft_ads_error"] = parsed["error"]
            if "hint" in parsed:
                status["microsoft_ads_hint"] = parsed["hint"]
            if "auth_error" in parsed:
                status["microsoft_ads_auth_error"] = parsed["auth_error"]
    elif "list_microsoft_ads_accounts" in _offered_tool_names():
        # Only where its tools are offered; a server that hid it says so
        # under hidden_toolsets.
        status["microsoft_ads"] = "not_configured"

    li_cfg = current_config().linkedin_ads
    if _linkedin_ads_configured():
        try:
            if li_cfg.ad_account_id:
                from trackproof.linkedin_ads.read import account_meta as li_account_meta

                meta = li_account_meta(current_config(), "")
                status["linkedin_ads"] = "ok"
                status["linkedin_ads_account"] = meta["ad_account_id"]
                status["linkedin_ads_account_name"] = meta["name"]
                status["linkedin_ads_account_status"] = meta["status"]
            else:
                from trackproof.linkedin_ads.client import li_get

                li_get(current_config(), "adAccountUsers", {"q": "authenticatedUser", "count": 1})
                status["linkedin_ads"] = "ok"
                status["linkedin_ads_note"] = (
                    "Signed in; set linkedin_ads.ad_account_id (see list_linkedin_ad_accounts)."
                )
        except Exception as e:
            parsed = _structured_error("health_check", e)
            status["linkedin_ads"] = "error"
            status["linkedin_ads_error"] = parsed["error"]
            if "hint" in parsed:
                status["linkedin_ads_hint"] = parsed["hint"]
            if "auth_error" in parsed:
                status["linkedin_ads_auth_error"] = parsed["auth_error"]
    elif "list_linkedin_ad_accounts" in _offered_tool_names():
        status["linkedin_ads"] = "not_configured"

    if _meta_ads_configured():
        try:
            from trackproof.meta_ads.read import health as meta_health

            status["meta_ads"] = "ok"
            status.update(meta_health(current_config()))
            if not status.get("meta_ads_account"):
                status["meta_ads_note"] = (
                    "Token works; set meta_ads.ad_account_id (see list_meta_ad_accounts)."
                )
        except Exception as e:
            parsed = _structured_error("health_check", e)
            status["meta_ads"] = "error"
            status["meta_ads_error"] = parsed["error"]
            if "hint" in parsed:
                status["meta_ads_hint"] = parsed["hint"]
            if "auth_error" in parsed:
                status["meta_ads_auth_error"] = parsed["auth_error"]
    elif "list_meta_ad_accounts" in _offered_tool_names():
        status["meta_ads"] = "not_configured"

    # Config sanity: report missing core settings as warnings, not errors.
    warnings: list[str] = []
    if not cfg.ga4.property_id and not cfg.ads.customer_id:
        warnings.append(
            "No GA4 property or Google Ads customer id is configured. Run `trackproof init`."
        )
    if bool(cfg.gtm.account_id) != bool(cfg.gtm.container_id):
        warnings.append("gtm.account_id and gtm.container_id should be set together.")
    if warnings:
        status["config_warnings"] = warnings

    def _surface_error(surface: str, exc: Exception) -> None:
        parsed = _structured_error("health_check", exc)
        status[surface] = "error"
        status[f"{surface}_error"] = parsed["error"]
        if "hint" in parsed:
            status[f"{surface}_hint"] = parsed["hint"]
        if "auth_error" in parsed:
            status[f"{surface}_auth_error"] = parsed["auth_error"]

    if cfg.gsc.site_url:
        try:
            from trackproof.gsc.reports import list_gsc_sites

            list_gsc_sites(cfg)
            status["gsc"] = "ok"
        except Exception as e:  # noqa: BLE001
            _surface_error("gsc", e)
    else:
        status["gsc"] = "not_configured"

    if cfg.gtm.account_id and cfg.gtm.container_id:
        try:
            from trackproof.gtm.read import get_live_container

            get_live_container(cfg, account_id=cfg.gtm.account_id, container_id=cfg.gtm.container_id)
            status["gtm"] = "ok"
        except Exception as e:  # noqa: BLE001
            _surface_error("gtm", e)
    else:
        status["gtm"] = "not_configured"

    if cfg.merchant.account_id:
        try:
            from trackproof.merchant.read import list_merchant_accounts

            payload = list_merchant_accounts(cfg)
            if isinstance(payload, dict) and payload.get("error"):
                status["merchant"] = "error"
                status["merchant_error"] = payload["error"]
                if payload.get("hint"):
                    status["merchant_hint"] = payload["hint"]
            else:
                status["merchant"] = "ok"
        except Exception as e:  # noqa: BLE001
            _surface_error("merchant", e)
    else:
        status["merchant"] = "not_configured"

    # PageSpeed works keyless with a low quota; a key only raises the quota,
    # so no network call is needed to report it.
    status["pagespeed"] = "configured" if cfg.pagespeed.api_key else "keyless"

    try:
        from trackproof.views import prefab_installed, views_enabled

        if views_enabled():
            status["views"] = "enabled"
        elif cfg.views.enabled and not prefab_installed():
            status["views"] = "missing_dependency"
        else:
            status["views"] = "disabled"
    except Exception:  # noqa: BLE001
        status["views"] = "unknown"

    failing = sorted(
        key for key, value in status.items()
        if isinstance(value, str) and value == "error" and not key.endswith("_error")
    )
    status["status"] = "degraded" if failing else "ok"
    if failing:
        status["failing_services"] = failing

    if status["ga4"] == "error" or status["ads"] == "error":
        if status.get("ads_hint"):
            status["hint"] = status["ads_hint"]
        elif status.get("ga4_hint"):
            status["hint"] = status["ga4_hint"]
    elif status.get("reddit") == "error" and status.get("reddit_hint"):
        status["hint"] = status["reddit_hint"]
    elif failing:
        for surface in failing:
            if status.get(f"{surface}_hint"):
                status["hint"] = status[f"{surface}_hint"]
                break

    if _HIDDEN_TAGS:
        status["hidden_toolsets"] = {
            toolset: _PLATFORM_SETUP[toolset][1]
            for toolset in sorted(_HIDDEN_TAGS)
        }
        status["hidden_toolsets_note"] = (
            "These platforms are not set up, so their tools are hidden. Set one "
            "up as described, then restart the TrackProof MCP server to get its tools."
        )

    status["trackproof_version"] = _trackproof_version()
    status["tools_offered"] = _offered_tool_names()
    status["tools_note"] = (
        "These are the tools this TrackProof server offers to you. If one of "
        "them is missing from your own tool list, your app is showing a "
        "cached list from an earlier version: ask the user to refresh the "
        "TrackProof connection (claude.ai: Settings → Connectors → TrackProof; "
        "Perplexity: remove and add the connector again; coding agents: "
        "reconnect the MCP server or start a new session). ChatGPT is "
        "different: its TrackProof plugin offers the tools OpenAI has published, "
        "and OpenAI checks for new ones about once a day, so refreshing does "
        "not help there; say the tool is not available in ChatGPT yet and "
        "works in the other apps."
    )
    return status


def _trackproof_version() -> str:
    from importlib.metadata import PackageNotFoundError, version

    try:
        return version("trackproof")
    except PackageNotFoundError:
        return "unknown"


def _offered_tool_names() -> list[str]:
    """The tools the current caller sees in tools/list: enabled by
    TRACKPROOF_TOOLSETS, then narrowed by the runtime's visibility hook."""
    from trackproof.runtime import tool_visibility

    tools = {
        name: tags
        for name, tags in _TOOL_TAGS.items()
        if (_ENABLED_TAGS is None or tags & _ENABLED_TAGS) and not tags & _HIDDEN_TAGS
    }
    hook = tool_visibility()
    names = hook(tools) if hook is not None else tools
    return sorted(names)


# ---------------------------------------------------------------------------
# GA4 Read Tools
# ---------------------------------------------------------------------------
from trackproof.tools import ga4 as _ga4
globals().update(_ga4.register(_tool, _safe))

# ---------------------------------------------------------------------------
# Google Search Console Read Tools
# ---------------------------------------------------------------------------
from trackproof.tools import gsc as _gsc
globals().update(_gsc.register(_tool, _safe))

# ---------------------------------------------------------------------------
# Google Ads Read Tools
# ---------------------------------------------------------------------------
from trackproof.tools import ads_read as _ads_read
globals().update(_ads_read.register(_tool, _safe))

# ---------------------------------------------------------------------------
# Cross-Reference Tools (GA4 + Ads Combined)
# ---------------------------------------------------------------------------
from trackproof.tools import cross_reference as _cross_reference
globals().update(_cross_reference.register(_tool, _safe))
audit_ga4_property = globals()["audit_ga4_property"]
attribution_check = globals()["attribution_check"]
check_key_event_imports = globals()["check_key_event_imports"]
audit_event_coverage = globals()["audit_event_coverage"]
consent_mode_check = globals()["consent_mode_check"]

# ---------------------------------------------------------------------------
# Google Tag Manager — writes (opt-in: gtm.write_enabled)
# ---------------------------------------------------------------------------
from trackproof.tools import gtm as _gtm
globals().update(_gtm.register(_tool, _safe))

# ---------------------------------------------------------------------------
# Google Ads Write Tools (Safety Layer)
# ---------------------------------------------------------------------------
from trackproof.tools import ads_write as _ads_write
globals().update(_ads_write.register(_tool, _safe))

# ---------------------------------------------------------------------------
# Image uploads
# ---------------------------------------------------------------------------
# Images without a public URL reach TrackProof through the upload card (apps with
# MCP Apps) or an upload link (every other app). Tools then take the
# upload id: draft_image_assets(upload_ids=...), draft_microsoft_image_extension(upload_ids=...),
# upload:<id> for Reddit.


@_tool(
    title="Upload images",
    annotations=_READONLY,
    tags={"core"},
    meta={"ui": {"resourceUri": UPLOAD_CARD_URI}},
)
@_safe
def upload_images() -> dict:
    """Let the user upload images (PNG, JPEG, GIF up to 5 MB) for ad assets.

    For images without a public URL, such as a file on the user's computer
    or an image attached in the chat. An attached image cannot reach a tool,
    so the user drops the same file on the card. Apps that show TrackProof's
    cards display an upload card where the user drops the files; the card
    then posts the upload ids into the chat. In other apps the result
    carries an upload link for the user (or a coding agent, with curl).
    Uploads expire after a day. The ids go into upload_ids of
    draft_image_assets, or as "upload:<id>" into the image fields of
    draft_reddit_ad. Returns the current uploads and how to add more.
    """
    return _upload_tool_result("image")


def _upload_tool_result(kind: str):
    """The upload card (with its code) or the upload link, for ``kind``."""
    from trackproof.uploads import upload_instructions

    shows_cards = client_shows_cards()
    result = upload_instructions(shows_cards, kind)
    if not shows_cards:
        return result
    from fastmcp.tools import ToolResult
    from mcp.types import TextContent

    from trackproof.safety.approval import UPLOAD_META_KEY, upload_code

    # The card sends this code with every file (see store_image_upload).
    return ToolResult(
        content=[TextContent(type="text", text=json.dumps(result, default=str))],
        structured_content=result,
        meta={UPLOAD_META_KEY: {"code": upload_code(kind=kind)}},
    )


@_tool(
    title="Upload a conversion CSV",
    annotations=_READONLY,
    tags={"ads"},
    meta={"ui": {"resourceUri": UPLOAD_CARD_URI}},
)
@_safe
def upload_conversion_csv() -> dict:
    """Let the user upload a conversion CSV for an offline conversion upload.

    For the CSV behind draft_upload_call_conversions or
    draft_upload_enhanced_conversions_for_leads when the file is not on the
    machine running TrackProof. Apps that show TrackProof's cards display an
    upload card where the user drops the .csv file; the card then posts the
    upload id into the chat. Other apps can pass a local csv_path to the
    draft tools. The file holds personal data (phone numbers, emails), so it
    is kept for two hours at most and deleted as soon as a draft has read it.
    Returns the CSV uploads waiting to be used and how to add one.
    """
    return _upload_tool_result("csv")


@_tool(
    title="Store an uploaded image",
    annotations=_WRITE,
    tags={"core"},
    meta={"ui": {"resourceUri": UPLOAD_CARD_URI, "visibility": ["app"]}},
)
@_safe
def store_image_upload(name: str, data_base64: str, code: str = "", kind: str = "image") -> dict:
    """Store a file dropped on the TrackProof upload card.

    Called only by the upload card; AI apps keep this tool out of the
    model's tool list. Returns the upload's id, type and size (dimensions
    for images, lines for CSVs).

    Args:
        name: The file name, used for the asset name.
        data_base64: The file content, base64-encoded.
        code: The upload card's code from upload_images or
            upload_conversion_csv.
        kind: "image" (default) or "csv" for a conversion CSV.
    """
    import base64
    import binascii

    from trackproof.safety.approval import upload_code_valid
    from trackproof.uploads import KINDS, UploadError, current_tenant, get_upload_store

    if kind not in KINDS:
        return {"error": f"unknown upload kind '{kind}'"}
    if not upload_code_valid(code, kind=kind):
        raise ValueError("store_image_upload requires the upload card's code for this kind.")
    try:
        data = base64.b64decode(data_base64, validate=True)
    except (binascii.Error, ValueError):
        return {"error": "The file did not arrive intact; upload it again."}
    try:
        upload = get_upload_store().put(current_tenant(), name, data, kind=kind)
    except UploadError as exc:
        return {"error": f"{name}: {exc}"}
    return {"status": "UPLOADED", **upload.summary()}


@_tool(title="List uploads", annotations=_LOCAL_READONLY, tags={"core"})
@_safe
def list_uploads() -> dict:
    """List the files the user uploaded to TrackProof that have not expired.

    Returns each upload's upload_id, kind (image or csv), name, type, size,
    dimensions (images) or lines (CSVs) and hours until it expires: images
    last a day, conversion CSVs two hours or until a draft reads them. The
    ids of files the user sent through an upload link show up here.
    """
    from trackproof.uploads import current_tenant, get_upload_store

    uploads = [u.summary() for u in get_upload_store().list(current_tenant())]
    return {
        "uploads": uploads,
        "usage": (
            "draft_image_assets(upload_ids=[...]) for Google Ads; "
            "draft_microsoft_image_extension(upload_ids=[...]) for Microsoft Advertising; "
            "CSV uploads: upload_id in "
            "draft_upload_call_conversions or draft_upload_enhanced_conversions_for_leads."
        ),
    }


# ---------------------------------------------------------------------------
# Reddit Ads Tools
# ---------------------------------------------------------------------------
from trackproof.tools import reddit as _reddit
globals().update(_reddit.register(_tool, _safe))

# ---------------------------------------------------------------------------
# LinkedIn Ads Tools
# ---------------------------------------------------------------------------
from trackproof.tools import linkedin as _linkedin
globals().update(_linkedin.register(_tool, _safe))
_linkedin_ads_configured = _linkedin._linkedin_ads_configured

# ---------------------------------------------------------------------------
# Meta Ads Tools
# ---------------------------------------------------------------------------
from trackproof.tools import meta as _meta
globals().update(_meta.register(_tool, _safe))
_meta_ads_set_up = _meta._meta_ads_set_up
_meta_ads_configured = _meta._meta_ads_configured

# ---------------------------------------------------------------------------
# Microsoft Advertising Tools
# ---------------------------------------------------------------------------
from trackproof.tools import microsoft as _microsoft
globals().update(_microsoft.register(_tool, _safe))
_microsoft_ads_configured = _microsoft._microsoft_ads_configured

# ---------------------------------------------------------------------------
# Tracking Tools
# ---------------------------------------------------------------------------
from trackproof.tools import tracking as _tracking
globals().update(_tracking.register(_tool, _safe))
validate_tracking = globals()["validate_tracking"]

# ---------------------------------------------------------------------------
# Planning Tools
# ---------------------------------------------------------------------------
from trackproof.tools import planning as _planning
globals().update(_planning.register(_tool, _safe))

# ---------------------------------------------------------------------------
# Google Ads — Brand Tools
# ---------------------------------------------------------------------------
from trackproof.tools import brand as _brand
globals().update(_brand.register(_tool, _safe))

# ---------------------------------------------------------------------------
# Optional local-only debug tools (not shipped in git).
# ---------------------------------------------------------------------------
# Activated by ``TRACKPROOF_DEBUG_TOOLS=1``. The module file is .gitignored and
# only present on developer machines doing MCP-host stress testing.

import os as _os  # noqa: E402

if _os.getenv("TRACKPROOF_DEBUG_TOOLS", "").lower() in ("1", "true", "yes", "on"):
    try:
        from trackproof import _debug_tools  # noqa: F401
    except ImportError:
        # _debug_tools.py is intentionally absent in released builds.
        pass


@_tool(title="Tracking audit", annotations=_READONLY, tags={"tracking"}, output_schema=_TRACKING_AUDIT_SCHEMA)
@_safe
def run_tracking_audit(
    date_range_start: str = "",
    date_range_end: str = "",
    customer_id: str = "",
    property_id: str = "",
    conversion_events: _StrListOpt = None,
    expected_events: _StrListOpt = None,
    gtm_account_id: str = "",
    gtm_container_id: str = "",
    url: str = "",
    code_path: str = "",
    html: str = "",
) -> dict:
    """Run one scored tracking audit across Ads, GA4, GTM and consent, with next steps.

    Combines attribution_check, audit_ga4_property, check_key_event_imports,
    validate_tracking (when expected_events are given), audit_event_coverage
    (when expected_events + GTM ids are given) and consent_mode_check (when
    html, url or code_path is given). Sections that cannot run without
    credentials or inputs are reported as skipped, never hidden. Returns a
    0-100 score, status (healthy/warning/critical), normalised findings,
    next_steps and every raw section. Export with render_markdown/render_html
    or the `trackproof audit --html/--json` CLI.

    Args:
        date_range_start: Start date "YYYY-MM-DD" (default last 30 days).
        date_range_end: End date "YYYY-MM-DD" (inclusive).
        customer_id: Google Ads customer ID (defaults to config).
        property_id: GA4 property "properties/123" (defaults to config).
        conversion_events: GA4 event names to compare on the Ads side.
        expected_events: Event names found in the site codebase.
        gtm_account_id: GTM account id for audit_event_coverage.
        gtm_container_id: GTM container id for audit_event_coverage.
        url: Public page URL for the consent check.
        code_path: Local folder/file for the consent check.
        html: Raw HTML snippet for the consent check.
    """
    from trackproof.audit_report import build_report

    sections: dict = {}

    def _capture(name: str, fn) -> None:
        try:
            sections[name] = fn()
        except Exception as exc:  # noqa: BLE001
            sections[name] = {"error": str(exc)}

    _capture("attribution", lambda: attribution_check(
        date_range_start=date_range_start, date_range_end=date_range_end,
        customer_id=customer_id, property_id=property_id, conversion_events=conversion_events,
    ))
    _capture("ga4_property", lambda: audit_ga4_property(property_id=property_id))
    _capture("key_event_imports", lambda: check_key_event_imports(
        date_range_start=date_range_start, date_range_end=date_range_end,
        customer_id=customer_id, property_id=property_id,
    ))
    if expected_events:
        _capture("tracking_events", lambda: validate_tracking(
            expected_events=expected_events, property_id=property_id,
        ))
    if expected_events and gtm_account_id and gtm_container_id:
        _capture("event_coverage", lambda: audit_event_coverage(
            expected_events=expected_events, gtm_account_id=gtm_account_id,
            gtm_container_id=gtm_container_id, property_id=property_id,
        ))
    if html or url or code_path:
        _capture("consent", lambda: consent_mode_check(html=html, url=url, code_path=code_path))

    return build_report(sections, extra_context={
        "customer_id": customer_id, "property_id": property_id,
        "date_range_start": date_range_start, "date_range_end": date_range_end,
    })


def _apply_toolsets_env() -> None:
    """Expose only the toolsets named in ``TRACKPROOF_TOOLSETS`` (comma-separated).

    Unset/empty = the full catalog. Core tools (health_check,
    confirm_and_apply) survive every selection. A smaller tools/list costs
    less context in MCP clients that load all tool schemas upfront. Besides
    the toolsets, the ads subsets (ads:read, ads:write, ads:plan) narrow
    Google Ads further; ads:write brings ads:read along, because a draft
    needs the reads first (IDs, bidding strategy).
    """
    raw = _os.getenv("TRACKPROOF_TOOLSETS", "").strip()
    if not raw:
        return
    requested = {part.strip().lower() for part in raw.split(",") if part.strip()}
    unknown = sorted(requested - set(TOOLSETS) - set(ADS_SUBSETS))
    if unknown:
        raise ValueError(
            f"TRACKPROOF_TOOLSETS names unknown toolset(s): {', '.join(unknown)}. "
            f"Valid toolsets: {', '.join([*TOOLSETS, *ADS_SUBSETS])}. "
            "Example: TRACKPROOF_TOOLSETS=ads,ga4 or TRACKPROOF_TOOLSETS=ads:read,ga4"
        )
    if "ads:write" in requested:
        requested.add("ads:read")
    if "audit" in requested:
        requested.discard("audit")
        requested |= {"tracking", "gtm", "ga4", "gsc", "web"}
    global _ENABLED_TAGS
    _ENABLED_TAGS = requested | {"core"}
    mcp.enable(tags=_ENABLED_TAGS, only=True)


_apply_toolsets_env()


def _reddit_configured(config) -> bool:
    return bool(config.reddit.client_id or config.reddit.ad_account_id)


# Platforms whose tools a local server hides until they are set up, so a
# setup without them doesn't carry their tool schemas into every session:
# toolset -> (is it set up in this config?, how to set it up). Google is not
# listed: it can sign in through Application Default Credentials with
# nothing in the config, so "not set up" can't be told from the config alone.
_PLATFORM_SETUP: dict[str, tuple[Callable, str]] = {
    "reddit": (
        _reddit_configured,
        "Reddit Ads: run `trackproof init` and complete the Reddit Ads step.",
    ),
    "linkedin_ads": (
        lambda config: bool(config.linkedin_ads.client_id),
        "LinkedIn Ads: add a `linkedin_ads` section with your LinkedIn app's client_id and "
        "client_secret to the config (see config.yaml.example), then run `trackproof linkedin-login`.",
    ),
    "meta_ads": (
        _meta_ads_set_up,
        "Meta Ads: run `trackproof meta-login` and paste an access token with the ads_read permission, "
        "then set meta_ads.ad_account_id in the config (see config.yaml.example).",
    ),
    "microsoft_ads": (
        lambda config: bool(config.microsoft_ads.developer_token or config.microsoft_ads.client_id),
        "Microsoft Advertising: add a `microsoft_ads` section with your developer token and "
        "Entra app's client_id to the config (see config.yaml.example), then run "
        "`trackproof microsoft-login`.",
    ),
    "gsc": (
        lambda config: bool(config.gsc.site_url),
        "Search Console: pin gsc.site_url in ~/.trackproof/config.yaml (or pass site_url per call after "
        "selecting it with TRACKPROOF_TOOLSETS=gsc).",
    ),
    "gtm": (
        lambda config: bool(config.gtm.account_id and config.gtm.container_id),
        "Tag Manager: pin gtm.account_id and gtm.container_id in ~/.trackproof/config.yaml (or pass them "
        "per call after selecting it with TRACKPROOF_TOOLSETS=gtm).",
    ),
    "merchant": (
        lambda config: bool(config.merchant.account_id),
        "Merchant Center: set merchant.account_id in ~/.trackproof/config.yaml (or pass account_id per "
        "call after selecting it with TRACKPROOF_TOOLSETS=merchant).",
    ),
}


def hide_unconfigured_platforms(config) -> list[str]:
    """Hide the tools of every platform this config doesn't set up.

    Called by the local entry point (``trackproof``), never on import: an
    embedding server decides per request which tools to show, and has no
    single config to judge by. An explicit TRACKPROOF_TOOLSETS selection is left
    alone, so naming a platform there still shows its tools (health_check
    then reports it as not configured). Returns the hidden toolsets.
    """
    if _ENABLED_TAGS is not None:
        return []
    hidden = sorted(
        toolset
        for toolset, (configured, _how) in _PLATFORM_SETUP.items()
        if not configured(config)
    )
    if hidden:
        _HIDDEN_TAGS.update(hidden)
        # A later visibility rule wins over the TRACKPROOF_TOOLSETS allowlist.
        mcp.disable(tags=set(hidden))
    return hidden

"""Shared annotation presets, list aliases and registration helper for tool modules."""

from __future__ import annotations

import json
from typing import Annotated, Any, Callable

from mcp.types import ToolAnnotations
from pydantic import BeforeValidator


# openWorldHint: every tool talks to an external service (Google, Reddit,
# a live web page), which directories such as ChatGPT's require to be said.
_READONLY = ToolAnnotations(read_only_hint=True, destructive_hint=False, idempotent_hint=True, open_world_hint=True)
_WRITE = ToolAnnotations(read_only_hint=False, destructive_hint=False, idempotent_hint=False, open_world_hint=True)
_DESTRUCTIVE = ToolAnnotations(read_only_hint=False, destructive_hint=True, idempotent_hint=False, open_world_hint=True)
_LOCAL_READONLY = ToolAnnotations(read_only_hint=True, destructive_hint=False, idempotent_hint=True, open_world_hint=False)
_LOCAL_WRITE = ToolAnnotations(read_only_hint=False, destructive_hint=False, idempotent_hint=False, open_world_hint=False)


def _coerce_json_string_to_list(value):
    """Decode a JSON-array-shaped string into a native list.

    Some MCP clients (Cowork at the time of writing — see issue #28)
    serialize list-typed tool arguments as JSON-encoded strings rather
    than native arrays. Pydantic v2 rejects those calls with
    ``Input should be a valid list`` because string→list isn't a default
    coercion. This validator detects the pattern (``"[...]"``) and decodes
    it to an actual list so the standard list validator can proceed.

    Anything that isn't a JSON-encoded list passes through untouched —
    so legitimate native arrays and ``None`` are unaffected. The fix is
    invisible to the JSON schema (``Annotated`` metadata isn't included
    in schema generation), so well-behaved clients keep sending arrays.
    """
    if isinstance(value, str):
        try:
            decoded = json.loads(value)
        except (json.JSONDecodeError, ValueError):
            return value
        if isinstance(decoded, list):
            return decoded
    return value


# JSON-string-tolerant list aliases. Applied to every tool parameter that
# accepts a list so the server works equally well against clients that
# send native arrays and clients that pre-serialize them as JSON strings.
_StrList = Annotated[list[str], BeforeValidator(_coerce_json_string_to_list)]
_StrListOpt = Annotated[
    list[str] | None, BeforeValidator(_coerce_json_string_to_list)
]
_DictList = Annotated[list[dict], BeforeValidator(_coerce_json_string_to_list)]
_DictListOpt = Annotated[
    list[dict] | None, BeforeValidator(_coerce_json_string_to_list)
]
_StrOrDictList = Annotated[
    list[str | dict], BeforeValidator(_coerce_json_string_to_list)
]
_StrOrDictListOpt = Annotated[
    list[str | dict] | None, BeforeValidator(_coerce_json_string_to_list)
]


def _gtm_defaults(account_id: str, container_id: str) -> tuple[str, str]:
    """Fall back to configured GTM defaults when ids are omitted."""
    from trackproof import server

    cfg = server.current_config().gtm
    account_id = account_id or cfg.account_id
    container_id = container_id or cfg.container_id
    if not account_id or not container_id:
        from trackproof.runtime import default_setting_hint

        raise ValueError(
            "gtm_account_id and gtm_container_id are required: pass them "
            "explicitly (see list_gtm_accounts / list_gtm_containers) or "
            + default_setting_hint("gtm.account_id / gtm.container_id")
            + "."
        )
    return account_id, container_id


class PendingTools:
    """Collect decorated tool functions so a module can be registered later.

    Tool modules define their functions with the usual ``@_tool`` / ``@_safe``
    order. The real decorators live on the server; these shims only record
    each function and its registration options, and :meth:`register` applies
    the real decorators when the server imports the module.
    """

    def __init__(self) -> None:
        self._pending: list[tuple[Callable[..., Any], dict[str, Any]]] = []

    def tool(self, *, title: str, annotations: ToolAnnotations, tags: set[str], **kwargs: Any):
        def deco(fn: Callable[..., Any]) -> Callable[..., Any]:
            self._pending.append(
                (fn, {"title": title, "annotations": annotations, "tags": tags, **kwargs})
            )
            return fn

        return deco

    def safe(self, fn: Callable[..., Any]) -> Callable[..., Any]:
        return fn

    def register(self, register_tool: Callable[..., Any], safe: Callable[..., Any]) -> dict[str, Any]:
        wrapped: dict[str, Any] = {}
        for fn, options in self._pending:
            registered = register_tool(**options)(safe(fn))
            wrapped[fn.__name__] = registered
        return wrapped

"""Missing-default errors point to where the user can actually fix them."""

from trackproof import runtime
from trackproof.config import TrackProofConfig


def test_hint_names_the_config_key():
    hint = runtime.default_setting_hint("gsc.site_url")
    assert "gsc.site_url" in hint and "config.yaml" in hint


def test_search_console_without_a_site_points_at_the_config():
    from trackproof.gsc.reports import run_gsc_report

    result = run_gsc_report(TrackProofConfig(), site_url="")

    assert "list_gsc_sites" in result["error"]
    assert "config.yaml" in result["error"]


def test_reddit_without_an_account_points_at_the_config():
    from trackproof.reddit.read import resolve_account

    try:
        resolve_account(TrackProofConfig(), "")
    except ValueError as exc:
        message = str(exc)
    else:  # pragma: no cover
        raise AssertionError("resolve_account should reject an empty account")
    assert "in the config" in message

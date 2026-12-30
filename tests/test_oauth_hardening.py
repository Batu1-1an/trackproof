"""OAuth hardening: LinkedIn PKCE, state-bound headless flows."""

from __future__ import annotations

from urllib.parse import parse_qs, urlparse

from trackproof.linkedin_ads import auth as li_auth


def test_linkedin_authorize_url_carries_pkce_s256_challenge():
    verifier = "v" * 64
    challenge = li_auth._challenge(verifier)
    url = li_auth.authorize_url("cid", state="s1", redirect_uri="http://localhost:8123/callback", code_challenge=challenge)
    query = parse_qs(urlparse(url).query)
    assert query["code_challenge"] == [challenge]
    assert query["code_challenge_method"] == ["S256"]
    assert query["state"] == ["s1"]


def test_linkedin_authorize_url_without_challenge_omits_pkce():
    url = li_auth.authorize_url("cid", state="s1", redirect_uri="http://localhost:8123/callback")
    query = parse_qs(urlparse(url).query)
    assert "code_challenge" not in query


def test_linkedin_exchange_sends_code_verifier(monkeypatch):
    seen = {}

    def fake_post(url, form):
        seen.update(form)
        return 200, {"access_token": "tok", "expires_in": 3600, "scope": li_auth.SCOPE}

    monkeypatch.setattr(li_auth, "_post_form", fake_post)
    result = li_auth.exchange_code(
        "cid", "secret", code="abc", redirect_uri="http://localhost:8123/callback", code_verifier="verifier123",
    )
    assert seen["code_verifier"] == "verifier123"
    assert result["access_token"] == "tok"


def test_linkedin_browser_login_uses_pkce(monkeypatch, tmp_path):
    from trackproof.config import LinkedInAdsConfig, TrackProofConfig

    captured = {}

    def fake_authorize(client_id, *, state, redirect_uri, code_challenge=""):
        captured["challenge"] = code_challenge
        return "https://www.linkedin.com/oauth/v2/authorization?state=" + state

    def fake_exchange(client_id, client_secret, *, code, redirect_uri, code_verifier=""):
        captured["verifier"] = code_verifier
        return {
            "access_token": "tok", "expires_at": 9e9, "refresh_token": "r",
            "refresh_expires_at": 9e9, "scope": li_auth.SCOPE,
        }

    monkeypatch.setattr(li_auth, "authorize_url", fake_authorize)
    monkeypatch.setattr(li_auth, "exchange_code", fake_exchange)
    monkeypatch.setattr(li_auth, "write_token_file", lambda *a, **k: None)
    monkeypatch.setattr(li_auth, "reset_credentials_cache", lambda: None)
    monkeypatch.setattr(li_auth, "_token_path", lambda cfg: tmp_path / "li.json")

    def fake_listen(uri, expected_state):
        return {"code": "the-code", "state": expected_state}

    cfg = TrackProofConfig(linkedin_ads=LinkedInAdsConfig(client_id="cid", client_secret="sec", ad_account_id="1"))
    li_auth.browser_login(cfg, say=lambda *_: None, open_browser=lambda *_: None, listen=fake_listen)
    assert captured["challenge"] == li_auth._challenge(captured["verifier"])
    assert 43 <= len(captured["verifier"]) <= 128

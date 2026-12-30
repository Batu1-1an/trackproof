"""Consent Mode diagnostics: parsing defaults/updates and finding real gaps."""

from __future__ import annotations

from trackproof.consent_audit import consent_mode_check

GOOD = """
<script>gtag('consent', 'default', {ad_storage:'denied', analytics_storage:'denied', ad_user_data:'denied', ad_personalization:'denied'});</script>
<script>gtag('consent', 'update', {ad_storage:'granted', analytics_storage:'granted', ad_user_data:'granted', ad_personalization:'granted'});</script>
<script src="https://www.googletagmanager.com/gtag/js?id=G-1"></script>
<script src="/onetrust.js"></script>
"""


def test_good_consent_mode_setup_is_ok():
    result = consent_mode_check(html=GOOD)
    assert result["status"] == "ok"
    assert result["mode_guess"] == "advanced-like"
    assert result["consent_default"]["ad_user_data"] == "denied"
    assert "OneTrust" in result["cmp_detected"]


def test_missing_v2_signals_is_an_error():
    html = "<script>gtag('consent','default',{ad_storage:'denied',analytics_storage:'denied'});</script>"
    result = consent_mode_check(html=html)
    assert result["status"] == "error"
    ids = {f["id"] for f in result["findings"]}
    assert "missing-consent-v2-signals" in ids
    assert "no-consent-update" in ids


def test_gtm_without_consent_default_is_warned():
    html = '<script src="https://www.googletagmanager.com/gtm.js?id=GTM-ABC"></script>'
    result = consent_mode_check(html=html)
    assert result["mode_guess"] == "no-consent-code"
    assert result["status"] == "warning"
    assert any(f["id"] == "no-consent-code" for f in result["findings"])


def test_requires_exactly_one_source():
    assert "error" in consent_mode_check()
    assert "error" in consent_mode_check(html="x", url="https://example.com")


def test_scans_local_folder(tmp_path):
    (tmp_path / "index.html").write_text(GOOD, encoding="utf-8")
    result = consent_mode_check(code_path=str(tmp_path))
    assert result["source"] == "code_path"
    assert result["mode_guess"] == "advanced-like"

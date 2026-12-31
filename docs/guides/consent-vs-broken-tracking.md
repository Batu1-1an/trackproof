# Consent gap or broken tracking? A 10-minute triage

Conversion counts rarely match between Google Ads and GA4. Most mismatches are one of three things: a consent gap, an attribution difference, or broken tracking. Work in this order.

## 1. Check the ratio first

Compare Google Ads clicks with GA4 sessions from Google Ads (`google / cpc`).

- **Click:session ratio above ~0.8** — traffic is arriving; the problem is later in the funnel (conversion events, consent, or attribution).
- **Ratio below ~0.6** — sessions are missing. Check landing-page speed, redirects, auto-tagging and whether GA4 loads on the landing page at all.
- **Ratio near 1 but conversions missing** — look at consent and conversion setup, not traffic.

TrackProof's `landing_page_analysis` and `attribution_check` compute these numbers for you.

## 2. Consent Mode

In the EEA/UK, GA4 only counts conversions from consenting sessions unless Consent Mode v2 sends modeled/cookieless signals. Ads keeps counting all conversions, so Ads > GA4 is expected when consent is denied.

Run `consent_mode_check` with your page URL or source folder:

- Must-have default signals: `ad_storage`, `analytics_storage`, `ad_user_data`, `ad_personalization`.
- Must-have `gtag('consent', 'update', ...)` call fired by the CMP.
- Defaults should start denied for EEA/UK traffic.

If `attribution_check` labels the gap as a consent gap, fix consent before changing tags.

## 3. Key events and imports

Run `check_key_event_imports` and `audit_ga4_property`:

- Is the GA4 key event imported into Google Ads as a conversion action?
- Is it **primary** (usable for bidding) or only secondary?
- Does its count stay at zero while GA4 counts conversions? That points to auto-tagging or a broken link.
- Is data retention long enough for your reporting window?

## 4. Code vs live events

Run `validate_tracking` with the event names from your codebase and `audit_event_coverage` with your GTM container IDs. Missing events usually mean the tag never fires, the trigger is wrong, or the event is blocked before consent.

## 5. One scored report

`run_tracking_audit` runs the checks above and returns a 0-100 score, findings and next steps. Export it for a client:

```bash
trackproof audit --html report.html --url https://example.com
```

Run `trackproof demo --html demo.html` to see the report format without credentials.

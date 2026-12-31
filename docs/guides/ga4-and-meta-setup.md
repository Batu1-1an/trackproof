# GA4 and Meta Ads setup

TrackProof reads GA4 with the same Google OAuth token as Google Ads, and reads Meta Ads with a token you create in Meta's own tools. Neither setup needs the hosted dashboard; everything lives in `~/.trackproof/config.yaml` and local token files.

## GA4

1. Run `trackproof init` or `trackproof init --config <file>`. The wizard signs in with your Google Cloud OAuth client and lists the GA4 properties you can access. Pick a default property, or leave it empty and pass `property_id` to tools.
2. The property is stored as `ga4.property_id` (for example `properties/123456789`). A bare numeric ID is normalised to the `properties/` form by the config loader.
3. Verify the connection with `health_check` (`ga4` and `ga4_admin` should be `ok`), then call `get_account_summaries` to list properties and `run_ga4_report` for data.

Useful first checks:

- `audit_ga4_property` — data retention, key events and properties.
- `list_ga4_dimensions_and_metrics` — valid API dimension and metric names.
- `consent_mode_check` — Consent Mode v2 gaps on a URL, HTML snippet or local folder.

GA4 write tools (`draft_key_event`, annotations, audiences, custom definitions, conversion actions) follow the same preview → `confirm_and_apply` flow as Ads tools.

## Meta Ads (Facebook and Instagram)

Meta Ads is read-only and uses the Graph API. You need a Meta app and a token with the `ads_read` permission.

1. In Meta for Developers, create an app (or open an existing one) and note its **App ID** and **App secret**.
2. Create an access token with `ads_read` — a system user token from Meta Business Settings is long-lived; a user token works too.
3. Store the token with TrackProof:

   ```bash
   trackproof meta-login
   ```

   The token is written to `~/.trackproof/meta_token.json` with owner-only permissions.

4. Optionally set defaults in `~/.trackproof/config.yaml`:

   ```yaml
   meta_ads:
     ad_account_id: "act_1234567890"
     app_id: "your-app-id"
     app_secret: "your-app-secret"
     token_path: "~/.trackproof/meta_token.json"
   ```

   `app_id` and `app_secret` are optional. When present, TrackProof signs requests with `appsecret_proof` and can exchange a short-lived user token. `ad_account_id` can be passed per tool call instead.

5. Run `health_check` (look for `meta_ads: ok`) and then `list_meta_ad_accounts` to discover account IDs.

Read tools include `get_meta_campaigns`, `get_meta_ad_sets`, `get_meta_ads`, `get_meta_performance`, `get_meta_change_history`, `get_meta_conversion_setup`, `get_meta_audiences`, `search_meta_targeting`, `estimate_meta_audience` and `get_meta_recommendations`.

Meta tools stay hidden from `tools/list` until Meta is configured (`meta_ads.app_id`, `ad_account_id` or a stored token file). Check `hidden_toolsets` in `health_check` if they do not appear.

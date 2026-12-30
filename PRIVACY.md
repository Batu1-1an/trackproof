# Privacy Policy

**Last updated:** December 30, 2026

TrackProof is an open-source, self-hosted MCP server. It runs on your machine under your own credentials. The maintainer operates no backend, collects no telemetry, and receives no data from your installation. This policy explains what the software accesses, where it stores data, and when data leaves your machine. It exists because Google and other ad platforms require an accurate privacy policy for OAuth access.

## What TrackProof Accesses

You connect only the platforms you configure. When you authorize a platform, TrackProof may:

- **Google Analytics (GA4)** — read properties, reports, realtime data and event configurations (`analytics.readonly`); modify GA4 settings such as key events, audiences, annotations, custom definitions and data retention when you invoke the corresponding write tools (`analytics.edit`).
- **Google Ads** — read campaigns, ads, keywords, search terms, conversion actions and performance data; create and modify campaigns, ads, budgets, bids, keywords and assets when you approve a change (`adwords`).
- **Google Tag Manager** — read containers, tags, triggers and versions (`tagmanager.readonly`), plus opt-in writes when `gtm.write_enabled` is set and you approve them.
- **Google Search Console** — read properties, queries, sitemaps and URL inspection data (`webmasters.readonly`), plus opt-in writes when `gsc.write_enabled` is set and you approve them.
- **Merchant Center** — read feed health and account information (`content`).
- **Microsoft Advertising, Reddit Ads, LinkedIn Ads and Meta Ads** — read and manage ads only after you configure those platforms and sign in.

These permissions are requested through each platform's standard OAuth or token flow. You see the requested scopes before granting them. Google API data is used only to provide the features you invoke inside TrackProof, and is not sold, used for advertising, or used to train models. TrackProof's use of Google user data follows the Google API Services User Data Policy, including the Limited Use requirements.

## How Your Data Is Handled

- **Local execution.** TrackProof runs as an MCP server on your computer or server. There is no TrackProof cloud service or shared backend.
- **Credentials stay on your machine.** OAuth tokens and access tokens are stored in `~/.trackproof/` with owner-only permissions (for example `token.json`, `reddit_token.json`, `microsoft_token.json`, `linkedin_token.json`, `meta_token.json`). Client IDs and secrets you enter are stored in `~/.trackproof/config.yaml`, also owner-only. They are sent only to the platform that issued them when authenticating your requests.
- **No telemetry.** TrackProof does not collect usage analytics, crash reports or identifiers, and does not contact the maintainer.
- **Audit log.** Every tool operation, including dry runs and previews, is written to `~/.trackproof/audit.log` on your machine for your own review.
- **Uploads.** Images, videos and CSV lists you provide for a draft are stored locally under `~/.trackproof/uploads/` and are deleted when they expire (CSVs are intended to be deleted after two hours at the latest, media after their configured TTL) or when you remove them. They are sent only to the ad platform for the draft you are editing.
- **External images.** When you ask TrackProof to use an image URL, it fetches that URL directly from your machine.

## Your AI Client Receives Tool Results

TrackProof returns tool results to the MCP client you connect (for example Claude, ChatGPT, Cursor or Claude Code). That client sends the results to its AI model provider under that provider's own terms and privacy policy. Do not connect TrackProof to an AI client whose data handling you do not accept. TrackProof itself does not control or receive that processing.

## Third-Party Services

TrackProof contacts only the platforms and services you configure:

- Google Analytics Data API, Analytics Admin API, Google Ads API, Tag Manager API, Search Console API, Merchant Center API and PageSpeed Insights (`*.googleapis.com`).
- Microsoft Advertising and Microsoft identity (`bingads.microsoft.com`, `login.microsoftonline.com`, `ads.microsoft.com`).
- Reddit Ads (`ads-api.reddit.com`, `www.reddit.com`).
- LinkedIn (`api.linkedin.com`, `www.linkedin.com`).
- Meta Ads (`graph.facebook.com`).
- GitHub links shown in documentation are opened by your browser, not called by TrackProof.

No other third-party services are contacted.

## Revoking Access

You can revoke access at any time:

1. Google: [Google Account → Security → Third-party apps with account access](https://myaccount.google.com/permissions), then remove TrackProof's app.
2. Microsoft, Reddit, LinkedIn and Meta: remove the app in the platform's security settings.
3. Delete the matching token file in `~/.trackproof/` (and `config.yaml` if you want to remove stored client secrets).

## Open Source

TrackProof's source code is available at [github.com/Batu1-1an/trackproof](https://github.com/Batu1-1an/trackproof). You can audit exactly what the tool does with your data.

## Contact

For privacy questions: batuaa70@gmail.com

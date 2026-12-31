# TrackProof

**TrackProof** is a self-hosted MCP server for auditing and managing ad tracking. It connects AI assistants (Claude, ChatGPT, Cursor, Claude Code and other MCP clients) to Google Ads, Microsoft Advertising, Reddit Ads, LinkedIn Ads, Meta Ads, Google Analytics (GA4), Search Console, Tag Manager, Merchant Center and PageSpeed.

Its focus is one question that costs advertisers real money: **did the click, the session and the conversion actually line up?** TrackProof joins ad clicks, GA4 sessions and events on your site, and separates a GDPR consent gap from broken tracking or a landing-page problem. Every change to an ad account is previewed first and applied only after you approve it.

<p align="center"><img src="assets/cli-demo.gif" alt="TrackProof CLI: help output, trackproof demo report and trackproof doctor checks"></p>
<p align="center"><img src="assets/audit-report.gif" alt="TrackProof demo tracking audit report: 71/100 warning score, checks table and findings"></p>

**Who it is for:** agencies and in-house teams running Google Ads (plus Microsoft, Reddit, LinkedIn and Meta) who suspect their conversion numbers disagree between platforms. **How it differs from Google's official Ads MCP:** it is multi-platform, focuses on tracking/consent diagnostics, and keeps an explicit preview → test run → apply flow with budget caps and an audit log.

Try a credential-free sample: `trackproof demo --html demo.html`

## What it does

- **Tracking diagnosis** — `attribution_check` compares Ads-reported conversions with GA4 and labels the gap (consent, attribution window, broken tracking). `validate_tracking` and `audit_event_coverage` check code events against GTM tags and GA4 fires.
- **Ad management** — read reports, search terms, budgets, forecasts; draft campaigns, ads, keywords and extensions; apply changes through an explicit preview and confirm step.
- **Cross-channel reporting** — Google Ads, Microsoft Advertising, Reddit Ads, LinkedIn Ads, Meta Ads, GA4, Search Console, GTM, Merchant Center and Core Web Vitals in one conversation.
- **Orchestration rules** — a built-in rule book (`src/trackproof/rules/trackproof.md`) teaches the AI client safe tool order, GAQL queries and marketing best practices.
- **One-call audit & reports** — `run_tracking_audit` returns a 0-100 score with findings and next steps; export Markdown, HTML or JSON via `trackproof audit --html report.html` or try `trackproof demo`.
- **Consent Mode diagnostics** — `consent_mode_check` inspects a page, URL or local code folder for Consent Mode v2 gaps.
- **Order reconciliation** — `reconcile_orders` joins a Shopify/WooCommerce order export CSV with a platform conversions CSV by day.
- **Watch & alerts** — `trackproof watch` runs scheduled audits and sends Slack-compatible webhook alerts when the score drops.
- **Offline diagnostics** — `trackproof doctor` checks config, tokens and dependencies without calling any API.

## Safety model

TrackProof manages real ad spend, so writes are guarded:

- Every mutation first returns a **preview**; a separate `confirm_and_apply` call is required to execute it.
- `confirm_and_apply` defaults to **dry run**. Real changes need explicit `dry_run=false`.
- In clients that support MCP Apps, changes appear as an **approval card** with Test run / Apply; in others TrackProof asks for confirmation itself.
- New campaigns and ads are created **paused**. Budgets are capped by `safety.max_daily_budget` (default 50.00/day).
- Two-phase apply is on by default (`safety.two_phase_apply: true`): a real apply is refused until the plan has passed one dry run.
- Every operation is written to `~/.trackproof/audit.log`.

## Install

Requirements: Python 3.11+, a Google Ads account, and your own free Google Cloud project with Google Ads API access enabled.

From source:

```bash
git clone https://github.com/Batu1-1an/trackproof.git
cd trackproof
uv sync
uv run trackproof init
uv run trackproof
```

Or, once a package release is published:

```bash
pip install trackproof
trackproof init
```

### Headless servers and non-interactive setup

- Interactive wizard on a server works over SSH; when no browser can open, OAuth prints a URL to paste into your local browser.
- To install an existing config file without prompts: `trackproof init --config /path/to/config.yaml` (written owner-only to `~/.trackproof/config.yaml`).
- Other platforms have their own sign-in commands: `trackproof microsoft-login` (`--device-code` for code-on-another-device), `trackproof linkedin-login`, `trackproof meta-login`.

`trackproof init` is an interactive wizard: Google Cloud project and OAuth client, Google Ads API access level, sign-in, auto-discovery of GA4 properties and Ads accounts, optional Search Console / GTM / PageSpeed settings, optional Reddit Ads, safety defaults and toolset selection. It then prints MCP configuration snippets for Cursor and Claude Code.

Add the server to your MCP client as a local stdio command, for example:

```json
{
  "mcpServers": {
    "trackproof": {
      "command": "python",
      "args": ["-m", "trackproof"]
    }
  }
}
```

Then ask your assistant to run `health_check`.

## Remote / HTTP transport and Docker

By default `trackproof` speaks MCP over stdio (local clients). For a remote or multi-user host, run the Streamable HTTP transport:

```bash
trackproof serve --transport http --host 127.0.0.1 --port 8000
# endpoint: http://127.0.0.1:8000/mcp
```

Or with Docker (builds from this repo, stores config in `./trackproof-data`):

```bash
docker compose -f docker-compose.example.yml up -d --build
```

**Security:** HTTP mode has no built-in authentication and exposes write tools. Bind `127.0.0.1` and put an authenticating reverse proxy (Caddy, Traefik, nginx + OAuth) in front before exposing it. OAuth and API access belong to the Google Cloud project you configure.

## Scheduled audits and alerts

Run the tracking audit on a schedule (cron, systemd timer, or the built-in loop) and send a Slack-compatible webhook when the score drops below a threshold:

```bash
trackproof watch --once --url https://example.com --min-score 80 \
  --webhook https://hooks.slack.com/services/XXX --report-dir ~/.trackproof/reports
# built-in loop, every 6 hours by default:
trackproof watch --interval 21600 --webhook https://hooks.slack.com/services/XXX
```

Each run appends one JSON line to `~/.trackproof/watch.log` and writes `audit-<timestamp>.json` and `.html` files when `--report-dir` is set. Alert thresholds: score below `--min-score` or status `critical`.

### Agency profiles (multiple clients)

Keep one YAML file per client under `~/.trackproof/profiles/<name>.yaml` and select it per run (or in a client's MCP `env`):

```bash
cp config.yaml.example ~/.trackproof/profiles/acme.yaml
trackproof --profile acme doctor
# or: TRACKPROOF_PROFILE=acme python -m trackproof
```

Explicit `TRACKPROOF_CONFIG` still wins over `TRACKPROOF_PROFILE`. Give each profile its own `token_path` values if clients need separate logins.

## Configuration

All settings live in `~/.trackproof/config.yaml`. See [`config.yaml.example`](config.yaml.example) for every key (Google OAuth, GA4 property, Ads customer ID, Reddit, Microsoft Advertising, safety caps).

Expose only part of the catalogue with `TRACKPROOF_TOOLSETS`, for example `ads:read,ga4,tracking`. Available toolsets: `audit` (recommended starter: `tracking` + `gtm` + `ga4` + `gsc` + `web`), `ads` (`ads:read`, `ads:write`, `ads:plan`), `ga4`, `tracking`, `gtm`, `gsc`, `web`, `merchant`, `reddit`, `microsoft_ads`, `linkedin_ads`, `meta_ads`. Tools for unconfigured Google surfaces (GSC, GTM, Merchant) are hidden by default until you configure them. `health_check`, `confirm_and_apply` and `discard_change` are always included.

## Project structure

```
src/trackproof/
├── server.py        # FastMCP setup, health check, uploads, toolsets, audit tool
├── tools/           # Tool registrations grouped by platform (common.py: shared decorators)
├── audit_report.py  # Scored tracking audit report (Markdown / HTML / JSON)
├── consent_audit.py # Consent Mode v2 static checks
├── reconcile.py     # Shopify/WooCommerce vs platform conversion reconciliation
├── watch.py         # Scheduled audits and webhook alerts
├── doctor.py        # Offline configuration and token diagnostics
├── cli.py           # `trackproof init` wizard
├── config.py        # Config loader (~/.trackproof/config.yaml)
├── auth.py          # Google OAuth (own credentials, headless fallback)
├── tracking.py      # Tracking validation and code generation
├── crossref.py      # GA4 + Ads + GTM cross-reference analysis
├── ads/ ga4/ gsc/ gtm/ merchant/       # Google platform clients
├── reddit/ microsoft_ads/ linkedin_ads/ meta_ads/
├── safety/          # Previews, approval flow, budget caps, audit log
├── views/           # MCP App dashboards
└── rules/           # Orchestration rules + slash commands
tests/               # Unit tests
scripts/             # Rule sync helpers
docs/                # Guides and distribution checklist
```

## Development

```bash
uv sync --extra dev
uv run pytest
```

See [CLAUDE.md](CLAUDE.md) for architecture notes and [CONTRIBUTING.md](CONTRIBUTING.md) for contribution guidelines.

Guides: [Consent gap or broken tracking?](docs/guides/consent-vs-broken-tracking.md), [GA4 and Meta Ads setup](docs/guides/ga4-and-meta-setup.md), [Order reconciliation](docs/guides/order-reconciliation.md), [Watch and alerts](docs/guides/watch-and-alerts.md). Distribution steps: [docs/DISTRIBUTION.md](docs/DISTRIBUTION.md).

## License

MIT. See [LICENSE](LICENSE). TrackProof is a derivative of the MIT-licensed adloop project by Daniel Klose; the original copyright notice is kept in LICENSE.

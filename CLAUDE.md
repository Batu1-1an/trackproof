# TrackProof

Self-hosted MCP server for auditing ad tracking and managing ads across Google Ads, Microsoft Advertising, Reddit Ads, LinkedIn Ads, Meta Ads, GA4, Search Console, Tag Manager, Merchant Center and PageSpeed.

## Quick Reference

```bash
uv sync --extra dev      # Install runtime and dev dependencies
uv run trackproof init   # Interactive setup wizard
uv run trackproof        # Start MCP server
uv run pytest            # Run tests
uv run ruff check src/trackproof scripts tests && uv run mypy
python scripts/sync-rules.py  # Sync rules: .cursor/rules/ -> .claude/rules/
```

## Architecture

```
src/trackproof/
├── __init__.py        # Entry point — routes 'trackproof init' vs MCP server
├── server.py          # FastMCP server setup, health check, uploads, toolsets, audit tool
├── tools/             # Tool registrations grouped by platform (common.py holds shared decorators)
├── audit_report.py    # Scored tracking audit report (Markdown / HTML / JSON)
├── consent_audit.py   # Consent Mode v2 static checks
├── reconcile.py       # Shopify/WooCommerce vs platform conversion reconciliation
├── watch.py           # Scheduled audits and webhook alerts
├── doctor.py          # Offline diagnostics
├── config.py          # Config loader (~/.trackproof/config.yaml)
├── auth.py            # OAuth 2.0 (user-supplied credentials, headless fallback) + service accounts
├── cli.py             # Interactive setup wizard (own Google Cloud project + auto-discovery)
├── crossref.py        # Cross-reference tools (GA4 + Ads combined)
├── tracking.py        # Tracking validation + code generation
├── ga4/               # GA4 Data + Admin API (reports, realtime, events, opt-in writes)
├── ga4/ gsc/ gtm/ merchant/  # Google Search Console, Tag Manager, Merchant Center
├── ads/               # Google Ads API (read, write, GAQL, forecasting, PMax, recommendations)
├── reddit/            # Reddit Ads API v3 (own OAuth app, REST client, reads, PAUSED-creating writes)
├── linkedin_ads/      # LinkedIn Ads (Marketing API: member sign-in, reads, analytics, drafts)
├── meta_ads/          # Meta Ads (Marketing API on the Graph API: pasted token, read-only)
├── microsoft_ads/     # Microsoft Advertising (REST v13, Entra sign-in, reads, reports, campaign management)
├── views/             # MCP Apps dashboards (optional `views` extra)
├── rules/             # Bundled orchestration rules and slash commands
└── safety/            # Guards, previews, audit logging
```

## Orchestration Rules

All tool usage rules, safety protocols, orchestration patterns, GAQL reference, GDPR awareness, and marketing best practices live in a single canonical file:

**Read and follow `.claude/rules/trackproof.md` for all TrackProof MCP tool orchestration.**

That file is the complete guide for combining TrackProof's tools. It covers:
- Tool inventory with parameters and when to use each
- 9 safety rules (budget caps, dry-run defaults, Broad Match prevention, pre-write validation)
- 16 orchestration patterns (performance review, PMax analysis, recommendations, ad creation, tracking diagnosis, etc.)
- GAQL quick reference with syntax, common queries, and gotchas
- GDPR consent awareness for EU markets
- Ad copy character limits and marketing best practices

## Safety Model (Summary)

- Two-step writes: draft -> preview -> confirm_and_apply
- dry_run=true by default; require_dry_run in config overrides
- two_phase_apply in config: real applies refused (DRY_RUN_REQUIRED) until the plan had one dry-run pass
- Google Ads dry runs send the exact mutates with validate_only=True (nothing executes)
- Budget caps enforced; bid raises capped by max_bid_increase_pct (Google Ads and Reddit)
- New campaigns/ads created as PAUSED; new Google Ads ad groups are enabled but cannot serve until an ad is enabled
- Broad Match + Manual CPC refused when creating campaigns, flagged when adding keywords
- All mutations logged to ~/.trackproof/audit.log

## Key Files

| File | Purpose |
|------|---------|
| `.claude/rules/trackproof.md` | Orchestration rules (synced from .cursor/rules/trackproof.mdc) |
| `.claude/commands/` | Slash commands for common workflows |
| `.mcp.json` | MCP auto-discovery for this project |
| `.cursor/rules/trackproof.mdc` | Canonical rules source (Cursor format) |
| `config.yaml.example` | Documented config template |
| `scripts/sync-rules.py` | Keeps .claude/rules/ and src/trackproof/rules/ in sync with .cursor/rules/ (`--check` in CI) |
| `TASKS.md` | Audit findings and prioritized task list |

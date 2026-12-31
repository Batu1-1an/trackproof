# Changelog

All notable changes are recorded here. GitHub Releases will also carry the notes once the first tagged release is published.

## [Unreleased]

### Added
- `run_tracking_audit` tool with a 0-100 score and Markdown/HTML/JSON export
- `consent_mode_check` tool for Consent Mode v2 diagnostics (html, url or local code)
- `trackproof audit` and `trackproof demo` CLI commands
- `trackproof serve --transport http` (Streamable HTTP), Dockerfile and compose example
- `trackproof init --config FILE` non-interactive configuration import
- `audit` toolset (recommended tracking-audit starter set)
- STDIO smoke test, eval schema tests, packaging tests, rules reference tests
- Ruff, mypy, coverage, pre-commit and release workflow
- Structured `outputSchema` for the audit, reconciliation, GA4, GSC and Google Ads report tools
- `trackproof audit --help` usage text
- `reconcile_orders` CSV order-vs-platform reconciliation and `trackproof watch` alerts
- `trackproof doctor` offline diagnostics and `--profile` agency profiles

### Changed
- **Breaking:** preview tools renamed to `draft_update_campaign`, `draft_update_keyword_bids`, `draft_pause_entity` and `draft_enable_entity` (internal plan operation names are unchanged)
- Removed the hosted/server deployment mode branches; the package is self-hosted only
- Split tool registrations from `server.py` into per-platform `trackproof/tools/` modules
- `two_phase_apply` is on by default
- `install-rules` defaults to lazy mode; `--inline` now works
- Health check probes GSC, GTM, Merchant Center, PageSpeed and views and returns an overall verdict
- Google OAuth requests least-privilege scopes by toolset and Merchant config
- Audit log is owner-only, rotates at 5 MB and scrubs secrets; errors are scrubbed centrally
- Upload files are owner-only, purged on startup and before every tool call; upload codes are bound to kind
- LinkedIn OAuth uses PKCE; Reddit loopback uses the hardened redirect listener; headless Google OAuth verifies state

### Fixed
- `trackproof --help` now prints usage instead of starting the server
- Wheels and sdists ship LICENSE; packaging metadata follows PEP 639
- `trackproof init` merges existing config and keeps safety/opt-in settings
- Removed hosted-only plugin pipeline, placeholder domains and non-existent tool references from rules

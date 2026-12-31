"""TrackProof — MCP server connecting Google Ads + GA4 + codebase."""

import sys
from importlib.metadata import PackageNotFoundError, version

try:
    __version__ = version("trackproof")
except PackageNotFoundError:  # running from a source tree without install
    __version__ = "0.0.0.dev0"


def install_runtime_patches() -> None:
    """Arm the upstream-bug workarounds for a long-running host process.

    Importing ``trackproof.server`` is deliberately free of process-global side
    effects so the server can be embedded in an ASGI app. That leaves the
    workarounds in ``_mcp_patches`` unarmed for any embedder, including a
    hosted deployment, which is exactly where they matter most: the
    cancellation race they guard against (python-sdk#2416) fires when a
    host cancels a slow tool call, and it takes the transport down with it.

    Embedders should call this once during application startup. It is
    idempotent, never raises, and each patch inside self-disarms once the
    upstream bug it tracks is fixed.
    """
    from trackproof import _mcp_patches

    _mcp_patches.install()



HELP_TEXT = """\
trackproof — self-hosted MCP server for ad tracking audits and ad management

Usage:
  trackproof                      Start the MCP server (stdio, default)
  trackproof init                 Run the interactive setup wizard
  trackproof init --config FILE   Install an existing config file non-interactively
  trackproof audit [options]      Run a scored tracking audit; --md/--html/--json FILE
  trackproof demo [--html FILE]   Generate a sample audit report with no credentials
  trackproof doctor [--json]      Check config, tokens and dependencies offline
  trackproof watch [--once]       Run scheduled tracking audits and send webhook alerts
  trackproof serve [--transport http --host 127.0.0.1 --port 8000]
                                  Start the server (default stdio; http = Streamable HTTP)
  trackproof install-rules        Install orchestration rules for AI clients
  trackproof update-rules         Refresh the installed rules block
  trackproof uninstall-rules      Remove the installed rules block and commands
  trackproof microsoft-login      Sign in to Microsoft Advertising
  trackproof linkedin-login       Sign in to LinkedIn Ads
  trackproof meta-login           Store a Meta Ads access token
  trackproof --profile NAME ...   Use ~/.trackproof/profiles/NAME.yaml for this run
  trackproof --version, -V        Print version and exit
  trackproof --help, -h           Show this help and exit

Documentation and issues: https://github.com/Batu1-1an/trackproof
"""


def main() -> None:
    """Entry point for `trackproof` console script.

    Subcommands:
      trackproof                 Start the MCP server (default).
      trackproof init            Run the interactive setup wizard.
      trackproof install-rules   Install Claude orchestration rules globally.
      trackproof update-rules    Refresh the installed rules block.
      trackproof uninstall-rules Remove the installed rules block + commands.
      trackproof microsoft-login Sign in to Microsoft Advertising in the browser
                             (--user <email> preselects the account; --device-code
                             for the code-on-another-device flow).
      trackproof linkedin-login  Sign in to LinkedIn Ads in the browser.
      trackproof meta-login      Store a Meta Ads access token (hidden prompt).
      trackproof --version, -V   Print version and exit.
    """
    args = sys.argv[1:]

    if args and args[0] == "--profile":
        if len(args) < 2:
            print("trackproof: --profile needs a name (see ~/.trackproof/profiles/)", file=sys.stderr)
            sys.exit(2)
        import os as _os

        _os.environ["TRACKPROOF_PROFILE"] = args[1]
        args = args[2:]

    if args and args[0] in ("--help", "-h", "help"):
        print(HELP_TEXT, end="")
        return

    if args and args[0] in ("--version", "-V"):
        print(f"trackproof {__version__}")
        return

    if args and args[0] == "init":
        from trackproof.cli import run_init_wizard

        if "--config" in args[1:]:
            import yaml

            from trackproof import cli as _cli

            idx = args.index("--config")
            if idx + 1 >= len(args):
                print("trackproof init: --config needs a path to a YAML file", file=sys.stderr)
                sys.exit(2)
            source = args[idx + 1]
            try:
                text = open(source, encoding="utf-8").read()
                yaml.safe_load(text)
            except FileNotFoundError:
                print(f"trackproof init: config file not found: {source}", file=sys.stderr)
                sys.exit(2)
            except Exception as exc:  # noqa: BLE001
                print(f"trackproof init: invalid YAML in {source}: {exc}", file=sys.stderr)
                sys.exit(2)
            _cli._write_config(text)
            print(f"Config installed at {_cli._CONFIG_PATH}. Restart the MCP server to use it.")
            return

        try:
            run_init_wizard()
        except KeyboardInterrupt:
            print("\n\n  Setup cancelled.\n")
            sys.exit(130)
        return

    if args and args[0] in ("install-rules", "update-rules", "uninstall-rules"):
        from trackproof.cli import run_rules_command

        try:
            sys.exit(run_rules_command(args[0], args[1:]))
        except KeyboardInterrupt:
            print("\n\n  Cancelled.\n")
            sys.exit(130)
        return

    if args and args[0] == "serve":
        options = args[1:]

        def _sopt(flag: str, default: str) -> str:
            return options[options.index(flag) + 1] if flag in options and options.index(flag) + 1 < len(options) else default

        _start_server(transport=_sopt("--transport", "stdio"), host=_sopt("--host", "127.0.0.1"), port=_sopt("--port", "8000"))
        return

    if args and args[0] == "watch":
        from trackproof.watch import watch_loop, watch_once

        options = args[1:]

        def _wopt(flag: str, default: str = "") -> str:
            return options[options.index(flag) + 1] if flag in options and options.index(flag) + 1 < len(options) else default

        def _wlist(flag: str):
            raw = _wopt(flag)
            return [x.strip() for x in raw.split(",") if x.strip()] if raw else None

        audit_kwargs = {
            "date_range_start": _wopt("--start"),
            "date_range_end": _wopt("--end"),
            "customer_id": _wopt("--customer"),
            "property_id": _wopt("--property"),
            "conversion_events": _wlist("--conversions"),
            "expected_events": _wlist("--events"),
            "gtm_account_id": _wopt("--gtm-account"),
            "gtm_container_id": _wopt("--gtm-container"),
            "url": _wopt("--url"),
            "code_path": _wopt("--code-path"),
        }
        try:
            min_score = int(_wopt("--min-score", "80"))
            interval = int(_wopt("--interval", "21600"))
        except ValueError:
            print("trackproof watch: --min-score and --interval must be integers", file=sys.stderr)
            sys.exit(2)
        webhook = _wopt("--webhook")
        report_dir = _wopt("--report-dir")

        def _once() -> dict:
            result = watch_once(
                audit_kwargs=audit_kwargs, min_score=min_score, webhook_url=webhook, report_dir=report_dir,
            )
            print(
                f"[{result['timestamp']}] score {result['score']}/100 ({result['status']})"
                + (" — alert sent" if result["alerted"] else "")
                + (f" — alert failed: {result['alert_error']}" if result.get("alert_error") else "")
            )
            return result

        try:
            if "--once" in options:
                _once()
            else:
                watch_loop(interval, _once)
        except KeyboardInterrupt:
            print("\nTrackProof watch stopped.")
        return

    if args and args[0] == "doctor":
        import json as _json

        from trackproof.doctor import run_doctor

        options = args[1:]
        config_path = options[options.index("--config") + 1] if "--config" in options and options.index("--config") + 1 < len(options) else None
        report = run_doctor(config_path)
        if "--json" in options:
            print(_json.dumps(report, indent=2))
        else:
            print(f"TrackProof doctor: {report['status']} ({report['errors']} errors, {report['warnings']} warnings)")
            for check in report["checks"]:
                print(f"  [{check['status']}] {check['name']}: {check['detail']}")
        if report["status"] == "error":
            sys.exit(1)
        return

    if args and args[0] == "demo":
        from trackproof.audit_report import build_report, render_html, render_markdown, write_report

        options = args[1:]
        sample = build_report({
            "attribution": {
                "status": "warning",
                "insights": [
                    "GA4 counts 28% fewer purchases than Google Ads: consent gaps explain most of the gap.",
                    "Click-to-session ratio is healthy (0.87); landing pages load normally.",
                ],
            },
            "ga4_property": {"insights": ["Data retention is 2 months (default); extend it to keep year-over-year reports."]},
            "key_event_imports": {"insights": ["purchase is imported as a secondary conversion — bidding cannot use it."]},
            "tracking_events": {"insights": [], "missing": ["sign_up"]},
            "consent": {
                "errors": 0, "warnings": 1,
                "findings": [
                    {"id": "no-consent-update", "severity": "warning", "title": "Consent default without an update call",
                     "detail": "No gtag('consent','update',...) call was found in the scanned source."},
                ],
            },
        }, extra_context={"demo": True})
        print(f"Demo tracking audit: {sample['score']}/100 ({sample['status']})")
        written = False
        for flag, fmt in (("--md", "md"), ("--html", "html"), ("--json", "json")):
            if flag in options and options.index(flag) + 1 < len(options):
                path = options[options.index(flag) + 1]
                write_report(sample, path, fmt)
                print(f"Written {fmt}: {path}")
                written = True
        if "--html" not in options and "--json" not in options and "--md" not in options:
            print(render_markdown(sample) if "--markdown" in options else render_html(sample))
        return

    if args and args[0] == "audit":
        options = args[1:]
        if "-h" in options or "--help" in options:
            print("""\
Usage: trackproof audit [options]

Runs a scored tracking audit across Ads, GA4, GTM and Consent Mode and prints
the score with its top findings.

Options:
  --start YYYY-MM-DD        Start date (default last 30 days)
  --end YYYY-MM-DD          End date (inclusive)
  --customer ID             Google Ads customer ID
  --property ID             GA4 property, e.g. properties/123456789
  --conversions a,b         GA4 conversion event names
  --events a,b              Event names expected from site code
  --gtm-account ID          GTM account ID
  --gtm-container ID        GTM container ID
  --url URL                 Page for the Consent Mode check
  --code-path PATH          Local folder/file for the Consent Mode check
  --md FILE / --html FILE / --json FILE   Write the report in that format
  -h, --help                Show this help
""")
            return

        from trackproof.audit_report import write_report
        from trackproof.server import run_tracking_audit
        def _opt(flag: str, default: str = "") -> str:
            return options[options.index(flag) + 1] if flag in options and options.index(flag) + 1 < len(options) else default

        def _list_opt(flag: str):
            raw = _opt(flag)
            return [x.strip() for x in raw.split(",") if x.strip()] if raw else None

        report = run_tracking_audit(
            date_range_start=_opt("--start"),
            date_range_end=_opt("--end"),
            customer_id=_opt("--customer"),
            property_id=_opt("--property"),
            conversion_events=_list_opt("--conversions"),
            expected_events=_list_opt("--events"),
            gtm_account_id=_opt("--gtm-account"),
            gtm_container_id=_opt("--gtm-container"),
            url=_opt("--url"),
            code_path=_opt("--code-path"),
        )
        if report.get("error"):
            print(f"trackproof audit: {report['error']}", file=sys.stderr)
            sys.exit(1)
        print(f"Tracking audit: {report['score']}/100 ({report['status']})")
        for finding in report.get("findings", [])[:10]:
            print(f"  - [{finding['severity']}] {finding['section']}: {finding['message']}")
        written = False
        for flag, fmt in (("--md", "md"), ("--html", "html"), ("--json", "json")):
            if flag in options:
                path = _opt(flag)
                if path:
                    write_report(report, path, fmt)
                    print(f"Written {fmt}: {path}")
                    written = True
        if not written and "--quiet" not in options:
            from trackproof.audit_report import render_markdown
            print(render_markdown(report))
        return

    if args and args[0] == "microsoft-login":
        from trackproof.config import load_config
        from trackproof.microsoft_ads.auth import MicrosoftAdsAuthError, browser_login, device_code_login

        options = args[1:]
        hint = next((options[k + 1] for k, a in enumerate(options[:-1]) if a == "--user"), "")
        try:
            if "--device-code" in options:
                path = device_code_login(load_config())
            else:
                path = browser_login(load_config(), login_hint=hint)
        except MicrosoftAdsAuthError as exc:
            print(f"\n  {exc}\n")
            sys.exit(1)
        except KeyboardInterrupt:
            print("\n\n  Cancelled.\n")
            sys.exit(130)
        print(f"\n  Signed in. Token saved to {path}. Restart the MCP server to use it.\n")
        return

    if args and args[0] == "linkedin-login":
        from trackproof.config import load_config
        from trackproof.linkedin_ads.auth import LinkedInAdsAuthError
        from trackproof.linkedin_ads.auth import browser_login as linkedin_browser_login

        try:
            path = linkedin_browser_login(load_config())
        except LinkedInAdsAuthError as exc:
            print(f"\n  {exc}\n")
            sys.exit(1)
        except KeyboardInterrupt:
            print("\n\n  Cancelled.\n")
            sys.exit(130)
        print(f"\n  Signed in. Token saved to {path}. Restart the MCP server to use it.\n")
        return

    if args and args[0] == "meta-login":
        from trackproof.config import load_config
        from trackproof.meta_ads.auth import MetaAdsAuthError, token_login

        try:
            path = token_login(load_config())
        except (MetaAdsAuthError, ValueError) as exc:
            print(f"\n  {exc}\n")
            sys.exit(1)
        except (KeyboardInterrupt, EOFError):
            print("\n\n  Cancelled.\n")
            sys.exit(130)
        print(f"\n  Token saved to {path}.\n")
        return

    if args:
        print(f"trackproof: unknown command: {args[0]}\n", file=sys.stderr)
        print("Run 'trackproof --help' to see available commands.", file=sys.stderr)
        sys.exit(2)

    import os as _os

    _start_server(
        transport=_os.environ.get("TRACKPROOF_TRANSPORT", "stdio"),
        host=_os.environ.get("TRACKPROOF_HOST", "127.0.0.1"),
        port=_os.environ.get("TRACKPROOF_PORT", "8000"),
    )


def _start_server(*, transport: str = "stdio", host: str = "127.0.0.1", port: str | int = 8000) -> None:
    """Install runtime guards and start the MCP server (stdio or Streamable HTTP)."""
    # Process-global side effects (signal handlers, heartbeat thread, and
    # the stdio cancellation-race monkeypatch) are deliberately installed
    # here — in the entry point — rather than at trackproof.server import
    # time, so embedding the server in an ASGI app stays side-effect-free.
    from trackproof import diagnostics

    diagnostics.install()
    install_runtime_patches()

    from trackproof.server import hide_unconfigured_platforms, mcp

    # Also local-only: a platform that isn't set up (Reddit Ads without a
    # Reddit app, say) keeps its tools out of tools/list. A config that fails
    # to load hides nothing; every tool call reports the problem.
    try:
        from trackproof.runtime import current_config

        hide_unconfigured_platforms(current_config())
    except Exception as e:  # noqa: BLE001
        print(f"trackproof: could not check which platforms are set up: {e}", file=sys.stderr)

    mode = (transport or "stdio").strip().lower()
    if mode in ("http", "streamable-http"):
        if host not in ("127.0.0.1", "localhost", "::1"):
            print(
                "trackproof: HTTP transport has no built-in authentication. Bind 127.0.0.1 and put an "
                "authenticating reverse proxy in front before exposing it to a network.",
                file=sys.stderr,
            )
        mcp.run(transport="http", host=host, port=int(port))
        return
    mcp.run()

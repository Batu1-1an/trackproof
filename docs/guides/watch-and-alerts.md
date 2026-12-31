# Watch and alerts

`trackproof watch` runs the scored tracking audit on a schedule and sends a Slack-compatible webhook alert when the score drops.

## One-off run

```bash
trackproof watch --once \
  --url https://example.com \
  --min-score 80 \
  --webhook https://hooks.slack.com/services/XXX/YYY/ZZZ \
  --report-dir ~/.trackproof/reports
```

Useful options (same names as `trackproof audit`):

- `--start`, `--end`, `--customer`, `--property`
- `--conversions a,b`, `--events a,b`
- `--gtm-account`, `--gtm-container`
- `--url`, `--code-path`

## Continuous loop

```bash
trackproof watch --interval 21600 --webhook https://hooks.slack.com/services/XXX
```

`--interval` is in seconds (default `21600`, six hours). Stop the loop with Ctrl-C.

## What it writes

- One JSON line per run in `~/.trackproof/watch.log` with the timestamp, score, status and alert result.
- When `--report-dir` is set, `audit-<timestamp>.json` and `audit-<timestamp>.html` files for each run.
- An alert fires when the score is below `--min-score` (default 80) or the status is `critical`. The webhook body is Slack incoming-webhook compatible (`{"text": ...}`).

## Running it on a server

Use cron or a systemd timer for a long-running host, for example:

```cron
0 */6 * * * cd /opt/trackproof && /usr/local/bin/trackproof watch --once --url https://example.com --webhook https://hooks.slack.com/services/XXX
```

Run `trackproof --profile acme watch --once ...` to use a client profile from `~/.trackproof/profiles/acme.yaml`.

# Contributing to TrackProof

Thanks for your interest in contributing. TrackProof is early-stage and contributions are welcome.

## Getting Started

```bash
git clone https://github.com/Batu1-1an/trackproof.git
cd trackproof
uv sync --extra dev
```

This installs runtime and dev dependencies (`pytest`, `pytest-asyncio`, `ruff`, `mypy`, `pytest-cov`).

## Running Tests

```bash
uv run pytest
```

The suite in `tests/` is fully offline: API clients are faked. Live Google, Microsoft, Reddit, LinkedIn and Meta API calls require your own credentials and are not run in CI.

Before opening a PR also run:

```bash
uv run ruff check src/trackproof scripts tests
uv run mypy
python scripts/sync-rules.py --check
```

## Making Changes

1. Fork the repo and create a branch from `main`
2. Make your changes
3. Run `uv run pytest` to make sure nothing breaks
4. Open a pull request with a clear description of what changed and why

## What to Work On

Check [open issues](https://github.com/Batu1-1an/trackproof/issues) for things that need help. If you want to work on something not listed, open an issue first to discuss the approach.

Areas where contributions are especially useful:

- **Bug reports** — if something doesn't work with your Google Ads/GA4 setup, file an issue with as much context as possible (error messages, account type, API access level)
- **Documentation** — setup guides, usage examples, troubleshooting tips
- **New read tools** — additional analytics or ads queries that would be useful
- **Testing** — expanding test coverage for safety guards and config edge cases

## Write Tool Changes

Changes to write tools (anything that mutates Google Ads accounts) require extra scrutiny. If you're modifying the safety layer, explain your reasoning in detail in the PR description.

## Code Style

- Python 3.11+ with type hints
- Use `from __future__ import annotations` in all modules
- Keep imports lazy in tool functions (import inside the function body) — this is intentional for MCP server startup speed

## License

By contributing, you agree that your contributions will be licensed under the MIT License.

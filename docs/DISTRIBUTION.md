# Distribution checklist

Steps to publish TrackProof outside this repository. None of these can be automated from a local checkout alone: each needs an account action.

## 1. PyPI

1. Create the `trackproof` project on PyPI (name was unclaimed as of 2026-12-30).
2. Add a Trusted Publisher: owner `Batu1-1an`, repository `trackproof`, workflow `release.yml`, environment `pypi`.
3. Bump `pyproject.toml` and `server.json` to the same version, commit, then push a `vX.Y.Z` tag. The release workflow builds, smoke-tests and publishes.

## 2. Official MCP Registry

The registry namespace for GitHub accounts is `io.github.<user>/*`. `server.json` already uses `io.github.Batu1-1an/trackproof`.

1. Install `mcp-publisher` and run `mcp-publisher login github` (OAuth device flow).
2. Run `mcp-publisher publish` from the repository root after a PyPI release so the package version exists.

## 3. Directories

- **Glama:** `glama.json` is present; claim the server at glama.ai after the repo is public.
- **Smithery / PulseMCP / mcp.so:** submit the GitHub URL and a short description; these directories index public repositories.
- **GitHub:** repository description and topics are set; the repository is public. Upload `assets/social-preview.png` (1280x640) under Settings → General → Social preview.

## 4. Docs site

The `docs/` folder is tracked and can be served with GitHub Pages (Settings → Pages → Deploy from branch `main` `/docs`). `docs/guides/consent-vs-broken-tracking.md` is the first guide.

## 5. Release notes

Write release notes with `gh release edit vX.Y.Z --notes-file notes.md` after the first tag.

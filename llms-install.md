# Installing TrackProof: instructions for AI agents

TrackProof is a self-hosted MCP server for auditing and managing ad tracking across Google Ads, Microsoft Advertising, Reddit Ads, LinkedIn Ads, Meta Ads, Google Analytics (GA4), Search Console and Google Tag Manager.

## Setup

Needs Python 3.11+ and the user's own Google Cloud project with API access.

1. Install: `pip install trackproof` (or run from a checkout with `uv sync`).
2. Run the interactive setup wizard: `trackproof init`. The user answers the prompts; never invent OAuth credentials.
3. Add the server as a local stdio MCP command, for example:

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

   In Claude Code: `claude mcp add trackproof -- python -m trackproof`

## After setup

Run `health_check` first. Every change to an ad account is prepared as a preview and applied only after the user approves it. Read the server's instructions before using any write tool.

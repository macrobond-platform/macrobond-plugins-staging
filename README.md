# Macrobond plugins

Bring trusted economic and financial time-series data from Macrobond into your AI
assistant or coding environment.

This repository holds three plugins. Each one is installed, versioned and released on
its own. Choose a plugin, then follow the install guide for your client.

| Plugin | What it does | What you need |
| --- | --- | --- |
| [**Macrobond AI Data Feed**](#macrobond-ai-data-feed) | Searches and retrieves Macrobond time series in your assistant. | An active Macrobond AI Data Feed subscription or Macrobond Assist license, and a Macrobond account. |
| [**Macrobond Assist**](#macrobond-assist) | Finds the data for a question you ask in plain language, shows where it comes from, and charts it. | An active Macrobond AI Data Feed subscription or Macrobond Assist license, and a Macrobond account. |
| [**Macrobond Data Feed**](#macrobond-data-feed) | Writes and runs Python code that gets Macrobond data with the public [`macrobond-data-api`](https://pypi.org/project/macrobond-data-api/) package. | Python 3.10 or later, and a Macrobond Data Feed account with API credentials. |

## Macrobond AI Data Feed

The plugin connects your client to the hosted Macrobond AI Data Feed MCP service at
`https://staging.platform.macrobond.com/mcp` and includes a skill that teaches the assistant how
to search for series, explain selections, and retrieve data safely. When prompted, sign
in with your Macrobond account. Its install name is `macrobond`.

Install guides:

- [VS Code](plugins/macrobond-ai-datafeed/packages/agent-plugin)
- [Cursor](plugins/macrobond-ai-datafeed/packages/cursor)
- [GitHub Copilot CLI](plugins/macrobond-ai-datafeed/packages/copilot)
- [Claude Code, Claude chat, and Cowork](plugins/macrobond-ai-datafeed/packages/claude)
- [ChatGPT and Codex](plugins/macrobond-ai-datafeed/packages/codex)
- [Microsoft 365 Copilot](plugins/macrobond-ai-datafeed/packages/m365)

For example:

- *"Give me a chart of Sweden GDP."*
- *"Compare US and euro area core inflation over the last ten years."*
- *"Show me a table of German unemployment, monthly, since 2020."*

## Macrobond Assist

The plugin connects your client to the hosted Macrobond Assist MCP service at
`https://staging.suite.macrobond.com/assist/mcp` and includes a skill that teaches the assistant
how to search for series, explain selections, and retrieve data safely. When prompted,
sign in with your Macrobond account. Its install name is `macrobond-assist`.

Install guides:

- [VS Code](plugins/macrobond-assist/packages/agent-plugin)
- [Cursor](plugins/macrobond-assist/packages/cursor)
- [GitHub Copilot CLI](plugins/macrobond-assist/packages/copilot)
- [Claude Code, Claude chat, and Cowork](plugins/macrobond-assist/packages/claude)
- [ChatGPT and Codex](plugins/macrobond-assist/packages/codex)
- [Microsoft 365 Copilot](plugins/macrobond-assist/packages/m365)

For example:

- *"Give me a chart of Sweden GDP."*
- *"Compare US and euro area core inflation over the last ten years."*
- *"Show me a table of German unemployment, monthly, since 2020."*

## Macrobond Data Feed

The plugin holds only a skill and connects to no MCP service: the code it writes runs on
your machine and signs in with your own Macrobond API account. Its install name is
`macrobond-datafeed`.

Install guides:

- [VS Code](plugins/macrobond-datafeed/packages/agent-plugin)
- [Cursor](plugins/macrobond-datafeed/packages/cursor)
- [GitHub Copilot CLI](plugins/macrobond-datafeed/packages/copilot)
- [Claude Code, Claude chat, and Cowork](plugins/macrobond-datafeed/packages/claude)
- [ChatGPT and Codex](plugins/macrobond-datafeed/packages/codex)

For example:

- *"Write a Python script that downloads US and euro area CPI into pandas."*
- *"Write Python that charts Swedish GDP growth since 2000."*
- *"Write a script that keeps a list of Macrobond series up to date every night."*

## Repository contents

- [`plugins/`](plugins) contains one folder per plugin: a package for each
  supported client in `packages/`, the plugin's `CHANGELOG.md`, and any screenshots
  and diagrams of its own in `docs/`.
- [`docs/`](docs) contains the screenshots that the install guides of several plugins
  share.
- `.agents/`, `.claude-plugin/`, `.cursor-plugin/`, and `.github/plugin/` contain the
  marketplace definitions used by their respective clients. Each lists every plugin
  its client supports.
- `.github/release/` contains the script that creates the GitHub releases.
- [`LICENCE`](LICENCE) contains the licence of Macrobond AI Data Feed and Macrobond
  Assist. Macrobond Data Feed has its own in
  [`plugins/macrobond-datafeed/LICENCE`](plugins/macrobond-datafeed/LICENCE).

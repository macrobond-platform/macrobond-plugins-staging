# Macrobond plugins

Bring trusted economic and financial time-series data from Macrobond into your AI
assistant or coding environment.

This repository holds three plugins. Macrobond AI Data Feed and Macrobond Assist
connect supported clients to a hosted Macrobond MCP service and include a skill that
teaches the assistant how to search for series, explain selections, and retrieve data
safely. Macrobond Data Feed holds only a skill: it helps the assistant write Python code
that gets Macrobond data with the public
[`macrobond-data-api`](https://pypi.org/project/macrobond-data-api/) package.

| Plugin | Install name | MCP service |
| --- | --- | --- |
| **Macrobond AI Data Feed** | `macrobond` | `https://staging.platform.macrobond.com/mcp` |
| **Macrobond Assist** | `macrobond-assist` | `https://staging.suite.macrobond.com/assist/mcp` |
| **Macrobond Data Feed** | `macrobond-datafeed` | None |

## Choose your client

| Client | Macrobond AI Data Feed | Macrobond Assist | Macrobond Data Feed |
| --- | --- | --- | --- |
| VS Code | [`plugins/macrobond-ai-datafeed/packages/agent-plugin`](plugins/macrobond-ai-datafeed/packages/agent-plugin) | [`plugins/macrobond-assist/packages/agent-plugin`](plugins/macrobond-assist/packages/agent-plugin) | [`plugins/macrobond-datafeed/packages/agent-plugin`](plugins/macrobond-datafeed/packages/agent-plugin) |
| Cursor | [`plugins/macrobond-ai-datafeed/packages/cursor`](plugins/macrobond-ai-datafeed/packages/cursor) | [`plugins/macrobond-assist/packages/cursor`](plugins/macrobond-assist/packages/cursor) | [`plugins/macrobond-datafeed/packages/cursor`](plugins/macrobond-datafeed/packages/cursor) |
| GitHub Copilot CLI | [`plugins/macrobond-ai-datafeed/packages/copilot`](plugins/macrobond-ai-datafeed/packages/copilot) | [`plugins/macrobond-assist/packages/copilot`](plugins/macrobond-assist/packages/copilot) | [`plugins/macrobond-datafeed/packages/copilot`](plugins/macrobond-datafeed/packages/copilot) |
| Claude Code, Claude chat, and Cowork | [`plugins/macrobond-ai-datafeed/packages/claude`](plugins/macrobond-ai-datafeed/packages/claude) | [`plugins/macrobond-assist/packages/claude`](plugins/macrobond-assist/packages/claude) | [`plugins/macrobond-datafeed/packages/claude`](plugins/macrobond-datafeed/packages/claude) |
| ChatGPT and Codex | [`plugins/macrobond-ai-datafeed/packages/codex`](plugins/macrobond-ai-datafeed/packages/codex) | [`plugins/macrobond-assist/packages/codex`](plugins/macrobond-assist/packages/codex) | [`plugins/macrobond-datafeed/packages/codex`](plugins/macrobond-datafeed/packages/codex) |
| Microsoft 365 Copilot | [`plugins/macrobond-ai-datafeed/packages/m365`](plugins/macrobond-ai-datafeed/packages/m365) | [`plugins/macrobond-assist/packages/m365`](plugins/macrobond-assist/packages/m365) | |

## What you can do

- Find economic and financial indicators using natural language.
- Retrieve time series with their metadata and source information.
- Compare indicators across countries, concepts, and time periods.
- Create clear charts and tables for research and analysis.
- Explore data revisions and historical releases.

For example:

- *"Give me a chart of Sweden GDP."*
- *"Compare US and euro area core inflation over the last ten years."*
- *"Show me a table of German unemployment, monthly, since 2020."*

## What you need

You need an active Macrobond AI Data Feed subscription or Macrobond Assist
license, a Macrobond account, and a supported client. When prompted, sign in with your Macrobond account.
Macrobond Data Feed needs Python 3.10 or later and a Macrobond Data Feed account
with API credentials.

## Repository contents

- [`plugins/`](plugins) contains one folder per plugin: a package for each
  supported client in `packages/`, the plugin's `CHANGELOG.md`, and any screenshots
  and diagrams of its own in `docs/`.
- `.agents/`, `.claude-plugin/`, `.cursor-plugin/`, and `.github/plugin/` contain the
  marketplace definitions used by their respective clients. Each lists every plugin
  its client supports.
- `.github/release/` contains the script that creates the GitHub releases.
- [`LICENCE`](LICENCE) contains the package licence.

## Releasing a plugin

Each plugin has its own version and is released on its own. Changes go under
`## Unreleased` in the plugin's `CHANGELOG.md`. The changelog ships with the
plugin and becomes its release notes, so write each entry as what changes for
users, and leave out repository, build and protocol changes.

To release a plugin, run
`pnpm release <plugin> <version>`, for example `pnpm release macrobond-assist 1.1.0`.
It turns that section into the version's and sets the version in each of the
plugin's manifests. Merge the change to `main`.

Then run the plugin CD workflow on `main` with the target and the plugins to release,
staging first:

```sh
gh workflow run plugin-cd.yml -f target=staging -f plugins=macrobond-assist
```

The workflow opens a pull request in the plugin repository. Merging it creates a
`<plugin>-v<version>` release for each plugin with a new version. Production takes
only versions that staging has released. A plugin's README, changelog and
screenshots can change without a new version, and a run that names no plugins
publishes only the shared files: the marketplaces, the README and the docs.

In the source repository, each plugin keeps its skill, changelog and icons at the
root of its folder. Run `pnpm sync` to copy them into the packages, and `pnpm test`
to check that the packages agree with each other, build the staging and production
trees, and validate all three against their schemas.

# Macrobond Assist for Agent Plugins

Search and retrieve economic time series data with Macrobond Assist. Use this package in
clients that support the Agent Plugins 1.0 format.

This package includes the Macrobond Assist skill and configures the hosted Macrobond
Assist MCP service.

## Requirements

- An active Macrobond AI Data Feed subscription or Macrobond Assist license, and a Macrobond account
- A compatible Agent Plugins client

## Install

### VS Code

Turn on the `chat.plugins.enabled` setting. Then run **Chat: Install Plugin from Source**
and select this directory. For a local checkout, you can also add its absolute path to
`chat.pluginLocations`.

### Cursor

Use the dedicated [Cursor package](../cursor) instead. It carries the sign-in
configuration Cursor needs.

### GitHub Copilot CLI

Use the dedicated [GitHub Copilot CLI package](../copilot) instead. It carries
the sign-in configuration Copilot CLI needs.

## Connect your Macrobond account

Ask the client to use Macrobond Assist. If it asks you to sign in, follow the prompt and
use your Macrobond account.

If the client asks for a client ID, enter `macrobond_mcp_search_retrieval`. The
Agent Plugins 1.0 format has no field for it.

## Try it

- *"Give me a chart of Sweden GDP."*
- *"Compare US and euro area core inflation over the last ten years."*
- *"Show me a table of German unemployment, monthly, since 2020."*

## Data and privacy

This package holds a skill, which is a set of instructions for the client, and the
address of the Macrobond Assist MCP service. It runs no code on your computer. It stores
nothing itself and sends data to no service other than Macrobond.

When the client uses the package, it sends your search terms and the series you ask for
to Macrobond at `https://staging.suite.macrobond.com/assist/mcp`, under the Macrobond account you
signed in with. Macrobond returns the series data and metadata to the client.

See the [Macrobond privacy policy](https://www.macrobond.com/privacy-policy).

## Changelog

See [`CHANGELOG.md`](CHANGELOG.md).

## License

See [`LICENCE`](LICENCE).

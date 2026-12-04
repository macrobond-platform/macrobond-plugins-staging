# Macrobond Assist for Cursor

Search and retrieve economic time series data with Macrobond Assist in Cursor.

This package includes the Macrobond Assist skill and configures the hosted Macrobond
Assist MCP service.

## Requirements

- An active Macrobond AI Data Feed subscription or Macrobond Assist license, and a Macrobond account
- Cursor 2.5 or later

## Install

Add the Macrobond marketplace and install the plugin:

1. Open **Customize**.
2. Select **From GitHub repository** and enter
   `https://github.com/macrobond-platform/macrobond-plugins-staging/tree/main/plugins/macrobond-assist/packages/cursor/`.
3. Go to **Browse marketplaces**, find **Macrobond Assist**, and add it.

For a local checkout, copy this directory to
`~/.cursor/plugins/local/macrobond-assist`, then reload Cursor.

## Connect your Macrobond account

Authenticate the `macrobond-assist-mcp-staging` server and sign in with your Macrobond account.

## Try it

- *"Give me a chart of Sweden GDP."*
- *"Compare US and euro area core inflation over the last ten years."*
- *"Show me a table of German unemployment, monthly, since 2020."*

## Data and privacy

This package holds a skill, which is a set of instructions for Cursor, and the address
of the Macrobond Assist MCP service. It runs no code on your computer. It stores nothing
itself and sends data to no service other than Macrobond.

When Cursor uses the plugin, it sends your search terms and the series you ask for to
Macrobond at `https://staging.suite.macrobond.com/assist/mcp`, under the Macrobond account you
signed in with. Macrobond returns the series data and metadata to Cursor.

See the [Macrobond privacy policy](https://www.macrobond.com/privacy-policy).

## Changelog

See [`CHANGELOG.md`](CHANGELOG.md).

## License

See [`LICENCE`](LICENCE).

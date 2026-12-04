# Macrobond Assist for Claude

Search and retrieve economic time series data with Macrobond Assist. Use the plugin in
Claude Code, Claude chat, and Cowork.

This plugin includes the Macrobond Assist skill and configures the hosted Macrobond
Assist MCP service.

## Requirements

- An active Macrobond AI Data Feed subscription or Macrobond Assist license, and a Macrobond account
- Claude Code, or access to plugins in Claude or Cowork

## Install

### Claude Code

```text
claude plugin marketplace add macrobond-platform/macrobond-plugins-staging
claude plugin install macrobond-assist@macrobond-plugins-staging
```

Restart Claude Code or run `/reload-plugins` after installation. Run `/mcp` to
open the connection panel and sign in to Macrobond.

### Claude chat and Cowork

1. Open **Settings** and select **Plugins**.

   ![Plugins page](../../../../docs/claude/01-plugins.png)

2. Select **Add**, then **Add marketplace**.

   ![Add menu](../../../../docs/claude/02-add-marketplace.png)

3. Select **Add from a repository**.

   ![Add marketplace dialog](../../../../docs/claude/03-add-from-repository.png)

4. Enter `https://github.com/macrobond-platform/macrobond-plugins-staging` and select
   **Sync**.

   ![Repository URL](../../../../docs/claude/04-repository-url.png)

5. Find **Macrobond Assist** under **Discover** and add it.

   ![Macrobond Assist in Discover](../../../macrobond-ai-datafeed/docs/claude/05-select-macrobond.png)

6. Open the plugin, select the **Connectors** tab, and select **Connect**.

   ![Connectors tab](../../../macrobond-ai-datafeed/docs/claude/06-connectors.png)

7. Select **Continue**. Keep the detected sign-in settings and select **Add**.

   ![Add custom connector](../../../macrobond-ai-datafeed/docs/claude/07-add-connector.png)

   ![Connector settings](../../../macrobond-ai-datafeed/docs/claude/08-connector-settings.png)

8. Sign in with your Macrobond account. Start a message with `/macrobond-assist` to use
   the plugin.

   ![Using the plugin](../../../macrobond-ai-datafeed/docs/claude/09-use-the-plugin.png)

Team and Enterprise owners can instead add the marketplace under
**Organization settings → Plugins** and make Macrobond Assist available to their
organization.

## Connect your Macrobond account

When Claude prompts you to connect Macrobond Assist, follow the sign-in flow and use your
Macrobond account.

## Try it

- *"Give me a chart of Sweden GDP."*
- *"Compare US and euro area core inflation over the last ten years."*
- *"Show me a table of German unemployment, monthly, since 2020."*

## How it works

![Macrobond Assist MCP in Claude](../../../macrobond-ai-datafeed/docs/claude/architecture.svg)

## Data and privacy

This plugin holds a skill, which is a set of instructions for Claude, and the address
of the Macrobond Assist MCP service. It runs no code on your computer. It stores nothing
itself and sends data to no service other than Macrobond.

When Claude uses the plugin, it sends your search terms and the series you ask for to
Macrobond at `https://staging.suite.macrobond.com/assist/mcp`, under the Macrobond account you
signed in with. Macrobond returns the series data and metadata to Claude.

See the [Macrobond privacy policy](https://www.macrobond.com/privacy-policy).

## Changelog

See [`CHANGELOG.md`](CHANGELOG.md).

## License

See [`LICENCE`](LICENCE).

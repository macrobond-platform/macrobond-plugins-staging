# Macrobond Assist for Microsoft 365 Copilot

Search and retrieve economic time series data with Macrobond Assist. Use it in
Microsoft 365 Copilot to compare indicators and create charts and tables without
leaving the conversation.

## Requirements

- A [Microsoft 365 Copilot license](https://learn.microsoft.com/microsoft-365-copilot/extensibility/prerequisites#prerequisites)
- Permission to upload custom apps in your Microsoft 365 tenant
- An active Macrobond AI Data Feed subscription or Macrobond Assist license, and a Macrobond account

Your Teams administrator controls whether custom apps can be uploaded and who can
install them.

## Install

### 1. Download the app package

Download the
[Macrobond Assist 1.0.0 app package](https://github.com/macrobond-platform/macrobond-plugins-staging/releases/download/macrobond-assist-v1.0.0/Macrobond-Assist-M365-Copilot-Agent-V1.0.0.zip).
Do not unzip it; Microsoft expects the ZIP as downloaded.

To install a specific version or roll back, choose a versioned package from the
[Macrobond plugin releases](https://github.com/macrobond-platform/macrobond-plugins-staging/releases).

### 2. Upload it to Microsoft 365

For your organization, open the Microsoft 365 admin center and go to
**Agents → Tools**. Upload the downloaded ZIP and choose who can use the plugin.
Leave it for users to add themselves rather than installing it for them: Copilot
asks a user to connect their Macrobond account when they add the plugin, and
skips that step when an administrator installs it. Microsoft documents the
complete process in
[Manage plugins, skills, and MCP servers](https://learn.microsoft.com/microsoft-agent-365/admin/manage-plugins-skills-mcp-servers).

To install it only for yourself, open Microsoft 365 Copilot or Teams and go to
**Apps → Manage your apps → Upload an app → Upload a custom app**. This option is
available only when your administrator permits custom-app uploads.

### 3. Add it and connect your Macrobond account

In Microsoft 365 Copilot, open **Plugins**, find Macrobond Assist and select
**Add**. Copilot asks you to connect; continue and sign in with your Macrobond
account. If an administrator installed the plugin for you, open it from
**Plugins** and select **Connect** instead.

Then ask a question about economic or financial data. Copilot uses Macrobond
Assist when the question calls for it; to pick it yourself, type `/` in the
message box and choose it from the list.

## Try it

- _"Give me a chart of Sweden GDP."_
- _"Compare US and euro area core inflation over the last ten years."_
- _"Show me a table of German unemployment, monthly, since 2020."_
- _"What was US GDP growth as first reported, versus the current figure?"_

## How it works

![Macrobond Assist MCP in Microsoft 365 Copilot](../../../macrobond-ai-datafeed/docs/m365/architecture.svg)

## Data and privacy

The app package holds a skill, which is a set of instructions for Copilot, and the
address of the Macrobond Assist MCP service. It contains no code. It stores nothing
itself and sends data to no service other than Macrobond.

When Copilot uses the plugin, it sends your search terms and the series you ask for to
Macrobond at `https://staging.suite.macrobond.com/assist/mcp`, under the Macrobond account you
signed in with. Macrobond returns the series data and metadata to Copilot.

See the [Macrobond privacy policy](https://www.macrobond.com/privacy-policy).

## Changelog

See [`CHANGELOG.md`](CHANGELOG.md).

## License

See [`LICENCE`](LICENCE).

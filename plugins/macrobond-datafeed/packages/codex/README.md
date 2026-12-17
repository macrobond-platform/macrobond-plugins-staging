# Macrobond Data Feed for Codex

Writes and runs Python code that gets Macrobond data with the public
[`macrobond-data-api`](https://pypi.org/project/macrobond-data-api/) package. Use this
package in ChatGPT and Codex.

This package holds only the Macrobond Data Feed skill. It connects to no MCP service: the
code runs on your machine and signs in with your own Macrobond API account.

## Requirements

- Python 3.10 or later
- A Macrobond account with API credentials and an active Macrobond Data Feed license

## Install

### ChatGPT desktop app

Open **Settings** and select **Plugins**. Select **Add**, then **Add a marketplace**, and
enter `https://github.com/macrobond-platform/macrobond-plugins-staging` as the **Source**. Then
open **Plugins** in the sidebar, select the **Personal** tab, and select **+** next to
**Macrobond Data Feed**. Use it in **Work** or **Codex**.

### Codex CLI

```text
codex plugin marketplace add macrobond-platform/macrobond-plugins-staging
codex plugin add macrobond-datafeed@macrobond-plugins-staging
```

## Connect your Macrobond account

```console
python -m pip install macrobond-data-api pandas
python -c "from macrobond_data_api.util import *; save_credentials_to_keyring()"
```

The first command installs `macrobond-data-api` and pandas, which the code it writes uses.
The second asks for a Web API username and password: enter your API client id and secret.
It checks them and stores them in the system keyring, so you run it once. Looking up data
and the code it writes both sign in with them.

If pip refuses with `externally-managed-environment`, as Homebrew's Python and recent
Debian and Ubuntu do, use a virtual environment:

```console
python3 -m venv .venv
.venv/bin/python -m pip install macrobond-data-api pandas
.venv/bin/python -c "from macrobond_data_api.util import *; save_credentials_to_keyring()"
```

Where there is no keyring, such as on headless Linux or in CI, set `MACROBOND_CLIENT_ID`
and `MACROBOND_CLIENT_SECRET` in the environment the agent runs in. Looking up data reads
them; ask for code that reads them too.

## Try it

- *"Write a Python script that downloads US and euro area CPI from Macrobond into pandas."*
- *"Write Python that charts Swedish GDP growth since 2000 with Macrobond data."*
- *"Write a script that keeps a list of Macrobond series up to date every night."*
- *"What was Swedish CPI last month, according to Macrobond?"*

## Look up data

Ask for data directly, for example "find quarterly US GDP", and the agent runs the skill's
bundled script instead of writing code. This needs a local shell and either
[uv](https://docs.astral.sh/uv/) or `macrobond-data-api` installed. The script caches the
access token, never the secret, so repeated questions share one sign-in. In Codex's
sandbox the token is not saved, so each lookup there signs in again.

## Changelog

See [`CHANGELOG.md`](CHANGELOG.md).

## License

See [`LICENCE`](LICENCE).

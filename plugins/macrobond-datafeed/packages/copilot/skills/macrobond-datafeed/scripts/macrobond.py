# /// script
# requires-python = ">=3.10"
# dependencies = ["macrobond-data-api>=3.0.4,<3.1"]
# ///
# Looks up Macrobond data through the Web API and prints JSON. Credentials come from
# MACROBOND_CLIENT_ID and MACROBOND_CLIENT_SECRET, else from the keyring. The access token
# (never the secret) is cached until it expires, so runs reuse one login. It is kept where the
# credentials are: in the keyring with them, or for credentials from the environment in a file
# in the user's cache folder. The SDK keeps its token only in memory, so the cache reaches into
# its private _AuthClient; that is why the SDK version is pinned to 3.0.x.

import argparse
import csv
import hashlib
import json
import os
import runpy
import sys
from pathlib import Path

import keyring
import requests
from keyring.errors import KeyringError, NoKeyringError
from macrobond_data_api.util import save_credentials_to_keyring
from macrobond_data_api.web import (
    AuthBaseException,
    AuthInvalidCredentialsException,
    AuthTooManyRequestsException,
    WebClient,
)
from macrobond_data_api.web.web_client import KeyringException
from macrobond_data_api.web.web_types import HttpException, ProblemDetailsException

try:  # on Windows a failed keyring read raises the backend's own error type
    from keyring.backends.Windows import pywintypes

    KEYRING_ERRORS = (KeyringError, pywintypes.error)
except ImportError:
    KEYRING_ERRORS = (KeyringError,)

SEARCH_FIELDS = ("PrimName", "FullDescription", "Frequency", "Region", "Source", "DisplayUnit")
CACHE_FILE = (
    Path(os.environ.get("LOCALAPPDATA") or os.environ.get("XDG_CACHE_HOME") or Path.home() / ".cache")
    / "macrobond"
    / "token.json"
)
TOKEN_SERVICE = "Macrobond Data Feed plugin access token"
# Windows Credential Manager holds 2,560 bytes in an entry, which is 1,280 characters as keyring
# writes them. An access token is longer, so it is stored in numbered pieces.
TOKEN_PIECE = 1000


def fail(message, code=1):
    print(json.dumps({"error": message}))
    sys.exit(code)


def environment_credentials():
    client_id, secret = os.environ.get("MACROBOND_CLIENT_ID"), os.environ.get("MACROBOND_CLIENT_SECRET")
    return (client_id, secret) if client_id and secret else None


def client():
    credentials = environment_credentials()
    # With credentials from the environment the keyring is not used: an empty proxy keeps the
    # SDK from looking there for one. requests still honours HTTPS_PROXY.
    return WebClient(*credentials, proxy="") if credentials else WebClient()


def login():
    if not sys.stdin.isatty():
        fail("login prompts for the client id and secret, so the user runs it in their own terminal.")
    sys.exit(0 if save_credentials_to_keyring() else 1)


def cached_token(web_client):
    auth = web_client._WebClient__session._auth_client
    key = hashlib.sha256(f"{auth._username}:{auth.scope}:{auth.authorization_url}".encode()).hexdigest()
    return auth._cache._get(), key


def keyring_pieces():
    pieces = []
    while (piece := keyring.get_password(TOKEN_SERVICE, str(len(pieces)))) is not None:
        pieces.append(piece)
    return pieces


def forget_keyring_token():
    for number in range(len(keyring_pieces())):
        keyring.delete_password(TOKEN_SERVICE, str(number))


def read_cache():
    return CACHE_FILE.read_text() if environment_credentials() else "".join(keyring_pieces())


def write_cache(text):
    if not environment_credentials():
        forget_keyring_token()
        for start in range(0, len(text), TOKEN_PIECE):
            keyring.set_password(TOKEN_SERVICE, str(start // TOKEN_PIECE), text[start : start + TOKEN_PIECE])
        return
    CACHE_FILE.parent.mkdir(parents=True, exist_ok=True)
    temporary = CACHE_FILE.with_name(f"token.{os.getpid()}.tmp")
    fd = os.open(temporary, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    try:
        with os.fdopen(fd, "w") as f:
            f.write(text)
        os.replace(temporary, CACHE_FILE)
    finally:  # a failed write must not leave the token behind
        temporary.unlink(missing_ok=True)


# A cache that cannot be read or written costs one login, never the command, whatever the
# reason: nothing cached, a keyring that fails, or an SDK whose private fields have moved.
def load_token(web_client):
    """Hands the SDK the cached token and returns it."""
    try:
        item, key = cached_token(web_client)
        saved = json.loads(read_cache()).get(key, {})
        item.access_token, item.expires_at = saved.get("access_token"), saved.get("expires_at")
        return item.access_token
    except Exception:
        return None


def save_token(web_client, loaded):
    try:
        item, key = cached_token(web_client)
        if item.access_token and item.access_token != loaded:
            write_cache(json.dumps({key: {"access_token": item.access_token, "expires_at": item.expires_at}}))
    except Exception:
        pass


def search(api, args):
    filters = {}
    for pair in args.filter:
        attribute, _, value = pair.partition("=")
        filters.setdefault(attribute, []).append(value)
    filters = {k: v[0] if len(v) == 1 else v for k, v in filters.items()}
    result = api.entity_search(
        text=args.text,
        entity_types=args.type,
        must_have_values=filters,
        include_discontinued=args.discontinued,
    )
    hits = [{k: e[k] for k in SEARCH_FIELDS if k in e} for e in result.entities[: args.limit]]
    return {"count": len(result.entities), "truncated": result.is_truncated, "entities": hits}


def series(api, args):
    found, errors, rows = [], {}, []
    for s in api.get_series(args.names, raise_error=False):
        if s.is_error:
            errors[s.name] = s.error_message
            continue
        observations = [(d.date().isoformat(), v) for d, v in zip(s.dates, s.values)]
        rows += [(s.name, d, v) for d, v in observations]
        found.append(
            {
                "name": s.name,
                "description": s.metadata.get("FullDescription"),
                "frequency": s.metadata.get("Frequency"),
                "unit": s.metadata.get("DisplayUnit"),
                "observations": len(observations),
                "first": observations[0][0] if observations else None,
                "last": observations[-1][0] if observations else None,
                "tail": observations[-args.tail :] if args.tail else [],
            }
        )
    result = {"series": found, "errors": errors}
    if args.csv:
        with open(args.csv, "w", newline="") as f:
            csv.writer(f).writerows([("name", "date", "value"), *rows])
        result["csv"] = str(Path(args.csv).resolve())
    return result


def entity(api, args):
    # The metadata as the Web API sends it: read through get_entities, every attribute costs a request.
    responses = api.session.series.fetch_entities(*args.names)
    return {
        name: {"error": r["errorText"]} if r.get("errorText") else r.get("metadata") or {}
        for name, r in zip(args.names, responses)
    }


def values(api, args):
    items = list(api.metadata_list_values(args.attribute))
    return {
        "count": len(items),
        "values": [{"value": i.value, "description": i.description} for i in items[: args.limit]],
    }


def run(api, args):
    runpy.run_path(args.file, init_globals={"api": api}, run_name="__main__")


def parse(argv):
    parser = argparse.ArgumentParser(prog="macrobond.py")
    commands = parser.add_subparsers(dest="command", required=True)
    p = commands.add_parser("search", help="search for series, or with --type for another kind of entity")
    p.add_argument("text", nargs="?")
    p.add_argument("--filter", action="append", default=[], metavar="ATTRIBUTE=VALUE")
    p.add_argument("--type", default="TimeSeries", help="entity type, such as Region, Source or Release")
    p.add_argument("--limit", type=int, default=20)
    p.add_argument("--discontinued", action="store_true")
    p.set_defaults(handler=search)
    p = commands.add_parser("series", help="fetch series values")
    p.add_argument("names", nargs="+")
    p.add_argument("--tail", type=int, default=12)
    p.add_argument("--csv")
    p.set_defaults(handler=series)
    p = commands.add_parser("entity", help="fetch metadata only")
    p.add_argument("names", nargs="+")
    p.set_defaults(handler=entity)
    p = commands.add_parser(
        "values",
        help="list the valid values of a metadata attribute; for a Region, RegionKey, Source, Release or Index "
        "code use search --type",
    )
    p.add_argument("attribute")
    p.add_argument("--limit", type=int, default=50)
    p.set_defaults(handler=values)
    p = commands.add_parser("run", help="run a Python file with an open WebApi as `api`")
    p.add_argument("file")
    p.set_defaults(handler=run)
    commands.add_parser("login", help="store the client id and secret in the keyring (prompts for them)")
    commands.add_parser("logout", help="delete the cached access token")
    return parser.parse_args(argv)


def main(argv=None):
    args = parse(argv)
    if args.command == "login":
        login()
    if args.command == "logout":
        for file in (CACHE_FILE, *CACHE_FILE.parent.glob("token.*.tmp")):
            file.unlink(missing_ok=True)
        try:
            forget_keyring_token()
        except Exception:  # no keyring to forget it from
            pass
        print(json.dumps({"logged_out": True}))
        return
    try:
        web_client = client()
    except KeyringException:
        runner = "uv run" if os.environ.get("UV") else f'"{sys.executable}"'  # uv sets UV for what it runs
        fail(
            "No Macrobond credentials. Ask the user to run this in their own terminal, which prompts "
            f'for the client id and secret: {runner} "{Path(__file__).resolve()}" login'
        )
    except KEYRING_ERRORS as e:
        no_keyring = isinstance(e, NoKeyringError)
        reason = "No keyring on this machine" if no_keyring else f"The keyring could not be read: {e}"
        fail(f"{reason}. Set MACROBOND_CLIENT_ID and MACROBOND_CLIENT_SECRET.")
    loaded = load_token(web_client)
    try:
        with web_client as api:
            try:
                result = args.handler(api, args)
            finally:
                save_token(web_client, loaded)
    except AuthInvalidCredentialsException:
        fail("Invalid client credentials: wrong id or secret, or the account has no Web API licence.")
    except AuthTooManyRequestsException as e:
        fail(f"Too many logins. Wait {e.retry_after} seconds before the next call.")
    except AuthBaseException as e:
        fail(f"Login failed: {e}")
    except (ProblemDetailsException, HttpException, requests.RequestException, OSError) as e:
        if args.command == "run":  # an error in the agent's own file: the traceback says where
            raise
        if isinstance(e, ProblemDetailsException):
            reason = ": ".join(str(part) for part in (e.title, e.detail) if part)
            fail(f"The Web API answered {e.response.status_code}. {reason}".strip())
        fail(str(e))
    if result is not None:
        print(json.dumps(result, default=str))
    if environment_credentials():
        # WebClient() with no arguments reads only the keyring, so code has to be given these.
        print(
            "Signed in with MACROBOND_CLIENT_ID and MACROBOND_CLIENT_SECRET from the environment, not the keyring.",
            file=sys.stderr,
        )


if __name__ == "__main__":
    main()

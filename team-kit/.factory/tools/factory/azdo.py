"""The factory's one Azure DevOps client: pinned to one project, the token never printed or logged.

On a person's PC the token is the person's, read from the env file (FACTORY_ENV, or pilot/.secrets/pilot.env beside the factory
folder). Inside a protected pipeline it is the run's own token, passed only by the protected template as FACTORY_PIPELINE_TOKEN,
with the organisation and project the agent itself sets (SYSTEM_COLLECTIONURI, SYSTEM_TEAMPROJECT), so the calls are the project
build service's. A token reaches the whole organisation, so
the pin is the factory's: a call naming any other project is refused before anything is sent.
"""
import base64
import io
import json
import os
import urllib.error
import urllib.request

API = "7.1"


class Refused(Exception):
    """A call the factory never makes: another project, or no token."""


def _env_file():
    if os.environ.get("FACTORY_ENV"):
        return os.environ["FACTORY_ENV"]
    here = os.path.dirname(os.path.abspath(__file__))
    for _ in range(6):
        here = os.path.dirname(here)
        cand = os.path.join(here, ".secrets", "pilot.env")
        if os.path.exists(cand):
            return cand
    raise Refused("no env file: set FACTORY_ENV")


def _load():
    vals = {}
    for line in io.open(_env_file(), encoding="utf-8"):
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            k, v = line.split("=", 1)
            vals[k.strip()] = v.strip()
    if not vals.get("AZDO_PAT"):
        raise Refused("no token in the env file")
    return vals


if os.environ.get("FACTORY_PIPELINE_TOKEN"):
    _uri = os.environ.get("SYSTEM_COLLECTIONURI", "")
    if not _uri.startswith("https://dev.azure.com/"):
        raise Refused("the pipeline's organisation %r is not on dev.azure.com" % _uri)
    ORG, PROJECT = _uri.rstrip("/").split("/")[-1], os.environ["SYSTEM_TEAMPROJECT"]
    _AUTH = "Bearer " + os.environ.pop("FACTORY_PIPELINE_TOKEN")
else:
    _ENV = _load()
    ORG, PROJECT = _ENV["AZDO_ORG"], _ENV["AZDO_PROJECT"]
    _AUTH = "Basic " + base64.b64encode((":" + _ENV["AZDO_PAT"]).encode()).decode()
    del _ENV


def call(method, path, project=None, body=None, org_level=False, version=API, timeout=30, content_type=None):
    """path is relative to the pinned project (or to the organisation when org_level). Any other project is refused."""
    if project is not None and project != PROJECT:
        raise Refused("project %r is not the pinned project" % project)
    base = "https://dev.azure.com/%s" % ORG + ("" if org_level else "/" + PROJECT)
    sep = "&" if "?" in path else "?"
    url = "%s/_apis/%s%sapi-version=%s" % (base, path, sep, version)
    data = None if body is None else json.dumps(body).encode()
    req = urllib.request.Request(url, data=data, method=method)
    req.add_header("Authorization", _AUTH)
    req.add_header("Accept", "application/json")
    if data is not None:
        req.add_header("Content-Type", content_type or ("application/json-patch+json" if isinstance(body, list) else "application/json"))
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            raw = r.read()
            return r.status, (json.loads(raw) if raw else None)
    except urllib.error.HTTPError as e:
        try:
            msg = json.loads(e.read()).get("message", "")
        except Exception:
            msg = ""
        return e.code, {"message": msg[:300]}

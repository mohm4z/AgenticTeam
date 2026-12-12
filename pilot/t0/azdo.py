# The trial's one Azure DevOps client: pinned to the sandbox project, the token read from pilot.env and never printed.
import base64, io, json, os, urllib.error, urllib.parse, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
ENV_FILE = os.path.join(os.path.dirname(HERE), ".secrets", "pilot.env")
API = "7.1"


class Refused(Exception):
    """A call the trial never makes: another project, or no token."""


def _env():
    vals = {}
    for line in io.open(ENV_FILE, encoding="utf-8"):
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            k, v = line.split("=", 1)
            vals[k.strip()] = v.strip()
    if not vals.get("AZDO_PAT"):
        raise Refused("no token in pilot.env")
    return vals


ENV = _env()
ORG, PROJECT = ENV["AZDO_ORG"], ENV["AZDO_PROJECT"]
_AUTH = "Basic " + base64.b64encode((":" + ENV["AZDO_PAT"]).encode()).decode()


def call(method, path, project=PROJECT, body=None, org_level=False, version=API, host="dev.azure.com", team=None):
    """path is relative to the project (or to the organisation when org_level; to one of the project's teams when team is
    given). Any other project is refused before the network."""
    if not org_level and project != PROJECT:
        raise Refused(f"project {project!r} is not the sandbox")
    base = f"https://{host}/{ORG}" + ("" if org_level else f"/{PROJECT}")
    if team and not org_level:
        base += "/" + urllib.parse.quote(team)
    sep = "&" if "?" in path else "?"
    url = f"{base}/_apis/{path}{sep}api-version={version}"
    data = None if body is None else json.dumps(body).encode()
    req = urllib.request.Request(url, data=data, method=method)
    req.add_header("Authorization", _AUTH)
    req.add_header("Accept", "application/json")
    if data is not None:
        req.add_header("Content-Type", "application/json-patch+json" if isinstance(body, list) else "application/json")
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            raw = r.read()
            return r.status, (json.loads(raw) if raw else None)
    except urllib.error.HTTPError as e:
        try:
            msg = json.loads(e.read()).get("message", "")
        except Exception:
            msg = ""
        return e.code, {"message": msg[:200]}

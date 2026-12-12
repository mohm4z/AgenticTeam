"""Shows why the sandbox refuses to create a repo: the status, Azure's diagnostic headers and the start of the body of one
POST git/repositories, and the token's own view of itself (connectionData). The token is read by t0/azdo.py and never printed."""
import json
import os
import sys
import urllib.error
import urllib.request

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "t0"))
import azdo  # noqa: E402

SHOWN = ("content-type", "www-authenticate", "x-vss-e2eid", "x-tfs-processid", "activityid", "x-vss-userdata",
         "x-tfs-serviceerror", "x-vss-authorizationendpoint", "x-tfs-fedauthredirect")


def raw(method, url, body=None):
    req = urllib.request.Request(url, data=None if body is None else json.dumps(body).encode(), method=method)
    req.add_header("Authorization", azdo._AUTH)
    req.add_header("Accept", "application/json")
    if body is not None:
        req.add_header("Content-Type", "application/json")
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return r.status, dict(r.headers), r.read()
    except urllib.error.HTTPError as e:
        return e.code, dict(e.headers), e.read()


base = f"https://dev.azure.com/{azdo.ORG}"
status, headers, body = raw("GET", f"{base}/_apis/connectionData?api-version=7.1-preview")
user = json.loads(body or b"{}").get("authenticatedUser", {}) if status == 200 else {}
print(f"connectionData: HTTP {status}; signed in: {bool(user.get('id'))}")

status, project = azdo.call("GET", f"projects/{azdo.PROJECT}", org_level=True)
print(f"project: HTTP {status}")

status, headers, body = raw("POST", f"{base}/{azdo.PROJECT}/_apis/git/repositories?api-version=7.1",
                            {"name": "orders", "project": {"id": project.get("id") if isinstance(project, dict) else None}})
print(f"create repo: HTTP {status}")
for k, v in headers.items():
    if k.lower() in SHOWN:
        print(f"  {k}: {v[:200]}")
print("  body: " + body.decode("utf-8", "replace").replace("\n", " ")[:400])

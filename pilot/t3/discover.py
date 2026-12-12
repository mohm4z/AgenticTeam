"""T3's first look at the sandbox, read-only: the project's process and teams, the repos, the policy types and the policies in
place, the identities T3 grants to (the person's and the project's build service), the iterations, the environments, the
work item types with their states, and the factory's custom fields. Writes nothing.

python discover.py
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "t0"))
import azdo  # noqa: E402


def get(path, **kw):
    status, body = azdo.call("GET", path, **kw)
    if status != 200:
        print(f"  ! GET {path}: HTTP {status} {(body or {}).get('message', '')[:160]}")
        return None
    return body


project = get(f"projects/{azdo.PROJECT}?includeCapabilities=true", org_level=True)
caps = (project or {}).get("capabilities", {})
print("process:", caps.get("processTemplate", {}).get("templateName"), caps.get("processTemplate", {}).get("templateTypeId"))
print("project id:", (project or {}).get("id"))

teams = get(f"projects/{azdo.PROJECT}/teams", org_level=True)
print("teams:", [t["name"] for t in (teams or {}).get("value", [])])

processes = get("work/processes", org_level=True)
for p in (processes or {}).get("value", []):
    print(f"  process {p['name']!r} type={p.get('customizationType')} id={p['typeId']} parent={p.get('parentProcessTypeId')}")

repos = get("git/repositories")
print("repos:", [(r["name"], r.get("defaultBranch")) for r in (repos or {}).get("value", [])])

types = get("policy/types")
print("policy types:", [(t["displayName"], t["id"]) for t in (types or {}).get("value", [])])
configs = get("policy/configurations")
print("policies in place:", (configs or {}).get("count"))

me = get("connectionData", org_level=True, version="7.1-preview")
print("person id:", (me or {}).get("authenticatedUser", {}).get("id"))
ids = get(f"identities?searchFilter=General&filterValue={azdo.PROJECT}%20Build%20Service", org_level=True,
          host="vssps.dev.azure.com")
for i in (ids or {}).get("value", []):
    print(f"  identity {i.get('providerDisplayName')!r} id={i['id']} descriptor={i.get('descriptor', '')[:60]}")

nodes = get("wit/classificationnodes/iterations?$depth=2")
print("iterations:", [c["name"] for c in (nodes or {}).get("children", [])])

envs = get("distributedtask/environments")
print("environments:", [e["name"] for e in (envs or {}).get("value", [])])

wits = get("wit/workitemtypes")
for w in (wits or {}).get("value", []):
    if w["name"] in ("Epic", "Feature", "User Story", "Product Backlog Item", "Task", "Bug", "Issue"):
        states = get(f"wit/workitemtypes/{w['name'].replace(' ', '%20')}/states")
        print(f"  {w['name']}: {[s['name'] + '/' + s['category'] for s in (states or {}).get('value', [])]}")

fields = get("wit/fields", org_level=True)
print("factory fields:", [f["referenceName"] for f in (fields or {}).get("value", []) if f["referenceName"].startswith("Custom.Factory")])

pipelines = get("pipelines")
print("pipelines:", [(p["name"], p["id"]) for p in (pipelines or {}).get("value", [])])

# T0: the token reaches the sandbox with each scope the trial needs, and the client refuses any other project. Prints no secret.
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import azdo

rows = []
def check(name, status, ok, detail=""):
    rows.append((name, status, "PASS" if ok else "FAIL", detail))

s, b = azdo.call("GET", f"projects/{azdo.PROJECT}?includeCapabilities=true", org_level=True)
proc = ((b or {}).get("capabilities") or {}).get("processTemplate", {}).get("templateName", "?") if s == 200 else ""
check("project (Project and Team: Read)", s, s == 200, f"state {b.get('state')}, process {proc}" if s == 200 else b.get("message", ""))

s, b = azdo.call("GET", "git/repositories")
check("repositories (Code)", s, s == 200, ", ".join(r["name"] for r in b.get("value", [])) if s == 200 else b.get("message", ""))

s, b = azdo.call("GET", "policy/configurations")
check("branch policies (Code)", s, s == 200, f"{b.get('count', 0)} configured" if s == 200 else b.get("message", ""))

s, b = azdo.call("POST", "wit/wiql?$top=1", body={"query": "SELECT [System.Id] FROM WorkItems WHERE [System.TeamProject] = @project"})
check("work items (Work Items)", s, s == 200, f"{len(b.get('workItems', []))} found (top 1)" if s == 200 else b.get("message", ""))

s, b = azdo.call("GET", "work/processes", org_level=True)
check("processes (Work Items)", s, s == 200, ", ".join(f"{p['name']}{' (inherited)' if p.get('customizationType') == 'inherited' else ''}" for p in b.get("value", [])) if s == 200 else b.get("message", ""))

s, b = azdo.call("GET", "pipelines")
check("pipelines (Build)", s, s == 200, f"{b.get('count', 0)} defined" if s == 200 else b.get("message", ""))

s, b = azdo.call("GET", "distributedtask/environments", version="7.1-preview.1")
check("environments (Environment)", s, s == 200, f"{b.get('count', 0)} defined" if s == 200 else b.get("message", ""))

s, b = azdo.call("GET", "distributedtask/pools", org_level=True)
check("agent pools (Agent Pools)", s, s == 200, ", ".join(p["name"] for p in b.get("value", [])) if s == 200 else b.get("message", ""))

s, b = azdo.call("GET", "distributedtask/variablegroups", version="7.1-preview.2")
check("variable groups (Variable Groups)", s, s == 200, f"{b.get('count', 0)} defined" if s == 200 else b.get("message", ""))

s, b = azdo.call("GET", "distributedtask/pools?poolName=TestTeamWork-pilot", org_level=True)
pool = (b.get("value") or [None])[0] if s == 200 else None
s2, q = azdo.call("GET", "distributedtask/queues?queueName=TestTeamWork-pilot", version="7.1-preview.1")
has_q = s2 == 200 and bool(q.get("value"))
check("pilot pool and its queue in the sandbox", s2, bool(pool) and has_q, f"pool {pool['id']}, queue {q['value'][0]['id']}" if pool and has_q else "missing")
if pool:
    s, b = azdo.call("GET", f"distributedtask/pools/{pool['id']}/agents", org_level=True)
    online = [a["name"] for a in b.get("value", []) if a.get("status") == "online" and a.get("enabled")] if s == 200 else []
    check("pilot agent online", s, bool(online), ", ".join(online) or "none registered or none online")

try:
    azdo.call("GET", "git/repositories", project="SomeOtherProject")
    check("pin: another project refused", "-", False, "the call went out")
except azdo.Refused as e:
    check("pin: another project refused", "-", True, str(e))

for r in rows:
    print(" | ".join(str(x) for x in r))
print("T0 token check:", sum(r[2] == "PASS" for r in rows), "PASS,", sum(r[2] == "FAIL" for r in rows), "FAIL")

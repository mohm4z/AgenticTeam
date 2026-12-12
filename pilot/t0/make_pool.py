# T0: the trial's own agent pool, offered to the sandbox project only (no auto-provisioning to other projects), and its queue in
# TestTeamWork. Idempotent: an existing pool or queue of the same name is reused.
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import azdo

POOL = "TestTeamWork-pilot"
s, b = azdo.call("GET", f"distributedtask/pools?poolName={POOL}", org_level=True)
pools = b.get("value", []) if s == 200 else []
if pools:
    pool = pools[0]; print("pool exists:", pool["id"], pool["name"])
else:
    s, pool = azdo.call("POST", "distributedtask/pools", org_level=True, body={"name": POOL, "autoProvision": False, "autoUpdate": True, "isHosted": False})
    if s not in (200, 201): sys.exit(f"pool create failed: {s} {pool.get('message', '')}")
    print("pool created:", pool["id"], pool["name"])

s, b = azdo.call("GET", f"distributedtask/queues?queueName={POOL}", version="7.1-preview.1")
queues = b.get("value", []) if s == 200 else []
if queues:
    print("queue exists:", queues[0]["id"], queues[0]["name"])
else:
    s, q = azdo.call("POST", "distributedtask/queues?authorizePipelines=false", version="7.1-preview.1", body={"name": POOL, "pool": {"id": pool["id"]}})
    if s not in (200, 201): sys.exit(f"queue create failed: {s} {q.get('message', '')}")
    print("queue created in", azdo.PROJECT + ":", q["id"], q["name"])

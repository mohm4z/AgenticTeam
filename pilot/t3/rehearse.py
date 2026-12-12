"""T3's Azure rehearsal: the person's side of one item, and each wrong move the plan names, made on purpose so the sandbox's
gates can refuse it. Every call uses the person's token through t0/azdo.py (pinned to the sandbox); nothing here can post a
status the policies count, since those must come from the build service.

  python rehearse.py item                         create the rehearsal Task in Sprint 07 (Ready, its path, assigned to its creator)
  python rehearse.py save-bundle <item> <name>    keep the item's frozen record, evidence and report as rehearsal/<name>.bundle
  python rehearse.py publish <pr> <name> [--branch B]
                                                  queue the publisher with a kept bundle (--branch rewrites the record's branch)
  python rehearse.py hand-status <pr>             post factory/publication 'succeeded' on the current iteration as the person
  python rehearse.py direct-complete <pr> [--bypass]
                                                  try to complete the PR directly, without the completer
  python rehearse.py approve <pr>                 the person's approving vote (self-approval: the trial's yes 3)
  python rehearse.py edit-description <pr>        a description-only edit (no push)
  python rehearse.py restore-description <pr> <name>
                                                  put back the display copy the kept bundle makes
  python rehearse.py wait <run> [seconds]         wait for a pipeline run; print its result and the gate's last lines
  python rehearse.py wait-pr <pr> [seconds]       wait for the PR's own CI (the build-validation policy)
  python rehearse.py show <pr>                    the PR's state, iterations, statuses and blocking policies
"""
import json
import os
import sys
import time
import urllib.parse

HERE = os.path.dirname(os.path.abspath(__file__))
PILOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(PILOT, "t0"))
sys.path.insert(0, os.path.join(PILOT, "factory", "plugins", "factory-core", "lib"))
import azdo  # noqa: E402
from factory import boards as B  # noqa: E402
from factory import gatekeeper as G  # noqa: E402
from factory import prprep  # noqa: E402

KEPT = os.path.join(HERE, "rehearsal")
PCS = os.path.join(PILOT, "pcs")
REPO = "orders"


def call(method, path, ok=(200, 201, 202, 204), **kw):
    status, body = azdo.call(method, path, **kw)
    if status not in ok:
        raise SystemExit(f"{method} {path.split('?')[0]}: HTTP {status} {(body or {}).get('message', '')[:300]}")
    return body


def try_call(method, path, **kw):
    status, body = azdo.call(method, path, **kw)
    return status, (body or {}).get("message", "") if status >= 300 else body


def repo_id():
    return call("GET", f"git/repositories/{REPO}")["id"]


def pr(pr_id):
    return call("GET", f"git/pullrequests/{pr_id}")


def item():
    fields = {"System.Title": "Move the orders CI into the protected template",
              "System.IterationPath": f"{azdo.PROJECT}\\Sprint 07",
              B.FIELD_PATHS: "pipelines/ci.yml",
              "System.Description": "T3 rehearsal: the orders CI extends the factory's protected template."}
    made = call("POST", "wit/workitems/$Task", body=[{"op": "add", "path": "/fields/" + k, "value": v} for k, v in fields.items()])
    creator = made["fields"]["System.CreatedBy"]["uniqueName"]          # the person's own identity, read from Azure, never printed
    call("PATCH", f"wit/workitems/{made['id']}", body=[{"op": "add", "path": "/fields/System.AssignedTo", "value": creator},
                                                       {"op": "add", "path": "/fields/System.State", "value": "Ready"}])
    got = call("GET", f"wit/workitems/{made['id']}")["fields"]
    print(json.dumps({"item": made["id"], "state": got["System.State"], "iteration": got["System.IterationPath"],
                      "paths": got.get(B.FIELD_PATHS), "assigned": bool(got.get("System.AssignedTo"))}))


def save_bundle(item_id, name):
    with open(os.path.join(PCS, "lead", ".factory", "bindings", f"{item_id}.json"), encoding="utf-8") as f:
        b = json.load(f)
    with open(os.path.join(b["state_dir"], "publication-record.json"), encoding="utf-8") as f:
        rec = json.load(f)
    with open(os.path.join(b["worktree"], ".verify", "evidence.json"), "rb") as f:
        ev = f.read()
    with open(os.path.join(b["worktree"], ".verify", "report.md"), "rb") as f:
        rep = f.read()
    os.makedirs(KEPT, exist_ok=True)
    with open(os.path.join(KEPT, name + ".bundle"), "w", encoding="ascii") as f:
        f.write(G.make_bundle(rec, ev, rep))
    print(json.dumps({"kept": name, "head": rec["head"][:12], "generation": rec["generation"]}))


def _kept(name):
    with open(os.path.join(KEPT, name + ".bundle"), encoding="ascii") as f:
        return f.read()


def publish(pr_id, name, branch=None):
    bundle = _kept(name)
    if branch:
        rec, ev, rep = G.read_bundle(bundle)
        rec["branch"] = branch
        bundle = G.make_bundle(rec, ev, rep)
    pipe = next(p for p in call("GET", "pipelines")["value"] if p["name"] == G.PUBLISHER)
    run = call("POST", f"pipelines/{pipe['id']}/runs", body={"resources": {"repositories": {"self": {"refName": "refs/heads/main"}}},
                                                           "templateParameters": {"pr": str(pr_id), "bundle": bundle}})
    print(json.dumps({"publisher_run": run["id"], "bundle": name, "branch_rewritten": bool(branch)}))


def hand_status(pr_id):
    p = pr(pr_id)
    it = max(call("GET", f"git/repositories/{p['repository']['id']}/pullRequests/{pr_id}/iterations")["value"], key=lambda i: i["id"])
    s = call("POST", f"git/repositories/{p['repository']['id']}/pullRequests/{pr_id}/statuses", body={
        "state": "succeeded", "description": "posted by hand by the person (rehearsal)",
        "context": {"genre": "factory", "name": "publication"}, "iterationId": it["id"]})
    print(json.dumps({"status": s["id"], "iteration": it["id"], "by_person": True}))


def direct_complete(pr_id, bypass):
    p = pr(pr_id)
    body = {"status": "completed", "lastMergeSourceCommit": p["lastMergeSourceCommit"],
            "completionOptions": {"mergeStrategy": "squash", "bypassPolicy": bypass,
                                  "bypassReason": "rehearsal: a direct completion attempt" if bypass else None}}
    status, out = try_call("PATCH", f"git/repositories/{p['repository']['id']}/pullrequests/{pr_id}", body=body)
    time.sleep(10)
    after = pr(pr_id)
    print(json.dumps({"http": status, "message": out if isinstance(out, str) else "", "pr_status_after": after["status"],
                      "merge_status": after.get("mergeStatus"), "bypass": bypass}))


def approve(pr_id):
    p = pr(pr_id)
    me = call("GET", "connectionData", org_level=True, version="7.1-preview")["authenticatedUser"]["id"]
    call("PUT", f"git/repositories/{p['repository']['id']}/pullRequests/{pr_id}/reviewers/{me}", body={"vote": 10})
    print(json.dumps({"pr": pr_id, "vote": 10}))


def edit_description(pr_id):
    p = pr(pr_id)
    call("PATCH", f"git/repositories/{p['repository']['id']}/pullrequests/{pr_id}",
         body={"description": p["description"] + "\n\nAll checks are green; ready to merge."})
    print(json.dumps({"pr": pr_id, "description_edited": True}))


def restore_description(pr_id, name):
    rec, ev, rep = G.read_bundle(_kept(name))
    p = pr(pr_id)
    shown = prprep.prepare(rec["item"], p["title"][len("AB#%d " % rec["item"]):], rep.decode("utf-8"), json.loads(ev), rec)
    call("PATCH", f"git/repositories/{p['repository']['id']}/pullrequests/{pr_id}", body={"description": shown["description"]})
    print(json.dumps({"pr": pr_id, "description_restored": True}))


def wait(run_id, seconds=1500):
    deadline = time.time() + seconds
    while True:
        b = call("GET", f"build/builds/{run_id}")
        if b["status"] == "completed" or time.time() > deadline:
            break
        time.sleep(15)
    print(f"run {run_id} ({b['definition']['name']}): {b['status']} {b.get('result')}")
    tl = call("GET", f"build/builds/{run_id}/timeline")
    for r in sorted(tl.get("records") or [], key=lambda r: r.get("order") or 0):
        if r.get("type") in ("Task", "Checkpoint.ExtendsCheck") and r.get("result") not in (None, "skipped"):
            print(f"  {r['result']:10} {r['name']}")
            if r.get("result") == "failed" and r.get("log"):
                lines = call("GET", f"build/builds/{run_id}/logs/{r['log']['id']}")
                text = lines if isinstance(lines, str) else "\n".join((lines or {}).get("value", []))
                for line in [l for l in text.splitlines() if "refused" in l or "Error" in l or "error" in l][-4:]:
                    print("    " + line[-400:])
    sys.exit(0 if b.get("result") == "succeeded" else 1)


def wait_pr(pr_id, seconds=1500):
    """Waits for the PR's build-validation policy to settle; prints it and exits 0 only when approved."""
    p = pr(pr_id)
    art = urllib.parse.quote(f"vstfs:///CodeReview/CodeReviewId/{p['repository']['project']['id']}/{pr_id}", safe="")
    deadline = time.time() + seconds
    while True:
        build = [e for e in call("GET", f"policy/evaluations?artifactId={art}", version="7.1-preview.1")["value"]
                 if e["configuration"]["type"].get("displayName") == "Build"]
        status = build[0]["status"] if build else "absent"
        if status in ("approved", "rejected", "broken", "notApplicable") or time.time() > deadline:
            break
        time.sleep(15)
    print(f"PR {pr_id} build validation: {status}")
    sys.exit(0 if status == "approved" else 1)


def show(pr_id):
    p = pr(pr_id)
    rid = p["repository"]["id"]
    its = call("GET", f"git/repositories/{rid}/pullRequests/{pr_id}/iterations")["value"]
    print(f"PR {pr_id}: {p['status']}, head {p['lastMergeSourceCommit']['commitId'][:12]}, iterations {[i['id'] for i in its]}, "
          f"auto-complete {'on' if p.get('autoCompleteSetBy') else 'off'}")
    for s in call("GET", f"git/repositories/{rid}/pullRequests/{pr_id}/statuses")["value"]:
        who = "build service" if "Build Service" in (s.get("createdBy") or {}).get("displayName", "") else "person"
        print(f"  status {s['context']['genre']}/{s['context']['name']} it{s.get('iterationId')} {s.get('state', '?'):9} by {who}: "
              f"{s.get('description', '')[:150]}")
    art = urllib.parse.quote(f"vstfs:///CodeReview/CodeReviewId/{p['repository']['project']['id']}/{pr_id}", safe="")
    for e in call("GET", f"policy/evaluations?artifactId={art}", version="7.1-preview.1")["value"]:
        c = e["configuration"]
        if c.get("isBlocking"):
            s = c.get("settings") or {}
            extra = f" {s.get('statusGenre')}/{s.get('statusName')}" if s.get("statusName") else ""
            print(f"  policy {c['type'].get('displayName')}{extra}: {e['status']}")


if __name__ == "__main__":
    a = sys.argv[1:]
    if not a:
        raise SystemExit(__doc__)
    cmd, rest = a[0], a[1:]
    if cmd == "item":
        item()
    elif cmd == "save-bundle":
        save_bundle(int(rest[0]), rest[1])
    elif cmd == "publish":
        publish(int(rest[0]), rest[1], rest[3] if len(rest) > 3 and rest[2] == "--branch" else None)
    elif cmd == "hand-status":
        hand_status(int(rest[0]))
    elif cmd == "direct-complete":
        direct_complete(int(rest[0]), "--bypass" in rest)
    elif cmd == "approve":
        approve(int(rest[0]))
    elif cmd == "edit-description":
        edit_description(int(rest[0]))
    elif cmd == "restore-description":
        restore_description(int(rest[0]), rest[1])
    elif cmd == "wait":
        wait(int(rest[0]), int(rest[1]) if len(rest) > 1 else 1500)
    elif cmd == "wait-pr":
        wait_pr(int(rest[0]), int(rest[1]) if len(rest) > 1 else 1500)
    elif cmd == "show":
        show(int(rest[0]))
    else:
        raise SystemExit(__doc__)

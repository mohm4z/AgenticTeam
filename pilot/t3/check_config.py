"""T3's exit check: reads back from the sandbox every setting spec.py names and compares it with the spec; writes nothing.

  python check_config.py      — one line per setting (PASS or FAIL with what was read), then the counts; exit 1 on any FAIL

Each check reads the sandbox fresh through t0/azdo.py (pinned to the sandbox project); the token is never printed.
"""
import sys

import configure as C
import spec
from configure import azdo, call

RESULTS = []


def check(name, ok, detail=""):
    RESULTS.append((name, bool(ok), detail))


def iterations(ids):
    root = call("GET", "wit/classificationnodes/iterations?$depth=1")
    have = {c["name"]: c for c in root.get("children", [])}
    team = {t["name"] for t in call("GET", "work/teamsettings/iterations", team=C.TEAM)["value"]}
    for it in spec.ITERATIONS:
        node = have.get(it["name"]) or {}
        a = node.get("attributes") or {}
        dates = (a.get("startDate", "")[:10], a.get("finishDate", "")[:10])
        check(f"iteration {it['name']}", dates == (it["startDate"][:10], it["finishDate"][:10]) and it["name"] in team,
              f"dates {dates}, in the team: {it['name'] in team}")


def process(ids):
    procs = call("GET", "work/processes", org_level=True)["value"]
    mine = next((p for p in procs if p["name"] == spec.PROCESS["name"]), None)
    check("process exists", mine, spec.PROCESS["name"])
    if not mine:
        return
    pid = mine["typeId"]
    types = call("GET", f"work/processes/{pid}/workitemtypes", org_level=True)["value"]
    for name in spec.FIELD_TYPES:
        wit = next((t for t in types if t["name"] == name and t.get("customization") != "system"), None)
        if not wit:
            check(f"{name}: fields and Ready", False, "not derived in the process")
            continue
        on_type = {f["referenceName"] for f in call("GET", f"work/processes/{pid}/workItemTypes/{wit['referenceName']}/fields",
                                                    org_level=True)["value"]}
        missing = [f["referenceName"] for f in spec.FIELDS if f["referenceName"] not in on_type]
        states = {s["name"] for s in call("GET", f"work/processes/{pid}/workItemTypes/{wit['referenceName']}/states",
                                          org_level=True)["value"]}
        check(f"{name}: the six claim fields and the Ready state", not missing and spec.READY_STATE["name"] in states,
              f"missing {missing}, Ready {'present' if spec.READY_STATE['name'] in states else 'absent'}")
    project = call("GET", f"projects/{azdo.PROJECT}?includeCapabilities=true", org_level=True)
    current = project["capabilities"]["processTemplate"]
    check("the project uses the process", current["templateTypeId"] == pid, f"uses {current.get('templateName')}")


def repos_and_policies(ids):
    repos = {r["name"]: r for r in call("GET", "git/repositories")["value"]}
    for name in spec.REPOS:
        check(f"repo {name}", name in repos)
    repo = repos[spec.PRODUCT_REPO]
    pipeline = next(p for p in call("GET", "pipelines")["value"] if p["name"] == spec.VALIDATION_PIPELINE)
    ids = {**ids, "validation_pipeline": pipeline["id"]}
    existing = call("GET", "policy/configurations")["value"]
    for ref, match in spec.PROTECTED_REFS:
        for kind, settings in spec.branch_policies(repo["id"], ref, match, ids):
            type_id = spec.POLICY_TYPES[kind]
            same = [p for p in existing if p["type"]["id"] == type_id and p["settings"].get("scope")
                    and C._scope_key(p["settings"]) == C._scope_key(settings)
                    and (kind != "status" or p["settings"].get("statusName") == settings["statusName"])]
            label = f"policy {kind}{' ' + settings['statusName'] if kind == 'status' else ''} on {ref}{'*' if match == 'prefix' else ''}"
            if not same:
                check(label, False, "absent")
                continue
            diff = C._differs(settings, same[0]["settings"])
            check(label, not diff and same[0]["isEnabled"] and same[0]["isBlocking"],
                  f"differs {sorted(diff)}" if diff else "enabled and blocking")
    if not ids.get("statuses_ready"):
        check("status policies factory/publication and factory/completion", False, "not yet created (the gates' first run)")
    active = call("GET", f"git/repositories/{repo['id']}/pullrequests?searchCriteria.status=active")["value"]
    auto = [p["pullRequestId"] for p in active if p.get("autoCompleteSetBy")]
    check("no active PR has auto-complete set (Azure cannot switch it off; the completer refuses it)", not auto,
          f"auto-complete on {auto}" if auto else f"{len(active)} active PRs")


def permissions(ids):
    repo = next(r for r in call("GET", "git/repositories")["value"] if r["name"] == spec.PRODUCT_REPO)
    token = f"repoV2/{ids['project']}/{repo['id']}"
    acl = call("GET", f"accesscontrollists/{spec.GIT_NAMESPACE}?token={token}", org_level=True)["value"]
    aces = acl[0]["acesDictionary"] if acl else {}
    for who, want in spec.REPO_ACES.items():
        desc = ids["build_service_descriptor"] if who == "build service" else ids["groups"][who]
        have = aces.get(desc, {"allow": 0, "deny": 0})
        ok = have["allow"] == want["allow"] and have["deny"] == want["deny"]
        check(f"orders permissions: {who}", ok, f"allow {have['allow']} deny {have['deny']}, want allow {want['allow']} "
                                                f"deny {want['deny']}")
    for branch in spec.PROTECTED_BRANCHES:
        acl = call("GET", f"accesscontrollists/{spec.GIT_NAMESPACE}?token={spec.branch_token(ids['project'], repo['id'], branch)}",
                   org_level=True)["value"]
        have = (acl[0]["acesDictionary"] if acl else {}).get(ids["build_service_descriptor"], {"allow": 0, "deny": 0})
        want = spec.BRANCH_ACES["build service"]
        check(f"orders permissions: build service on {branch}", have["allow"] == want["allow"] and have["deny"] == want["deny"],
              f"allow {have['allow']} deny {have['deny']}")


def environments(ids):
    have = {e["name"]: e for e in call("GET", "distributedtask/environments")["value"]}
    for want in spec.ENVIRONMENTS:
        env = have.get(want["name"])
        if not env:
            check(f"environment {want['name']}", False, "absent")
            continue
        checks = call("GET", f"pipelines/checks/configurations?resourceType=environment&resourceId={env['id']}&$expand=1",
                      version=C.CHECKS)["value"]
        by_type = {c["type"]["id"].lower(): c for c in checks}
        lock = spec.CHECK_TYPES["lock"]["id"] in by_type
        task = by_type.get(spec.CHECK_TYPES["task"]["id"])
        branches = ((task or {}).get("settings") or {}).get("inputs", {}).get("allowedBranches")
        appr = by_type.get(spec.CHECK_TYPES["approval"]["id"])
        appr_ok = (appr is not None) == want["approval"]
        check(f"environment {want['name']}", lock and branches == want["branches"] and appr_ok,
              f"lock {lock}, branches {branches}, approval {'on' if appr else 'off'}")


def pipelines(ids):
    pipes = {p["name"]: p for p in call("GET", "pipelines")["value"]}
    factory = next(r for r in call("GET", "git/repositories")["value"] if r["name"] == spec.FACTORY_REPO)
    for name, path in spec.GATE_PIPELINES:
        p = pipes.get(name)
        cfg = call("GET", f"pipelines/{p['id']}")["configuration"] if p else {}
        check(f"pipeline {name}", p and cfg.get("path") == path and cfg.get("repository", {}).get("id") == factory["id"],
              f"{cfg.get('path')} in {spec.FACTORY_REPO}" if p else "absent")
    named = {pipes[n]["id"] for n in [spec.VALIDATION_PIPELINE] + [n for n, _ in spec.GATE_PIPELINES] if n in pipes}
    queue = call("GET", f"distributedtask/queues?queueNames={spec.POOL}")["value"][0]
    for kind, rid, label in (("queue", queue["id"], "the pool"),
                             ("repository", f"{ids['project']}.{factory['id']}", "the factory repo")):
        cur = call("GET", f"pipelines/pipelinePermissions/{kind}/{rid}", version=C.CHECKS)
        authorized = {p["id"] for p in cur.get("pipelines") or [] if p.get("authorized")}
        open_all = (cur.get("allPipelines") or {}).get("authorized")
        check(f"only the named pipelines may use {label}", authorized == named and not open_all,
              f"authorized {sorted(authorized)}, open to all: {bool(open_all)}")
    product = next(r for r in call("GET", "git/repositories")["value"] if r["name"] == spec.GATES_READ)
    cur = call("GET", f"pipelines/pipelinePermissions/repository/{ids['project']}.{product['id']}", version=C.CHECKS)
    gates = {pipes[n]["id"] for n, _ in spec.GATE_PIPELINES if n in pipes}
    authorized = {p["id"] for p in cur.get("pipelines") or [] if p.get("authorized")}
    check(f"only the gates are authorised on the {spec.GATES_READ} repo", authorized == gates and
          not (cur.get("allPipelines") or {}).get("authorized"), f"authorized {sorted(authorized)}")
    checks = call("GET", f"pipelines/checks/configurations?resourceType=queue&resourceId={queue['id']}&$expand=1",
                  version=C.CHECKS)["value"]
    tmpl = [c for c in checks if c["type"]["id"].lower() == spec.CHECK_TYPES["template"]["id"]]
    got = (tmpl[0].get("settings") or {}).get("extendsChecks") if tmpl else None
    check("the pool's Required template check", got == [spec.REQUIRED_TEMPLATE], f"{got}")


def main():
    ids = C.identities()
    ids["statuses_ready"] = any(p["name"] == spec.GATE_PIPELINES[0][0] for p in call("GET", "pipelines")["value"]) and \
        any(p["type"]["id"] == spec.POLICY_TYPES["status"] for p in call("GET", "policy/configurations")["value"])
    for section in (iterations, process, repos_and_policies, permissions, environments, pipelines):
        try:
            section(ids)
        except C.Failed as e:
            check(section.__name__, False, f"could not be read: {e}")
    for name, ok, detail in RESULTS:
        print(f"{'PASS' if ok else 'FAIL'}  {name}" + (f" — {detail}" if detail and not ok else ""))
    failed = sum(1 for _, ok, _ in RESULTS if not ok)
    print(f"\n{len(RESULTS) - failed} PASS, {failed} FAIL")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())

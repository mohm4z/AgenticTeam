"""Applies spec.py to the sandbox, section by section; idempotent: what already matches is left alone, a difference is updated.

  python configure.py [--dry-run] <section>...
      sections: iterations process repos policies permissions environments pipelines, or all

Every call goes through t0/azdo.py, pinned to the sandbox project; the token is never printed. --dry-run reads and prints
what would change, writing nothing.
"""
import base64
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "t0"))
import azdo  # noqa: E402
import spec  # noqa: E402

VSSPS = "vssps.dev.azure.com"
GRAPH = "7.1-preview.1"
CHECKS = "7.1-preview.1"
TEAM = f"{azdo.PROJECT} Team"
DRY = False


class Failed(Exception):
    pass


def call(method, path, ok=(200,), **kw):
    status, body = azdo.call(method, path, **kw)
    if status not in ok:
        raise Failed(f"{method} {path.split('?')[0]}: HTTP {status} {(body or {}).get('message', '')[:200]}")
    return body


def write(what, method, path, ok=(200, 201), **kw):
    """A change: printed, and made unless --dry-run."""
    print(("  would " if DRY else "  ") + what)
    return None if DRY else call(method, path, ok=ok, **kw)


# ---------- identities ----------

def _sid(graph_descriptor):
    part = graph_descriptor.split(".", 1)[1]
    return base64.urlsafe_b64decode(part + "=" * (-len(part) % 4)).decode()


def identities():
    """The person, the project's build service (its id and its security descriptor), and the project's groups by name."""
    project = call("GET", f"projects/{azdo.PROJECT}", org_level=True)
    me = call("GET", "connectionData", org_level=True, version="7.1-preview")["authenticatedUser"]
    scope = call("GET", f"graph/descriptors/{project['id']}", org_level=True, host=VSSPS, version=GRAPH)["value"]
    groups = call("GET", f"graph/groups?scopeDescriptor={scope}", org_level=True, host=VSSPS, version=GRAPH)["value"]
    by_name = {g["principalName"].split("\\", 1)[1]: "Microsoft.TeamFoundation.Identity;" + _sid(g["descriptor"]) for g in groups}
    svc = next(u for u in call("GET", "graph/users?subjectTypes=svc", org_level=True, host=VSSPS, version=GRAPH)["value"]
               if u["displayName"] == f"{azdo.PROJECT} Build Service ({azdo.ORG})")
    svc_id = call("GET", f"graph/storagekeys/{svc['descriptor']}", org_level=True, host=VSSPS, version=GRAPH)["value"]
    svc_desc = "Microsoft.TeamFoundation.ServiceIdentity;" + _sid(svc["descriptor"])
    return {"project": project["id"], "person": me["id"], "build_service": svc_id, "build_service_descriptor": svc_desc,
            "groups": by_name}


# ---------- iterations ----------

def iterations(ids):
    print("iterations")
    root = call("GET", "wit/classificationnodes/iterations?$depth=1")
    have = {c["name"]: c for c in root.get("children", [])}
    for it in spec.ITERATIONS:
        node = have.get(it["name"])
        attrs = {"startDate": it["startDate"], "finishDate": it["finishDate"]}
        if node is None:
            node = write(f"create {it['name']}", "POST", "wit/classificationnodes/iterations",
                         body={"name": it["name"], "attributes": attrs})
        elif (node.get("attributes") or {}).get("startDate", "")[:10] != it["startDate"][:10] or \
                (node.get("attributes") or {}).get("finishDate", "")[:10] != it["finishDate"][:10]:
            node = write(f"set {it['name']}'s dates", "PATCH",
                         f"wit/classificationnodes/iterations/{it['name'].replace(' ', '%20')}", body={"attributes": attrs})
        if node is None:
            continue
        team_its = call("GET", "work/teamsettings/iterations", team=TEAM)["value"]
        if not any(t["id"] == node["identifier"] for t in team_its):
            write(f"add {it['name']} to {TEAM}", "POST", "work/teamsettings/iterations", team=TEAM,
                  body={"id": node["identifier"]})


# ---------- process ----------

def process(ids):
    print("process")
    procs = call("GET", "work/processes", org_level=True)["value"]
    mine = next((p for p in procs if p["name"] == spec.PROCESS["name"]), None)
    parent = next(p for p in procs if p["name"] == spec.PROCESS["parent"] and p["customizationType"] == "system")
    if mine is None:
        mine = write(f"create the process {spec.PROCESS['name']!r} from {parent['name']}", "POST", "work/processes",
                     org_level=True, body={"name": spec.PROCESS["name"], "parentProcessTypeId": parent["typeId"],
                                           "description": spec.PROCESS["description"]})
        if mine is None:
            return
    pid = mine["typeId"]

    have_fields = {f["referenceName"] for f in call("GET", "wit/fields", org_level=True)["value"]}
    for f in spec.FIELDS:
        if f["referenceName"] not in have_fields:
            write(f"create the field {f['referenceName']}", "POST", "wit/fields", org_level=True,
                  body={**f, "usage": "workItem", "readOnly": False, "canSortBy": True, "isQueryable": True})

    types = call("GET", f"work/processes/{pid}/workitemtypes", org_level=True)["value"]
    for name in spec.FIELD_TYPES:
        wit = next((t for t in types if t["name"] == name and t.get("customization") != "system"), None)
        if wit is None:
            system = next(t for t in types if t["name"] == name)
            wit = write(f"derive {name} in the process", "POST", f"work/processes/{pid}/workitemtypes", org_level=True,
                        body={"inheritsFrom": system["referenceName"], "name": name, "color": system.get("color"),
                              "icon": system.get("icon"), "isDisabled": False})
            if wit is None:
                continue
        ref = wit["referenceName"]
        on_type = {f["referenceName"] for f in call("GET", f"work/processes/{pid}/workItemTypes/{ref}/fields",
                                                    org_level=True)["value"]}
        for f in spec.FIELDS:
            if f["referenceName"] not in on_type:
                write(f"add {f['referenceName']} to {name}", "POST", f"work/processes/{pid}/workItemTypes/{ref}/fields",
                      org_level=True, body={"referenceName": f["referenceName"], "required": False})
        states = {s["name"] for s in call("GET", f"work/processes/{pid}/workItemTypes/{ref}/states", org_level=True)["value"]}
        if spec.READY_STATE["name"] not in states:
            write(f"add the state {spec.READY_STATE['name']} to {name}", "POST",
                  f"work/processes/{pid}/workItemTypes/{ref}/states", org_level=True, body=spec.READY_STATE)

    project = call("GET", f"projects/{azdo.PROJECT}?includeCapabilities=true", org_level=True)
    current = project["capabilities"]["processTemplate"]["templateTypeId"]
    if current != pid:
        # The project update refuses a process change (HTTP 400); the work-tracking migration is the supported call, from a
        # system process to one inherited from it.
        write(f"move the project to {spec.PROCESS['name']!r}", "POST", "wit/projectprocessmigration", ok=(200, 201, 202),
              version="7.1-preview.1", body={"typeId": pid})


# ---------- repos ----------

def repos(ids):
    print("repos")
    have = {r["name"] for r in call("GET", "git/repositories")["value"]}
    for name in spec.REPOS:
        if name not in have:
            write(f"create the repo {name}", "POST", "git/repositories", body={"name": name})


# ---------- branch policies ----------

def _scope_key(settings):
    s = settings["scope"][0]
    return (s.get("repositoryId"), s.get("refName"), s.get("matchKind", "").lower())


def _differs(want, have):
    """Settings that differ; Azure leaves a false setting out, so an absent boolean reads as false."""
    return {k: (have.get(k), v) for k, v in want.items()
            if k != "scope" and have.get(k, False if isinstance(v, bool) else None) != v}


def policies(ids):
    print("branch policies")
    repo = next(r for r in call("GET", "git/repositories")["value"] if r["name"] == spec.PRODUCT_REPO)
    pipes = {p["name"]: p for p in call("GET", "pipelines")["value"]}
    # The status policies come once the gates that post the statuses exist (their author is the project's build service).
    ids = {**ids, "validation_pipeline": pipes[spec.VALIDATION_PIPELINE]["id"],
           "statuses_ready": all(name in pipes for name, _ in spec.GATE_PIPELINES)}
    existing = call("GET", "policy/configurations")["value"]
    for ref, match in spec.PROTECTED_REFS:
        for kind, settings in spec.branch_policies(repo["id"], ref, match, ids):
            type_id = spec.POLICY_TYPES[kind]
            same = [p for p in existing if p["type"]["id"] == type_id and p["settings"].get("scope")
                    and _scope_key(p["settings"]) == _scope_key(settings)
                    and (kind != "status" or p["settings"].get("statusName") == settings["statusName"])]
            body = {"isEnabled": True, "isBlocking": True, "type": {"id": type_id}, "settings": settings}
            label = f"{kind}{' ' + settings['statusName'] if kind == 'status' else ''} on {ref}{'*' if match == 'prefix' else ''}"
            if not same:
                write(f"create {label}", "POST", "policy/configurations", body=body)
                continue
            have = same[0]
            diff = _differs(settings, have["settings"])
            if diff or not have["isEnabled"] or not have["isBlocking"]:
                write(f"update {label}: {sorted(diff)}", "PUT", f"policy/configurations/{have['id']}", body=body)


# ---------- permissions ----------

def permissions(ids):
    print("repository permissions")
    repo = next(r for r in call("GET", "git/repositories")["value"] if r["name"] == spec.PRODUCT_REPO)
    token = f"repoV2/{ids['project']}/{repo['id']}"
    acl = call("GET", f"accesscontrollists/{spec.GIT_NAMESPACE}?token={token}", org_level=True)["value"]
    aces = acl[0]["acesDictionary"] if acl else {}
    entries = []
    for who, want in spec.REPO_ACES.items():
        desc = ids["build_service_descriptor"] if who == "build service" else ids["groups"][who]
        have = aces.get(desc, {"allow": 0, "deny": 0})
        if have["allow"] != want["allow"] or have["deny"] != want["deny"]:
            entries.append({"descriptor": desc, "allow": want["allow"], "deny": want["deny"], "extendedInfo": {}})
            print(f"  {'would set' if DRY else 'set'} {who}: allow {want['allow']} deny {want['deny']}")
    if entries and not DRY:
        call("POST", f"accesscontrolentries/{spec.GIT_NAMESPACE}", org_level=True,
             body={"token": token, "merge": False, "accessControlEntries": entries})   # exactly the spec's entry, no leftovers
    for branch in spec.PROTECTED_BRANCHES:
        btoken = spec.branch_token(ids["project"], repo["id"], branch)
        acl = call("GET", f"accesscontrollists/{spec.GIT_NAMESPACE}?token={btoken}", org_level=True)["value"]
        aces = acl[0]["acesDictionary"] if acl else {}
        for who, want in spec.BRANCH_ACES.items():
            desc = ids["build_service_descriptor"]
            have = aces.get(desc, {"allow": 0, "deny": 0})
            if have["allow"] != want["allow"] or have["deny"] != want["deny"]:
                print(f"  {'would set' if DRY else 'set'} {who} on {branch}: allow {want['allow']} deny {want['deny']}")
                if not DRY:
                    call("POST", f"accesscontrolentries/{spec.GIT_NAMESPACE}", org_level=True,
                         body={"token": btoken, "merge": False, "accessControlEntries": [
                             {"descriptor": desc, "allow": want["allow"], "deny": want["deny"], "extendedInfo": {}}]})


# ---------- environments ----------

def _check_body(kind, env, ids):
    resource = {"type": "environment", "id": str(env["id"]), "name": env["name"]}
    if kind == "approval":
        settings = {"approvers": [{"id": ids["person"]}], "executionOrder": "anyOrder", "minRequiredApprovers": 0,
                    "instructions": "The lead approves this stage (one identity in the trial: the requester may approve).",
                    "blockedApprovers": [], "requesterCannotBeApprover": False}
    elif kind == "lock":
        settings = {}
    else:
        settings = {"definitionRef": spec.BRANCH_CONTROL, "displayName": "Branch control",
                    "inputs": {"allowedBranches": env["branches"], "ensureProtectionOfBranch": "false",
                               "allowUnknownStatusBranch": "false"}, "retryInterval": 5}
    return {"type": spec.CHECK_TYPES[kind], "settings": settings, "resource": resource,
            "timeout": spec.CHECK_TIMEOUT_MINUTES}


def environments(ids):
    print("environments")
    have = {e["name"]: e for e in call("GET", "distributedtask/environments")["value"]}
    for want in spec.ENVIRONMENTS:
        env = have.get(want["name"])
        if env is None:
            env = write(f"create the environment {want['name']}", "POST", "distributedtask/environments",
                        body={"name": want["name"], "description": "The agentic factory trial's %s stage." % want["name"]})
            if env is None:
                continue
        env = {**env, "branches": want["branches"]}
        checks = call("GET", f"pipelines/checks/configurations?resourceType=environment&resourceId={env['id']}&$expand=1",
                      version=CHECKS)["value"]
        kinds = ["lock", "task"] + (["approval"] if want["approval"] else [])
        for kind in kinds:
            type_id = spec.CHECK_TYPES[kind]["id"]
            if not any(c["type"]["id"].lower() == type_id for c in checks):
                write(f"add the {kind} check to {want['name']}", "POST", "pipelines/checks/configurations",
                      version=CHECKS, body=_check_body(kind, env, ids))


# ---------- pipelines ----------

def _authorize(kind, resource_id, label, pipeline_ids):
    """Only the named pipelines may use the resource; the resource is not open to every pipeline."""
    cur = call("GET", f"pipelines/pipelinePermissions/{kind}/{resource_id}", version=CHECKS)
    authorized = {p["id"] for p in cur.get("pipelines") or [] if p.get("authorized")}
    missing = [i for i in pipeline_ids if i not in authorized]
    open_to_all = (cur.get("allPipelines") or {}).get("authorized")
    if missing or open_to_all:
        body = {"pipelines": [{"id": i, "authorized": True} for i in missing]}
        if open_to_all:
            body["allPipelines"] = {"authorized": False}
        write(f"authorize {missing or 'no new'} pipelines on {label}{', closed to the others' if open_to_all else ''}",
              "PATCH", f"pipelines/pipelinePermissions/{kind}/{resource_id}", version=CHECKS, body=body)


def pipelines(ids):
    print("pipelines")
    factory = next(r for r in call("GET", "git/repositories")["value"] if r["name"] == spec.FACTORY_REPO)
    have = {p["name"]: p for p in call("GET", "pipelines")["value"]}
    for name, path in spec.GATE_PIPELINES:
        if name not in have:
            made = write(f"create the pipeline {name}", "POST", "pipelines", body={
                "name": name, "folder": "\\factory",
                "configuration": {"type": "yaml", "path": path, "repository": {"id": factory["id"], "type": "azureReposGit"}}})
            if made:
                have[name] = made
    pipeline_ids = [have[n]["id"] for n in [spec.VALIDATION_PIPELINE] + [n for n, _ in spec.GATE_PIPELINES] if n in have]
    queue = call("GET", f"distributedtask/queues?queueNames={spec.POOL}")["value"][0]
    _authorize("queue", queue["id"], "the pool", pipeline_ids)
    _authorize("repository", f"{ids['project']}.{factory['id']}", "the factory repo", pipeline_ids)
    product = next(r for r in call("GET", "git/repositories")["value"] if r["name"] == spec.GATES_READ)
    _authorize("repository", f"{ids['project']}.{product['id']}", f"the {spec.GATES_READ} repo",
               [have[n]["id"] for n, _ in spec.GATE_PIPELINES if n in have])
    checks = call("GET", f"pipelines/checks/configurations?resourceType=queue&resourceId={queue['id']}&$expand=1",
                  version=CHECKS)["value"]
    want = spec.CHECK_TYPES["template"]
    if not any(c["type"]["id"].lower() == want["id"] for c in checks):
        write("add the Required template check to the pool", "POST", "pipelines/checks/configurations", version=CHECKS, body={
            "type": want, "settings": {"extendsChecks": [spec.REQUIRED_TEMPLATE]},
            "resource": {"type": "queue", "id": str(queue["id"]), "name": spec.POOL}, "timeout": spec.CHECK_TIMEOUT_MINUTES})


SECTIONS = {"iterations": iterations, "process": process, "repos": repos, "policies": policies,
            "permissions": permissions, "environments": environments, "pipelines": pipelines}


def main(argv):
    global DRY
    DRY = "--dry-run" in argv
    names = [a for a in argv if not a.startswith("--")]
    names = list(SECTIONS) if names == ["all"] else names
    if not names or any(n not in SECTIONS for n in names):
        raise SystemExit(__doc__)
    ids = identities()
    print(f"person {ids['person'][:8]}…, build service {ids['build_service'][:8]}…, groups {sorted(ids['groups'])}")
    failed = 0
    for name in names:
        try:
            SECTIONS[name](ids)
        except Failed as e:
            failed += 1
            print(f"  FAILED: {e}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

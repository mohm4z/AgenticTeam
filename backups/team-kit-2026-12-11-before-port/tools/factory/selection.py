"""test-select and scope-check: which tests a change needs, and whether a change stays inside its item's paths.

The project's factory.json maps folders to projects, names each project's tests and the projects it depends on, the guard tests
with their applicability, the impact rules (configuration-selected implementations, generated clients, shared fixtures) and the
files whose impact is uncertain, which select the full suite.
"""
import json
import os

from . import paths as P

DOC_ONLY = ["**/*.md", "docs/**", "specs/**", ".verify/**"]


def load_config(worktree):
    with open(os.path.join(worktree, "factory.json"), encoding="utf-8") as f:
        return json.load(f)


def _owner(path, projects):
    best, best_len = None, -1
    for name, p in projects.items():
        root = p["path"].rstrip("/") + "/"
        if path.lower().startswith(root.lower()) and len(root) > best_len:
            best, best_len = name, len(root)
    return best


def _test_owner(path, projects):
    for name, p in projects.items():
        for t in p.get("tests", []):
            if path.lower().startswith(t.rstrip("/").lower() + "/"):
                return t
    return None


def _dependents(changed_projects, projects):
    out = set(changed_projects)
    grew = True
    while grew:
        grew = False
        for name, p in projects.items():
            if name not in out and set(p.get("depends_on", [])) & out:
                out.add(name)
                grew = True
    return out


def select(changed, config):
    projects = config.get("projects", {})
    client = config.get("client") or {}
    guards = config.get("guards") or {}
    sel = {"tests": set(), "client": set(), "guards": False, "full": False, "reasons": []}
    touched = set()
    for f in changed:
        f = f.replace("\\", "/")
        if P.matches(f, config.get("uncertain", [])):
            sel["full"] = True
            sel["reasons"].append("%s: impact uncertain, full suite" % f)
            continue
        if P.matches(f, guards.get("applies_when", [])):
            sel["guards"] = True
        mapped = False
        for rule in config.get("impact", []):
            if P.matches(f, rule["when"]):
                mapped = True
                touched.update(rule.get("also", []))
                if rule.get("client"):
                    sel["client"].add("*")
                sel["reasons"].append("%s: impact rule adds %s%s" % (f, ", ".join(rule.get("also", [])), " and the client" if rule.get("client") else ""))
        t = _test_owner(f, projects)
        if t:
            sel["tests"].add(t)
            continue
        if client.get("root") and f.lower().startswith(client["root"].lower()):
            feats = client.get("features", "")
            if feats and f.lower().startswith(feats.lower()):
                sel["client"].add(f[len(feats):].split("/", 1)[0])
            else:
                sel["client"].add("*")
            continue
        o = _owner(f, projects)
        if o:
            touched.add(o)
        elif not mapped and not P.matches(f, DOC_ONLY + config.get("no_tests", [])):
            sel["full"] = True
            sel["reasons"].append("%s: in no project, full suite" % f)
    for name in sorted(_dependents(touched, projects)):
        sel["tests"].update(projects[name].get("tests", []))
    if sel["full"]:
        sel["tests"] = {t for p in projects.values() for t in p.get("tests", [])}
        sel["client"] = {"*"} if client else set()
        sel["guards"] = True
    if "*" in sel["client"]:
        sel["client"] = {"*"}
    out = {"tests": sorted(sel["tests"]), "client": sorted(sel["client"]), "guards": sel["guards"], "full": sel["full"],
           "reasons": sel["reasons"]}
    if out["guards"] and guards.get("tests"):
        out["tests"] = sorted(set(out["tests"]) | {guards["tests"]})
    return out


def scope(changed, allowed, protected):
    """(outside, protected_touched): the files outside the item's paths, and the protected ones touched."""
    outside = [f for f in changed if not P.matches(f, allowed) and not P.matches(f, [".verify/**"])]
    prot = [f for f in changed if P.matches(f, protected)]
    return outside, prot

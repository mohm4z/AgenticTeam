"""verify: the one verify command. It selects the tests (test-select), runs the build and each selected test command, reads
their counts, and writes .verify/evidence.json with the tree hash, the base and the factory release as separate fields.

The digest of evidence.json and the claim generation go only into the launcher's publication record, never into the report.
"""
import hashlib
import json
import os
import re
import subprocess
import time

from . import RELEASE
from . import gitutil
from . import selection

COUNT_PATTERNS = [
    re.compile(r"(?:Passed|Failed)!\s+-\s+Failed:\s+(?P<failed>\d+),\s+Passed:\s+(?P<passed>\d+),\s+Skipped:\s+(?P<skipped>\d+)"),
    re.compile(r"total:\s*(?P<total>\d+),\s*failed:\s*(?P<failed>\d+),\s*succeeded:\s*(?P<passed>\d+),\s*skipped:\s*(?P<skipped>\d+)", re.I),
    re.compile(r"Tests\s+(?:(?P<failed>\d+)\s+failed\s+\|\s+)?(?P<passed>\d+)\s+passed(?:\s+\|\s+(?P<skipped>\d+)\s+skipped)?"),
    re.compile(r"Ran (?P<total>\d+) tests? in [\d.]+s\s+(?:OK|FAILED \((?:failures|errors)=(?P<failed>\d+)\))"),
]


def counts(output):
    """Sums every summary line found in a test command's output."""
    tot = {"passed": 0, "failed": 0, "skipped": 0, "found": 0}
    for rx in COUNT_PATTERNS:
        for m in rx.finditer(output):
            g = {k: int(v) for k, v in m.groupdict().items() if v is not None}
            if "passed" not in g and "total" in g:
                g["passed"] = g["total"] - g.get("failed", 0) - g.get("skipped", 0)
            for k in ("passed", "failed", "skipped"):
                tot[k] += g.get(k, 0)
            tot["found"] += 1
        if tot["found"]:
            break
    return tot


def _expand(template, **values):
    out = []
    for part in template:
        if part == "{files}" and isinstance(values.get("files"), list):
            out.extend(values["files"])
        else:
            out.append(part.format(**{k: v for k, v in values.items() if not isinstance(v, list)}))
    return out


def plan_commands(config, sel, results_dir, client_installed=True):
    """The commands verify runs, in order. A worktree a claim just made has no client packages, so the client's tests are
    preceded by an install of exactly its lockfile (npm ci), labelled as a build step: it is counted by its exit, not a summary."""
    v = config["verify"]
    cmds = []
    if v.get("build"):
        cmds.append(("build", v["build"]))
    for t in sel["tests"]:
        cmds.append(("test " + t, _expand(v["dotnet_test"], project=t, results=results_dir)))
    if sel["client"]:
        # A run narrowed to feature folders keeps the client's always-on tests (its guards); the whole suite already holds them.
        # The client's runner starts in its root, so each path is given relative to that root.
        root = config["client"].get("root", "")
        relative = lambda path: path[len(root):] if root and path.startswith(root) else path
        files = [] if sel["client"] == ["*"] else \
            [relative(config["client"]["features"] + c) for c in sel["client"]] + [relative(p) for p in config["client"].get("always", [])]
        if not client_installed:
            cmds.append(("build client packages", v.get("client_install") or
                         ["npm", "ci", "--prefix", root.rstrip("/") or ".", "--no-audit", "--no-fund"]))
        cmds.append(("client " + (" ".join(sel["client"])), _expand(v["client_test"], files=files)))
    return cmds


def run(worktree, base, runner=None, now=None):
    """Runs verify in the worktree; returns the evidence dict (also written to .verify/evidence.json)."""
    runner = runner or _run
    config = selection.load_config(worktree)
    changed = gitutil.changed_files(worktree, base)
    sel = selection.select(changed, config)
    out_dir = os.path.join(worktree, ".verify")
    os.makedirs(out_dir, exist_ok=True)
    results = []
    total = {"passed": 0, "failed": 0, "skipped": 0}
    client_root = os.path.join(worktree, config.get("client", {}).get("root", ""))
    installed = os.path.isdir(os.path.join(client_root, "node_modules"))
    for label, argv in plan_commands(config, sel, os.path.join(out_dir, "results"), client_installed=installed):
        code, output = runner(argv, worktree)
        c = counts(output) if not label.startswith("build") else {"passed": 0, "failed": 0, "skipped": 0, "found": 0}
        results.append({"label": label, "command": " ".join(argv), "exit": code, "counts": {k: c[k] for k in ("passed", "failed", "skipped")},
                        "summary_found": bool(c["found"])})
        for k in total:
            total[k] += c[k]
        with open(os.path.join(out_dir, "verify.log"), "a", encoding="utf-8") as f:
            f.write("== %s (exit %s)\n%s\n" % (label, code, output[-4000:]))
    ev = {"artifact_type": "verify", "schema_version": 1, "tree": gitutil.tree_hash(worktree), "base": base,
          "factory_release": RELEASE, "commands": results, "counts": total, "selection": sel,
          "changed": changed, "at": now or time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
    ev["ok"] = all(r["exit"] == 0 for r in results) and total["failed"] == 0 and all(
        r["summary_found"] for r in results if not r["label"].startswith("build"))
    with open(os.path.join(out_dir, "evidence.json"), "w", encoding="utf-8") as f:
        json.dump(ev, f, indent=1)
    return ev


def digest(worktree):
    with open(os.path.join(worktree, ".verify", "evidence.json"), "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def _run(argv, cwd):
    exe = argv[0]
    if os.name == "nt" and exe in ("npm", "pnpm", "npx"):
        exe += ".cmd"
    r = subprocess.run([exe] + argv[1:], cwd=cwd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    return r.returncode, (r.stdout or "") + (r.stderr or "")


def tests_section(ev):
    """The TESTS lines of the evidence report, from the evidence itself."""
    lines = ["TESTS (tree %s, base %s, factory %s)" % (ev["tree"][:12], ev["base"][:12], ev["factory_release"])]
    for r in ev["commands"]:
        c = r["counts"]
        lines.append("- `%s` exit %s: %s passed, %s failed, %s skipped%s" % (
            r["command"], r["exit"], c["passed"], c["failed"], c["skipped"],
            "" if r["summary_found"] or r["label"].startswith("build") else " (no summary line found: UNVERIFIED)"))
    s = ev["selection"]
    lines.append("- selection: %s%s%s" % (", ".join(s["tests"]) or "no server tests", "; client " + ", ".join(s["client"]) if s["client"] else "",
                                           "; full suite" if s["full"] else ""))
    return "\n".join(lines)

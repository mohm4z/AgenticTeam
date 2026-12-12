"""The trusted launcher: binds a session to a claimed item, and the person's push with its frozen publication record.

launch: reads the claim record and the item fresh from Boards, refuses unless this PC holds the claim at that generation,
makes the item's worktree on its own branch, renders the hook settings (refusing settings that miss a hook or do not fail
closed), writes the binding outside the worktree and starts the session with it. stop: ends every process of the session and
marks it revoked. push: the person's command; it confirms the claim, refuses evidence made on another tree, freezes the
publication record and pushes the branch.
"""
import hashlib
import json
import os
import shutil
import re
import signal
import subprocess
import sys

from . import RELEASE
from . import binding as BND
from . import boards as B
from . import claims, gitutil, verify

PLUGIN_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
FACTORY_ROOT = PLUGIN_ROOT  # one folder: the kit is the plugin
REQUIRED_HOOKS = {"SessionStart", "UserPromptSubmit", "PreToolUse", "PreSkillShellCommand", "PostToolUse", "Stop", "SubagentStop"}
FAIL_CLOSED = {"PreToolUse", "PreSkillShellCommand", "UserPromptSubmit"}
# The oldest Claude Code the guard trusts: onFailure needs 2.1.295, the PreSkillShellCommand event 2.1.332 (an older one
# runs a skill's injected commands without asking any hook).
MIN_CLAUDE = (2, 1, 332)
CLAUDE_ENV = "FACTORY_CLAUDE"


class LaunchRefused(Exception):
    pass


def pc_dir(pcs_root, pc):
    return os.path.join(pcs_root, pc, ".factory")


DESIGN_PROFILES = {"solution-architect"}

def find_claude(which=shutil.which, run=subprocess.run, explicit=None):
    """The Claude Code binary to start: `explicit` when the caller names one, else FACTORY_CLAUDE when set, else the first claude
    on PATH; refused when it is missing, exits non-zero, prints no version, or is older than MIN_CLAUDE. Returns (path, version).
    Every real launch passes through here, a named binary included."""
    named = explicit or os.environ.get(CLAUDE_ENV)
    path = (which(named) or named) if named else which("claude")
    if not path or (named and not os.path.exists(path)):
        raise LaunchRefused("no claude command found: install Claude Code (or set %s to its path) and sign in" % CLAUDE_ENV)
    try:
        r = run([path, "--version"], capture_output=True, text=True, timeout=60)
    except (OSError, subprocess.SubprocessError) as e:
        raise LaunchRefused("%s does not run (%s): repair the install or set %s" % (path, str(e)[:80], CLAUDE_ENV))
    out = r.stdout or ""
    if getattr(r, "returncode", 0):
        raise LaunchRefused("%s --version exited %s: repair the install or set %s" % (path, r.returncode, CLAUDE_ENV))
    m = re.search(r"(\d+)\.(\d+)\.(\d+)", out)
    if not m:
        raise LaunchRefused("%s printed no version (%r): repair the install or set %s" % (path, out.strip()[:80], CLAUDE_ENV))
    version = tuple(int(x) for x in m.groups())
    if version < MIN_CLAUDE:
        raise LaunchRefused("Claude Code %s is older than %s, the oldest the guard trusts: run claude update"
                            % (".".join(map(str, version)), ".".join(map(str, MIN_CLAUDE))))
    return path, version


def slug(title):
    words = re.findall(r"[a-z0-9]+", title.lower())[:5]
    return "-".join(words) or "work"


def _runs_handler(h, ev):
    """This hook entry runs the factory's own handler for `ev`: a command (exec form) whose program is a Python interpreter and
    whose arguments are hooks/run.py and the event's name."""
    args = h.get("args")
    prog = os.path.basename(str(h.get("command", ""))).lower()
    return (h.get("type") == "command" and isinstance(args, list) and len(args) >= 2
            and re.match(r"^(python[0-9.]*|py)(\.exe)?$", prog) is not None
            and str(args[0]).replace("\\", "/").endswith("hooks/run.py") and args[1] == ev)


def check_settings(settings):
    """Problems with the hook settings: a missing hook, a fail-open gate, or a gate without a timeout."""
    hooks = settings.get("hooks", {})
    problems = ["the %s hook is missing" % h for h in sorted(REQUIRED_HOOKS - set(hooks))]
    for ev in FAIL_CLOSED & set(hooks):
        for group in hooks[ev]:
            for h in group.get("hooks", []):
                if h.get("onFailure") != "block":
                    problems.append("the %s hook does not fail closed (onFailure: block)" % ev)
                if not h.get("timeout"):
                    problems.append("the %s hook has no timeout" % ev)
    for ev, groups in hooks.items():
        for group in groups:
            for h in group.get("hooks", []):
                if h.get("type") == "command" and not isinstance(h.get("args"), list):
                    problems.append("the %s hook runs through a shell: give it args (exec form)" % ev)
    if "PreToolUse" in hooks and not any(g.get("matcher") == "*" and any(_runs_handler(h, "PreToolUse") for h in g.get("hooks", []))
                                         for g in hooks["PreToolUse"]):
        problems.append("the PreToolUse hook does not run the factory's handler for every tool (matcher *)")
    for ev in sorted(REQUIRED_HOOKS & set(hooks)):
        if not any(_runs_handler(h, ev) for g in hooks[ev] for h in g.get("hooks", [])):
            problems.append("the %s hook does not run the factory's handler (hooks/run.py %s)" % (ev, ev))
        if ev in FAIL_CLOSED and any(h.get("async") for g in hooks[ev] for h in g.get("hooks", [])):
            problems.append("the %s hook is async: a gate must answer before the call runs" % ev)
    return problems


def render_settings(path_out, hooks_file=None):
    hooks_file = hooks_file or os.path.join(PLUGIN_ROOT, "tools", "hooks", "kit-hooks.json")
    with open(hooks_file, encoding="utf-8") as f:
        text = f.read().replace("${CLAUDE_PLUGIN_ROOT}", PLUGIN_ROOT.replace("\\", "/"))
    settings = json.loads(text)
    for groups in settings.get("hooks", {}).values():
        for group in groups:
            for h in group.get("hooks", []):
                if h.get("command") == "python":
                    h["command"] = sys.executable      # the interpreter running the factory, not whatever PATH finds first
    problems = check_settings(settings)
    if problems:
        raise LaunchRefused("; ".join(problems))
    settings["disableAllHooks"] = False
    with open(path_out, "w", encoding="utf-8") as f:
        json.dump(settings, f, indent=1)
    return settings


def repo_name(repo):
    """The repository's name on the server: the last part of origin's URL."""
    url = gitutil.git(["remote", "get-url", "origin"], repo).strip().rstrip("/\\")
    name = re.split(r"[/\\]", url)[-1]
    return name[:-4] if name.endswith(".git") else name


def launch(item_id, pc, profile, pcs_root, repo, boards_spec, base="origin/main", feature="F", identifiers=(), base_commit=None,
           stage_models=None, dry_run=False, claude="claude", hooks_file=None, auto_allow=False, cls=None):
    from .policy import PROFILES
    if profile not in PROFILES or profile == "unbound":
        raise LaunchRefused("unknown profile %s" % profile)
    # A real launch checks the binary before it prepares anything, a named one too; a dry run only prepares.
    binary = None if dry_run else find_claude(explicit=None if claude == "claude" else claude)[0]
    rec_path = os.path.join(pc_dir(pcs_root, pc), "claims", "%d.json" % int(item_id))
    if not os.path.exists(rec_path):
        raise LaunchRefused("this PC holds no claim record for item %s: run factory claim first" % item_id)
    with open(rec_path, encoding="utf-8") as f:
        rec = json.load(f)
    boards = B.open_boards(boards_spec)
    lost = claims.confirm(boards, {"item": int(item_id), "pc": pc, "generation": rec["generation"]})
    if lost:
        raise LaunchRefused(lost)
    item = boards.get(item_id)
    title = item["fields"].get("System.Title", "work")
    item_paths = [p.strip() for p in str(item["fields"].get(B.FIELD_PATHS) or "").splitlines() if p.strip()]
    if profile == "coder" and not item_paths:
        raise LaunchRefused("item %s lists no paths: the coder would have nowhere to write" % item_id)
    if not base.startswith("origin/") or len(base) <= len("origin/"):
        raise LaunchRefused("the base %r is not a remote branch origin/<branch>: the PR's target is taken from it" % base)
    # A design session (step 5) works on docs/<item>-<slug>, made from main; a writer on feature/ or bugfix/.
    kind = "docs" if profile in DESIGN_PROFILES else "bugfix" if item["fields"].get("System.WorkItemType") == "Bug" else "feature"
    branch = "%s/%d-%s" % (kind, int(item_id), slug(title))
    wt = os.path.join(pcs_root, pc, "wt", str(int(item_id)))
    if not os.path.exists(wt):
        gitutil.git(["worktree", "add", "-B", branch, wt, base_commit or base], repo)   # start() passes the commit it pinned
        base_sha = base_commit or gitutil.git(["rev-parse", base], repo)
    else:                       # a repeat start keeps the worktree: its base is the newest target commit it already contains
        base_sha = gitutil.git(["merge-base", "HEAD", base_commit or base], wt)
    state = os.path.join(pc_dir(pcs_root, pc), "sessions", "%d-g%d" % (int(item_id), rec["generation"]))
    os.makedirs(state, exist_ok=True)
    settings_path = os.path.join(state, "settings.json")
    render_settings(settings_path, hooks_file)
    b = {"item": int(item_id), "generation": rec["generation"], "pc": pc, "profile": profile,
         "class": cls or PROFILES[profile]["cls"], "worktree": os.path.abspath(wt), "paths": item_paths, "state_dir": state,
         "boards": boards_spec, "feature": feature, "branch": branch, "base_sha": base_sha,
         "factory_release": RELEASE, "identifiers": list(identifiers), "stage_models": stage_models or {},
         "auto_allow": bool(auto_allow), "run_id": "g%d" % rec["generation"],
         "target": "refs/heads/" + base[len("origin/"):], "repo_name": repo_name(repo)}
    bpath = os.path.join(pc_dir(pcs_root, pc), "bindings", "%d.json" % int(item_id))
    BND.save(b, bpath)
    cmd = [shutil.which(claude) or claude, "--settings", settings_path, "--disallowedTools", "PowerShell"]
    env = {BND.ENV_VAR: bpath}
    if dry_run:
        return {"binding": bpath, "worktree": wt, "branch": branch, "command": cmd, "env": sorted(env)}
    cmd[0] = binary
    proc = subprocess.Popen(cmd, cwd=wt, env=dict(os.environ, **env))
    with open(os.path.join(state, "pid"), "w") as f:
        f.write(str(proc.pid))
    return {"binding": bpath, "worktree": wt, "branch": branch, "pid": proc.pid}


def stop(binding_path, reason="stopped by the launcher"):
    """Ends every process of the session (the whole tree, so no detached child survives) and marks it revoked."""
    b = BND.load(binding_path)
    BND.revoke(b, reason)
    pid_file = os.path.join(b["state_dir"], "pid")
    killed = False
    if os.path.exists(pid_file):
        with open(pid_file) as f:
            pid = int(f.read().strip() or 0)
        if pid:
            if os.name == "nt":
                r = subprocess.run(["taskkill", "/T", "/F", "/PID", str(pid)], capture_output=True)
                killed = r.returncode == 0
            else:
                try:
                    os.killpg(os.getpgid(pid), signal.SIGKILL)
                    killed = True
                except ProcessLookupError:
                    pass
    return killed


def watch_once(binding_path):
    """One look: when the claim no longer holds, stop the session. Returns the reason, or None."""
    b = BND.load(binding_path)
    if BND.revoked(b):
        return BND.revoked(b)
    lost = claims.confirm(B.open_boards(b["boards"]), b)
    if lost:
        stop(binding_path, lost)
    return lost


def publication_record(binding_path):
    """Frozen at the push: the claim generation, the evidence's and the report's digests, the tree and the target."""
    b = BND.load(binding_path)
    wt = b["worktree"]
    if BND.revoked(b):
        raise LaunchRefused("the session was revoked: %s" % BND.revoked(b))
    lost = claims.confirm(B.open_boards(b["boards"]), b)
    if lost:
        raise LaunchRefused(lost)
    ev_path = os.path.join(wt, ".verify", "evidence.json")
    if not os.path.exists(ev_path):
        raise LaunchRefused("no evidence: run factory verify")
    with open(ev_path, encoding="utf-8") as f:
        ev = json.load(f)
    tree = gitutil.tree_hash(wt)
    if ev.get("tree") != tree:
        raise LaunchRefused("the evidence was made on tree %s, the files are %s: verify again" % (ev.get("tree", "?")[:12], tree[:12]))
    if not ev.get("ok"):
        raise LaunchRefused("the evidence is not green")
    report_path = os.path.join(wt, ".verify", "report.md")
    if not os.path.exists(report_path):
        raise LaunchRefused("no report at .verify/report.md: the record freezes it")
    with open(report_path, "rb") as f:
        report_digest = hashlib.sha256(f.read()).hexdigest()
    if gitutil.git(["status", "--porcelain", "--untracked-files=normal"], wt).strip():
        raise LaunchRefused("uncommitted changes: commit them, then verify")
    base = ev.get("base") or b["base_sha"]          # the base the evidence was made against, not the launch-time one
    if not isinstance(base, str) or not re.match(r"^[0-9a-f]{40}$", base):
        raise LaunchRefused("the evidence names no commit id as its base (%r): verify again" % str(base)[:40])
    # The scope is never narrowed by the evidence: its base must descend from the launch commit, be on the target as last
    # fetched, and be in the task branch; an older base only widens the diff.
    target = "refs/remotes/origin/" + b["target"].split("refs/heads/", 1)[-1]
    def _anc(a, d):
        return subprocess.run(["git", "-C", wt, "merge-base", "--is-ancestor", a, d], capture_output=True).returncode == 0
    if not (_anc(b["base_sha"], base) and _anc(base, "HEAD") and _anc(base, target)):
        raise LaunchRefused("the evidence's base %s is not a commit of %s that this branch contains: verify again"
                            % (str(base)[:12], target))
    from .policy import PROTECTED
    from .selection import scope
    outside, prot = scope(gitutil.changed_files(wt, base), b.get("paths") or [], PROTECTED)
    if outside or prot:                             # the parser can miss a write; the diff cannot
        raise LaunchRefused("the change leaves the item's paths (%s): nothing is published"
                            % ", ".join((outside + prot)[:5]))
    rec = {"artifact_type": "publication-record", "schema_version": 1, "item": b["item"], "generation": b["generation"],
           "branch": b["branch"], "head": gitutil.head(wt), "tree": tree, "verify_digest": verify.digest(wt),
           "report_digest": report_digest, "target": b["target"], "factory_release": RELEASE, "base": base}
    with open(os.path.join(b["state_dir"], "publication-record.json"), "w", encoding="utf-8") as f:
        json.dump(rec, f, indent=1)
    return rec


def push(binding_path, remote="origin"):
    """The person's push: the record is frozen first; the push carries exactly the recorded head."""
    rec = publication_record(binding_path)
    b = BND.load(binding_path)
    gitutil.git(["push", remote, "%s:refs/heads/%s" % (rec["head"], rec["branch"])], b["worktree"])
    remote_head = gitutil.git(["ls-remote", remote, "refs/heads/" + rec["branch"]], b["worktree"]).split()[0]
    if remote_head != rec["head"]:
        raise LaunchRefused("the remote branch is %s, not the recorded head %s" % (remote_head[:12], rec["head"][:12]))
    return rec


if __name__ == "__main__":
    sys.exit("use: python -m factory launch ...")

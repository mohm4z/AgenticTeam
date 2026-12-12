# -*- coding: utf-8 -*-
"""Azure Repos pull requests and merge checks for the /ipush-to-main-branches skill. Run from the repository root.

    python ipush-pr.py probe                                        the API answers? (no PR is made)
    python ipush-pr.py status <branch>                              every PR from <branch> or <branch>-<target>
    python ipush-pr.py open <branch> <target>                       active PRs into <target> from <branch> or <branch>-<target>:
                                                                    prints NONE | ONE <id> <source> | MANY <ids>
    python ipush-pr.py conflicts <ref> <target>                     CLEAN <tree> | CONFLICT <paths…> | ERROR <why>; exit 0 / 1 / 2
    python ipush-pr.py materialize <tree> <parent1> <parent2> <dir> a detached worktree of that merged tree, for the checks,
                                                                    its packages linked and its vitest wrapper written beside it
    python ipush-pr.py unmaterialize <dir>                          remove it and its wrapper
    python ipush-pr.py create <source> <target> <title-file> <description-file>   target: main | development | testing | qa
    python ipush-pr.py snapshot <branch> <file>                     the lanes board's PRS.json: per target, the newest PR from
                                                                    <branch> or <branch>-<target> and its status; the branch is
                                                                    CRs/CR-<n> or sprint/NN
    python ipush-pr.py task <source> <sprint/NN> <id> <title-file> <description-file> [--dry-run]
                                                                    a task's pull request into its sprint branch, the work item <id>
                                                                    linked: REUSED <pr> <link> | CREATED <pr> <link>; with
                                                                    --dry-run no credential is read, nothing is called and the body is
                                                                    printed as one JSON line

The token comes from `git credential fill` for the origin remote's host and user - the same store a `git push` uses -
and is never printed, logged or written. Nothing here merges, completes, approves or votes on anything.
"""
import base64, io, json, os, re, subprocess, sys, time, urllib.error, urllib.request
from datetime import datetime, timezone

sys.stdout.reconfigure(encoding="utf-8")
API = "7.1"
TARGETS = ("main", "development", "testing", "qa")
# a work item: the team's branch shapes, as common.sh's branch_kind spells them — a sprint of two or three digits (A12), and a task
# branch <feature|bugfix>/<id>-<two to five lower-case words> (group 2 the id); each is matched against the whole name (re.fullmatch,
# so a name followed by a line break is none)
SPRINT_BRANCH = r"sprint/[0-9]{2,3}"
TASK_BRANCH = r"(feature|bugfix)/([1-9][0-9]{0,8})-[a-z0-9]+(-[a-z0-9]+){1,4}"
# EH-71 (B2): the snapshot's whole deadline, every lookup together; the clock it reads (a check stands in for both).
SNAPSHOT_SECONDS = 30
clock = time.monotonic


def git(*args, check=True, text_input=None):
    p = subprocess.run(["git", *args], input=text_input, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if check and p.returncode != 0:
        sys.exit("git %s failed (%d): %s" % (args[0], p.returncode, p.stderr.strip()[:300]))
    return p


def remote():
    url = git("remote", "get-url", "origin").stdout.strip()
    m = re.match(r"https://(?:(?P<user>[^@/]+)@)?dev\.azure\.com/(?P<org>[^/]+)/(?P<project>[^/]+)/_git/(?P<repo>[^/]+?)(?:\.git)?$", url)
    if not m:
        sys.exit("origin is not an Azure Repos HTTPS remote: " + re.sub(r"https://[^@]*@", "https://<user>@", url))
    return m.groupdict()


def token(user):
    """The stored credential for dev.azure.com, exactly as git would use it for a push. Never printed."""
    ask = "protocol=https\nhost=dev.azure.com\n" + ("username=%s\n" % user if user else "") + "\n"
    out = git("credential", "fill", text_input=ask).stdout
    fields = dict(line.split("=", 1) for line in out.splitlines() if "=" in line)
    if "password" not in fields:
        sys.exit("git holds no credential for dev.azure.com; push once from a terminal, then retry")
    return fields.get("username", user or ""), fields["password"]


def call(method, path, body=None, timeout=60):
    r = remote()
    user, secret = token(r["user"])
    url = "https://dev.azure.com/%s/%s/_apis/git/repositories/%s/%s%sapi-version=%s" % (
        r["org"], r["project"], r["repo"], path, "&" if "?" in path else "?", API)
    data = json.dumps(body).encode("utf-8") if body is not None else None
    # A PAT is Basic with any user name; an OAuth token from the credential manager is Bearer. Try the one that fits.
    schemes = [("Basic", base64.b64encode((":" + secret).encode()).decode())]
    if secret.count(".") >= 2:
        schemes.insert(0, ("Bearer", secret))
    last = None
    for scheme, value in schemes:
        req = urllib.request.Request(url, data=data, method=method)
        req.add_header("Authorization", scheme + " " + value)
        req.add_header("Content-Type", "application/json")
        req.add_header("Accept", "application/json")
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                return resp.status, json.loads(resp.read().decode("utf-8") or "null"), r
        except urllib.error.HTTPError as e:
            last = (e.code, e.read().decode("utf-8", errors="replace")[:300])
            if e.code not in (401, 203):
                break
    sys.exit("Azure DevOps answered %s: %s" % last)


def link(r, pr_id):
    return "https://dev.azure.com/%s/%s/_git/%s/pullrequest/%d" % (r["org"], r["project"], r["repo"], pr_id)


def sources_of(branch):
    return [branch] + ["%s-%s" % (branch, t) for t in TARGETS]


def active_into(target, branch):
    """Active PRs into <target> whose source is <branch> or one of its helpers."""
    status, body, r = call("GET", "pullrequests?searchCriteria.targetRefName=refs/heads/%s&searchCriteria.status=active" % target)
    wanted = {"refs/heads/" + s for s in sources_of(branch)}
    return [pr for pr in body.get("value", []) if pr["sourceRefName"] in wanted], r


def cmd_probe():
    status, body, r = call("GET", "pullrequests?searchCriteria.status=active")
    print("api ok: HTTP %d, %d active pull request(s) in %s/%s/%s" % (status, len(body.get("value", [])), r["org"], r["project"], r["repo"]))


def cmd_status(branch):
    found = 0
    for source in sources_of(branch):
        status, body, r = call("GET", "pullrequests?searchCriteria.sourceRefName=refs/heads/%s&searchCriteria.status=all" % source)
        for pr in sorted(body.get("value", []), key=lambda p: p["pullRequestId"]):
            found += 1
            votes = ", ".join("%s %s" % (v["displayName"], {10: "approved", 5: "approved with suggestions", 0: "no vote", -5: "waiting for author", -10: "rejected"}.get(v.get("vote", 0), v.get("vote"))) for v in pr.get("reviewers", []))
            print("PR %d  %s -> %s  status=%s  merge=%s  votes: %s" % (
                pr["pullRequestId"], source, pr["targetRefName"].replace("refs/heads/", ""), pr["status"], pr.get("mergeStatus"), votes or "none"))
            print("   " + link(r, pr["pullRequestId"]) + "  " + pr["title"])
    if not found:
        print("no pull request from", branch, "or its helpers")


def cmd_open(branch, target):
    prs, r = active_into(target, branch)
    if not prs:
        print("NONE")
    elif len(prs) == 1:
        print("ONE %d %s %s" % (prs[0]["pullRequestId"], prs[0]["sourceRefName"].replace("refs/heads/", ""), link(r, prs[0]["pullRequestId"])))
    else:
        print("MANY " + " ".join(str(pr["pullRequestId"]) for pr in prs))


def cmd_conflicts(ref, target):
    """Three outcomes, as git merge-tree documents them: 0 clean, 1 conflicts, anything else an error."""
    ids = []
    for name in (ref, "origin/" + target):
        p = git("rev-parse", "--verify", "--quiet", name + "^{commit}", check=False)
        if p.returncode != 0:
            print("ERROR no such commit:", name); sys.exit(2)
        ids.append(p.stdout.strip())
    p = subprocess.run(["git", "merge-tree", "--write-tree", "--name-only", "-z", "--messages", ids[1], ids[0]],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    if p.returncode == 0:
        print("CLEAN", p.stdout.split("\0")[0].strip()); sys.exit(0)
    if p.returncode == 1:
        # tree id, NUL, the conflicted file names one per NUL up to an empty record, then the informational messages
        # as records of <count> <path>×count <conflict type> <message>.
        records = p.stdout.split("\0")
        tree, rest = records[0].strip(), records[1:]
        paths = []
        for rec in rest:
            if rec == "":
                break
            paths.append(rec)
        messages, i = [], len(paths) + 1
        while i < len(rest) and rest[i].strip().isdigit():
            n = int(rest[i]); kind, text = rest[i + n + 1] if i + n + 1 < len(rest) else "", rest[i + n + 2] if i + n + 2 < len(rest) else ""
            if kind.startswith("CONFLICT"):
                messages.append("%s: %s" % (kind, text.strip().replace("\n", " ")))
            i += n + 3
        print("CONFLICT", tree, "paths:", " ".join(paths) if paths else "(none listed)")
        for m in messages[:20]:
            print("   " + m[:200])
        sys.exit(1)
    print("ERROR git merge-tree exit %d: %s" % (p.returncode, p.stderr.strip()[:300])); sys.exit(2)


def winpath(p):
    """A Git-Bash path (/c/Users/…) or a forward-slash one as Windows' own tools want it (drive letter, backslashes)."""
    m = re.match(r"^/([a-zA-Z])/(.*)$", p)
    if m:
        p = m.group(1).upper() + ":/" + m.group(2)
    return os.path.normpath(p)


VITEST_WRAPPER_SUFFIX = ".vitest.config.mts"


def wrapper_path(path):
    """Where a materialized worktree's vitest wrapper lives: beside the worktree, outside the repository, as the gates' and lanes' do."""
    return path.rstrip("/\\") + VITEST_WRAPPER_SUFFIX


def bash_path(p):
    """The forward-slash form Git Bash takes as an argument."""
    return winpath(p).replace("\\", "/")


def registered_worktree(path):
    """Whether git lists <path> among its worktrees."""
    listing = git("worktree", "list", "--porcelain", check=False).stdout
    want = os.path.normcase(winpath(path))
    return any(line.startswith("worktree ") and os.path.normcase(winpath(line[len("worktree "):].strip())) == want for line in listing.splitlines())


def cmd_materialize(tree, parent1, parent2, path):
    """A detached worktree of the merged tree, with the client's packages linked in the way the gates' are (common.sh's
    link_packages: the junction and the vitest wrapper beside the worktree), so the checks can run on it. Exit 0 and
    «node_modules linked wrapper <file>» when both exist; «NOT linked» with no wrapper when the main checkout has no packages;
    exit 1 with the reason on stderr when link_packages fails."""
    wrapper = wrapper_path(path)
    if os.path.lexists(wrapper):
        sys.exit("wrapper path already exists: " + wrapper)
    commit = git("commit-tree", tree, "-p", parent1, "-p", parent2, "-m", "ipush check of merged tree %s" % tree).stdout.strip()
    git("worktree", "add", "--detach", path, commit)
    root = winpath(git("rev-parse", "--show-toplevel").stdout.strip())
    nm_src = os.path.join(root, "frontend", "project-web", "node_modules")
    nm_dst = os.path.join(winpath(path), "frontend", "project-web", "node_modules")
    status = "worktree %s commit %s node_modules %s wrapper %s"
    if not os.path.isdir(nm_src):
        print(status % (path, commit, "NOT linked", wrapper))
        return
    title = "Check " + os.path.basename(path.rstrip("/\\"))
    link = subprocess.run(["bash", "-c", 'source "$1/tools/pipeline/common.sh" && link_packages "$2" "$1" "$3" "$4"', "bash",
                           bash_path(root), bash_path(path), bash_path(wrapper), title], capture_output=True, text=True, encoding="utf-8", errors="replace")
    why = ("link_packages exited %d: %s" % (link.returncode, link.stderr.strip()[:300]) if link.returncode != 0
           else "missing node_modules junction: " + nm_dst if not os.path.isdir(nm_dst)
           else "missing vitest wrapper: " + wrapper if not os.path.isfile(wrapper) else "")
    print(status % (path, commit, "NOT linked" if why else "linked", wrapper))
    if why:
        sys.exit(why)


def cmd_unmaterialize(path):
    ours = registered_worktree(path)   # a wrapper beside a path git does not know is not ours to delete
    nm_dst = os.path.join(winpath(path), "frontend", "project-web", "node_modules")
    if os.path.lexists(nm_dst):
        subprocess.run(["cmd", "/c", "rmdir", nm_dst], capture_output=True)   # removes the junction only
    git("worktree", "remove", "--force", path, check=False)
    git("worktree", "prune", check=False)
    if ours and os.path.lexists(wrapper_path(path)):
        os.remove(wrapper_path(path))
    print("removed", path)


def cmd_create(source, target, title_file, description_file):
    if target not in TARGETS:
        sys.exit("target must be one of " + ", ".join(TARGETS))
    if source == target:
        sys.exit("source and target are the same branch")
    title = io.open(title_file, encoding="utf-8").read().strip()
    description = io.open(description_file, encoding="utf-8").read().strip()
    status, existing, r = call("GET", "pullrequests?searchCriteria.sourceRefName=refs/heads/%s&searchCriteria.targetRefName=refs/heads/%s&searchCriteria.status=active" % (source, target))
    if existing.get("value"):
        pr = existing["value"][0]
        print("REUSED %d %s" % (pr["pullRequestId"], link(r, pr["pullRequestId"]))); return
    body = {"sourceRefName": "refs/heads/" + source, "targetRefName": "refs/heads/" + target, "title": title, "description": description}
    status, pr, r = call("POST", "pullrequests", body)
    print("CREATED %d %s" % (pr["pullRequestId"], link(r, pr["pullRequestId"])))


def created(pr):
    """A pull request's creation time as a pair that sorts in time order, whatever digits its fraction has; ("", 0.0) with none."""
    m = re.match(r"(\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d)(\.\d+)?", pr.get("creationDate") or "")
    return (m.group(1), float(m.group(2) or 0)) if m else ("", 0.0)


def newest_per_target(branch, found):
    """EH-71 (R1, A6): per target, the pull request with the latest creation date - the higher id on a tie - among those into it from
    <branch> or its own helper <branch>-<target>; its id and status, or none."""
    rows = []
    for t in TARGETS:
        wanted = {"refs/heads/" + branch, "refs/heads/%s-%s" % (branch, t)}
        prs = [pr for pr in found if pr.get("sourceRefName") in wanted and pr.get("targetRefName") == "refs/heads/" + t
               and pr.get("status") in ("active", "completed", "abandoned")]
        best = max(prs, key=lambda pr: (created(pr), pr["pullRequestId"]), default=None)
        rows.append({"target": t, "id": best["pullRequestId"] if best else None, "status": best["status"] if best else "none"})
    return rows


def cmd_task(source, target, item_id, title_file, description_file, dry_run=False):
    """a work item: a task branch's pull request into its sprint branch, the work item linked. It refuses a target that is not a sprint
    and a source that is not a whole task branch of <id> (TASK_BRANCH: no slug, an upper-case or a six-word slug are none)."""
    if not re.fullmatch(SPRINT_BRANCH, target):
        sys.exit("task: the target must be sprint/NN, not " + target)
    shape = re.fullmatch(TASK_BRANCH, source)
    if not re.fullmatch(r"[1-9][0-9]{0,8}", item_id) or not shape or shape.group(2) != item_id:
        sys.exit("task: %s is not a task branch of work item %s" % (source, item_id))
    title = io.open(title_file, encoding="utf-8").read().strip()
    description = io.open(description_file, encoding="utf-8").read().strip()
    body = {"sourceRefName": "refs/heads/" + source, "targetRefName": "refs/heads/" + target, "title": title, "description": description,
            "workItemRefs": [{"id": item_id}]}
    if dry_run:
        print("DRY-RUN POST pullrequests")
        print(json.dumps(body, ensure_ascii=False))
        return
    status, existing, r = call("GET", "pullrequests?searchCriteria.sourceRefName=refs/heads/%s&searchCriteria.targetRefName=refs/heads/%s&searchCriteria.status=active" % (source, target))
    if existing.get("value"):
        pr = existing["value"][0]["pullRequestId"]
        status, linked, r = call("GET", "pullRequests/%d/workitems" % pr)
        if item_id not in [str(w.get("id")) for w in linked.get("value", [])]:
            print("REUSED %d %s — work item %s not linked; link it in the pull request" % (pr, link(r, pr), item_id))
            sys.exit(1)
        print("REUSED %d %s" % (pr, link(r, pr))); return
    status, pr, r = call("POST", "pullrequests", body)
    print("CREATED %d %s" % (pr["pullRequestId"], link(r, pr["pullRequestId"])))


def cmd_snapshot(branch, path):
    """EH-71 (R1, B2): the lanes board's PRS.json, written whole through a temporary file renamed over it - or, when a lookup fails or
    the 30-second deadline passes, nothing written (the previous file and its own «at» stay), one line on stderr, exit 1."""
    if not re.fullmatch(r"CRs/CR-[0-9]+|%s" % SPRINT_BRANCH, branch):
        sys.exit("snapshot: the branch must be CRs/CR-<n> or sprint/NN, not " + branch)
    path = winpath(path)
    start, found = clock(), []
    try:
        for source in sources_of(branch):
            left = SNAPSHOT_SECONDS - (clock() - start)
            if left <= 0:
                raise TimeoutError("the %d-second deadline passed after %d of %d lookups" % (SNAPSHOT_SECONDS, len(found), len(sources_of(branch))))
            status, body, r = call("GET", "pullrequests?searchCriteria.sourceRefName=refs/heads/%s&searchCriteria.status=all" % source, timeout=left)
            found.append((body or {}).get("value", []))
        if clock() - start > SNAPSHOT_SECONDS:
            raise TimeoutError("the %d-second deadline passed during the last lookup" % SNAPSHOT_SECONDS)
        rows = newest_per_target(branch, [pr for prs in found for pr in prs])
        snapshot = {"at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), "branch": branch, "targets": rows}
        temporary = "%s.tmp-%d" % (path, os.getpid())
        try:
            with io.open(temporary, "w", encoding="utf-8", newline="\n") as f:
                f.write(json.dumps(snapshot, indent=2) + "\n")
            os.replace(temporary, path)
        finally:
            if os.path.exists(temporary):
                os.remove(temporary)
    except (SystemExit, Exception) as e:   # call() stops with SystemExit; a dead network is an OSError; neither carries the token
        reason = e.code if isinstance(e, SystemExit) else "%s: %s" % (type(e).__name__, e)
        print("SNAPSHOT FAILED - %s; %s left as it was" % (str(reason)[:300], path), file=sys.stderr)
        sys.exit(1)
    print("SNAPSHOT %s - %s" % (path, ", ".join("%s %s%s" % (t["target"], t["status"], " #%d" % t["id"] if t["id"] is not None else "") for t in rows)))


def main():
    a = sys.argv[1:]
    cmd = a[0] if a else "probe"
    try:
        if cmd == "probe": cmd_probe()
        elif cmd == "status": cmd_status(a[1])
        elif cmd == "open": cmd_open(a[1], a[2])
        elif cmd == "conflicts": cmd_conflicts(a[1], a[2])
        elif cmd == "materialize": cmd_materialize(a[1], a[2], a[3], a[4])
        elif cmd == "unmaterialize": cmd_unmaterialize(a[1])
        elif cmd == "create": cmd_create(a[1], a[2], a[3], a[4])
        elif cmd == "snapshot": cmd_snapshot(a[1], a[2])
        elif cmd == "task": cmd_task(a[1], a[2], a[3], a[4], a[5], dry_run=a[6:] == ["--dry-run"])
        else: sys.exit(__doc__)
    except IndexError:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()

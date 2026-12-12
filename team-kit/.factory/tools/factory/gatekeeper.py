"""The protected publisher and completer: the two gates of every pull request, run only by the factory's protected pipelines
(factory-publisher, factory-completer) under the project's build service identity — never on a person's PC, never in an agent's
session.

The publisher checks a person's publication bundle (the launcher's frozen record, the evidence and the frozen report) against
the pull request and the item as they are now, then posts the required status factory/publication on the PR's current
iteration. The completer re-reads everything immediately before completion — the publication status and the run that posted it,
the bundle that run checked, the claim, the description (a display copy, never trusted) and every other blocking policy — then
posts factory/completion and completes the PR with a squash merge of exactly the published head.

The person's side is here too: open_pr creates the PR from the frozen record and queues the publisher; request_completion
queues the completer. Both use the person's token; neither can post a status the policies count.
"""
import base64
import binascii
import hashlib
import json
import os
import subprocess
import re
import time
import zlib

from . import boards as B
from . import prprep

PUBLISHER = "factory-publisher"
COMPLETER = "factory-completer"
GENRE = "factory"
STATUS_POLICY_TYPE = "cbdc66da-9728-4af8-aada-9a5a32e4a226"
# Azure evaluates this one against the PR's pending completion options, empty until a completion names its strategy, so its
# evaluation reads rejected on a correct PR; the completer reads whether it allows the squash it will ask for.
MERGE_STRATEGY_POLICY_TYPE = "fa4e907d-c16b-4a4c-9dfa-4916e5d171ab"
MAX_BUNDLE = 256 * 1024
MAX_STATUS_TEXT = 400
COMPLETION_WAIT_SECONDS = 120
RECORD_FIELDS = {"item": int, "generation": int, "branch": str, "head": str, "tree": str, "verify_digest": str,
                 "report_digest": str, "target": str}


class Refused(Exception):
    pass


def sha256(data):
    return hashlib.sha256(data).hexdigest()


# ---- the bundle the person hands the publisher ----

def make_bundle(record, evidence_bytes, report_bytes):
    body = json.dumps({"record": record, "evidence": base64.b64encode(evidence_bytes).decode(),
                       "report": base64.b64encode(report_bytes).decode()}, sort_keys=True).encode()
    return base64.b64encode(zlib.compress(body, 9)).decode()


def read_bundle(text):
    """(record, evidence bytes, report bytes); refused when malformed, oversized or missing a record field."""
    try:
        packed = base64.b64decode((text or "").strip(), validate=True)
        inflater = zlib.decompressobj()
        body = inflater.decompress(packed, MAX_BUNDLE * 2 + 1)
    except (binascii.Error, ValueError, zlib.error):
        raise Refused("the publication bundle is not a bundle the factory made")
    if len(body) > MAX_BUNDLE * 2 or inflater.unconsumed_tail:
        raise Refused("the publication bundle is larger than %d bytes" % MAX_BUNDLE)
    try:
        data = json.loads(body.decode("utf-8"))
        rec, ev, rep = data["record"], base64.b64decode(data["evidence"]), base64.b64decode(data["report"])
    except (ValueError, KeyError, TypeError, binascii.Error):
        raise Refused("the publication bundle is not a bundle the factory made")
    if len(ev) + len(rep) > MAX_BUNDLE:
        raise Refused("the publication bundle is larger than %d bytes" % MAX_BUNDLE)
    missing = [k for k, t in RECORD_FIELDS.items() if not isinstance(rec.get(k), t) or isinstance(rec.get(k), bool)]
    if missing:
        raise Refused("the publication record lacks %s" % ", ".join(missing))
    return rec, ev, rep


# ---- where a gate may run ----

def check_pipeline(kind, env=None):
    """The gates run only in their own protected pipeline, on the main branch of the repository that holds it (the kit is copied into
    the product's repository, so the pipeline, its template and the factory's code are that repository's main). Returns that
    repository's id: a gate judges only its own repository's pull requests, since a project may hold several repositories, each
    with its own pair of gates."""
    env = os.environ if env is None else env
    want = {"publisher": PUBLISHER, "completer": COMPLETER}[kind]
    problems = []
    if env.get("TF_BUILD", "").lower() != "true":
        problems.append("not inside a pipeline run")
    if env.get("BUILD_DEFINITIONNAME") != want:
        problems.append("the pipeline is %r, not %s" % (env.get("BUILD_DEFINITIONNAME"), want))
    if env.get("BUILD_SOURCEBRANCH") != "refs/heads/main":
        problems.append("the run is on %s@%s, not on refs/heads/main" % (env.get("BUILD_REPOSITORY_NAME"), env.get("BUILD_SOURCEBRANCH")))
    if not env.get("BUILD_REPOSITORY_ID"):
        problems.append("the run names no repository")
    if problems:
        raise Refused("the %s refuses to run: %s" % (kind, "; ".join(problems)))
    return env["BUILD_REPOSITORY_ID"]


def _own(repo, own_repo, pr_id):
    if own_repo and repo != own_repo:
        return ["PR %d is in another repository (%s): only that repository's own gates judge it" % (pr_id, repo)]
    return []


# ---- the checks both gates share ----

def _norm(text):
    return (text or "").replace("\r\n", "\n").strip()


def _short(text):
    return text if len(text) <= MAX_STATUS_TEXT else text[:MAX_STATUS_TEXT - 1] + "…"


def _current(api, pr_id):
    """The PR, its repository, its head and its latest iteration, refused unless the PR is active and settled."""
    pr = api.pr(pr_id)
    if pr.get("status") != "active":
        raise Refused("PR %d is %s, not active" % (pr_id, pr.get("status")))
    repo = pr["repository"]["id"]
    head = pr["lastMergeSourceCommit"]["commitId"]
    last = max(api.iterations(repo, pr_id), key=lambda i: i["id"])
    if last["sourceRefCommit"]["commitId"] != head:
        raise Refused("PR %d's latest iteration %d is %s, its source %s: the push has not settled" % (
            pr_id, last["id"], last["sourceRefCommit"]["commitId"][:12], head[:12]))
    return pr, repo, head, last["id"]


def check_publication(api, pr, repo, head, rec, ev_bytes, report_bytes):
    """Every reason the record does not hold for this PR as it is now; empty when it holds."""
    reasons = []
    pr_id, item = pr["pullRequestId"], rec["item"]
    if rec["head"] != head:
        reasons.append("the record is for commit %s; PR %d's current iteration is %s, and a publication binds only the current "
                       "iteration" % (rec["head"][:12], pr_id, head[:12]))
    if pr["sourceRefName"] != "refs/heads/" + rec["branch"]:
        reasons.append("the record is for branch %s; PR %d's source is %s" % (rec["branch"], pr_id, pr["sourceRefName"]))
    if pr["targetRefName"] != rec["target"]:
        reasons.append("the record is for target %s; PR %d's target is %s" % (rec["target"], pr_id, pr["targetRefName"]))
    linked = sorted(api.pr_work_items(repo, pr_id))
    if linked != [item]:
        reasons.append("PR %d is linked to %s; the record is for item %d alone" % (pr_id, linked or "no item", item))
    prefix = "AB#%d " % item
    if not pr.get("title", "").startswith(prefix):
        reasons.append("PR %d's title does not start with %s" % (pr_id, prefix.strip()))
    fields = api.item(item)["fields"]
    if not fields.get(B.FIELD_CLAIM_PC):
        reasons.append("item %d is not claimed" % item)
    generation = int(fields.get(B.FIELD_CLAIM_GEN) or 0)
    if generation != rec["generation"]:
        reasons.append("item %d's claim generation is %d; the record holds %d" % (item, generation, rec["generation"]))
    assignee = (fields.get("System.AssignedTo") or {}).get("id")
    if not assignee or assignee != (pr.get("createdBy") or {}).get("id"):
        reasons.append("PR %d's author is not item %d's Assigned To" % (pr_id, item))
    if sha256(ev_bytes) != rec["verify_digest"]:
        reasons.append("the evidence is not the one the record binds")
    if sha256(report_bytes) != rec["report_digest"]:
        reasons.append("the report is not the one the record binds")
    try:
        ev = json.loads(ev_bytes.decode("utf-8"))
        report = report_bytes.decode("utf-8")
    except (ValueError, UnicodeDecodeError):
        return reasons + ["the evidence or the report is not readable text"]
    if ev.get("ok") is not True:
        reasons.append("the evidence is not green")
    tree = api.commit_tree(repo, head)
    if ev.get("tree") != tree or rec["tree"] != tree:
        reasons.append("the evidence was made on tree %s; PR %d's head has tree %s" % (str(ev.get("tree"))[:12], pr_id, tree[:12]))
    try:
        shown = prprep.prepare(item, pr.get("title", "")[len(prefix):], report, ev, rec)
    except (prprep.PrepRefused, KeyError, TypeError) as e:
        reasons.append("the report cannot make the PR description: %s" % e)
    else:
        if _norm(pr.get("description")) != _norm(shown["description"]):
            reasons.append("PR %d's description is not the display copy of the record's report: it was edited after the "
                           "publication" % pr_id)
    return reasons


def _status(name, iteration, run_url, state, description):
    return {"state": state, "description": _short(description), "context": {"genre": GENRE, "name": name},
            "iterationId": iteration, "targetUrl": run_url}


# ---- the publisher ----

def publish(api, pr_id, bundle_text, run_url, stage_dir=None, post=True, own_repo=None):
    """Checks the bundle against PR pr_id now. stage_dir: writes the three checked files there (the run's display artifact).
    post: posts the status; a refusal always posts a failed status on the current iteration and raises. own_repo: the
    gate's own repository (check_pipeline), whose pull requests alone it judges."""
    rec, ev_bytes, report_bytes = read_bundle(bundle_text)
    pr, repo, head, iteration = _current(api, pr_id)
    reasons = _own(repo, own_repo, pr_id) or check_publication(api, pr, repo, head, rec, ev_bytes, report_bytes)
    if reasons:
        api.post_status(repo, pr_id, _status("publication", iteration, run_url, "failed", reasons[0]))
        raise Refused("; ".join(reasons))
    if stage_dir:
        os.makedirs(stage_dir, exist_ok=True)
        for name, data in (("publication-record.json", json.dumps(rec, indent=1, sort_keys=True).encode()),
                           ("evidence.json", ev_bytes), ("report.md", report_bytes)):
            with open(os.path.join(stage_dir, name), "wb") as f:
                f.write(data)
    if post:
        api.post_status(repo, pr_id, _status("publication", iteration, run_url, "succeeded",
                                             "item %d, generation %d, head %s, evidence %s" % (
                                                 rec["item"], rec["generation"], head[:12], rec["verify_digest"][:12])))
    return {"pr": pr_id, "iteration": iteration, "head": head, "item": rec["item"], "posted": bool(post)}


# ---- the completer ----

def _run_id(url):
    m = re.search(r"[?&]buildId=(\d+)", url or "")
    return int(m.group(1)) if m else None


def _is(cfg, name):
    s = cfg.get("settings") or {}
    return cfg["type"]["id"] == STATUS_POLICY_TYPE and s.get("statusGenre") == GENRE and s.get("statusName") == name


def check_completion(api, pr_id, own_repo=None):
    """(pr, repo, head, iteration, reasons) for completing PR pr_id now; reasons is empty when it may complete."""
    pr, repo, head, iteration = _current(api, pr_id)
    reasons = _own(repo, own_repo, pr_id)
    if reasons:
        return pr, repo, head, iteration, reasons
    if pr.get("autoCompleteSetBy"):
        reasons.append("auto-complete is set on PR %d: the factory completes a PR only through the completer" % pr_id)
    evaluations = api.evaluations(pr)
    publication = [e["configuration"] for e in evaluations if _is(e["configuration"], "publication")]
    author = ((publication[0].get("settings") or {}).get("authorId") if publication else None)
    if not author:
        return pr, repo, head, iteration, reasons + ["no blocking factory/publication policy names its author on PR %d" % pr_id]
    pubs = [s for s in api.statuses(repo, pr_id) if s.get("context") == {"genre": GENRE, "name": "publication"}
            and s.get("iterationId") == iteration and (s.get("createdBy") or {}).get("id") == author]
    if not pubs:
        return pr, repo, head, iteration, reasons + [
            "PR %d has no publication by the protected publisher for its current iteration %d" % (pr_id, iteration)]
    last = max(pubs, key=lambda s: s["id"])
    if last.get("state") != "succeeded":
        return pr, repo, head, iteration, reasons + [
            "the latest publication for iteration %d is %s: %s" % (iteration, last.get("state"), last.get("description", ""))]
    run = api.run(_run_id(last.get("targetUrl"))) if _run_id(last.get("targetUrl")) else {}
    if (run.get("definition") or {}).get("name") != PUBLISHER or run.get("result") != "succeeded" \
            or run.get("sourceBranch") != "refs/heads/main":
        return pr, repo, head, iteration, reasons + [
            "the publication's run %s is not a successful run of the protected publisher on main" % run.get("id", "?")]
    if (run.get("repository") or {}).get("id") != repo:
        return pr, repo, head, iteration, reasons + [
            "the publication's run %s is a publisher of another repository (%s)" % (run.get("id", "?"),
                                                                                (run.get("repository") or {}).get("id"))]
    params = run.get("templateParameters") or {}
    if str(params.get("pr")) != str(pr_id):
        return pr, repo, head, iteration, reasons + [
            "the publication's run was for PR %s, not PR %d" % (params.get("pr"), pr_id)]
    rec, ev_bytes, report_bytes = read_bundle(params.get("bundle"))
    reasons += check_publication(api, pr, repo, head, rec, ev_bytes, report_bytes)
    for e in evaluations:
        cfg = e["configuration"]
        if not cfg.get("isEnabled") or not cfg.get("isBlocking") or _is(cfg, "completion"):
            continue
        if cfg["type"]["id"] == MERGE_STRATEGY_POLICY_TYPE:
            if not (cfg.get("settings") or {}).get("allowSquash"):
                reasons.append("the merge-strategy policy does not allow a squash merge")
            continue
        if e.get("status") != "approved":
            reasons.append("the policy %s is %s" % (cfg["type"].get("displayName", cfg["type"]["id"]), e.get("status")))
    return pr, repo, head, iteration, reasons


def complete(api, pr_id, run_url, sleep=time.sleep, wait_seconds=COMPLETION_WAIT_SECONDS, own_repo=None):
    """Checks, posts factory/completion, checks once more immediately before completing, then completes exactly the head."""
    pr, repo, head, iteration, reasons = check_completion(api, pr_id, own_repo)
    if reasons:
        api.post_status(repo, pr_id, _status("completion", iteration, run_url, "failed", reasons[0]))
        raise Refused("; ".join(reasons))
    api.post_status(repo, pr_id, _status("completion", iteration, run_url, "succeeded", "checked head %s" % head[:12]))
    pr, repo, head_now, iteration_now, reasons = check_completion(api, pr_id, own_repo)
    if not reasons and (head_now, iteration_now) != (head, iteration):
        reasons = ["PR %d moved to %s during the completion" % (pr_id, head_now[:12])]
    if reasons:
        api.post_status(repo, pr_id, _status("completion", iteration_now, run_url, "failed", reasons[0]))
        raise Refused("; ".join(reasons))
    try:
        api.complete(repo, pr_id, head, pr["title"])
        for _ in range(max(1, wait_seconds // 5)):
            now = api.pr(pr_id)
            if now.get("status") == "completed":
                return {"pr": pr_id, "head": head, "merge": (now.get("lastMergeCommit") or {}).get("commitId")}
            sleep(5)
        raise Refused("PR %d did not complete within %d s: merge status %s" % (pr_id, wait_seconds, now.get("mergeStatus")))
    except Exception as e:
        # The succeeded mark must not outlive a completion that did not land: anyone allowed to complete could then merge
        # outside the gate (T3 rehearsal, PR 259).
        api.post_status(repo, pr_id, _status("completion", iteration, run_url, "failed", str(e)[:400]))
        raise


# ---- the person's side ----

def probe(worktree, target, source):
    """Would source merge into target cleanly? git merge-tree, nothing written to any branch: [] when clean, else the
    conflicted paths. An exit of 128 or more is an error, never a conflict."""
    r = subprocess.run(["git", "-c", "core.quotepath=off", "merge-tree", "--write-tree", "--name-only", "--no-messages", "-z",
                        target, source], cwd=worktree, capture_output=True)
    if r.returncode == 0:
        return []
    if r.returncode == 1:
        parts = [p.decode("utf-8", "replace") for p in r.stdout.split(b"\0") if p]
        return sorted(set(parts[1:])) or ["(unnamed)"]      # the first entry is the tree id
    raise Refused("git merge-tree failed (exit %d): %s" % (r.returncode, r.stderr.decode("utf-8", "replace").strip()[:200]))


def open_pr(api, binding, record, boards):
    """Creates (or refreshes) the PR from the frozen record and queues the publisher. The evidence and the report on disk must
    still be the bytes the record froze."""
    wt = binding["worktree"]
    with open(os.path.join(wt, ".verify", "evidence.json"), "rb") as f:
        ev_bytes = f.read()
    with open(os.path.join(wt, ".verify", "report.md"), "rb") as f:
        report_bytes = f.read()
    if sha256(ev_bytes) != record["verify_digest"] or sha256(report_bytes) != record["report_digest"]:
        raise Refused("the evidence or the report changed after the push: verify and push again")
    title = boards.get(record["item"])["fields"].get("System.Title", "work")
    shown = prprep.prepare(record["item"], title, report_bytes.decode("utf-8"), json.loads(ev_bytes.decode("utf-8")), record)
    target_ref = "refs/remotes/origin/" + record["target"].split("refs/heads/", 1)[-1]
    conflicts = probe(wt, target_ref, record["head"])
    if conflicts:
        raise Refused("the PR would conflict with %s on %s: run factory update, verify and push again"
                      % (target_ref, ", ".join(conflicts[:5])))
    repo = api.repo_id(binding["repo_name"])
    source = "refs/heads/" + record["branch"]
    pr_id = api.find_pr(repo, source, record["target"])
    if pr_id is None:
        pr_id = api.create_pr(repo, {"sourceRefName": source, "targetRefName": record["target"], "title": shown["title"],
                                     "description": shown["description"], "workItemRefs": [{"id": str(record["item"])}]})
    else:
        api.update_pr(repo, pr_id, {"title": shown["title"], "description": shown["description"]})
    run = api.queue(PUBLISHER, {"pr": str(pr_id), "bundle": make_bundle(record, ev_bytes, report_bytes)}, repo=repo)
    return {"pr": pr_id, "publisher_run": run}


def request_completion(api, pr_id):
    repo = api.pr(pr_id)["repository"]["id"]
    return {"pr": pr_id, "completer_run": api.queue(COMPLETER, {"pr": str(pr_id)}, repo=repo)}


def pick_pipeline(pipes, name, repo, configuration):
    """The id of the one pipeline named `name` that builds repository `repo`. Pipeline names are unique per folder only, so a
    project with several repositories may hold several pairs of gates; configuration(id) reads a pipeline's definition."""
    named = [p for p in pipes if p["name"] == name]
    mine = [p for p in named
            if ((configuration(p["id"]).get("configuration") or {}).get("repository") or {}).get("id") == repo]
    if len(mine) != 1:
        raise Refused("%d pipelines named %s build repository %s (%d with that name in the project): create one from this "
                      "repository's .factory/pipelines, or rename the other" % (len(mine), name, repo, len(named)))
    return mine[0]["id"]


# ---- Azure DevOps ----

class AzureApi:
    """The calls the gates make, through the factory's pinned client (the run's own token inside a pipeline)."""

    def __init__(self):
        from . import azdo
        self.az = azdo

    def _call(self, what, method, path, body=None, version=None, ok=(200, 201, 202, 204)):
        kw = {"body": body}
        if version:
            kw["version"] = version
        status, data = self.az.call(method, path, **kw)
        if status not in ok:
            raise Refused("%s: HTTP %s %s" % (what, status, (data or {}).get("message", "")))
        return data

    def pr(self, pr_id):
        return self._call("reading PR %d" % pr_id, "GET", "git/pullrequests/%d" % pr_id)

    def iterations(self, repo, pr_id):
        return self._call("reading PR %d's iterations" % pr_id, "GET",
                          "git/repositories/%s/pullRequests/%d/iterations" % (repo, pr_id))["value"]

    def pr_work_items(self, repo, pr_id):
        refs = self._call("reading PR %d's items" % pr_id, "GET", "git/repositories/%s/pullRequests/%d/workitems" % (repo, pr_id))
        return [int(r["id"]) for r in refs["value"]]

    def item(self, item_id):
        return self._call("reading item %d" % item_id, "GET", "wit/workitems/%d" % item_id)

    def commit_tree(self, repo, sha):
        return self._call("reading commit %s" % sha[:12], "GET", "git/repositories/%s/commits/%s" % (repo, sha))["treeId"]

    def statuses(self, repo, pr_id):
        return self._call("reading PR %d's statuses" % pr_id, "GET",
                          "git/repositories/%s/pullRequests/%d/statuses" % (repo, pr_id))["value"]

    def post_status(self, repo, pr_id, status):
        return self._call("posting PR %d's status" % pr_id, "POST",
                          "git/repositories/%s/pullRequests/%d/statuses" % (repo, pr_id), status)

    def run(self, run_id):
        return self._call("reading run %d" % run_id, "GET", "build/builds/%d" % run_id)

    def evaluations(self, pr):
        import urllib.parse
        artifact = "vstfs:///CodeReview/CodeReviewId/%s/%d" % (pr["repository"]["project"]["id"], pr["pullRequestId"])
        return self._call("reading PR %d's policies" % pr["pullRequestId"], "GET",
                          "policy/evaluations?artifactId=" + urllib.parse.quote(artifact, safe=""), version="7.1-preview.1")["value"]

    def complete(self, repo, pr_id, head, message):
        return self._call("completing PR %d" % pr_id, "PATCH", "git/repositories/%s/pullrequests/%d" % (repo, pr_id), {
            "status": "completed", "lastMergeSourceCommit": {"commitId": head},
            "completionOptions": {"mergeStrategy": "squash", "deleteSourceBranch": True, "transitionWorkItems": False,
                                  "mergeCommitMessage": message, "bypassPolicy": False}})

    def repo_id(self, name):
        return self._call("reading repository %s" % name, "GET", "git/repositories/%s" % name)["id"]

    def find_pr(self, repo, source, target):
        found = self._call("finding the PR", "GET", "git/repositories/%s/pullrequests?searchCriteria.status=active"
                           "&searchCriteria.sourceRefName=%s&searchCriteria.targetRefName=%s" % (repo, source, target))["value"]
        return found[0]["pullRequestId"] if found else None

    def create_pr(self, repo, body):
        return self._call("creating the PR", "POST", "git/repositories/%s/pullrequests" % repo, body)["pullRequestId"]

    def update_pr(self, repo, pr_id, body):
        return self._call("updating PR %d" % pr_id, "PATCH", "git/repositories/%s/pullrequests/%d" % (repo, pr_id), body)

    def vote(self, repo, pr_id, vote):
        status, data = self.az.call("GET", "connectionData", org_level=True, version="7.1-preview")
        if status != 200:
            raise Refused("reading who is signed in: HTTP %s" % status)
        me = data["authenticatedUser"]["id"]
        return self._call("voting on PR %d" % pr_id, "PUT", "git/repositories/%s/pullRequests/%d/reviewers/%s" % (repo, pr_id, me),
                          {"vote": vote})

    def build(self, run_id):
        return self._call("reading run %s" % run_id, "GET", "build/builds/%s" % run_id)

    def queue(self, pipeline_name, parameters, repo):
        pipes = self._call("listing pipelines", "GET", "pipelines")["value"]
        pipe_id = pick_pipeline(pipes, pipeline_name, repo,
                                lambda i: self._call("reading pipeline %d" % i, "GET", "pipelines/%d" % i))
        run = self._call("queuing %s" % pipeline_name, "POST", "pipelines/%d/runs" % pipe_id, {
            "resources": {"repositories": {"self": {"refName": "refs/heads/main"}}}, "templateParameters": parameters})
        return run["id"]

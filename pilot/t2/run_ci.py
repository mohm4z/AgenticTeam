"""T2's run on the agent: the orders CI pipeline in the sandbox project (Mohammad's yes, 2026-12-10).

  python run_ci.py start              — creates `orders-ci` from pipelines/ci.yml when missing, lets it use the trial's pool,
                                        sets PLAYWRIGHT_CORE on it, queues a run of main and prints the run's id
  python run_ci.py wait <run> [secs]  — waits at most secs (default 540) and prints the result, each step's result and, for a
                                        failed step, the end of its log; "still running" when the bound is reached
  python run_ci.py wait-commit <sha> [secs] — the same for the run the push's own trigger queued for that commit

Every call goes through t0/azdo.py, pinned to the sandbox project; the token is never printed.
"""
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
PILOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(PILOT, "t0"))
import azdo  # noqa: E402

REPO = "orders"
PIPELINE = "orders-ci"
YAML = "/pipelines/ci.yml"
POOL_QUEUE = "TestTeamWork-pilot"
PLAYWRIGHT_CORE = os.path.join(PILOT, "agent", "tools", "playwright-core")
POLL_SECONDS = 15
LOG_TAIL = 40


def ok(status, body, what):
    if status not in (200, 201, 204):
        raise SystemExit(f"{what} failed: HTTP {status} {(body or {}).get('message', '')}")
    return body


def start():
    repos = ok(*azdo.call("GET", "git/repositories"), "listing repos")["value"]
    repo = next((r for r in repos if r["name"] == REPO), None)
    if repo is None:
        raise SystemExit(f"the sandbox has no repo {REPO!r}; push first")

    pipelines = ok(*azdo.call("GET", "pipelines"), "listing pipelines")["value"]
    pipeline = next((p for p in pipelines if p["name"] == PIPELINE), None)
    if pipeline is None:
        pipeline = ok(*azdo.call("POST", "pipelines", body={
            "name": PIPELINE, "folder": "\\",
            "configuration": {"type": "yaml", "path": YAML, "repository": {"id": repo["id"], "type": "azureReposGit"}},
        }), "creating the pipeline")
        print(f"created pipeline {PIPELINE!r}, id {pipeline['id']}")
    else:
        print(f"pipeline {PIPELINE!r} present, id {pipeline['id']}")
    pid = pipeline["id"]

    queues = ok(*azdo.call("GET", f"distributedtask/queues?queueName={POOL_QUEUE}"), "finding the pool's queue")["value"]
    if not queues:
        raise SystemExit(f"no queue {POOL_QUEUE!r} in the sandbox")
    qid = queues[0]["id"]
    ok(*azdo.call("PATCH", f"pipelines/pipelinePermissions/queue/{qid}", version="7.1-preview.1",
                  body={"pipelines": [{"id": pid, "authorized": True}]}), "letting the pipeline use the pool")
    print(f"pipeline {pid} may use queue {qid}")

    definition = ok(*azdo.call("GET", f"build/definitions/{pid}"), "reading the definition")
    variables = definition.get("variables") or {}
    if (variables.get("PLAYWRIGHT_CORE") or {}).get("value") != PLAYWRIGHT_CORE:
        variables["PLAYWRIGHT_CORE"] = {"value": PLAYWRIGHT_CORE, "allowOverride": False, "isSecret": False}
        definition["variables"] = variables
        ok(*azdo.call("PUT", f"build/definitions/{pid}", body=definition), "setting PLAYWRIGHT_CORE")
        print("PLAYWRIGHT_CORE set on the pipeline")

    run = ok(*azdo.call("POST", f"pipelines/{pid}/runs",
                        body={"resources": {"repositories": {"self": {"refName": "refs/heads/main"}}}}), "queuing the run")
    print(f"queued run {run['id']} of {PIPELINE} on main")
    return 0


def report(build_id):
    timeline = ok(*azdo.call("GET", f"build/builds/{build_id}/timeline"), "reading the timeline")
    tasks = sorted((r for r in timeline.get("records", []) if r.get("type") == "Task"), key=lambda r: r.get("order", 0))
    failed = []
    for r in tasks:
        print(f"  {r.get('result') or r.get('state')}: {r['name']}")
        if r.get("result") == "failed" and r.get("log"):
            failed.append(r)
    for r in failed[:2]:
        status, lines = azdo.call("GET", f"build/builds/{build_id}/logs/{r['log']['id']}")
        text = lines.get("value", []) if isinstance(lines, dict) else []
        print(f"--- the end of {r['name']}'s log")
        for line in text[-LOG_TAIL:]:
            print("  " + line[:300])


def run_of_commit(commit, seconds):
    """The run the push's own trigger queued for this commit (a run queued by hand would run CI twice on the one agent)."""
    pipelines = ok(*azdo.call("GET", "pipelines"), "listing pipelines")["value"]
    pipeline = next((p for p in pipelines if p["name"] == PIPELINE), None)
    if pipeline is None:
        raise SystemExit(f"no pipeline {PIPELINE!r}; run start first")
    deadline = time.monotonic() + seconds
    while True:
        builds = ok(*azdo.call("GET", f"build/builds?definitions={pipeline['id']}&$top=10"), "listing runs")["value"]
        run = next((b for b in builds if b.get("sourceVersion") == commit), None)
        if run is not None:
            print(f"run {run['id']} of {PIPELINE} is the one for {commit[:12]} ({run.get('reason')})")
            return run["id"]
        if time.monotonic() >= deadline:
            raise SystemExit(f"no run of {PIPELINE} for {commit[:12]} within {seconds} s")
        time.sleep(POLL_SECONDS)


def wait(run_id, seconds):
    deadline = time.monotonic() + seconds
    while True:
        build = ok(*azdo.call("GET", f"build/builds/{run_id}"), "reading the run")
        if build.get("status") == "completed":
            print(f"run {run_id}: {build.get('result')} (source {build.get('sourceVersion', '')[:12]})")
            report(run_id)
            return 0 if build.get("result") == "succeeded" else 1
        if time.monotonic() >= deadline:
            print(f"run {run_id}: still running ({build.get('status')})")
            report(run_id)
            return 2
        time.sleep(POLL_SECONDS)


if __name__ == "__main__":
    if len(sys.argv) >= 2 and sys.argv[1] == "start":
        sys.exit(start())
    if len(sys.argv) >= 3 and sys.argv[1] == "wait":
        sys.exit(wait(int(sys.argv[2]), int(sys.argv[3]) if len(sys.argv) > 3 else 540))
    if len(sys.argv) >= 3 and sys.argv[1] == "wait-commit":
        sys.exit(wait(run_of_commit(sys.argv[2], 120), int(sys.argv[3]) if len(sys.argv) > 3 else 540))
    raise SystemExit(__doc__)

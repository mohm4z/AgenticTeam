# The lanes board's pull-request snapshot (Lane 237 — EH-71, R1, A6, B2): python -I ipush-snapshot.check.py <tree>
# P1–P5 load <tree>/.claude/skills/ipush-to-main-branches/ipush-pr.py in this process with its transport stubbed — urllib's urlopen answers from a
# table, the origin remote and git's credential are stand-ins (the token a sentinel that must never be printed or written) and its
# clock is a counter the stub advances — so no network, no git and no real wait: the four statuses and the helper branch, the newest
# pull request per target (the creation date, then the higher id), a failing lookup, a dead network, the 30-second deadline before
# a lookup and during the last one, and a branch that is not CRs/CR-<n>. A failure leaves the previous PRS.json's bytes as they were
# and no temporary file beside it. P6 runs the two lines of the ipush-to-main-branches skill that call it — the end of /ipush-to-main-branches and the next-branch
# step — with the helper replaced by a stand-in that fails or hangs, in a scratch folder under $PIPELINE_WORK/checks-work/
# (the hang cut at 2 seconds in place of the line's 30): each line ends with exit 0 and its own sentence, so its caller goes on.
# P7 holds the plain ipush skill to its one push: it names no pull-request helper, and the helper has one home.
# One line per case, PASS or FAIL; exit 1 when any fails.
import importlib.util, io, json, os, re, shutil, subprocess, sys, time, urllib.error, urllib.request

sys.stdout.reconfigure(encoding="utf-8")
sys.dont_write_bytecode = True
TREE = os.path.abspath(sys.argv[1])
HELPER = os.path.join(TREE, ".claude", "skills", "ipush-to-main-branches", "ipush-pr.py")
SKILL = os.path.join(TREE, ".claude", "skills", "ipush-to-main-branches", "SKILL.md")
SECRET = "SECRET_TOKEN_TEST_ONLY"
BRANCH = "CRs/the change request"
failed = 0


def report(name, ok, detail=""):
    global failed
    failed += not ok
    print(f"{'PASS' if ok else 'FAIL'} {name}" + ("" if ok else f" — {detail}"))


def load():
    spec = importlib.util.spec_from_file_location("ipush_pr", HELPER)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def pr(pid, source, target, status, created):
    return {"pullRequestId": pid, "sourceRefName": "refs/heads/" + source, "targetRefName": "refs/heads/" + target, "status": status, "creationDate": created}


# The pull requests Azure DevOps holds, by source branch: main completed (an older abandoned one beside it), development active from
# its helper (newer than an abandoned one from the CR branch), testing abandoned by the higher id on an equal time, qa none — and a
# pull request into development from the testing helper, which is not development's helper and never counts for it.
TABLE = {
    BRANCH: [
        pr(118, BRANCH, "main", "abandoned", "2026-10-17T08:00:00.5Z"),
        pr(121, BRANCH, "main", "completed", "2026-10-18T08:00:00.1234567Z"),
        pr(122, BRANCH, "development", "abandoned", "2026-10-18T07:00:00Z"),
        pr(130, BRANCH, "testing", "active", "2026-10-18T09:00:00Z"),
        pr(131, BRANCH, "testing", "abandoned", "2026-10-18T09:00:00Z"),
    ],
    BRANCH + "-main": [],
    BRANCH + "-development": [pr(125, BRANCH + "-development", "development", "active", "2026-10-18T10:00:00Z")],
    BRANCH + "-testing": [pr(140, BRANCH + "-testing", "development", "active", "2026-10-18T11:00:00Z")],
    BRANCH + "-qa": [],
}
WANTED = [{"target": "main", "id": 121, "status": "completed"}, {"target": "development", "id": 125, "status": "active"},
          {"target": "testing", "id": 131, "status": "abandoned"}, {"target": "qa", "id": None, "status": "none"}]


class Answer:
    def __init__(self, body): self.body, self.status = body, 200
    def __enter__(self): return self
    def __exit__(self, *a): return False
    def read(self): return json.dumps(self.body).encode()


def run(folder, branch=BRANCH, fail_at=None, error=None, step=0.0, last_step=None):
    """cmd_snapshot once, into <folder>/PRS.json: each lookup moves the clock by <step> seconds (<last_step> for the fifth); lookup
    <fail_at> raises <error>. Returns (exit code, stdout, stderr, the lookups with their timeouts, the Authorization headers sent)."""
    module = load()
    now, lookups, auth = [0.0], [], []

    def urlopen(req, timeout=None):
        source = re.search(r"sourceRefName=refs/heads/([^&]+)", req.full_url).group(1)
        lookups.append((source, "searchCriteria.status=all" in req.full_url, timeout))
        auth.append(req.get_header("Authorization"))
        now[0] += last_step if last_step is not None and len(lookups) == 5 else step
        if fail_at == len(lookups):
            raise error
        return Answer({"value": TABLE[source]})

    module.remote = lambda: {"user": "someone", "org": "org", "project": "project", "repo": "repo"}
    module.token = lambda user: (user, SECRET)
    module.clock = lambda: now[0]
    out, err = io.StringIO(), io.StringIO()
    real = (urllib.request.urlopen, sys.stdout, sys.stderr)
    urllib.request.urlopen, sys.stdout, sys.stderr = urlopen, out, err
    try:
        module.cmd_snapshot(branch, os.path.join(folder, "PRS.json"))
        code = 0
    except SystemExit as e:
        code = e.code if isinstance(e.code, int) else 1
    except Exception as e:   # a helper that cannot even run fails every case, with the reason
        code = f"{type(e).__name__}: {e}"
    finally:
        urllib.request.urlopen, sys.stdout, sys.stderr = real
    return code, out.getvalue(), err.getvalue(), lookups, auth


work = os.environ.get("PIPELINE_WORK")
if not work:
    print("FAIL setup — PIPELINE_WORK is not set: the check keeps its scratch folder under it"); sys.exit(1)
W = os.path.join(work, "checks-work", "ipush-snapshot")
shutil.rmtree(W, ignore_errors=True)
os.makedirs(W)
OLD = b'{"at": "2026-10-17T06:00:00Z", "branch": "CRs/the change request", "targets": "the previous snapshot"}\n'


def fresh(name, old=True):
    folder = os.path.join(W, name)
    os.makedirs(folder)
    if old:
        open(os.path.join(folder, "PRS.json"), "wb").write(OLD)
    return folder


def kept(folder):
    """The previous file's bytes as they were, and nothing else beside it."""
    return open(os.path.join(folder, "PRS.json"), "rb").read() == OLD and os.listdir(folder) == ["PRS.json"]


# P1: the four statuses, the helper branch, the newest per target
folder = fresh("p1")
code, out, err, lookups, auth = run(folder)
text = open(os.path.join(folder, "PRS.json"), encoding="utf-8").read()
data = json.loads(text)
sources = [s for s, _, _ in lookups]
report("P1 a snapshot asks the CR branch and its four helpers once each (status=all), and writes one object — at (UTC, to the second), "
       "the branch, and per target the newest pull request: main completed #121, development active #125 from its helper, testing "
       "abandoned #131 (the higher id on an equal time), qa none — exit 0, nothing else beside it, no credential anywhere",
       code == 0 and sources == [BRANCH] + [f"{BRANCH}-{t}" for t in ("main", "development", "testing", "qa")]
       and all(a for _, a, _ in lookups) and sorted(data) == ["at", "branch", "targets"]
       and re.fullmatch(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ", data["at"]) is not None and data["branch"] == BRANCH and data["targets"] == WANTED
       and os.listdir(folder) == ["PRS.json"] and all(SECRET not in x and "https://" not in x for x in (text, out, err)) and all(auth),
       f"exit {code}, lookups {lookups}, file {text[:300]!r}, stdout {out[:200]!r}, stderr {err[:200]!r}")
report("P1b the snapshot's line names each target's status and id, and the first lookup's timeout is the whole 30 seconds",
       out.startswith("SNAPSHOT ") and "main completed #121, development active #125, testing abandoned #131, qa none" in out and lookups[0][2] == 30,
       f"stdout {out!r}, first timeout {lookups[0][2] if lookups else None}")

# P2: a failing lookup, and a dead network
for name, error in (("P2 a lookup Azure DevOps refuses (HTTP 500)", urllib.error.HTTPError("x", 500, "boom", {}, io.BytesIO(b"server error"))),
                    ("P3 a dead network (URLError)", urllib.error.URLError("no route"))):
    folder = fresh(name[:2].lower())
    code, out, err, lookups, auth = run(folder, fail_at=3, error=error)
    report(f"{name} at the third of five lookups: exit 1, one stderr line «SNAPSHOT FAILED …», the previous PRS.json's bytes as they "
           "were and no temporary file, nothing on stdout, no credential",
           code == 1 and err.startswith("SNAPSHOT FAILED") and err.count("\n") == 1 and out == "" and kept(folder) and SECRET not in out + err and len(lookups) == 3,
           f"exit {code}, stdout {out!r}, stderr {err!r}, lookups {len(lookups)}, kept {kept(folder)}")

# P4: the deadline — passed before a lookup, and during the last one
folder = fresh("p4")
code, out, err, lookups, auth = run(folder, step=8)
report("P4 lookups of 8 seconds each: the fifth is never asked (30 seconds passed after four), each lookup's timeout is what is left "
       "(30, 22, 14, 6), exit 1 naming the 30-second deadline, the previous PRS.json's bytes as they were",
       code == 1 and len(lookups) == 4 and [t for _, _, t in lookups] == [30, 22, 14, 6] and "30-second deadline" in err and kept(folder),
       f"exit {code}, timeouts {[t for _, _, t in lookups]}, stderr {err!r}, kept {kept(folder)}")
folder = fresh("p4b")
code, out, err, lookups, auth = run(folder, step=1, last_step=27)
report("P4b a deadline that passes during the fifth lookup writes nothing either: exit 1, the previous bytes as they were",
       code == 1 and len(lookups) == 5 and "30-second deadline" in err and kept(folder), f"exit {code}, stderr {err!r}, kept {kept(folder)}")
folder = fresh("p4c", old=False)
code, out, err, lookups, auth = run(folder, step=8)
report("P4c with no previous file, a failed snapshot leaves none", code == 1 and os.listdir(folder) == [], f"exit {code}, files {os.listdir(folder)}")

# P5: a branch that is not CRs/CR-<n> or sprint/NN
folder = fresh("p5")
code, out, err, lookups, auth = run(folder, branch="main")
report("P5 a branch that is not CRs/CR-<n> or sprint/NN is refused before any lookup, nothing written", code != 0 and lookups == [] and kept(folder),
       f"exit {code}, lookups {lookups}")

# P6: the two lines of the skill that call it — a failing and a hanging helper never stop their caller
lines = [l.strip().strip("`") for l in open(SKILL, encoding="utf-8").read().splitlines() if "ipush-pr.py snapshot" in l and l.strip().startswith("`W=")]
report("P6 the ipush-to-main-branches skill calls the snapshot on two lines (the end of /ipush-to-main-branches and the next-branch step), each stopped at 30 seconds and "
       "followed by its own sentence when it fails",
       len(lines) == 2 and all(" timeout 30 python .claude/skills/ipush-to-main-branches/ipush-pr.py snapshot <branch> " in l and " || echo " in l for l in lines),
       f"lines {lines}")
bash = shutil.which("bash") or "bash"
for helper, label in (("import sys; sys.exit('SNAPSHOT FAILED - stand-in')", "fails"), ("import time; time.sleep(20)", "hangs")):
    for i, line in enumerate(lines):
        root = os.path.join(W, f"p6-{label}-{i}")
        os.makedirs(os.path.join(root, ".claude", "skills", "ipush-to-main-branches"))
        os.makedirs(os.path.join(root, "tools", "pipeline"))
        shutil.copy(os.path.join(TREE, "tools", "pipeline", "common.sh"), os.path.join(root, "tools", "pipeline", "common.sh"))
        open(os.path.join(root, ".claude", "skills", "ipush-to-main-branches", "ipush-pr.py"), "w", encoding="utf-8").write(helper + "\n")
        folder = os.path.join(root, "work")
        os.makedirs(folder)
        open(os.path.join(folder, "PRS.json"), "wb").write(OLD)
        command = line.replace("<branch>", "CRs/the change request").replace("timeout 30 ", "timeout 2 ")   # <branch>: the branch the skill delivers
        began = time.monotonic()
        p = subprocess.run([bash, "-c", command], cwd=root, capture_output=True, text=True, env=dict(os.environ, PIPELINE_WORK=folder), timeout=60)
        took = time.monotonic() - began
        report(f"P6.{i + 1} the skill's line {i + 1} with a helper that {label}: it ends with exit 0 in {took:.1f}s and says the snapshot "
               "failed, so its caller goes on; the previous PRS.json's bytes as they were",
               p.returncode == 0 and took < 15 and "the pull-request snapshot failed" in p.stdout and kept(folder),
               f"exit {p.returncode}, {took:.1f}s, stdout {p.stdout!r}, stderr {p.stderr[:200]!r}")

# P7: the plain push carries none of the pull-request procedure
plain = open(os.path.join(TREE, ".claude", "skills", "ipush", "SKILL.md"), encoding="utf-8").read()
report("P7 the plain ipush skill pushes the current branch and names no pull-request helper, and the helper lives only beside the skill that uses it",
       "git push -u origin <branch>" in plain and "ipush-pr.py" not in plain and os.path.isfile(HELPER)
       and not os.path.exists(os.path.join(TREE, ".claude", "skills", "ipush", "ipush-pr.py")),
       f"helper {HELPER} exists: {os.path.isfile(HELPER)}")

# P8: a sprint branch is a snapshot branch as well — a fake call answers no pull request, and the file names sprint/01
module = load()
module.call = lambda method, path, body=None, timeout=60: (200, {"value": []}, {"org": "org", "project": "project", "repo": "repo"})
folder = fresh("p8", old=False)
module.cmd_snapshot("sprint/01", os.path.join(folder, "PRS.json"))
saved = json.load(open(os.path.join(folder, "PRS.json"), encoding="utf-8"))
report("P8 sprint branch: cmd_snapshot accepts sprint/01 and the file's branch is sprint/01", saved["branch"] == "sprint/01" and [t["status"] for t in saved["targets"]] == ["none"] * 4, saved)
# P8b: the whole name is read — a branch followed by a line break is no branch, and nothing is written
for i, branch in enumerate(("sprint/01\n", "CRs/the change request\n")):
    folder = fresh(f"p8b-{i}", old=False)
    try:
        module.cmd_snapshot(branch, os.path.join(folder, "PRS.json")); said = None
    except SystemExit as stop:
        said = str(stop.code)
    report(f"P8b {branch!r} is refused: the snapshot names the branch it must be, and no PRS.json is written",
           said is not None and "snapshot: the branch must be" in said and not os.path.exists(os.path.join(folder, "PRS.json")), said)

shutil.rmtree(W, ignore_errors=True)
sys.exit(1 if failed else 0)

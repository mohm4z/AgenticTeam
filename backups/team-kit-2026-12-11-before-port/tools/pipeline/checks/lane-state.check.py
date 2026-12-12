# The kit's check of a lane's state file (Lane 225, TSK-29): python -I lane-state.check.py <path to tools/pipeline>
# lane_state.py of the tree is run on scratch lane folders under $PIPELINE_WORK/checks-work/lane-state/: what «read» answers for
# an empty folder and at every point a run can be started again from (the order's flow, not the list's order), what «done»
# writes and what it takes as data, and each refusal — exit 2 with the state file byte for byte as it was. The last cases hold
# the two numbers lane-run.js shares with it: the stages' names and the limit of fix rounds. TSK-35 part 2: after each line it
# writes, done and resolved ask Boards «lane <the lane folder>» — here the stand-in stub-boards.sh (KIT_BOARDS), which
# records what it was asked and fails on demand — and a tool that fails never changes the exit or the line. T8 (Lane 362, a work item):
# the synced line main_sync.sh writes, what read then counts, and the stage's admission marker a line removes.
# One line per case, PASS or FAIL; exit 1 when any fails.
import json, os, re, shutil, stat, subprocess, sys

sys.stdout.reconfigure(encoding="utf-8")
kit = os.path.abspath(sys.argv[1])
work = os.path.join(os.environ.get("PIPELINE_WORK") or sys.exit("PIPELINE_WORK is not set: the checks keep their scratch folders under it"), "checks-work", "lane-state")
# O32's scratch repository holds Git's objects, read-only on Windows: made writable and removed, never left to stop the next run
def writable_then(remove, path, _):
    os.chmod(path, stat.S_IWRITE); remove(path)


if os.path.exists(work): shutil.rmtree(work, **({"onexc": writable_then} if sys.version_info >= (3, 12) else {"onerror": writable_then}))
os.makedirs(work)
failed = 0
CLEAN = "summary: added lines missing 0/12, removed lines still present 0/3\n"
PORT = "base aaa  ours bbb  theirs ccc\npaths 3, conflicts 0\nconflict-marker files: 0\nexit=0\nscript-exit=0\n"


def check(name, ok, detail=""):
    global failed
    print(f"{'PASS' if ok else 'FAIL'} {name}{'' if ok else ' — ' + str(detail)[:500]}")
    failed += 0 if ok else 1


STUB = "bash " + os.path.join(kit, "checks", "stub-boards.sh").replace("\\", "/")
CALLS = os.path.join(work, "boards-calls.txt")


def boards_env(failing=False, refused=False):
    return dict(os.environ, KIT_BOARDS=STUB, BOARDS_CALLS=CALLS, BOARDS_EXIT="3" if refused else "1" if failing else "0")


def tool(*args, failing=False, refused=False):
    """lane_state.py of the tree, Boards being the stand-in that records each call in CALLS (and fails when failing, or ends 3 when Azure refused the token)."""
    ran = subprocess.run([sys.executable, "-I", os.path.join(kit, "lane_state.py"), *args], capture_output=True, text=True, encoding="utf-8", env=boards_env(failing, refused))
    return ran.returncode, ran.stdout.strip(), ran.stderr.strip()


def printed(*args):
    """What lane_state.py of the tree wrote to stdout, as bytes: no decoding, no line-end change, nothing stripped (TB1, TB3)."""
    ran = subprocess.run([sys.executable, "-I", os.path.join(kit, "lane_state.py"), *args], capture_output=True, env=boards_env())
    return ran.returncode, ran.stdout


def as_printed(text):
    """The bytes print(text) writes to a pipe: UTF-8 (lane_state.py reconfigures stdout so), then the line end a text-mode stdout
    writes for print's newline on this platform (os.linesep: CR LF on Windows)."""
    return text.encode("utf-8") + os.linesep.encode("ascii")


def asked():
    """What the stand-in was asked since the last call, each line's arguments; the record is emptied."""
    lines = open(CALLS, encoding="utf-8").read().splitlines() if os.path.exists(CALLS) else []
    if os.path.exists(CALLS): os.remove(CALLS)
    # verify r1 of lane 977: an argument holding a line end leaves a line with no tab — kept whole, so the case fails at its own comparison
    return [line.split("\t", 1)[-1] for line in lines]


def lane(name):
    folder = os.path.join(work, name); os.makedirs(os.path.join(folder, "logs")); return folder


def put(folder, name, text):
    with open(os.path.join(folder, "logs", name), "w", encoding="utf-8", newline="\n") as out: out.write(text)


def done(folder, stage, rnd, data=None, log="the stage's text\n"):
    """One done line the way a stage's agent writes it: the log first, then the state."""
    if log is not None: put(folder, f"{stage}-r{rnd}.md", log)
    return tool(folder, "done", stage, str(rnd), *([] if data is None else [json.dumps(data)]))


def read(folder):
    code, out, err = tool(folder, "read")
    try:
        return json.loads(out) if code == 0 else {"exit": code, "err": err}
    except ValueError:
        return {"exit": code, "out": out}


def at(folder):
    got = read(folder)
    return [got.get("next"), got.get("round"), got.get("fixRounds")]


def state(folder):
    path = os.path.join(folder, "STATE.jsonl")
    return open(path, "rb").read() if os.path.exists(path) else None


def coded(name):
    folder = lane(name)
    done(folder, "private-git", 0, {"worktree": "X:/lanes/L7", "work": "X:/work/L7"}); done(folder, "code", 0)
    return folder


def checks(folder, rnd, standing):
    done(folder, "verify", rnd, {"verdict": "matches", "discrepancies": []}); done(folder, "hunt", rnd, {"seat": None})
    done(folder, "refute", rnd, {"items": [], "standing": standing})


# ---- read: an empty folder, and the object after done lines
empty = lane("S1")
check("S1 an empty folder, and a folder that does not exist, read next private-git, round 0, no fix, nothing last, nothing missing",
      read(empty) == {"next": "private-git", "round": 0, "fixRounds": 0, "last": {}, "missing": []} and read(os.path.join(work, "none")) == read(empty), f"{read(empty)} / {read(os.path.join(work, 'none'))}")

s2 = lane("S2")
first = done(s2, "private-git", 0, {"worktree": "X:/lanes/L7", "work": "X:/work/L7"})
between = at(s2)
second = done(s2, "code", 0)
rows = [json.loads(row) for row in (state(s2) or b"").decode("utf-8").splitlines()]
got = read(s2)
check("S2 done private-git then code: each prints «state: <stage> r0 done» and appends one line {at (UTC, ISO 8601), stage, round, data}; next is code, then verify in round 0; last holds both with their round and data",
      first[:2] == (0, "state: private-git r0 done") and second[:2] == (0, "state: code r0 done") and between == ["code", 0, 0] and len(rows) == 2
      and all(sorted(row) == ["at", "data", "round", "stage"] and re.fullmatch(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ", row["at"]) for row in rows)
      and got.get("next") == "verify" and got.get("round") == 0 and got.get("last") == {"private-git": {"round": 0, "data": {"worktree": "X:/lanes/L7", "work": "X:/work/L7"}}, "code": {"round": 0, "data": None}},
      f"{first} {second} {between} {rows} {got}")

s2b = lane("S2b"); done(s2b, "code", 0)
check("S2b before code is done next is the first unfinished of private-git and code; once code is done a missing private-git line does not send the run back (the main session ran that step itself and handed its log): next is verify",
      at(lane("S2c")) == ["private-git", 0, 0] and at(s2b) == ["verify", 0, 0], f"{at(s2b)}")

# ---- the points a run is started again from (the order's flow)
s3 = coded("S3"); done(s3, "verify", 0, {"verdict": "matches"}); mid = at(s3); done(s3, "hunt", 0, {"seat": None}); late = at(s3); done(s3, "refute", 0, {"items": [], "standing": False})
check("S3 the checks of round 0 in turn — after verify next is hunt, after hunt refute — and after a clean refute (standing false) next is merge-in-gate, round 0, no fix",
      mid == ["hunt", 0, 0] and late == ["refute", 0, 0] and at(s3) == ["merge-in-gate", 0, 0], f"{mid} {late} {at(s3)}")

s4 = coded("S4"); checks(s4, 0, True)
standing = at(s4)
done(s4, "fix", 1)
check("S4 after a standing refute next is fix in round 1; after that fix next is verify in round 1 with one fix counted — round 0's checks never stand for round 1's",
      standing == ["fix", 1, 0] and at(s4) == ["verify", 1, 1], f"{standing} {at(s4)}")

done(s4, "verify", 1, {"verdict": "matches", "note": "round one"}); done(s4, "hunt", 1, {"seat": None}); done(s4, "refute", 1, {"items": [], "standing": True})
second_fix = at(s4)
done(s4, "fix", 2); done(s4, "verify", 2, {"verdict": "matches", "note": "round two"})
got = read(s4)
check("S5 a second standing round: next is fix in round 2; after it and a verify of round 2, last.verify is round 2's answer (a later round's line wins) and next is hunt in round 2",
      second_fix == ["fix", 2, 1] and got.get("last", {}).get("verify") == {"round": 2, "data": {"verdict": "matches", "note": "round two"}} and at(s4) == ["hunt", 2, 2], f"{second_fix} {got}")

s6 = coded("S6"); checks(s6, 0, True); done(s6, "fix", 1); checks(s6, 1, True)
check("S6 standing checks behind fix 1: next is the second fix, round 2, one fix made — the limit is two fix rounds, so no report yet and no merge-in-gate", at(s6) == ["fix", 2, 1], f"{at(s6)}")

s7 = coded("S7"); done(s7, "verify", 0, {"verdict": "matches", "standing": False})
small_clean = at(s7)
s7b = coded("S7b"); done(s7b, "verify", 0, {"verdict": "does-not-match", "standing": True}); small_standing = at(s7b); done(s7b, "fix", 1)
check("S7 a small run — its verify stores standing: clean → merge-in-gate with no hunt and no refute asked; standing → fix in round 1, then verify in round 1",
      small_clean == ["merge-in-gate", 0, 0] and small_standing == ["fix", 1, 0] and at(s7b) == ["verify", 1, 1], f"{small_clean} {small_standing} {at(s7b)}")

s8 = coded("S8"); done(s8, "verify", 0, {"verdict": "matches"}); done(s8, "hunt", 0, {"seat": "SEAT hunt answered=0 asked=2 :: glm=silent(x) ; qwen=silent(y)", "lastResort": True, "standing": False})
check("S8 a hunt that stores standing (the seat's last resort hunted: nothing is refuted) ends the round: next is merge-in-gate", at(s8) == ["merge-in-gate", 0, 0], at(s8))

s9 = coded("S9"); done(s9, "verify", 0, {"verdict": "matches"}); done(s9, "hunt", 0, {"seat": None}); done(s9, "refute", 0, {"items": []})
check("S9 a refute that stored no standing does not end the round: next is refute again", at(s9) == ["refute", 0, 0], at(s9))

# ---- merge-in-gate: the line means «merged» and nothing weaker
s10 = coded("S10"); checks(s10, 0, False)
before = state(s10); bad = []
unproved = {"no exit=0 in the merge's log": ("paths 3, conflicts 1\nexit=1\n", CLEAN), "no verify-port log": (PORT, None),
            "added lines missing": (PORT, "x.patch: a.cs: 1/4 added lines missing, 0/0 removed lines still present\nsummary: added lines missing 1/12, removed lines still present 0/3\n"),
            "a file that is missing": (PORT, "x.patch: b.cs: MISSING file\nsummary: added lines missing 0/0, removed lines still present 0/0\n"),
            "a file that should be gone": (PORT, "x.patch: a.cs: should be deleted but exists\n" + CLEAN), "no summary": (PORT, "Traceback (most recent call last):\n")}
for name, (port, verify) in unproved.items():
    for old in ("verify-port-r0.log",):
        if os.path.exists(os.path.join(s10, "logs", old)): os.remove(os.path.join(s10, "logs", old))
    if verify is not None: put(s10, "verify-port-r0.log", verify)
    code, out, err = done(s10, "merge-in-gate", 0, {"gate": "GATE9"}, log=port)
    if code != 2 or "nothing written" not in err or state(s10) != before or at(s10) != ["merge-in-gate", 0, 0]: bad.append(f"{name}: exit {code} «{err}» next {at(s10)}")
check("S10 a merge-in-gate line is refused (exit 2, nothing written, next still merge-in-gate) while its log holds no «exit=0», verify_port.py's log is absent, names an added line that is missing, a missing file or a file that should be gone, or holds no summary", not bad, bad)
put(s10, "verify-port-r0.log", "x.patch: a.cs: 0/4 added lines missing, 2/3 removed lines still present\r\n    - still there: }\r\nsummary: added lines missing 0/12, removed lines still present 2/3\r\n")
proved = done(s10, "merge-in-gate", 0, {"gate": "GATE9"}, log=PORT)
check("S11 with port_locked.sh's «exit=0» and a summary of verify_port.py that misses no added line the line is written, and next is report — a removed line it counts as still present (the same text elsewhere in the file) does not refuse it",
      proved[:2] == (0, "state: merge-in-gate r0 done") and at(s10) == ["report", 0, 0], f"{proved} {at(s10)}")

# ---- the refusals: exit 2, nothing written
r = coded("R"); before = state(r); bad = []
refusals = {"a stage outside the list (argue)": ("argue", "0", "{}"), "report, which writes no line": ("report", "0", "{}"), "round 5": ("verify", "5", "{}"), "a round that is no number": ("verify", "one", "{}"),
            "round -1": ("verify", "-1", "{}"), "code in round 1": ("code", "1", "{}"), "fix in round 0": ("fix", "0", "{}"), "data that is not JSON": ("verify", "0", "{not json")}
for name, (stage, rnd, data) in refusals.items():
    if stage in ("verify", "code", "fix") and rnd.isdigit(): put(r, f"{stage}-r{rnd}.md", "text\n")
    code, out, err = tool(r, "done", stage, rnd, data)
    if code != 2 or out or "nothing written" not in err or state(r) != before: bad.append(f"{name}: exit {code} out «{out}» err «{err}»")
check("R1 refused with exit 2 and the state file byte for byte as it was: a stage outside the list, «report», a round that is not 0–4 or not a number, code outside round 0, fix in round 0, data that is not JSON", not bad, bad)

put(r, "verify-r0.json", "{not json")
code, out, err = tool(r, "done", "verify", "0")
check("R2 a logs/verify-r0.json that is not JSON is refused the same way when no data is given", code == 2 and "verify-r0.json is not JSON" in err and state(r) == before, f"exit {code} «{err}»")

os.remove(os.path.join(r, "logs", "verify-r0.json")); os.remove(os.path.join(r, "logs", "verify-r0.md"))
code, out, err = tool(r, "done", "verify", "0", "{}")
check("R3 the log first, the state second: with no logs/verify-r0.md the line is refused, exit 2, nothing written", code == 2 and "no logs/verify-r0.md" in err and state(r) == before, f"exit {code} «{err}»")

code, out, err = tool(r)
code2, out2, err2 = tool(r, "done", "verify")
check("R4 no command, or done with no round: the usage line, exit 2, nothing written", code == 2 and code2 == 2 and err.startswith("usage: ") and err2.startswith("usage: ") and state(r) == before, f"{code} «{err}» / {code2} «{err2}»")

# ---- what a done line takes as data when none is given
d = coded("D")
put(d, "verify-r0.json", json.dumps({"verdict": "matches", "claim": "the coder's «report» holds"}, ensure_ascii=False)); done(d, "verify", 0)
done(d, "hunt", 0, log="boundary check passed\nSEAT hunt answered=1 asked=2 :: glm=answered(120s) ; qwen=silent(HTTP 504: {\"status\": 504})\nscript-exit=0\n")
done(d, "refute", 0, log="no schema here\n")
last = read(d).get("last", {})
check("D1 no data given: the stage's own logs/<stage>-r<round>.json is the data (quotes and all); else the SEAT line of its log, as {seat}; else null",
      last.get("verify") == {"round": 0, "data": {"verdict": "matches", "claim": "the coder's «report» holds"}}
      and last.get("hunt") == {"round": 0, "data": {"seat": "SEAT hunt answered=1 asked=2 :: glm=answered(120s) ; qwen=silent(HTTP 504: {\"status\": 504})"}} and last.get("refute") == {"round": 0, "data": None}, last)

# ---- a log that went missing, and a line the PC cut off
m = coded("M"); os.remove(os.path.join(m, "logs", "code-r0.md"))
check("M1 read names the log of a finished stage that is no longer there: missing is [logs/code-r0.md]", read(m).get("missing") == ["logs/code-r0.md"], read(m))

c = coded("C"); done(c, "verify", 0, {"verdict": "matches"})
with open(os.path.join(c, "STATE.jsonl"), "ab") as out: out.write(b'{"at": "2026-10-12T10:00:00Z", "stage": "hunt", "rou')
cut_off = at(c)
with open(os.path.join(c, "STATE.jsonl"), "ab") as out: out.write(b'\n{"at": "soon", "stage": "hunt", "round": 0, "data": null}\n{"at": "2026-10-12T10:00:00Z", "stage": "hunt", "round": true, "data": null}\n')
check("C1 a line that does not parse (a write the PC cut off), one with no time and one whose round is no number are no lines: next is still hunt", cut_off == ["hunt", 0, 0] and at(c) == ["hunt", 0, 0], f"{cut_off} {at(c)}")

# ---- a work item (lane 362, T8): the synced line main_sync.sh writes after the main-branch sync
t8 = coded("T8"); checks(t8, 0, False); put(t8, "merge-in-gate-r0.md", PORT); put(t8, "verify-port-r0.log", CLEAN); done(t8, "merge-in-gate", 0, {"gate": "GATE9"}, log=PORT)
merged_before = at(t8)
code, out, err = tool(t8, "synced", "abc123")
row = json.loads(state(t8).decode().splitlines()[-1])
got = read(t8)
check("T8a a coded lane with verify, hunt, refute and merge-in-gate lines, then synced: next is verify in round 0, no fix counted; the voided checks are in neither last nor missing, the synced line in neither; the line is {stage synced, round 0, data {sync}}",
      merged_before == ["report", 0, 0] and (code, out) == (0, "state: synced r0 done") and row.get("stage") == "synced" and row.get("round") == 0 and row.get("data") == {"sync": "abc123"}
      and at(t8) == ["verify", 0, 0] and sorted(got.get("last", {})) == ["code", "private-git"] and got.get("missing") == [], f"{merged_before} {code} {out} {err} {row} {got}")
done(t8, "verify", 0, {"verdict": "matches"})
check("T8b the lines after the synced line count again: after a new verify of round 0 next is hunt, round 0", at(t8) == ["hunt", 0, 0], at(t8))
t8c = lane("T8c"); done(t8c, "private-git", 0, {"worktree": "X:/lanes/L7"}); tool(t8c, "synced", "abc123")
t8f = coded("T8f"); checks(t8f, 0, True); done(t8f, "fix", 1); checks(t8f, 1, False); tool(t8f, "synced", "abc123")
check("T8c a lane without code is unaffected: next is code; a lane past fix 1 goes on from verify in round 1 with its one fix still counted",
      at(t8c) == ["code", 0, 0] and at(t8f) == ["verify", 1, 1], f"{at(t8c)} {at(t8f)}")
before = state(t8c); code, out, err = tool(t8c, "synced", " ")
check("T8d synced with an empty id is refused, exit 2, nothing written", code == 2 and "nothing written" in err and state(t8c) == before, f"{code} {err}")
t8e = coded("T8e"); put(t8e, "verify-r0.stage.running", "2026-11-06T00:00:00Z\n"); done(t8e, "verify", 0, {"verdict": "matches"})
check("T8e (A1) the stage's admission marker, logs/verify-r0.stage.running, is removed once its line is written", not os.path.exists(os.path.join(t8e, "logs", "verify-r0.stage.running")), os.listdir(os.path.join(t8e, "logs")))

# ---- the two numbers lane-run.js shares with lane_state.py
run = open(os.path.join(kit, "lane-run.js"), encoding="utf-8").read()
titles = re.findall(r"title: '([^']+)'", (re.search(r"phases: \[(.*?)\],?\s*\n", run) or [None, ""])[1])
sys.path.insert(0, kit); sys.dont_write_bytecode = True
try:
    import lane_state
    stages, limit, recorded_rounds = lane_state.STAGES, lane_state.MAX_FIXES, getattr(lane_state, "RECORDED_ROUNDS", None)
except ImportError as error:
    stages, limit, recorded_rounds = str(error), None, None
fixes = re.search(r"^const MAX_FIXES = (\d+)", run, re.M)
body = re.findall(r"'([^']+)'", (re.search(r"^const STAGES = \[(.*?)\]", run, re.M) or [None, ""])[1])
js_cap = int(fixes[1]) if fixes else None
check("K1 lane_state.py's stages are lane-run.js's phases after check-status, in its order — the titles of its meta and the list its body goes by — and both hold the same limit of fix rounds, 2, while lane_state.py records up to 4 (lanes run before it)",
      titles[:1] == ['check-status'] and titles[1:] == stages == body and len(titles) == 9 and limit == 2 and js_cap == 2 and recorded_rounds == 4, f"lane-run.js: {titles}, {body}, {js_cap}; lane_state.py: {stages}, {limit}, recorded {recorded_rounds}")

# LL249 (2026-10-16): a merge-in-gate Claude resolved by hand
r1 = lane("R1")
code, out, err = tool(r1, "resolved", "1", "merge-resolved.md")
check("R1 «resolved» without the stopped merge's port log is refused and writes nothing", code == 2 and state(r1) is None, f"{code} {err}")
put(r1, "merge-in-gate-r1.md", "CONFLICT(2): a.cs\nexit=1\n")
code, out, err = tool(r1, "resolved", "1", "merge-resolved.md")
check("R2 «resolved» without its note is refused", code == 2 and state(r1) is None, f"{code} {err}")
put(r1, "merge-resolved.md", "I merged it, looks fine\n")
code, out, err = tool(r1, "resolved", "1", "merge-resolved.md")
check("R3 a note that does not say «resolved by hand» with verify_port's summary is refused", code == 2 and state(r1) is None, f"{code} {err}")
put(r1, "merge-resolved.md", "# Resolved by hand in GATE68\nboth events kept\nsummary: added lines missing 4/2839, removed lines still present 2/40\n")
code, out, err = tool(r1, "resolved", "1", "merge-resolved.md")
line = json.loads(state(r1).decode().splitlines()[-1]) if state(r1) else {}
check("R4 a proper note writes one merge-in-gate line marked resolved by hand, and the state reads it as the lane's merge-in-gate",
      code == 0 and line.get("stage") == "merge-in-gate" and line.get("data") == {"resolved": "by hand", "note": "merge-resolved.md"} and read(r1).get("last", {}).get("merge-in-gate", {}).get("data") == line.get("data"), f"{code} {out} {err} {line} {read(r1)}")
code, out, err = tool(r1, "done", "merge-in-gate", "1")
check("R5 the ordinary «done merge-in-gate» on the same stopped merge is still refused", code == 2, f"{code} {err}")

# ---- a work item (Lane 562), a work item: a state records up to four fix rounds (lanes run before a work item) — a round-4 line of every stage is
# written and read, a round-5 line is refused — while the run's cap is two: standing checks behind fix 2, 3 or 4 go to report
NOTE = "# Resolved by hand in GATE9\nboth sides kept\nsummary: added lines missing 0/9, removed lines still present 0/1\n"


def fixed(name, rounds):
    """A coded lane whose checks stood in rounds 0 … rounds - 1, each followed by its fix: the next line due is round <rounds>'s verify."""
    folder = coded(name)
    for rnd in range(rounds):
        checks(folder, rnd, True); done(folder, "fix", rnd + 1)
    return folder


f4 = fixed("F4", 3); checks(f4, 3, True)
check("F4 (c) standing checks behind fix 3 (a lane run before a work item): next is report, round 3, three fixes made — no fourth fix", at(f4) == ["report", 3, 3], at(f4))
code, out, err = done(f4, "fix", 4)
row = json.loads(state(f4).decode().splitlines()[-1])
check("F4 (a) done fix 4 is written: exit 0, «state: fix r4 done», a fix line of round 4, then verify in round 4 with four fixes",
      (code, out) == (0, "state: fix r4 done") and (row.get("stage"), row.get("round")) == ("fix", 4) and at(f4) == ["verify", 4, 4], f"{code} «{out}» «{err}» {row} {at(f4)}")
checks(f4, 4, True)
check("F4 (d) standing checks behind fix 4 (a lane run before a work item): next is report, round 4, four fixes — no fifth fix and no merge-in-gate", at(f4) == ["report", 4, 4], at(f4))

f4b = coded("F4b"); put(f4b, "fix-r5.md", "text\n"); put(f4b, "verify-r5.md", "text\n")
put(f4b, "merge-in-gate-r5.md", PORT); put(f4b, "verify-port-r5.log", CLEAN); put(f4b, "merge-resolved.md", NOTE)
before = state(f4b)
for name, args in {"done fix 5": ("done", "fix", "5", "{}"), "done verify 5": ("done", "verify", "5", "{}"),
                   "done merge-in-gate 5": ("done", "merge-in-gate", "5", '{"gate": "GATE9"}'), "resolved 5 <note>": ("resolved", "5", "merge-resolved.md")}.items():
    code, out, err = tool(f4b, *args)
    check(f"F4 (b) {name} is refused with exit 2 and the state file byte for byte as it was — its log, the port's «exit=0», a passing verify-port log and a valid note all present",
          code == 2 and not out and "nothing written" in err and state(f4b) == before, f"exit {code} out «{out}» err «{err}»")

f4e = fixed("F4e", 4); checks(f4e, 4, False); put(f4e, "merge-in-gate-r4.md", "CONFLICT(1): a.cs\nexit=1\n"); put(f4e, "merge-resolved.md", NOTE)
code, out, err = tool(f4e, "resolved", "4", "merge-resolved.md")
row = json.loads(state(f4e).decode().splitlines()[-1])
check("F4 (e) resolved 4 <note> with logs/merge-in-gate-r4.md present is written — a merge-in-gate line of round 4 marked resolved by hand — and read then gives next report, round 4",
      code == 0 and (row.get("stage"), row.get("round"), row.get("data")) == ("merge-in-gate", 4, {"resolved": "by hand", "note": "merge-resolved.md"}) and at(f4e) == ["report", 4, 4],
      f"{code} «{out}» «{err}» {row} {at(f4e)}")

f4f = fixed("F4f", 4); checks(f4f, 4, False); put(f4f, "verify-port-r4.log", CLEAN)
code, out, err = done(f4f, "merge-in-gate", 4, {"gate": "GATE9"}, log=PORT)
row = json.loads(state(f4f).decode().splitlines()[-1])
check("F4 (f) done merge-in-gate 4, its log holding «exit=0» and a passing logs/verify-port-r4.log, exits 0; its line is merge-in-gate of round 4, and read then gives next report, round 4",
      (code, out) == (0, "state: merge-in-gate r4 done") and (row.get("stage"), row.get("round")) == ("merge-in-gate", 4) and at(f4f) == ["report", 4, 4], f"{code} «{out}» «{err}» {row} {at(f4f)}")

# TSK-35 part 2 (requirements 4 and 6): the lane's item in Azure Boards after each line
b1 = lane("B1"); asked(); put(b1, "private-git-r0.md", "x\n"); put(b1, "code-r0.md", "x\n")
code, out, err = tool(b1, "done", "private-git", "0", '{"worktree": "X:/lanes/L7"}')
full = os.path.abspath(b1)
check("B1 a done line asks Boards «lane <the lane folder, a full path>» once, after the line is written; the output is the «state:» line alone",
      code == 0 and out == "state: private-git r0 done" and asked() == [f"lane {full}"] and state(b1) is not None, f"{code} «{out}» «{err}»")
code, out, err = tool(b1, "done", "code", "0", failing=True)
lines_now = state(b1).decode().splitlines() if state(b1) else []
check("B2 (requirement 6) with the stand-in failing, done still ends 0 with its line written; the tool's reason and «Boards lane: exit 1; the step goes on» are on stderr",
      code == 0 and out == "state: code r0 done" and len(lines_now) == 2 and "stand-in: Azure DevOps refused it" in err and "Boards lane: exit 1; the step goes on" in err and asked() == [f"lane {full}"],
      f"{code} «{out}» «{err}» {len(lines_now)}")
code, out, err = tool(b1, "done", "verify", "0", "not json")
check("B3 a refused done (exit 2) asks the tool nothing", code == 2 and asked() == [], f"{code} {err}")
b4 = lane("B4"); put(b4, "merge-in-gate-r0.md", "CONFLICT(1): a.cs\nexit=1\n")
put(b4, "merge-resolved.md", "# Resolved by hand\nsummary: added lines missing 0/9, removed lines still present 0/1\n")
code, out, err = tool(b4, "resolved", "0", "merge-resolved.md", failing=True)
check("B4 resolved asks for the lane's item too, after its line, and a failing tool leaves its exit 0",
      code == 0 and out.startswith("state: merge-in-gate r0 done") and asked() == [f"lane {os.path.abspath(b4)}"] and "the step goes on" in err, f"{code} «{out}» «{err}»")

b5 = lane("B5"); asked(); put(b5, "private-git-r0.md", "x\n")
code, out, err = tool(b5, "done", "private-git", "0", refused=True)
check("B5 with Azure refusing the token, done fails the step with exit 3, its line already written and «Azure refused the token» on stderr",
      code == 3 and out == "state: private-git r0 done" and "Azure refused the token" in err and "the step goes on" not in err and state(b5) is not None and asked() == [f"lane {os.path.abspath(b5)}"], f"{code} «{out}» «{err}»")
b6 = lane("B6"); put(b6, "merge-in-gate-r0.md", "CONFLICT(1): a.cs\nexit=1\n")
put(b6, "merge-resolved.md", "# Resolved by hand\nsummary: added lines missing 0/9, removed lines still present 0/1\n")
code, out, err = tool(b6, "resolved", "0", "merge-resolved.md", refused=True)
check("B6 resolved fails the same way", code == 3 and "Azure refused the token" in err, f"{code} «{out}» «{err}»")

# ---- a work item (A20, A26, A28, A31, A34): read --brief — what a job relays to the run: the verify's and the refute's data cut to what
# lane-run.js reads of them, whole when it is small enough, never a cut line when it is not
def wide(name, items, verdict_data=None):
    # one blocking discrepancy among low ones: the severities differ, so a projection that fixes them is seen, and TB1's brief fits
    # 2,500 bytes with its line end (two blocking ones printed 2,502 — verify r2 of lane 909)
    folder = coded(name)
    long_verify = verdict_data if verdict_data is not None else {
        "lane": 7, "claimsChecked": 17, "verdict": "does-not-match", "missingFromReport": ["m" * 700],
        "discrepancies": [{"claim": "c" * 100, "found": "f" * 400, "severity": "blocking" if n == 0 else "low"} for n in range(17)]}
    done(folder, "verify", 0, long_verify); done(folder, "hunt", 0, {"seat": None})
    done(folder, "refute", 0, {"items": items, "standing": True})
    return folder, long_verify


def whole(verify, items):
    """What read prints for a lane wide() seeded, byte for byte: the state at fix r1 with every stage's data as it was written."""
    return json.dumps({"next": "fix", "round": 1, "fixRounds": 0,
                       "last": {"private-git": {"round": 0, "data": {"worktree": "X:/lanes/L7", "work": "X:/work/L7"}}, "code": {"round": 0, "data": None},
                                "verify": {"round": 0, "data": verify}, "hunt": {"round": 0, "data": {"seat": None}},
                                "refute": {"round": 0, "data": {"items": items, "standing": True}}}, "missing": []}, ensure_ascii=False)


# refuted and inScope differ from each other and from item to item, so a projection that drops, swaps or fixes either one is seen
items8 = [{"source": "glm", "title": ("t" * (250 if n == 0 else 150)), "verdict": {"refuted": n != 0, "severity": "high", "inScope": n % 3 != 0, "reason": "r" * 300}} for n in range(8)]
tb1, tb1_verify = wide("TB1", items8)
code_full, out_full, _ = tool(tb1, "read"); raw_code, raw_full = printed(tb1, "read")
code_brief, out_brief, err_brief = tool(tb1, "read", "--brief"); raw_brief_code, raw_brief = printed(tb1, "read", "--brief")
full = json.loads(out_full) if code_full == 0 else {}
brief = json.loads(out_brief) if code_brief == 0 else {}
brief_items = (brief.get("last", {}).get("refute", {}).get("data", {}) or {}).get("items", [])
check("TB1r a lane at fix r1 whose verify r0 holds 17 discrepancies with long texts and whose refute r0 holds 8 items: read prints the whole object byte for byte as before (its stdout bytes, line end included)",
      code_full == raw_code == 0 and raw_full == as_printed(whole(tb1_verify, items8)), f"{code_full} {len(raw_full)} {raw_full[-12:]!r}")
check("TB1 the same lane: read --brief prints at most 2,500 bytes on stdout, its line end included, the verify as {verdict, discrepancies: [{severity} × 17]}, each refute item as exactly {title, verdict: {refuted, inScope}} and a 250-character title as its first 200 characters",
      code_full == 0 and code_brief == raw_brief_code == 0 and len(raw_brief) <= 2500 and raw_brief == as_printed(out_brief)
      and brief["last"]["verify"]["data"] == {"verdict": "does-not-match", "discrepancies": [{"severity": d["severity"]} for d in tb1_verify["discrepancies"]]}
      and [list(i) for i in brief_items] == [["title", "verdict"]] * 8 and all(list(i["verdict"]) == ["refuted", "inScope"] for i in brief_items)
      and [i["verdict"] for i in brief_items] == [{"refuted": s["verdict"]["refuted"], "inScope": s["verdict"]["inScope"]} for s in items8]
      and [i["title"] for i in brief_items] == ["t" * 200] + ["t" * 150] * 7 and brief["last"]["refute"]["data"]["standing"] is True
      and {k: v for k, v in brief.items() if k != "last"} == {k: v for k, v in full.items() if k != "last"}
      and all(brief["last"][k] == full["last"][k] for k in ("private-git", "code", "hunt")),
      f"{code_full} {code_brief} {len(raw_brief)} {raw_brief[-12:]!r} {err_brief}")

# data that is a text, a list or null is printed unchanged; a verify dict with no discrepancies loses what the run never reads; a refute item
# that is not an object with an object verdict stays in its place as null
tb2 = coded("TB2a")
done(tb2, "verify", 0, "a text of the verifier"); done(tb2, "hunt", 0, {"seat": None}); done(tb2, "refute", 0, ["a", "list"])
tb2_code, tb2_full, _ = tool(tb2, "read"); tb2b_code, tb2_brief, _ = tool(tb2, "read", "--brief")
tb2n = coded("TB2b")
done(tb2n, "verify", 0)
tb2n_code, tb2n_full, _ = tool(tb2n, "read"); tb2nb_code, tb2n_brief, _ = tool(tb2n, "read", "--brief")
tb2v = coded("TB2c")
done(tb2v, "verify", 0, {"verdict": "matches", "standing": False, "missingFromReport": "not relayed"})
tb2v_code, tb2v_full, _ = tool(tb2v, "read"); tb2vb_code, tb2v_brief, _ = tool(tb2v, "read", "--brief")
tb2i = coded("TB2d")
done(tb2i, "verify", 0, {"verdict": "matches", "discrepancies": []}); done(tb2i, "hunt", 0, {"seat": None}); done(tb2i, "refute", 0, {"items": [None, {"title": "missing verdict"}], "standing": False})
tb2i_code, tb2i_full, _ = tool(tb2i, "read"); tb2ib_code, tb2i_brief, _ = tool(tb2i, "read", "--brief")
tb2l = coded("TB2e")
done(tb2l, "verify", 0, ["a", "list", {"severity": "blocking"}]); done(tb2l, "hunt", 0, {"seat": None}); done(tb2l, "refute", 0, "a text of the refute")
tb2l_code, tb2l_full, _ = tool(tb2l, "read"); tb2lb_code, tb2l_brief, _ = tool(tb2l, "read", "--brief")
tb2r = coded("TB2f")
done(tb2r, "verify", 0, {"verdict": "matches", "discrepancies": []}); done(tb2r, "hunt", 0, {"seat": None}); done(tb2r, "refute", 0)
tb2r_code, tb2r_full, _ = tool(tb2r, "read"); tb2rb_code, tb2r_brief, _ = tool(tb2r, "read", "--brief")
check("TB2 verify and refute data that is a text, a list or null — each of the six — is printed unchanged by --brief; a verify dict with no discrepancies keeps verdict and standing only (read keeps it whole); refute items that are no object with an object verdict stay in their place as null, never dropped",
      tb2_code == tb2b_code == 0 and tb2_brief == tb2_full and tb2n_code == tb2nb_code == 0 and tb2n_brief == tb2n_full
      and tb2v_code == tb2vb_code == 0 and json.loads(tb2v_full)["last"]["verify"]["data"] == {"verdict": "matches", "standing": False, "missingFromReport": "not relayed"}
      and json.loads(tb2v_brief)["last"]["verify"]["data"] == {"verdict": "matches", "standing": False}
      and tb2i_code == tb2ib_code == 0 and json.loads(tb2i_full)["last"]["refute"]["data"]["items"] == [None, {"title": "missing verdict"}]
      and json.loads(tb2i_brief)["last"]["refute"]["data"] == {"standing": False, "items": [None, None]}
      and tb2l_code == tb2lb_code == 0 and tb2l_brief == tb2l_full and json.loads(tb2l_brief)["last"]["verify"]["data"] == ["a", "list", {"severity": "blocking"}]
      and json.loads(tb2l_brief)["last"]["refute"]["data"] == "a text of the refute"
      and tb2r_code == tb2rb_code == 0 and json.loads(tb2r_full)["last"]["refute"]["data"] is None and json.loads(tb2r_brief)["last"]["refute"]["data"] is None,
      f"{tb2_brief[:200]} | {tb2v_brief[:300]} | {tb2i_brief[:300]} | {tb2l_brief[-260:]} | {tb2r_brief[-200:]}")

# a brief over 3,600 bytes is never printed cut: exit 3 and a sentence on stderr, read itself unchanged
items40 = [{"source": "glm", "title": "t" * 200, "verdict": {"refuted": False, "severity": "high", "inScope": True, "reason": "r"}} for _ in range(40)]
tb3, tb3_verify = wide("TB3", items40)
tb3_code, _, tb3_err = tool(tb3, "read", "--brief"); tb3b_code, tb3_out = printed(tb3, "read", "--brief"); tb3r_code, tb3r_out = printed(tb3, "read")
check("TB3 a lane whose brief state is over 3,600 bytes (a refute r0 of 40 items with 200-character titles): read --brief writes no byte to stdout and «the brief state is <n> bytes, over 3,600: the run is not given it» on stderr, exits 3",
      tb3_code == tb3b_code == 3 and tb3_out == b"" and re.fullmatch(r"the brief state is \d+ bytes, over 3,600: the run is not given it", tb3_err) is not None,
      f"{tb3_code} {tb3b_code} {tb3_out[:80]!r} {tb3_err}")
check("TB3r the same lane: read still prints the whole state, byte for byte as it was seeded (its stdout bytes, line end included)",
      tb3r_code == 0 and tb3r_out == as_printed(whole(tb3_verify, items40)), f"{tb3r_code} {len(tb3r_out)} {tb3r_out[-12:]!r}")

# A31 (verify r3 of lane 909): the cap counts print's line end — a brief of exactly 3,600 printed bytes is given, one byte more is not.
# The width is the verdict's text, which the brief keeps whole; a hunt seat is shortened to 600 bytes (fix r3, TB5), so it cannot size it.
def sized_lane(name, width):
    folder = coded(name); done(folder, "verify", 0, {"verdict": "v" * width, "discrepancies": []}); done(folder, "hunt", 0, {"seat": None})
    return folder


_, probe = printed(sized_lane("TB4p", 0), "read", "--brief")
fit = 3600 - len(probe)
fit_code, fit_out = printed(sized_lane("TB4a", fit), "read", "--brief")
over_code, over_out = printed(sized_lane("TB4b", fit + 1), "read", "--brief")
check("TB4 the 3,600-byte cap is on the printed bytes, line end included: a brief that prints exactly 3,600 bytes is printed whole, one that would print 3,601 writes nothing and exits 3",
      fit_code == 0 and len(fit_out) == 3600 and over_code == 3 and over_out == b"", f"{fit_code} {len(fit_out)} {over_code} {len(over_out)}")


# lane 958: keys verify <round> — what the run reads of logs/verify-r<k>.json, on one printed line under the relay's cut
LS = os.linesep.encode("ascii")


def verify_json(name, data, rnd=2):
    folder = lane(name); put(folder, f"verify-r{rnd}.json", data if isinstance(data, str) else json.dumps(data)); return folder


big = {"lane": 7, "claimsChecked": 50, "verdict": "does-not-match", "missingFromReport": ["a", "b", "c"],
       "discrepancies": [{"claim": "c" * 300, "found": "f" * 100, "file": "x.cs", "severity": "blocking" if i < 12 else "minor"} for i in range(40)]}
k1 = verify_json("K1", big)
k1_code, k1_out = printed(k1, "keys", "verify", "2")
try: k1_keys = json.loads(k1_out.decode("utf-8")[len("verify-keys="):])
except ValueError: k1_keys = None
check("K1 a verdict file of over 17,000 bytes (40 discrepancies with 300-character claims) prints one verify-keys= line of at most 2,800 bytes holding lane, claimsChecked, verdict, the 40 severities and the missing count; exit 0",
      k1_code == 0 and len(json.dumps(big)) > 17000 and len(k1_out) <= 2800 and k1_out.count(b"\n") == 1 and k1_out.startswith(b"verify-keys=")
      and k1_keys == {"lane": 7, "claimsChecked": 50, "verdict": "does-not-match", "discrepancies": [{"severity": d["severity"]} for d in big["discrepancies"]], "missingFromReport": 3},
      f"{k1_code} {len(k1_out)} {k1_out[:120]!r}")
k2a_code, k2a_out = printed(lane("K2a"), "keys", "verify", "2")
k2b_code, k2b_out = printed(verify_json("K2b", "[]"), "keys", "verify", "2")
k2c_code, k2c_out = printed(verify_json("K2c", "{not json"), "keys", "verify", "2")
check("K2 no verdict file, a file that is `[]` and one that is no JSON: «verify-keys=none», exit 0",
      k2a_code == k2b_code == k2c_code == 0 and k2a_out == k2b_out == k2c_out == b"verify-keys=none" + LS, f"{k2a_out!r} {k2b_out!r} {k2c_out!r}")
k3_code, k3_out = printed(verify_json("K3", {"lane": 7, "claimsChecked": 130, "verdict": "does-not-match", "missingFromReport": [], "discrepancies": [{"severity": "blocking"}] * 130}), "keys", "verify", "2")
check("K3 130 discrepancies, every one blocking (a line over 2,800 bytes): «verify-keys=over <n> bytes», exit 0, never a cut line",
      k3_code == 0 and re.fullmatch(rb"verify-keys=over \d+ bytes\r?\n", k3_out) is not None, f"{k3_code} {k3_out[:80]!r}")
k4a_code, k4a_out = printed(lane("K4"), "keys", "refute", "2")
k4b_code, k4b_out = printed(lane("K4b"), "keys", "verify", "x")
check("K4 a wrong kind or round: the usage sentence on stderr, nothing on stdout, exit 2",
      k4a_code == k4b_code == 2 and k4a_out == k4b_out == b"", f"{k4a_code} {k4b_code} {k4a_out!r} {k4b_out!r}")
# K4r (fix r3, verify r2): a round the seat does not run in — past MAX_FIXES, or a digit that is no ASCII digit — is a wrong round too
k4r = [printed(lane(f"K4r{index}"), kind, seat, rnd) for index, (kind, seat, rnd) in enumerate((("keys", "verify", "5"), ("keys", "verify", "99"), ("keys", "verify", "²"), ("seat", "verify", "5"), ("seat", "hunt", "²")))]
check("K4r keys verify 5, 99 and «²», seat verify 5 and seat hunt «²»: the usage sentence, nothing on stdout, exit 2",
      all(code == 2 and out == b"" for code, out in k4r), f"{k4r}")

import importlib.util
sys.dont_write_bytecode = True   # loading the kit's module leaves no __pycache__ in the kit (session-guard R8)
_spec = importlib.util.spec_from_file_location("lane_state_under_check", os.path.join(kit, "lane_state.py"))
lane_state = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(lane_state)


def short_seat(line):
    """The kit's short_seat of the line, or None where the kit has none (its baseline), so K5 and K5b each fail and the checks after them still run."""
    shorten = getattr(lane_state, "short_seat", None)
    return shorten(line) if shorten else None


def fits_seat(text, head):
    """A shortened seat line: a text of 600 UTF-8 bytes at most that keeps its head and ends with «…)»."""
    return isinstance(text, str) and len(text.encode("utf-8")) <= 600 and text.startswith(head) and text.endswith("…)")


answered_long = "SEAT verify answered=1 asked=1 :: sol=answered(" + "é" * 299 + "x" * 4700 + ")"
refused_long = "SEAT verify answered=0 asked=1 :: sol=silent(3 refused: " + "r" * 4950 + ")"
malformed_long = "SEAT verify answered=1 asked=1 :: sol=answered(" + "m" * 5000
boundary = "SEAT verify answered=1 asked=1 :: sol=answered(" + "b" * (600 - len("SEAT verify answered=1 asked=1 :: sol=answered(") - 1) + ")x"
seat_short = [short_seat(line) for line in (answered_long, refused_long, malformed_long, boundary)]
check("K5 SEAT lines of 5,000 bytes: answered and refused keep their head and end with «)» in 600 bytes at most, a malformed one and one whose first 600 bytes look answered stay «SEAT verify malformed»",
      fits_seat(seat_short[0], "SEAT verify answered=1 asked=1 :: sol=answered(")
      and fits_seat(seat_short[1], "SEAT verify answered=0 asked=1 :: sol=silent(3 refused: ")
      and seat_short[2] == seat_short[3] == "SEAT verify malformed" and short_seat("SEAT verify answered=1 asked=1 :: sol=answered(ok)") == "SEAT verify answered=1 asked=1 :: sol=answered(ok)",
      [(len(s.encode("utf-8")), s[:70]) if isinstance(s, str) else s for s in seat_short])
# K5b (fix r1): the class is the run's own reading of the raw line — one verify seat whose detail runs to the last «)», so a refusal
# whose detail holds « ; » stays a refusal; the seat CLI keeps a line's trailing space, so a raw line the run rejects is never cleaned into one it accepts
refused_semicolon = "SEAT verify answered=0 asked=1 :: sol=silent(3 refused: quota ; " + "r" * 4900 + ")"
k5b_refused = short_seat(refused_semicolon)
k5b = lane("K5b")
put(k5b, "verify-sol-r2.log", "SEAT verify answered=1 asked=1 :: sol=answered(" + "a" * 4900 + ") \nscript-exit=0\n")
k5b_long_code, k5b_long = printed(k5b, "seat", "verify", "2")
k5c = lane("K5c")
put(k5c, "verify-sol-r2.log", "SEAT verify answered=1 asked=1 :: sol=answered(300s) \nscript-exit=0\n")
k5c_short_code, k5c_short = printed(k5c, "seat", "verify", "2")
check("K5b a 5,000-byte refusal whose detail holds « ; » keeps «sol=silent(3 refused: » and ends with «)» in 600 bytes; the seat CLI on a 5,000-byte answered line ending «) » prints «verify-seat=SEAT verify malformed», on a short one ending «) » the line with its space, exit 0",
      fits_seat(k5b_refused, "SEAT verify answered=0 asked=1 :: sol=silent(3 refused: quota ; ")
      and k5b_long_code == 0 and k5b_long == b"verify-seat=SEAT verify malformed" + LS
      and k5c_short_code == 0 and k5c_short == b"verify-seat=SEAT verify answered=1 asked=1 :: sol=answered(300s) " + LS,
      [k5b_refused[:80] if isinstance(k5b_refused, str) else k5b_refused, k5b_long[:80], k5c_short])
k6 = []
for index, missing in enumerate((None, "absent", "abc", [1], ["a", 2])):
    data = {"lane": 7, "claimsChecked": 1, "verdict": "matches", "discrepancies": []}
    if missing != "absent": data["missingFromReport"] = missing
    k6.append(printed(verify_json(f"K6{index}", data), "keys", "verify", "2"))
k6e_code, k6e_out = printed(verify_json("K6e", {"lane": 7, "claimsChecked": 1, "verdict": "matches", "discrepancies": [], "missingFromReport": []}), "keys", "verify", "2")
check("K6 a missingFromReport that is absent, null, a text or holds a non-text prints exactly «verify-keys={}» (exit 0); an empty list gives a count of 0",
      all(code == 0 and out == b"verify-keys={}" + LS for code, out in k6) and k6e_code == 0 and b'"missingFromReport":0' in k6e_out, f"{k6} {k6e_out!r}")

# K5h (fix r3: verify r2, refute r2): the run reads a hunt line by its head (everySilent, asked=0), as the hunt job's grep does — a detail
# is split only before a seat's name, and a line whose detail will not split keeps its head, never «SEAT hunt malformed»
HUNT_SILENT = "SEAT hunt answered=0 asked=1 :: sol=silent(refused: "
sol_silent = HUNT_SILENT + "quota ; " + "q" * 161 + " ; " + "z" * 500 + ")"
FREE_SILENT = "SEAT hunt answered=0 asked=2 :: glm=not-asked(quota ; "
free_silent = FREE_SILENT + "g" * 150 + ") ; qwen=not-asked(" + "w" * 500 + ")"
unsplit = "SEAT hunt answered=0 asked=1 :: sol=silent(" + "u" * 5000
k5h = [short_seat(line) for line in (sol_silent, free_silent, unsplit)]
check("K5h hunt lines over 600 bytes: a 700-byte Sol refusal and a free line whose details hold « ; » keep every seat, «(» … «…)» each, in 600 bytes; one whose detail never closes keeps its head «SEAT hunt answered=0 asked=1 :: » in 600 bytes",
      len(sol_silent.encode("utf-8")) > 700 and fits_seat(k5h[0], HUNT_SILENT + "quota ; ")
      and fits_seat(k5h[1], FREE_SILENT) and k5h[1] is not None and " ; qwen=not-asked(" in k5h[1]
      and isinstance(k5h[2], str) and len(k5h[2].encode("utf-8")) <= 600 and k5h[2].startswith("SEAT hunt answered=0 asked=1 :: sol=silent(uuu"),
      [(len(s.encode("utf-8")), s[:60], s[-30:]) if isinstance(s, str) else s for s in k5h])

# TB5 (fix r3, refute r2): the brief gives the run the hunt's seat as short_seat makes it; read keeps the whole line
HUNT_ANSWERED = "SEAT hunt answered=1 asked=1 :: sol=answered("
tb5 = coded("TB5"); done(tb5, "verify", 0, {"verdict": "matches", "discrepancies": []}); done(tb5, "hunt", 0, {"seat": HUNT_ANSWERED + "h" * 5000 + ")"})
tb5_code, tb5_out = printed(tb5, "read", "--brief"); tb5r_code, tb5r_out = printed(tb5, "read")
tb5_seat = json.loads(tb5_out)["last"]["hunt"]["data"]["seat"] if tb5_code == 0 else None
check("TB5 a hunt seat of 5,000 bytes: read --brief exits 0 under 3,600 bytes with the seat shortened to 600 bytes, its head and «…)» kept; read keeps the whole line",
      tb5_code == 0 and len(tb5_out) <= 3600 and fits_seat(tb5_seat, HUNT_ANSWERED)
      and tb5r_code == 0 and json.loads(tb5r_out)["last"]["hunt"]["data"]["seat"] == HUNT_ANSWERED + "h" * 5000 + ")",
      f"{tb5_code} {len(tb5_out)} {tb5_seat[:60] if isinstance(tb5_seat, str) else tb5_seat}")

# K8 (fix r3, verify r2): a line of STATE.jsonl ends only at «\n» — U+2028 and U+2029 inside a written text never end it, so the line stays
k8 = coded("K8"); k8_title = "line sep para sep"
done(k8, "verify", 0, {"verdict": "matches", "discrepancies": []}); done(k8, "hunt", 0, {"seat": None})
done(k8, "refute", 0, {"standing": False, "items": [{"source": "sol", "title": k8_title, "verdict": {"refuted": True, "severity": "low", "inScope": False, "reason": "r"}}]})
k8_code, k8_out, _ = tool(k8, "read", "--brief")
k8_items = (json.loads(k8_out)["last"].get("refute", {}).get("data") or {}).get("items") if k8_code == 0 else None
check("K8 a refute whose title holds U+2028 and U+2029, written by done: read --brief keeps the refute line, its title back whole",
      k8_code == 0 and k8_items == [{"title": k8_title, "verdict": {"refuted": True, "inScope": False}}],
      f"{k8_code} {k8_out[:300]!r}")

# K7 (fix r3, refute r2): a lone surrogate — the JSON escape \ud800, which json.loads keeps — is printed back as that escape, never a crash
k7 = verify_json("K7", '{"lane": 7, "claimsChecked": 1, "verdict": "\\ud800", "discrepancies": [], "missingFromReport": []}')
k7_code, k7_out = printed(k7, "keys", "verify", "2")
k7b = coded("K7b")
with open(os.path.join(k7b, "STATE.jsonl"), "a", encoding="utf-8", newline="\n") as state_file:
    state_file.write(json.dumps({"at": "2026-12-01T00:00:00Z", "stage": "verify", "round": 0, "data": {"verdict": "\ud800", "discrepancies": []}}) + "\n")
k7b_code, k7b_out = printed(k7b, "read", "--brief")
check("K7 a verdict holding the escape \\ud800: keys verify prints its verify-keys= line with that escape, exit 0; read --brief on a state line holding it exits 0 and its JSON gives the same text back",
      k7_code == 0 and k7_out == b'verify-keys={"lane":7,"claimsChecked":1,"verdict":"\\ud800","discrepancies":[],"missingFromReport":0}' + LS
      and k7b_code == 0 and json.loads(k7b_out)["last"]["verify"]["data"]["verdict"] == "\ud800",
      f"{k7_code} {k7_out[:120]!r} {k7b_code} {k7b_out[-120:]!r}")

# K9 (fix r4: verify r3, refute r3): the seat's line is the log's raw line, ended by a line feed only — splitlines() also ends one at
# U+2028 or U+0085, so a malformed line was relayed as its valid start and a refusal lost its class before short_seat read it (A12)
K9_HEAD = "SEAT verify answered=1 asked=1 :: sol=answered("
k9_lines = (K9_HEAD + "b" * (600 - len(K9_HEAD) - 1) + ") x", "SEAT verify answered=0 asked=1 :: sol=silent(3 refused: quota\u0085" + "r" * 900 + ")")
k9 = []
for index, seat in enumerate(k9_lines):
    folder = lane(f"K9{index}"); put(folder, "verify-sol-r2.log", f"round: Codex Sol 6.2 verifies the report\n{seat}\nscript-exit=0\n")
    code, out = printed(folder, "seat", "verify", "2"); k9.append((code, out.decode("utf-8", "replace")))
k9_refusal = k9[1][1][len("verify-seat="):].rstrip("\r\n")
check("K9 seat verify on a raw line whose first 600 bytes are a valid answered line followed by U+2028 and «x»: «verify-seat=SEAT verify malformed»; on a 1,000-byte refusal holding U+0085: «sol=silent(3 refused: quota» and the U+0085 kept, ending with «…)» in 600 bytes; exit 0",
      k9[0] == (0, "verify-seat=SEAT verify malformed" + os.linesep) and k9[1][0] == 0
      and k9_refusal.startswith("SEAT verify answered=0 asked=1 :: sol=silent(3 refused: quota\u0085") and k9_refusal.endswith("…)") and len(k9_refusal.encode("utf-8")) <= 600,
      f"{[(code, out[:90]) for code, out in k9]}")

# K4n (fix r4: verify r3, refute r3): a round is read in its plain form — «02» is round 2, its files verify-r2.json and
# verify-sol-r2.log — and a round of 5,000 digits is a wrong round (the usage sentence, exit 2), never int()'s refusal past 4,300 digits
k4n = verify_json("K4n", {"lane": 7, "claimsChecked": 1, "verdict": "matches", "discrepancies": [], "missingFromReport": []})
put(k4n, "verify-sol-r2.log", "SEAT verify answered=1 asked=1 :: sol=answered(ok)\nscript-exit=0\n")
k4n_keys, k4n_seat = printed(k4n, "keys", "verify", "02"), printed(k4n, "seat", "verify", "02")
k4n_long = [printed(k4n, kind, "verify", "9" * 5000) for kind in ("keys", "seat")] + [tool(k4n, "done", "verify", "9" * 5000)[:2]]
check("K4n keys verify 02 and seat verify 02 read round 2's verify-r2.json and verify-sol-r2.log; keys, seat and done with a round of 5,000 digits: nothing on stdout, exit 2",
      k4n_keys == (0, b'verify-keys={"lane":7,"claimsChecked":1,"verdict":"matches","discrepancies":[],"missingFromReport":0}' + LS)
      and k4n_seat == (0, b"verify-seat=SEAT verify answered=1 asked=1 :: sol=answered(ok)" + LS)
      and all(code == 2 and out in (b"", "") for code, out in k4n_long),
      f"{k4n_keys} {k4n_seat} {[(code, out[:40]) for code, out in k4n_long]}")

# K10 (fix r5: verify r4, item 2): the run reads the relayed seat with JavaScript, whose «.» stops at CR, U+2028 and U+2029 — a verify
# line holding one is malformed at any length, and the log is read with no newline translation, so a bare CR inside a line stays in it
# (a CRLF line end is dropped); a hunt line is cut before the first such character, its head kept
K10_HEAD = "SEAT verify answered=1 asked=1 :: sol=answered("
k10_logs = (
    f"{K10_HEAD}ok x)\nscript-exit=0\n",                                     # short, U+2028 inside
    f"{K10_HEAD}{'b' * 700} x)\nscript-exit=0\n",                            # long, U+2029 past byte 600
    f"{K10_HEAD}ok)\rtail)\nscript-exit=0\n",                                     # a bare CR inside an LF line
    f"{K10_HEAD}300s)\r\nscript-exit=0\r\n",                                      # a CRLF log: the line end dropped
)
k10 = []
for index, text in enumerate(k10_logs):
    folder = lane(f"K10{index}")
    open(os.path.join(folder, "logs", "verify-sol-r2.log"), "w", encoding="utf-8", newline="").write(text)
    k10.append(printed(folder, "seat", "verify", "2"))
k10h = lane("K10h")
open(os.path.join(k10h, "logs", "hunt-r2.md"), "w", encoding="utf-8", newline="").write(
    "SEAT hunt answered=1 asked=1 :: sol=answered(300s tail) ; glm=not-asked(postponed)\nscript-exit=0\n")
k10h_code, k10h_out = printed(k10h, "seat", "hunt", "2")
k10h_line = k10h_out.decode("utf-8", "replace").rstrip("\r\n")
check("K10 seat verify on a short line holding U+2028, a long one holding U+2029 past byte 600 and one holding a bare CR: «verify-seat=SEAT verify malformed» each; a CRLF log's valid line relayed without its CR; a hunt line holding U+2028: cut before it, «…» last, its head kept; no printed line holds CR, U+2028 or U+2029; exit 0",
      k10[:3] == [(0, b"verify-seat=SEAT verify malformed" + LS)] * 3
      and k10[3] == (0, f"verify-seat={K10_HEAD}300s)".encode("utf-8") + LS)
      and k10h_code == 0 and k10h_line == "hunt-seat=SEAT hunt answered=1 asked=1 :: sol=answered(300s…"
      and not any(c in k10h_line for c in "\r  "),
      f"{k10} {k10h_code} {k10h_line!r}")

# K11 (fix r5: verify r4, item 3): a round written with 4,999 leading zeros is round 2 — runs_in takes it, and keys and seat read
# round 2's files, never int() of the whole token (which refuses past 4,300 digits)
k11_round = "0" * 4999 + "2"
k11_keys, k11_seat = printed(k4n, "keys", "verify", k11_round), printed(k4n, "seat", "verify", k11_round)
check("K11 keys verify and seat verify with a round of 4,999 zeros then «2»: round 2's keys and seat lines, exit 0",
      k11_keys == k4n_keys and k11_seat == k4n_seat, f"{k11_keys[0]} {k11_keys[1][:80]!r} {k11_seat[0]} {k11_seat[1][:80]!r}")


# ---- a work item (lane 955): the event lines — opened, specced, started, stopped, reported, carried, dropped
def cr_lane(case, cr, number):
    """<work>/<case>/CR-<cr>/L<number>, with its logs/ — the layout `carried` and `opened --from` read."""
    folder = os.path.join(work, case, f"CR-{cr}", f"L{number}"); os.makedirs(os.path.join(folder, "logs"), exist_ok=True); return folder


def lines_of(folder):
    path = os.path.join(folder, "STATE.jsonl")
    return [json.loads(raw) for raw in open(path, encoding="utf-8").read().splitlines()] if os.path.exists(path) else []


def seeded(folder, from_=None, gate="GATE3", title="t"):
    """A lane folder as `open` leaves it — its ROWS.md and its opened line — written directly: `opened` takes a new number no more."""
    data = {"gate": gate, "title": title, **({"from": from_} if from_ else {})}
    open(os.path.join(folder, "ROWS.md"), "w", encoding="utf-8", newline="\n").write("2407\n")
    open(os.path.join(folder, "STATE.jsonl"), "a", encoding="utf-8", newline="\n").write(json.dumps({"at": "2026-12-01T09:00:00Z", "stage": "opened", "round": 0, "data": data}) + "\n")


def event_of(folder, name):
    return [line for line in lines_of(folder) if line["stage"] == name]


def via_module(folder, call):
    """An event the callers write through lane_state.event (make_lane_flow.py's specced), run in the tree's own module."""
    code = f"import sys; sys.dont_write_bytecode = True; sys.path.insert(0, {kit!r}); import lane_state; {call}"
    ran = subprocess.run([sys.executable, "-I", "-c", code, folder], capture_output=True, text=True, encoding="utf-8", env=boards_env())
    return ran.returncode


e1 = os.path.join(work, "E1"); asked()
e1_runs = [tool(e1, "opened", *args) for args in (("GATE251", "", "2407"), ("GATE251", "x", ""), ("gate251", "t", "2407"), ("GATE0", "t", "2407"), ("GATE 5", "t", "2407"))]
e1_codes = [run[0] for run in e1_runs]
# verify r3 of lane 955 (item 6): the refusal is opened's own sentence, never the usage an unknown verb gets
check("E1 opened with no title, no rows, or a gate of another shape (gate251, GATE0, «GATE 5») exits 2 with «opened needs the gate, the title and the rows: nothing written» and writes no state file",
      e1_codes == [2] * 5 and all("opened needs the gate, the title and the rows: nothing written" in run[2] for run in e1_runs)
      and not os.path.exists(os.path.join(e1, "STATE.jsonl")) and asked() == [], f"{e1_runs}")

e2 = cr_lane("E2", 7, 5)
asked(); e2_code, e2_out, _ = tool(e2, "opened", "GATE3", "t", "2407, 2428", "--from", "the change request/L5")
e2_line = lines_of(e2)[0] if lines_of(e2) else {}
e2_data = dict(e2_line.get("data", {}))
check("E2 opened GATE3 «t» «2407, 2428» --from the change request/L5 (a carry keeping its number) in an empty lane: exit 0, one line {gate, title}, ROWS.md two ids, read still says private-git, the tool asked «lane <folder>» once",
      e2_code == 0 and len(lines_of(e2)) == 1 and e2_line.get("stage") == "opened" and e2_data == {"gate": "GATE3", "title": "t", "from": "the change request/L5"}
      and open(os.path.join(e2, "ROWS.md"), encoding="utf-8").read() == "2407\n2428\n" and read(e2)["next"] == "private-git" and [(a.split(" ", 1)[0], os.path.normcase(os.path.abspath(a.split(" ", 1)[1]))) for a in asked()] == [("lane", os.path.normcase(os.path.abspath(e2)))], f"{e2_code} {lines_of(e2)}")

e3b = cr_lane("E3b", 7, 5); done(e3b, "code", 0)
e3a_before, e3b_before = state(e2), state(e3b)
e3_runs = [tool(e2, "opened", "GATE3", "t", "2407", "--from", "the change request/L5"), tool(e3b, "opened", "GATE3", "t", "2407", "--from", "the change request/L5")]
e3_codes = [run[0] for run in e3_runs]
check("E3 opened again on a folder holding its opened line, or any other line, exits 2 with «<name> is already opened: nothing written» and leaves the bytes as they were",
      e3_codes == [2, 2] and all("L5 is already opened: nothing written" in run[2] for run in e3_runs) and state(e2) == e3a_before and state(e3b) == e3b_before, f"{e3_runs}")

# verify r4 of lane 955 (item 16): a STATE.jsonl holding only a line cut off, or only a line that is no JSON, is a folder already written —
# opened refuses it, asks no tool and leaves its bytes; R2 keeps the exception for --backfill alone
e3_odd = []
for case, text in (("E3c", b'{"at": "2026-11-30T09:00:00Z", "stage": "code", "rou'), ("E3n", b"not json\n")):
    odd = cr_lane(case, 7, 5); open(os.path.join(odd, "STATE.jsonl"), "wb").write(text); asked()
    run = tool(odd, "opened", "GATE3", "t", "2407", "--from", "the change request/L5")
    e3_odd.append((run[0], "L5 is already opened: nothing written" in run[2], state(odd) == text, asked(), os.path.exists(os.path.join(odd, "ROWS.md"))))
check("E3c opened on a folder whose STATE.jsonl holds only a line cut off, or only a line that is no JSON: exit 2 «L5 is already opened: nothing written», the bytes unchanged, no tool asked, no ROWS.md",
      e3_odd == [(2, True, True, [], False)] * 2, f"{e3_odd}")

e4 = cr_lane("E4", 7, 5); done(e4, "private-git", 0); done(e4, "code", 0); put(e4, "stop-r2.md", "the verify gave no proof\n")
e4_ok = tool(e4, "stopped", "verify", "2", "stop-r2.md")
e4_stop = event_of(e4, "stopped")
e4_before = state(e4)
e4_bad = [tool(e4, "stopped", "verify", "2", "../x.md")[0], tool(e4, "stopped", "nothing", "2", "stop-r2.md")[0]]
check("E4 stopped verify 2 stop-r2.md writes {stage, round, why}; a path as the file and an unknown stage exit 2 and write nothing",
      e4_ok[0] == 0 and [l["data"] for l in e4_stop] == [{"stage": "verify", "round": 2, "why": "stop-r2.md"}] and e4_bad == [2, 2] and state(e4) == e4_before, f"{e4_ok} {e4_stop} {e4_bad}")

e5 = cr_lane("E5", 7, 5); e5_peer = cr_lane("E5", 7, 6)
done(e5, "private-git", 0); done(e5, "code", 0)
for e5_round in range(4):
    checks(e5, e5_round, True); done(e5, "fix", e5_round + 1)
checks(e5, 4, True)   # the spec's arrangement: a lane at refute r4, something still standing
seeded(e5_peer)
put(e5, "stop-r0.md", "why\n"); put(e5, "report-r0.md", "the report\n"); put(e5, "drop.md", "given up\n")
e5_before = read(e5)
e5_line_count = len(lines_of(e5))
e5_steps = [("opened", "GATE3", "t", "2407", "--backfill"), ("started", "verify", "0"), ("stopped", "verify", "0", "stop-r0.md"), ("reported", "report-r0.md"), ("carried", "L6"), ("dropped", "drop.md")]
e5_same = []
for step in e5_steps:
    e5_same.append(tool(e5, *step)[0] == 0 and read(e5) == e5_before)
e5_same.append(via_module(e5, "lane_state.event(sys.argv[1], 'specced', {'spec': 'SPEC.md'})") == 0 and read(e5) == e5_before)
check("E5 a lane at refute r4 with something standing (read: next report, round 4, fix rounds 4): each of the seven event lines written in turn leaves what read says (next, round, last, missing) as it was",
      all(e5_same) and len(e5_same) == 7 and [e5_before.get("next"), e5_before.get("round"), e5_before.get("fixRounds")] == ["report", 4, 4] and len(lines_of(e5)) == e5_line_count + 7,
      f"{e5_same} {at(e5)} {len(lines_of(e5))} {e5_line_count}")

e6 = cr_lane("E6", 7, 5); e6_none = cr_lane("E6n", 7, 4)
done(e6, "private-git", 0); seeded(cr_lane("E6", 7, 6))
e6_bad = []
for arg in ("", "  ", "L0", "l5", "CR-x/L5", "L5/", "../L5", "L5", "the change request/L5"):
    e6_before = state(e6); e6_bad.append((tool(e6, "carried", arg)[0], state(e6) == e6_before))
e6_never = tool(e6_none, "carried", "L6")
e6_gone = tool(e6, "dropped", "gone.md")
e6_ok = tool(e6, "carried", "L6")
check("E6 carried refuses an empty carry, a wrong shape, itself, a lane that never ran and one with no opened line (exit 2, the file's bytes unchanged after each); dropped with no such file exits 2; carried L6 writes {carry}",
      e6_bad == [(2, True)] * 9 and e6_never[0] == 2 and not os.path.exists(os.path.join(e6_none, "STATE.jsonl")) and e6_gone[0] == 2 and e6_ok[0] == 0 and [l["data"] for l in event_of(e6, "carried")] == [{"carry": "L6"}], f"{e6_bad} {e6_never} {e6_gone} {e6_ok}")

# plan 1's TC1–TC3: a lane at refute r4 standing carried to L5 (read unchanged, the line the file's last); a lane that never ran and a lane
# carried to itself, in both spellings, refused with their sentences; a carry to the same number in another change request accepted
tc1 = cr_lane("TC", 7, 4); tc1_to = cr_lane("TC", 7, 5); seeded(tc1_to)
done(tc1, "private-git", 0); done(tc1, "code", 0)
for tc_round in range(4):
    checks(tc1, tc_round, True); done(tc1, "fix", tc_round + 1)
checks(tc1, 4, True)
tc1_read = at(tc1)
tc1_code, tc1_out, _ = tool(tc1, "carried", "L5")
tc1_last, tc1_after = lines_of(tc1)[-1], at(tc1)
tc3_never = tool(cr_lane("TCn", 7, 4), "carried", "L5")
tc3_bytes = state(tc1)
tc3_self = [tool(tc1, "carried", carry) for carry in ("L4", "the change request/L4")]
tc3_unchanged = state(tc1) == tc3_bytes
seeded(cr_lane("TC", 8, 4))
tc3_cross = tool(tc1, "carried", "the change request/L4")
check("E6 TC1–TC3 a lane at refute r4 standing: carried L5 exits 0 printing «state: carried», its line {carry: L5} is the file's last, read unchanged (report, 4, 4); "
      "a lane that never ran is refused «L4 has no STATE.jsonl: a lane that never ran is not carried»; L4 and the change request/L4 on the change request/L4 «a lane is not carried to itself», the bytes unchanged; the change request/L4, the same number in another change request, accepted",
      (tc1_code, tc1_out) == (0, "state: carried") and (tc1_last["stage"], tc1_last["round"]) == ("carried", 0)
      and tc1_last["data"] == {"carry": "L5"} and tc1_read == tc1_after == ["report", 4, 4]
      and tc3_never[0] == 2 and "L4 has no STATE.jsonl: a lane that never ran is not carried" in tc3_never[2]
      and [c[0] for c in tc3_self] == [2, 2] and all("a lane is not carried to itself" in c[2] for c in tc3_self) and tc3_unchanged
      and tc3_cross[0] == 0 and lines_of(tc1)[-1]["data"]["carry"] == "the change request/L4",
      f"{tc1_code} {tc1_out!r} {tc1_last} {tc1_read} {tc1_after} {tc3_never} {tc3_self} {tc3_cross}")

# plan 1's A1: a STATE.jsonl ending without LF — a whole JSON line, then a cut one — gets the carried line on a line of its own
e6_unended = []
for case, tail in (("E6w", '{"at": "2026-11-30T09:00:00Z", "stage": "private-git", "round": 0, "data": {}}'), ("E6c", '{"at": "2026-11-30T09:00:00Z", "stage": "code", "rou')):
    source = cr_lane(case, 7, 4); seeded(cr_lane(case, 7, 5))
    original = tail.encode("utf-8")
    open(os.path.join(source, "STATE.jsonl"), "wb").write(original)
    code = tool(source, "carried", "L5")[0]
    after = state(source) or b""
    last = after.decode("utf-8").split("\n")[-2] if after.endswith(b"\n") else ""
    try:
        line = json.loads(last)
    except ValueError:
        line = {}
    e6_unended.append(code == 0 and after.startswith(original + b"\n") and line.get("stage") == "carried" and line.get("round") == 0 and line.get("data", {}).get("carry") == "L5")
check("E6b a STATE.jsonl ending in a whole JSON line, or in a cut one, without LF: carried exits 0, the original bytes plus LF are a prefix of the new file, and its last line parses alone as the carried line",
      e6_unended == [True, True], f"{e6_unended}")

e7, e7b = cr_lane("E7", 7, 5), cr_lane("E7b", 7, 5)
e7_runs = [tool(e7, "opened", "GATE3", "t", "2407", "--from", "the change request/L5", failing=True), tool(e7b, "opened", "GATE3", "t", "2407", "--from", "the change request/L5", refused=True)]
e7_kept = [[line["stage"] for line in lines_of(folder)] for folder in (e7, e7b)]
check("E7 a carry keeping its number whose item the tool did not move (exit 1) ends 1, and when Azure refused the token (exit 3) ends 3 — its opened line is kept each time, for flush (A3), and said so",
      [r[0] for r in e7_runs] == [1, 3] and e7_kept == [["opened"], ["opened"]] and all("its opened line is kept" in r[2] for r in e7_runs), f"{e7_runs} {e7_kept}")

# ---- a work item (lane 977): a lane is opened by `open`, numbered by its own Azure item
def with_boards(**more):
    return dict(boards_env(), **more)


def run_open(folder_name, *args, **more):
    """`open` on a scratch CR work folder under $PIPELINE_WORK, the stand-in's answer set by `more`; (code, stdout, stderr)."""
    ran = subprocess.run([sys.executable, "-I", os.path.join(kit, "lane_state.py"), folder_name, "open", *args], capture_output=True, text=True, encoding="utf-8", env=with_boards(**more))
    return ran.returncode, ran.stdout.strip(), ran.stderr.strip()


def cr_work(case, cr=7):
    folder = os.path.join(work, case, f"CR-{cr}"); os.makedirs(folder, exist_ok=True); return folder


def lane_folders(cr_folder):
    return sorted(name for name in os.listdir(cr_folder) if re.fullmatch(r"L[0-9]+", name))


o1 = cr_work("O1"); asked()
o1_code, o1_out, o1_err = run_open(o1, "GATE3", "t", "2410, 2411", BOARDS_OUT="lane=2480")
o1_lines = lines_of(os.path.join(o1, "L2480"))
check("O1 open GATE3 «t» «2410, 2411» in an empty the change request: exit 0, the last line «opened L2480», L2480/ROWS.md two ids, its one opened line {gate, title}, the tool asked «open …» then «lane …»",
      o1_code == 0 and o1_out.splitlines()[-1] == "opened L2480" and open(os.path.join(o1, "L2480", "ROWS.md"), encoding="utf-8").read() == "2410\n2411\n"
      and len(o1_lines) == 1 and o1_lines[0]["stage"] == "opened" and o1_lines[0]["data"] == {"gate": "GATE3", "title": "t"}
      and asked() == [f"open {os.path.abspath(o1)} GATE3 t 2410, 2411", f"lane {os.path.abspath(os.path.join(o1, 'L2480'))}"], f"{o1_code} {o1_out!r} {o1_err!r} {o1_lines}")

o2 = cr_work("O2"); asked()
o2_code, _, o2_err = run_open(o2, "GATE3", "t", "2411", BOARDS_EXIT="4", BOARDS_ERR="a work item is assigned to Ahmad (ahmad@x): it is theirs; no lane opened")
check("O2 open when a row is another's (the tool ends 4): exit 4, its sentence on stderr, no lane folder made, no «lane» asked",
      o2_code == 4 and "a work item is assigned to Ahmad (ahmad@x)" in o2_err and lane_folders(o2) == [] and [a.split(" ", 1)[0] for a in asked()] == ["open"], f"{o2_code} {o2_err!r}")

o3 = cr_work("O3")
o3_runs = [run_open(o3, "GATE3", "t", "2410", BOARDS_EXIT="1"), run_open(o3, "GATE3", "t", "2410", BOARDS_EXIT="0"), run_open(o3, "GATE3", "t", "2410", BOARDS_EXIT="3")]
check("O3 open when the tool fails (1), answers no lane (0 and no «lane=»), or Azure refused the token (3): exit 1, 1, 3, «no lane opened» for the first two, no lane folder",
      [r[0] for r in o3_runs] == [1, 1, 3] and all("no lane opened" in r[2] for r in o3_runs[:2]) and lane_folders(o3) == [], f"{o3_runs}")

o4 = cr_work("O4"); os.makedirs(os.path.join(o4, "L2480")); open(os.path.join(o4, "L2480", "kept.txt"), "w", encoding="utf-8").write("kept")
o4_code, _, o4_err = run_open(o4, "GATE3", "t", "2410", BOARDS_OUT="lane=2480")
o4b = cr_work("O4b"); os.makedirs(os.path.join(o4b, "L2480", "inner"))
o4c = cr_work("O4c"); os.makedirs(os.path.join(o4c, "L2480"))
o4_more = [run_open(folder, "GATE3", "t", "2410", BOARDS_OUT="lane=2480") for folder in (o4b, o4c)]
check("O4 open when L2480 already exists — holding a file, only a folder, or nothing: exit 1, «L2480 already exists», nothing written into it",
      o4_code == 1 and "L2480 already exists" in o4_err and open(os.path.join(o4, "L2480", "kept.txt"), encoding="utf-8").read() == "kept" and not os.path.exists(os.path.join(o4, "L2480", "STATE.jsonl"))
      and all(r[0] == 1 and "L2480 already exists" in r[2] for r in o4_more) and sorted(os.listdir(os.path.join(o4b, "L2480"))) == ["inner"] and os.listdir(os.path.join(o4c, "L2480")) == [],
      f"{o4_code} {o4_err!r} {o4_more}")

# verify r4 of lane 977 (A5): each case in its own folder — the empty backfill on an L5 of its own, never the folder the bare opened ran in
o5 = [cr_lane("O5a", 7, n) for n in (5, 6, 7)] + [cr_lane("O5b", 7, 8), cr_lane("O5c", 7, 5)]
done(o5[3], "code", 0)
o5_runs = [tool(o5[0], "opened", "GATE3", "t", "1"), tool(o5[1], "opened", "GATE3", "t", "1", "--from", "the change request/L4"), tool(o5[2], "opened", "GATE3", "t", "1", "--from", "the change request/L7"),
           tool(o5[4], "opened", "GATE3", "t", "1", "--backfill"), tool(o5[3], "opened", "GATE3", "t", "1", "--backfill")]
check("O5 opened takes no new number: a bare opened on L5, a --from of another number on L6 and a --backfill on an empty folder exit 2 «open»; a carry keeping its number (L7) and a backfill over a stage line (L8) exit 0",
      [r[0] for r in o5_runs] == [2, 2, 0, 2, 0] and all("«open»" in r[2] for r in (o5_runs[0], o5_runs[1], o5_runs[3])), f"{o5_runs}")

# The coordinator's ruling under the lead's standing word (2026-12-02), shaped by W2: a number taken by hand before lane 977 landed — at most
# lane_state.LAST_HAND_NUMBER, its folder already holding the lane's SPEC.md or CLAIM.md, its STATE.jsonl empty — opens with a plain `opened`, so
# `lane` makes its item as any lane below 2000 (never a backfill's, which is an old lane's); its rows are claimed first, as `open` claims them
def run_opened(folder, *args, **more):
    ran = subprocess.run([sys.executable, "-I", os.path.join(kit, "lane_state.py"), folder, "opened", *args], capture_output=True, text=True, encoding="utf-8", env=with_boards(**more))
    return ran.returncode, ran.stdout.strip(), ran.stderr.strip()


o24 = {key: cr_lane("O24" + key, 162, n) for key, n in (("s", 963), ("c", 997), ("e", 964), ("h", 1016), ("held", 972), ("tok", 973), ("fail", 974), ("twice", 975), ("bf", 976))}
for key in ("s", "h", "held", "tok", "fail", "twice", "bf"): open(os.path.join(o24[key], "SPEC.md"), "w", encoding="utf-8").write("# the lane's spec\n")
open(os.path.join(o24["c"], "CLAIM.md"), "w", encoding="utf-8").write("claimed by W5\n")
asked()
o24_ran, o24_asked = {}, {}
for key, more in (("s", {}), ("c", {}), ("e", {}), ("h", {}), ("twice", {}), ("bf", {}), ("held", {"BOARDS_EXIT": "4", "BOARDS_ERR": "a work item is assigned to Ahmad (ahmad@x): it is theirs; no lane opened"}),
                  ("tok", {"BOARDS_EXIT": "3"}), ("fail", {"BOARDS_EXIT": "1"})):
    o24_ran[key] = run_opened(o24[key], "GATE252", "t", "2398" if key != "s" else "2398, 2399", *(["--backfill"] if key == "bf" else []), **more)
    o24_asked[key] = asked()
o24_again = run_opened(o24["twice"], "GATE252", "t", "2398"); o24_again_asked = asked()
untouched = lambda key: not os.path.exists(os.path.join(o24[key], "STATE.jsonl")) and not os.path.exists(os.path.join(o24[key], "ROWS.md"))
check("O24 a number taken by hand before 977 (≤ LAST_HAND_NUMBER, SPEC.md or CLAIM.md, no line): a plain opened claims its rows («claim …» first), then writes ROWS.md and one opened "
      "line with no backfill and asks «lane»; exit 0 — with SPEC.md (L963) and with CLAIM.md alone (L997)",
      [o24_ran[k][0] for k in ("s", "c")] == [0, 0]
      and [l["data"] for l in lines_of(o24["s"])] == [{"gate": "GATE252", "title": "t"}] and [l["stage"] for l in lines_of(o24["c"])] == ["opened"]
      and open(os.path.join(o24["s"], "ROWS.md"), encoding="utf-8").read() == "2398\n2399\n"
      and o24_asked["s"] == ["claim 2398, 2399", f"lane {os.path.abspath(o24['s'])}"] and o24_asked["c"] == ["claim 2398", f"lane {os.path.abspath(o24['c'])}"],
      f"{o24_ran['s']} {o24_ran['c']} {o24_asked['s']} {o24_asked['c']} {lines_of(o24['s'])}")
check("O25 the other side: an empty folder (L964), a number above LAST_HAND_NUMBER with a SPEC.md (L1016) and a --backfill of a pre-977 folder with no stage line (L976) "
      "exit 2 naming «open», write nothing and ask nothing; a second opened of an opened pre-977 lane exits 2 «already opened», asking nothing",
      [o24_ran[k][0] for k in ("e", "h", "bf")] == [2, 2, 2] and all("«open»" in o24_ran[k][2] for k in ("e", "h", "bf")) and all(untouched(k) for k in ("e", "h", "bf"))
      and all(o24_asked[k] == [] for k in ("e", "h", "bf")) and o24_ran["twice"][0] == 0 and o24_again[0] == 2 and "already opened" in o24_again[2] and o24_again_asked == []
      and len(lines_of(o24["twice"])) == 1, f"{[o24_ran[k] for k in ('e', 'h', 'bf')]} {o24_again} {o24_again_asked}")
check("O26 a claim refused writes nothing and asks no «lane»: a row another's (4) exits 4 with the tool's sentence, the token refused (3) exits 3, any other failure (1) "
      "exits 1 «its rows were not claimed»",
      [o24_ran[k][0] for k in ("held", "tok", "fail")] == [4, 3, 1] and "a work item is assigned to Ahmad (ahmad@x)" in o24_ran["held"][2]
      and "its rows were not claimed" in o24_ran["fail"][2] and all(untouched(k) for k in ("held", "tok", "fail"))
      and all(o24_asked[k] == ["claim 2398"] for k in ("held", "tok", "fail")), f"{[o24_ran[k] for k in ('held', 'tok', 'fail')]} {[o24_asked[k] for k in ('held', 'tok', 'fail')]}")

# Bug 2516 (the coordinator's ruling of 2026-12-02): with no stand-in, the kit runs the Boards of the tree it runs from — a gate's own when
# it runs in a gate — never the primary checkout's, which lacks a command the gate adds until the gate is merged: lane_state.boards_command and
# common.sh's boards_tool, each through a `dotnet` of this check's own that records what it was asked
def tree_path(path):
    """A path as Windows and Git Bash both spell it, compared: forward slashes, /f/… as f:/…, lower case, no trailing slash."""
    path = path.strip().replace("\\", "/")
    drive = re.match(r"^/([a-zA-Z])/", path)
    return ((drive.group(1) + ":/" + path[3:]) if drive else path).lower().rstrip("/")


o27_tool = tree_path(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(kit))), "tools", "Boards"))
no_stand_in = {k: v for k, v in os.environ.items() if k != "KIT_BOARDS"}
o27_py = subprocess.run([sys.executable, "-I", "-c", f"import sys, json; sys.dont_write_bytecode = True; sys.path.insert(0, {kit!r}); import lane_state; "
                         "print(json.dumps(lane_state.boards_command('C:/the-primary-checkout')))"], capture_output=True, text=True, encoding="utf-8", env=no_stand_in)
o27_command = json.loads(o27_py.stdout) if o27_py.returncode == 0 and o27_py.stdout.strip() else []
o27_bin, o27_asked = os.path.join(work, "O27-bin"), os.path.join(work, "O27-dotnet.txt")
os.makedirs(o27_bin, exist_ok=True)
with open(os.path.join(o27_bin, "dotnet"), "w", encoding="utf-8", newline="\n") as fake:
    fake.write('#!/bin/bash\nprintf \'%s\\n\' "$*" > "$O27_ASKED"\nexit 0\n')
# the stand-in's folder in the shell's own form (a «F:/…» entry would split PATH at its colon), and nothing run unless it is the `dotnet` found —
# so this case never reaches the real tool or Azure
o27_sh = subprocess.run(["bash", "-c", 'bin=$(cygpath -u "$2" 2>/dev/null || printf %s "$2"); export PATH="$bin:$PATH"; '
                         '[ "$(command -v dotnet)" = "$bin/dotnet" ] || { echo "the stand-in dotnet is not the one found: $(command -v dotnet)" >&2; exit 9; }; '
                         'source "$1"; boards_tool show 1', "_", os.path.join(kit, "common.sh").replace("\\", "/"), o27_bin.replace("\\", "/")],
                        capture_output=True, text=True, encoding="utf-8", env=dict(no_stand_in, O27_ASKED=o27_asked.replace("\\", "/")))
o27_sh_args = open(o27_asked, encoding="utf-8").read().split() if os.path.exists(o27_asked) else []
o27_sh_project = o27_sh_args[o27_sh_args.index("--project") + 1] if "--project" in o27_sh_args[:-1] else ""
check("O27 with no KIT_BOARDS the kit runs its own tree's tools/Boards: lane_state.boards_command names it whatever primary it is given, "
      "and common.sh's boards_tool runs `dotnet run --project` of it",
      o27_command[:3] == ["dotnet", "run", "--project"] and len(o27_command) > 3 and tree_path(o27_command[3]) == o27_tool
      and o27_sh_args[:2] == ["run", "--project"] and tree_path(o27_sh_project) == o27_tool,
      f"{o27_command} {o27_sh_args} want {o27_tool} — {o27_py.stderr[-200:]!r} {o27_sh.stderr[-200:]!r}")

doc = lambda *parts: open(os.path.join(os.path.dirname(os.path.dirname(kit)), *parts), encoding="utf-8").read()
# The commands live in the tool's README and the pipeline-manual skill; the rules files in docs/rules/ are generic and name none.
readme, skill = doc("tools", "pipeline", "README.md"), doc(".claude", "skills", "pipeline-manual", "SKILL.md")
check("O6 the kit's README and the skill name `open GATE<g>`, the README the several developers' section, and neither keeps the old first step",
      all("open GATE<g>" in text for text in (readme, skill))
      and "Several developers: teams and areas" in readme and "Include sub areas" in readme
      and not any("<work>/CR-<n>/L<n> opened GATE<g>" in text for text in (readme, skill)), "a document lacks its words")

o7 = cr_work("O7")
o7_code, o7_out, o7_err = run_open(o7, "GATE3", "t", "2410", BOARDS_OUT="lane=2480", BOARDS_ERR="a work item: its area «B» is owned by no team")
check("O7 open forwards what the tool wrote on stderr, the area warning, and ends 0 with «opened L2480» last",
      o7_code == 0 and "a work item: its area «B» is owned by no team" in o7_err and o7_out.splitlines()[-1] == "opened L2480", f"{o7_code} {o7_out!r} {o7_err!r}")

o8 = cr_work("O8")
o8_code, o8_out, o8_err = run_open(o8, "GATE3", "t", "2410", BOARDS_OUT="lane=2480", BOARDS_EXIT_LANE="3")
check("O8 open when the item's write fails after the number is made: exit 0, L2480 and its opened line kept, «L2480 is open, but its Azure sync failed», «opened L2480» last",
      o8_code == 0 and [line["stage"] for line in lines_of(os.path.join(o8, "L2480"))] == ["opened"] and "L2480 is open, but its Azure sync failed" in o8_err and o8_out.splitlines()[-1] == "opened L2480", f"{o8_code} {o8_out!r} {o8_err!r}")

# verify r0 of lane 977: the write fails inside a folder open made itself — no L2480 before the run — through a wrapper that refuses the one file
FAILING_WRITE = """import builtins, io, os, runpy, sys
blocked, real = os.environ["OPEN_FAILS_AT"], io.open
def refusing(path, *args, **kwargs):
    if isinstance(path, (str, os.PathLike)) and os.path.basename(os.fspath(path)) == blocked: raise PermissionError(13, "refused by the check", os.fspath(path))
    return real(path, *args, **kwargs)
io.open = builtins.open = refusing
sys.argv = sys.argv[1:]
runpy.run_path(sys.argv[0], run_name="__main__")
"""
o10 = []
for blocked in ("ROWS.md", "STATE.jsonl"):
    folder = cr_work("O10-" + blocked); asked()
    absent = not os.path.lexists(os.path.join(folder, "L2480"))
    ran = subprocess.run([sys.executable, "-I", "-c", FAILING_WRITE, os.path.join(kit, "lane_state.py"), folder, "open", "GATE3", "t", "2410"], capture_output=True, text=True, encoding="utf-8",
                         env=with_boards(BOARDS_OUT="lane=2480", OPEN_FAILS_AT=blocked))
    o10.append((absent, ran.returncode, f"item 2480 is made: local opening is incomplete at {os.path.join(folder, 'L2480')}" in ran.stderr, os.path.isdir(os.path.join(folder, "L2480")),
                [a.split(" ", 1)[0] for a in asked()], "opened L2480" in ran.stdout))
check("O10 open when a file cannot be written in the folder it has just made (ROWS.md, then STATE.jsonl refused): exit 1, «item 2480 is made: local opening is incomplete at …», the folder left, no «lane» asked, no «opened L2480»",
      o10 == [(True, 1, True, True, ["open"], False)] * 2, f"{o10}")

o11 = [cr_lane("O11a", 7, 5), cr_lane("O11b", 7, 6)]
open(os.path.join(o11[0], "STATE.jsonl"), "w", encoding="utf-8", newline="\n").write("{}\n")
open(os.path.join(o11[1], "STATE.jsonl"), "w", encoding="utf-8", newline="\n").write(json.dumps({"at": "2026-12-01T00:00:00Z", "stage": "specced", "round": 0, "data": {"spec": "SPEC.md"}}) + "\n")
o11_runs = [tool(folder, "opened", "GATE3", "t", "1", "--backfill") for folder in o11]
check("O11 opened --backfill over a folder holding no line of the run's stages — only {} or only an event line — exits 2 «open», nothing written",
      [r[0] for r in o11_runs] == [2, 2] and all("«open»" in r[2] for r in o11_runs) and [len(lines_of(folder)) for folder in o11] == [1, 1], f"{o11_runs}")

o12 = cr_work("O12"); asked()
o12_code, o12_out, o12_err = run_open(o12, "GATE3", "t", "2410\t2411\n2412", BOARDS_OUT="lane=2480")
check("O12 open with rows split by a tab and a line end gives the tool the rows as it read them, «2410, 2411, 2412», and ROWS.md the three",
      o12_code == 0 and asked() == [f"open {os.path.abspath(o12)} GATE3 t 2410, 2411, 2412", f"lane {os.path.abspath(os.path.join(o12, 'L2480'))}"]
      and open(os.path.join(o12, "L2480", "ROWS.md"), encoding="utf-8").read() == "2410\n2411\n2412\n", f"{o12_code} {o12_out!r} {o12_err!r}")

table = lambda line: len(re.split(r"(?<!\\)\|", line.strip())) - 2
readme_rows = readme.splitlines()
o13_row = next((line for line in readme_rows if line.startswith("| `lane_state.py` |")), "")
o13_start = readme_rows.index(o13_row) if o13_row else 0
while o13_start > 0 and readme_rows[o13_start - 1].startswith("|"): o13_start -= 1
o13_head = readme_rows[o13_start]   # the first line of the table the row is in: its header
check("O13 the README's lane_state.py row has as many cells as its table's header — no unescaped | inside a cell",
      bool(o13_row) and table(o13_row) == table(o13_head), f"{table(o13_row)} cells against {table(o13_head)}")

# verify r1 of lane 977: the tool runs past BOARDS_SECONDS after writing an area warning — subprocess.run's own TimeoutExpired, carrying what the tool
# wrote (bytes, as a POSIX run gives it), raised for the open call alone; every other call (common.sh's probe) runs as it is
TIMED_OUT = """import subprocess, sys
sys.dont_write_bytecode = True; sys.path.insert(0, sys.argv[1]); import lane_state
real = subprocess.run
def timing_out(command, *args, **kwargs):
    if "open" in command: raise subprocess.TimeoutExpired(command, lane_state.BOARDS_SECONDS, output=b"", stderr="a work item: its area «B» is owned by no team\\n".encode("utf-8"))
    return real(command, *args, **kwargs)
subprocess.run = timing_out
lane_state.open_lane(sys.argv[2], "GATE3", "t", "2410")
"""
o14 = cr_work("O14")
o14_ran = subprocess.run([sys.executable, "-I", "-c", TIMED_OUT, kit, o14], capture_output=True, text=True, encoding="utf-8", env=boards_env())
check("O14 open when the tool runs past its time after writing an area warning: exit 1, the warning forwarded, «no lane opened», no lane folder",
      o14_ran.returncode == 1 and "a work item: its area «B» is owned by no team" in o14_ran.stderr and "no lane opened" in o14_ran.stderr and lane_folders(o14) == [],
      f"{o14_ran.returncode} {o14_ran.stderr!r}")

o15 = cr_lane("O15", 7, 8); done(o15, "code", 0)
o15_before = state(o15)
o15_runs = [tool(o15, "opened", "GATE3", "t", "1", "--from", origin, "--backfill") for origin in ("the change request/L8", "the change request/L4")]
check("O15 opened takes --from or --backfill, never both — the same number or another: exit 2, nothing written",
      [r[0] for r in o15_runs] == [2, 2] and all("not both" in r[2] for r in o15_runs) and state(o15) == o15_before, f"{o15_runs}")

# verify r2 of lane 977: ROWS.md's text is taken by the write and lost when the file is closed (a full disk flushing its buffer) — the close's error must
# reach open's handler, never vanish in a finalizer that CPython lets fail in silence
FAILING_CLOSE = """import builtins, io, os, runpy, sys
blocked, real = os.environ["OPEN_FAILS_AT"], io.open
class FailingClose:
    def __init__(self, inner, path): self.inner, self.path, self.closed = inner, path, False
    def write(self, text): return self.inner.write(text)
    def close(self):
        if self.closed: return
        self.closed = True; self.inner.close(); raise OSError(28, "no space left when the buffer was flushed", self.path)
    def __enter__(self): return self
    def __exit__(self, *failure): self.close()
    def __del__(self): self.close()
def refusing(path, *args, **kwargs):
    opened = real(path, *args, **kwargs)
    return FailingClose(opened, os.fspath(path)) if isinstance(path, (str, os.PathLike)) and os.path.basename(os.fspath(path)) == blocked else opened
io.open = builtins.open = refusing
sys.argv = sys.argv[1:]
runpy.run_path(sys.argv[0], run_name="__main__")
"""
o16 = cr_work("O16"); asked()
o16_ran = subprocess.run([sys.executable, "-I", "-c", FAILING_CLOSE, os.path.join(kit, "lane_state.py"), o16, "open", "GATE3", "t", "2410"], capture_output=True, text=True, encoding="utf-8",
                         env=with_boards(BOARDS_OUT="lane=2480", OPEN_FAILS_AT="ROWS.md"))
check("O16 open when ROWS.md's close fails (its buffer not flushed): exit 1, «item 2480 is made: local opening is incomplete at …», no «lane» asked, no «opened L2480»",
      o16_ran.returncode == 1 and f"item 2480 is made: local opening is incomplete at {os.path.join(o16, 'L2480')}" in o16_ran.stderr
      and [a.split(" ", 1)[0] for a in asked()] == ["open"] and "opened L2480" not in o16_ran.stdout, f"{o16_ran.returncode} {o16_ran.stdout!r} {o16_ran.stderr!r}")

# verify r2 of lane 977: the words agree with the opening — a lane's rows are claimed by «open» (activate is a row set Active by hand), and a failed sync
# after an opening is said, never promised to the outbox (A9)
o17_activate = next((line for line in readme.splitlines() if line.startswith("| `activate` |")), "")
o17_doc = re.search(r'def open_lane\(.*?"""(.*?)"""', open(os.path.join(kit, "lane_state.py"), encoding="utf-8").read(), re.S)
check("O17 the README's activate row names «open» as what claims a lane's rows, and open_lane's docstring promises no flush after a failed sync",
      bool(o17_activate) and "the lane starts" not in o17_activate and "`open`" in o17_activate and bool(o17_doc) and "flush" not in o17_doc.group(1),
      f"{o17_activate!r} {o17_doc.group(1) if o17_doc else None!r}")


def open_raw(folder_name, *args, **more):
    """`open` as run_open runs it, its stdout and stderr kept as they came — nothing stripped; (code, stdout, stderr)."""
    ran = subprocess.run([sys.executable, "-I", os.path.join(kit, "lane_state.py"), folder_name, "open", *args], capture_output=True, text=True, encoding="utf-8", env=with_boards(**more))
    return ran.returncode, ran.stdout, ran.stderr


# verify r3 of lane 977: the lane is the tool's last stdout line itself (A2) — a marker followed by a blank line, by another line, or holding a space is none
o18 = [cr_work(f"O18{case}") for case in "abc"]; asked()
o18_runs = [open_raw(folder, "GATE3", "t", "2410", BOARDS_OUT=answer) for folder, answer in zip(o18, ("lane=2480\n", "lane=2480\nthen another line", "lane=2480 "))]
check("O18 open when «lane=2480» is not the tool's last stdout line as it is — a blank line after it, another line after it, a space in it: exit 1, «no lane opened», no lane folder, no «lane» asked",
      [r[0] for r in o18_runs] == [1, 1, 1] and all("no lane opened" in r[2] for r in o18_runs) and all(lane_folders(folder) == [] for folder in o18)
      and [a.split(" ", 1)[0] for a in asked()] == ["open"] * 3, f"{o18_runs}")

# verify r3 of lane 977: everything the tool wrote on stderr is forwarded as it came (A2) — its spaces and blank lines kept, a stderr of spaces alone too
o19 = [cr_work(f"O19{case}") for case in "ab"]; asked()
o19_runs = [open_raw(folder, "GATE3", "t", "2410", BOARDS_OUT="lane=2480", BOARDS_ERR=said, BOARDS_EXIT_LANE="0")
            for folder, said in zip(o19, ("  a work item: its area «B» is owned by no team  \n", "   "))]
check("O19 open forwards the tool's stderr byte for byte on exit 0 — trailing spaces and a blank line kept, a stderr of spaces alone not dropped",
      [r[0] for r in o19_runs] == [0, 0] and o19_runs[0][2].startswith("  a work item: its area «B» is owned by no team  \n\n")
      and o19_runs[1][2].startswith("   \n") and all(r[1].splitlines()[-1] == "opened L2480" for r in o19_runs), f"{o19_runs}")

# verify r3 of lane 977: the number boundary is named once, in the tool (KitTree.FirstItemNumber, A6) — `opened --backfill` asks the tool, which refuses
# a number at or above it, and lane_state.py names no boundary of its own
o20 = cr_lane("O20", 7, 2500); done(o20, "code", 0); asked()
o20_before = state(o20)
o20_ran = subprocess.run([sys.executable, "-I", os.path.join(kit, "lane_state.py"), o20, "opened", "GATE3", "t", "1", "--backfill"], capture_output=True, text=True, encoding="utf-8",
                         env=dict(boards_env(failing=True), BOARDS_ERR="L2500: a backfill takes a number below 2000 — a lane numbered by its item is opened with «open»"))
o20_source = open(os.path.join(kit, "lane_state.py"), encoding="utf-8").read()
check("O20 opened --backfill on L2500 is the tool's to refuse: the tool asked «lane», its sentence forwarded, exit 1, the line taken back; lane_state.py names no lane-number boundary",
      o20_ran.returncode == 1 and asked() == [f"lane {os.path.abspath(o20)}"] and "L2500: a backfill takes a number below 2000" in o20_ran.stderr and state(o20) == o20_before
      and "FIRST_ITEM_NUMBER" not in o20_source and not re.search(r"\b2000\b", o20_source), f"{o20_ran.returncode} {o20_ran.stderr!r}")

# verify r3 of lane 977: the README says who writes a lane first (the opening) and that `open` sends no queue — it is never queued, and the `lane` write after it does
o21_lane = next((line for line in readme.splitlines() if line.startswith("| `lane` |")), "")
o21_flush = next((line for line in readme.splitlines() if line.startswith("| `flush` |")), "")
check("O21 the README's lane row names `lane_state.py <CR work folder> open` as its first caller, and its flush row names `open` as a command that does not send the queue",
      "`lane_state.py <CR work folder> open` (first" in o21_lane and "make_lane_flow.py` (first)" not in o21_lane and "every command but `open`" in o21_flush,
      f"{o21_lane[:200]!r} {o21_flush[:200]!r}")

# verify r4 of lane 977 (A2): the tool runs past its time — what it wrote on stderr is forwarded as it came, its trailing spaces and blank lines kept,
# a stderr of spaces alone not dropped — as O19 proves for an answer in time
TIMED_OUT_RAW = TIMED_OUT.replace('"a work item: its area «B» is owned by no team\\n"', 'sys.argv[3]')
o22 = [cr_work(f"O22{case}") for case in "ab"]
o22_runs = [subprocess.run([sys.executable, "-I", "-c", TIMED_OUT_RAW, kit, folder, said], capture_output=True, text=True, encoding="utf-8", env=boards_env())
            for folder, said in zip(o22, ("  a work item: its area «B» is owned by no team  \n\n", "   "))]
check("O22 open when the tool runs past its time: its stderr forwarded byte for byte — trailing spaces and a blank line kept, a stderr of spaces alone not dropped — then «no lane opened», exit 1",
      TIMED_OUT_RAW != TIMED_OUT and [r.returncode for r in o22_runs] == [1, 1] and o22_runs[0].stderr.startswith("  a work item: its area «B» is owned by no team  \n\n")
      and o22_runs[1].stderr.startswith("   \n") and all("no lane opened" in r.stderr for r in o22_runs) and all(lane_folders(folder) == [] for folder in o22),
      f"{[(r.returncode, r.stderr) for r in o22_runs]}")

# verify r4 of lane 977 (A10): a value ending in a line feed is no gate or origin — refused before the tool is asked, nothing made; `carried` takes its
# value stripped, so a line feed never reaches the line it writes
o23 = cr_work("O23"); asked()
o23_open = [run_open(o23, "GATE3", "t", "2410", "--from", "the change request/L5\n"), run_open(o23, "GATE3\n", "t", "2410")]
o23_asked = asked()   # read before `carried`, which asks the tool for its own sync
o23_carry = cr_lane("O23c", 7, 4); seeded(o23_carry); seeded(cr_lane("O23c", 7, 5))
o23_carried = tool(o23_carry, "carried", "L5\n")
o23_last = lines_of(o23_carry)[-1]
check("O23 open --from «the change request/L5\\n» and open «GATE3\\n» exit 2 with the tool never asked; carried «L5\\n» writes the carry «L5», no line feed in it",
      [r[0] for r in o23_open] == [2, 2] and o23_asked == [] and lane_folders(o23) == [] and o23_carried[0] == 0
      and o23_last.get("stage") == "carried" and o23_last.get("data", {}).get("carry") == "L5",
      f"{o23_open} {o23_asked} {o23_carried} {o23_last}")

e9 = cr_lane("E9", 7, 5); done(e9, "private-git", 0); done(e9, "code", 0)
e9_stage_bytes = state(e9)
e9_first = tool(e9, "opened", "GATE3", "t", "2407", "--backfill")
e9_lines = lines_of(e9)
e9_second = tool(e9, "opened", "GATE3", "t", "2407", "--backfill")
e9b = cr_lane("E9b", 7, 5); done(e9b, "code", 0); e9b_third = tool(e9b, "opened", "GATE3", "t", "2407", "--from", "the change request/L5")
check("E9 opened --backfill over stage lines appends one opened line with backfill true after them, changing none; again, or without --backfill over a folder with a line, it exits 2 «already opened»",
      e9_first[0] == 0 and state(e9).startswith(e9_stage_bytes) and len(e9_lines) == 3 and e9_lines[-1]["stage"] == "opened" and e9_lines[-1]["data"].get("backfill") is True
      and e9_second[0] == 2 and "already opened" in e9_second[2] and e9b_third[0] == 2 and "already opened" in e9b_third[2], f"{e9_first} {e9_second} {e9b_third}")

e10 = cr_lane("E10", 7, 5); seeded(e10); put(e10, "stop-r0.md", "a\n"); put(e10, "stop-r0-1.md", "b\n")
tool(e10, "stopped", "code", "0", "stop-r0.md"); tool(e10, "stopped", "code", "0", "stop-r0.md")
one_stop = [l["data"]["why"] for l in event_of(e10, "stopped")]   # verify r4 of lane 955 (item 8): counted right after the duplicate pair
tool(e10, "started", "code", "0"); tool(e10, "started", "code", "0")
one_start = len(event_of(e10, "started"))
tool(e10, "stopped", "code", "0", "stop-r0-1.md"); tool(e10, "started", "code", "0")
check("E10 a stopped sent twice writes one line (stop-r0.md) and a started sent twice in a row one line; after a different stop (stop-r0-1.md) the stops are those two files, in order, and the same start is a new line",
      one_stop == ["stop-r0.md"] and one_start == 1 and [l["data"]["why"] for l in event_of(e10, "stopped")] == ["stop-r0.md", "stop-r0-1.md"] and len(event_of(e10, "started")) == 2,
      f"{one_stop} {one_start} {[(l['stage'], l['data']) for l in lines_of(e10)]}")

e11 = cr_lane("E11", 7, 7)
seeded(e11)
e11_early = tool(e11, "carried", "L9")
e11_dest = os.path.join(work, "E11", "the change request", "L9"); os.makedirs(os.path.join(e11_dest, "logs"))
seeded(e11_dest, "the change request/L7")
e11_ok = tool(e11, "carried", "L9"); e11_again = tool(e11, "carried", "L9")
check("E11 carried L9 before L9 holds its opened line exits 2 «open L9 first»; after it, one carried line, and a second send writes no second",
      e11_early[0] == 2 and "open L9 first" in e11_early[2] and e11_ok[0] == 0 and e11_again[0] == 0 and len(event_of(e11, "carried")) == 1
      and event_of(e11_dest, "opened")[0]["data"]["from"] == "the change request/L7", f"{e11_early} {e11_ok}")

e13 = cr_lane("E13", 7, 5); seeded(e13); asked()
open(os.path.join(e13, "SPEC.md"), "w", encoding="utf-8", newline="\n").write("# Lane 5 — t\n")
e13_ok = tool(e13, "specced", "SPEC.md"); e13_asked = asked()
e13_before = state(e13)
e13_bad = [tool(e13, "specced", name)[0] for name in ("NOSUCH.md", "../SPEC.md", "")]
check("E13 specced SPEC.md (the CLI form make_lane_flow.py's event has too) writes {spec: SPEC.md} and asks the tool «lane» once; a missing file, a path or nothing exits 2 and writes nothing",
      e13_ok[0] == 0 and [l["data"] for l in event_of(e13, "specced")] == [{"spec": "SPEC.md"}] and len(e13_asked) == 1 and e13_asked[0].startswith("lane ")
      and e13_bad == [2, 2, 2] and state(e13) == e13_before, f"{e13_ok} {e13_asked} {e13_bad}")

# verify r1 of lane 955: opened --backfill over a whole stage line written without its LF keeps that line and puts its own on a line of its own
e14 = cr_lane("E14", 7, 5)
e14_original = b'{"at": "2026-11-30T09:00:00Z", "stage": "code", "round": 0, "data": null}'
open(os.path.join(e14, "STATE.jsonl"), "wb").write(e14_original)
e14_code = tool(e14, "opened", "GATE3", "t", "2407", "--backfill")[0]
e14_rows = (state(e14) or b"").decode("utf-8").split("\n")
try:
    e14_lines = [json.loads(row) for row in e14_rows if row]
except ValueError:
    e14_lines = []
check("E14 opened --backfill over a STATE.jsonl whose last stage line has no LF: exit 0, the original bytes plus LF a prefix of the file, and both lines parse — the code line, then the opened line",
      e14_code == 0 and (state(e14) or b"").startswith(e14_original + b"\n") and [l.get("stage") for l in e14_lines] == ["code", "opened"], f"{e14_code} {e14_rows}")

# verify r1 of lane 955: a merge sent twice with the same inputs — done, and resolved by hand — writes one line, not two, so the lane's item
# gets one merge note. Verify r4 of lane 955 (item 10): any other stage's done replayed — its logs not written again — writes one line too;
# a second writer of the same check (Sol's verify line, then the Sonnet verifier's: lane-run-verify's W4p) writes its own log first, after the
# first line, and keeps its own line
e15 = cr_lane("E15", 7, 5); done(e15, "private-git", 0); done(e15, "code", 0)
put(e15, "verify-port-r0.log", CLEAN)
e15_codes = [done(e15, "merge-in-gate", 0, log=PORT)[0], done(e15, "merge-in-gate", 0, log=PORT)[0]]
e15r = cr_lane("E15r", 7, 5); done(e15r, "private-git", 0); done(e15r, "code", 0)
put(e15r, "merge-in-gate-r0.md", PORT); put(e15r, "by-hand.md", NOTE)
e15_codes += [tool(e15r, "resolved", "0", "by-hand.md")[0], tool(e15r, "resolved", "0", "by-hand.md")[0]]
e15v = cr_lane("E15v", 7, 5); done(e15v, "private-git", 0); done(e15v, "code", 0)
e15_codes += [done(e15v, "verify", 0, {"verdict": "matches"})[0]]
e15_replay = tool(e15v, "done", "verify", "0", json.dumps({"verdict": "matches"}))   # the same command again: no log written
e15_codes.append(e15_replay[0]); e15_after_replay = len(event_of(e15v, "verify"))
put(e15v, "verify-r0.md", "the second writer's text\n")   # a second writer's own log, written after the first line
e15_line_time = os.stat(os.path.join(e15v, "STATE.jsonl")).st_mtime_ns
os.utime(os.path.join(e15v, "logs", "verify-r0.md"), ns=(e15_line_time + 1_000_000_000, e15_line_time + 1_000_000_000))
e15_codes.append(tool(e15v, "done", "verify", "0", json.dumps({"verdict": "matches"}))[0])
check("E15 done merge-in-gate 0 sent twice in a row, and resolved 0 sent twice, each exit 0 and write one merge-in-gate line; done verify 0 replayed with its log not written again exits 0, prints «already written» and writes one verify line; a second writer's done verify 0, its log written after the first line, keeps its own (two)",
      e15_codes == [0] * 7 and len(event_of(e15, "merge-in-gate")) == 1 and len(event_of(e15r, "merge-in-gate")) == 1 and e15_after_replay == 1
      and "state: verify r0 done (already written)" in e15_replay[1] and len(event_of(e15v, "verify")) == 2,
      f"{e15_codes} {e15_after_replay} {e15_replay} {[l['stage'] for l in lines_of(e15)]} {[l['stage'] for l in lines_of(e15r)]} {[l['stage'] for l in lines_of(e15v)]}")

# verify r2 of lane 955 (A31 item 18): the same merge evidence replayed after another event — the report here — appends no second merge line,
# so the lane's item gets no second merge note; a sync between them voids the merge, and the merge written after it is a new line
e16 = cr_lane("E16", 7, 5); done(e16, "private-git", 0); done(e16, "code", 0)
put(e16, "verify-port-r0.log", CLEAN); put(e16, "report-r0.md", "the report\n")
e16_codes = [done(e16, "merge-in-gate", 0, log=PORT)[0], tool(e16, "reported", "report-r0.md")[0], done(e16, "merge-in-gate", 0, log=PORT)[0]]
e16_after_report = [l["stage"] for l in lines_of(e16)]
e16_codes += [tool(e16, "synced", "sync-1")[0], done(e16, "merge-in-gate", 0, log=PORT)[0]]
check("E16 done merge-in-gate 0 replayed with the same data after a reported line writes no second merge-in-gate line; after a synced line the same merge is a new line",
      e16_codes == [0] * 5 and e16_after_report == ["private-git", "code", "merge-in-gate", "reported"] and [l["stage"] for l in lines_of(e16)][-2:] == ["synced", "merge-in-gate"]
      and len(event_of(e16, "merge-in-gate")) == 2, f"{e16_codes} {e16_after_report} {[l['stage'] for l in lines_of(e16)]}")

# ---- a work item and 2569 (lane 2570): keys verify <round> --counts and read --brief --counts print the verdict's severities as three
# counts, so the line a job relays grows only by its counts' digits; without the flag both print what they printed before
SEVERITY_ORDER = ("blocking", "minor", "note")


def mixed(count):
    """count discrepancies whose severities turn blocking, minor, note."""
    return [{"claim": "c", "found": "f", "severity": SEVERITY_ORDER[i % 3]} for i in range(count)]


def severity_counts(items):
    return {key: sum(1 for d in items if d["severity"] == key) for key in SEVERITY_ORDER}


def compact(value):
    return json.dumps(value, ensure_ascii=False, separators=(",", ":")).encode("utf-8")


k12_files = {n: {"lane": 7, "claimsChecked": 50, "verdict": "does-not-match" if n else "matches", "missingFromReport": ["a", "b"], "discrepancies": mixed(n)}
             for n in (0, 1, 38, 100000)}
k12_folders = {n: verify_json(f"K12n{n}", data, 0) for n, data in k12_files.items()}
k12_counts = {n: printed(folder, "keys", "verify", "0", "--counts") for n, folder in k12_folders.items()}
k12_expected = {n: b"verify-keys=" + compact({"lane": 7, "claimsChecked": 50, "verdict": data["verdict"], "severities": severity_counts(data["discrepancies"]), "missingFromReport": 2}) + LS
                for n, data in k12_files.items()}
k12_refused = [printed(verify_json(f"K12bad{index}", {**k12_files[1], **change}, 0), "keys", "verify", "0", "--counts")
               for index, change in enumerate(({"discrepancies": [{"severity": "major"}]}, {"discrepancies": "x"}, {"discrepancies": [None]}, {"missingFromReport": "abc"}))]
k12_none = printed(lane("K12none"), "keys", "verify", "0", "--counts")
k12_list38 = printed(k12_folders[38], "keys", "verify", "0")
k12_list_big = printed(k12_folders[100000], "keys", "verify", "0")
k12_list38_expected = b"verify-keys=" + compact({"lane": 7, "claimsChecked": 50, "verdict": "does-not-match", "discrepancies": [{"severity": d["severity"]} for d in k12_files[38]["discrepancies"]], "missingFromReport": 2}) + LS
check("K12 keys verify 0 --counts on verdict files of 0, 1, 38 and 100,000 discrepancies prints the file's own counts in «severities» on one line of at most 300 bytes; "
      "a severity «major», discrepancies that are no list or hold null, and a missingFromReport of «abc» print verify-keys={}; no file prints verify-keys=none; "
      "without the flag the 38-item file prints today's list line and the 100,000-item one «over <n> bytes»",
      all(k12_counts[n] == (0, k12_expected[n]) and len(k12_counts[n][1]) <= 300 for n in k12_files)
      and k12_counts[0][1] == b'verify-keys={"lane":7,"claimsChecked":50,"verdict":"matches","severities":{"blocking":0,"minor":0,"note":0},"missingFromReport":2}' + LS
      and all(result == (0, b"verify-keys={}" + LS) for result in k12_refused) and k12_none == (0, b"verify-keys=none" + LS)
      and k12_list38 == (0, k12_list38_expected) and k12_list_big[0] == 0 and re.fullmatch(rb"verify-keys=over \d+ bytes\r?\n", k12_list_big[1]) is not None,
      f"{ {n: k12_counts[n][1][:160] for n in k12_files} } {k12_refused} {k12_none} {k12_list38[1][:80]!r} {k12_list_big[1][:60]!r}")

k13_verify = {"lane": 7, "claimsChecked": 38, "verdict": "does-not-match", "missingFromReport": [], "discrepancies": mixed(38)}
k13, _ = wide("K13", [], k13_verify)
k13_counts_code, k13_counts_raw = printed(k13, "read", "--brief", "--counts")
k13_list_code, k13_list_raw = printed(k13, "read", "--brief")
k13_full = read(k13)
k13_list_expected = json.loads(json.dumps(k13_full))
k13_list_expected["last"]["verify"]["data"] = {"verdict": "does-not-match", "discrepancies": [{"severity": d["severity"]} for d in k13_verify["discrepancies"]]}
k13_list_expected["last"]["refute"]["data"] = {"standing": True, "items": []}
try: k13_counts_brief = json.loads(k13_counts_raw.decode("utf-8"))
except ValueError: k13_counts_brief = {}
k13_counts_expected = json.loads(json.dumps(k13_list_expected))
k13_counts_expected["last"]["verify"]["data"] = {"verdict": "does-not-match", "severities": {"blocking": 13, "minor": 13, "note": 12}}
check("K13 a lane at fix r1 whose verify r0 holds 38 discrepancies: read --brief --counts gives the verify's data as {verdict, severities} with no discrepancies, at most 900 bytes; "
      "read --brief prints the list form byte for byte as before",
      k13_full.get("next") == "fix" and k13_full.get("round") == 1 and k13_counts_code == 0 and len(k13_counts_raw) <= 900 and k13_counts_brief == k13_counts_expected
      and "discrepancies" not in k13_counts_brief["last"]["verify"]["data"]
      and k13_list_code == 0 and k13_list_raw == as_printed(json.dumps(k13_list_expected, ensure_ascii=False)),
      f"{k13_full.get('next')} {k13_counts_code} {len(k13_counts_raw)} {k13_counts_raw[:300]!r} {k13_list_code} {k13_list_raw[:200]!r}")

# lanes 955 and 958 met in GATE252 (2026-12-01): a line is written with ensure_ascii=False, so a title holding U+2028 is written raw;
# raw_lines — 955's reader of the event lines — must end a line at a line feed only, as lines() does since 958's fix r3.
# Since lane 977 a new number by hand is refused, so the opened line is a backfill's over a folder that already holds a stage line, as E14
e17 = cr_lane("E17", 7, 17)
open(os.path.join(e17, "STATE.jsonl"), "wb").write(b'{"at": "2026-11-30T09:00:00Z", "stage": "code", "round": 0, "data": null}\n')
e17_code = tool(e17, "opened", "GATE3", "a b", "2407", "--backfill")[0]
e17_read = via_module(e17, "sys.exit(0 if [(l.get('stage'), (l.get('data') or {}).get('title')) for l in lane_state.raw_lines(sys.argv[1])] == [('code', None), ('opened', 'a\\u2028b')] else 1)")
check("E17 opened with a title holding U+2028: raw_lines returns its one opened line with the title whole",
      e17_code == 0 and e17_read == 0, f"{e17_code} {e17_read}")

# ---- O28-O32: a sprint lane's open, in a scratch repository with the kit copied in — its own primary
# checkout, so home_checkout reads its branch: on a task branch the checkout itself, on main the primary (itself) on main
SR = os.path.join(work, "O-sprint", "repo"); SK = os.path.join(SR, "tools", "pipeline")
os.makedirs(SK); [shutil.copy(os.path.join(kit, f), SK) for f in ("lane_state.py", "common.sh")]
subprocess.run(["git", "init", "-q", "-b", "main", SR], check=True, capture_output=True)
SPRINT = os.path.join(work, "O-sprint", "work", "sprint-01"); os.makedirs(SPRINT); os.makedirs(os.path.join(work, "O-sprint", "lanes"))


def on_branch(name):
    subprocess.run(["git", "-C", SR, "symbolic-ref", "HEAD", f"refs/heads/{name}"], check=True, capture_output=True)


def sprint_open(*args):
    """`open` in the sprint folder, run by the scratch kit from the scratch checkout: (code, stdout, stderr)."""
    env = with_boards(KIT_LANES=os.path.join(work, "O-sprint", "lanes"))
    ran = subprocess.run([sys.executable, "-I", os.path.join(SK, "lane_state.py"), SPRINT, "open", *args], cwd=SR, capture_output=True, text=True, encoding="utf-8", env=env)
    return ran.returncode, ran.stdout.strip(), ran.stderr.strip()


def ran_in(keep=False):
    """The folders the stand-in ran in since the last call, each in one form; the record is emptied unless kept (asked() reads it next)."""
    lines = open(CALLS, encoding="utf-8").read().split("\n") if os.path.exists(CALLS) else []
    lines = [line for line in lines if line]
    if os.path.exists(CALLS) and not keep: os.remove(CALLS)
    # Git Bash records a POSIX path, which cygpath turns into Windows'; on Linux there is no cygpath and the path is already the one to compare
    native = lambda path: subprocess.run(["cygpath", "-w", path], capture_output=True, text=True).stdout.strip() if shutil.which("cygpath") else ""
    return [os.path.normcase(os.path.abspath(native(line.split("\t", 1)[0]) or line.split("\t", 1)[0])) for line in lines]


same = lambda a, b: os.path.normcase(os.path.abspath(a)) == os.path.normcase(os.path.abspath(b))
on_branch("feature/4242-a-b"); asked()
o28_code, o28_out, o28_err = sprint_open("GATE1", "t", "4242, 4243")
o28_lines = lines_of(os.path.join(SPRINT, "L4242"))
o28_in = ran_in(keep=True)
o28_calls = asked()
check("O28 open GATE1 «t» «4242, 4243» in sprint-01: exit 0, «opened L4242», one «opened» line, a work item and 4243 claimed, no «open» asked of the tool, then «lane»",
      o28_code == 0 and o28_out.splitlines()[-1] == "opened L4242" and len(o28_lines) == 1 and o28_lines[0].get("stage") == "opened"
      and [a.split(" ", 1)[0] for a in o28_calls] == ["claim", "lane"] and re.findall(r"[0-9]+", o28_calls[0]) == ["4242", "4243"],
      f"{o28_code} {o28_out!r} {o28_err!r} {o28_calls!r}")
check("O30 the opened line of a sprint lane names the branch of the checkout it was opened from, feature/4242-a-b, and the tool ran in that checkout",
      ((o28_lines[0].get("data") or {}).get("branch") == "feature/4242-a-b" if o28_lines else False) and len(o28_in) == 2 and all(same(f, SR) for f in o28_in),
      f"{o28_lines} {o28_in}")
o30b_code, _, o30b_err = sprint_open("GATE1", "t", "4243")
check("O30 on feature/4242-a-b a first row of another task, 4243: exit 2, nothing claimed, no folder L4243",
      o30b_code == 2 and asked() == [] and not os.path.exists(os.path.join(SPRINT, "L4243")), f"{o30b_code} {o30b_err!r}")
o30c_code, _, o30c_err = sprint_open("GATE1", "t", "4242, 4299")
check("O30 a second open of L4242 with a new row: exit 1, «already exists», nothing claimed — 4299 not asked",
      o30c_code == 1 and "already exists" in o30c_err and asked() == [], f"{o30c_code} {o30c_err!r}")
o29_code, _, o29_err = sprint_open("GATE1", "t", "x1")
check("O29 a first row that is no number: exit 2, nothing asked of the tool, no folder", o29_code == 2 and asked() == [] and not os.path.exists(os.path.join(SPRINT, "Lx1")), f"{o29_code} {o29_err!r}")
o29z_code, _, o29z_err = sprint_open("GATE1", "t", "04242")
check("O29 a first row with a leading zero: exit 2, nothing asked of the tool, no folder L04242", o29z_code == 2 and asked() == [] and not os.path.exists(os.path.join(SPRINT, "L04242")), f"{o29z_code} {o29z_err!r}")
on_branch("main")
o31_code, _, o31_err = sprint_open("GATE1", "t", "4250")
check("O31 open in a sprint folder from a checkout on main: exit 2, nothing claimed, no folder",
      o31_code == 2 and asked() == [] and not os.path.exists(os.path.join(SPRINT, "L4250")), f"{o31_code} {o31_err!r}")
# O32: a developer's linked worktree on a task branch, the primary on main — the tool runs in the worktree, never the primary
on_branch("main")
subprocess.run(["git", "-C", SR, "-c", "user.name=kit-check", "-c", "user.email=kit-check", "commit", "-q", "--allow-empty", "-m", "init"], check=True, capture_output=True)
WT = os.path.join(work, "O-sprint", "task-worktree")
subprocess.run(["git", "-C", SR, "worktree", "add", "-q", "-b", "feature/4243-c-d", WT], check=True, capture_output=True)
asked()
o32 = subprocess.run(["bash", "-c", 'source "$1/common.sh"; boards_run show 1', "_", SK.replace("\\", "/")], cwd=WT, capture_output=True, text=True, encoding="utf-8",
                     env=with_boards(KIT_LANES=os.path.join(work, "O-sprint", "lanes")))
o32_in = ran_in()
check("O32 common.sh's boards_run from a task branch's linked worktree runs the tool in that worktree, not in the primary checkout on main",
      o32.returncode == 0 and len(o32_in) == 1 and same(o32_in[0], WT), f"{o32.returncode} {o32_in} {o32.stderr[:200]!r}")
# and lane_state.py's own calls (boards_split: the claim, then «lane») from that worktree run in it too, its branch recorded
o32p = subprocess.run([sys.executable, "-I", os.path.join(SK, "lane_state.py"), SPRINT, "open", "GATE1", "t", "4243"], cwd=WT, capture_output=True, text=True,
                      encoding="utf-8", env=with_boards(KIT_LANES=os.path.join(work, "O-sprint", "lanes")))
o32p_in = ran_in(); o32p_lines = lines_of(os.path.join(SPRINT, "L4243"))
check("O32 lane_state.py open from that worktree: the claim and «lane» run in the worktree, the opened line names feature/4243-c-d",
      o32p.returncode == 0 and len(o32p_in) == 2 and all(same(f, WT) for f in o32p_in)
      and (o32p_lines[0].get("data") or {}).get("branch") == "feature/4243-c-d" if o32p_lines else False, f"{o32p.returncode} {o32p_in} {o32p.stderr[:200]!r}")
subprocess.run(["git", "-C", SR, "worktree", "remove", "--force", WT], capture_output=True)


# ---- a work item (R8, A7, A10, A12): done refute <k> refuses a refute that does not judge every blocking item of logs/verify-r<k>.json,
# whose items are no whole decisions, or whose «standing» is not its items' — exit 2, nothing written
def refute_lane(name, discrepancies):
    folder = coded(name)
    put(folder, "verify-r0.json", json.dumps({"lane": 7, "claimsChecked": 1, "discrepancies": discrepancies, "missingFromReport": [], "verdict": "does-not-match"}))
    done(folder, "verify", 0); done(folder, "hunt", 0, {"seat": None})
    return folder


def refute_try(folder, data):
    put(folder, "refute-r0.json", json.dumps(data)); put(folder, "refute-r0.md", "the refute's text\n")
    return tool(folder, "done", "refute", "0")


def judged(index, refuted, severity="high", **verdict):
    return {"source": "verify", "index": index, "title": f"claim {index}", "verdict": {"refuted": refuted, "severity": severity, "inScope": True, "reason": "r", **verdict}}


r3238a = refute_lane("R3238a", [{"claim": "c1", "found": "f", "severity": "blocking"}, {"claim": "c2", "found": "f", "severity": "blocking"}, {"claim": "c3", "found": "f", "severity": "minor"}])
lines_before = state(r3238a)
runs = [refute_try(r3238a, data) for data in (
    {"items": [judged(1, False)], "standing": True},
    {"items": [judged(1, True, "note"), judged(2, False)]},
    {"items": [judged(1, True, "note"), judged(2, False)], "standing": "true"},
    {"items": [judged(1, True, "note"), judged(2, False)], "standing": False},
)]
rcs, outs = [code for code, _, _ in runs], [err for _, _, err in runs]
lines_after_four = state(r3238a)
fifth = refute_try(r3238a, {"items": [judged(1, True, "note"), judged(2, False)], "standing": True})
rcs.append(fifth[0])
refute_lines_after_fifth = sum(1 for row in (state(r3238a) or b"").decode("utf-8").splitlines() if json.loads(row).get("stage") == "refute")
check("R3238a done refute 0 beside a verify r0 with blocking items at 1 and 2: one that judges only index 1, one with no «standing», one whose «standing» is the text «true», and one whose «standing» false hides index 2 standing are refused with exit 2 and nothing written, the first naming expected [1, 2] got [1]; the one that judges both, index 2 standing and «standing» true, is written once",
      rcs[:4] == [2, 2, 2, 2] and 'expected [1, 2] got [1]' in outs[0] and lines_after_four == lines_before and rcs[4] == 0 and refute_lines_after_fifth == 1, f"{rcs} {outs} {fifth}")

r3238b = refute_lane("R3238b", [{"claim": "c1", "found": "f", "severity": "blocking"}])
lines_before = state(r3238b)
rcs = [refute_try(r3238b, {"items": [item], "standing": False})[0] for item in (
    {"source": "verify", "index": 1, "title": "c1", "verdict": {"refuted": "false", "severity": "high", "inScope": True, "reason": "r"}},
    {"source": "verify", "index": 1, "title": "c1", "verdict": {"severity": "high", "inScope": True, "reason": "r"}},
    judged(1, False, "note"),
)]
lines_after = state(r3238b)
# A17: the exact positions are this write's alone — the run's live check of a counts-form verdict takes the indexes by count and shape, so
# a refute of the right count at the wrong position is refused here: a note at position 1, the blocker at 2, the refute judging index 1
r3238b_at2 = refute_lane("R3238b-at2", [{"claim": "n", "found": "f", "severity": "note"}, {"claim": "b", "found": "f", "severity": "blocking"}])
at2_before = state(r3238b_at2)
at2_code, _, at2_err = refute_try(r3238b_at2, {"items": [judged(1, False)], "standing": True})
at2_after = state(r3238b_at2)
check("R3238b done refute 0 beside a verify r0 with a blocker at 1: a verifier item whose «refuted» is the text «false», one with no «refuted», and one left standing as a note are each refused with exit 2, nothing written; "
      "beside a note at 1 and the blocker at 2, a refute judging index 1 is refused with exit 2, «expected [2] got [1]», nothing written",
      rcs == [2, 2, 2] and lines_after == lines_before and at2_code == 2 and "expected [2] got [1]" in at2_err and at2_after == at2_before, f"{rcs} {at2_code} {at2_err}")

# fix r1: a refute's «items» is a list (the TRIAGE schema's) — beside a verdict with no blocking item too
r3238c = refute_lane("R3238c", [{"claim": "n", "found": "f", "severity": "note"}])
lines_before = state(r3238c)
rcs = [refute_try(r3238c, data)[0] for data in ({"standing": False, "items": {}}, {"standing": False})]
lines_after = state(r3238c)
rcs.append(refute_try(r3238c, {"standing": False, "items": []})[0])
check("R3238c done refute 0 beside a verify r0 with only a note: a refute whose «items» is an object, and one with no «items», are refused with exit 2 and nothing written; one with an empty list is written",
      rcs == [2, 2, 0] and lines_after == lines_before, f"{rcs}")

# fix r2 (the refute's surviving finding): thirteen verifier items standing, each titled with 200 characters, pass 3,600 bytes at the
# full title; the brief shortens the refute items' titles until it fits, and keeps every item's source, index and decision whole
r3238e_claims = [{"claim": f"c{i}", "found": "f", "severity": "blocking"} for i in range(1, 14)]
r3238e = refute_lane("R3238e", r3238e_claims)
r3238e_items = [{"source": "verify", "index": i, "title": f"{i:02d}" + "t" * 198, "verdict": {"refuted": False, "severity": "high", "inScope": True, "reason": "r"}} for i in range(1, 14)]
r3238e_written = refute_try(r3238e, {"items": r3238e_items, "standing": True})[0]
r3238e_runs = {flag: printed(r3238e, "read", "--brief", *flag) for flag in ((), ("--counts",))}


def kept_whole(raw):
    try: items = json.loads(raw.decode("utf-8"))["last"]["refute"]["data"]["items"]
    except (ValueError, KeyError, TypeError, AttributeError): return False
    return [(i.get("source"), i.get("index"), i["verdict"]) for i in items] == [("verify", n, {"refuted": False, "inScope": True, "severity": "high"}) for n in range(1, 14)] \
        and all(r3238e_items[n]["title"].startswith(i["title"]) and len(i["title"]) < 200 for n, i in enumerate(items))


check("R3238e read --brief and read --brief --counts on a refute of thirteen standing verifier items titled with 200 characters each: exit 0, at most 3,600 bytes with the line end, "
      "every item's source, index, refuted, inScope and severity kept, each title a shorter start of its own",
      r3238e_written == 0 and all(code == 0 and len(raw) <= 3600 and kept_whole(raw) for code, raw in r3238e_runs.values()),
      f"{r3238e_written} { {flag: (code, len(raw), raw[:120]) for flag, (code, raw) in r3238e_runs.items()} }")

# fix r3 (verify r2, item 2): the cap is in bytes, so a title is cut by the bytes it takes as the job relays it — thirteen standing verifier
# items titled with 200 four-byte characters, or with 200 control characters (six bytes each as JSON), and a severity of 200 four-byte
# characters, fit as the plain titles do
R3238F_TEXTS = {"four-byte": "\U0001F600" * 200, "control": "\u0001" * 200}
r3238f_runs = {}
for kind, wide_text in R3238F_TEXTS.items():
    folder = refute_lane(f"R3238f-{kind}", r3238e_claims)
    items = [{"source": "verify", "index": i, "title": wide_text, "verdict": {"refuted": False, "severity": "\U0001F600" * 200, "inScope": True, "reason": "r"}} for i in range(1, 14)]
    written = refute_try(folder, {"items": items, "standing": True})[0]
    for flag in ((), ("--counts",)):
        code, raw = printed(folder, "read", "--brief", *flag)
        try: kept = json.loads(raw.decode("utf-8"))["last"]["refute"]["data"]["items"]
        except (ValueError, KeyError, TypeError, AttributeError): kept = None
        whole = kept is not None and [(i.get("source"), i.get("index"), i["verdict"]["refuted"], i["verdict"]["inScope"]) for i in kept] == [("verify", n, False, True) for n in range(1, 14)] \
            and all(wide_text.startswith(i["title"]) and i["title"] and "\U0001F600" * 200 != i["verdict"]["severity"] and ("\U0001F600" * 200).startswith(i["verdict"]["severity"]) for i in kept)
        r3238f_runs[(kind, flag)] = (written, code, len(raw), whole)
check("R3238f read --brief and read --brief --counts on a refute of thirteen standing verifier items titled with 200 four-byte characters, and with 200 control characters, "
      "each with a severity of 200 four-byte characters: exit 0, at most 3,600 bytes with the line end, every item's source, index and decision kept, each title and severity a shorter start of its own",
      all(written == 0 and code == 0 and size <= 3600 and whole for written, code, size, whole in r3238f_runs.values()), f"{r3238f_runs}")

print("all checks passed" if not failed else f"{failed} check(s) failed")
sys.exit(1 if failed else 0)

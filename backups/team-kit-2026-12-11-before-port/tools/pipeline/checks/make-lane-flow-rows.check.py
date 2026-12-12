# The kit's check of the lane's tasks file (Lane 231, EH-68; Lane 255, TSK-35): python -I make-lane-flow-rows.check.py <path to tools/pipeline>
# make_lane_flow.py (with lane-run.js, lane_state.py and common.sh) is copied into a made-up repository under
# $PIPELINE_WORK/checks-work/make-lane-flow-rows/ — its own primary checkout (git init, nothing committed) — and run there with its own
# work folder and lanes folder, so the real lanes are never read or written. The register is Azure Boards since TSK-35: `Boards
# show` is a stand-in here (KIT_BOARDS), a script answering from a made-up list of items — an item found by its Azure id, one found
# by its old id, a long title, a title with no space, an id with no item — so nothing reaches Azure. ROWS.md is checked line by line:
# the title of an item by either id, an id with no item written alone, each id once in the order given, the 160-character cut at a
# word, the plain text of a title; the same run twice gives the same bytes, a changed title changes its line alone, the tool not
# answering writes every id alone and the lane goes on, a lane with no SPEC.md is still refused with nothing written. TSK-35 part 2:
# after ROWS.md the stand-in is asked «lane <the lane's folder>» once a run, and a tool that fails for it leaves the run's exit 0.
# a work item (lane 344, T6): the tool's own 3, Azure refusing the token, fails the run with exit 3 on the titles' read and on the lane's item.
# Lane 278: the filled FREE_SEATS — seats.sh's default (postponed) with the variable unset, on with FREE_SEATS=on — and a value
# other than on or postponed, the empty one included, or seats.sh with no declaration, refused with workflow.js left as it was.
# Lane 600: the spec's shape is checked on every invocation before anything is written — a spec that does not
# pass spec_check.py is refused with neither workflow.js nor ROWS.md written, an ARGUE-codex.md or an earlier log beside it
# changing nothing, and logs/spec-check.log always ends with the check's own exit code. The lane's spec here is the committed
# fixture fixtures/spec-check/good-min.md, so these cases are the only ones that give the script a spec it refuses.
# Lane 745: the code agent is one fixed model (Opus since 2026-12-02, the lead), so LANE_CODER is gone — whatever the environment holds for it (unset, empty, opus, sonnet, fable), the filled workflow.js is the same, keeps const CODER = 'opus' with no SET mark, and no «coder» line is printed (R10f).
# a work item (lane 907): the spec is checked against the lane's gate (--root <lanes>/<gate>), never the primary — R3's two cases right
# after the valid spec's run, the gate's name (refused before the folders are asked for) and its re-check at the end.
# One line per case, PASS or FAIL; exit 1 when any fails.
import io, json, os, re, shutil, subprocess, sys

sys.stdout.reconfigure(encoding="utf-8")
kit = os.path.abspath(sys.argv[1])
work = os.path.join(os.environ.get("PIPELINE_WORK") or sys.exit("PIPELINE_WORK is not set: the checks keep their scratch folders under it"), "checks-work", "make-lane-flow-rows")
FILES = ("make_lane_flow.py", "lane-run.js", "lane_state.py", "common.sh", "seats.sh", "spec_check.py")   # seats.sh: its FREE_SEATS declaration (Lane 278); spec_check.py: the spec's shape (Lane 600)
GOOD_SPEC = io.open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "fixtures", "spec-check", "good-min.md"),
                    encoding="utf-8-sig", newline="").read()   # the one valid plan the kit's checks share (Lane 600)
failed = 0

LONG = " ".join(["word"] * 40)   # 199 characters, a space every fifth
ITEMS = {   # the key show is asked for → [Azure id, type, state, title]
    "EH-1": ["101", "User Story", "Active", LONG],
    "102": ["102", "Task", "Closed", "`make_lane_flow.py` writes *ROWS.md* for _each_ lane"],
    "TSK-2": ["103", "Task", "New", "Fix **the** [ring](http://x/)"],
    "LL4": ["104", "Bug", "New", "x" * 200],
}
ROWS = "EH-1, 102 EH-404,EH-1  TSK-2 LL4"
EXPECTED = [
    "EH-1 — " + " ".join(["word"] * 32) + "…",
    "102 — make_lane_flow.py writes ROWS.md for each lane",
    "EH-404",
    "TSK-2 — Fix the ring",
    "LL4 — " + "x" * 160 + "…",
]
# The stand-in for `Boards show <keys…>`: one line per key, «id TAB type TAB state TAB title», a key with no item the key and three
# empty columns and the exit 1, as the tool answers; with the file «down» beside it, no answer and the exit 5, as a tool that fails; with
# «refused» beside it the exit 3, its reason on stderr, as when Azure refuses the token.
# For `Boards lane <folder>` it appends the folder to lanes.txt beside it and ends 0 — 1, with a reason on stderr, while the
# file «lane-down» is there. Every call, of either kind, first appends its arguments to calls.txt beside it (Lane 700, A3).
STUB = """import json, os, sys
sys.stdout.reconfigure(encoding="utf-8")
here = os.path.dirname(os.path.abspath(__file__))
open(os.path.join(here, "calls.txt"), "a", encoding="utf-8").write(" ".join(sys.argv[1:]) + chr(10))
if os.path.exists(os.path.join(here, "down")): sys.exit(5)
if os.path.exists(os.path.join(here, "refused")) or (sys.argv[1] == "lane" and os.path.exists(os.path.join(here, "lane-refused"))):
    print("stand-in: the token needs the scope", file=sys.stderr)
    sys.exit(3)
if sys.argv[1] == "lane":
    open(os.path.join(here, "lanes.txt"), "a", encoding="utf-8").write(sys.argv[2] + chr(10))
    if os.path.exists(os.path.join(here, "lane-down")): sys.exit("stand-in: Azure DevOps refused the lane")
    sys.exit(0)
assert sys.argv[1] == "show", sys.argv
items = json.load(open(os.path.join(here, "items.json"), encoding="utf-8"))
keys = sys.argv[2:]
for key in keys: print(chr(9).join(items[key]) if key in items else key + chr(9) * 3)
sys.exit(0 if all(k in items for k in keys) else 1)
"""


def report(name, ok, detail=""):
    global failed
    failed += not ok
    print(f"{'PASS' if ok else 'FAIL'} {name}" + ("" if ok else f" — {detail}"))


def put(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, "w", encoding="utf-8", newline="").write(text)


def stand_in(folder):
    """The register's stand-in in that folder, answering from ITEMS, its calls logged beside it: the command KIT_BOARDS names."""
    put(os.path.join(folder, "show.py"), STUB)
    put(os.path.join(folder, "items.json"), json.dumps(ITEMS))
    return f'"{sys.executable}" -I "{os.path.join(folder, "show.py")}"'.replace("\\", "/")


shutil.rmtree(work, ignore_errors=True)
pipe = os.path.join(work, "repo", "tools", "pipeline")
os.makedirs(pipe)
for name in FILES:
    shutil.copy(os.path.join(kit, name), os.path.join(pipe, name))
repo = os.path.join(work, "repo")
subprocess.run(["git", "init", "-q", repo], check=True)
command = stand_in(os.path.join(work, "boards"))
os.makedirs(os.path.join(work, "lanes", "GATE1"))
lane = os.path.join(work, "work", "L5")
env = dict(os.environ, PIPELINE_WORK=os.path.join(work, "work"), KIT_LANES=os.path.join(work, "lanes"), KIT_BOARDS=command)
rows_file = os.path.join(lane, "ROWS.md")


def flow(n="5", rows=ROWS, gate="GATE1", environment=None):
    """make_lane_flow.py on lane <n> — in the check's environment, or in the one given."""
    return subprocess.run([sys.executable, "-I", os.path.join(pipe, "make_lane_flow.py"), gate, n, "rows-check", "what it does", rows],
                          env=environment or env, capture_output=True, text=True, encoding="utf-8")


def rows_bytes():
    return open(rows_file, "rb").read() if os.path.isfile(rows_file) else None


# ---- R7: a lane with no SPEC.md is refused as before, and nothing is written
os.makedirs(lane)
run = flow()
report("R7 a lane whose folder holds no SPEC.md is still refused, and neither workflow.js nor ROWS.md is written",
       run.returncode != 0 and "no SPEC.md in " in run.stderr and os.listdir(lane) == [], f"exit {run.returncode}, {run.stderr.strip()} files {os.listdir(lane)}")

# ---- Lane 600: the spec's shape, checked before anything is written
spec_log = os.path.join(lane, "logs", "spec-check.log")


def spec_log_tail():
    return io.open(spec_log, encoding="utf-8", newline="").read().replace("\r\n", "\n").strip().split("\n")[-1] if os.path.isfile(spec_log) else None


def written_files():
    return sorted(name for name in os.listdir(lane) if name in ("workflow.js", "ROWS.md"))


put(os.path.join(lane, "SPEC.md"), "# Lane 5 — a spec in the old shape\n\nIt has none of the ten headings.\n")
run = flow()
report("refuses-an-invalid-spec a spec that does not pass spec_check.py: exit 1, neither workflow.js nor ROWS.md written, and logs/spec-check.log ends with the check's own exit code",
       run.returncode == 1 and written_files() == [] and spec_log_tail() == "exit=1" and "spec_check.py" in run.stderr and "FAIL S1" in run.stderr,
       f"exit {run.returncode}, written {written_files()}, log tail {spec_log_tail()!r}: {run.stderr.strip()[-200:]}")

put(os.path.join(lane, "ARGUE-codex.md"), "a round the old shape was argued in\n")
run = flow()
report("refuses-an-invalid-spec-already-argued the same spec with ARGUE-codex.md and an earlier spec-check.log beside it: refused all the same, nothing written",
       run.returncode == 1 and written_files() == [] and spec_log_tail() == "exit=1",
       f"exit {run.returncode}, written {written_files()}, log tail {spec_log_tail()!r}: {run.stderr.strip()[-200:]}")

# ---- R7, B4, C6, TSK-35: the lines
put(os.path.join(lane, "SPEC.md"), GOOD_SPEC)
run = flow()
report("writes-the-log-on-a-valid-spec the fixture spec passes: exit 0, workflow.js and ROWS.md written, and logs/spec-check.log ends exit=0",
       run.returncode == 0 and written_files() == ["ROWS.md", "workflow.js"] and spec_log_tail() == "exit=0",
       f"exit {run.returncode}, written {written_files()}, log tail {spec_log_tail()!r}: {run.stderr.strip()[-200:]}")

# ---- a work item (lane 907, R3): the spec is checked against the lane's gate (--root <lanes>/<gate>), the root the run's check-status
# uses, never the primary. The two cases stand right after the valid spec's run and leave the check as they found it: that run and the
# lane's folder are kept aside and put back after them, and their runs ask a register stand-in of their own, so the ROWS.md and the
# lane calls the cases below read are the valid run's.
EXC = "tools/pipeline/checks/fixtures/spec-check/excerpt.txt"
FIXTURES = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fixtures", "spec-check")
EXC_LINES = io.open(os.path.join(FIXTURES, "excerpt.txt"), encoding="utf-8-sig", newline="").read().replace("\r\n", "\n")
EXC_OTHER = EXC_LINES.replace("of the excerpt", "of another excerpt")
# R3's plan: the committed good.md with one «Current code» excerpt of EXC, its lines 2-3 (the lines SC-root quotes) — the excerpt of
# line 5 and its location taken out here, so no second fixture file is kept
LONG_SPEC = io.open(os.path.join(FIXTURES, "good.md"), encoding="utf-8-sig", newline="").read().replace("\r\n", "\n")
EXC_SPEC = LONG_SPEC.replace(f"- `{EXC}:5` — its last line.\n", "", 1).replace(f"`{EXC}:5-5`\n```\nfourth line of the excerpt\n```\n\n", "", 1)
if re.findall(rf"^`{re.escape(EXC)}:\d+-\d+`$", EXC_SPEC, re.M) != [f"`{EXC}:2-3`"]:
    sys.exit("STOP: good.md no longer gives a plan with the one excerpt excerpt.txt:2-3 once its line-5 excerpt is taken out")
lanes_root = os.path.join(work, "lanes")
gate_env = dict(env, KIT_BOARDS=stand_in(os.path.join(work, "boards-gate")))


def spec_log_text():
    return io.open(spec_log, encoding="utf-8", newline="").read() if os.path.isfile(spec_log) else ""


def lane_files():
    """Every file in the lane's folder, relative to it with «/»: what a run left there, nothing else unseen."""
    return sorted(os.path.relpath(os.path.join(top, name), lane).replace(os.sep, "/") for top, _, names in os.walk(lane) for name in names)


def fresh_lane(spec=EXC_SPEC):
    shutil.rmtree(lane, ignore_errors=True)
    put(os.path.join(lane, "SPEC.md"), spec)


def place(root, text):
    path = os.path.join(root, *EXC.split("/"))
    put(path, text)


def clear_trees():
    for tree in (os.path.join(repo, "tools", "pipeline", "checks"), *(os.path.join(lanes_root, g, "tools") for g in ("GATE1", "GATE2"))):
        shutil.rmtree(tree, ignore_errors=True)


valid_run, kept_lane = run, os.path.join(work, "kept-L5")
os.rename(lane, kept_lane)
fresh_lane()
place(os.path.join(lanes_root, "GATE1"), EXC_LINES)
run = flow(environment=gate_env)
report("checks-the-spec-against-the-gate the excerpt's file only under lanes/GATE1, the primary holding none: exit 0, workflow.js and ROWS.md written, logs/spec-check.log ends exit=0",
       run.returncode == 0 and written_files() == ["ROWS.md", "workflow.js"] and spec_log_tail() == "exit=0",
       f"exit {run.returncode}, written {written_files()}, log tail {spec_log_tail()!r}: {run.stderr.strip()[-200:]}")

clear_trees()
fresh_lane()
place(repo, EXC_LINES)
place(os.path.join(lanes_root, "GATE1"), EXC_OTHER)
run = flow(environment=gate_env)
report("refuses-a-spec-that-matches-only-the-primary the quoted lines under the primary, other lines under lanes/GATE1: refused, only logs/spec-check.log written beside SPEC.md, S11 in it",
       run.returncode != 0 and written_files() == [] and "S11" in spec_log_text() and lane_files() == ["SPEC.md", "logs/spec-check.log"],
       f"exit {run.returncode}, written {written_files()}, files {lane_files()}: {run.stderr.strip()[-200:]}")

clear_trees()
shutil.rmtree(lane)
os.rename(kept_lane, lane)
run = valid_run
first = rows_bytes()
lines = first.decode("utf-8").split("\n") if first else []
report("R7 the run ends 0 and says where ROWS.md is, with how many ids found their text",
       run.returncode == 0 and "rows " in run.stdout and "(4 of 5 with their text)" in run.stdout, f"exit {run.returncode}: {run.stdout.strip()} {run.stderr.strip()}")
report("B4 one line per id, each id once in the order given, ending with a line end", lines[:-1] == EXPECTED and lines[-1] == "", f"lines {lines}")
report("TSK-35 an item is found by its old id and by its Azure id, its title the text",
       bool(lines) and lines[0].startswith("EH-1 — word") and "102 — make_lane_flow.py writes ROWS.md for each lane" in lines, f"{lines}")
report("TSK-35 an id with no item in Azure Boards is written alone", "EH-404" in lines, f"{lines}")
report("B4 a long title is cut at its last space at or before 160 characters, then «…»", bool(lines) and len(lines[0]) - len("EH-1 — ") - 1 <= 160 and lines[0] == EXPECTED[0], f"{lines[:1]}")
report("B4 a title with no space to cut at is cut at 160 characters, then «…»", f"LL4 — {'x' * 160}…" in lines, f"{lines[-2:]}")
report("C6 emphasis and a link become plain text, a code span keeps its name with its underscores",
       "TSK-2 — Fix the ring" in lines and "102 — make_lane_flow.py writes ROWS.md for each lane" in lines, f"{lines}")

# ---- B3: the same ids and the same titles give the same bytes; a changed title changes its line alone
run = flow()
report("B3 a second run with the same ids and the same titles writes the same bytes", run.returncode == 0 and first is not None and rows_bytes() == first, f"exit {run.returncode}")
put(os.path.join(work, "boards", "items.json"), json.dumps(dict(ITEMS, **{"TSK-2": ["103", "Task", "New", "Fix the ring green"]})))
run = flow()
after = rows_bytes().decode("utf-8").split("\n") if rows_bytes() else []
changed = [i for i, (a, b) in enumerate(zip(lines, after)) if a != b]
report("B3 a changed title gives the new text on its own line, every other line as it was",
       run.returncode == 0 and len(after) == len(lines) and changed == [3] and after[3] == "TSK-2 — Fix the ring green", f"changed {changed}: {after}")

# ---- TSK-35 part 2: the lane's item, after ROWS.md
lanes_asked = os.path.join(work, "boards", "lanes.txt")
asked = open(lanes_asked, encoding="utf-8").read().splitlines() if os.path.isfile(lanes_asked) else []
report("TSK-35 part 2 every run asks Boards «lane <the lane's folder>» once, after ROWS.md (three runs, three calls)",
       len(asked) == 3 and all(os.path.normcase(os.path.abspath(a)) == os.path.normcase(os.path.abspath(lane)) for a in asked), f"{asked}")
put(os.path.join(work, "boards", "lane-down"), "")
run = flow()
report("TSK-35 part 2 (requirement 6) with the tool failing for the lane, the run still ends 0 with ROWS.md written, and stderr says the step goes on",
       run.returncode == 0 and rows_bytes() is not None and "stand-in: Azure DevOps refused the lane" in run.stderr and "Boards lane: exit 1; the step goes on" in run.stderr,
       f"exit {run.returncode}: {run.stderr.strip()}")
os.remove(os.path.join(work, "boards", "lane-down"))

# ---- a work item (lane 955): the specced event after ROWS.md
def state_lines(folder):
    path = os.path.join(folder, "STATE.jsonl")
    return [json.loads(raw) for raw in open(path, encoding="utf-8").read().splitlines()] if os.path.isfile(path) else []


def without_time(line):
    return {k: v for k, v in line.items() if k != "at"}


f1_before = len(open(lanes_asked, encoding="utf-8").read().splitlines())
run = flow()
f1_asked = open(lanes_asked, encoding="utf-8").read().splitlines()[f1_before:]
report("F1 make_lane_flow.py ends with the specced event: STATE.jsonl's last line is {stage: specced, round: 0, data: {spec: SPEC.md}} and the tool is asked «lane» once",
       run.returncode == 0 and state_lines(lane) and without_time(state_lines(lane)[-1]) == {"stage": "specced", "round": 0, "data": {"spec": "SPEC.md"}} and len(f1_asked) == 1, f"exit {run.returncode} {state_lines(lane)[-1:]} {f1_asked}")


def lane_bytes():
    """Every file of the lane's folder, by its path under it, with its bytes — what a refusal must leave as it was."""
    found = {}
    for root, _, names in os.walk(lane):
        for name in names:
            path = os.path.join(root, name)
            found[os.path.relpath(path, lane).replace(os.sep, "/")] = open(path, "rb").read()
    return found


# verify r3 of lane 955 (item 20): a flow is made for the gate the lane's opening names, so a flow asked for another gate is refused before
# anything is written; the gate the opening names goes on. Verify r4 (item 6): the arrangement takes the state file and workflow.js as they
# are, or as absent, so the code before the change reaches F4's own assertion too
f4_path = os.path.join(lane, "STATE.jsonl")
f4_state = open(f4_path, "rb").read() if os.path.isfile(f4_path) else None
open(f4_path, "ab").write(b'{"at": "2026-11-30T09:00:00Z", "stage": "opened", "round": 0, "data": {"gate": "GATE2", "title": "t"}}\n')
os.remove(os.path.join(lane, "workflow.js")) if os.path.isfile(os.path.join(lane, "workflow.js")) else None
f4_before = lane_bytes()
run = flow(gate="GATE1")
report("F4 a lane whose opened line names GATE2, asked for GATE1: exit 1 «its opening names GATE2, not GATE1», nothing written — no workflow.js, every file of the lane's folder as it was",
       run.returncode == 1 and "its opening names GATE2, not GATE1" in run.stderr and not os.path.isfile(os.path.join(lane, "workflow.js")) and lane_bytes() == f4_before,
       f"exit {run.returncode}: {run.stderr.strip()[-300:]}")
open(os.path.join(lane, "STATE.jsonl"), "ab").write(b'{"at": "2026-11-30T09:01:00Z", "stage": "opened", "round": 0, "data": {"gate": "GATE1", "title": "t"}}\n')
run = flow(gate="GATE1")
report("F4 with the newest opened line naming GATE1 the run goes on and writes workflow.js", run.returncode == 0 and os.path.isfile(os.path.join(lane, "workflow.js")), f"exit {run.returncode}: {run.stderr.strip()[-300:]}")
open(f4_path, "wb").write(f4_state) if f4_state is not None else os.remove(f4_path)

# ---- a work item (lane 344, T6): Azure refusing the token fails the step with that exit
kept_rows = rows_bytes()
put(os.path.join(work, "boards", "refused"), "")
run = flow()
report("T6 with Azure refusing the token on the titles' read, the run stops with exit 3, ROWS.md as it was, the tool's reason and «Azure refused the token» on stderr",
       run.returncode == 3 and rows_bytes() == kept_rows and "the token needs the scope" in run.stderr and "Azure refused the token" in run.stderr, f"exit {run.returncode}: {run.stderr.strip()}")
os.remove(os.path.join(work, "boards", "refused"))
put(os.path.join(work, "boards", "lane-refused"), "")
run = flow()
report("T6 with Azure refusing the token on the lane's item, the run stops with exit 3, ROWS.md written",
       run.returncode == 3 and rows_bytes() is not None and "Boards lane: Azure refused the token" in run.stderr, f"exit {run.returncode}: {run.stderr.strip()}")
os.remove(os.path.join(work, "boards", "lane-refused"))

# ---- TSK-35: Azure Boards not answering — every id alone, and the lane goes on
put(os.path.join(work, "boards", "down"), "")
run = flow(rows="EH-1 TSK-2")
report("TSK-35 with Boards not answering each id is written alone, the run ends 0 and stderr says why",
       run.returncode == 0 and rows_bytes() == b"EH-1\nTSK-2\n" and "every id is written alone" in run.stderr, f"exit {run.returncode}: {rows_bytes()!r} {run.stderr.strip()}")

os.remove(os.path.join(work, "boards", "down"))

# ---- Lane 278: the run's FREE_SEATS — the environment's when present, else seats.sh's default
flow_file = os.path.join(lane, "workflow.js")
seats = os.path.join(pipe, "seats.sh")


def seats_flow(value):
    """make_lane_flow.py with FREE_SEATS unset (None) or set to the value given, an empty one included."""
    global env
    kept = env
    env = {k: v for k, v in kept.items() if k != "FREE_SEATS"}
    if value is not None:
        env["FREE_SEATS"] = value
    try:
        return flow()
    finally:
        env = kept


def filled(name="FREE_SEATS"):
    lines = open(flow_file, encoding="utf-8").read().split("\n") if os.path.isfile(flow_file) else []
    return [line for line in lines if line.startswith(f"const {name}")]


def flow_bytes():
    return open(flow_file, "rb").read() if os.path.isfile(flow_file) else None


run = seats_flow(None)
report("R7e/R7j FREE_SEATS unset: the filled workflow.js reads seats.sh's default, const FREE_SEATS = 'postponed', its SET mark gone",
       run.returncode == 0 and filled() == ["const FREE_SEATS = 'postponed'"], f"exit {run.returncode}: {filled()} {run.stderr.strip()}")
run = seats_flow("on")
report("R7e/R7j FREE_SEATS=on: the filled workflow.js reads const FREE_SEATS = 'on'",
       run.returncode == 0 and filled() == ["const FREE_SEATS = 'on'"], f"exit {run.returncode}: {filled()} {run.stderr.strip()}")
before = flow_bytes()
bad = {v: seats_flow(v) for v in ("", "bogus")}
report("R7i FREE_SEATS set to the empty string, or to a value other than on and postponed: exit non-zero, and the existing workflow.js is left as it was",
       all(r.returncode != 0 and "FREE_SEATS" in r.stderr for r in bad.values()) and flow_bytes() == before, {v: (r.returncode, r.stderr.strip()[-120:]) for v, r in bad.items()})
declared = open(seats, encoding="utf-8", newline="").read()
open(seats, "w", encoding="utf-8", newline="").write(declared.replace('FREE_SEATS="${FREE_SEATS-', 'NOT_THE_SWITCH="${FREE_SEATS-'))
gone = {str(v): seats_flow(v) for v in (None, "on")}
open(seats, "w", encoding="utf-8", newline="").write(declared)
report("R7j seats.sh with no FREE_SEATS declaration: exit non-zero with the variable unset and with on, and the existing workflow.js is left as it was",
       all(r.returncode != 0 and "seats.sh" in r.stderr for r in gone.values()) and flow_bytes() == before, {v: (r.returncode, r.stderr.strip()[-120:]) for v, r in gone.items()})

flow_text = open(flow_file, encoding="utf-8").read()
lane_n = re.search(r"const N = (\d+)", flow_text).group(1)
titles = re.findall(r"\{ title: '([^']+)' \}", flow_text)
called = re.findall(r"\bphase\('([^']+)'\)", flow_text)
stage_list = re.search(r"const STAGES = \[([^\]]*)\]", flow_text).group(1)
# 2026-11-13 (make_lane_flow.py): the app drops a leading «L<n> », so the lane is written at the end, «code [L<n>]».
report("the lead 2026-11-04: every stage's title and call in the filled run carries its lane at its end, «<stage> [L<n>]», the two sets agree, and STAGES keeps the bare names the state file reads",
       len(titles) == 9 and all(re.fullmatch(rf"[a-z-]+ \[L{lane_n}\]", t) for t in titles + called) and set(called) <= set(titles) and "'code'" in stage_list and f"L{lane_n}" not in stage_list,
       (titles, called, stage_list))

# ---- Lane 745: LANE_CODER is ignored — the same workflow whatever the environment holds for it
def coder_flow(value):
    """make_lane_flow.py with LANE_CODER unset (None) or set to the value given, an empty one included."""
    global env
    kept = env
    env = {k: v for k, v in kept.items() if k != "LANE_CODER"}
    if value is not None:
        env["LANE_CODER"] = value
    try:
        return flow()
    finally:
        env = kept


def coder_lines():
    lines = open(flow_file, encoding="utf-8").read().split("\n") if os.path.isfile(flow_file) else []
    return [line for line in lines if line.startswith("const CODER")]


unset = coder_flow(None)
unset_bytes, unset_lines = flow_bytes(), coder_lines()
bad = [] if unset.returncode == 0 and len(unset_lines) == 1 and unset_lines[0].startswith("const CODER = 'opus'") and "// SET" not in unset_lines[0] else [f"unset: exit {unset.returncode} {unset_lines} {unset.stderr.strip()[-200:]!r}"]
for value in ("", "opus", "sonnet", "fable"):
    run = coder_flow(value)
    if not (run.returncode == 0 and flow_bytes() == unset_bytes and coder_lines() == unset_lines
            and not any(line.startswith("coder") for line in run.stdout.splitlines()) and not any(line.startswith("coder") for line in unset.stdout.splitlines())):
        bad.append(f"{value!r}: exit {run.returncode}, same workflow {flow_bytes() == unset_bytes}, {coder_lines()} {run.stdout.strip()!r} {run.stderr.strip()[-200:]!r}")
report("R10f (Lane 745) LANE_CODER unset, empty, opus, sonnet and fable: every case exits 0, writes the same workflow.js as the unset case, keeps const CODER = 'opus' with no SET mark, and prints no line beginning with «coder»",
       not bad, " | ".join(bad))

# ---- a work item (lane 907, A1, A5, A6): the gate given is the one read, its name is one folder name, and a pass never skips the check.
# These come last: a passing run asks the register's stand-in for the lane's item, and the cases above count those calls.
os.makedirs(os.path.join(lanes_root, "GATE2"), exist_ok=True)

clear_trees()
fresh_lane()
place(os.path.join(lanes_root, "GATE2"), EXC_LINES)
place(os.path.join(lanes_root, "GATE1"), EXC_OTHER)
place(repo, EXC_OTHER)
run = flow(gate="GATE2")


def js_text(line, name):
    """The text a filled «const <name> = '<literal>'» line holds, as JavaScript reads it; None for any other line. js() writes two
    escapes only, a backslash before a backslash or before an apostrophe, which JavaScript reads as that character; a literal holding
    any other escape is not js()'s and is no match, because JavaScript reads it as another character — a backslash and an n is a
    newline, never an n (lane 907's verify r3)."""
    literal = re.fullmatch(rf"const {name} = '((?:[^'\\]|\\[\\'])*)'", line)
    return re.sub(r"\\([\\'])", r"\1", literal.group(1)) if literal else None


# A11: each SET line read whole, so a value with anything after its literal is no match, and the lanes folder read as JavaScript
# reads it, so a path holding a backslash or an apostrophe is compared as the run will read it (lane 907's hunt r2) and one holding
# an escape JavaScript reads as another character is refused (lane 907's verify r3)
def lanes_match(text, root):
    """Whether a LANES text names the lanes folder <root>, as check-status will read it: an absolute path only, compared as written —
    a drive with no root («C:x/lanes») resolves against the current folder of its drive, which check-status does not share, and no
    «.», «..» or doubled separator is collapsed first, since the run's shell reads the text before any path does («<root>/$X/..»
    expands «$X» in check-status's double-quoted command; lane 907's verify r4). Only the separator's spelling and the case are free."""
    return (text is not None and os.path.isabs(text)
            and os.path.normcase(text) == os.path.normcase(os.path.abspath(root)))


lanes_set = filled("LANES")
lanes_text = js_text(lanes_set[0], "LANES") if len(lanes_set) == 1 else None
gate_ok = filled("GATE_NAME") == ["const GATE_NAME = 'GATE2'"] and lanes_match(lanes_text, lanes_root)
a_tail = spec_log_tail()
ok_a = run.returncode == 0 and written_files() == ["ROWS.md", "workflow.js"] and a_tail == "exit=0" and gate_ok
clear_trees()
fresh_lane()
place(os.path.join(lanes_root, "GATE2"), EXC_OTHER)
place(os.path.join(lanes_root, "GATE1"), EXC_LINES)
place(repo, EXC_LINES)
run_b = flow(gate="GATE2")
report("uses-the-requested-gate GATE2 given: it alone is read — passes when only it holds the quoted lines (workflow.js filled with GATE2 and the lanes folder), refused with S11 when the primary and GATE1 hold them and it does not",
       ok_a and run_b.returncode != 0 and written_files() == [] and "S11" in spec_log_text() and lane_files() == ["SPEC.md", "logs/spec-check.log"],
       f"a: exit {run.returncode}, gate filled {gate_ok}, log tail {a_tail!r}; b: exit {run_b.returncode}, files {lane_files()}")

# A11, the comparison itself (lane 907's verify r4): a LANES text with a drive and no root («C:x/lanes») resolves against the current
# folder of its drive, which check-status does not share — from that drive's root it resolves to the lanes folder, and is still no match
drive, rest = os.path.splitdrive(os.path.abspath(lanes_root))
relative = drive + rest.lstrip("\\/")
here = os.getcwd()
os.chdir(drive + os.sep)
try:
    resolves = os.path.normcase(os.path.abspath(relative)) == os.path.normcase(os.path.abspath(lanes_root))
    refused = not lanes_match(relative, lanes_root)
finally:
    os.chdir(here)
report("A11-drive-relative-lanes a LANES text with a drive and no root, which abspath resolves to the lanes folder from that drive's root, is no match; the absolute one is",
       resolves and refused and lanes_match(os.path.abspath(lanes_root), lanes_root), f"text {relative!r}: resolves {resolves}, refused {refused}")

# A11, the text as written (lane 907's verify r4, the second): a LANES text that normpath would collapse onto the lanes folder — a
# «$X/..» the run's shell expands first, a «.», a doubled separator, a trailing one — is no match; the separator's spelling is free
root_abs = os.path.abspath(lanes_root)
collapsing = [root_abs + "/$LANE907_SEGMENT/..", root_abs + "/sub/..", root_abs + "/.", root_abs.replace(os.sep, "/") + "//", root_abs + os.sep]
taken = [text for text in collapsing if lanes_match(text, lanes_root)]
report("A11-lanes-text-as-written a LANES text that normpath collapses onto the lanes folder («$X/..», «sub/..», «.», a doubled or trailing separator) is no match; the same folder with «/» for its separators is",
       taken == [] and lanes_match(root_abs.replace(os.sep, "/"), lanes_root), f"matched {taken!r}")

# A5, A10: the gate is one folder name — a path, a dot, a blank text or a drive prefix is refused before the check runs. Each fresh
# lane holds a valid plan, the shared good-min.md, which reads no file: the excerpt files are cleared here, so R3's plan would fail
# S11 in every tree and a refusal would not show that the gate's name alone was refused.
clear_trees()
outside = os.path.join(work, "outside")
os.makedirs(outside, exist_ok=True)
os.makedirs(os.path.join(lanes_root, "GATE1", "sub"), exist_ok=True)
GATE_NAME_REFUSAL = "invalid gate name: expected one folder name under the lanes folder"
# «. », «.. », «...», «GATE1.» and «GATE1 » too: Windows drops a name's trailing dots and spaces, so the first three name the lanes
# folder itself and the last two GATE1 by another spelling (lane 907's verify r4)
BAD_GATES = (".", "..", "../outside", "GATE1/sub", "GATE1" + chr(92) + "sub", outside, "", " ", "   ", "D:", "D:GATE1",
             ". ", ".. ", "...", "GATE1.", "GATE1 ")


def spec_passes(root):
    """spec_check.py on the lane's SPEC.md against that tree, as make_lane_flow.py runs it: True when the plan passes there."""
    return subprocess.run([sys.executable, "-I", os.path.join(pipe, "spec_check.py"), "--root", root, os.path.join(lane, "SPEC.md")],
                          capture_output=True, text=True, encoding="utf-8").returncode == 0


bad = []
for value in BAD_GATES:
    fresh_lane(GOOD_SPEC)
    valid = spec_passes(os.path.join(lanes_root, "GATE1"))
    refused = flow(gate=value)
    if not (valid and refused.returncode != 0 and written_files() == [] and lane_files() == ["SPEC.md"] and refused.stderr.strip() == GATE_NAME_REFUSAL):
        bad.append(f"{value!r}: a valid plan {valid}, exit {refused.returncode}, files {lane_files()}, {refused.stderr.strip()[-120:]!r}")
report("refuses-a-gate-path a fresh lane holding a valid plan, the gate «.», «..», holding a separator, an absolute path, empty, blank or with a drive prefix: refused with A10's message alone, nothing written beside SPEC.md, no spec-check.log",
       not bad, " | ".join(bad))

# A10, its order: the name is refused before the folders are asked for — lane_state.folders makes a work folder that is missing and
# stops on a lanes folder that is not there, so a name checked after it would leave a folder behind or be answered with that reason
# instead (lane 907's verify r3)
unmade_work = os.path.join(work, "work-not-made")
no_folders = dict(env, PIPELINE_WORK=unmade_work, KIT_LANES=os.path.join(work, "lanes-not-there"))
bad = []
for value in BAD_GATES:
    refused = flow(gate=value, environment=no_folders)
    if not (refused.returncode != 0 and refused.stderr.strip() == GATE_NAME_REFUSAL and not os.path.exists(unmade_work)):
        bad.append(f"{value!r}: exit {refused.returncode}, work folder made {os.path.exists(unmade_work)}, {refused.stderr.strip()[-120:]!r}")
    shutil.rmtree(unmade_work, ignore_errors=True)
report("refuses-a-gate-name-before-the-folders the same names with the work folder not made yet and no lanes folder: refused with A10's message alone, and the work folder still not made",
       not bad, " | ".join(bad))

# A6: an earlier pass never skips the check — the gate's file is changed after a first pass and the same call runs again
clear_trees()
fresh_lane()
place(os.path.join(lanes_root, "GATE1"), EXC_LINES)
first_run = flow()
first_tail = spec_log_tail()
kept = (flow_bytes(), rows_bytes())
place(os.path.join(lanes_root, "GATE1"), EXC_OTHER)
again = flow()
# «rewritten» is read as the second run's one exit line and no exit=0 left: a log the second run appended to would also hold S11 and
# end in a non-zero exit (lane 907's verify r2)
exit_lines = re.findall(r"^exit=.*$", spec_log_text().replace("\r\n", "\n"), re.M)
report("rechecks-the-gate-on-regeneration a first pass (exit 0, the log ending exit=0, workflow.js and ROWS.md written), then the gate's excerpt file changed and the same call again: refused, spec-check.log rewritten — S11 and its one exit line non-zero, the first run's exit=0 gone — workflow.js and ROWS.md byte for byte as the first run left them",
       first_run.returncode == 0 and first_tail == "exit=0" and None not in kept
       and again.returncode != 0 and "S11" in spec_log_text() and bool(re.fullmatch(r"exit=[1-9][0-9]*", spec_log_tail() or ""))
       and len(exit_lines) == 1 and "exit=0" not in exit_lines
       and (flow_bytes(), rows_bytes()) == kept and lane_files() == ["ROWS.md", "SPEC.md", "STATE.jsonl", "logs/spec-check.log", "workflow.js"],
       f"first {first_run.returncode}, its log tail {first_tail!r}, kept {[part is not None for part in kept]}; again {again.returncode}, log tail {spec_log_tail()!r}, exit lines {exit_lines}, files {lane_files()}")

print("make-lane-flow-rows check:", "FAIL" if failed else "PASS", f"({failed} failed)")
sys.exit(1 if failed else 0)

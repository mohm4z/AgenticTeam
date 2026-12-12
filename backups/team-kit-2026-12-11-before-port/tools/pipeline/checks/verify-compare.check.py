# The kit's check of verify_compare.py: python -I verify-compare.check.py <path to tools/pipeline>
# verify_compare.py of the tree is run on lane folders written here, under $PIPELINE_WORK/checks-work/verify-compare/ — no model, no
# network. V1–V4 the rows, the totals and the exit codes; V5 the cost table from a CSV; V6 an invalid verdict file; V7 duplicates as
# multisets; V8 a Haiku file older than the deciding verdict; V9 docs/token-usage/lane_cost.py run on synthetic usage and its CSV read
# by the comparison; V10 the CSV's cells; V11 the small run's «standing»; V12 duplicate CSV headers; V13 keys the schema leaves
# open, a number past a float's range and JSON nested past the decoder's depth.
# One line per case, PASS or FAIL; exit 1 when any fails.
import csv, json, os, shutil, subprocess, sys

sys.stdout.reconfigure(encoding="utf-8")
kit = os.path.abspath(sys.argv[1])
script = os.path.join(kit, "verify_compare.py")
meter = os.path.join(kit, "..", "..", "docs", "token-usage", "lane_cost.py")
root = os.path.join(os.environ.get("PIPELINE_WORK") or sys.exit("PIPELINE_WORK is not set: the checks keep their scratch folders under it"), "checks-work", "verify-compare")
shutil.rmtree(root, ignore_errors=True)
os.makedirs(root)
failed = 0
OLDER, NEWER = 1_700_000_000, 1_700_000_100


def check(name, ok, detail=""):
    global failed
    print(f"{'PASS' if ok else 'FAIL'} {name}{'' if ok else ' — ' + str(detail)[:600]}")
    failed += 0 if ok else 1


def verdict(kind="matches", items=(), **extra):
    return {"lane": 7, "claimsChecked": 1, "discrepancies": [dict(i) for i in items], "missingFromReport": [], "verdict": kind, **extra}


def item(severity, file="a.cs"):
    return {"claim": "c", "found": "f", "file": file, "severity": severity}


def put(work, lane, name, content, mtime):
    """One verdict file of lane <lane>: a dict is written as JSON, a text as it is."""
    logs = os.path.join(work, f"L{lane}", "logs")
    os.makedirs(logs, exist_ok=True)
    path = os.path.join(logs, name)
    with open(path, "w", encoding="utf-8") as handle:
        handle.write(content if isinstance(content, str) else json.dumps(content))
    os.utime(path, (mtime, mtime))


def pair(work, lane, k, sonnet, haiku):
    if sonnet is not None:
        put(work, lane, f"verify-r{k}.json", sonnet, OLDER)
    if haiku is not None:
        put(work, lane, f"verify-haiku-r{k}.json", haiku, NEWER)


def fresh(name):
    work = os.path.join(root, name)
    os.makedirs(work)
    return work


def compare(work, lanes, costs=None):
    cmd = [sys.executable, "-I", script, work, *map(str, lanes)] + (["--costs", costs] if costs else [])
    done = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8")
    return done.returncode, done.stdout, done.stderr


def has(text, *needles):
    return all(n in text for n in needles)


def totals(text):
    keys = ("Rounds compared", "Verdict agreement", "Blocking items Haiku missed", "Blocking items Haiku added")
    return [next((l.split(": ", 1)[1] for l in text.splitlines() if l.startswith(f"- {k}")), None) for k in keys]


def costs_csv(path, header, rows):
    with open(path, "w", newline="", encoding="utf-8") as handle:
        csv.writer(handle).writerows([header, *rows])
    return path


# ---- V1–V4: the rows, the totals, the exit codes
w = fresh("rows")
pair(w, 1, 0, verdict(), verdict())
pair(w, 2, 0, verdict("does-not-match", [item("blocking", "a.cs"), item("minor", "b.cs")]), verdict("matches", [item("minor", "b.cs"), item("note", "c.cs")]))
pair(w, 2, 1, verdict(), None)
code, out, err = compare(w, [1, 2])
check("V1 an agreeing round: one row, both verdicts, agree yes, 0 and 0 blocking, no discrepancy in any severity", code == 0 and has(out, "| 1 | 0 | matches | matches | yes | 0 | 0 | 0/0/0 | 0/0/0 | 0/0/0 |"), (code, out, err))
check("V2 a disagreeing round: Sonnet's blocking item Haiku missed — agree no, blocking 1 and 0, blocking 0/1/0, minor 1/0/0, note 0/0/1",
      has(out, "| 2 | 0 | does-not-match | matches | no | 1 | 0 | 0/1/0 | 1/0/0 | 0/0/1 |"), out)
check("V3 a round with no Haiku file is listed «missing Haiku» and compared in no total: 2 rounds, 1 of 2 agree, 1 blocking missed, 0 added",
      has(out, "| 2 | 1 | missing Haiku |") and totals(out) == ["2", "1 of 2", "1", "0"], (totals(out), out))
code2, _, err2 = compare(w, [1, 99])
code3, _, err3 = compare(os.path.join(root, "nowhere"), [1])
check("V4 a missing lane folder, and a missing work folder: exit 2 with a diagnostic on stderr, nothing on stdout", code2 == 2 and "99" in err2 and code3 == 2 and err3.strip() != "", (code2, err2, code3, err3))

# ---- V5: the cost table from the meter's CSV
HEADER = ["lane", "cr", "cost", "sonnet", "haiku", "beside", "verify_sonnet", "verify_haiku"]
c5 = costs_csv(os.path.join(root, "costs5.csv"), HEADER, [[1, "the change request", 30, "9.00", "4.00", "2.00", "1.25", "0.10"], [2, "the change request", 5, "1", "1", "0", "0.75", "0.05"], [9, "the change request", 1, 0, 0, 0, "50.00", "50.00"]])
code, out, err = compare(w, [1, 2], c5)
check("V5a the cost table gives each lane's verifier costs, 1.25 and 0.10, then 0.75 and 0.05, and the combined 2.00 and 0.15 — a lane not selected adds nothing",
      code == 0 and has(out, "| 1 | 1.25 | 0.10 |", "| 2 | 0.75 | 0.05 |", "| Combined | 2.00 | 0.15 |") and "50.00" not in out, (code, out, err))
c5m = costs_csv(os.path.join(root, "costs5m.csv"), HEADER, [[1, "the change request", 30, "9.00", "4.00", "2.00", "1.25", "0.10"]])
code, out, err = compare(w, [1, 2], c5m)
check("V5b a selected lane with no cost row prints unavailable, never zero, and no combined row", code == 0 and has(out, "| 2 | unavailable | unavailable |", "Combined totals: unavailable") and "| Combined |" not in out, (code, out, err))
c5d = costs_csv(os.path.join(root, "costs5d.csv"), HEADER, [[1, "the change request", 30, "9.00", "4.00", "2.00", "1.25", "0.10"], [1, "the change request", 30, "9.00", "4.00", "2.00", "1.25", "0.10"]])
code, out, err = compare(w, [1], c5d)
check("V5c two CSV rows for one selected lane: exit 2 naming the lane", code == 2 and "lane 1" in err, (code, err))

# ---- V6: an invalid verdict file
cases6 = [("malformed Haiku JSON", verdict(), "{not json", "invalid Haiku", "verify-haiku-r0.json"),
          ("Haiku discrepancies of the wrong type", verdict(), verdict(discrepancies="none"), "invalid Haiku", "verify-haiku-r0.json"),
          ("malformed Sonnet JSON", "{not json", verdict(), "invalid Sonnet", "verify-r0.json"),
          ("two invalid files in one round", "{", "[]", "invalid Sonnet", "invalid Haiku")]
bad6 = []
for n, (what, sonnet, haiku, wanted, name) in enumerate(cases6):
    w = fresh(f"invalid{n}")
    pair(w, 3, 0, sonnet, haiku)
    pair(w, 3, 1, verdict(), verdict("does-not-match", [item("blocking")]))
    code, out, err = compare(w, [3])
    reasons = [l for l in out.splitlines() if l.startswith("| 3 | 0 |")]
    ok = code == 0 and len(reasons) == 1 and wanted in reasons[0] and name in reasons[0] and "| 3 | 1 | matches | does-not-match | no |" in out and totals(out) == ["1", "0 of 1", "0", "1"]
    if what == "two invalid files in one round":
        ok = ok and "invalid Sonnet" in reasons[0] and "invalid Haiku" in reasons[0]
    if not ok:
        bad6.append(f"{what}: {(code, reasons, totals(out))}")
check("V6 a malformed Haiku file, a Haiku object with discrepancies of the wrong type, a malformed Sonnet file and two invalid files in one round: each names the side and the file, leaves that round out of every total, still prints the separate valid round, exit 0", not bad6, " | ".join(bad6))

# ---- V7: duplicates compared as multisets
w = fresh("multiset")
pair(w, 4, 0, verdict("does-not-match", [item("blocking"), item("blocking")]), verdict("does-not-match", [item("blocking")]))
pair(w, 4, 1, verdict("does-not-match", [item("blocking")]), verdict("does-not-match", [item("blocking"), item("blocking")]))
code, out, err = compare(w, [4])
rows = {l.split("|")[2].strip(): l for l in out.splitlines() if l.startswith("| 4 |")}
check("V7a two blocking items of one (file, severity) for Sonnet and one for Haiku: matched 1, Sonnet-only 1, Haiku-only 0 — Haiku missed 1", code == 0 and has(rows.get("0", ""), "| 2 | 1 | 1/1/0 |"), rows)
check("V7b the multiplicities reversed: matched 1, Sonnet-only 0, Haiku-only 1 — Haiku added 1; the totals over both rounds: missed 1, added 1", has(rows.get("1", ""), "| 1 | 2 | 1/0/1 |") and totals(out) == ["2", "2 of 2", "1", "1"], (rows, totals(out)))

# ---- V8: a Haiku file older than the deciding verdict
w = fresh("older")
pair(w, 5, 0, verdict(), verdict())
pair(w, 5, 1, verdict(), verdict())
put(w, 5, "verify-r0.json", verdict(), NEWER + 50)   # the deciding verdict was written again after the Haiku one
code, out, err = compare(w, [5])
check("V8a a Haiku file older than the deciding verdict: the round is «invalid Haiku: older than the deciding verdict», left out of the totals, the separate valid round compared, exit 0",
      code == 0 and has(out, "| 5 | 0 | invalid Haiku: older than the deciding verdict |", "| 5 | 1 | matches | matches | yes |") and totals(out) == ["1", "1 of 1", "0", "0"], (code, out))
put(w, 5, "verify-haiku-r0.json", verdict(), NEWER + 60)
code, out, err = compare(w, [5])
check("V8b the Haiku file written again, later: the round is compared", code == 0 and has(out, "| 5 | 0 | matches | matches | yes |") and totals(out)[0] == "2", (code, out))

# ---- V9: lane_cost.py run on synthetic usage, its CSV read by the comparison
S = 10.0   # Sonnet's output price in dollars per million tokens, as lane_cost.py has it before this lane's edit
projects, pipeline = os.path.join(root, "projects"), os.path.join(root, "pipeline")
os.makedirs(pipeline)
agents = [("deciding", "claude-sonnet-5-5", "Lane 7 You verify a coder's report. verification of the code.", 1_000_000),
          ("haiku-beside", "claude-haiku-5-5", "Lane 7 This is a comparison only: a Sonnet verifier verified this report. verify it.", 1_000_000),
          ("sonnet-beside", "claude-sonnet-5-5", "Lane 7 This is a comparison only: Codex Sol verified this report. hunt for what verif misses.", 2_000_000),
          ("job", "claude-haiku-5-5", "Lane 7 runs cut_lane.sh for the private git.", 3_000_000)]
rows9 = []
for n, (name, model, brief, out_tokens) in enumerate(agents):
    folder = os.path.join(projects, "p", "s", "subagents", "workflows", "w")
    os.makedirs(folder, exist_ok=True)
    with open(os.path.join(folder, f"{name}.jsonl"), "w", encoding="utf-8") as handle:
        handle.write(json.dumps({"type": "user", "message": {"content": brief}}) + "\n")
    rows9.append({"kind": "workflow-agent", "proj": "p", "sess": "s", "wf": "w", "file": f"{name}.jsonl", "model": model, "ts": f"2026-11-20T10:0{n}:00Z", "in": 0, "cw": 0, "cw5": 0, "cw1h": 0, "cr": 0, "out": out_tokens})
usage = os.path.join(root, "usage.json")
with open(usage, "w", encoding="utf-8") as handle:
    json.dump({"rows": rows9}, handle)
metered = os.path.join(root, "metered.csv")
done = subprocess.run([sys.executable, "-I", meter, usage, projects, pipeline, "0000", metered], capture_output=True, text=True, encoding="utf-8")
table = list(csv.DictReader(open(metered, encoding="utf-8"))) if os.path.exists(metered) else []
row = table[0] if len(table) == 1 else {}
close = lambda key, want: key in row and abs(float(row[key]) - want) < 0.005
check("V9a lane_cost.py on four agents of one lane: verify_sonnet S, verify_haiku 0.50, sonnet 3S, haiku 2.00, beside 2S+0.50, checks 3S+0.50, cost 3S+2.00",
      done.returncode == 0 and all(close(k, v) for k, v in (("verify_sonnet", S), ("verify_haiku", 0.50), ("sonnet", 3 * S), ("haiku", 2.00), ("beside", 2 * S + 0.50), ("checks", 3 * S + 0.50), ("cost", 3 * S + 2.00))), (done.returncode, done.stderr[-300:], row))
w = fresh("metered")
pair(w, 7, 0, verdict(), verdict())
code, out, err = compare(w, [7], metered)
check("V9b the comparison reads the meter's own CSV: the cost table reports S and 0.50 for the lane", code == 0 and has(out, "| 7 | 10.00 | 0.50 |", "| Combined | 10.00 | 0.50 |"), (code, out, err))

# ---- V10: the CSV's cells and shape
w = fresh("cells")
pair(w, 1, 0, verdict(), verdict())
pair(w, 2, 0, verdict(), verdict())
HEAD3 = ["lane", "verify_sonnet", "verify_haiku"]
bad10 = []
for what, header, rows in (("a missing required header", ["lane", "verify_sonnet"], [[1, "1.00"]]),
                           ("a record with a different field count", HEAD3, [[1, "1.00"]]),
                           ("«abc»", HEAD3, [[1, "abc", "1.00"]]), ("«NaN»", HEAD3, [[1, "1.00", "NaN"]]),
                           ("«Infinity»", HEAD3, [[1, "Infinity", "1.00"]]), ("«-0.01»", HEAD3, [[1, "1.00", "-0.01"]])):
    path = costs_csv(os.path.join(root, "bad10.csv"), header, rows)
    code, out, err = compare(w, [1], path)
    named = ("verify_haiku" in err) if what == "a missing required header" else ("lane 1" in err) if what != "a record with a different field count" else ("record 2" in err)
    if code != 2 or not named or out.strip():
        bad10.append(f"{what}: {(code, err.strip(), out[:80])}")
check("V10a a missing required header, a record of another field count, and a cell of «abc», «NaN», «Infinity» or «-0.01»: each exits 2 with a diagnostic naming the header, the record or the lane, and prints nothing on stdout", not bad10, " | ".join(bad10))
path = costs_csv(os.path.join(root, "zero.csv"), HEAD3, [[1, "0.00", " 0.00 "], [2, "0.50", "0.25"]])
code, out, err = compare(w, [1, 2], path)
check("V10b «0.00» (with spaces round it) is an available value that adds to the totals: 0.50 and 0.25 combined", code == 0 and has(out, "| 1 | 0.00 | 0.00 |", "| Combined | 0.50 | 0.25 |"), (code, out, err))
path = costs_csv(os.path.join(root, "blank.csv"), HEAD3, [[1, "  ", "0.10"], [2, "0.50", "0.25"]])
code, out, err = compare(w, [1, 2], path)
check("V10c a whitespace-only cell is unavailable and suppresses the combined totals", code == 0 and has(out, "| 1 | unavailable | 0.10 |", "Combined totals: unavailable") and "| Combined |" not in out, (code, out, err))

# ---- V11: the small run's «standing»
w = fresh("standing")
pair(w, 6, 0, verdict(standing=False), verdict())
pair(w, 6, 1, verdict("does-not-match", [item("blocking")], standing=True), verdict("does-not-match", [item("blocking")]))
code, out, err = compare(w, [6])
check("V11a two small-run pairs, Sonnet standing false and true, no standing in either Haiku file: both compared", code == 0 and totals(out) == ["2", "2 of 2", "0", "0"], (code, out))
bad11 = []
for what, sonnet, haiku, wanted in (("Sonnet standing=\"false\"", verdict(standing="false"), verdict(), "invalid Sonnet"), ("Haiku standing=false", verdict(), verdict(standing=False), "invalid Haiku")):
    w = fresh("standing-" + wanted[-6:])
    pair(w, 6, 0, sonnet, haiku)
    pair(w, 6, 1, verdict(standing=True), verdict())
    code, out, err = compare(w, [6])
    left = [l for l in out.splitlines() if l.startswith("| 6 | 0 |")]
    if code != 0 or len(left) != 1 or wanted not in left[0] or "| 6 | 1 | matches | matches | yes |" not in out or totals(out)[0] != "1":
        bad11.append(f"{what}: {(code, left, totals(out))}")
check("V11b a Sonnet standing that is not a boolean is invalid Sonnet, a Haiku standing at all is invalid Haiku: each left out of the totals, the separate valid pair compared, exit 0", not bad11, " | ".join(bad11))

# ---- V12: a duplicate required header
bad12 = []
w = fresh("headers")
pair(w, 1, 0, verdict(), verdict())
for column in HEAD3:
    header = HEAD3 + [column]
    path = costs_csv(os.path.join(root, f"dup-{column}.csv"), header, [[1, "1.00", "2.00", "9.00"]])
    code, out, err = compare(w, [1], path)
    if code != 2 or f"«{column}»" not in err or out.strip():
        bad12.append(f"{column}: {(code, err.strip())}")
check("V12 each of lane, verify_sonnet and verify_haiku written twice in the CSV header, with conflicting values: exit 2 naming the header, nothing on stdout", not bad12, " | ".join(bad12))

# ---- V13: what lane-run.js's fits() takes as VERDICT, the comparison takes; a file it cannot read is one invalid side, never a crash
w = fresh("schema")
pair(w, 8, 0, verdict("does-not-match", [{**item("blocking"), "line": 12}]), verdict("does-not-match", [{**item("blocking"), "line": 40}]))
pair(w, 8, 1, verdict(remark="x"), verdict(remark="y"))
code, out, err = compare(w, [8])
check("V13a a discrepancy with a key the schema does not name («line») and a verdict with an extra top-level key are compared, as fits() takes them: 2 rounds, 2 of 2, blocking 1/0/0",
      code == 0 and has(out, "| 8 | 0 | does-not-match | does-not-match | yes | 1 | 1 | 1/0/0 | 0/0/0 | 0/0/0 |", "| 8 | 1 | matches | matches | yes |") and totals(out) == ["2", "2 of 2", "0", "0"], (code, out, err))
huge = json.dumps(verdict()).replace('"claimsChecked": 1', '"claimsChecked": 1' + "0" * 400)
deep = "[" * 100_000 + "]" * 100_000
bad13 = []
for what, sonnet, haiku, wanted in (("a Haiku claimsChecked of 401 digits", verdict(), huge, "invalid Haiku"), ("a Sonnet file nested 100000 deep", deep, verdict(), "invalid Sonnet")):
    w = fresh("unreadable-" + wanted[-6:])
    pair(w, 8, 0, sonnet, haiku)
    pair(w, 8, 1, verdict(), verdict())
    code, out, err = compare(w, [8])
    left = [l for l in out.splitlines() if l.startswith("| 8 | 0 |")]
    if code != 0 or len(left) != 1 or wanted not in left[0] or "| 8 | 1 | matches | matches | yes |" not in out or totals(out) != ["1", "1 of 1", "0", "0"]:
        bad13.append(f"{what}: {(code, left, totals(out), err.strip()[-200:])}")
check("V13b a number past a float's range (Infinity to lane-run.js) and JSON nested past the decoder's depth: each is that side's invalid file, left out of the totals, the separate valid round compared, exit 0", not bad13, " | ".join(bad13))

print(f"{failed} check(s) failed" if failed else "all checks passed")
sys.exit(1 if failed else 0)

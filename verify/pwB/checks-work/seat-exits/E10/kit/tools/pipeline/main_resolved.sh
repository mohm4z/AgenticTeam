#!/bin/bash
# main_resolved.sh <gate folder> <note file> — stage «merge-to-my-local-branch» (CLAUDE.md «The pipeline», step 18), run by Haiku from
# Claude's brief (row 2009): a merge-to-my-local-branch that stopped (exit 1 — a conflict, or a file left holding markers) and that
# Claude then finished by hand in the primary checkout is recorded with its evidence, so the lanes board shows the gate merged into
# the branch, «يدوي», and never «stopped». The evidence rule is lane_state.py resolved's (LL249), for the main tree.
# Exit 2, nothing written (a refusal): not exactly two arguments; no <work folder>/<gate folder>/base.tree (make_gate.sh's); no gate
# worktree; MAIN.jsonl holds no line of the gate (merge_to_my_local_branch.sh's lines, read as the board reads them — a line without
# its six fields of their type is no run); or the gate's newest line is already clean (exit 0, conflicts 0, markers 0) or already
# resolved by hand («resolved» the string «by hand»; any other value of it does not stop a finish from being recorded).
# The primary checkout's merge lock ($LANES/main.port-lock, the one merge_to_my_local_branch.sh holds) is taken first, up to 45 tries,
# and held from the read of MAIN.jsonl to the append — not taken: exit 1, nothing appended; for its snapshot alone, the gate's own
# lock too. Then, each of which must exit 0 (else exit 1, the operation and its status named, nothing appended): a snapshot of the
# gate (common.sh's snapshot_tree); <work folder>/<gate folder>/main-resolved.patch, `git diff --no-renames --binary` from the base
# tree to it; verify_port.py <primary checkout> <that patch>, its whole output in <work folder>/<gate folder>/verify-main-resolved.log
# — the patch and the log removed first, so an earlier one never stands in.
# The line is appended only when all six hold, else exit 1 with each failed one printed: (1) the log's «summary:» line says «added
# lines missing 0/<n>» — or it says m/<n> and the note maps each of the m (the map by note, Mohammad 2026-11-14): verify_port.py runs
# with VERIFY_PORT_ALL=1, so the log lists every missing line whole under its file, and for each the note holds a line
# «missing: <file>: <the line> => <what replaced it>», the replacement not blank; (2) no line of it says «MISSING file»; (3) none says «should be deleted but exists»; (4) no file the patch
# names that exists in the primary checkout (read from disk, untracked ones included) holds a line that starts a conflict marker —
# «<<<<<<<», «>>>>>>>» or «|||||||», alone or before a space — and every one of them could be read; (5) the note, resolved with its
# links, is a readable regular file inside <work folder>/<gate folder>/ (compared by path components); (6) the note says «resolved
# by hand» and holds the log's «summary:» line exactly.
# The line, appended to <work folder>/MAIN.jsonl: {"at", "gate", "paths", "conflicts", "markers": 0, "exit": 0, "resolved": "by hand",
# "note"} — paths the patch's path count, conflicts the stopped line's, note the note's path from the work folder; then «exit=0».
source "$(dirname "${BASH_SOURCE[0]}")/common.sh"
[ $# -eq 2 ] || { echo "usage: main_resolved.sh <gate folder, e.g. GATE121> <note file under <work folder>/<gate folder>/>  (env: PIPELINE_WORK and BAYAN_LANES, both optional)" >&2; exit 2; }
need_work
LANES=$(lanes_dir) || exit 2
GATE_NAME="$1"; NOTE="$2"; L="$LANES/$1"; S="$WORK_DIR/$1"; RECORD="$WORK_DIR/MAIN.jsonl"
PATCH="$S/main-resolved.patch"; LOG="$S/verify-main-resolved.log"
done_with() { echo "exit=$1"; exit "$1"; }
BASE=$(tr -d '\r\n' < "$S/base.tree" 2>/dev/null)
[ -n "$BASE" ] || { echo "no base tree: $S/base.tree is missing or empty (make_gate.sh writes it)"; done_with 2; }
[ -d "$L" ] || { echo "no gate $L"; done_with 2; }
G=$(merge_destination "$L") || done_with 2
MAIN_LOCK=$(merge_lock "$LANES" main); GATE_LOCK=$(merge_lock "$LANES" "$1")
take_lock "$MAIN_LOCK" "main_resolved.sh $1" 45 || { echo "merge lock of main not taken after 45 tries (held by $(cat "$MAIN_LOCK.owner" 2>/dev/null))"; done_with 1; }

# The gate's newest line of MAIN.jsonl, chosen as the lanes board chooses it (LanesBoardReader.MainMerge: the six fields of their type,
# a time without an offset taken as UTC, the newest time first, the later line on equal times): «none», «clean», «resolved» or
# «stopped <conflicts>».
NEWEST=$(python -I -c '
import datetime, json, re, sys
sys.stdout.reconfigure(encoding="utf-8")
ISO = re.compile(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d(\.\d{1,7})?(Z|[+-]\d\d:\d\d)?")
def count(o, k, low):
    v = o.get(k)
    return v if type(v) is int and low <= v <= 2**31 - 1 else None
try: rows = open(sys.argv[1], encoding="utf-8").read().splitlines()
except FileNotFoundError: rows = []
best = None
for i, raw in enumerate(rows):
    try: o = json.loads(raw)
    except ValueError: continue
    if type(o) is not dict or o.get("gate") != sys.argv[2] or not isinstance(o.get("at"), str) or not ISO.fullmatch(o["at"]): continue
    try: at = datetime.datetime.fromisoformat(o["at"].replace("Z", "+00:00"))
    except ValueError: continue
    if at.tzinfo is None: at = at.replace(tzinfo=datetime.timezone.utc)
    n = [count(o, k, 0) for k in ("paths", "conflicts", "markers")] + [count(o, "exit", -2**31)]
    if None in n: continue
    if best is None or (at, i) >= best[0]: best = ((at, i), o, n)
if best is None: print("none")
elif best[1].get("resolved") == "by hand": print("resolved")
elif best[2][3] == 0 and best[2][1] == 0 and best[2][2] == 0: print("clean")
else: print("stopped", best[2][1])' "$RECORD" "$GATE_NAME" 2>&1) || { echo "MAIN.jsonl could not be read: $NEWEST"; done_with 1; }
case "$NEWEST" in
  none) echo "MAIN.jsonl holds no line of $GATE_NAME: nothing to record"; done_with 2;;
  clean) echo "$GATE_NAME's newest line in MAIN.jsonl is clean: nothing to record"; done_with 2;;
  resolved) echo "$GATE_NAME's newest line in MAIN.jsonl is already resolved by hand: nothing to record"; done_with 2;;
  "stopped "*) CONFLICTS=${NEWEST#stopped };;
  *) echo "MAIN.jsonl could not be read: $NEWEST"; done_with 1;;
esac

rm -f "$PATCH" "$LOG" || { echo "the earlier $PATCH or $LOG could not be removed"; done_with 1; }
take_lock "$GATE_LOCK" "main_resolved.sh $1 source" 45 || { echo "merge lock of $1 not taken after 45 tries (held by $(cat "$GATE_LOCK.owner" 2>/dev/null))"; done_with 1; }
THEIRS=$(snapshot_tree "$L" "$S/idx-mr-$$-g"); rc=$?
release_lock "$GATE_LOCK"
[ $rc = 0 ] && [ -n "$THEIRS" ] || { echo "snapshot of $L failed (exit $rc)"; done_with 1; }
echo "base $BASE  gate $THEIRS"
# --no-textconv: Git for Windows' attributes would turn a .docx or a .pdf into its text in the patch (cut_worktree's reason).
git -c core.quotePath=false -C "$L" diff --no-renames --binary --no-textconv "$BASE" "$THEIRS" > "$PATCH"; rc=$?
[ $rc = 0 ] || { rm -f "$PATCH"; echo "git diff of $BASE and $THEIRS failed (exit $rc)"; done_with 1; }
PATHS_FILE="$S/main-resolved.paths"
git -c core.quotePath=false -C "$L" diff --no-renames --name-only -z "$BASE" "$THEIRS" > "$PATHS_FILE"; rc=$?
[ $rc = 0 ] || { rm -f "$PATHS_FILE"; echo "git diff --name-only of $BASE and $THEIRS failed (exit $rc)"; done_with 1; }
VERIFY_PORT_ALL=1 python -I "$PIPE_DIR/verify_port.py" "$G" "$PATCH" > "$LOG" 2>&1; rc=$?
[ $rc = 0 ] || { rm -f "$PATHS_FILE"; echo "verify_port.py failed (exit $rc): its output is in $LOG"; done_with 1; }

# The six conditions and the line: one reading, every failed condition printed, the line printed only when all six hold.
LINE=$(python -I -c '
import datetime, json, os, pathlib, re, sys
sys.stdout.reconfigure(encoding="utf-8")
primary, log, paths_file, note, gate_dir, work, gate, conflicts = sys.argv[1:9]
failed = []
try: text = open(log, encoding="utf-8", errors="replace").read().splitlines()
except OSError as e: text = []; failed.append("verify-main-resolved.log could not be read: %s" % e)
summaries = [l for l in text if l.startswith("summary: ")]
summary = summaries[-1] if summaries else ""
counted = re.match(r"summary: added lines missing (\d+)/\d+,", summary)
# every missing added line the log lists, with its file: «<patch>: <file>: m/n added lines missing, …» then «    - missing: <line>»
listed, current = [], None
for l in text:
    head = re.match(r"[^:]+: (.+): \d+/\d+ added lines missing, ", l)
    if head: current = head.group(1); continue
    if l.startswith("    - missing: ") and current is not None: listed.append((current, l[len("    - missing: "):]))
if any("MISSING file" in l for l in text): failed.append("(2) a file the gate added or changed is missing from the primary checkout")
if any("should be deleted but exists" in l for l in text): failed.append("(3) a file the gate deleted is still in the primary checkout")
MARKER = re.compile(rb"^(<<<<<<<|>>>>>>>|\|\|\|\|\|\|\|)( |$)")
with open(paths_file, "rb") as f: paths = [p.decode("utf-8") for p in f.read().split(b"\0") if p]
for p in paths:
    full = os.path.join(primary, p)
    if not os.path.isfile(full): continue
    try:
        with open(full, "rb") as f: lines = f.read().splitlines()
    except OSError as e: failed.append("(4) %s could not be read: %s" % (p, e)); continue
    if any(MARKER.match(l) for l in lines): failed.append("(4) %s holds a conflict marker line" % p)
def parts(path): return pathlib.PurePath(os.path.normcase(path)).parts
note_text = real_note = None
try: real_gate, real_note = os.path.realpath(gate_dir, strict=True), os.path.realpath(note, strict=True)
except OSError as e: failed.append("(5) the note %s or the gate folder %s could not be resolved: %s" % (note, gate_dir, e))
if real_note is not None:
    g, n = parts(real_gate), parts(real_note)
    if len(n) <= len(g) or n[:len(g)] != g or not os.path.isfile(real_note):
        failed.append("(5) the note %s is not a regular file inside %s" % (note, gate_dir))
    else:
        try: note_text = open(real_note, encoding="utf-8", errors="strict").read()
        except (OSError, UnicodeError) as e: failed.append("(5) the note %s could not be read: %s" % (note, e))
if not counted:
    failed.append("(1) the summary line does not say «added lines missing <m>/<n>»: «%s»" % summary)
elif int(counted.group(1)) > 0:
    if len(listed) != int(counted.group(1)):
        failed.append("(1) the log lists %d missing lines, its summary counts %s" % (len(listed), counted.group(1)))
    note_lines = [l.strip() for l in (note_text or "").splitlines()]
    for f, line in listed:
        head = "missing: %s: %s =>" % (f, line)
        if not any(n.startswith(head) and n[len(head):].strip() for n in note_lines):
            failed.append("(1) the note does not map the missing line «%s» of %s («missing: <file>: <the line> => <what replaced it>»)" % (line, f))
if note_text is not None:
    if "resolved by hand" not in note_text.lower(): failed.append("(6) the note does not say «resolved by hand»")
    if not summary or summary not in note_text: failed.append("(6) the note does not hold the log'"'"'s summary line «%s»" % summary)
if failed:
    for f in failed: print("FAILED " + f)
    sys.exit(1)
at = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
rel = os.path.relpath(real_note, os.path.realpath(work)).replace(os.sep, "/")
print(json.dumps({"at": at, "gate": gate, "paths": len(paths), "conflicts": int(conflicts), "markers": 0, "exit": 0, "resolved": "by hand", "note": rel}))
' "$G" "$LOG" "$PATHS_FILE" "$NOTE" "$S" "$WORK_DIR" "$GATE_NAME" "$CONFLICTS" 2>&1); rc=$?
rm -f "$PATHS_FILE"
[ $rc = 0 ] || { echo "$LINE"; echo "nothing recorded: the evidence does not hold"; done_with 1; }
printf '%s\n' "$LINE" >> "$RECORD" || { echo "the append to $RECORD failed"; done_with 1; }
echo "recorded: $LINE"
done_with 0

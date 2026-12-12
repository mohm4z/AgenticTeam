#!/bin/bash
# A merge-to-my-local-branch finished by hand, recorded for real (Lane 564 — a work item): bash main-resolved.check.sh [<tree>]
# main_resolved.sh, common.sh and verify_port.py of <tree> (by default the tree this check sits in) are copied into a scratch primary
# checkout under $PIPELINE_WORK/checks-work/main-resolved/ (a temporary folder when PIPELINE_WORK is not set) — main/, its lanes folder
# lanes/ holding one detached gate worktree per case, its work folder work/ with each gate's base.tree and MAIN.jsonl — and run there.
# A gate's changes are made in its worktree and «finished by hand» in main/ by copying them, the way Claude finishes a stopped merge;
# MAIN.jsonl's stopped lines are written by this check in merge_to_my_local_branch.sh's shape. The note a good case uses is written
# after a first run refused for the note alone, from the verification log that run left — the way Claude writes it from the log he read.
# Cases (a)–(j) of the spec (R1, R3, R4, R4a, A1–A4, B1, B2, C1, C3), and (k) the board's reading of a time without an offset (fix 1), and
# (l) the map by note (the lead, 2026-11-14).
# Nothing of <tree> or of any real checkout is written. One line per case, PASS or FAIL; exit 1 when any fails.
R="$(cd "${1:-$(dirname "$0")/../../..}" && pwd)" || exit 2
SCRATCH="${PIPELINE_WORK:-$(mktemp -d)}"; mkdir -p "$SCRATCH/checks-work" && W="$(cd "$SCRATCH/checks-work" && pwd)/main-resolved" || exit 2
rm -rf "$W"; mkdir -p "$W/main/tools/pipeline" "$W/lanes" "$W/work" "$W/fake"
M="$W/main"; LANES="$W/lanes"; WORK="$W/work"; K="$M/tools/pipeline"; REC="$WORK/MAIN.jsonl"
cp "$R/tools/pipeline/main_resolved.sh" "$R/tools/pipeline/common.sh" "$R/tools/pipeline/verify_port.py" "$K/" || { echo "FAIL setup — the kit could not be copied from $R"; exit 1; }
failed=0
ok() { echo "PASS $1"; }; ko() { echo "FAIL $1 — $2"; failed=1; }
run() { OUT=$(env KIT_LANES="$LANES" PIPELINE_WORK="$WORK" bash "$K/main_resolved.sh" "$@" 2>&1); RC=$?; OUT=${OUT//$'\r'/}; }
show() { echo "exit $RC «$(tr '\n' '|' <<<"$OUT" | sed "s|$W|<work>|g" | cut -c1-400)»"; }
count() { [ -f "$REC" ] && wc -l < "$REC" | tr -d ' ' || echo 0; }
sum() { [ -f "$REC" ] && md5sum < "$REC" | cut -d' ' -f1 || echo none; }
last() { [ "$(tail -n 1 <<<"$OUT")" = "exit=$1" ]; }
said() { grep -qF -- "$1" <<<"$OUT"; }
no_ok() { ! grep -qx 'exit=0' <<<"$OUT"; }
# resolved_line <n>: the n-th line of MAIN.jsonl as «gate paths conflicts markers exit resolved note», or «bad: …» when it is not the
# eight fields of R4, each of its type
resolved_line() { python -I -c '
import json, re, sys
rows = open(sys.argv[1], encoding="utf-8").read().splitlines()
n = int(sys.argv[2]); n = len(rows) + 1 + n if n < 0 else n
if not 1 <= n <= len(rows): print("bad: no line %d of %d" % (n, len(rows))); sys.exit()
o = json.loads(rows[n - 1])
ints = all(type(o.get(k)) is int and o[k] >= 0 for k in ("paths", "conflicts", "markers", "exit"))
if sorted(o) != ["at", "conflicts", "exit", "gate", "markers", "note", "paths", "resolved"] or not ints or not re.fullmatch(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ", str(o.get("at"))):
    print("bad: " + rows[n - 1]); sys.exit()
print(o["gate"], o["paths"], o["conflicts"], o["markers"], o["exit"], o["resolved"], o["note"])' "$REC" "$1" 2>&1; }
# stopped <gate> <conflicts> [<extra JSON fields>]: merge_to_my_local_branch.sh's line of a run that stopped, now
stopped() { printf '{"at": "%s", "gate": "%s", "paths": 3, "conflicts": %d, "markers": 1, "exit": 1%s}\n' "$(date -u +%Y-%m-%dT%H:%M:%SZ)" "$1" "$2" "${3:+, $3}" >> "$REC"; }
# good_note <gate>: the note Claude writes after reading the verification log a run left
good_note() { printf 'Resolved by hand in the primary checkout.\n%s\n' "$(grep '^summary: ' "$WORK/$1/verify-main-resolved.log" | tr -d '\r')" > "$WORK/$1/main-resolved.md"; }
bad_note() { printf 'Resolved by hand, the summary not copied yet.\n' > "$WORK/$1/main-resolved.md"; }
# prepare <gate>: a first run refused for its note alone leaves the log, and the good note is written from it
prepare() { bad_note "$1"; run "$1" "$WORK/$1/main-resolved.md"; good_note "$1"; }

# the scratch primary checkout: one folder of files per case, committed with git's plumbing only
export GIT_AUTHOR_NAME=kit-check GIT_AUTHOR_EMAIL=kit-check GIT_COMMITTER_NAME=kit-check GIT_COMMITTER_EMAIL=kit-check
git init -q "$M" && git -C "$M" config core.autocrlf false || { echo "FAIL setup — git init"; exit 1; }
for g in 2 3 4 5 6 7 8 9 10; do mkdir -p "$M/d$g"; printf 'one\ntwo\nthree\n' > "$M/d$g/keep.txt"; printf 'x\n' > "$M/d$g/gone.txt"; done
git -C "$M" add -A && git -C "$M" commit -q -m base || { echo "FAIL setup — the base commit"; exit 1; }
BASE=$(git -C "$M" rev-parse 'HEAD^{tree}')
# gate <n>: GATE<n>, a detached worktree of main's HEAD in the lanes folder, its base.tree in the work folder
gate() { git -C "$M" worktree add -q --detach "$LANES/GATE$1" HEAD >/dev/null 2>&1 && mkdir -p "$WORK/GATE$1" && echo "$BASE" > "$WORK/GATE$1/base.tree"; }
# the usual gate: one line added to keep.txt and a new file of two lines — then the same, by hand, in main/
usual() { local G="$LANES/GATE$1" d="d$1"; printf 'one\ntwo\nthree\nfour (gate)\n' > "$G/$d/keep.txt"; printf 'added\nby the gate\n' > "$G/$d/new.txt"
  cp "$G/$d/keep.txt" "$G/$d/new.txt" "$M/$d/"; }

# (a) R1: a clean newest line, no line at all, no base.tree, and a wrong count of arguments are refused, exit 2, nothing written
gate 1 && mkdir -p "$M/d1"
printf '{"at": "%s", "gate": "GATE1", "paths": 2, "conflicts": 0, "markers": 0, "exit": 0}\n' "$(date -u +%Y-%m-%dT%H:%M:%SZ)" >> "$REC"
before=$(sum); printf 'resolved by hand\n' > "$WORK/GATE1/main-resolved.md"
run GATE1 "$WORK/GATE1/main-resolved.md"
[ $RC = 2 ] && last 2 && said "is clean" && [ "$(sum)" = "$before" ] && [ ! -e "$WORK/GATE1/main-resolved.patch" ] \
  && ok "(a) a gate whose newest MAIN.jsonl line is clean is refused, exit 2, MAIN.jsonl unchanged and no patch written" || ko "(a)" "$(show)"
gate 11; run GATE11 "$WORK/GATE11/x.md"
[ $RC = 2 ] && said "holds no line of GATE11" && [ "$(sum)" = "$before" ] && ok "(a) a gate MAIN.jsonl has no line of is refused, exit 2" || ko "(a) no line" "$(show)"
mkdir -p "$WORK/GATE12"; git -C "$M" worktree add -q --detach "$LANES/GATE12" HEAD >/dev/null 2>&1; stopped GATE12 1; before=$(sum)
run GATE12 "$WORK/GATE12/x.md"
[ $RC = 2 ] && said "no base tree" && [ "$(sum)" = "$before" ] && ok "(a) a gate with no base.tree is refused, exit 2, nothing appended" || ko "(a) no base.tree" "$(show)"
run GATE12; RC1=$RC; run GATE12 a b; RC2=$RC
[ $RC1 = 2 ] && [ $RC2 = 2 ] && [ "$(sum)" = "$before" ] && ok "(a) one or three arguments are refused, exit 2, nothing appended" || ko "(a) arguments" "one: $RC1, three: $RC2"

# (b), (e), (j) R2–R4, B2, C3: a stopped run finished by hand — first refused for each bad note, then recorded with all eight fields
gate 2; usual 2; stopped GATE2 2
bad_note GATE2; before=$(sum); run GATE2 "$WORK/GATE2/main-resolved.md"
[ $RC = 1 ] && last 1 && said "(6) the note does not hold the log's summary line" && ! said "(5)" && [ "$(sum)" = "$before" ] && [ -s "$WORK/GATE2/verify-main-resolved.log" ] && [ -s "$WORK/GATE2/main-resolved.patch" ] \
  && ok "(e) a note without the log's summary line: exit 1 naming (6), MAIN.jsonl unchanged; the patch and the verification log are written" || ko "(e)" "$(show)"
SUMMARY=$(grep '^summary: ' "$WORK/GATE2/verify-main-resolved.log" | tr -d '\r')
printf 'Everything as it should be.\n%s\n' "$SUMMARY" > "$WORK/GATE2/no-word.md"; run GATE2 "$WORK/GATE2/no-word.md"
[ $RC = 1 ] && said "(6) the note does not say «resolved by hand»" && [ "$(sum)" = "$before" ] && ok "(e) B2: a note in the gate folder with the summary but not «resolved by hand»: exit 1 naming (6), unchanged" || ko "(e) no word" "$(show)"
printf 'Resolved by hand.\n%s\n' "$SUMMARY" > "$WORK/outside-note.md"; run GATE2 "$WORK/outside-note.md"
[ $RC = 1 ] && said "(5)" && [ "$(sum)" = "$before" ] && ok "(e) B2: a note in the work folder outside the gate's, holding both texts: exit 1 naming (5), unchanged" || ko "(e) outside" "$(show)"
run GATE2 "$WORK/GATE2/../outside-note.md"
[ $RC = 1 ] && said "(5)" && [ "$(sum)" = "$before" ] && ok "(j) C3: <gate>/../outside-note.md is outside once resolved: exit 1 naming (5), unchanged" || ko "(j) dot-dot" "$(show)"
mkdir -p "$WORK/GATE2x"; printf 'Resolved by hand.\n%s\n' "$SUMMARY" > "$WORK/GATE2x/main-resolved.md"; run GATE2 "$WORK/GATE2x/main-resolved.md"
[ $RC = 1 ] && said "(5)" && [ "$(sum)" = "$before" ] && ok "(j) C3: a sibling folder whose name starts with the gate's (GATE2x) is outside: exit 1 naming (5), unchanged" || ko "(j) sibling" "$(show)"
good_note GATE2; lines=$(count); run GATE2 "$WORK/GATE2/main-resolved.md"
[ $RC = 0 ] && last 0 && [ "$(count)" = $((lines + 1)) ] && [ "$(resolved_line -1)" = "GATE2 2 2 0 0 by hand GATE2/main-resolved.md" ] \
  && ok "(b) a stopped run (conflicts 2) finished by hand, every added line present, a good note directly in the gate folder: exit=0 and one line of eight fields — GATE2, paths 2, conflicts 2, markers 0, exit 0, resolved by hand, note GATE2/main-resolved.md" \
  || ko "(b)" "$(show); line «$(resolved_line -1)»"

# (f) R1, A2: a second run after (b) is refused; two runs started together on a fresh stopped gate — one records, the other is refused
before=$(sum); run GATE2 "$WORK/GATE2/main-resolved.md"
[ $RC = 2 ] && said "already resolved by hand" && [ "$(sum)" = "$before" ] && ok "(f) a second run after (b) is refused, exit 2, MAIN.jsonl unchanged" || ko "(f)" "$(show)"
gate 6; usual 6; stopped GATE6 1; prepare GATE6; lines=$(count)
env KIT_LANES="$LANES" PIPELINE_WORK="$WORK" bash "$K/main_resolved.sh" GATE6 "$WORK/GATE6/main-resolved.md" > "$W/f1.log" 2>&1 & P1=$!
env KIT_LANES="$LANES" PIPELINE_WORK="$WORK" bash "$K/main_resolved.sh" GATE6 "$WORK/GATE6/main-resolved.md" > "$W/f2.log" 2>&1 & P2=$!
wait $P1; R1=$?; wait $P2; R2=$?
[ "$(printf '%s\n' $R1 $R2 | sort | tr '\n' ' ')" = "0 2 " ] && [ "$(count)" = $((lines + 1)) ] && [ "$(resolved_line -1 | cut -d' ' -f1-3)" = "GATE6 2 1" ] \
  && ok "(f) A2: two runs started together on one stopped gate with good evidence: exactly one exits 0 and the other 2 (it read the newest line once it held the lock), and MAIN.jsonl gains exactly one line" \
  || ko "(f) together" "exits $R1 and $R2; lines $lines → $(count); «$(tr '\n' '|' < "$W/f1.log" | cut -c1-200)» «$(tr '\n' '|' < "$W/f2.log" | cut -c1-200)»"

# (c) R3 (1), B2: an added line missing from main/, and a gate-added empty file missing from main/ (summary 0/0)
gate 3; usual 3; printf 'one\ntwo\nthree\n' > "$M/d3/keep.txt"; stopped GATE3 1; prepare GATE3; before=$(sum); run GATE3 "$WORK/GATE3/main-resolved.md"
[ $RC = 1 ] && no_ok && said "(1) the note does not map the missing line «four (gate)» of d3/keep.txt" && grep -q 'missing 1/3' "$WORK/GATE3/verify-main-resolved.log" && [ "$(sum)" = "$before" ] \
  && ok "(c) one added line removed from the primary checkout, the note mapping none: exit 1 naming (1) — missing 1/3 — and MAIN.jsonl unchanged" || ko "(c)" "$(show)"
# (l) the map by note (the lead, 2026-11-14): a mapping with nothing after «=>», or under another file, is no mapping; the line mapped
# to what replaced it is recorded
printf 'missing: d3/keep.txt: four (gate) =>   \n' >> "$WORK/GATE3/main-resolved.md"; run GATE3 "$WORK/GATE3/main-resolved.md"
[ $RC = 1 ] && said "(1) the note does not map the missing line «four (gate)»" && [ "$(sum)" = "$before" ] \
  && ok "(l) a mapping whose replacement is blank: exit 1 naming (1), MAIN.jsonl unchanged" || ko "(l) blank" "$(show)"
printf 'missing: d3/other.txt: four (gate) => four, kept elsewhere\n' >> "$WORK/GATE3/main-resolved.md"; run GATE3 "$WORK/GATE3/main-resolved.md"
[ $RC = 1 ] && said "(1) the note does not map the missing line «four (gate)»" && [ "$(sum)" = "$before" ] \
  && ok "(l) the line mapped under another file: exit 1 naming (1), MAIN.jsonl unchanged" || ko "(l) other file" "$(show)"
printf 'missing: d3/keep.txt: four (gate) => dropped on purpose: three is the last line now\n' >> "$WORK/GATE3/main-resolved.md"; lines=$(count); run GATE3 "$WORK/GATE3/main-resolved.md"
[ $RC = 0 ] && [ "$(count)" = $((lines + 1)) ] && [ "$(resolved_line -1 | cut -d' ' -f1-6)" = "GATE3 2 1 0 0 by" ] \
  && ok "(l) the one missing line mapped to what replaced it: exit 0, one by-hand line, paths 2, conflicts 1" || ko "(l) mapped" "$(show); line «$(resolved_line -1)»"
gate 4; : > "$LANES/GATE4/d4/empty.txt"; stopped GATE4 1; prepare GATE4; before=$(sum); run GATE4 "$WORK/GATE4/main-resolved.md"
[ $RC = 1 ] && no_ok && said "(2) a file the gate added or changed is missing" && ! said "(1)" && ! said "(6)" && grep -q 'missing 0/0' "$WORK/GATE4/verify-main-resolved.log" && [ "$(sum)" = "$before" ] \
  && ok "(c) B2: a gate-added empty file missing from the primary checkout (summary 0/0, a good note): exit 1 naming (2) alone, unchanged" || ko "(c) empty" "$(show)"

# (d) R3 (4), A1: each of three marker lines, once in a tracked and once in an untracked gate path of main/
gate 5; usual 5; stopped GATE5 1; prepare GATE5
for marker in '<<<<<<< HEAD' '>>>>>>> gate' '||||||| base'; do
  for f in keep.txt new.txt; do
    cp "$M/d5/$f" "$W/keep-aside"; printf '%s\n' "$marker" >> "$M/d5/$f"; before=$(sum); run GATE5 "$WORK/GATE5/main-resolved.md"
    kind="a tracked"; [ "$f" = new.txt ] && kind="an untracked"
    [ $RC = 1 ] && no_ok && said "(4) d5/$f holds a conflict marker line" && [ "$(sum)" = "$before" ] \
      && ok "(d) «$marker» left in $kind gate path (d5/$f): exit 1 naming (4), MAIN.jsonl unchanged" || ko "(d) $marker $kind" "$(show)"
    cp "$W/keep-aside" "$M/d5/$f"
  done
done

# (g) R3 (3): a file the gate deleted still in main/; A4: a gate that only deletes, the file gone from main/ too — 0/0, recorded
gate 7; rm "$LANES/GATE7/d7/gone.txt"; stopped GATE7 1; prepare GATE7; before=$(sum); run GATE7 "$WORK/GATE7/main-resolved.md"
[ $RC = 1 ] && no_ok && said "(3) a file the gate deleted is still in the primary checkout" && [ "$(sum)" = "$before" ] \
  && ok "(g) a gate-deleted file still in the primary checkout: exit 1 naming (3), MAIN.jsonl unchanged" || ko "(g)" "$(show)"
gate 8; rm "$LANES/GATE8/d8/gone.txt" "$M/d8/gone.txt"; stopped GATE8 1; prepare GATE8; lines=$(count); run GATE8 "$WORK/GATE8/main-resolved.md"
[ $RC = 0 ] && grep -q 'missing 0/0' "$WORK/GATE8/verify-main-resolved.log" && [ "$(count)" = $((lines + 1)) ] && [ "$(resolved_line -1 | cut -d' ' -f1-5)" = "GATE8 1 1 0 0" ] \
  && ok "(b) A4: a deletion-only gate whose file is gone from the primary checkout (summary 0/0, a good note): exit 0, one line, paths 1" || ko "(b) deletion" "$(show)"

# (h) C1: a stopped newest line whose «resolved» is not the string «by hand» does not stop the finish from being recorded
gate 9; usual 9
for value in '"other"' false null 0 '{}' '[]'; do
  stopped GATE9 1 "\"resolved\": $value"
  [ -s "$WORK/GATE9/main-resolved.md" ] || prepare GATE9
  lines=$(count); run GATE9 "$WORK/GATE9/main-resolved.md"
  [ $RC = 0 ] && [ "$(count)" = $((lines + 1)) ] && [ "$(resolved_line -1 | cut -d' ' -f1,6-8)" = "GATE9 by hand GATE9/main-resolved.md" ] \
    && ok "(h) a stopped newest line with «resolved»: $value — recorded, exit 0, one by-hand line" || ko "(h) $value" "$(show)"
done

# (b) B1: the snapshot, git diff and verify_port.py must each exit 0 — an earlier patch and log never stand in
gate 10; usual 10; stopped GATE10 1; prepare GATE10
printf '#!/bin/bash\nfor a in "$@"; do [ "$a" = read-tree ] && exit 1; done\nexec "%s" "$@"\n' "$(command -v git)" > "$W/fake/git"; chmod +x "$W/fake/git"
before=$(sum); OUT=$(env PATH="$W/fake:$PATH" KIT_LANES="$LANES" PIPELINE_WORK="$WORK" bash "$K/main_resolved.sh" GATE10 "$WORK/GATE10/main-resolved.md" 2>&1); RC=$?; OUT=${OUT//$'\r'/}
[ $RC = 1 ] && no_ok && said "snapshot of" && [ "$(sum)" = "$before" ] && [ ! -e "$WORK/GATE10/verify-main-resolved.log" ] && [ ! -e "$WORK/GATE10/main-resolved.patch" ] \
  && ok "(b) B1: a snapshot that fails: exit 1 naming it, no exit=0, MAIN.jsonl byte for byte unchanged, the earlier patch and log removed" || ko "(b) snapshot" "$(show)"
prepare GATE10; cp "$WORK/GATE10/base.tree" "$W/base-aside"; echo 0123456789abcdef0123456789abcdef01234567 > "$WORK/GATE10/base.tree"
before=$(sum); run GATE10 "$WORK/GATE10/main-resolved.md"
[ $RC = 1 ] && no_ok && said "git diff of" && [ "$(sum)" = "$before" ] && [ ! -e "$WORK/GATE10/verify-main-resolved.log" ] \
  && ok "(b) B1: a base.tree naming no tree (git diff fails): exit 1 naming it, no exit=0, MAIN.jsonl byte for byte unchanged" || ko "(b) diff" "$(show)"
cp "$W/base-aside" "$WORK/GATE10/base.tree"; prepare GATE10; cp "$K/verify_port.py" "$W/verify-aside"
printf 'import sys\nprint("summary: added lines missing 0/2, removed lines still present 0/0")\nsys.exit(3)\n' > "$K/verify_port.py"
before=$(sum); run GATE10 "$WORK/GATE10/main-resolved.md"
[ $RC = 1 ] && no_ok && said "verify_port.py failed (exit 3)" && [ "$(sum)" = "$before" ] \
  && ok "(b) B1: a verifier that prints an acceptable summary and exits 3: exit 1 naming it, no exit=0, MAIN.jsonl byte for byte unchanged" || ko "(b) verifier" "$(show)"
cp "$W/verify-aside" "$K/verify_port.py"

# (k) the newest line is chosen as the board chooses it: a time without an offset is UTC (GregorianDates.TryParseIsoInstant), so an
# older clean «Z» line never hides a newer stopped line written without an offset and with seven fraction digits
gate 13; mkdir -p "$LANES/GATE13/d13" "$M/d13"; printf 'added\nby the gate\n' > "$LANES/GATE13/d13/new.txt"; cp "$LANES/GATE13/d13/new.txt" "$M/d13/"
printf '{"at": "2026-01-01T00:00:00Z", "gate": "GATE13", "paths": 1, "conflicts": 0, "markers": 0, "exit": 0}\n' >> "$REC"
printf '{"at": "%s.1234567", "gate": "GATE13", "paths": 1, "conflicts": 3, "markers": 1, "exit": 1}\n' "$(date -u +%Y-%m-%dT%H:%M:%S)" >> "$REC"
prepare GATE13; lines=$(count); run GATE13 "$WORK/GATE13/main-resolved.md"
[ $RC = 0 ] && [ "$(count)" = $((lines + 1)) ] && [ "$(resolved_line -1 | cut -d' ' -f1-3)" = "GATE13 1 3" ] \
  && ok "(k) a newer stopped line whose time has no offset (UTC, as the board reads it) is the newest over an older clean «Z» line: recorded, exit 0, conflicts 3" \
  || ko "(k) no offset" "$(show)"

[ -z "$(ls "$LANES" | grep lock)" ] && ok "no lock is left in the lanes folder" || ko "locks" "$(ls "$LANES" | grep lock | tr '\n' ' ')"
for g in "$LANES"/GATE*; do git -C "$M" worktree remove --force "$g" >/dev/null 2>&1; done
exit $failed

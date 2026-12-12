#!/bin/bash
# The kit's check of the main-branch sync, run for real (Lane 362, a work item): bash main-sync.check.sh <tree>
# main_sync.sh, common.sh, lane_state.py and the scripts it meets (make_gate.sh, cut_lane.sh, port_locked.sh, port_lane.sh,
# merge_to_my_local_branch.sh, branch_cut.sh) of <tree> are copied into a scratch repository under $PIPELINE_WORK/checks-work/main-sync/ — a
# primary checkout main/ on CRs/the change request, a bare origin.git whose main this check moves, a lanes folder lanes/ and a work folder work/,
# the way kit-flow.check.sh builds them — and run there. Nothing of <tree> or of any real checkout is written, nothing is pushed,
# and nothing reaches the network: origin is a folder. Commits are made with git's plumbing (identity from the four GIT_* variables).
# The bounds are shortened through main_sync.sh's seams: MAIN_SYNC_POLL=1, and a 2-second stand-in for the 180 minutes where a case
# waits them out. T1–T7 and T10–T13 are the spec's (T8 is in lane-state.check.py, T9 and T12's run in lane-run-handed.check.mjs).
# One line per case, PASS or FAIL; exit 1 when any fails.
: "${PIPELINE_WORK:?PIPELINE_WORK is not set: the checks keep their scratch folders under it}"
R="$(cd "$1" && pwd)"; mkdir -p "$PIPELINE_WORK/checks-work" && W="$(cd "$PIPELINE_WORK/checks-work" && pwd)/main-sync"
unlink_packages() { local j; for j in "$W"/lanes/*/frontend/project-web/node_modules; do [ -e "$j" ] && cmd //c rmdir "$(cygpath -w "$j")" >/dev/null 2>&1; done; }
unlink_packages
rm -rf "$W"; mkdir -p "$W/main/tools/pipeline" "$W/main/frontend/project-web/node_modules/vitest" "$W/lanes" "$W/work" "$W/bare/tools/pipeline"
M="$W/main"; O="$W/origin.git"; LANES="$W/lanes"; WORK="$W/work"; K="$M/tools/pipeline"; HOLD="$WORK/main-sync.hold"; SYNC="$WORK/main-sync"
export KIT_BOARDS="${KIT_BOARDS:-bash $R/tools/pipeline/checks/stub-boards.sh}"
export GIT_AUTHOR_NAME=kit-check GIT_AUTHOR_EMAIL=kit-check GIT_COMMITTER_NAME=kit-check GIT_COMMITTER_EMAIL=kit-check
failed=0
ok() { echo "PASS $1"; }; ko() { echo "FAIL $1 — $2"; failed=1; }
KIT=(main_sync.sh common.sh lane_state.py make_gate.sh cut_lane.sh port_locked.sh port_lane.sh merge_to_my_local_branch.sh branch_cut.sh)
for f in "${KIT[@]}"; do [ -f "$R/tools/pipeline/$f" ] && cp "$R/tools/pipeline/$f" "$K/"; done
# ms <arguments>: main_sync.sh of the scratch kit, OUT and RC; start_ms <log> <arguments>: the same in the background (PID)
ENVS=(KIT_LANES="$LANES" PIPELINE_WORK="$WORK" MAIN_SYNC_POLL=1)
# Each runs from the scratch checkout: home_checkout reads the calling folder's branch first, so a run from a sprint or task
# checkout would sync that real checkout instead of the scratch one.
ms() { OUT=$(cd "$M" && env "${ENVS[@]}" "${XENV[@]}" bash "$K/main_sync.sh" "$@" 2>&1); RC=$?; OUT=${OUT//$'\r'/}; }
kit() { OUT=$(cd "$M" && env "${ENVS[@]}" "${XENV[@]}" bash "$K/$1" "${@:2}" 2>&1); RC=$?; OUT=${OUT//$'\r'/}; }
start_kit() { (cd "$M" && exec env "${ENVS[@]}" "${XENV[@]}" bash "$K/$2" "${@:3}") > "$1" 2>&1 & PID=$!; }
ended() { wait "$PID"; RC=$?; OUT=$(tr -d '\r' < "$1"); }
show() { echo "exit $RC «$(tr '\n' '|' <<<"$OUT" | sed "s|$W|<w>|g" | cut -c1-500)»"; }
XENV=()
# a work item: a case that asserts what a background run has NOT done yet first waits for a positive witness that the run is in the
# window it means — never a fixed pause, which under load passes before the run got there (or fails before it got out).
# poll_until <seconds> <command…>: the command tried every 0.2 s until it succeeds, 1 past the deadline
poll_until() { local end=$((SECONDS + $1)); shift; until "$@"; do [ $SECONDS -ge $end ] && return 1; sleep 0.2; done; }
ended_early() { ! kill -0 "$PID" 2>/dev/null; }   # the background run is gone: no witness can come any more
# at_admission <log> <script> <arguments>: start_kit with common.sh's ADMISSION_WAIT_SEEN seam, then the wait until enter_admission
# made its first refused try (at_lock=yes) or the run ended. A process tree read from /proc is no witness on Git for Windows: a child
# exec'd there is not listed under its parent (seen 2026-12-03, every run «not seen»).
at_admission() {
  local seen="$W/admission-wait.seen"; rm -f "$seen"; at_lock=""
  XENV=(ADMISSION_WAIT_SEEN="$seen"); start_kit "$@"; XENV=()
  poll_until 120 eval '[ -f "$seen" ] || ended_early'; [ -f "$seen" ] && at_lock=yes
}
state() { python -I "$K/lane_state.py" "$(cygpath -m "$WORK/$1")" "${@:2}"; }
head_of() { git -C "$M" rev-parse HEAD; }
tree_now() { bash -c 'source "$1/common.sh"; snapshot_tree "$2" "$3"' _ "$K" "$1" "$W/idx-probe"; }
sums() { (cd "$1" && cksum "${@:2}" 2>&1 | tr '\n' ' '); }
# mk <repository> <parent, or nothing> <message> <path> <text>…: a commit — the parent's tree with each path given its text
mk() {
  local repo="$1" parent="$2" msg="$3" idx="$W/idx-mk" blob tree; shift 3; rm -f "$idx"
  if [ -n "$parent" ]; then GIT_INDEX_FILE="$idx" git -C "$repo" read-tree "$parent"; fi
  while [ $# -ge 2 ]; do
    blob=$(printf '%b' "$2" | git -C "$repo" hash-object -w --stdin); GIT_INDEX_FILE="$idx" git -C "$repo" update-index --add --cacheinfo "100644,$blob,$1"; shift 2
  done
  tree=$(GIT_INDEX_FILE="$idx" git -C "$repo" write-tree); rm -f "$idx"
  git -C "$repo" commit-tree "$tree" ${parent:+-p "$parent"} -m "$msg"
}
# on_main <path> <text>…: one more commit on origin's main
on_main() { local c; c=$(mk "$O" "$(git -C "$O" rev-parse refs/heads/main)" "main: $1" "$@") && git -C "$O" update-ref refs/heads/main "$c"; }
put() { mkdir -p "$(dirname "$M/$1")"; printf '%b' "$2" > "$M/$1"; }
clean_hold() { rm -f "$HOLD"; }
# lane <n> [old]: a lane folder of the work folder with its run file (the wait step in it unless «old»), cut from GATE7
lane_folder() {
  mkdir -p "$WORK/L$1/logs"
  if [ "$2" = old ]; then printf "const GATE_NAME = 'GATE7' // SET\nconst x = 'no wait step'\n" > "$WORK/L$1/workflow.js"
  else printf "const GATE_NAME = 'GATE7' // SET\nconst x = \`bash \"\${PIPE}/main_sync.sh\" wait L\${N}\`\n" > "$WORK/L$1/workflow.js"; fi
}
coded() { lane_folder "$1" "$2"; echo x > "$WORK/L$1/logs/private-git-r0.md"; echo x > "$WORK/L$1/logs/code-r0.md"; state "L$1" done private-git 0 '{}' >/dev/null 2>&1; state "L$1" done code 0 >/dev/null 2>&1; }

# ---- the scratch repository: c1 on CRs/the change request, origin's main at c1
git init -q "$M" && git -C "$M" config core.autocrlf false || { echo "FAIL setup — git init"; exit 1; }
printf 'node_modules/\n' > "$M/.gitignore"; put a.txt 'a1\na2\na3\na4\na5\n'; put f.txt 'f1\nf2\nf3\nf4\nf5\n'; put keep.txt 'k1\nk2\n'; put c.txt 'c1\nc2\n'; put d.txt 'd1\nd2\n'
put docs/DATA-DICTIONARY.md 'dict1\ndict2\n'; put frontend/project-web/vite.config.ts 'export default {}\n'; printf 'module.exports = {}\n' > "$M/frontend/project-web/node_modules/vitest/index.js"
files=(.gitignore a.txt f.txt keep.txt c.txt d.txt docs/DATA-DICTIONARY.md frontend/project-web/vite.config.ts); for f in "${KIT[@]}"; do [ -f "$K/$f" ] && files+=("tools/pipeline/$f"); done
GIT_INDEX_FILE="$W/idx0" git -C "$M" update-index --add -- "${files[@]}" && c1=$(git -C "$M" commit-tree "$(GIT_INDEX_FILE="$W/idx0" git -C "$M" write-tree)" -m base) && rm -f "$W/idx0" \
  && git -C "$M" update-ref refs/heads/CRs/the change request "$c1" && git -C "$M" symbolic-ref HEAD refs/heads/CRs/the change request && git -C "$M" read-tree HEAD && git -C "$M" update-index -q --refresh \
  && git clone -q --bare "$M" "$O" && git -C "$O" update-ref refs/heads/main "$c1" && git -C "$M" remote add origin "$O" \
  || { echo "FAIL setup — the scratch repository could not be built"; exit 1; }
[ -z "$(git -C "$M" status --porcelain)" ] || { echo "FAIL setup — the scratch checkout is not clean: $(git -C "$M" status --porcelain | tr '\n' '|')"; exit 1; }
[ -f "$K/main_sync.sh" ] || { echo "FAIL T1 — $R/tools/pipeline holds no main_sync.sh: the check of the branch behind origin/main has nothing to run"; echo "1 check(s) failed"; exit 1; }

# ---- T1 check
ms check L8; first="$OUT $RC $([ -f "$HOLD" ] && echo hold)"
on_main a.txt 'a1 (main)\na2\na3\na4\na5\n'; on_main new.txt 'from main\n'
before=$(head_of); ms check L8; behind="$OUT $RC"; line=$(cat "$HOLD" 2>/dev/null)
ms check L9; again="$OUT"; line2=$(cat "$HOLD" 2>/dev/null)
[ "$first" = "MAIN OK 0 " ] && [ "$behind" = "MAIN BEHIND 2 0" ] && grep -qE '^[0-9T:-]+Z behind=2 by=L8$' <<<"$line" && [ "$again" = "MAIN BEHIND 2" ] && [ "$line2" = "$line" ] && [ "$(head_of)" = "$before" ] && [ -z "$(git -C "$M" status --porcelain)" ] \
  && ok "T1a check: MAIN OK at 0 with no hold; after two commits on origin's main MAIN BEHIND 2 and the hold «<time> behind=2 by=L8»; a second check keeps the first line; HEAD and the checkout untouched" \
  || ko T1a "first «$first», behind «$behind», hold «$line» then «$line2», again «$again»"
clean_hold
M2="$W/bare"; git init -q "$M2" && cp "$K"/*.sh "$K"/*.py "$M2/tools/pipeline/" && mkdir -p "$W/lanes2" "$W/work2/L8"
u=$(cd "$M2" && env KIT_LANES="$W/lanes2" PIPELINE_WORK="$W/work2" bash "$M2/tools/pipeline/main_sync.sh" check L8 2>&1); urc=$?
[ "$u" = "MAIN UNKNOWN no origin" ] && [ $urc = 0 ] && [ ! -e "$W/work2/main-sync.hold" ] && grep -q 'WARNING MAIN UNKNOWN no origin — the lane goes on' "$W/work2/L8/logs/check-status.log" && [ "$(grep -c . "$W/work2/L8/logs/check-status.log")" = 1 ] && [ -z "$(git -C "$M2" status --porcelain -- . ':!tools' 2>/dev/null)" ] \
  && ok "T1b check with no origin: MAIN UNKNOWN no origin, exit 0, no hold, one warning in the lane's logs/check-status.log, nothing else written" || ko T1b "«$u» exit $urc log «$(cat "$W/work2/L8/logs/check-status.log" 2>/dev/null)»"

# ---- T2 wait
coded 8
ms wait L8 verify 0; go="$OUT"; mark=$([ -f "$WORK/L8/logs/verify-r0.stage.running" ] && echo marked)
ms wait L8 hunt 0; replan="$OUT"
[ "$go" = "GO verify 0" ] && [ "$mark" = marked ] && grep -q '^REPLAN {"next": "verify", "round": 0' <<<"$replan" && [ ! -f "$WORK/L8/logs/hunt-r0.stage.running" ] \
  && ok "T2a wait with no hold: GO at once and the stage's marker written; a stage the state does not give: REPLAN with the state's JSON, no marker" || ko T2a "go «$go» $mark replan «$replan»"
# a work item (W1): the admission writes the stage's start — a «started» line with the stage and its round, the marker standing beside it
started_line=$(tail -n 1 "$WORK/L8/STATE.jsonl")
python -I -c 'import json, sys; l = json.loads(sys.argv[1]); sys.exit(0 if l["stage"] == "started" and l["data"] == {"stage": "verify", "round": 0} and l["round"] == 0 else 1)' "$started_line" && [ "$mark" = marked ]   && ok "W1b wait L8 verify 0 admits the stage: the marker exists and the state's last line is «started» with {stage: verify, round: 0}" || ko W1b "last line «$started_line» marker «$mark»"
# W1 (the spec's case): lane 5 whose private-git is done, the hold absent — wait L5 code 0 admits code r0 and writes its start
lane_folder 5; echo x > "$WORK/L5/logs/private-git-r0.md"; state L5 done private-git 0 '{}' >/dev/null 2>&1
ms wait L5 code 0; go5="$OUT"; mark5=$([ -f "$WORK/L5/logs/code-r0.stage.running" ] && echo marked); started5=$(tail -n 1 "$WORK/L5/STATE.jsonl")
[ "$go5" = "GO code 0" ] && [ "$mark5" = marked ] && python -I -c 'import json, sys; l = json.loads(sys.argv[1]); sys.exit(0 if l["stage"] == "started" and l["data"] == {"stage": "code", "round": 0} and l["round"] == 0 else 1)' "$started5" \
  && ok "W1 wait L5 code 0 admits the stage: GO code 0, the marker exists and the state's last line is «started» with {stage: code, round: 0}" || ko W1 "out «$go5» marker «$mark5» last line «$started5»"
# W2: what the tool says while the start is written — a failure, the queue — reaches the caller; the admission stands and GO is still the last line
lane_folder 6; echo x > "$WORK/L6/logs/private-git-r0.md"; state L6 done private-git 0 '{}' >/dev/null 2>&1
XENV=(BOARDS_EXIT=1); ms wait L6 code 0; said6="$OUT"; XENV=()
[ "$(tail -n 1 <<<"$said6")" = "GO code 0" ] && grep -qF "stand-in: Azure DevOps refused it" <<<"$said6" && grep -qF "Boards lane: exit 1; the step goes on" <<<"$said6" && [ -f "$WORK/L6/logs/code-r0.stage.running" ] \
  && ok "W2 with the tool failing on the start's write, wait shows what the tool said, the admission stands and its last line is GO code 0" || ko W2 "out «$(tr '\n' '|' <<<"$said6")»"
rm -rf "$WORK/L5" "$WORK/L6"   # W1's and W2's lanes stay admitted and never end: gone before the run's cases, which wait for every running stage
echo x > "$WORK/L8/logs/verify-r0.md"; state L8 done verify 0 '{"verdict": "matches"}' >/dev/null 2>&1
[ ! -f "$WORK/L8/logs/verify-r0.stage.running" ] && ok "T2b the stage's line (lane_state.py done) removes its marker" || ko T2b "the marker is still there"
# a work item: the REPLAN line a waiting stage's agent relays is the brief state — a verify's texts never travel in it
coded 41; echo x > "$WORK/L41/logs/verify-r0.md"
state L41 done verify 0 '{"verdict": "does-not-match", "discrepancies": [{"severity": "blocking", "found": "REPLAN full-read marker", "claim": "x"}]}' >/dev/null 2>&1
full41=$(state L41 read); brief41=$(state L41 read --brief)
ms wait L41 verify 0; replan41="$OUT"
same41=$(python -I -c 'import json, sys
full, brief, replan = json.loads(sys.argv[1]), json.loads(sys.argv[2]), json.loads(sys.argv[3].split("REPLAN ", 1)[1])
print("same" if full["last"]["verify"]["data"]["discrepancies"][0].get("found") == "REPLAN full-read marker" and replan == brief and replan["last"]["verify"]["data"]["discrepancies"][0] == {"severity": "blocking"} else "differs")' "$full41" "$brief41" "$replan41" 2>&1)
[ "$same41" = same ] && ! grep -q 'full-read marker' <<<"$replan41" \
  && ok "T14a the REPLAN line a wait prints is lane_state.py read --brief of the lane: the full read holds the verify's «found», the line holds the severity alone" || ko T14a "«$same41» replan «$replan41»"
# A31, A35: a brief over 3,600 bytes is never relayed cut — the wait answers that the state was not read, exit 1, and the sentence is stderr's
coded 42; echo x > "$WORK/L42/logs/verify-r0.md"; echo x > "$WORK/L42/logs/hunt-r0.md"; echo x > "$WORK/L42/logs/refute-r0.md"
state L42 done verify 0 '{"verdict": "matches"}' >/dev/null 2>&1; state L42 done hunt 0 '{"seat": null}' >/dev/null 2>&1
state L42 done refute 0 "$(python -I -c 'import json; print(json.dumps({"items": [{"title": "t" * 200, "verdict": {"refuted": False, "inScope": True}} for _ in range(40)], "standing": True}))')" >/dev/null 2>&1
out42=$(env "${ENVS[@]}" bash "$K/main_sync.sh" wait L42 verify 0 2>"$W/t2d.err"); rc42=$?; out42=${out42//$'\r'/}
grep -qE '^the brief state is [0-9]+ bytes, over 3,600: the run is not given it$' "$W/t2d.err" && [ $rc42 = 1 ] && [ "$out42" = "the lane's state was not read" ] && ! grep -qE '^(GO|REPLAN)' <<<"$out42" \
  && ok "T14b a state whose brief is over 3,600 bytes: wait prints «the lane's state was not read» and exits 1, neither GO nor REPLAN, and the brief's own sentence reaches stderr" || ko T14b "exit $rc42 out «$out42» err «$(cat "$W/t2d.err")»"
echo "$(date -u +%FT%TZ) behind=1 by=L1" > "$HOLD"
rm -f "$WORK/L8/held"; start_kit "$W/w1.log" main_sync.sh wait L8 hunt 0
poll_until 120 eval '[ -f "$WORK/L8/held" ] || ended_early'   # the witness: wait wrote held, so it is inside the hold's window
held=$([ -f "$WORK/L8/held" ] && echo held); early=$([ -f "$WORK/L8/logs/hunt-r0.stage.running" ] && echo marked)
clean_hold; ended "$W/w1.log"
[ "$held" = held ] && [ -z "$early" ] && [ "$OUT" = $'RESUMED\nGO hunt 0' ] && [ ! -f "$WORK/L8/held" ] && [ -f "$WORK/L8/logs/hunt-r0.stage.running" ] \
  && ok "T2c under a hold wait writes held and no marker; once the hold is removed: RESUMED, GO, held removed, the marker written" || ko T2c "held «$held» early «$early» $(show)"
rm -f "$WORK/L8/logs/hunt-r0.stage.running"
echo "$(date -u +%FT%TZ) behind=1 by=L1" > "$HOLD"
XENV=(MAIN_SYNC_HOLD_SECONDS=2); ms wait L8 hunt 0; timeout_out="$OUT"; XENV=(MAIN_SYNC_CALL_SECONDS=1); ms wait L8 hunt 0; still="$OUT"; XENV=()
[ "$timeout_out" = "HOLD TIMEOUT" ] && [ ! -f "$WORK/L8/logs/hunt-r0.stage.running" ] && [[ "$still" == "HOLD STILL UP — call: bash "*" wait L8 hunt 0" ]] \
  && ok "T2d past the 180 minutes (a 2-second stand-in) HOLD TIMEOUT and no marker; one call past its bound (1 s) HOLD STILL UP with the command to call again" || ko T2d "«$timeout_out» «$still»"
clean_hold; rm -f "$WORK/L8/held"

# ---- T3 run: a fast-forward over an uncommitted change and an untracked file
put keep.txt 'k1 (here)\nk2\n'; put untracked.txt 'mine\n'
ms run; target=$(git -C "$O" rev-parse refs/heads/main)
[ $RC = 0 ] && grep -q '^SYNC DONE' <<<"$OUT" && [ "$(head_of)" = "$target" ] && [ "$(cat "$M/keep.txt")" = $'k1 (here)\nk2' ] && [ "$(head -1 "$M/a.txt")" = "a1 (main)" ] && [ "$(cat "$M/new.txt")" = "from main" ] \
  && [ "$(git -C "$M" status --porcelain | sort | tr '\n' ' ')" = " M keep.txt ?? untracked.txt " ] && [ ! -f "$HOLD" ] && [ "$(grep -c . "$SYNC/SYNC.jsonl")" = 1 ] && [ ! -e "$LANES/main-sync.lock" ] \
  && ok "T3a run, HEAD an ancestor of origin/main: the ref moves to it, main's change and new file are in the checkout, the uncommitted change and the untracked file stay as they were (nothing staged), the hold and the lock are gone, one SYNC.jsonl line" \
  || ko T3a "$(show) status «$(git -C "$M" status --porcelain | tr '\n' '|')» head $(head_of) target $target"
# an uncommitted change on the line main also changed
on_main a.txt 'a1 (main)\na2\na3 (main)\na4\na5\n'; put a.txt 'a1 (main)\na2\na3 (here)\na4\na5\n'
ms run; c6="$RC"; out6="$OUT"
grep -q '^<<<<<<< ours' "$M/a.txt" && grep -q 'a3 (here)' "$M/a.txt" && grep -q 'a3 (main)' "$M/a.txt" && [ "$c6" = 6 ] && grep -qF $'\ta.txt\t' "$SYNC/conflicts.txt" && [ -f "$HOLD" ] && [ ! -e "$LANES/main-sync.lock" ] \
  && ok "T3b an uncommitted change on a line main changed: both sides with markers, the path in conflicts.txt, exit 6, the hold kept, the lock given back" || ko T3b "exit $c6 «$(tr '\n' '|' <<<"$out6" | cut -c1-300)» a.txt «$(tr '\n' '|' < "$M/a.txt")»"
put a.txt 'a1 (main)\na2\na3 (main and here)\na4\na5\n'
ms run
[ $RC = 0 ] && grep -q '^SYNC DONE' <<<"$OUT" && [ ! -f "$HOLD" ] && [ "$(head_of)" = "$(git -C "$O" rev-parse refs/heads/main)" ] && [ ! -f "$SYNC/JOURNAL.json" ] && grep -q '"resolved": \["main:a.txt"\]' "$SYNC/SYNC.jsonl" \
  && ok "T3c resolved by hand, run again (the lock untouched): SYNC DONE, the hold and the journal removed, the path recorded as resolved (T11a)" || ko T3c "$(show)"
# the non-ancestor case: a commit of the branch's own, and main moved on
local1=$(mk "$M" "$(head_of)" "the branch's own" keep2.txt 'mine\n' a.txt 'a1 (main)\na2\na3 (main and here)\na4\na5\n' keep.txt 'k1 (here)\nk2\n' untracked.txt 'mine\n') && git -C "$M" update-ref refs/heads/CRs/the change request "$local1" && git -C "$M" read-tree HEAD && put keep2.txt 'mine\n'
on_main main2.txt 'main two\n'
ms run; parents=$(git -C "$M" log -1 --format=%P); msg=$(git -C "$M" log -1 --format=%s)
[ $RC = 0 ] && [ "$parents" = "$local1 $(git -C "$O" rev-parse refs/heads/main)" ] && [ "$msg" = "Merge origin/main into CRs/the change request" ] && [ "$(cat "$M/main2.txt")" = "main two" ] && [ -z "$(git -C "$M" status --porcelain)" ] \
  && ok "T3d HEAD not an ancestor of origin/main: one merge commit «Merge origin/main into CRs/the change request» with the two parents, main's file in the checkout, nothing else changed" || ko T3d "$(show) parents «$parents» msg «$msg» status «$(git -C "$M" status --porcelain | tr '\n' '|')»"

# ---- T13 staged, unstaged and untracked work kept apart, also after an interrupted sync
# Lines 1, 3 and 5 of a five-line file: every three-way line merge, git's own included, takes changes on two touching lines for
# one conflict, so the three changes are a line apart.
t13() {
  local l5; l5=$(git -C "$M" show HEAD:f.txt | sed -n 5p)
  put f.txt "f1 (staged)\nf2\nf3\nf4\n$l5\n"; git -C "$M" update-index -- f.txt; put f.txt "f1 (staged)\nf2\nf3 (unstaged)\nf4\n$l5\n"; put spare.txt 'loose\r\nbytes\n'
  on_main f.txt "f1\nf2\nf3\nf4\nf5 ($1)\n"
  XENV=("${@:2}"); ms run; first="$RC"; XENV=(); [ "$first" = 99 ] && ms run
  cached=$(git -C "$M" diff --cached -U0 -- f.txt | grep '^[-+][^-+]' | tr '\n' '|'); unstaged=$(git -C "$M" diff -U0 -- f.txt | grep '^[-+][^-+]' | tr '\n' '|')
  [ $RC = 0 ] && [ "$(git -C "$M" show HEAD:f.txt | sed -n 5p)" = "f5 ($1)" ] && [ "$cached" = "-f1|+f1 (staged)|" ] && [ "$unstaged" = "-f3|+f3 (unstaged)|" ] \
    && [ "$(git -C "$M" status --porcelain -- spare.txt)" = "?? spare.txt" ] && [ "$(od -c "$M/spare.txt" | tr -s ' ' | tr '\n' ' ')" = "$(printf 'loose\r\nbytes\n' | od -c | tr -s ' ' | tr '\n' ' ')" ]
}
t13 main && ok "T13a a staged change on line 1, an unstaged one on line 3, main's on line 5, an untracked file: HEAD holds main's line, the index only line 1, the working tree only line 3 beyond it, the untracked file untracked and byte for byte" \
  || ko T13a "$(show) cached «$cached» unstaged «$unstaged»"
git -C "$M" show HEAD:f.txt > "$M/f.txt"; git -C "$M" update-index -- f.txt; rm -f "$M/spare.txt"
t13 "main again" MAIN_SYNC_STOP_AFTER=ref && [ "$first" = 99 ] && ok "T13b the same after a sync stopped right after the ref moved (MAIN_SYNC_STOP_AFTER=ref) and run again: the journal finishes it" || ko T13b "first exit $first; $(show) cached «$cached» unstaged «$unstaged»"
git -C "$M" show HEAD:f.txt > "$M/f.txt"; git -C "$M" update-index -- f.txt; rm -f "$M/spare.txt"; clean_hold

# ---- T4 a protected path
put docs/DATA-DICTIONARY.md 'dict1\ndict2 (here)\n'; on_main docs/DATA-DICTIONARY.md 'dict1\ndict2 (main)\n'
h=$(head_of); idx=$(git -C "$M" ls-files -s); sum=$(sums "$M" docs/DATA-DICTIONARY.md a.txt f.txt keep.txt); t=$(tree_now "$M")
ms run
[ $RC = 7 ] && grep -q 'docs/DATA-DICTIONARY.md' <<<"$OUT" && [ "$(head_of)" = "$h" ] && [ "$(sums "$M" docs/DATA-DICTIONARY.md a.txt f.txt keep.txt)" = "$sum" ] && [ "$(tree_now "$M")" = "$t" ] && [ "$(git -C "$M" ls-files -s)" = "$idx" ] && [ -f "$HOLD" ] && [ ! -f "$SYNC/JOURNAL.json" ] \
  && ok "T4a a conflict on docs/DATA-DICTIONARY.md: exit 7 with the path, HEAD the old one, the working tree byte for byte and the index entries as before, the hold kept for the lead" || ko T4a "$(show)"
put docs/DATA-DICTIONARY.md 'dict1\ndict2 (main)\n'; ms run; [ $RC = 0 ] || ko T4-cleanup "$(show)"

# ---- T5 a gate and a lane brought up to main; T11 their conflicts, a moved target and a killed run
kit make_gate.sh 7; [ $RC = 0 ] || ko T5-setup "make_gate.sh: $(show)"
G="$LANES/GATE7"; printf 'g\n' > "$G/g.txt"
lane_folder 9; kit cut_lane.sh GATE7 9; [ $RC = 0 ] || ko T5-setup "cut_lane.sh: $(show)"
L9="$LANES/L9"; echo x > "$WORK/L9/logs/private-git-r0.md"; state L9 done private-git 0 '{}' >/dev/null 2>&1; echo x > "$WORK/L9/logs/code-r0.md"; state L9 done code 0 >/dev/null 2>&1
printf 'lane\n' > "$L9/lane.txt"; printf 'k1 (lane)\nk2\n' > "$L9/keep.txt"
printf 'g2\n' > "$G/g2.txt"   # the gate moved on after the lane's cut
gbase=$(cat "$WORK/GATE7/base.tree"); lbase=$(cat "$WORK/L9/baseline.tree")
on_main main5.txt 'main five\n'
ms run
gnew=$(cat "$WORK/GATE7/base.tree"); lnew=$(cat "$WORK/L9/baseline.tree")
[ $RC = 0 ] && [ "$(cat "$G/main5.txt")" = "main five" ] && [ "$(cat "$L9/main5.txt")" = "main five" ] && [ "$(cat "$L9/g2.txt")" = g2 ] && [ "$(cat "$L9/lane.txt")" = lane ] \
  && [ "$(cat "$WORK/GATE7/base.tree.before-sync")" = "$gbase" ] && [ "$(cat "$WORK/L9/baseline.tree.before-sync")" = "$lbase" ] && [ "$gnew" != "$gbase" ] && [ "$lnew" != "$lbase" ] \
  && [ "$(tail -n 1 "$WORK/L9/STATE.jsonl" | grep -c '"stage": "synced"')" = 1 ] && [ "$(state L9 read | python -I -c 'import json,sys; s=json.load(sys.stdin); print(s["next"], s["round"])')" = "verify 0" ] \
  && ok "T5a run with a gate and a coded lane: main's file reaches both, the gate's later file reaches the lane, the lane keeps its own; base.tree and baseline.tree moved, the old ones kept as .before-sync; the lane's synced line sends it to verify" \
  || ko T5a "$(show) gate base $gbase→$gnew lane $lbase→$lnew"
kit port_locked.sh GATE7 9; port="$OUT"
kit merge_to_my_local_branch.sh GATE7; mm="$OUT"
grep -q '^paths 2, conflicts 0$' <<<"$port" && grep -q '^paths 4, conflicts 0, conflict-marker files: 0$' <<<"$mm" && [ "$(cat "$M/lane.txt")" = lane ] && [ "$(cat "$M/g2.txt")" = g2 ] \
  && ok "T5b afterwards port_locked.sh carries the lane's 2 paths alone and merge_to_my_local_branch.sh the gate's own 4 (g.txt, g2.txt and the lane's 2): main's paths in neither" || ko T5b "port «$(tr '\n' '|' <<<"$port" | cut -c1-200)» mm «$(tr '\n' '|' <<<"$mm" | cut -c1-200)»"
# lane 9 is merged now; a new lane: a gate conflict and a lane conflict, origin's main moving in between, and a killed run
kit cut_lane.sh GATE7 10; L10="$LANES/L10"; lane_folder 10; echo x > "$WORK/L10/logs/private-git-r0.md"; state L10 done private-git 0 '{}' >/dev/null 2>&1; echo x > "$WORK/L10/logs/code-r0.md"; state L10 done code 0 >/dev/null 2>&1
printf 'c1 (gate)\nc2\n' > "$G/c.txt"; printf 'd1 (lane)\nd2\n' > "$L10/d.txt"
gb0=$(cat "$WORK/GATE7/base.tree"); lb0=$(cat "$WORK/L10/baseline.tree")
on_main c.txt 'c1 (main)\nc2\n' d.txt 'd1 (main)\nd2\n'; target1=$(git -C "$O" rev-parse refs/heads/main)
# T3d gave the branch a commit of its own: from there on every sync is one merge commit, its second parent the target
merged_to() { [ "$(git -C "$M" rev-parse HEAD^2 2>/dev/null)" = "$1" ]; }
mkdir -p "$WORK/L9"; printf '{"at": "2026-11-06T00:00:00Z", "stage": "merge-in-gate", "round": 0, "data": null}\n' >> "$WORK/L9/STATE.jsonl"
ms run; g6="$RC $(grep -c . "$SYNC/conflicts.txt" 2>/dev/null)"; gmark=$(grep -c '^<<<<<<< ours' "$G/c.txt")
on_main later.txt 'later\n'
printf 'c1 (main and gate)\nc2\n' > "$G/c.txt"; ms run; l6="$RC"; lmark=$(grep -c '^<<<<<<< ours' "$L10/d.txt")
printf 'd1 (main and lane)\nd2\n' > "$L10/d.txt"; ms run
[ "$g6" = "6 1" ] && [ "$gmark" = 1 ] && [ "$l6" = 6 ] && [ "$lmark" = 1 ] && [ $RC = 0 ] && [ "$(cat "$WORK/GATE7/base.tree.before-sync")" = "$gb0" ] && [ "$(cat "$WORK/L10/baseline.tree.before-sync")" = "$lb0" ] \
  && merged_to "$target1" && [ ! -f "$M/later.txt" ] && [ "$(cat "$L10/c.txt")" = $'c1 (main and gate)\nc2' ] \
  && ok "T11b a gate conflict (exit 6), resolved, then a lane conflict (exit 6), resolved: each finished once, the first backups kept; T11c origin's main moved between the failure and the retry, and the sync still ends on its recorded target everywhere" \
  || ko T11b "gate «$g6» markers $gmark, lane exit $l6 markers $lmark, last $(show) head $(head_of) target $target1"
ms check L10; [ "$OUT" = "MAIN BEHIND 1" ] && ok "T11c' afterwards the newer main is the next sync: MAIN BEHIND 1" || ko "T11c'" "«$OUT»"
lb1=$(cat "$WORK/L10/baseline.tree")
XENV=(MAIN_SYNC_STOP_AFTER=backup:L10); ms run; killed="$RC"; XENV=()
ms run
[ "$killed" = 99 ] && [ $RC = 0 ] && [ "$(cat "$WORK/L10/baseline.tree.before-sync")" = "$lb1" ] && [ "$(cat "$L10/later.txt")" = later ] && [ "$(cat "$WORK/L10/baseline.tree")" != "$lb1" ] \
  && ok "T11d a run killed after the lane's backup and before its completion record: the retry does not skip that lane and keeps its first backup" || ko T11d "killed exit $killed; $(show)"
# a run killed after a coded lane's completion record and before its synced line: the retry writes that line once
on_main later2.txt 'later two\n'; s0=$(grep -c '"stage": "synced"' "$WORK/L10/STATE.jsonl")
XENV=(MAIN_SYNC_STOP_AFTER=complete:L10); ms run; killed="$RC"; XENV=(); s1=$(grep -c '"stage": "synced"' "$WORK/L10/STATE.jsonl")
ms run; s2=$(grep -c '"stage": "synced"' "$WORK/L10/STATE.jsonl")
[ "$killed" = 99 ] && [ $RC = 0 ] && [ "$s1" = "$s0" ] && [ "$s2" = $((s0 + 1)) ] && tail -n 1 "$WORK/L10/STATE.jsonl" | grep -qF "\"sync\": \"$(head_of)\"" \
  && ok "T11e a run killed after a coded lane's completion record and before its synced line: the retry writes that one synced line, for this sync" || ko T11e "killed exit $killed; synced lines $s0 → $s1 → $s2; $(show)"
# A6: a protected conflict in a lane puts only that lane back, and the gate stays synced
printf 'dict1\ndict2 (main)\ndict3 (lane)\n' > "$L10/docs/DATA-DICTIONARY.md"; lsum=$(sums "$L10" docs/DATA-DICTIONARY.md d.txt c.txt); lidx=$(git -C "$L10" ls-files -s)
on_main docs/DATA-DICTIONARY.md 'dict1\ndict2 (main)\ndict3 (main)\n'
ms run; p7="$RC"; out7="$OUT"
[ "$p7" = 7 ] && grep -q 'L10' <<<"$out7" && [ "$(sums "$L10" docs/DATA-DICTIONARY.md d.txt c.txt)" = "$lsum" ] && [ "$(git -C "$L10" ls-files -s)" = "$lidx" ] \
  && [ "$(sed -n 3p "$G/docs/DATA-DICTIONARY.md")" = "dict3 (main)" ] && [ -f "$HOLD" ] \
  && ok "T4b the same protected conflict in a lane: exit 7, only that lane put back — its files byte for byte, its index entries as they were — while the gate stays synced, the hold kept" || ko T4b "exit $p7 «$(tr '\n' '|' <<<"$out7" | cut -c1-300)»"
printf 'dict1\ndict2 (main)\ndict3 (main)\n' > "$L10/docs/DATA-DICTIONARY.md"; ms run; [ $RC = 0 ] || ko T4b-cleanup "$(show)"

# ---- a work item (Lane 863, A6): the files of a sync are written beside and moved in one step, and a path that cannot be put back or applied is a failed sync
# MS-restore-write-failure: two protected conflicts in a lane; the stand-in cp fails the first restore copy half-way (its target is a staging file) and
# hands every other copy to the real cp. The sync ends non-zero though the second path was put back, names the failed destination, leaves it as it was
# just before the restore (the stand-in recorded its folder's hashes), and leaves no staging file.
mkdir -p "$W/stubs-cp" "$W/stubs-git"; REAL_CP="$(command -v cp)"; REAL_GIT="$(command -v git)"
printf '%s\n' '#!/bin/bash' 'a=("$@"); [ "${a[0]}" = -p ] && a=("${a[@]:1}")' \
  'if [ -n "$MS_CP_FAIL" ] && [[ "${a[0]}" == */backup/*/files/* ]] && [ ! -e "$MS_CP_FAIL" ]; then' \
  '  d=$(dirname "${a[1]}"); sha256sum "$d"/[!.]* > "$MS_CP_FAIL"; head -c $(( $(stat -c %s "${a[0]}") / 2 )) "${a[0]}" > "${a[1]}"; exit 1; fi' \
  'exec "$REAL_CP" "$@"' > "$W/stubs-cp/cp"; chmod +x "$W/stubs-cp/cp"
printf '%s\n' '#!/bin/bash' '[[ " $* " == *" cat-file --filters "* ]] && { echo partial; exit 1; }' 'exec "$REAL_GIT" "$@"' > "$W/stubs-git/git"; chmod +x "$W/stubs-git/git"
staging() { find "$1" -name '*.project-merge*' -not -path '*/.git/*' | wc -l | tr -d ' '; }
on_main deploy/oracle/x.sql 's1\ns2\ns3\n'; ms run; [ $RC = 0 ] || ko MS-restore-setup "$(show)"
printf 's1\ns2 (lane)\ns3\n' > "$L10/deploy/oracle/x.sql"; printf 'dict1\ndict2 (lane)\ndict3 (main)\n' > "$L10/docs/DATA-DICTIONARY.md"
on_main deploy/oracle/x.sql 's1\ns2 (main)\ns3\n'; on_main docs/DATA-DICTIONARY.md 'dict1\ndict2 (main)\ndict3 (main)\n'
rm -f "$W/cpfail.txt"; XENV=(PATH="$W/stubs-cp:$PATH" REAL_CP="$REAL_CP" MS_CP_FAIL="$W/cpfail.txt"); ms run; XENV=(); fail_rc=$RC
[ $fail_rc != 0 ] && [ $fail_rc != 7 ] && grep -q "write failed: $L10/deploy/oracle/x.sql" <<<"$OUT" && [ -s "$W/cpfail.txt" ] && [ "$(sha256sum "$L10"/deploy/oracle/[!.]* | cut -d' ' -f1)" = "$(cut -d' ' -f1 "$W/cpfail.txt" | head -n 1)" ] \
  && [ "$(staging "$L10")" = 0 ] && grep -q 'could not be synced' <<<"$OUT" \
  && ok "MS-restore-write-failure a protected path that cannot be put back: the sync exits non-zero (the second path was put back fine), names the failed destination, which is as it was just before the restore, and no staging file is left" || ko MS-restore-write-failure "$(show) staging $(staging "$L10")"
ms run; [ $RC = 7 ] || ko MS-restore-rerun "$(show)"
printf 's1\ns2 (main)\ns3\n' > "$L10/deploy/oracle/x.sql"; printf 'dict1\ndict2 (main)\ndict3 (main)\n' > "$L10/docs/DATA-DICTIONARY.md"; ms run; [ $RC = 0 ] || ko MS-restore-cleanup "$(show)"
# MS-apply-write-failure: the stand-in git prints partial filtered output and exits 1 for cat-file --filters (the one write of the primary's files)
on_main apply-target.txt 'before\n'; ms run; [ $RC = 0 ] || ko MS-apply-setup "$(show)"
h0=$(sha256sum "$M/apply-target.txt" | cut -d' ' -f1); on_main apply-target.txt 'apply failure\n'
XENV=(PATH="$W/stubs-git:$PATH" REAL_GIT="$REAL_GIT"); ms run; XENV=(); apply_rc=$RC
[ $apply_rc != 0 ] && [ "$(sha256sum "$M/apply-target.txt" | cut -d' ' -f1)" = "$h0" ] && [ "$(staging "$M")" = 0 ] \
  && ok "MS-apply-write-failure a primary file whose filtered write fails: the sync exits non-zero, the file keeps its hash and no staging file is left" || ko MS-apply-write-failure "$(show) staging $(staging "$M")"
ms run; [ $RC = 0 ] && [ "$(cat "$M/apply-target.txt")" = "apply failure" ] || ko MS-apply-cleanup "$(show)"

# ---- T6 one sync at a time
sleep 60 & live=$!; mkdir "$LANES/main-sync.lock"; echo "pid=$live start=$(cut -d' ' -f22 /proc/$live/stat) at=now" > "$LANES/main-sync.lock.owner"
ms run; busy="$RC $OUT"
kill $live 2>/dev/null; wait $live 2>/dev/null
ms run; stale="$RC $OUT"
[[ "$busy" == "9 SYNC BUSY pid=$live "* ]] && [[ "$stale" == "0 SYNC DONE"* ]] && [ ! -e "$LANES/main-sync.lock" ] \
  && ok "T6 a run while another one's process holds the lock: SYNC BUSY with its owner, exit 9; once that process is gone the lock is taken over and the run ends" || ko T6 "busy «$busy» stale «$stale»"
rm -rf "$LANES/main-sync.lock" "$LANES/main-sync.lock.owner"
# T6b two retries that both find the same dead owner: the takeover is made inside the admission lock, the owner read again there,
# so while the admission lock is held the stale lock is not touched, and a retry that took it over meanwhile is never undone
sleep 60 & dead=$!; dead_start=$(cut -d' ' -f22 /proc/$dead/stat); kill $dead 2>/dev/null; wait $dead 2>/dev/null
mkdir "$LANES/main-sync.lock"; echo "pid=$dead start=$dead_start at=now" > "$LANES/main-sync.lock.owner"
mkdir "$LANES/admission.lock"; at_admission "$W/r6b.log" main_sync.sh run
kept_while_admission=$(cat "$LANES/main-sync.lock.owner" 2>/dev/null)
sleep 60 & live=$!; echo "pid=$live start=$(cut -d' ' -f22 /proc/$live/stat) at=now" > "$LANES/main-sync.lock.owner"   # the other retry's
rmdir "$LANES/admission.lock"; ended "$W/r6b.log"; after_owner=$(cat "$LANES/main-sync.lock.owner" 2>/dev/null)
kill $live 2>/dev/null; wait $live 2>/dev/null
[ "$at_lock" = yes ] && [ "$kept_while_admission" = "pid=$dead start=$dead_start at=now" ] && [ $RC = 9 ] && [[ "$OUT" == "SYNC BUSY pid=$live "* ]] && [ -d "$LANES/main-sync.lock" ] && [[ "$after_owner" == "pid=$live "* ]] \
  && ok "T6b a stale lock is taken over only inside the admission lock, its owner read again there: a retry that took it over meanwhile keeps it — SYNC BUSY, exit 9" \
  || ko T6b "at the admission lock «${at_lock:-not seen}», owner while the admission lock was held «$kept_while_admission», after «$after_owner», $(show)"
rm -rf "$LANES/main-sync.lock" "$LANES/main-sync.lock.owner" "$LANES/admission.lock"

# ---- T7 the quiet wait
on_main t7.txt 't7\n'; h=$(head_of)
mkdir -p "$WORK/L11/logs"; touch "$WORK/L11/logs/hunt-r0.md.running"
XENV=(MAIN_SYNC_HOLD_SECONDS=2); ms run; r7="$RC $OUT"; XENV=()
[[ "$r7" == 4* ]] && grep -q 'L11: its script hunt-r0.md is running' <<<"$r7" && [ "$(head_of)" = "$h" ] && [ -f "$HOLD" ] && [ -f "$WORK/L11/logs/hunt-r0.md.running" ] \
  && ok "T7a a script's running marker keeps the sync waiting; past the 180 minutes (2 s) it names the lane, removes nothing, keeps the hold, exit 4" || ko T7a "«$(tr '\n' '|' <<<"$r7" | cut -c1-300)»"
touch "$WORK/L11/held"; ms run; [ $RC = 0 ] && ok "T7b the same marker of a lane waiting in held (wait) does not keep it waiting" || ko T7b "$(show)"
rm -rf "$WORK/L11"
on_main t7b.txt 't7b\n'; coded 12 old; h=$(head_of)
XENV=(MAIN_SYNC_HOLD_SECONDS=2); ms run; r7="$RC $OUT"; XENV=()
[[ "$r7" == 4* ]] && grep -q 'L12: its run was filled before the main-branch sync' <<<"$r7" && [ "$(head_of)" = "$h" ] \
  && ok "T7c (A5) an unmerged lane whose run file has no wait step keeps the sync waiting, exit 4 at the bound, the lane named" || ko T7c "«$(tr '\n' '|' <<<"$r7" | cut -c1-300)»"
echo x > "$WORK/L12/logs/report-r0.md"; ms run; [ $RC = 0 ] && ok "T7d that lane's report log newer than its last line lets the sync go on" || ko T7d "$(show)"
# A5 in the window after its cut ended and before its private-git line (Lane 362, hunt r2): the cut's baseline.tree says the run started
on_main t7e.txt 't7e\n'; lane_folder 15 old; git -C "$M" rev-parse HEAD^{tree} > "$WORK/L15/baseline.tree"; touch -d '1 minute ago' "$WORK/L15/baseline.tree"; h=$(head_of)
XENV=(MAIN_SYNC_HOLD_SECONDS=2); ms run; r7="$RC $OUT"; XENV=()
[[ "$r7" == 4* ]] && grep -q 'L15: its run was filled before the main-branch sync' <<<"$r7" && [ "$(head_of)" = "$h" ] \
  && ok "T7e (A5) an old run whose cut ended but whose private-git line is not written yet keeps the sync waiting, exit 4, the lane named" || ko T7e "«$(tr '\n' '|' <<<"$r7" | cut -c1-300)»"
echo x > "$WORK/L15/logs/report-r0.md"; ms run; [ $RC = 0 ] && ok "T7f that lane's report log newer than its cut lets the sync go on" || ko T7f "$(show)"
rm -rf "$WORK/L15"

# ---- T10 one admission gate
on_main t10.txt 't10\n'; h=$(head_of)
mkdir "$LANES/admission.lock"; at_admission "$W/r10.log" main_sync.sh run
held_early=$([ -f "$HOLD" ] && echo hold); moved_early=$([ "$(head_of)" != "$h" ] && echo moved)
mkdir -p "$WORK/L13/logs"; date -u +%FT%TZ > "$WORK/L13/logs/code-r0.stage.running"; rmdir "$LANES/admission.lock"
poll_until 120 test -f "$HOLD"
held_mid=$([ -f "$HOLD" ] && echo hold); moved_mid=$([ "$(head_of)" != "$h" ] && echo moved)
rm -f "$WORK/L13/logs/code-r0.stage.running"; ended "$W/r10.log"
[ "$at_lock" = yes ] && [ -z "$held_early$moved_early" ] && [ "$held_mid" = hold ] && [ -z "$moved_mid" ] && [ $RC = 0 ] && merged_to "$(git -C "$O" rev-parse refs/heads/main)" \
  && ok "T10a a stage paused between its admission check and its marker (the lock held) keeps run from raising the hold; once its marker exists run raises it and waits for that stage, and goes on when it ends" \
  || ko T10a "early «${at_lock:-not seen at the lock}|$held_early$moved_early» mid «$held_mid$moved_mid» $(show)"
rm -rf "$WORK/L13"
# under a hold: a gate cut, a merge-in-gate, a merge-to-my-local-branch and a branch cut change nothing until the hold goes
# The witness: common.sh's under_admission prints «held by the main branch sync: …» once it has found the hold (SAID lists who did not).
said_held() { grep -q 'held by the main branch sync' "$W/u.log" 2>/dev/null; }
SAID=""
under() {   # under <what> <probe command> <script> <arguments>: STILL is the probe while held, AFTER once the hold went
  echo "$(date -u +%FT%TZ) behind=1 by=check" > "$HOLD"; start_kit "$W/u.log" "${@:3}"
  poll_until 120 eval 'said_held || ended_early'; said_held || SAID+="$1 "
  STILL=$(eval "$2"); clean_hold; ended "$W/u.log"; AFTER=$(eval "$2")
}
under gate '[ -e "$LANES/GATE8" ] && echo made' make_gate.sh 8
gate_ok=$([ -z "$STILL" ] && [ "$AFTER" = made ] && [ $RC = 0 ] && echo yes)
kit cut_lane.sh GATE7 14; L14="$LANES/L14"; printf 'l14\n' > "$L14/l14.txt"
under port 'tree_now "$G"' port_locked.sh GATE7 14; gnow=$(tree_now "$G")
port_ok=$([ "$STILL" != "$gnow" ] && [ -f "$G/l14.txt" ] && [ $RC = 0 ] && echo yes)
before_m=$(tree_now "$M"); under main 'tree_now "$M"' merge_to_my_local_branch.sh GATE7
main_ok=$([ "$STILL" = "$before_m" ] && [ -f "$M/l14.txt" ] && [ $RC = 0 ] && echo yes)
under branch '[ -f "$WORK/branch-cut.running" ] && echo marked' branch_cut.sh
branch_ok=$([ -z "$STILL" ] && [ "$AFTER" = marked ] && [ $RC = 0 ] && echo yes)
rm -f "$WORK/branch-cut.running"
[ "$gate_ok$port_ok$main_ok$branch_ok" = yesyesyesyes ] && [ -z "$SAID" ] \
  && ok "T10b under a hold a gate cut, a merge-in-gate, a merge-to-my-local-branch and a branch cut each change no worktree and write no marker, and each does its work once the hold goes" \
  || ko T10b "gate «$gate_ok» port «$port_ok» main «$main_ok» branch «$branch_ok» never said held «$SAID» (last: $(show))"

# ---- T6k: the sync's own fetch that ignores TERM is killed after the grace (FETCH_KILL_SECONDS, 5 by default): the shim
# records TERM and goes on, its sleep ignoring TERM; only the kill ends it before its done mark. A timeout stand-in records its arguments.
unset FETCH_KILL_SECONDS   # the script's own default of 5, never a value the caller's shell passed down
KSHIM="$W/kill-shim"; mkdir -p "$KSHIM"; REAL_TIMEOUT=$(command -v timeout)
cat > "$KSHIM/git" <<'EOF'
#!/bin/bash
case " $* " in *" fetch "*)
  echo $$ > "$SHIM_PID_FILE"; trap ': > "$SHIM_TERM_MARK"' TERM
  ( trap '' TERM; exec sleep 30 ) & s=$!
  while kill -0 "$s" 2>/dev/null; do wait "$s"; done
  : > "$SHIM_STALL_MARK"; exit 1;;
esac
exec "$SHIM_REAL_GIT" "$@"
EOF
printf '#!/bin/bash\nprintf "%%s\n" "$*" >> "$TIMEOUT_ARGS"\nexec "%s" "$@"\n' "$REAL_TIMEOUT" > "$KSHIM/timeout"; chmod +x "$KSHIM/git" "$KSHIM/timeout"
rm -f "$W/t6k.pid" "$W/t6k.term" "$W/t6k.stall" "$W/t6k.args"
XENV=(MAIN_SYNC_FETCH_SECONDS=1 PATH="$KSHIM:$PATH" SHIM_REAL_GIT="$(command -v git)" SHIM_PID_FILE="$W/t6k.pid" SHIM_TERM_MARK="$W/t6k.term" SHIM_STALL_MARK="$W/t6k.stall" TIMEOUT_ARGS="$W/t6k.args")
ms check L9; XENV=()
shim_pid=$(cat "$W/t6k.pid" 2>/dev/null); still=no; [ -n "$shim_pid" ] && kill -0 "$shim_pid" 2>/dev/null && still=yes
[[ "$OUT" == *"ran past"* ]] && [ -e "$W/t6k.term" ] && [ ! -e "$W/t6k.stall" ] && [ -n "$shim_pid" ] && [ $still = no ] && grep -q '^-k 5 1 git -C .* fetch' "$W/t6k.args" \
  && ok "T6k the sync's fetch that ignores TERM: it got TERM, was killed before its end and gone when the check returned, «ran past»; timeout given «-k 5 1 …»" \
  || ko T6k "$(show) term=$([ -e "$W/t6k.term" ] && echo yes || echo no) ended=$([ -e "$W/t6k.stall" ] && echo yes || echo no) still=$still args «$(grep fetch "$W/t6k.args" 2>/dev/null | head -n 1 | cut -c1-80)»"
[ -z "$shim_pid" ] || kill -9 "$shim_pid" 2>/dev/null
rm -rf "$KSHIM"; clean_hold

echo "$([ $failed = 0 ] && echo 'all checks passed' || echo 'some check(s) failed')"
exit $failed

#!/bin/bash
# The kit's check of its own flow, run for real (Lane 224 — LL232, LL245): bash kit-flow.check.sh <tree>
# make_gate.sh, cut_lane.sh, port_locked.sh (port_lane.sh), merge_to_my_local_branch.sh and merge3.sh of <tree> are copied into a scratch
# repository under $PIPELINE_WORK/checks-work/kit-flow/ and run there from start to end: a scratch primary checkout (main/), its
# lanes folder (lanes/), its work folder (work/). Nothing of <tree> or of any real checkout is written: the copies find their
# primary checkout from their own place (common.sh, primary_dir), which is the scratch one. The scratch repository is built with
# git's plumbing only (identity from the four GIT_* variables, never a config).
# A lock held by another is a folder this check makes by hand and removes itself: X4, X11, X12 and X13 wait for the script's
# «waiting for …» line, never for a limit to run out, and the script then takes the lock at its next try (up to 20 s each).
# X14, X15 and X23 put a stand-in named git first on PATH that fails one command and passes every other to the real git; X16 runs the
# scripts with their pause between tries replaced by a function that only records it, so 15 and 60 minutes are counted, not waited.
# X17 makes a merge's destination read-only for one run (chmod, given back right after): the file system itself refuses the write.
# X18 (Lane 225, TSK-29) runs the private-git step and the merge with PIPELINE_WORK unset: the scratch primary checkout is on the
# branch CRs/the change request, so the two take the permanent folder <scratch primary>/../work/the change request.
# X19 (Lane 256, TSK-35 part 2): make_gate.sh asks Boards for the gate's item — the stand-in stub-boards.sh (KIT_BOARDS),
# which records each call and fails on demand — on a new gate and on one already made, and a failing tool changes no exit.
# X23: a lane holding a staged rename and a file with a space and an Arabic name is cut and merged; both reach the gate.
# One line per case, PASS or FAIL; exit 1 when any fails.
: "${PIPELINE_WORK:?PIPELINE_WORK is not set: the checks keep their scratch folders under it}"
R="$(cd "$1" && pwd)"; mkdir -p "$PIPELINE_WORK/checks-work" && W="$(cd "$PIPELINE_WORK/checks-work" && pwd)/kit-flow"
# an earlier run's junctions are removed as links first: a recursive delete would follow them
unlink_packages() { local j; for j in "$W"/lanes/*/frontend/project-web/node_modules; do [ -e "$j" ] && cmd //c rmdir "$(cygpath -w "$j")" >/dev/null 2>&1; done; }
unlink_packages
rm -rf "$W"; mkdir -p "$W/main/tools/pipeline" "$W/main/frontend/project-web/node_modules/vitest" "$W/lanes" "$W/work" "$W/stubs"
M="$W/main"; LANES="$W/lanes"; WORK="$W/work"; K="$M/tools/pipeline"; G="$LANES/GATE7"; L8="$LANES/L8"; L9="$LANES/L9"; L14="$LANES/L14"
cp "$R/tools/pipeline/"*.sh "$K/"
# a work item: every script runs from the scratch primary checkout, never the caller's — a caller on a sprint or task branch is its
# own home checkout (home_checkout), and the scripts would name its folders, not the scratch ones
cd "$M" || { echo "FAIL setup — the scratch primary checkout"; exit 1; }
failed=0
ok() { echo "PASS $1"; }; ko() { echo "FAIL $1 — $2"; failed=1; }
# run <script> <arguments>: OUT and RC, the lanes folder and the work folder being the scratch ones
run() { OUT=$(env KIT_LANES="$LANES" PIPELINE_WORK="$WORK" bash "$K/$1" "${@:2}" 2>&1); RC=$?; OUT=${OUT//$'\r'/}; }
# start <log> <script> <arguments>: the same in the background (PID); waiting_for <log> <owner>: STATE is «waiting» once the
# log holds «waiting for <owner>», «ended» when the script ended first; ended <log>: waits for it — OUT and RC
start() { env KIT_LANES="$LANES" PIPELINE_WORK="$WORK" bash "$K/$2" "${@:3}" > "$1" 2>&1 & PID=$!; }
waiting_for() { local i; STATE=ended; for i in $(seq 1 120); do grep -q "^waiting for $2" "$1" 2>/dev/null && { STATE=waiting; return; }; kill -0 $PID 2>/dev/null || return; sleep 1; done; }
ended() { wait $PID; RC=$?; OUT=$(tr -d '\r' < "$1"); }
# hold <lock folder's name> <owner>: the lock as another holder would leave it; free <name>: this check gives it back
hold() { mkdir "$LANES/$1"; echo "$2" > "$LANES/$1.owner"; }
free() { rm -rf "$LANES/$1" "$LANES/$1.owner"; }
# failing <what> <script> <arguments>: run with the stand-in git that fails <what>
failing() { KIT_FLOW_FAIL="$1" PATH="$W/stubs:$PATH" run "${@:2}"; }
# quick <script> <arguments>: run with every pause between a lock's tries recorded in sleeps.txt instead of waited
quick() { : > "$W/sleeps.txt"; OUT=$( sleep() { echo "$1" >> "$KIT_FLOW_SLEEPS"; }; export -f sleep; env KIT_FLOW_SLEEPS="$W/sleeps.txt" KIT_LANES="$LANES" PIPELINE_WORK="$WORK" bash "$K/$1" "${@:2}" 2>&1 ); RC=$?; OUT=${OUT//$'\r'/}; }
show() { echo "exit $RC «$(tr '\n' '|' <<<"$OUT" | sed "s|$W|<work>|g" | cut -c1-420)»"; }
hex() { grep -qE '^[0-9a-f]{40}$' <<<"$1"; }
changed() { git -C "$1" status --porcelain | wc -l | tr -d ' '; }
locks() { ls "$LANES" | grep -E 'lock' | tr '\n' ' '; }
tree_of() { git -C "$M" ls-tree -r --name-only "$1" | tr '\n' ' '; }
# tree_now <worktree>: a tree id of everything it holds now (the kit's own snapshot, in a temporary index)
tree_now() { bash -c 'source "$1/common.sh"; snapshot_tree "$2" "$3"' _ "$K" "$1" "$W/idx-probe"; }
sums() { (cd "$1" && cksum "${@:2}" 2>&1 | tr '\n' ' '); }
wrapper() { printf '%s\n' "// $1: the $2's vite.config.ts, allowed to serve node_modules from the primary checkout (the $2's node_modules is a junction to it)." \
  "import base from 'file:///$(cygpath -m "$3")/frontend/project-web/vite.config.ts'" "" "const b = base as { server?: object }" \
  "export default { ...b, server: { ...(b.server ?? {}), fs: { strict: false, allow: ['$(cygpath -m "$3")', '$(cygpath -m "$M")'] } } }"; }

# the scratch primary checkout: five files at HEAD beside the kit's copies, then one tracked edit and one new file left uncommitted
export GIT_AUTHOR_NAME=kit-check GIT_AUTHOR_EMAIL=kit-check GIT_COMMITTER_NAME=kit-check GIT_COMMITTER_EMAIL=kit-check
git init -q "$M" && git -C "$M" config core.autocrlf true || { echo "FAIL setup — git init"; exit 1; }
# X8's, X13's and X23's files are LF in every checkout (text eol=lf): a merge writes them as the checkout does, so their
# cases keep their LF bytes; the CRLF a checkout gives under core.autocrlf is X5's and binary-merge's B10 and B11
printf '%s\n' 'keep.txt text eol=lf' 'g[12].txt text eol=lf' 'moved/renamed.txt text eol=lf' 'ملف?جديد.txt text eol=lf' > "$M/.gitattributes"
printf 'node_modules/\n' > "$M/.gitignore"; printf 'one\ntwo\nthree\nfour\nfive\n' > "$M/keep.txt"; printf 'to be deleted\n' > "$M/gone.txt"
printf 'a\nb\nc\n' > "$M/clash.txt"; printf 'x\r\ny\r\nz\r\n' > "$M/crlf.txt"; printf 'export default {}\n' > "$M/frontend/project-web/vite.config.ts"
# X23's own two: the file its lane renames and the file it edits — every other file at HEAD is an earlier case's or the kit's
printf 'to be moved\n' > "$M/move.txt"; printf 'p\nq\nr\n' > "$M/edit.txt"
printf 'module.exports = {}\n' > "$M/frontend/project-web/node_modules/vitest/index.js"
c0=$(git -C "$M" commit-tree -m empty "$(git -C "$M" mktree < /dev/null)") && git -C "$M" update-ref HEAD "$c0" \
  && T0=$(tree_now "$M") && c1=$(git -C "$M" commit-tree -m base -p "$c0" "$T0") && git -C "$M" update-ref HEAD "$c1" && git -C "$M" read-tree HEAD \
  && git -C "$M" update-ref refs/heads/CRs/the change request "$c1" && git -C "$M" symbolic-ref HEAD refs/heads/CRs/the change request \
  || { echo "FAIL setup — the scratch repository could not be built"; exit 1; }
[ "$(changed "$M")" = 0 ] || { echo "FAIL setup — the scratch checkout is not clean: $(git -C "$M" status --porcelain | tr '\n' '|')"; exit 1; }
printf 'one\ntwo\nthree (main)\nfour\nfive\n' > "$M/keep.txt"; printf 'extra\n' > "$M/extra.txt"
# the stand-in git of X14, X15 and X23: KIT_FLOW_FAIL names the one command that fails, every other goes to the real git
REAL_GIT="$(command -v git)"; export REAL_GIT
printf '%s\n' '#!/bin/bash' 'args=" $* "' 'case "$KIT_FLOW_FAIL" in' \
  '  add) [[ "$args" == *" --literal-pathspecs "*" add -- "* ]] && { echo "error: injected failure" >&2; exit 128; };;' \
  '  merge-file) [[ "$args" == *" merge-file "* ]] && { echo "injected failure"; exit 255; };;' \
  '  diff-empty) [[ "$args" == *" diff --binary "* ]] && exit 1;;' \
  '  diff-partial) [[ "$args" == *" diff --binary "* ]] && { "$REAL_GIT" "$@" -- keep.txt; exit 1; };;' \
  '  apply) [[ "$args" == *" apply --whitespace=nowarn "* ]] && { echo "error: injected failure" >&2; exit 1; };;' \
  'esac' 'exec "$REAL_GIT" "$@"' > "$W/stubs/git"
chmod +x "$W/stubs/git"
[ "$(PATH="$W/stubs:$PATH" command -v git)" = "$W/stubs/git" ] || { echo "FAIL setup — PATH does not find the stand-in git first"; exit 1; }

run make_gate.sh 7
base=$(cat "$WORK/GATE7/base.tree" 2>/dev/null)
[ $RC = 0 ] && [ "$(tail -n 1 <<<"$OUT")" = "exit=0" ] && grep -q '^node_modules junction: ok; vitest wrapper: ' <<<"$OUT" && grep -q "^head .* base $base  changed paths 2$" <<<"$OUT" && hex "$base" \
  && [ "$(changed "$G")" = 2 ] && [ -e "$G/frontend/project-web/node_modules/vitest/index.js" ] && [ "$(cat "$WORK/gate7.vitest.config.mts")" = "$(wrapper "Gate 7" gate "$G")" ] && [ -z "$(locks)" ] \
  && ok "X1 make_gate.sh 7 from a checkout with 2 uncommitted paths: exit=0, the gate holds the 2 paths, base.tree is the printed id, the packages link answers, the wrapper's text is the expected one, no lock is left" || ko X1 "$(show) changed: $(changed "$G" 2>/dev/null) locks: $(locks)"

run cut_lane.sh GATE7 8
bl=$(cat "$WORK/L8/baseline.tree" 2>/dev/null)
[ $RC = 0 ] && [ "$(tail -n 1 <<<"$OUT")" = "exit=0" ] && grep -q '^node_modules junction: ok; vitest wrapper: ' <<<"$OUT" && grep -q "^head .* baseline $bl  changed paths 2$" <<<"$OUT" && [ "$bl" = "$base" ] \
  && [ "$(changed "$L8")" = 2 ] && [ "$(cat "$L8/keep.txt")" = "$(cat "$G/keep.txt")" ] && [ "$(cat "$WORK/l8.vitest.config.mts")" = "$(wrapper "Lane 8" lane "$L8")" ] && [ -z "$(locks)" ] \
  && ok "X2 cut_lane.sh GATE7 8: exit=0, the lane holds the gate's 2 paths, its baseline tree is the gate's base tree, the packages link answers, the wrapper's text is the expected one, no lock is left" || ko X2 "$(show) baseline: $bl base: $base locks: $(locks)"

run cut_lane.sh GATE7 8
[ $RC = 0 ] && grep -q "^already cut: head .* baseline $bl  changed paths 2$" <<<"$OUT" && [ "$(tail -n 1 <<<"$OUT")" = "exit=0" ] && [ -z "$(locks)" ] \
  && ok "X3 cut_lane.sh GATE7 8 again: «already cut …» with the same baseline, exit=0" || ko X3 "$(show)"

# X4: a merge held open — the gate's lock held by «Lane 1», the first of its two paths written
hold GATE7.port-lock "Lane 1"; printf 'first\n' > "$G/m1.txt"
start "$W/cut9.log" cut_lane.sh GATE7 9; waiting_for "$W/cut9.log" "Lane 1"
early=""; [ -e "$L9" ] && early="$early the lane's folder"; [ -e "$WORK/L9/baseline.tree" ] && early="$early baseline.tree($(tree_of "$(cat "$WORK/L9/baseline.tree")" | tr ' ' '\n' | grep -c '^m[12]\.txt$') of the merge's 2 paths)"
printf 'second\n' > "$G/m2.txt"; free GATE7.port-lock; ended "$W/cut9.log"
b9=$(cat "$WORK/L9/baseline.tree" 2>/dev/null); in9=$(tree_of "$b9" | tr ' ' '\n' | grep -c '^m[12]\.txt$')
[ "$STATE" = waiting ] && [ -z "$early" ] && [ "$(tail -n 1 <<<"$OUT")" = "exit=0" ] && [ "$in9" = 2 ] && [ "$(changed "$L9")" = 4 ] && [ -z "$(locks)" ] \
  && ok "X4 a cut started while the gate's lock is held waits («waiting for Lane 1»), makes no folder and no baseline meanwhile, and once the merge has ended cuts the whole gate: both of the merge's paths, 4 changed paths, exit=0" \
  || ko X4 "while the lock was held the cut was «$STATE» and had made:${early:- nothing}; at the end its baseline holds $in9 of the merge's 2 paths; log: «$(tr '\n' '|' <<<"$OUT" | sed "s|$W|<work>|g" | cut -c1-300)»"

# X5, X6: merge-in-gate of lane 8 — a clean edit, a deleted file, a new file, a CRLF file, a conflict in a tracked file, and a file both sides added
printf 'a\nb (gate)\nc\n' > "$G/clash.txt"; printf 'gate\n' > "$G/same.txt"
printf 'a\nb (lane)\nc\n' > "$L8/clash.txt"; printf 'one (lane)\ntwo\nthree (main)\nfour\nfive\n' > "$L8/keep.txt"; rm -f "$L8/gone.txt"
printf 'new\n' > "$L8/new.txt"; printf 'x\r\ny (lane)\r\nz\r\n' > "$L8/crlf.txt"; printf 'lane\n' > "$L8/same.txt"
run port_locked.sh GATE7 8
[ "$(tail -n 1 <<<"$OUT")" = "exit=1" ] && grep -q '^  deleted: gone.txt$' <<<"$OUT" && grep -q '^  CONFLICT(1): clash.txt$' <<<"$OUT" && grep -q '^paths 6, conflicts 2$' <<<"$OUT" && grep -q '^  markers: clash.txt$' <<<"$OUT" \
  && [ ! -e "$G/gone.txt" ] && [ "$(cat "$G/new.txt")" = new ] && [ "$(head -1 "$G/keep.txt")" = "one (lane)" ] && [ "$(sed -n 3p "$G/keep.txt")" = "three (main)" ] \
  && [ "$(grep -c $'\r$' "$G/crlf.txt")" = 3 ] && grep -q '^y (lane)' "$G/crlf.txt" && grep -q '^<<<<<<< ours' "$G/clash.txt" \
  && [ "$(git -C "$G" diff --cached --name-only | tr '\n' ' ')" = "gone.txt " ] && hex "$(cat "$WORK/L8/merged.tree")" && hex "$(cat "$WORK/L8/gate-snapshot-before-L8.tree")" && [ -z "$(locks)" ] \
  && ok "X5 port_locked.sh GATE7 8: 6 paths, 2 conflicts, exit=1; the clean edit, the new file and the CRLF file (3 lines, all CRLF) are in the gate, the deleted file is gone from it and from its index, the conflict is marked, merged.tree and the gate's snapshot are written, no lock is left" \
  || ko X5 "$(show) staged: $(git -C "$G" diff --cached --name-only | tr '\n' ' ') crlf lines: $(grep -c $'\r$' "$G/crlf.txt") locks: $(locks)"
grep -q '^  markers: same.txt$' <<<"$OUT" && grep -q '^conflict-marker files: 2$' <<<"$OUT" && [ "$(grep -c '^  markers: ' <<<"$OUT")" = 2 ] \
  && ok "X6 the file both sides added is counted too: «markers: same.txt», «conflict-marker files: 2», each marker file named once" || ko X6 "$(grep -c '^  markers: ' <<<"$OUT") marker line(s): «$(grep -E '^  markers: |^conflict-marker' <<<"$OUT" | tr '\n' '|')»"

# X12, X7: merge-to-my-local-branch, after the gate's two conflicts are settled by hand — started while the primary checkout's merge lock is held by «Gate 9»
printf 'a\nb (both)\nc\n' > "$G/clash.txt"; printf 'both\n' > "$G/same.txt"
hold main.port-lock "Gate 9"; main_before=$(tree_now "$M")
start "$W/mm.log" merge_to_my_local_branch.sh GATE7; waiting_for "$W/mm.log" "Gate 9"
main_held=$(tree_now "$M"); free main.port-lock; ended "$W/mm.log"
[ "$STATE" = waiting ] && [ "$main_before" = "$main_held" ] && ok "X12 merge_to_my_local_branch.sh started while the primary checkout's merge lock is held waits («waiting for Gate 9») and writes nothing meanwhile" \
  || ko X12 "while the lock was held merge-to-my-local-branch was «$STATE» and the primary checkout $([ "$main_before" = "$main_held" ] && echo 'was as before' || echo 'had changed'); log: «$(tr '\n' '|' <<<"$OUT" | cut -c1-200)»"
[ $RC = 0 ] && [ "$(tail -n 1 <<<"$OUT")" = "exit=0" ] && grep -q '^paths 8, conflicts 0, conflict-marker files: 0$' <<<"$OUT" && grep -q '^  deleted: gone.txt$' <<<"$OUT" \
  && [ ! -e "$M/gone.txt" ] && [ "$(cat "$M/new.txt")" = new ] && [ "$(cat "$M/same.txt")" = both ] && [ "$(sed -n 2p "$M/clash.txt")" = "b (both)" ] && [ "$(head -1 "$M/keep.txt")" = "one (lane)" ] && [ "$(sed -n 3p "$M/keep.txt")" = "three (main)" ] \
  && [ "$(cat "$M/m1.txt")$(cat "$M/m2.txt")" = firstsecond ] && [ "$(grep -c $'\r$' "$M/crlf.txt")" = 3 ] && [ "$(cat "$M/extra.txt")" = extra ] && git -C "$M" diff --cached --quiet && hex "$(cat "$WORK/GATE7/main-snapshot-before.tree")" && [ -z "$(locks)" ] \
  && ok "X7 merge_to_my_local_branch.sh GATE7: 8 paths, 0 conflicts, 0 marker files, exit=0; the primary checkout holds the gate's 8 paths beside its own, nothing is staged, its snapshot before the merge is written, no lock is left" \
  || ko X7 "$(show) staged: $(git -C "$M" diff --cached --name-only | tr '\n' ' ') locks: $(locks)"

# X13: merge-to-my-local-branch never snapshots a gate that a merge-in-gate is writing — the gate's lock held by «Lane 3», one of its two paths written
hold GATE7.port-lock "Lane 3"; printf 'one\n' > "$G/g1.txt"; main_before=$(tree_now "$M")
start "$W/mm13.log" merge_to_my_local_branch.sh GATE7; waiting_for "$W/mm13.log" "Lane 3"
main_held=$(tree_now "$M"); printf 'two\n' > "$G/g2.txt"; free GATE7.port-lock; ended "$W/mm13.log"
[ "$STATE" = waiting ] && [ "$main_before" = "$main_held" ] && [ "$(tail -n 1 <<<"$OUT")" = "exit=0" ] && [ "$(cat "$M/g1.txt" "$M/g2.txt" 2>/dev/null | tr '\n' ' ')" = "one two " ] && [ -z "$(locks)" ] \
  && ok "X13 merge_to_my_local_branch.sh started while the gate's own merge lock is held waits («waiting for Lane 3»), leaves the primary checkout as it was meanwhile, and once the lock is free merges both of that merge's paths, exit=0" \
  || ko X13 "while the lock was held merge-to-my-local-branch was «$STATE» and the primary checkout $([ "$main_before" = "$main_held" ] && echo 'was as before' || echo 'had changed'); it holds «$(cat "$M/g1.txt" "$M/g2.txt" 2>/dev/null | tr '\n' ' ')» of «one two»; last line «$(tail -n 1 <<<"$OUT")»; locks: $(locks)"

# X8: merge3.sh — a patch against HEAD (line 5) over a checkout whose file differs on lines 1 and 3
cp "$M/keep.txt" "$W/keep.now"; printf 'one\ntwo\nthree\nfour\nfive (patch)\n' > "$M/keep.txt"; git -C "$M" diff HEAD -- keep.txt > "$W/p.patch" 2>/dev/null; cp "$W/keep.now" "$M/keep.txt"
ours=$(tree_now "$M")
OUT=$(bash "$K/merge3.sh" "$M" "$ours" "$W/p.patch" keep.txt 2>&1); RC=$?; OUT=${OUT//$'\r'/}
[ $RC = 0 ] && grep -q '^  merged: keep.txt$' <<<"$OUT" && [ "$(tail -n 1 <<<"$OUT")" = "conflicts: 0" ] && [ "$(tr '\n' '|' < "$M/keep.txt")" = "one (lane)|two|three (main)|four|five (patch)|" ] && [ -z "$(ls "$W" | grep 'm3-')" ] \
  && ok "X8 merge3.sh: the patch's line and the checkout's two lines are all in the file, «merged: keep.txt», «conflicts: 0», exit 0, no temporary file left" || ko X8 "$(show) file: «$(tr '\n' '|' < "$M/keep.txt")»"

# X11: make_gate.sh takes the primary checkout's merge lock for its snapshot
hold main.port-lock "merge-to-my-local-branch GATE7"
start "$W/gate8.log" make_gate.sh 8; waiting_for "$W/gate8.log" "merge-to-my-local-branch GATE7"
early=""; [ -e "$LANES/GATE8" ] && early=" the gate's folder"; [ -e "$WORK/GATE8/base.tree" ] && early="$early base.tree"
free main.port-lock; ended "$W/gate8.log"
[ "$STATE" = waiting ] && [ -z "$early" ] && [ "$(tail -n 1 <<<"$OUT")" = "exit=0" ] && [ -d "$LANES/GATE8" ] && hex "$(cat "$WORK/GATE8/base.tree" 2>/dev/null)" && [ -z "$(locks)" ] \
  && ok "X11 make_gate.sh started while the primary checkout's merge lock is held waits («waiting for merge-to-my-local-branch GATE7»), makes no folder and no base tree meanwhile, and once the lock is free makes the gate, exit=0" \
  || ko X11 "while the lock was held make_gate.sh was «$STATE» and had made:${early:- nothing}; log's last line «$(tail -n 1 <<<"$OUT")»; locks: $(locks)"

# X10: port_lane.sh alone, outside the gate's lock, merges nothing
gate_before=$(tree_now "$G"); merged_before=$(cat "$WORK/L8/merged.tree")
run port_lane.sh GATE7 8
[ $RC = 2 ] && grep -q 'port_locked.sh' <<<"$OUT" && [ "$gate_before" = "$(tree_now "$G")" ] && [ "$(cat "$WORK/L8/merged.tree")" = "$merged_before" ] \
  && ok "X10 port_lane.sh run alone is refused: exit 2, its message names port_locked.sh, the gate and merged.tree are as they were" || ko X10 "$(show) the gate $([ "$gate_before" = "$(tree_now "$G")" ] && echo 'is as it was' || echo 'changed')"

# X14: git merge-file itself fails (exit 255, with output) — never a conflict, never written over a file, nothing after it is merged
bad=""
keep_before=$(sums "$M" keep.txt)
OUT=$(KIT_FLOW_FAIL=merge-file PATH="$W/stubs:$PATH" bash "$K/merge3.sh" "$M" "$ours" "$W/p.patch" keep.txt 2>&1); RC=$?; OUT=${OUT//$'\r'/}
[ $RC = 255 ] && grep -q '^merge-file failed (255): keep.txt$' <<<"$OUT" && [ "$keep_before" = "$(sums "$M" keep.txt)" ] && [ -z "$(ls "$W" | grep 'm3-')" ] || bad="$bad merge3.sh: $(show) keep.txt $([ "$keep_before" = "$(sums "$M" keep.txt)" ] && echo 'as it was' || echo 'written over');"
run cut_lane.sh GATE7 14
printf 'one (lane 14)\ntwo\n' > "$L14/keep.txt"; printf 'n1\n' > "$L14/n1.txt"; printf 'n2\n' > "$L14/n2.txt"
gate_before=$(tree_now "$G"); keep_before=$(sums "$G" keep.txt)
failing merge-file port_locked.sh GATE7 14
[ "$(tail -n 1 <<<"$OUT")" = "exit=1" ] && [ "$(grep -c '^merge-file failed (255): .*/keep.txt$' <<<"$OUT")" = 1 ] && [ "$(grep -c '^merge-file failed' <<<"$OUT")" = 1 ] && grep -q '^merge aborted; earlier paths may have changed$' <<<"$OUT" && ! grep -q '^paths ' <<<"$OUT" \
  && [ ! -e "$WORK/L14/merged.tree" ] && [ "$keep_before" = "$(sums "$G" keep.txt)" ] && [ "$gate_before" = "$(tree_now "$G")" ] && [ ! -e "$G/n1.txt" ] && [ -z "$(locks)" ] \
  || bad="$bad port_locked.sh: $(show) merged.tree $([ -e "$WORK/L14/merged.tree" ] && echo written || echo 'not written'), the gate $([ "$gate_before" = "$(tree_now "$G")" ] && echo 'as it was' || echo 'changed'), locks: $(locks);"
main_before=$(tree_now "$M"); clash_before=$(sums "$M" clash.txt)
failing merge-file merge_to_my_local_branch.sh GATE7
[ $RC = 1 ] && [ "$(tail -n 1 <<<"$OUT")" = "exit=1" ] && [ "$(grep -c '^merge-file failed (255): .*/clash.txt$' <<<"$OUT")" = 1 ] && [ "$(grep -c '^merge-file failed' <<<"$OUT")" = 1 ] && grep -q '^merge aborted; earlier paths may have changed$' <<<"$OUT" && ! grep -q '^paths ' <<<"$OUT" \
  && [ "$clash_before" = "$(sums "$M" clash.txt)" ] && [ "$main_before" = "$(tree_now "$M")" ] && [ -z "$(locks)" ] \
  || bad="$bad merge_to_my_local_branch.sh: $(show) the primary checkout $([ "$main_before" = "$(tree_now "$M")" ] && echo 'as it was' || echo 'changed'), locks: $(locks);"
[ -z "$bad" ] && ok "X14 a git merge-file that fails (exit 255) is no conflict: merge3.sh exits 255 and leaves its file byte for byte; port_locked.sh and merge_to_my_local_branch.sh say «merge-file failed (255): …» once and «merge aborted; earlier paths may have changed», end exit=1 before the next path, and write no file, no merged.tree and no «paths …» line" || ko X14 "$bad"

# X17: the merge is clean and its destination cannot be written (the file is read-only) — never a merged path, nothing after it is merged
bad=""
# merge_file itself, its two ways of writing (0: a copy; checkout: git's checkout of the merged blob): three equal sides, so the merge is clean
mkdir -p "$W/mf" && git init -q "$W/mf"; printf 'a\nb\n' > "$W/mf/o"; cp "$W/mf/o" "$W/mf/b"; cp "$W/mf/o" "$W/mf/t"; printf 'old\n' > "$W/mf/dest"; chmod a-w "$W/mf/dest"
( : >> "$W/mf/dest" ) 2>/dev/null && bad="$bad a read-only file takes a write here, so the case proves nothing;"
dest_before=$(sums "$W/mf" dest)
for ends in 0 checkout; do
  OUT=$(bash -c 'source "$1/common.sh"; merge_file "$2/o" "$2/b" "$2/t" "$2/dest" "$3" "$2/out" "$2" dest' _ "$K" "$W/mf" $ends 2>&1); RC=$?; OUT=${OUT//$'\r'/}
  [ $RC = 128 ] && grep -qxF "write failed: $W/mf/dest" <<<"$OUT" && [ "$dest_before" = "$(sums "$W/mf" dest)" ] || bad="$bad merge_file with $ends: $(show);"
done
chmod u+w "$W/mf/dest"
keep_before=$(sums "$M" keep.txt); chmod a-w "$M/keep.txt"
OUT=$(bash "$K/merge3.sh" "$M" "$ours" "$W/p.patch" keep.txt 2>&1); RC=$?; OUT=${OUT//$'\r'/}; chmod u+w "$M/keep.txt"
[ $RC = 128 ] && grep -q '^write failed: keep.txt$' <<<"$OUT" && ! grep -q 'merged: ' <<<"$OUT" && [ "$keep_before" = "$(sums "$M" keep.txt)" ] && [ -z "$(ls "$W" | grep 'm3-')" ] || bad="$bad merge3.sh: $(show);"
gate_before=$(tree_now "$G"); keep_before=$(sums "$G" keep.txt); chmod a-w "$G/keep.txt"
run port_locked.sh GATE7 14; chmod u+w "$G/keep.txt"
[ "$(tail -n 1 <<<"$OUT")" = "exit=1" ] && [ "$(grep -c '^write failed: .*/keep.txt$' <<<"$OUT")" = 1 ] && [ "$(grep -c '^write failed' <<<"$OUT")" = 1 ] && grep -q '^merge aborted; earlier paths may have changed$' <<<"$OUT" && ! grep -q '^paths ' <<<"$OUT" \
  && [ ! -e "$WORK/L14/merged.tree" ] && [ "$keep_before" = "$(sums "$G" keep.txt)" ] && [ "$gate_before" = "$(tree_now "$G")" ] && [ ! -e "$G/n1.txt" ] && [ -z "$(locks)" ] \
  || bad="$bad port_locked.sh: $(show) merged.tree $([ -e "$WORK/L14/merged.tree" ] && echo written || echo 'not written'), the gate $([ "$gate_before" = "$(tree_now "$G")" ] && echo 'as it was' || echo 'changed'), locks: $(locks);"
main_before=$(tree_now "$M"); clash_before=$(sums "$M" clash.txt); chmod a-w "$M/clash.txt"
run merge_to_my_local_branch.sh GATE7; chmod u+w "$M/clash.txt"
[ $RC = 1 ] && [ "$(tail -n 1 <<<"$OUT")" = "exit=1" ] && [ "$(grep -c '^write failed: .*/clash.txt$' <<<"$OUT")" = 1 ] && [ "$(grep -c '^write failed' <<<"$OUT")" = 1 ] && grep -q '^merge aborted; earlier paths may have changed$' <<<"$OUT" && ! grep -q '^paths ' <<<"$OUT" \
  && [ "$clash_before" = "$(sums "$M" clash.txt)" ] && [ "$main_before" = "$(tree_now "$M")" ] && [ -z "$(locks)" ] \
  || bad="$bad merge_to_my_local_branch.sh: $(show) the primary checkout $([ "$main_before" = "$(tree_now "$M")" ] && echo 'as it was' || echo 'changed'), locks: $(locks);"
[ -z "$bad" ] && ok "X17 a clean merge whose destination cannot be written (a read-only file) is no merged path: merge_file returns 128 with «write failed: …» for both of its ways of writing (0 and checkout); merge3.sh exits 128 with that line and no «merged: …», its file left byte for byte; port_locked.sh and merge_to_my_local_branch.sh say «write failed: …» once and «merge aborted; earlier paths may have changed», end exit=1 before the next path, and write no merged.tree and no «paths …» line" || ko X17 "$(sed "s|$W|<work>|g" <<<"$bad" | cut -c1-1200)"

# X15: a cut that failed after its worktree was made is not «already cut» and not «already made» — the tree file is the completion record
bad=""; n=20
for how in diff-empty diff-partial apply; do
  n=$((n + 1))
  for s in "cut_lane.sh GATE7 $n|$LANES/L$n|$WORK/L$n/baseline.tree" "make_gate.sh $n|$LANES/GATE$n|$WORK/GATE$n/base.tree"; do
    IFS='|' read -r cmd folder record <<<"$s"
    failing "$how" $cmd; first="exit $RC, $([ -e "$record" ] && echo 'a record' || echo 'no record'), $([ -d "$folder" ] && echo 'the worktree made' || echo 'no worktree')"
    run $cmd
    [ "$first" = "exit 1, no record, the worktree made" ] && [ $RC = 1 ] && grep -q "^incomplete worktree: $folder; completion record missing or invalid$" <<<"$OUT" && [ "$(tail -n 1 <<<"$OUT")" = "exit=1" ] && [ ! -e "$record" ] && [ -d "$folder" ] && [ -z "$(locks)" ] \
      || bad="$bad ${cmd%% *} ($how): first run «$first», the rerun $(show);"
  done
done
echo 0000000000000000000000000000000000000000 > "$WORK/L21/baseline.tree"; run cut_lane.sh GATE7 21
[ $RC = 1 ] && grep -q '^incomplete worktree: ' <<<"$OUT" || bad="$bad cut_lane.sh with a record that names no tree: $(show);"
[ -z "$bad" ] && ok "X15 cut_lane.sh and make_gate.sh, each with the patch not made (no output), not made (a part of it printed) and not applied: the first run exits 1 with the worktree made and no tree file, the rerun says «incomplete worktree: …; completion record missing or invalid», exit=1, and removes nothing; a tree file that names no tree is no record either" || ko X15 "$(sed "s|$W|<work>|g" <<<"$bad" | cut -c1-900)"

# X16: a lock another holds is never taken — each script gives up after its limit (45 or 180 tries, 20 s apart: 15 or 60 minutes), says who holds it, ends exit=9, writes nothing and leaves only the holder's lock
bad=""
# refused <held lock's name> <its owner> <the «not taken» line> <tries> <the folder the script would have made — «none» when it makes none> <script> <arguments>
refused() {
  local name="$1" owner="$2" line="$3" tries="$4" absent="$5"; shift 5
  hold "$name" "$owner"; quick "$@"
  [ $RC = 9 ] && grep -qxF "waiting for $owner" <<<"$OUT" && grep -qxF "$line" <<<"$OUT" && [ "$(tail -n 1 <<<"$OUT")" = "exit=9" ] && [ "$(sort "$W/sleeps.txt" | uniq -c | tr -s ' ')" = " $tries 20" ] \
    && [ ! -e "$absent" ] && [ "$(locks)" = "$name $name.owner " ] && [ "$(cat "$LANES/$name.owner")" = "$owner" ] \
    || bad="$bad $1 with $name held: $(show) pauses: $(sort "$W/sleeps.txt" | uniq -c | tr -s ' ' | tr '\n' ',') locks: $(locks);"
  free "$name"
}
main_before=$(tree_now "$M")
refused cut.lock "Lane 1 cut" "cut lock not taken after 15 minutes (held by Lane 1 cut)" 45 "$LANES/L31" cut_lane.sh GATE7 31
refused GATE7.port-lock "Lane 1" "merge lock of GATE7 not taken after 15 minutes (held by Lane 1)" 45 "$LANES/L31" cut_lane.sh GATE7 31
refused main.port-lock "Gate 9" "merge lock of main not taken after 15 minutes (held by Gate 9)" 45 "$LANES/GATE31" make_gate.sh 31
refused main.port-lock "Gate 9" "merge lock of main not taken after 15 minutes (held by Gate 9)" 45 "$LANES/none" merge_to_my_local_branch.sh GATE7
refused GATE7.port-lock "Lane 1" "merge lock of GATE7 not taken after 15 minutes (held by Lane 1)" 45 "$LANES/none" merge_to_my_local_branch.sh GATE7
refused GATE7.port-lock "Lane 1" "lock not taken after 60 minutes (held by Lane 1)" 180 "$LANES/none" port_locked.sh GATE7 8
[ "$main_before" = "$(tree_now "$M")" ] || bad="$bad the primary checkout changed;"
[ -z "$bad" ] && ok "X16 a lock another holds, the pauses counted instead of waited: cut_lane.sh (the cut lock, the gate's merge lock), make_gate.sh (the primary checkout's merge lock) and merge_to_my_local_branch.sh (both merge locks) give up after 45 tries of 20 s, port_locked.sh after 180 — each names the holder, ends exit=9, makes nothing and leaves the holder's lock alone and none of its own" || ko X16 "$(sed "s|$W|<work>|g" <<<"$bad" | cut -c1-900)"

# X18: the permanent work folder, for real — PIPELINE_WORK unset, the branch CRs/the change request, the work root beside the scratch primary
perm() { OUT=$(env -u PIPELINE_WORK -u KIT_WORK KIT_LANES="$LANES" bash "$K/$1" "${@:2}" 2>&1); RC=$?; OUT=${OUT//$'\r'/}; }
D="$W/work/the change request"
perm cut_lane.sh GATE7 41; made="$RC $(tail -n 1 <<<"$OUT")"
printf 'forty-one\n' > "$LANES/L41/n41.txt" 2>/dev/null
perm port_locked.sh GATE7 41
[ "$made" = "0 exit=0" ] && hex "$(cat "$D/L41/baseline.tree" 2>/dev/null)" && [ -f "$D/l41.vitest.config.mts" ] && [ ! -e "$WORK/L41" ] && [ "$(tail -n 1 <<<"$OUT")" = "exit=0" ] && grep -q '^paths 1, conflicts 0$' <<<"$OUT" \
  && [ "$(cat "$G/n41.txt" 2>/dev/null)" = forty-one ] && hex "$(cat "$D/L41/merged.tree" 2>/dev/null)" && [ -z "$(locks)" ] \
  && ok "X18 with PIPELINE_WORK unset, cut_lane.sh and port_locked.sh take the permanent folder <work root>/the change request (the branch's number): the lane's baseline tree, its vitest wrapper and its merged tree are written there, nothing under the work folder the other cases name, and the lane's new file is in the gate" \
  || ko X18 "the private-git step: $made; the merge: $(show); in the permanent folder: $(ls "$D" "$D/L41" 2>/dev/null | tr '\n' ' ')"

# X19: the gate's item, through the stand-in, asked in the primary checkout
STUB="bash $R/tools/pipeline/checks/stub-boards.sh"; CALLS="$W/boards-calls.txt"; MAIN=$(cd "$M" && pwd); rm -f "$CALLS"
KIT_BOARDS="$STUB" BOARDS_CALLS="$CALLS" BOARDS_EXIT=1 run make_gate.sh 50; made="$RC $(tail -n 1 <<<"$OUT")"; first="$OUT"
KIT_BOARDS="$STUB" BOARDS_CALLS="$CALLS" run make_gate.sh 50
[ "$made" = "0 exit=0" ] && [ -d "$LANES/GATE50" ] && hex "$(cat "$WORK/GATE50/base.tree" 2>/dev/null)" && grep -q '^Boards gate: exit 1; the step goes on$' <<<"$first" \
  && [ $RC = 0 ] && grep -q '^already made: ' <<<"$OUT" && [ "$(tail -n 1 <<<"$OUT")" = "exit=0" ] && [ "$(cat "$CALLS" 2>/dev/null)" = "$MAIN"$'\t'"gate GATE50"$'\n'"$MAIN"$'\t'"gate GATE50" ] \
  && ok "X19 make_gate.sh 50 asks Boards «gate GATE50» in the primary checkout once the gate is made, and again on a rerun («already made»); with the tool failing the gate is still made and the exit stays 0, the failure said" \
  || ko X19 "first: $made «$(tr '\n' '|' <<<"$first" | sed "s|$W|<work>|g" | cut -c1-300)»; rerun: $(show); asked «$(tr '\t\n' '>|' < "$CALLS" 2>/dev/null | sed "s|$W|<work>|g")»"

# X22: Azure refusing the token stops make_gate.sh with that exit, the gate made and left as it is, and on a rerun too
KIT_BOARDS="$STUB" BOARDS_EXIT=3 run make_gate.sh 51; made="$RC $(tail -n 1 <<<"$OUT")"; first="$OUT"
KIT_BOARDS="$STUB" BOARDS_EXIT=3 run make_gate.sh 51
[ "$made" = "3 exit=3" ] && [ -d "$LANES/GATE51" ] && hex "$(cat "$WORK/GATE51/base.tree" 2>/dev/null)" && grep -q '^Boards gate: Azure refused the token$' <<<"$first" \
  && [ $RC = 3 ] && grep -q '^already made: ' <<<"$OUT" && [ "$(tail -n 1 <<<"$OUT")" = "exit=3" ] \
  && ok "X22 with Azure refusing the token, make_gate.sh 51 makes the gate and stops with exit 3, and its rerun stops the same way" \
  || ko X22 "first: $made «$(tr '\n' '|' <<<"$first" | sed "s|$W|<work>|g" | cut -c1-300)»; rerun: $(show)"

# X23: lane 15 holds a staged rename (git mv into moved/), a new file whose name git status would quote (a space,
# Arabic letters) and a one-line edit; its snapshot lists the new names; a merge whose every snapshot «git add» fails stops and
# writes nothing; then the merge carries all three into the gate
bad=""; L15="$LANES/L15"; src=move.txt; dst=moved/renamed.txt; ar="ملف جديد.txt"
run cut_lane.sh GATE7 15
[ "$(tail -n 1 <<<"$OUT")" = "exit=0" ] || bad="$bad the cut: $(show);"
# the source's bytes as git holds them: the lane's checkout wrote them with CRLF (core.autocrlf); at the new path (eol=lf) the
# checkout's bytes, which a merge writes, are git's own
moved_sum=$(git -C "$L15" show "HEAD:$src" 2>&1 | cksum)
mkdir -p "$L15/moved" && git -C "$L15" mv -- "$src" "$dst" 2>/dev/null || bad="$bad git mv $src $dst failed;"
printf 'سطر جديد\n' > "$L15/$ar"; printf 'p\nq (lane 15)\nr\n' > "$L15/edit.txt"; ar_sum=$(sums "$L15" "$ar")
lane_tree=$(tree_now "$L15")
if hex "$lane_tree"; then
  for want in "$dst|1" "$ar|1" "$src|0"; do
    n=$(git -C "$L15" ls-tree -r -z --name-only "$lane_tree" | grep -zcxF -- "${want%|*}")
    [ "$n" = "${want##*|}" ] || bad="$bad the lane's snapshot lists «${want%|*}» $n time(s), not ${want##*|};"
  done
else bad="$bad the lane's snapshot of the rename is no tree id «$(sed "s|$W|<work>|g" <<<"$lane_tree")»;"; fi
gate_before=$(tree_now "$G"); gate_before_rc=$?
SNAPSHOT_PAUSE_SECONDS=0 failing add port_locked.sh GATE7 15
gate_after=$(tree_now "$G"); gate_after_rc=$?
[ "$(tail -n 1 <<<"$OUT")" = "exit=1" ] || bad="$bad the merge with «git add» failing did not stop: $(show);"
grep -q 'could not be snapshotted' <<<"$OUT" || bad="$bad the merge with «git add» failing never said «could not be snapshotted»: $(show);"
[ $gate_before_rc = 0 ] || bad="$bad the gate's snapshot before the failing merge: exit $gate_before_rc;"
[ $gate_after_rc = 0 ] || bad="$bad the gate's snapshot after the failing merge: exit $gate_after_rc;"
hex "$gate_before" || bad="$bad the gate's snapshot before the failing merge is no tree id;"
hex "$gate_after" || bad="$bad the gate's snapshot after the failing merge is no tree id;"
[ "$gate_before" = "$gate_after" ] || bad="$bad the failing merge changed the gate;"
[ ! -e "$WORK/L15/merged.tree" ] || bad="$bad the failing merge wrote merged.tree;"
[ -z "$(locks)" ] || bad="$bad the failing merge left locks: $(locks);"
run port_locked.sh GATE7 15
[ "$(tail -n 1 <<<"$OUT")" = "exit=0" ] || bad="$bad the merge: $(show);"
[ "$(cksum < "$G/$dst" 2>&1)" = "$moved_sum" ] || bad="$bad the rename's $dst in the gate is not the lane's $src;"
[ ! -e "$G/$src" ] || bad="$bad the rename's source $src is still in the gate;"
[ "$(sums "$G" "$ar")" = "$ar_sum" ] || bad="$bad «$ar» in the gate is not the lane's;"
grep -q '^q (lane 15)' "$G/edit.txt" || bad="$bad the edited line of edit.txt is not in the gate;"
hex "$(cat "$WORK/L15/merged.tree" 2>/dev/null)" || bad="$bad merged.tree holds no tree id;"
[ -z "$(locks)" ] || bad="$bad the merge left locks: $(locks);"
[ -z "$bad" ] && ok "X23 a lane holding a staged rename (git mv into moved/), a new file «$ar» and a one-line edit: its snapshot lists the rename's destination and «$ar» once each and the source not at all; port_locked.sh with every snapshot «git add» failing ends exit=1 with «could not be snapshotted», the gate as it was, no merged.tree and no lock; then it ends exit=0 with the renamed file's bytes at $dst, $src gone, «$ar» byte for byte and the edit in the gate, merged.tree written, no lock left" \
  || ko X23 "$(sed "s|$W|<work>|g" <<<"$bad" | cut -c1-1200)"

# X9: each shared step is spelled once, in common.sh — the lines that are not comments
P="$R/tools/pipeline"
holders() { grep -lE -- "$1" "$P"/*.sh | while read -r f; do grep -vE '^\s*#' "$f" | grep -qE -- "$1" && basename "$f"; done | tr '\n' ' '; }
mf=$(holders 'git( -C "[^"]*")? merge-file'); wa=$(holders 'worktree add'); jn=$(holders 'ItemType Junction'); pl=$(holders '\.port-lock'); cl=$(holders 'cut\.lock'); lp=$(holders 'diff --name-(status|only) --no-renames')
[ "$mf" = "common.sh " ] && [ "$wa" = "common.sh " ] && [ "$jn" = "common.sh " ] && [ "$pl" = "common.sh " ] && [ "$cl" = "common.sh " ] && [ "$lp" = "common.sh " ] \
  && ok "X9 «git merge-file», «worktree add», the junction, the two locks' names and the loop over a tree's changed paths are each written in common.sh alone" || ko X9 "merge-file: $mf| worktree add: $wa| junction: $jn| .port-lock: $pl| cut.lock: $cl| the loop over changed paths: $lp"

unlink_packages
exit $failed

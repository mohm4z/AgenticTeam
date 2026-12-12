#!/bin/bash
# The board's record of a merge-to-my-local-branch, run for real (Lane 235 — EH-70): bash main-record.check.sh <tree>
# make_gate.sh and merge_to_my_local_branch.sh of <tree> are copied into a scratch repository under $PIPELINE_WORK/checks-work/main-record/
# (a scratch primary checkout main/, its lanes folder lanes/, its work folder work/ — the way kit-flow.check.sh builds them) and
# merge_to_my_local_branch.sh is run there: the marker <work>/<gate>/merge-to-my-local-branch.running while it runs, its line in <work>/MAIN.jsonl when it
# ends. The run is held open by the gate's own merge lock, a folder this check makes by hand and removes itself (R1's «pause the
# check can observe»); a second run that never gets the primary checkout's lock has its pauses between tries recorded instead of
# waited (the way kit-flow.check.sh's X16 counts them). Nothing of <tree> or of any real checkout is written. One line per case,
# PASS or FAIL; exit 1 when any fails.
: "${PIPELINE_WORK:?PIPELINE_WORK is not set: the checks keep their scratch folders under it}"
R="$(cd "$1" && pwd)"; mkdir -p "$PIPELINE_WORK/checks-work" && W="$(cd "$PIPELINE_WORK/checks-work" && pwd)/main-record"
# an earlier run's junction is removed as a link first: a recursive delete would follow it
unlink_packages() { local j; for j in "$W"/lanes/*/frontend/project-web/node_modules; do [ -e "$j" ] && cmd //c rmdir "$(cygpath -w "$j")" >/dev/null 2>&1; done; }
unlink_packages
rm -rf "$W"; mkdir -p "$W/main/tools/pipeline" "$W/main/frontend/project-web/node_modules/vitest" "$W/lanes" "$W/work"
M="$W/main"; LANES="$W/lanes"; WORK="$W/work"; K="$M/tools/pipeline"; G="$LANES/GATE7"; REC="$WORK/MAIN.jsonl"; MARK="$WORK/GATE7/merge-to-my-local-branch.running"
cp "$R/tools/pipeline/"*.sh "$K/"
# a work item: every script runs from the scratch primary checkout, never the caller's — a caller on a sprint or task branch is its
# own home checkout (home_checkout), and the scripts would name its folders, not the scratch ones
cd "$M" || { echo "FAIL setup — the scratch primary checkout"; exit 1; }
failed=0
ok() { echo "PASS $1"; }; ko() { echo "FAIL $1 — $2"; failed=1; }
run() { OUT=$(env KIT_LANES="$LANES" PIPELINE_WORK="$WORK" bash "$K/$1" "${@:2}" 2>&1); RC=$?; OUT=${OUT//$'\r'/}; }
start() { env KIT_LANES="$LANES" PIPELINE_WORK="$WORK" bash "$K/$2" "${@:3}" > "$1" 2>&1 & PID=$!; }
waiting_for() { local i; STATE=ended; for i in $(seq 1 120); do grep -q "^waiting for $2" "$1" 2>/dev/null && { STATE=waiting; return; }; kill -0 $PID 2>/dev/null || return; sleep 1; done; }
ended() { wait $PID; RC=$?; OUT=$(tr -d '\r' < "$1"); }
hold() { mkdir "$LANES/$1"; echo "$2" > "$LANES/$1.owner"; }
free() { rm -rf "$LANES/$1" "$LANES/$1.owner"; }
quick() { : > "$W/sleeps.txt"; OUT=$( sleep() { echo "$1" >> "$KIT_FLOW_SLEEPS"; }; export -f sleep; env KIT_FLOW_SLEEPS="$W/sleeps.txt" KIT_LANES="$LANES" PIPELINE_WORK="$WORK" bash "$K/$1" "${@:2}" 2>&1 ); RC=$?; OUT=${OUT//$'\r'/}; }
show() { echo "exit $RC «$(tr '\n' '|' <<<"$OUT" | sed "s|$W|<work>|g" | cut -c1-300)»"; }
locks() { ls "$LANES" | grep -E 'lock' | tr '\n' ' '; }
iso() { grep -qE '^[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z$' <<<"$1"; }
# line <n>: the n-th line of MAIN.jsonl as «gate paths conflicts markers exit», or «bad: …» when it is not the six fields of R1
line() { python -I -c '
import json, re, sys
try: rows = open(sys.argv[1], encoding="utf-8").read().splitlines()
except OSError: rows = []
n = int(sys.argv[2])
if len(rows) < n: print("bad: no line %d of %d" % (n, len(rows))); sys.exit()
o = json.loads(rows[n - 1])
ints = all(type(o.get(k)) is int and o[k] >= 0 for k in ("paths", "conflicts", "markers")) and type(o.get("exit")) is int
if sorted(o) != ["at", "conflicts", "exit", "gate", "markers", "paths"] or not ints or not re.fullmatch(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ", str(o.get("at"))):
    print("bad: " + rows[n - 1]); sys.exit()
print(o["gate"], o["paths"], o["conflicts"], o["markers"], o["exit"])' "$REC" "$1" 2>&1; }
count() { [ -f "$REC" ] && wc -l < "$REC" | tr -d ' ' || echo 0; }

# the scratch primary checkout: three files at HEAD beside the kit's copies, built with git's plumbing only
export GIT_AUTHOR_NAME=kit-check GIT_AUTHOR_EMAIL=kit-check GIT_COMMITTER_NAME=kit-check GIT_COMMITTER_EMAIL=kit-check
git init -q "$M" && git -C "$M" config core.autocrlf true || { echo "FAIL setup — git init"; exit 1; }
printf 'node_modules/\n' > "$M/.gitignore"; printf 'one\ntwo\nthree\n' > "$M/keep.txt"; printf 'a\nb\nc\n' > "$M/clash.txt"
printf 'export default {}\n' > "$M/frontend/project-web/vite.config.ts"; printf 'module.exports = {}\n' > "$M/frontend/project-web/node_modules/vitest/index.js"
tree_now() { bash -c 'source "$1/common.sh"; snapshot_tree "$2" "$3"' _ "$K" "$1" "$W/idx-probe"; }
c0=$(git -C "$M" commit-tree -m empty "$(git -C "$M" mktree < /dev/null)") && git -C "$M" update-ref HEAD "$c0" \
  && T0=$(tree_now "$M") && c1=$(git -C "$M" commit-tree -m base -p "$c0" "$T0") && git -C "$M" update-ref HEAD "$c1" && git -C "$M" read-tree HEAD \
  || { echo "FAIL setup — the scratch repository could not be built"; exit 1; }
run make_gate.sh 7
[ $RC = 0 ] && [ -d "$G" ] || { echo "FAIL setup — make_gate.sh 7: $(show)"; unlink_packages; exit 1; }

# R1, A1: a stale marker of this gate and one of another gate, then a run held open by the gate's own lock
mkdir -p "$WORK/GATE5"; echo "2026-01-01T00:00:00Z" > "$MARK"; echo "2026-01-01T00:00:00Z" > "$WORK/GATE5/merge-to-my-local-branch.running"
printf 'one (gate)\ntwo\nthree\n' > "$G/keep.txt"
hold GATE7.port-lock "Lane 3"
start "$W/a.log" merge_to_my_local_branch.sh GATE7; waiting_for "$W/a.log" "Lane 3"
during=$(cat "$MARK" 2>/dev/null | tr -d '\r')
[ "$STATE" = waiting ] && iso "$during" && [ "$during" != "2026-01-01T00:00:00Z" ] && [ ! -e "$WORK/GATE5/merge-to-my-local-branch.running" ] && [ "$(count)" = 0 ] \
  && ok "M1 while a run waits for the gate's lock (it holds the primary checkout's), <work>/GATE7/merge-to-my-local-branch.running holds its start ($during, UTC ISO 8601) in place of the stale one, the other gate's stale marker is gone, and nothing is recorded yet" \
  || ko M1 "the run was «$STATE»; the marker holds «$during»; the other gate's marker $([ -e "$WORK/GATE5/merge-to-my-local-branch.running" ] && echo 'is still there' || echo 'is gone'); MAIN.jsonl lines: $(count); log «$(tr '\n' '|' < "$W/a.log" | cut -c1-200)»"

# B1, B2, C3: a second run that never gets the primary checkout's lock leaves the first run's marker as it was
quick merge_to_my_local_branch.sh GATE7
[ $RC = 9 ] && [ "$(tail -n 1 <<<"$OUT")" = "exit=9" ] && [ "$(cat "$MARK" 2>/dev/null | tr -d '\r')" = "$during" ] && [ "$(count)" = 1 ] && [ "$(line 1)" = "GATE7 0 0 0 9" ] \
  && ok "M2 a second run refused the primary checkout's lock (45 tries, the pauses counted) ends exit=9, leaves the first run's marker as it was, and records one line: GATE7, paths 0, conflicts 0, markers 0, exit 9" \
  || ko M2 "$(show) marker «$(cat "$MARK" 2>/dev/null)» (was «$during»); MAIN.jsonl lines $(count), line 1 «$(line 1)»"

free GATE7.port-lock; ended "$W/a.log"
[ $RC = 0 ] && [ "$(tail -n 1 <<<"$OUT")" = "exit=0" ] && [ ! -e "$MARK" ] && [ "$(count)" = 2 ] && [ "$(line 2)" = "GATE7 1 0 0 0" ] && [ -z "$(locks)" ] \
  && ok "M3 once the gate's lock is free the first run merges clean (exit=0): its marker is gone, its line follows the refused run's — GATE7, paths 1, conflicts 0, markers 0, exit 0 — and no lock is left" \
  || ko M3 "$(show) marker $([ -e "$MARK" ] && echo 'left' || echo 'gone'); MAIN.jsonl lines $(count), line 2 «$(line 2)»; locks: $(locks)"

# a failed run: the gate and the primary checkout change the same line
printf 'a\nb (gate)\nc\n' > "$G/clash.txt"; printf 'a\nb (main)\nc\n' > "$M/clash.txt"
run merge_to_my_local_branch.sh GATE7
[ $RC = 1 ] && [ "$(tail -n 1 <<<"$OUT")" = "exit=1" ] && [ ! -e "$MARK" ] && [ "$(count)" = 3 ] && [ "$(line 3)" = "GATE7 2 1 1 1" ] && [ -z "$(locks)" ] \
  && ok "M4 a run that stops on a conflict (exit=1) removes its marker too and records GATE7, paths 2, conflicts 1, markers 1, exit 1" \
  || ko M4 "$(show) marker $([ -e "$MARK" ] && echo 'left' || echo 'gone'); MAIN.jsonl lines $(count), line 3 «$(line 3)»; locks: $(locks)"

# a refusal of the arguments is no run
run merge_to_my_local_branch.sh GATE99
[ $RC = 1 ] && [ "$(count)" = 3 ] && ok "M5 a gate folder that does not exist is refused (exit 1) and records nothing" || ko M5 "$(show) MAIN.jsonl lines $(count)"

# a snapshot that cannot stage a path stops the merge before it writes anything (Lane 565, a work item): a stand-in git whose add always fails
# manifest: an independent listing of the primary checkout — every path, each regular file's bytes, each link's target, ignored files,
# bin/ and node_modules/ and the .git entries included, .git/objects left out (a failed add's loose objects change nothing a merge reads)
manifest() { ( cd "$M" && { find . -path ./.git/objects -prune -o -print | LC_ALL=C sort
    find . -path ./.git/objects -prune -o \( -type f -o -type l \) -print | LC_ALL=C sort | while IFS= read -r f; do
      if [ -L "$f" ]; then echo "L $f $(readlink "$f")"; else echo "F $f $(cksum < "$f")"; fi; done; } ); }
mkdir -p "$W/fake" "$M/bin" "$M/node_modules"; echo 'ignored.txt' >> "$M/.git/info/exclude"
printf 'one (main edit)\ntwo\nthree\n' > "$M/keep.txt"; echo new > "$M/untracked.txt"; echo ign > "$M/ignored.txt"; echo p > "$M/bin/proof.txt"; echo p > "$M/node_modules/proof.txt"
cat > "$W/fake/git" <<'EOS'
#!/bin/bash
sub=""; skip=0
for a in "$@"; do if [ $skip = 1 ]; then skip=0; continue; fi; case "$a" in -C) skip=1;; -*) ;; *) sub="$a"; break;; esac; done
[ "$sub" = add ] && { echo "fatal: injected add failure" >&2; exit 128; }
exec "$REAL_GIT" "$@"
EOS
chmod +x "$W/fake/git"
before=$(manifest)
OUT=$(env REAL_GIT="$(command -v git)" PATH="$W/fake:$PATH" SNAPSHOT_PAUSE_SECONDS=0 KIT_LANES="$LANES" PIPELINE_WORK="$WORK" bash "$K/merge_to_my_local_branch.sh" GATE7 2>&1); RC=$?; OUT=${OUT//$'\r'/}
[ $RC = 1 ] && [ "$(tail -n 1 <<<"$OUT")" = "exit=1" ] && [ "$(count)" = 4 ] && [ "$(line 4)" = "GATE7 0 0 0 1" ] && [ "$(manifest)" = "$before" ] && [ ! -e "$MARK" ] && [ -z "$(locks)" ] \
  && ok "M6 a failed snapshot leaves the primary unchanged: with a git whose add always fails the run ends exit=1, its MAIN.jsonl line is GATE7, paths 0, conflicts 0, markers 0, exit 1, and the primary checkout's manifest (paths, bytes, ignored files, bin/, node_modules/, .git) is equal before and after" \
  || ko M6 "$(show) MAIN.jsonl lines $(count), line 4 «$(line 4)»; manifest $([ "$(manifest)" = "$before" ] && echo same || echo CHANGED); locks: $(locks)"

unlink_packages
exit $failed

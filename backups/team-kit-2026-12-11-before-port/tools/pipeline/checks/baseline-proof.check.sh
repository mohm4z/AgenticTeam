#!/bin/bash
# Lane 752 check of baseline_proof.sh: bash baseline-proof.check.sh [<tree>] — the tree this file stands in when none is
# given, so the same command runs it in a lane and, copied there, at the lane's baseline (Lane 950).
# Runs the script for real in a scratch repository under $PIPELINE_WORK/checks-work/baseline-proof/ — a primary checkout, its lane
# L1 as a detached worktree, the baseline the way cut_worktree writes it (the gate's change a.txt = «A-baseline» in
# <work>/L1/baseline.tree and baseline.patch), then the lane's own change on top (a.txt = «A-lane», a new test file t.test.txt) —
# with a stand-in `npx` first on PATH. One line per case, PASS or FAIL; exit 1 when any fails.
# BP1 each refusal of the arguments (a line break in any word of the command, the first included, among them): exit 2, one «baseline-proof: usage:» line, no proof worktree, no lock · BP2 no baseline.tree:
# exit 3 · BP3 the proof at the baseline: the baseline's a.txt, the copied test file, the first and the last line of the log, the
# worktree gone · BP4 a failing command: the script exits 0, the log ends exit=1 · BP5 a leftover proof folder · BP6 a baseline.tree
# that names a blob · BP7 an npx --no-install command (vitest, and tsc with its arguments): it runs in frontend/project-web, reads src/ relatively, no config placed there, the wrapper config written in the lane folder, its header alone on stdout equal to the log's first line, the packages junction made and removed as a link, the primary's files kept · BP8 a second
# call while the lock is held waits and then runs · BP9 a --with file reached through a junction: exit 2 · BP10 run_checks.sh
# reaches this check · BP11 a baseline recording a link at a destination's folder: exit 3 · BP12 a lock held by a known owner and a
# registered leftover worktree: exit 9, both left; then the proof runs and leaves neither · BP13 a baseline with a link at
# «frontend» and an npx command: exit 3, the stand-in never called · BP20 an npx command without --no-install, or of another tool:
# exit 2 while the lock is held, nothing made · BP21 a non-npx command runs at the worktree's root, its header alone on stdout · BP22
# the client's own tool shim missing, a folder, or not executable: exit 3, npx never called (Lane 971) · BP16 a destination whose leaf is a folder, and one whose
# folder is a file: exit 3 · BP17 output whose last line has no newline: the log's last line is still exactly exit=0 (Gate 206) ·
# BP18 node --test or powershell beyond the load harness's two forms: exit 2 · BP19 node --test of one and of two
# tools/load/tests/<name>.test.js files, and powershell -File tools/load/run.ps1 -SelfTest, run at the baseline (Lane 950).
R="$(cd "${1:-$(dirname "${BASH_SOURCE[0]}")/../../..}" && pwd)"; W="${PIPELINE_WORK:?PIPELINE_WORK is not set}/checks-work/baseline-proof"
P="$R/tools/pipeline"; failed=0
ok() { echo "PASS $1"; }; ko() { echo "FAIL $1 — $2"; failed=1; }
unlink_junctions() { local j; for j in "$@"; do [ -e "$j" ] && python -I -c "import os,sys; os.rmdir(sys.argv[1])" "$(cygpath -m "$j")"; done; }
[ -d "$W" ] && unlink_junctions "$W/lanes/L1/dirj" "$W/lanes/L1-base/frontend/project-web/node_modules"
rm -rf "$W"; mkdir -p "$W/bin" "$W/work/L1/logs"; W="$(cd "$W" && pwd)"   # a POSIX path: it goes into PATH
source "$P/common.sh"
export KIT_LANES="$W/lanes"; PRIMARY="$W/primary"; LANES="$W/lanes"; L="$LANES/L1"; PWT="$LANES/L1-base"; WK="$W/work"; OUT="$W/outside"
S="$WK/L1"; LOG="$S/logs/p.log"; LOCK="$S/baseline-proof.lock"; MODULES="$PRIMARY/frontend/project-web/node_modules"
cat > "$W/bin/npx" <<'EOF'
#!/bin/bash
echo "npx-cwd=$PWD"; echo "modules=$(ls node_modules 2>&1 | tr '\n' ' ')"; echo "src=$(cat src/marker.txt 2>&1)"
echo "configs=$(ls vitest.config.* 2>/dev/null | tr '\n' ' ')"
echo "npx-argc=$#"; for a in "$@"; do echo "npx-arg=$a"; done
echo called >> "$NPX_CALLS"
EOF
chmod +x "$W/bin/npx"; export NPX_CALLS="$W/npx-calls"
G() { git -C "$PRIMARY" "$@"; }

# mk <variant>: the primary at one commit, lane L1 at it, the baseline recorded, the lane's own change on top
mk() {
  local variant="$1" blob idx tree t k
  unlink_junctions "$L/dirj" "$PWT/frontend/project-web/node_modules"
  rm -rf "$PRIMARY" "$LANES" "$OUT" "$S"; mkdir -p "$LANES" "$S/logs" "$OUT"; echo sentinel > "$OUT/f.txt"; : > "$NPX_CALLS"
  git init -q "$PRIMARY"; G config user.email a@b.c; G config user.name x; G config core.autocrlf false
  mkdir -p "$PRIMARY/tools/pipeline/checks"
  printf '%s\n' "A0" > "$PRIMARY/a.txt"
  printf '%s\n' 'echo "probe-cwd=$PWD"; echo "A=$(cat a.txt)"; echo "T=$(cat t.test.txt 2>/dev/null)"' > "$PRIMARY/tools/pipeline/checks/probe.check.sh"
  printf '%s\n' 'echo failing; exit 1' > "$PRIMARY/tools/pipeline/checks/fail.check.sh"
  printf '%s\n' 'printf partial' > "$PRIMARY/tools/pipeline/checks/partial.check.sh"
  case "$variant" in
    frontend-link) ;;
    *) mkdir -p "$PRIMARY/frontend/project-web"; echo '{}' > "$PRIMARY/frontend/project-web/package.json"
       mkdir -p "$PRIMARY/frontend/project-web/src"; echo marker > "$PRIMARY/frontend/project-web/src/marker.txt" ;;
  esac
  case "$variant" in
    dir-leaf) mkdir -p "$PRIMARY/d.txt"; echo inner > "$PRIMARY/d.txt/inner" ;;
    file-folder) echo file > "$PRIMARY/p" ;;
    load) mkdir -p "$PRIMARY/tools/load/tests"
      for t in a b; do printf '%s\n' "import { test } from 'node:test'; test('$t', () => {});" > "$PRIMARY/tools/load/tests/$t.test.js"; done
      printf '%s\n' 'param([switch] $SelfTest)' 'Write-Output "selftest=$SelfTest"' > "$PRIMARY/tools/load/run.ps1" ;;
  esac
  G add -A >/dev/null 2>&1
  blob=$(printf 'elsewhere' | G hash-object -w --stdin)
  case "$variant" in
    link-folder) G update-index --add --cacheinfo "120000,$blob,linkdir" ;;
    frontend-link) G update-index --add --cacheinfo "120000,$blob,frontend" ;;
  esac
  G commit -qm base >/dev/null 2>&1
  G worktree add --detach "$L" HEAD >/dev/null 2>&1
  echo A-baseline > "$L/a.txt"
  idx="$W/idx"; tree=$(snapshot_tree "$L" "$idx" 2>/dev/null)
  echo "$tree" > "$S/baseline.tree"; git -C "$L" diff --binary --no-textconv HEAD "$tree" > "$S/baseline.patch"
  echo A-lane > "$L/a.txt"; echo T-lane > "$L/t.test.txt"
  case "$variant" in
    link-folder) rm -f "$L/linkdir"; mkdir -p "$L/linkdir"; echo x > "$L/linkdir/x.txt" ;;
    dir-leaf) rm -rf "$L/d.txt"; echo file > "$L/d.txt" ;;
    file-folder) rm -f "$L/p"; mkdir -p "$L/p"; echo x > "$L/p/x.txt" ;;
    npm) mkdir -p "$MODULES/vitest" "$MODULES/.bin"; echo kept > "$MODULES/vitest/sentinel"
      for t in vitest tsc; do printf '%s\n' '#!/bin/bash' > "$MODULES/.bin/$t"; chmod +x "$MODULES/.bin/$t"; done
      # an optional «<tool>:<missing|dir|plain>»: that tool's shim left out, a folder, or a file with no shebang and no execute bit
      if [ -n "$2" ]; then
        t="${2%%:*}"; k="${2##*:}"; rm -f "$MODULES/.bin/$t"
        case "$k" in dir) mkdir "$MODULES/.bin/$t" ;; plain) printf '%s\n' 'no shebang' > "$MODULES/.bin/$t" ;; esac
      fi ;;
  esac
}
# runp: $stdout is the script's stdout alone (its stderr in $W/stderr), $out both
runp() {
  local err
  stdout=$(PATH="$W/bin:$PATH" bash "$P/baseline_proof.sh" "$@" 2>"$W/stderr"); rc=$?; err=$(cat "$W/stderr")
  out="$stdout${stdout:+${err:+$'\n'}}$err"
}
# header_on_stdout <log first line>: stdout holds exactly one proof header, byte for byte the log's first line (A8, A15)
header_on_stdout() { [ "$(grep -c '^baseline-proof: lane ' <<<"$stdout")" = 1 ] && [ "$(grep '^baseline-proof: lane ' <<<"$stdout")" = "$1" ]; }
gone() { [ ! -e "$PWT" ] && ! git -C "$L" worktree list | grep -q 'L1-base'; }
none_made() { gone && [ ! -e "$LOCK" ] && [ ! -e "$S/logs/x.log" ]; }
PROBE="bash tools/pipeline/checks/probe.check.sh"

# ---- BP1: every refusal of the arguments
mk base
bad=""
refuse() { # <label> <args…>
  local label="$1"; shift
  runp "$@"
  [[ "$rc" == 2 && "$out" == "baseline-proof: usage: "* && "$(grep -c . <<<"$out")" == 1 ]] && none_made || bad="$bad [$label: rc=$rc out=$out]"
}
refuse "no --" "$WK" 1 x.log $PROBE
refuse "no command" "$WK" 1 x.log --
refuse "fewer than 3" "$WK" 1 -- $PROBE
refuse "lane not digits" "$WK" 1a x.log -- $PROBE
refuse "bad log name" "$WK" 1 ../x.log -- $PROBE
refuse "log name without .log" "$WK" 1 x.txt -- $PROBE
refuse "--with absolute" "$WK" 1 x.log --with /etc/hosts -- $PROBE
refuse "--with drive" "$WK" 1 x.log --with C:/x/t.test.txt -- $PROBE
refuse "--with .." "$WK" 1 x.log --with ../a.txt -- $PROBE
refuse "--with not a file" "$WK" 1 x.log --with nothing.txt -- $PROBE
refuse "--with backslash" "$WK" 1 x.log --with 'd\t.test.txt' -- $PROBE
refuse "--with node_modules" "$WK" 1 x.log --with frontend/project-web/node_modules/x -- $PROBE
refuse "--with a stray argument" "$WK" 1 x.log --without t.test.txt -- $PROBE
refuse "command not allowed" "$WK" 1 x.log -- rm -rf x
refuse "dotnet run" "$WK" 1 x.log -- dotnet run
refuse "bash outside checks" "$WK" 1 x.log -- bash tools/pipeline/lane_vitest.sh
refuse "npx other tool" "$WK" 1 x.log -- npx --no-install eslint .
refuse "absolute argument" "$WK" 1 x.log -- dotnet test /abs/project
refuse "argument with .." "$WK" 1 x.log -- bash tools/pipeline/checks/../../x.sh
refuse "config of another path" "$WK" 1 x.log -- npx --no-install vitest run --config /x/y.mts
refuse "a line feed in an argument" "$WK" 1 x.log -- npx --no-install vitest run --testNamePattern $'first\nsecond'
refuse "a carriage return in an argument" "$WK" 1 x.log -- $PROBE $'first\rsecond'
# A16: the first word too, which the joined pattern «bash tools/pipeline/checks/…» would otherwise accept
refuse "a carriage return in the first word" "$WK" 1 x.log -- $'bash tools/pipeline/checks/probe.check.sh\r' x
refuse "a line feed in the first word" "$WK" 1 x.log -- $'bash tools/pipeline/checks/probe.check.sh\n' x
[ -z "$bad" ] && ok "BP1 each refusal of the arguments (24 inputs): exit 2, one «baseline-proof: usage:» line, no proof worktree, no lock, no log" || ko BP1 "$bad"

# ---- BP2: no baseline.tree
mk base; rm -f "$S/baseline.tree"; runp "$WK" 1 p.log -- $PROBE
[ "$rc" = 3 ] && [[ "$out" == *"baseline-proof: no baseline for lane 1"* ]] && none_made && [ ! -e "$LOG" ] && ok "BP2 no baseline.tree: exit 3 «no baseline for lane 1», nothing made" || ko BP2 "rc=$rc out=$out"

# ---- BP3: the proof at the baseline
mk base; runp "$WK" 1 p.log --with t.test.txt -- $PROBE
want=$(cat "$S/baseline.tree"); first=$(head -n 1 "$LOG" 2>/dev/null); last=$(tail -n 1 "$LOG" 2>/dev/null)
[ "$rc" = 0 ] && grep -qx 'A=A-baseline' "$LOG" && ! grep -q 'A-lane' "$LOG" && grep -qx 'T=T-lane' "$LOG" \
  && [ "$first" = "baseline-proof: lane 1 tree $want with 1 file(s): t.test.txt command: $PROBE in ." ] && [ "$last" = exit=0 ] \
  && [[ "$out" == *"baseline-proof: exit=0" ]] && gone && [ ! -e "$LOCK" ] \
  && ok "BP3 the proof at the baseline: the baseline's a.txt and not the lane's, the copied test file, the tree id in the first line, exit=0 last, the worktree gone" \
  || ko BP3 "rc=$rc first=[$first] last=[$last] out=$out log=$(cat "$LOG" 2>/dev/null | head -5)"

# ---- BP4: a failing command
mk base; runp "$WK" 1 p.log -- bash tools/pipeline/checks/fail.check.sh; last=$(tail -n 1 "$LOG" 2>/dev/null)
[ "$rc" = 0 ] && [ "$last" = exit=1 ] && [[ "$out" == *"baseline-proof: exit=1" ]] && gone \
  && ok "BP4 a failing command: the script exits 0, the log's last line is exit=1" || ko BP4 "rc=$rc last=[$last] out=$out"

# ---- BP5: a leftover proof folder
mk base; mkdir -p "$PWT/old"; echo old > "$PWT/old/f.txt"; runp "$WK" 1 p.log -- $PROBE; last=$(tail -n 1 "$LOG" 2>/dev/null)
[ "$rc" = 0 ] && [ "$last" = exit=0 ] && grep -qx 'A=A-baseline' "$LOG" && gone \
  && ok "BP5 a leftover L1-base folder is removed and the proof runs" || ko BP5 "rc=$rc last=[$last] out=$out"

# ---- BP6: baseline.tree names a blob
mk base; G hash-object -w --stdin <<<"not a tree" > "$S/baseline.tree"; runp "$WK" 1 p.log -- $PROBE
[ "$rc" = 3 ] && [[ "$out" == *"baseline-proof: no baseline for lane 1"* ]] && none_made && ok "BP6 baseline.tree holding a blob id: exit 3, nothing made" || ko BP6 "rc=$rc out=$out"

# ---- BP7: an npx --no-install command runs in the client's folder (Lane 971)
mk npm; runp "$WK" 1 p.log -- npx --no-install vitest run x; last=$(tail -n 1 "$LOG" 2>/dev/null); first=$(head -n 1 "$LOG" 2>/dev/null)
args=$(grep '^npx-arg' "$LOG"); calls=$(grep -c . "$NPX_CALLS")
[ "$rc" = 0 ] && [ "$last" = exit=0 ] && grep -qxF "npx-cwd=$PWT/frontend/project-web" "$LOG" && grep -qx 'src=marker' "$LOG" && grep -q '^modules=.*vitest' "$LOG" && [[ "$first" == *" in frontend/project-web" ]] && header_on_stdout "$first" && [ "$calls" = 1 ] && [ "$args" = "$(printf '%s\n' npx-argc=4 npx-arg=--no-install npx-arg=vitest npx-arg=run npx-arg=x)" ] && grep -qx 'configs=' "$LOG" && [ -f "$S/baseline-proof.vitest.config.mts" ] && gone && [ "$(cat "$MODULES/vitest/sentinel" 2>/dev/null)" = kept ] \
  && ok "BP7 npx --no-install vitest: it ran in frontend/project-web (src/ read relatively) with no config placed there and the wrapper config written in the lane folder, one call with exactly its four arguments in order, the first line ends « in frontend/project-web» and stands alone on stdout, the link removed after, the primary's node_modules keeps its files" \
  || ko BP7 "rc=$rc last=[$last] first=[$first] args=[$args] calls=$calls sentinel=$(cat "$MODULES/vitest/sentinel" 2>/dev/null) stdout=$stdout log=$(grep '^configs=' "$LOG" 2>/dev/null) wrapper=$([ -f "$S/baseline-proof.vitest.config.mts" ] && echo written || echo missing)"
mk npm; runp "$WK" 1 p.log -- npx --no-install tsc -b; last=$(tail -n 1 "$LOG" 2>/dev/null); first=$(head -n 1 "$LOG" 2>/dev/null)
args=$(grep '^npx-arg' "$LOG"); calls=$(grep -c . "$NPX_CALLS")
[ "$rc" = 0 ] && [ "$last" = exit=0 ] && [ "$calls" = 1 ] && [ "$args" = "$(printf '%s\n' npx-argc=3 npx-arg=--no-install npx-arg=tsc npx-arg=-b)" ] && grep -qxF "npx-cwd=$PWT/frontend/project-web" "$LOG" && [[ "$first" == *" in frontend/project-web" ]] && header_on_stdout "$first" && gone \
  && ok "BP7 npx --no-install tsc -b: one call, exactly the arguments --no-install tsc -b in order, in frontend/project-web, the first line alone on stdout, exit=0 last, the link removed" \
  || ko BP7 "tsc rc=$rc last=[$last] first=[$first] args=[$args] calls=$calls stdout=$stdout"

# ---- BP8: a second call while the lock is held
mk base; mkdir "$LOCK"; echo "held by the first call" > "$LOCK.owner"
( PATH="$W/bin:$PATH" BASELINE_PROOF_POLL=1 bash "$P/baseline_proof.sh" "$WK" 1 p.log -- $PROBE > "$W/second.out" 2>&1; echo "rc=$?" >> "$W/second.out" ) &
second=$!
for _ in $(seq 1 150); do grep -q 'waiting for held by the first call' "$W/second.out" 2>/dev/null && break; sleep 0.2; done
waited=$(grep -c 'waiting for held by the first call' "$W/second.out" 2>/dev/null); rm -rf "$LOCK.owner" "$LOCK"; wait "$second"
last=$(tail -n 1 "$LOG" 2>/dev/null)
[ "$waited" = 1 ] && grep -qx 'rc=0' "$W/second.out" && [ "$last" = exit=0 ] && gone && [ ! -e "$LOCK" ] \
  && ok "BP8 a second call while the lock is held waits on baseline-proof.lock, then runs and leaves no lock" || ko BP8 "waited=$waited last=[$last] out=$(cat "$W/second.out")"

# ---- BP9: a --with file reached through a junction
mk base; powershell -NoProfile -Command "New-Item -ItemType Junction -Path '$(cygpath -w "$L/dirj")' -Target '$(cygpath -w "$OUT")' | Out-Null"
runp "$WK" 1 p.log --with dirj/f.txt -- $PROBE; kept=$(cat "$OUT/f.txt" 2>/dev/null)
unlink_junctions "$L/dirj"
[ "$rc" = 2 ] && [[ "$out" == "baseline-proof: usage: "*junction* ]] && none_made && [ "$kept" = sentinel ] \
  && ok "BP9 a --with file reached through a directory junction: exit 2, nothing made, the file outside keeps its bytes" || ko BP9 "rc=$rc kept=$kept out=$out"

# ---- BP10: run_checks.sh reaches this check
names=$(grep -m1 '^names=("\$@"); \[' "$P/checks/run_checks.sh")
[[ "$names" == *" baseline-proof"* ]] && grep -qE '\|baseline-proof(\|[a-z0-9-]+)*\) bash "\$C/\$n\.check\.sh" "\$R";;' "$P/checks/run_checks.sh" \
  && ok "BP10 run_checks.sh holds baseline-proof among its default names and dispatches it to baseline-proof.check.sh" || ko BP10 "names=[${names:0:120}]"

# ---- BP11: a baseline that records a link at a destination's folder
mk link-folder; runp "$WK" 1 p.log --with linkdir/x.txt -- $PROBE; kept=$(cat "$OUT/f.txt" 2>/dev/null)
[ "$rc" = 3 ] && [[ "$out" == *"baseline-proof: unsafe copy destination: linkdir/x.txt"* ]] && gone && [ ! -e "$LOG" ] && [ "$kept" = sentinel ] \
  && ok "BP11 a baseline recording a link at the destination's folder: exit 3 «unsafe copy destination», no log, no proof worktree" || ko BP11 "rc=$rc out=$out"

# ---- BP12: a lock held by a known owner, and a registered leftover worktree
mk base; git -C "$L" worktree add --detach "$PWT" HEAD >/dev/null 2>&1; mkdir "$LOCK"; echo "owner-of-the-lock-7" > "$LOCK.owner"
busy_out=$(PATH="$W/bin:$PATH" BASELINE_PROOF_TRIES=2 BASELINE_PROOF_POLL=1 bash "$P/baseline_proof.sh" "$WK" 1 p.log -- $PROBE 2>&1); busy=$?
held=0; [ -d "$LOCK" ] && [ -d "$PWT" ] && git -C "$L" worktree list | grep -q 'L1-base' && held=1
rm -rf "$LOCK.owner" "$LOCK"; runp "$WK" 1 p.log -- $PROBE; last=$(tail -n 1 "$LOG" 2>/dev/null)
[ "$busy" = 9 ] && [ "$held" = 1 ] && [[ "$busy_out" == *"$LOCK"* && "$busy_out" == *"owner-of-the-lock-7"* ]]   && [ "$rc" = 0 ] && [ "$last" = exit=0 ] && gone && [ ! -e "$LOCK" ]   && ok "BP12 a held lock and a registered leftover worktree: exit 9 naming the lock and its owner, both left; with the lock freed the next call runs and leaves neither"   || ko BP12 "busy=$busy held=$held first-out=$busy_out second-rc=$rc last=[$last]"

# ---- BP13: a baseline with a link at «frontend» and an npx command
mk frontend-link; runp "$WK" 1 p.log -- npx --no-install vitest run x
[ "$rc" = 3 ] && [[ "$out" == *"baseline-proof: unsafe package path: frontend"* ]] && gone && [ ! -s "$NPX_CALLS" ] && [ ! -e "$LOG" ] \
  && ok "BP13 a baseline with a link at frontend and an npx command: exit 3 «unsafe package path», the stand-in never called, no proof worktree" || ko BP13 "rc=$rc out=$out calls=$(cat "$NPX_CALLS")"

# ---- BP16: a destination whose leaf is a folder, and one whose folder is a file
mk dir-leaf; runp "$WK" 1 p.log --with d.txt -- $PROBE; one="rc=$rc out=$out"; a=$rc; b=$out; gone_one=0; gone && [ ! -e "$LOG" ] && gone_one=1
mk file-folder; runp "$WK" 1 p.log --with p/x.txt -- $PROBE
[ "$a" = 3 ] && [[ "$b" == *"baseline-proof: unsafe copy destination: d.txt"* ]] && [ "$gone_one" = 1 ] \
  && [ "$rc" = 3 ] && [[ "$out" == *"baseline-proof: unsafe copy destination: p/x.txt"* ]] && gone && [ ! -e "$LOG" ] \
  && ok "BP16 a destination whose leaf is a folder, and one whose folder is a file: exit 3 «unsafe copy destination» each, no log, no proof worktree" || ko BP16 "$one / rc=$rc out=$out"

# ---- BP17: output that does not end its last line (Gate 206)
mk base; runp "$WK" 1 p.log -- bash tools/pipeline/checks/partial.check.sh
prev=$(tail -n 2 "$LOG" 2>/dev/null | head -n 1); last=$(tail -n 1 "$LOG" 2>/dev/null)
[ "$rc" = 0 ] && [ "$prev" = partial ] && [ "$last" = exit=0 ] && gone \
  && ok "BP17 output whose last line has no newline: the log's last line is exactly exit=0, the output on its own line" || ko BP17 "rc=$rc prev=[$prev] last=[$last]"

# ---- BP18: the load harness's two runners, anything else beginning node --test or powershell refused (Lane 950)
mk base; bad=""
refuse "node --test with no file" "$WK" 1 x.log -- node --test
refuse "node --test outside tools/load/tests" "$WK" 1 x.log -- node --test tools/other/x.test.js
refuse "node --test of no .test.js" "$WK" 1 x.log -- node --test tools/load/tests/x.js
refuse "node --test with one file outside" "$WK" 1 x.log -- node --test tools/load/tests/a.test.js tools/other/b.test.js
refuse "powershell of another script" "$WK" 1 x.log -- powershell -File tools/load/other.ps1 -SelfTest
refuse "powershell with an argument after -SelfTest" "$WK" 1 x.log -- powershell -File tools/load/run.ps1 -SelfTest -X
refuse "powershell -Command" "$WK" 1 x.log -- powershell -Command x
# A30: the runner is the first argument itself, never a longer word that begins with its name and a space.
refuse "a first argument «powershell x»" "$WK" 1 x.log -- "powershell x" -File tools/load/run.ps1 -SelfTest
refuse "a first argument «node x»" "$WK" 1 x.log -- "node x" --test tools/load/tests/a.test.js
[ -z "$bad" ] && ok "BP18 node --test and powershell beyond the two load forms (9 inputs): exit 2, one «baseline-proof: usage:» line, nothing made" || ko BP18 "$bad"

# ---- BP19: the two load forms run at the baseline: node --test of one and of two test files, and the self-test
bad=""
accept() { # <label> <expected line in the log> <command…>
  local label="$1" want="$2"; shift 2
  mk load; runp "$WK" 1 p.log -- "$@"
  local first last; first=$(head -n 1 "$LOG" 2>/dev/null); last=$(tail -n 1 "$LOG" 2>/dev/null)
  [ "$rc" = 0 ] && [ "$first" = "baseline-proof: lane 1 tree $(cat "$S/baseline.tree") with 0 file(s): none command: $* in ." ] \
    && [ "$last" = exit=0 ] && grep -q -- "$want" "$LOG" && gone && [ ! -e "$LOCK" ] || bad="$bad [$label: rc=$rc first=[$first] last=[$last] out=$out]"
}
accept "node --test of one file" ' pass 1$' node --test tools/load/tests/a.test.js
accept "node --test of two files" ' pass 2$' node --test tools/load/tests/a.test.js tools/load/tests/b.test.js
accept "the self-test" '^selftest=True' powershell -File tools/load/run.ps1 -SelfTest
[ -z "$bad" ] && ok "BP19 node --test tools/load/tests/<name>.test.js (one file, two files) and powershell -File tools/load/run.ps1 -SelfTest run at the baseline: exit 0, the command in the first line, exit=0 last, the worktree gone" || ko BP19 "$bad"

# ---- BP20: an npx command without --no-install, or of another tool, is refused before anything is made (Lane 971)
mk base; mkdir "$LOCK"; echo "held by the fixture" > "$LOCK.owner"; bad=""
refuse_npx() { # <label> <sentence the output must hold> <command…>
  local label="$1" sentence="$2"; shift 2
  BASELINE_PROOF_TRIES=1 BASELINE_PROOF_POLL=0 runp "$WK" 1 x.log -- "$@"
  [ "$rc" = 2 ] && [[ "$out" == "baseline-proof: usage: "* ]] && [[ "$out" == *"$sentence"* ]] && gone && [ -d "$LOCK" ] && [ "$(cat "$LOCK.owner")" = "held by the fixture" ] \
    && [ ! -e "$S/logs/x.log" ] && [ ! -s "$NPX_CALLS" ] || bad="$bad [$label: rc=$rc out=$out]"
}
refuse_npx "npx vitest" "an npx command runs as npx --no-install vitest|tsc" npx vitest run x
refuse_npx "npx tsc" "an npx command runs as npx --no-install vitest|tsc" npx tsc -b
refuse_npx "npx --no-install eslint" "the command npx --no-install eslint is not allowed" npx --no-install eslint .
refuse_npx "npx --no-install alone" "is not allowed" npx --no-install
rm -rf "$LOCK.owner" "$LOCK"
[ -z "$bad" ] && ok "BP20 npx without --no-install, and npx --no-install of another tool or of nothing (4 inputs): exit 2 with the lock held and intact, no worktree, no log, the stand-in never called" || ko BP20 "$bad"

# ---- BP21: a command that is not npx runs at the worktree's root (Lane 971)
mk base; runp "$WK" 1 p.log -- $PROBE; first=$(head -n 1 "$LOG" 2>/dev/null)
[ "$rc" = 0 ] && grep -qxF "probe-cwd=$PWT" "$LOG" && [[ "$first" == *" in ." ]] && header_on_stdout "$first" && gone \
  && ok "BP21 a bash command runs at the proof worktree's root, the first line ends « in .» and stands alone on stdout" || ko BP21 "rc=$rc first=[$first] stdout=$stdout out=$out"

# ---- BP22: the client's own tool must be there as an executable file, else exit 3 and npx is never called (Lane 971)
bad=""
for t in vitest tsc; do
  for k in missing dir plain; do
    mk npm "$t:$k"; shim="$PWT/frontend/project-web/node_modules/.bin/$t"
    [ "$k" != plain ] || { [ -f "$MODULES/.bin/$t" ] && [ ! -x "$MODULES/.bin/$t" ]; } || bad="$bad [$t:$k fixture is not a plain file]"
    case "$t" in vitest) runp "$WK" 1 p.log -- npx --no-install vitest run x ;; tsc) runp "$WK" 1 p.log -- npx --no-install tsc -b ;; esac
    [ "$rc" = 3 ] && [[ "$out" == *"baseline-proof: the client's own $t is not at $shim: nothing run"* ]] && [ ! -s "$NPX_CALLS" ] && gone || bad="$bad [$t:$k rc=$rc out=$out]"
  done
done
[ -z "$bad" ] && ok "BP22 the client's own vitest and tsc missing, a folder, or a file that is not executable (6 inputs): exit 3 naming the path, the stand-in never called, the worktree gone" || ko BP22 "$bad"


echo "baseline-proof check: $([ $failed = 0 ] && echo PASS || echo FAIL)"
exit $failed

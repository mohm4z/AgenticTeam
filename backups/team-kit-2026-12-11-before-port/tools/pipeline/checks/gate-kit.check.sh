#!/bin/bash
# The kit's check of the gate's three scripts (Lane 206): bash gate-kit.check.sh <tree>
# make_gate.sh, gate_check.sh and merge_to_my_local_branch.sh of <tree> are run as far as their refusals — those cases stop before a
# worktree is made, a suite is run or a file of any checkout is written: the lanes folder is a scratch folder under
# $PIPELINE_WORK/checks-work/gate-kit/ (KIT_LANES). The worktree and the three-way merge into the primary checkout are not run
# here. gate_check.sh's checks are (Lane 340), on a scratch gate, with a fake dotnet, npx and npm on the PATH that record their
# here (Q7 to Q16, and Lane 360's Q-a to Q-i, the client suite's second run): no real build or suite runs. Lane 502's Q-L1 to
# Q-L14 are a work item's eslint step: its judgement (ESLINT_PY, read out of gate_check.sh itself, so every case runs the
# production program) over clients, reports and baselines of their own under $PIPELINE_WORK/checks-work/gate-kit/eslint/, and
# the step itself on the scratch gate with the fake npx. One line per case, PASS or FAIL; exit 1 when any fails.
: "${PIPELINE_WORK:?PIPELINE_WORK is not set: the checks keep their scratch folders under it}"
R="$(cd "$1" && pwd)"; P="$R/tools/pipeline"; W="$PIPELINE_WORK/checks-work/gate-kit"; rm -rf "$W"; mkdir -p "$W/lanes" "$W/work"
failed=0
ok() { echo "PASS $1"; }; ko() { echo "FAIL $1 — $2"; failed=1; }
before=$(git -C "$R" status --porcelain | wc -l)
# run <script> <arguments>: OUT and RC, the lanes folder and the work folder being the scratch ones; run_no_work: PIPELINE_WORK unset
run() { OUT=$(env KIT_LANES="$W/lanes" PIPELINE_WORK="$W/work" bash "$P/$1" "${@:2}" 2>&1); RC=$?; OUT=${OUT//$'\r'/}; }
run_no_work() { OUT=$(env -u PIPELINE_WORK -u KIT_WORK GIT_DIR="$W/no-such-git-dir" KIT_LANES="$W/lanes" bash "$P/$1" "${@:2}" 2>&1); RC=$?; OUT=${OUT//$'\r'/}; }
show() { echo "exit $RC «$(tr '\n' '|' <<<"$OUT" | sed "s|$W|<work>|g" | cut -c1-200)»"; }

bad=""
for s in make_gate.sh gate_check.sh merge_to_my_local_branch.sh; do run "$s"; [ $RC = 2 ] && grep -q "^usage: $s " <<<"$OUT" || bad="$bad $s: $(show)"; done
run make_gate.sh GATE7; [ $RC = 2 ] && grep -q '^usage: make_gate.sh ' <<<"$OUT" || bad="$bad make_gate.sh GATE7: $(show)"
[ -z "$bad" ] && ok "Q1 each of the three with no argument, and make_gate.sh with a name that is no number: the usage line, exit 2" || ko Q1 "$bad"

bad=""
for s in "make_gate.sh 7" "gate_check.sh GATE7" "merge_to_my_local_branch.sh GATE7"; do run_no_work $s; [ $RC = 2 ] && grep -q 'PIPELINE_WORK is not set' <<<"$OUT" || bad="$bad $s: $(show)"; done
[ -z "$bad" ] && ok "Q2 each of the three with PIPELINE_WORK unset: need_work's message, exit 2" || ko Q2 "$bad"

bad=""
for s in gate_check.sh merge_to_my_local_branch.sh; do run "$s" GATE7; [ $RC = 1 ] && grep -q "^no gate .*/lanes/GATE7$" <<<"$OUT" || bad="$bad $s: $(show)"; done
[ -z "$bad" ] && ok "Q3 gate_check.sh and merge_to_my_local_branch.sh on a gate folder that does not exist: «no gate …», exit 1" || ko Q3 "$bad"

mkdir "$W/lanes/GATE7"; echo keep > "$W/lanes/GATE7/file.txt"
run merge_to_my_local_branch.sh GATE7
[ $RC = 2 ] && grep -q '^no base tree: ' <<<"$OUT" && [ "$(cat "$W/lanes/GATE7/file.txt")" = keep ] && ok "Q4 merge_to_my_local_branch.sh with no base tree given and none recorded: «no base tree …», exit 2, before any snapshot" || ko Q4 "$(show)"

run make_gate.sh 7
[ $RC = 0 ] && grep -q '^already made: ' <<<"$OUT" && [ "$(tail -n 1 <<<"$OUT")" = "exit=0" ] && [ "$(ls "$W/lanes" | tr '\n' ' ')" = "GATE7 " ] && [ "$(ls "$W/lanes/GATE7" | tr '\n' ' ')" = "file.txt " ] \
  && ok "Q5 make_gate.sh on a gate folder that exists: «already made …», exit=0, the folder as it was, no lock left in the lanes folder" || ko Q5 "$(show) lanes: $(ls "$W/lanes" | tr '\n' ' ')"

# Lane 340: gate_check.sh's order and its stop, on the scratch gate GATE8, a repository of its own. The fakes record one line per
# call, with the culture variable as the call saw it; STUB_FAIL names the one that exits 1; STUB_TRX says what the fake dotnet test
# writes at the path of its --logger: the valid trx below (good), one suite_times.py refuses (bad), or nothing (none).
B="$W/fakes"; CALLS="$W/calls.txt"; GATE="$W/lanes/GATE8"; O="$W/work/GATE8/check"; mkdir -p "$B" "$GATE/frontend/project-web"; B=$(cd "$B" && pwd)
git -C "$GATE" init -q 2>/dev/null
# a work item: the stand-in for the lane-rules step's run_checks.sh (see the cases after Q7sx); it passes unless CLAUDE.md differs from its base.
mkdir -p "$GATE/tools/pipeline/checks"; printf 'base
' > "$GATE/CLAUDE.md"; printf 'base
' > "$W/CLAUDE.base"; LRCALLS="$W/lr-calls.txt"; LR_BREAK=
printf '%s
' '#!/bin/bash' 'echo "run_checks $*" >> "$STUB_LR_CALLS"'   'cmp -s "$1/CLAUDE.md" "$STUB_LR_BASE" || { echo "FAIL one-sided edit"; exit 1; }' 'echo PASS' > "$GATE/tools/pipeline/checks/run_checks.sh"
# Lane 502: the client of the scratch gate. The base tree is built with hash-object and mktree — no index, no add, no commit.
CLIENT="$GATE/frontend/project-web"
# Lane 502, fix round 3: the step runs the client's own eslint entry with node, never a linter a folder above the client
# holds, so the scratch client carries that entry and the fake node below answers for it.
mkdir -p "$CLIENT/src" "$CLIENT/node_modules/eslint/bin" "$CLIENT/node_modules/eslint-plugin-react-hooks" "$CLIENT/node_modules/typescript-eslint"
printf '#!/usr/bin/env node\n' > "$CLIENT/node_modules/eslint/bin/eslint.js"
printf 'export const clean = 1\n' > "$CLIENT/src/Clean.ts"
printf '{ "violations": [], "directives": [] }\n' > "$CLIENT/eslint-baseline.json"
# Lane 795: test_select.py runs for real on the scratch gate, so the gate holds what it reads — one test project, the solution
# that lists it and one client guard test (the selection's fixed filter); a case adds and removes more.
mkdir -p "$GATE/tests/Project.Tests"
printf '<Project Sdk="Microsoft.NET.Sdk" />\n' > "$GATE/tests/Project.Tests/Project.Tests.csproj"
printf '<Solution><Project Path="tests/Project.Tests/Project.Tests.csproj" /></Solution>\n' > "$GATE/Project.slnx"
printf 'export {}\n' > "$CLIENT/src/Clean.guard.test.ts"
base_tree() {
  local blob t1 t2
  blob=$(git -C "$GATE" hash-object -w --stdin < "$1") || return 1
  t1=$(printf '100644 blob %s\teslint-baseline.json\n' "$blob" | git -C "$GATE" mktree) || return 1
  t2=$(printf '040000 tree %s\tproject-web\n' "$t1" | git -C "$GATE" mktree) || return 1
  printf '040000 tree %s\tfrontend\n' "$t2" | git -C "$GATE" mktree
}
cat > "$B/dotnet" <<'FAKE'
#!/bin/bash
echo "dotnet $* | culture=${KIT_TEST_CULTURE-absent}" >> "$STUB_CALLS"
[ "$1" = test ] || { [ "$STUB_FAIL" = build ] && exit 1; exit 0; }
for a in "$@"; do case "$a" in trx\;LogFileName=*) trx="${a#*LogFileName=}";; esac; done
[ "$STUB_TRX" = none ] || [ -z "$trx" ] || { [ "$STUB_TRX" = bad ] && echo "not xml" > "$trx" || cat "$STUB_TRX_FILE" > "$trx"; }
[ "$STUB_FAIL" = suite ] && { echo "Failed!  - Failed:     1, Passed:     2"; exit 1; }
echo "Passed!  - Failed:     0, Passed:     3"
FAKE
# Lane 502: the fake client linter, which the step runs as «node node_modules/eslint/bin/eslint.js» — the client's own entry,
# never a bin resolved through the folders above it. Its report is the scenario's eslint.json when it has one, else a clean one
# this fake writes for every file of the client's src — so a gate whose client holds no violation is green without a linter.
# STUB_FAIL=eslint is an exit code that is neither 0 nor 1, and the scenario's eslint.rc replaces the exit code. node is called
# by nothing else in gate_check.sh, so any other call is this fake's own error.
cat > "$B/node" <<'FAKE'
#!/bin/bash
[ "$1" = node_modules/eslint/bin/eslint.js ] || { echo "the fake node was called with: $*" >&2; exit 3; }
echo "eslint | culture=${KIT_TEST_CULTURE-absent}" >> "$STUB_CALLS"
out=; prev=; for a in "$@"; do [ "$prev" = --output-file ] && out="$a"; prev="$a"; done
S="${STUB_SCENARIO:-/nonexistent}"
if [ -f "$S/eslint.json" ]; then cp "$S/eslint.json" "$out"
else python -c "
import json, os, sys
res = []
for root, dirs, names in os.walk('src'):
    dirs[:] = [d for d in dirs if d not in ('node_modules', 'dist', 'obj', 'public')]
    for n in names:
        if (n.endswith('.ts') or n.endswith('.tsx')) and '.generated.' not in n:
            res.append({'filePath': os.path.abspath(os.path.join(root, n)), 'messages': []})
json.dump(res, open(sys.argv[1], 'w', encoding='utf-8'))
" "$out"
fi
[ "$STUB_FAIL" = eslint ] && exit 9
exit "$(cat "$S/eslint.rc" 2>/dev/null || echo 0)"
FAKE
# Lane 360: the fake vitest records every call whole in STUB_VITEST and a run's files in STUB_VITEST_FILES; a list call is not one
# of the checks called. With STUB_SCENARIO set, it answers from that folder: list.json and list.rc for the list, and for the n-th
# run run<n>.json at its --outputFile, run<n>.log as its output and run<n>.rc as its exit, each left out when absent.
cat > "$B/npx" <<'FAKE'
#!/bin/bash
while [ "$1" = --no-install ] || [ "$1" = --no ]; do shift; done
if [ "$1" = vitest ]; then
  echo "$*" >> "$STUB_VITEST"; out=; files=; skip=; excludes=()
  for a in "${@:3}"; do
    if [ -n "$skip" ]; then [ "$skip" = exclude ] && excludes+=("$a"); skip=; continue; fi
    case "$a" in --config) skip=1;; --exclude) skip=exclude;; --json=*) out="${a#--json=}";; --outputFile=*) out="${a#--outputFile=}";; -*) ;; *) files="$files $a";; esac
  done
  S="${STUB_SCENARIO:-/nonexistent}"
  # Lane 793: the list leaves out every file an --exclude glob matches, its path taken from the client's folder, as vitest does;
  # a list that is no JSON is copied as it is, so the gate's own judgement of it is what a case sees.
  if [ "$2" = list ]; then [ ! -f "$S/list.json" ] || python -c "
import fnmatch, json, shutil, sys
try: files = json.load(open(sys.argv[1], encoding='utf-8'))
except ValueError: shutil.copyfile(sys.argv[1], sys.argv[2]); sys.exit(0)
kept = [f for f in files if not any(fnmatch.fnmatch(f['file'].split('frontend/project-web/', 1)[-1], g) for g in sys.argv[3:])]
json.dump(kept, open(sys.argv[2], 'w', encoding='utf-8'))
" "$S/list.json" "$out" "${excludes[@]}"; exit "$(cat "$S/list.rc" 2>/dev/null || echo 0)"; fi
  echo "vitest | culture=${KIT_TEST_CULTURE-absent}" >> "$STUB_CALLS"; echo "files:$files" >> "$STUB_VITEST_FILES"
  n=$(grep -c '^vitest run ' "$STUB_VITEST")
  [ ! -f "$S/run$n.json" ] || cp "$S/run$n.json" "$out"; [ ! -f "$S/run$n.log" ] || cat "$S/run$n.log"
  [ ! -f "$S/run$n.rc" ] || exit "$(cat "$S/run$n.rc")"
  [ "$STUB_FAIL" = vitest ] && exit 1; exit 0
fi
echo "$1 | culture=${KIT_TEST_CULTURE-absent}" >> "$STUB_CALLS"
[ "$STUB_FAIL" = "$1" ] && exit 1; exit 0
FAKE
# Lane 793: the fake git answers the two listings read_change reads - `diff --name-status` from STUB_GIT_DIFF and `ls-files --others`
# from STUB_GIT_LS (printf %b, so a backslash-t and a backslash-n are written out; with -z, as git writes it, every tab and newline a
# NUL), each recorded once per call in STUB_GIT_CALLS and, when STUB_GIT_FAIL is "diff" or "ls", printing one valid partial record of a
# path no tooling decision names and exiting 128 (Lane 795: «truncated» ends the diff inside a record, exit 0; «paths» puts a folder where
# change-paths.txt is written, under STUB_O, so that one write fails) - and hands every other call to the real git.
REAL_GIT=$(command -v git)
{
  echo '#!/bin/bash'
  echo "REAL_GIT='$REAL_GIT'"
  cat <<'FAKE'
sub=; z=0; for a in "$@"; do case "$a" in diff|ls-files) [ -n "$sub" ] || sub=$a;; -z) z=1;; esac; done
nul() { if [ $z = 1 ]; then tr '\n\t' '\0\0'; else cat; fi; }
case "$sub" in
  diff) echo diff >> "$STUB_GIT_CALLS"
    [ "$STUB_GIT_FAIL" = diff ] && { printf 'M\tbackend/Partial/P.cs\n' | nul; exit 128; }
    [ "$STUB_GIT_FAIL" = truncated ] && { printf 'M\0backend/Partial/P.cs\0M\0'; exit 0; }
    printf '%b' "$STUB_GIT_DIFF" | nul; exit 0;;
  ls-files) echo ls-files >> "$STUB_GIT_CALLS"
    [ "$STUB_GIT_FAIL" = ls ] && { printf 'backend/Partial/Q.cs\n' | nul; exit 128; }
    [ "$STUB_GIT_FAIL" = paths ] && mkdir "$STUB_O/change-paths.txt"
    printf '%b' "$STUB_GIT_LS" | nul; exit 0;;
  *) exec "$REAL_GIT" "$@";;
esac
FAKE
} > "$B/git"
# Lane 795: the fake python is the real one, except that with STUB_SELECT_FAIL=selector test_select.py's run exits 1 after writing a partial
# select.txt (only tests/Project.Tests), with STUB_SELECT_FAIL=partial-all it exits 0 with «server: all» over that same partial list (a second
# discovery that lost a folder), and with STUB_SELECT_FAIL=inventory its --check-inventory exits 1; every other call is the real python.
{
  echo '#!/bin/bash'
  echo "REAL_PY='$(command -v python)'"
  cat <<'FAKE'
case "$*" in
  *test_select.py*--check-inventory*) [ "$STUB_SELECT_FAIL" = inventory ] && { echo 'error: the inventory stand-in failed'; exit 1; };;
  *test_select.py*) [ "$STUB_SELECT_FAIL" = selector ] && { out="${@: -1}"; mkdir -p "$out"; printf 'server: selected — partial\nserver-project: tests/Project.Tests\nclient: guards — partial\nclient-filter: src/Clean.guard.test.ts\n' > "$out/select.txt"; exit 1; }
    [ "$STUB_SELECT_FAIL" = partial-all ] && { out="${@: -1}"; mkdir -p "$out"; printf 'server: all — a stand-in doubt\nselection-doubt: server — a stand-in doubt\nserver-project: tests/Project.Tests\nclient: guards — mapped\nclient-filter: src/Clean.guard.test.ts\n' > "$out/select.txt"; exit 0; };;
esac
"$REAL_PY" "$@"; rc=$?
case "$*:$STUB_LR_BREAK" in
  *test_select.py*--check-inventory*) ;;
  *test_select.py*:missing) rm -f "$STUB_O/change-paths.txt";;
  *test_select.py*:dir) rm -rf "$STUB_O/change-paths.txt"; mkdir "$STUB_O/change-paths.txt";;
esac
exit $rc
FAKE
} > "$B/python"
# Lane 793, fix round 1: the fake sort exits 2 with no output when STUB_SORT_FAIL is set, and is the real sort otherwise.
{ echo '#!/bin/bash'; echo "REAL_SORT='$(command -v sort)'"; echo '[ -z "$STUB_SORT_FAIL" ] || exit 2; exec "$REAL_SORT" "$@"'; } > "$B/sort"
cat > "$B/npm" <<'FAKE'
#!/bin/bash
echo "vite | culture=${KIT_TEST_CULTURE-absent}" >> "$STUB_CALLS"
mkdir -p dist
[ "$STUB_FAIL" = vite ] && exit 1; exit 0
FAKE
cat > "$W/valid.trx" <<'TRX'
<?xml version="1.0" encoding="utf-8"?>
<TestRun xmlns="http://microsoft.com/schemas/VisualStudio/TeamTest/2010"><Times start="2026-11-05T10:00:01.0000000+03:00" finish="2026-11-05T10:00:09.0000000+03:00" /><Results><UnitTestResult testId="1" duration="00:00:02.0000000" /><UnitTestResult testId="2" duration="00:00:06.0000000" /></Results><TestDefinitions><UnitTest id="1"><TestMethod className="Namespace.A" /></UnitTest><UnitTest id="2"><TestMethod className="Namespace.B" /></UnitTest></TestDefinitions></TestRun>
TRX
# seed: an earlier run's artifacts in the check folder. stubbed <STUB_FAIL> <STUB_TRX>: gate_check.sh with the fakes first on the PATH
# and KIT_TEST_CULTURE=en-US inherited; OUT and RC as run's, and in CALLED the checks called, in order. gate: the two together.
ARTIFACTS="build.log tsc.log eslint.log eslint-report.json eslint-trusted.json vitest-files.log vitest-files.json vitest.log vitest.json vitest-rerun.log vitest-rerun.json vite.log suite.log suite-umalqura.log suite.trx suite-slowest.txt tooling.txt select.txt select.log change-diff.z change-untracked.z change.z change-paths.txt readers.z suite-Old.Tests.log suite-Old.Tests.trx"
GITCALLS="$W/git-calls.txt"; GIT_DIFF=; GIT_LS=; GIT_FAIL=; SORT_FAIL=; SELECT_FAIL=; VCALLS="$W/vitest-calls.txt"; VFILES="$W/vitest-files.txt"; SCENARIO=
seed() { mkdir -p "$O"; base_tree "$CLIENT/eslint-baseline.json" > "$O/../base.tree"; rm -f "$CALLS" "$VCALLS" "$VFILES" "$GITCALLS" "$LRCALLS"; rm -rf "$GATE/frontend/project-web/dist"; for f in $ARTIFACTS; do echo old > "$O/$f"; done; }
stubbed() { OUT=$(env PATH="$B:$PATH" KIT_TEST_CULTURE=en-US STUB_CALLS="$CALLS" STUB_VITEST="$VCALLS" STUB_VITEST_FILES="$VFILES" STUB_GIT_CALLS="$GITCALLS" STUB_GIT_DIFF="$GIT_DIFF" STUB_GIT_LS="$GIT_LS" STUB_GIT_FAIL="$GIT_FAIL" STUB_O="$O" STUB_SORT_FAIL="$SORT_FAIL" STUB_SELECT_FAIL="$SELECT_FAIL" STUB_SCENARIO="$SCENARIO" STUB_LR_CALLS="$LRCALLS" STUB_LR_BASE="$W/CLAUDE.base" STUB_LR_BREAK="$LR_BREAK" STUB_FAIL="$1" STUB_TRX="$2" STUB_TRX_FILE="$W/valid.trx" KIT_LANES="$W/lanes" PIPELINE_WORK="$W/work" bash "$P/gate_check.sh" GATE8 2>&1); RC=$?; OUT=${OUT//$'\r'/}; CALLED=$(sed 's/ | culture=.*//; s/^dotnet build .*/build/; s/^dotnet test .*/suite/' "$CALLS" 2>/dev/null | tr '\n' ' '); }
gate() { seed; stubbed "$@"; }
ends() { [ "$(tail -n 2 <<<"$OUT" | tr '\n' ' ')" = "ALL DONE exit=$1 " ]; }
absent() { local f; for f in "$@"; do [ ! -e "$O/$f" ] || return 1; done; }
# Lane 793: the developer-tooling tests at the gate. A skip adds the three excludes to every vitest call and the filter
# to the dotnet test call; whole: neither is there; git_once: each of the two listings of the gate's change ran once.
EXCL='--exclude src/pages/devlanes/** --exclude src/pages/devboards/** --exclude src/shared/api/devBoards.test.ts'
FILT='--filter FullyQualifiedName!~Project.Tests.DevLanes.&FullyQualifiedName!~Project.Tests.DevBoards.&FullyQualifiedName!~Project.Tests.AzureBoards.'
RUN_LINE="tooling: run — a tooling path is in the gate's change"; SKIP_LINE="tooling: skip — no tooling path in the gate's change"
UNREAD_LINE="tooling: run — the gate's change could not be read"
whole() { [ "$(grep -cF -- '--exclude' "$VCALLS")" = 0 ] && ! grep '^dotnet test ' "$CALLS" | grep -qF -- '--filter'; }
git_once() { [ "$(grep -c '^diff$' "$GITCALLS")" = 1 ] && [ "$(grep -c '^ls-files$' "$GITCALLS")" = 1 ]; }
first_line() { head -n 1 "$O/tooling.txt" | tr -d '\r'; }
skipped() { grep -qx "$SKIP_LINE" <<<"$OUT" && [ "$(cat "$O/tooling.txt")" = "$SKIP_LINE" ] && grep '^dotnet test ' "$CALLS" | grep -qF -- "$FILT" \
  && [ "$(grep -c . "$VCALLS")" -ge 2 ] && [ "$(grep -cF -- "$EXCL" "$VCALLS")" = "$(grep -c . "$VCALLS")" ] && git_once; }

GIT_DIFF='M\tbackend/Project.Logic/WorkQuality/X.cs\n'; GIT_LS='tests/Project.Tests/Fakes/New.cs\n'; gate "" good; GIT_DIFF=; GIT_LS=
TESTS=$(grep -c '^dotnet test ' "$CALLS")
[ $RC = 0 ] && ends 0 && [ "$CALLED" = "build tsc eslint vitest vite suite " ] && [ "$TESTS" = 1 ] && [ "$(head -n 1 <<<"$OUT" | cut -d' ' -f1-2)" = "markers: 0" ] && ! grep '^dotnet test ' "$CALLS" | grep -qE ' -o | --no-build' && skipped \
  && ok "Q7 every check exits 0: markers, build, tsc, eslint, vitest, vite, suite in that order, one dotnet test with no -o, ALL DONE, exit=0; with no tooling path in the change, «tooling: skip …» printed and alone in tooling.txt, the dotnet test filtered, the vitest list and run each with the three excludes, each listing of the change once" \
  || ko Q7 "$(show) called: $CALLED; dotnet test calls: $TESTS; $(grep '^dotnet test ' "$CALLS"); vitest: $(tr '\n' '|' < "$VCALLS")"
grep '^dotnet test ' "$CALLS" | grep -q ' | culture=absent$' && ok "Q7a the culture variable the gate inherited is absent at the dotnet test call" || ko Q7a "$(grep '^dotnet test ' "$CALLS")"
[ -s "$O/suite-slowest.txt" ] && ! grep -q '^old' "$O/suite-slowest.txt" && absent suite-umalqura.log && grep -q 'wall clock' <<<"$OUT" && grep -q '^sum of' <<<"$OUT" \
  && [ "$(grep -n -m1 'Namespace.B' <<<"$OUT" | cut -d: -f1)" -lt "$(grep -n -m1 'Namespace.A' <<<"$OUT" | cut -d: -f1)" ] && [ ! -e "$GATE/frontend/project-web/dist" ] \
  && ok "Q7b suite-slowest.txt is written, its largest line first and its two totals are printed, the old second suite's log an earlier gate left is gone, and the client's dist is removed" || ko Q7b "$(show) slowest: $(tr '\n' '|' < "$O/suite-slowest.txt")"

gate tsc good
sk=$(grep -c '^skipped: ' <<<"$OUT")
[ $RC = 1 ] && ends 1 && [ "$CALLED" = "build tsc " ] && [ "$sk" = 4 ] && grep -qx 'skipped: eslint (tsc failed)' <<<"$OUT" && grep -qx 'skipped: vitest (tsc failed)' <<<"$OUT" && grep -qx 'skipped: vite (tsc failed)' <<<"$OUT" && grep -qx 'skipped: suite (tsc failed)' <<<"$OUT" \
  && ok "Q8 tsc exits 1: no eslint, vitest, vite or dotnet test, a skipped line for each, exit=1" || ko Q8 "$(show) called: $CALLED"
absent eslint.log eslint-report.json eslint-trusted.json vitest-files.log vitest-files.json vitest.log vitest.json vitest-rerun.log vitest-rerun.json vite.log suite.log suite.trx suite-slowest.txt && [ "$(tail -n 1 "$O/tsc.log")" = "exit=1" ] && [ ! -e "$GATE/frontend/project-web/dist" ] && [ ! -e "$VCALLS" ] \
  && ok "Q8a the old logs of the skipped checks (the eslint step's three among them), the client suite's file list and reports and both old suite artifacts are gone, vitest is not even listed, and tsc's own log is this run's" || ko Q8a "left: $(ls "$O" | tr '\n' ' '); vitest calls: $(cat "$VCALLS" 2>/dev/null)"

gate suite none
[ $RC = 1 ] && ends 1 && [ "$CALLED" = "build tsc eslint vitest vite suite " ] && absent suite-slowest.txt suite.trx && [ "$(grep -c '^suite-slowest: ' <<<"$OUT")" = 1 ] && [ ! -e "$GATE/frontend/project-web/dist" ] \
  && ok "Q9 dotnet test fails and leaves no trx: exit=1, one diagnostic, no suite-slowest.txt" || ko Q9 "$(show) called: $CALLED; left: $(ls "$O" | tr '\n' ' ')"

gate suite good
[ $RC = 1 ] && ends 1 && [ -s "$O/suite-slowest.txt" ] && ok "Q10 dotnet test fails and leaves its trx: the times are still measured, exit=1" || ko Q10 "$(show)"

gate "" bad
[ $RC = 0 ] && ends 0 && [ "$(grep -c '^suite-slowest: ' <<<"$OUT")" = 1 ] && absent suite-slowest.txt && ! grep -q 'wall clock' <<<"$OUT" \
  && ok "Q11 a trx suite_times.py refuses: one line, no rows and no totals, and the suite's exit 0 stands" || ko Q11 "$(show)"

seed; echo '<<<<<<< ours' > "$GATE/marker.txt"; stubbed "" good; rm -f "$GATE/marker.txt"
[ $RC = 1 ] && ends 1 && [ -z "$CALLED" ] && [ "$(head -n 2 <<<"$OUT" | tail -n 1 | cut -d' ' -f1-2)" = "markers: 1" ] && [ "$(grep -c '^skipped: .* (markers failed)$' <<<"$OUT")" = 6 ] && absent build.log suite.trx \
  && ok "Q12 a conflict marker left is the first failure: no check runs, six skipped lines, exit=1" || ko Q12 "$(show) called: $CALLED"

seed; rm -f "$O/suite.trx"; mkdir "$O/suite.trx"; echo held > "$O/suite.trx/file"; stubbed "" good; rm -rf "$O/suite.trx"
[ $RC = 1 ] && [ "$(tail -n 1 <<<"$OUT")" = "exit=1" ] && [ -z "$CALLED" ] && ok "Q13 an old artifact that cannot be removed ends it before any check, exit=1" || ko Q13 "$(show) called: $CALLED"

gate build good
[ $RC = 1 ] && ends 1 && [ "$CALLED" = "build " ] && [ "$(grep -c '^skipped: .* (build failed)$' <<<"$OUT")" = 5 ] && ok "Q14 the build exits 1: nothing after it runs, five skipped lines, exit=1" || ko Q14 "$(show) called: $CALLED"

gate vite good
[ $RC = 1 ] && ends 1 && [ "$CALLED" = "build tsc eslint vitest vite " ] && grep -qx 'skipped: suite (vite failed)' <<<"$OUT" && [ ! -e "$GATE/frontend/project-web/dist" ] && absent suite.log suite.trx \
  && ok "Q15 the client's build exits 1 after making its dist: the dist is removed, the suite skipped, exit=1" || ko Q15 "$(show) called: $CALLED"

seed; mv "$GATE/frontend" "$GATE/no-client"; stubbed "" good; mv "$GATE/no-client" "$GATE/frontend"
[ $RC = 1 ] && ends 1 && [ "$CALLED" = "build " ] && grep -q '^no client in ' <<<"$OUT" && grep -qx 'skipped: tsc (client failed)' <<<"$OUT" && grep -qx 'skipped: suite (client failed)' <<<"$OUT" \
  && ok "Q16 a gate with no client folder: said, the later checks skipped, exit=1" || ko Q16 "$(show) called: $CALLED"

# Lane 360 (items 1380, 1359): the client suite's second run of the files whose worker never started. scenario <name> <files>
# <never started> <failed tests> <error: none|other|timeout> <second run: pass|fail|missing|none> makes a folder the fake vitest
# answers from: the list of <files>, a first run whose last <never started> files are absent from its report, each with vitest's own
# start error in its log (with «timeout», the last one's error is the runner timeout, which names no file), the first <failed tests>
# of the rest failed, «other» one more unhandled error; and the second run's report and exit. GONE is the files that never started.
cat > "$W/scenario.py" <<'PY'
import json, os, sys
folder, total, gone, failed, error, second = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), sys.argv[5], sys.argv[6]
os.makedirs(folder, exist_ok=True)
def write(name, value):
    with open(os.path.join(folder, name), 'w', encoding='utf-8', newline='\n') as f: f.write(value if isinstance(value, str) else json.dumps(value))
files = [f'G:/gate8/frontend/project-web/src/f{i:02}.test.ts' for i in range(total)]
ran, never = files[:total - gone], files[total - gone:]
def report(results, failures): return {'numFailedTests': failures, 'numFailedTestSuites': 1 if failures else 0, 'testResults': results}
def result(file, status): return {'name': file.replace('/', '\\'), 'assertionResults': [{'status': status}]}  # vitest's own slashes on Windows
write('list.json', [{'file': f} for f in files])
write('run1.json', report([result(f, 'failed' if i < failed else 'passed') for i, f in enumerate(ran)], failed))
errors = [f'Error: [vitest-pool]: Failed to start forks worker for test files {f}.' for f in never]
if error == 'timeout' and errors: errors[-1] = 'Error: [vitest-pool]: Timeout starting forks runner.'
if error == 'other': errors.append('TypeError: Cannot read properties of undefined')
summary = f' Test Files  {len(ran)} passed ({len(ran)})\n      Tests  {len(ran)} passed ({len(ran)})\n'
write('run1.log', ''.join(f'\u23af\u23af Unhandled Error \u23af\u23af\n{e}\n\n' for e in errors) + summary + (f"     Errors  {len(errors)} error{'s' if len(errors) > 1 else ''}\n" if errors else ''))
write('run1.rc', '1' if errors or failed else '0')
if second == 'pass': write('run2.json', report([result(f, 'passed') for f in never], 0)); write('run2.rc', '0')
if second == 'fail': write('run2.json', report([result(f, 'failed' if i == 0 else 'passed') for i, f in enumerate(never)], 1)); write('run2.rc', '1')
if second == 'missing': write('run2.json', report([result(f, 'passed') for f in never[:-1]], 0)); write('run2.rc', '0')
print(' '.join(never))
PY
scenario() { SCENARIO="$W/scenarios/$1"; GONE=$(python "$W/scenario.py" "$SCENARIO" "${@:2}"); GONE=${GONE//$'\r'/}; }
runs() { cat "$VCALLS" 2>/dev/null | grep -c '^vitest run '; }
second_files() { sed -n '2p' "$VFILES" 2>/dev/null | sed 's/^files: //'; }
rerun_line() { grep -c "^vitest rerun: $1 file(s) whose worker never started, exit=$2\$" <<<"$OUT"; }

scenario a 5 0 0 none none; gate "" good
[ $RC = 0 ] && ends 0 && [ "$(runs)" = 1 ] && [ "$CALLED" = "build tsc eslint vitest vite suite " ] && ! grep -q '^vitest rerun' <<<"$OUT" \
  && ok "Q-a a first run that passes: one vitest run, no rerun line, exit=0" || ko Q-a "$(show) runs: $(runs); called: $CALLED"

scenario b 10 3 0 timeout pass; gate "" good
[ $RC = 0 ] && ends 0 && [ "$(runs)" = 2 ] && [ "$CALLED" = "build tsc eslint vitest vitest vite suite " ] && [ "$(second_files)" = "$GONE" ] && [ "$(rerun_line 3 0)" = 1 ] \
  && [ "$(grep -cxF -f <(tr ' ' '\n' <<<"$GONE") <<<"$OUT")" = 3 ] && grep -qE '^vitest: +Test Files 7 passed \(7\)' <<<"$OUT" \
  && ok "Q-b 3 files never started (one by the runner's timeout) and nothing failed: one second run on exactly those 3, each named, its pass the check's, the later checks run, exit=0" \
  || ko Q-b "$(show) runs: $(runs); called: $CALLED; second run's files: «$(second_files)», expected «$GONE»"

[ "$(grep '^vitest run ' "$VCALLS" | grep -c ' --maxWorkers=4 ')" = 2 ] && [ "$(grep -c -- '--maxWorkers=' "$VCALLS")" = 2 ] && [ "$(grep '^vitest run ' "$VCALLS" | grep -c -- ' --reporter=default --reporter=json --outputFile=')" = 2 ] \
  && ok "Q-g both runs ask for --maxWorkers=4, each with the default and the json reporters" || ko Q-g "$(tr '\n' '|' < "$VCALLS")"

scenario c 10 3 0 none fail; gate "" good
[ $RC = 1 ] && ends 1 && [ "$(runs)" = 2 ] && [ "$(second_files)" = "$GONE" ] && [ "$(rerun_line 3 1)" = 1 ] && grep -qx "vitest: failed in the rerun: ${GONE%% *}" <<<"$OUT" \
  && grep -qx 'skipped: vite (vitest failed)' <<<"$OUT" && ok "Q-c the second run fails: its files named, the one that failed said, vite and the suite skipped, exit=1" || ko Q-c "$(show) runs: $(runs)"

scenario d 6 1 1 none none; gate "" good
[ $RC = 1 ] && ends 1 && [ "$(runs)" = 1 ] && grep -qx 'vitest rerun: none (1 test(s) and 1 suite(s) failed)' <<<"$OUT" \
  && ok "Q-d 1 file never started and 1 test failed: no second run, the reason said, exit=1" || ko Q-d "$(show) runs: $(runs)"

scenario e 50 41 0 none none; gate "" good
[ $RC = 1 ] && ends 1 && [ "$(runs)" = 1 ] && grep -qx 'vitest rerun: none (41 files whose worker never started, more than 40)' <<<"$OUT" \
  && ok "Q-e 41 files never started: no second run, «vitest rerun: none (…)», exit=1" || ko Q-e "$(show) runs: $(runs)"

scenario f 10 3 0 none missing; gate "" good
[ $RC = 1 ] && ends 1 && [ "$(runs)" = 2 ] && [ "$(second_files)" = "$GONE" ] && grep -qx "vitest: never started: ${GONE##* }" <<<"$OUT" && [ "$(grep -c '^vitest: never started: ' <<<"$OUT")" = 1 ] \
  && ok "Q-f a second run that exits 0 but leaves one of them out of its report: «vitest: never started: <file>», exit=1" || ko Q-f "$(show) runs: $(runs)"

# Lane 793: the tooling decision's cases. tgate <tracked diff> <untracked list> <failing listing> <failing sort>: the gate with
# the fake git's answers and, when the fourth is set, a sort that fails with no output.
SCENARIO=
tgate() { GIT_DIFF=$1; GIT_LS=$2; GIT_FAIL=$3; SORT_FAIL=$4; gate "" good; GIT_DIFF=; GIT_LS=; GIT_FAIL=; SORT_FAIL=; }
bad=""
for path in frontend/project-web/src/pages/devlanes/LanesPage.tsx tests/Project.Tests/DevBoards/X.cs tools/bin/example.sh; do
  tgate "M\t$path\n" '' "" ""
  [ $RC = 0 ] && ends 0 && [ "$(first_line)" = "$RUN_LINE" ] && grep -qx "$path" "$O/tooling.txt" && whole && git_once || bad="$bad $path: $(show) $(tr '\n' '|' < "$VCALLS");"
done
[ -z "$bad" ] && ok "Q7t a tooling path in the change — a page of the lanes board, only a tooling test, only tools/bin/example.sh (a /bin/ path kept; Q7b is Lane 340's case): tooling run, the path in tooling.txt, vitest and the suite whole, each listing once" || ko Q7t "$bad"
tgate '' 'tests/Project.Tests/DevBoards/Untracked.cs\n' "" ""
[ $RC = 0 ] && ends 0 && [ "$(first_line)" = "$RUN_LINE" ] && grep -qx 'tests/Project.Tests/DevBoards/Untracked.cs' "$O/tooling.txt" && whole && git_once \
  && ok "Q7n the tracked diff empty, one untracked tooling test: tooling run, the path in tooling.txt, both suites whole, each git listing once" || ko Q7n "$(show)"
for lf in d:diff l:ls s:sort; do
  id="Q7u${lf%%:*}"; what=${lf#*:}
  if [ "$what" = sort ]; then tgate 'M\ttools/bin/example.sh\n' '' "" 1; else tgate '' '' "$what" ""; fi
  [ $RC = 0 ] && ends 0 && [ "$(cat "$O/tooling.txt")" = "$UNREAD_LINE" ] && whole && git_once && grep -qx "$UNREAD_LINE" <<<"$OUT" \
    && ok "$id the $what of the change's listing fails (git's after partial output, sort with none): tooling run, tooling.txt exactly the reason with no path, discovery, vitest and the suite whole, each listing once" || ko "$id" "$(show) $(cat "$O/tooling.txt")"
done
# Q7r: the discovery holds one ordinary file and one under each excluded pattern; the fake vitest list leaves out what an --exclude matches.
scenario r 1 1 0 none pass
python -c "
import json, sys
p = sys.argv[1]; files = json.load(open(p, encoding='utf-8'))
files += [{'file': 'G:/gate8/frontend/project-web/' + f} for f in sys.argv[2:]]
json.dump(files, open(p, 'w', encoding='utf-8'))
" "$SCENARIO/list.json" src/pages/devlanes/LanesPage.test.tsx src/pages/devboards/BoardsPage.test.tsx src/shared/api/devBoards.test.ts
GIT_DIFF='M\tbackend/Project.Logic/WorkQuality/X.cs\n'; gate "" good; GIT_DIFF=
[ $RC = 0 ] && ends 0 && [ "$(runs)" = 2 ] && [ "$(second_files)" = "$GONE" ] && [ "$(grep -cF -- "$EXCL" "$VCALLS")" = 3 ] && grep '^vitest list ' "$VCALLS" | grep -qF -- "$EXCL" \
  && grep -qF "$GONE" "$O/vitest-files.json" && ! grep -qiE 'devlanes|devboards' "$O/vitest-files.json" \
  && ok "Q7r a skip: the discovery, the run and the rerun each carry the three excludes, no tooling file is in vitest-files.json, and the rerun runs the one ordinary file whose worker never started, once" || ko Q7r "$(show) $(tr '\n' '|' < "$VCALLS") files: $(second_files); listed: $(cat "$O/vitest-files.json" 2>/dev/null)"
SCENARIO=

# ---- Lane 795: which tests the gate runs. test_select.py runs for real on the scratch gate (one test project, its solution and a
# guard test, made above); a case adds and removes a second test project, a feature folder or a broken file. The fake python makes the
# selector or the inventory fail where a case asks. «Excludes» are the tooling exclusions of a work item, applied on top of a selection.
SOLUTION1='<Solution><Project Path="tests/Project.Tests/Project.Tests.csproj" /></Solution>'
add_m() {
  mkdir -p "$GATE/backend/M" "$GATE/tests/M.Tests"
  printf '<Project Sdk="Microsoft.NET.Sdk" />\n' > "$GATE/backend/M/M.csproj"
  printf '<Project Sdk="Microsoft.NET.Sdk"><ItemGroup><ProjectReference Include="../../backend/M/M.csproj" /></ItemGroup></Project>\n' > "$GATE/tests/M.Tests/M.Tests.csproj"
  printf '<Solution><Project Path="tests/Project.Tests/Project.Tests.csproj" /><Project Path="backend/M/M.csproj" /><Project Path="tests/M.Tests/M.Tests.csproj" /></Solution>\n' > "$GATE/Project.slnx"
}
del_m() { rm -rf "$GATE/backend" "$GATE/tests/M.Tests" "$GATE/tests/Other.Tests"; printf '%s\n' "$SOLUTION1" > "$GATE/Project.slnx"; }
page() { mkdir -p "$CLIENT/src/pages/quality"; printf '%s\n' "$1" > "$CLIENT/src/pages/quality/X.tsx"; }
del_page() { rm -rf "$CLIENT/src/pages"; }
GUARD=src/Clean.guard.test.ts
QDIFF='M\tfrontend/project-web/src/pages/quality/X.tsx\n'
dtests() { grep -c '^dotnet test ' "$CALLS"; }
unfiltered() { ! grep '^dotnet test ' "$CALLS" | grep -qF -- '--filter'; }
vcarries() { [ "$(grep -cF -- "$1" "$VCALLS")" = "$2" ]; }
selected_line() { grep -qxF "$1" <<<"$OUT"; }

# Q7s: a feature folder changed, tooling skipped: the list and the run carry the folder, the guard and the three excludes — the same
# arguments — and the rerun only the unstarted file with the excludes.
page 'export const X = 1'; scenario s1 2 1 0 none pass
GIT_DIFF="$QDIFF"; gate "" good; GIT_DIFF=
[ $RC = 0 ] && ends 0 && selected_line "select: client: folders — quality changed; 1 feature folder(s) reach it" && [ "$(runs)" = 2 ] && [ "$(second_files)" = "$GONE" ] \
  && vcarries "src/pages/quality/ $GUARD $EXCL" 2 && grep '^vitest list ' "$VCALLS" | grep -qF -- "--filesOnly src/pages/quality/ $GUARD $EXCL" \
  && ! sed -n '2p' <<<"$(grep '^vitest run ' "$VCALLS")" | grep -qF -- 'src/pages/quality/' && sed -n '2p' <<<"$(grep '^vitest run ' "$VCALLS")" | grep -qF -- "$EXCL" \
  && grep -qxF "vitest-excludes: ${EXCL}" "$O/select.txt" && grep -qx 'client-filter: src/pages/quality/' "$O/select.txt" && git_once \
  && ok "Q7s a feature folder changed: vitest list and run carry the same folder filter, the guard and the excludes; the rerun only the unstarted file; select.txt records the effective arguments" \
  || ko Q7s "$(show) $(tr '\n' '|' < "$VCALLS") select: $(tr '\n' '|' < "$O/select.txt")"

# Q7sw: a shared client file changed: the whole client — no filter at all — and the excludes stay (no doubt in a mapped change)
GIT_DIFF='M\tfrontend/project-web/src/shared/ui/A.tsx\n'; gate "" good; GIT_DIFF=
[ $RC = 0 ] && ends 0 && selected_line "select: client: whole — src/shared/ui/A.tsx is shared, the shell, the root or the configuration" \
  && ! grep -qF -- "$GUARD" "$VCALLS" && vcarries "$EXCL" "$(grep -c . "$VCALLS")" && skipped \
  && ok "Q7sw a shared client file changed: client whole, no filter, the tooling excludes kept on the list and the run" || ko Q7sw "$(show) $(tr '\n' '|' < "$VCALLS")"
del_page; SCENARIO=

# Q7sp: a second test project in the change's reach: the suite runs once for each, tests/Project.Tests first and as «suite», the other as
# «suite-M.Tests» with its own log and trx and its own summary line; a failure of the first stops the second; the old artifact is gone.
add_m
GIT_DIFF='M\tbackend/M/x.cs\n'; gate "" good; GIT_DIFF=
calls=$(grep '^dotnet test ' "$CALLS")
[ $RC = 0 ] && ends 0 && [ "$(dtests)" = 2 ] && [ "$(sed -n 1p <<<"$calls" | cut -d' ' -f3)" = tests/Project.Tests ] && [ "$(sed -n 2p <<<"$calls" | cut -d' ' -f3)" = tests/M.Tests ] \
  && [ "$(grep -cF -- "$FILT" <<<"$calls")" = 2 ] && grep -q '^suite: ' <<<"$OUT" && grep -q '^suite-M.Tests: Passed!' <<<"$OUT" && [ "$(tail -n 1 "$O/suite-M.Tests.log")" = exit=0 ] \
  && [ -f "$O/suite-M.Tests.trx" ] && [ -f "$O/suite.trx" ] && ! grep -q '^old' "$O/suite-M.Tests.log" && [ ! -e "$O/suite-Old.Tests.log" ] && [ ! -e "$O/suite-Old.Tests.trx" ] \
  && grep -qx 'server-project: tests/M.Tests' "$O/select.txt" && ! grep -q '^unregistered' "$O/select.txt" \
  && ok "Q7sp a second test project: the suite runs twice, in order, each with its own log, trx and summary line, the tooling filter on both, an old suite-<X> artifact removed" || ko Q7sp "$(show) $calls"
GIT_DIFF='M\tbackend/M/x.cs\n'; gate suite good; GIT_DIFF=
[ $RC = 1 ] && ends 1 && [ "$(dtests)" = 1 ] && grep -qx 'skipped: suite-M.Tests (suite failed)' <<<"$OUT" && [ ! -e "$O/suite-M.Tests.log" ] \
  && ok "Q7spf the first project fails: the second is «skipped: suite-M.Tests (suite failed)», no log, exit=1" || ko Q7spf "$(show) $(grep '^dotnet test ' "$CALLS")"

# Q7sa: the selector exits 1 after writing a partial select.txt (only tests/Project.Tests): everything, with no tooling exclusion at all
SELECT_FAIL=selector; GIT_DIFF='M\tbackend/M/x.cs\n'; gate "" good; GIT_DIFF=; SELECT_FAIL=
[ $RC = 0 ] && ends 0 && selected_line "select: all — test_select.py exited 1; tooling exclusions off" && [ "$(dtests)" = 2 ] && unfiltered && ! grep -qF -- '--exclude' "$VCALLS" && ! grep -qF -- "$GUARD" "$VCALLS" \
  && grep -qx 'server-project: tests/M.Tests' "$O/select.txt" && grep -qx 'selection-doubt: client — test_select.py exited 1' "$O/select.txt" && grep -qx 'tooling exclusions off — the selection is in doubt' "$O/tooling.txt" && git_once \
  && ok "Q7sa the selector fails after a partial list: «select: all — …; tooling exclusions off», both projects unfiltered, the client whole with no exclude and no filter, select.txt replaced" || ko Q7sa "$(show) $(cat "$O/select.txt")"
# Q7sv (fix round 2): the selector exits 0 with «server: all» over a partial project list: the inventory's every project runs, unfiltered
SELECT_FAIL=partial-all; GIT_DIFF='M\tbackend/M/x.cs\n'; gate "" good; GIT_DIFF=; SELECT_FAIL=
[ $RC = 0 ] && ends 0 && [ "$(dtests)" = 2 ] && unfiltered && grep -qx 'suite-projects: tests/Project.Tests tests/M.Tests' "$O/select.txt" \
  && ok "Q7sv «server: all» over a partial list: both of the inventory's projects run unfiltered, select.txt records them" || ko Q7sv "$(show) $(grep '^dotnet test ' "$CALLS") $(cat "$O/select.txt")"

# Q7sg: each git listing fails in turn after one valid record, and a diff that ends inside a pair: the failure named, everything runs
bad=""
for gf in diff:'git diff exited 128' ls:'git ls-files exited 128' truncated:'the change list holds a status with no path'; do
  GIT_FAIL=${gf%%:*}; gate "" good; GIT_FAIL=
  [ $RC = 0 ] && ends 0 && grep -qF "select: all — the gate's change could not be read (${gf#*:}); tooling exclusions off" <<<"$OUT" && [ "$(dtests)" = 2 ] && unfiltered \
    && ! grep -qF -- '--exclude' "$VCALLS" && ! grep -qF -- "$GUARD" "$VCALLS" && git_once || bad="$bad ${gf%%:*}: $(show) $(tr '\n' '|' < "$VCALLS");"
done
[ -z "$bad" ] && ok "Q7sg a git listing that fails after a valid record, or a diff that ends inside a pair: the failure named, both projects unfiltered, the client with no filter and no exclude, each listing once" || ko Q7sg "$bad"
# Q7sx (fix round 2): the one write of change-paths.txt fails: doubt, never an empty change that skips the tooling tests
GIT_FAIL=paths; GIT_DIFF='M\tbackend/M/x.cs\n'; gate "" good; GIT_FAIL=; GIT_DIFF=; rm -rf "$O/change-paths.txt"
[ $RC = 0 ] && ends 0 && grep -qx "tooling: run — the gate's change could not be read" <<<"$OUT" \
  && grep -qxF "select: all — the gate's change could not be read (the changed paths could not be written); tooling exclusions off" <<<"$OUT" \
  && [ "$(dtests)" = 2 ] && unfiltered && ! grep -qF -- '--exclude' "$VCALLS" \
  && ok "Q7sx change-paths.txt cannot be written: tooling run, «select: all — …; tooling exclusions off», both projects unfiltered, the client with no exclude" || ko Q7sx "$(show)"

# a work item (Lane 863): lane-run-rules at a gate that changes the rules. The scratch gate's tools/pipeline/checks/run_checks.sh is the
# stand-in (written once above): it records its call and, like the check it stands for, prints «FAIL one-sided edit» and exits 1 when
# the gate's CLAUDE.md differs from its base, else «PASS» and 0. Each case is a fresh seed and a fresh run; LR_BREAK names what the
# python stand-in does to change-paths.txt after test_select.py ran, so lane_rules_scope finds it missing or a folder.
lr_calls() { [ -f "$LRCALLS" ] || { echo 0; return; }; grep -c '^run_checks ' "$LRCALLS"; true; }
lr_case() { GIT_DIFF="$1"; GIT_FAIL="$2"; LR_BREAK="$3"; gate "" good; GIT_DIFF=; GIT_FAIL=; LR_BREAK=; }
printf 'edited\n' > "$GATE/CLAUDE.md"
lr_case 'M\tCLAUDE.md\n' "" ""
printf 'base\n' > "$GATE/CLAUDE.md"
[ $RC != 0 ] && grep -qx "lane-rules: run — a rules file is in the gate's change" <<<"$OUT" && [ "$(lr_calls)" = 1 ] && grep -q '^FAIL one-sided edit' "$O/lane-rules.log" && [ "$(tail -n 1 "$O/lane-rules.log")" = exit=1 ] \
  && grep -qx "skipped: vitest (lane-rules failed)" <<<"$OUT" && ! grep -q '^vitest run' "$VCALLS" 2>/dev/null && ends 1 \
  && ok "G-lane-rules-run a one-sided CLAUDE.md edit: «lane-rules: run», one call, the stand-in's FAIL, the gate fails at lane-rules and its later steps print «skipped:»" || ko G-lane-rules-run "$(show) calls $(lr_calls)"
lr_case 'M\t.claude/agents/lane-worker.md\n' "" ""
[ $RC = 0 ] && ends 0 && grep -qx "lane-rules: run — a rules file is in the gate's change" <<<"$OUT" && [ "$(lr_calls)" = 1 ] && grep -q '^PASS' "$O/lane-rules.log" && grep -q '^vitest run' "$VCALLS" \
  && ok "G-lane-rules-worker only the lane worker's file changed: «lane-rules: run», one call, the gate goes on to the client's tests" || ko G-lane-rules-worker "$(show) calls $(lr_calls)"
lr_case "" diff ""
[ $RC = 0 ] && ends 0 && grep -qx "lane-rules: run — the gate's change could not be read" <<<"$OUT" && [ "$(lr_calls)" = 1 ] && grep -q '^vitest run' "$VCALLS" \
  && ok "G-lane-rules-doubt a change that could not be read: «lane-rules: run», one call, the gate goes on when the stand-in passes" || ko G-lane-rules-doubt "$(show) calls $(lr_calls)"
bad=
for d in '' 'M\tdocs/a.md\n' 'M\tdocs/CLAUDE.md\n' 'M\t.claude/agents/lane-worker.md.bak\n'; do
  lr_case "$d" "" ""
  [ $RC = 0 ] && ends 0 && grep -qx "lane-rules: skip — the change names neither file" <<<"$OUT" && [ "$(lr_calls)" = 0 ] && [ ! -e "$O/lane-rules.log" ] && [ "$(cat "$O/lane-rules.txt")" = "lane-rules: skip — the change names neither file" ] \
    || bad="$bad [$d: $(show)]"
done
[ -z "$bad" ] && ok "G-lane-rules-skip an empty change, an unrelated file, docs/CLAUDE.md and a «.bak» of the worker's file: «lane-rules: skip — the change names neither file», no call, no lane-rules.log" || ko G-lane-rules-skip "$bad"
bad=
for br in missing dir; do
  lr_case 'M\tdocs/a.md\n' "" "$br"
  [ $RC = 0 ] && ends 0 && grep -qx "lane-rules: run — the gate's change list could not be searched" <<<"$OUT" && [ "$(lr_calls)" = 1 ] && grep -q '^vitest run' "$VCALLS" || bad="$bad [$br: $(show)]"
  rm -rf "$O/change-paths.txt"
done
[ -z "$bad" ] && ok "G-lane-rules-list-error a change list missing, or a folder, when lane_rules_scope begins: «lane-rules: run», one call, the gate goes on when the stand-in passes" || ko G-lane-rules-list-error "$bad"

# Q7sd: doubt inside the selector — a project file that cannot be read — runs every project unfiltered; the client keeps its mapped selection
mkdir -p "$GATE/backend/Bad"; printf '<Project><not xml' > "$GATE/backend/Bad/Bad.csproj"
GIT_DIFF='M\tbackend/M/x.cs\n'; gate "" good; GIT_DIFF=
[ $RC = 0 ] && ends 0 && grep -q '^select: selection-doubt: server — backend/Bad/Bad.csproj cannot be read' <<<"$OUT" && [ "$(dtests)" = 2 ] && unfiltered \
  && vcarries "$GUARD $EXCL" "$(grep -c '^vitest ' "$VCALLS")" \
  && ok "Q7sd server doubt in test_select.py: «selection-doubt: server» printed, every project unfiltered, the client's guards and excludes untouched" || ko Q7sd "$(show) $(tr '\n' '|' < "$VCALLS")"
rm -rf "$GATE/backend/Bad"
# client doubt: an import the scan cannot place — no filter and no exclude on the list, the run and the rerun; the suite keeps its filter
del_m; page "import { Z } from './Missing'"; scenario s2 2 1 0 none pass
GIT_DIFF="$QDIFF"; gate "" good; GIT_DIFF=
[ $RC = 0 ] && ends 0 && grep -q '^select: selection-doubt: client — src/pages/quality/X.tsx imports ./Missing' <<<"$OUT" && [ "$(runs)" = 2 ] && [ "$(second_files)" = "$GONE" ] \
  && ! grep -qF -- '--exclude' "$VCALLS" && ! grep -qF -- "$GUARD" "$VCALLS" && grep '^dotnet test ' "$CALLS" | grep -qF -- "$FILT" \
  && ok "Q7sc client doubt: «selection-doubt: client» printed, no filter and no exclude on the list, the run and the rerun, the suite's tooling filter kept" || ko Q7sc "$(show) $(tr '\n' '|' < "$VCALLS")"
del_page; SCENARIO=

# Q7si: an inventory that cannot run, and a test project Project.slnx does not list: FAILED=select, no vitest and no suite
SELECT_FAIL=inventory; gate "" good; SELECT_FAIL=
[ $RC = 1 ] && ends 1 && grep -q '^select: failed — the test projects do not match Project.slnx (inventory exit 1): error: the inventory stand-in failed' <<<"$OUT" && [ "$CALLED" = "build tsc eslint " ] \
  && grep -qx 'skipped: vitest (select failed)' <<<"$OUT" && grep -qx 'skipped: suite (select failed)' <<<"$OUT" && [ ! -e "$VCALLS" ] && absent suite.log suite.trx vitest.log \
  && ok "Q7si the inventory fails: «select: failed», no vitest and no suite, a skipped line for each, exit=1" || ko Q7si "$(show) called: $CALLED"
mkdir -p "$GATE/tests/Other.Tests"; printf '<Project Sdk="Microsoft.NET.Sdk" />\n' > "$GATE/tests/Other.Tests/Other.Tests.csproj"
gate "" good
[ $RC = 1 ] && ends 1 && grep -q '^select: failed — .*unregistered: tests/Other.Tests' <<<"$OUT" && [ "$CALLED" = "build tsc eslint " ] && grep -qx 'skipped: suite (select failed)' <<<"$OUT" \
  && ok "Q7su a test project missing from Project.slnx: «select: failed» naming it, no suite, exit=1" || ko Q7su "$(show) called: $CALLED"
del_m

scenario h 10 3 0 other none; gate "" good
[ $RC = 1 ] && ends 1 && [ "$(runs)" = 1 ] && grep -qx 'vitest rerun: none (an error that is not a worker start)' <<<"$OUT" \
  && ok "Q-h 3 files never started, nothing failed and one other unhandled error: no second run, exit=1" || ko Q-h "$(show) runs: $(runs)"

bad=""
scenario i1 10 3 0 none pass; echo "not json" > "$SCENARIO/list.json"; gate "" good
[ $RC = 1 ] && [ "$(runs)" = 1 ] && grep -qE '^vitest rerun: none \(the file list is unreadable: .*/GATE8/check/vitest-files.json: JSONDecodeError\)$' <<<"$OUT" || bad="$bad list unparsable: $(show) runs: $(runs);"
scenario i2 10 3 0 none pass; echo 1 > "$SCENARIO/list.rc"; gate "" good
[ $RC = 1 ] && [ "$(runs)" = 1 ] && grep -qE '^vitest rerun: none \(the file list is unreadable: .*/GATE8/check/vitest-files.json: vitest list exited 1\)$' <<<"$OUT" || bad="$bad list command failed: $(show) runs: $(runs);"
scenario i3 10 3 0 none pass; echo "{" > "$SCENARIO/run1.json"; gate "" good
[ $RC = 1 ] && [ "$(runs)" = 1 ] && grep -qE '^vitest rerun: none \(the first report is unreadable: .*/GATE8/check/vitest.json: JSONDecodeError\)$' <<<"$OUT" || bad="$bad first report: $(show) runs: $(runs);"
scenario i4 10 3 0 none pass; echo '{"testResults": []}' > "$SCENARIO/run2.json"; gate "" good
[ $RC = 1 ] && ends 1 && [ "$(runs)" = 2 ] && grep -qE '^vitest: the second report is unreadable: .*/GATE8/check/vitest-rerun.json: not the expected shape$' <<<"$OUT" || bad="$bad second report: $(show) runs: $(runs);"
[ -z "$bad" ] && ok "Q-i an unreadable file list (not JSON, or its command failed), first report or second report: red, the artifact named with why, no second run for the first three" || ko Q-i "$bad"
SCENARIO=

# ---- Lane 502: the eslint step. Q7c is the step on the scratch gate, green; then its judgement on clients of its own.
gate "" good
[ $RC = 0 ] && grep -qE '^eslint: summary: rules-of-hooks 0, exhaustive-deps 0 in 0 file\(s\); .*new 0; 0 directive\(s\).*ratcheted against the base tree.* exit=0$' <<<"$OUT" \
  && [ -s "$O/eslint-report.json" ] && [ -s "$O/eslint-trusted.json" ] && [ "$(tail -n 1 "$O/eslint.log")" = "exit=0" ] \
  && ok "Q7c the eslint step on a client with no violation and a baseline of empty lists: its summary line, its report and the base tree's baseline beside the log, exit=0" \
  || ko Q7c "$(grep '^eslint: ' <<<"$OUT")"

# ESLINT_PY is read out of gate_check.sh itself, so every case below judges with the production program.
eval "$(sed -n '/^read -r -d .. ESLINT_PY <<.PY.$/,/^PY$/p' "$P/gate_check.sh")"
# eslint-case.py <folder> <argument…> writes one case: a client, an eslint report, a candidate baseline and a trusted one.
# files=<rel>[,<rel>…] the src files · dir=<rel>:<n> n inline exhaustive-deps directives in that file · raw=<rel>:<line> one more
# line in that file (any directive; a two-character \n in it becomes a newline, a two-character \h a no-break space and a
# two-character \f a zero-width no-break space (U+FEFF), for a comment that spans lines or one whose directive eslint reaches
# only after trimming) ·
# obs=<rel>:<n> and hooks=<rel>:<n> n diagnostics of that rule in the report ·
# fatal=/other=/noid=<rel> one more diagnostic of that kind · report=<null|object|empty|badjson|dup|drop|nomessages> a report of
# another shape · cand=/candhooks=/candir= the candidate baseline's entries, trust=/trusthooks=/trustdir= the trusted one's ·
# baseline=/trusted=<badjson|dup|dupkey|zero|otherrule|nosections> a baseline of another shape · notrust writes no
# trusted baseline.
cat > "$W/eslint-case.py" <<'PY'
import json, os, sys
EXH, HOOKS = 'react-hooks/exhaustive-deps', 'react-hooks/rules-of-hooks'
TEXT = 'eslint-disable-line react-hooks/exhaustive-deps'
folder = sys.argv[1]
args = [(a.partition('=')[0], a.partition('=')[2]) for a in sys.argv[2:]]
def pairs(key):
    out = {}
    for k, v in args:
        if k == key and v:
            name, _, n = v.rpartition(':'); out[name] = int(n)
    return out
def named(key): return [v for k, v in args if k == key]
def flag(key): return any(k == key for k, _ in args)
def shape(key): return (named(key) or [''])[0]
files = sorted({f for v in named('files') for f in v.split(',') if f} | set(pairs('dir')) | set(pairs('obs')) | set(pairs('hooks'))
               | {v.split(':', 1)[0] for v in named('raw')} | set(named('fatal')) | set(named('other')) | set(named('noid')))
os.makedirs(folder, exist_ok=True)
for rel in files:
    path = os.path.join(folder, rel.replace('/', os.sep))
    os.makedirs(os.path.dirname(path), exist_ok=True)
    lines = ['export const x = 1']
    lines += [f'const d{i} = {i} // {TEXT}' for i in range(pairs('dir').get(rel, 0))]
    lines += [v.split(':', 1)[1].replace(chr(92) + 'n', chr(10)).replace(chr(92) + 'h', chr(160)).replace(chr(92) + 'f', chr(65279)) for v in named('raw') if v.split(':', 1)[0] == rel]
    with open(path, 'w', encoding='utf-8', newline='\n') as f: f.write('\n'.join(lines) + '\n')
def msg(rule, line): return {'ruleId': rule, 'severity': 2, 'message': 'fixture', 'line': line}
res = []
for rel in files:
    ms = [msg(EXH, 10 + i) for i in range(pairs('obs').get(rel, 0))] + [msg(HOOKS, 20 + i) for i in range(pairs('hooks').get(rel, 0))]
    if rel in named('fatal'): ms.append({'ruleId': None, 'severity': 2, 'fatal': True, 'message': 'Parsing error', 'line': 1})
    if rel in named('other'): ms.append(msg('no-unused-vars', 3))
    if rel in named('noid'): ms.append({'ruleId': None, 'severity': 2, 'message': 'a definition file', 'line': 4})
    res.append({'filePath': os.path.abspath(os.path.join(folder, rel)), 'messages': ms})
report = {'null': None, 'object': {}, 'empty': [], 'dup': res + res[:1], 'drop': res[:-1],
          'nomessages': [{'filePath': r['filePath']} for r in res]}.get(shape('report'), res)
def baseline(viol, hooks, dirs, how):
    d = {'violations': [{'file': f, 'rule': EXH, 'count': n} for f, n in sorted(viol.items())]
                      + [{'file': f, 'rule': HOOKS, 'count': n} for f, n in sorted(hooks.items())],
         'directives': [{'file': f, 'directive': TEXT, 'count': n} for f, n in sorted(dirs.items())]}
    if how == 'dup': d['violations'] += d['violations'][:1]
    if how == 'zero' and d['violations']: d['violations'][0]['count'] = 0
    if how == 'otherrule': d['violations'].append({'file': files[0], 'rule': 'no-unused-vars', 'count': 1})
    if how == 'nosections': d = {'note': 'no lists'}
    # the same key twice: json keeps the last of them, so a reader that allows it reads what the file does not say
    if how == 'dupkey':
        return '{"violations": [], "violations": %s, "directives": %s}' % (json.dumps(d['violations']), json.dumps(d['directives']))
    return 'not json' if how == 'badjson' else json.dumps(d, indent=2)
def write(name, text):
    with open(os.path.join(folder, name), 'w', encoding='utf-8', newline='\n') as f: f.write(text)
write('report.json', 'not json' if shape('report') == 'badjson' else json.dumps(report))
write('candidate.json', baseline(pairs('cand'), pairs('candhooks'), pairs('candir'), shape('baseline')))
if not flag('notrust'): write('trusted.json', baseline(pairs('trust'), pairs('trusthooks'), pairs('trustdir'), shape('trusted')))
PY
# ecase <name> <argument…>: the case's folder, fresh. judge <name> <eslint's exit code> [trusted, default the case's own]:
# the production program over it, OUT and RC as run's.
mkdir -p "$W/eslint"
ecase() { rm -rf "$W/eslint/$1"; python "$W/eslint-case.py" "$W/eslint/$1" "${@:2}"; }
judge() {
  local f="$W/eslint/$1" t="$W/eslint/$1/trusted.json"
  [ -f "$t" ] || t=-
  OUT=$(PYTHONUTF8=1 python -c "$ESLINT_PY" compare "$f" "$f/report.json" "$f/candidate.json" "${3:-$t}" "$2" 2>&1); RC=$?; OUT=${OUT//$'\r'/}
}

ecase ok files=src/Clean.tsx dir=src/Held.tsx:2 candir=src/Held.tsx:2 trustdir=src/Held.tsx:2; judge ok 0
[ $RC = 0 ] && grep -q 'new 0' <<<"$OUT" && grep -q '2 directive(s) in 1 file(s) inventoried' <<<"$OUT" && grep -q 'ratcheted against the base tree' <<<"$OUT" \
  && ok "Q-L1 a baseline that equals the counts and the inventory: exit 0, its summary line (this is also a directive that suppresses nothing, which is no finding)" || ko Q-L1 "$(show)"

ecase new obs=src/New.tsx:1; judge new 1
[ $RC = 1 ] && grep -qF 'violation: src/New.tsx [react-hooks/exhaustive-deps]: 1, the baseline allows none' <<<"$OUT" \
  && ok "Q-L2 a violation no baseline entry covers: exit 1, the file and the rule named" || ko Q-L2 "$(show)"

ecase stale files=src/Fixed.tsx cand=src/Fixed.tsx:1 trust=src/Fixed.tsx:1; judge stale 0
[ $RC = 1 ] && grep -qF 'remove the stale entry' <<<"$OUT" && ok "Q-L3 a baseline entry whose file and rule has no violation left: exit 1, the stale entry named" || ko Q-L3 "$(show)"

bad=""
ecase r4a obs=src/A.tsx:2 cand=src/A.tsx:3 trust=src/A.tsx:3; judge r4a 1
[ $RC = 1 ] && grep -qF 'lower it to 2' <<<"$OUT" || bad="$bad (a) trusted 3, observed 2, asked 3: $(show)"
ecase r4b obs=src/A.tsx:2 cand=src/A.tsx:2 trust=src/A.tsx:3; judge r4b 1
[ $RC = 0 ] || bad="$bad (b) trusted 3, observed 2, asked 2: $(show)"
ecase r4c obs=src/A.tsx:3 cand=src/A.tsx:3 trust=src/A.tsx:2; judge r4c 1
[ $RC = 1 ] && grep -qF 'no total may rise' <<<"$OUT" || bad="$bad (c) trusted 2, observed 3, asked 3: $(show)"
ecase r4d obs=src/A.tsx:1 cand=src/A.tsx:1; judge r4d 1
[ $RC = 1 ] && grep -qF 'no total may rise' <<<"$OUT" || bad="$bad (d) no trusted entry, observed 1, asked 1: $(show)"
[ -z "$bad" ] && ok "Q-L4 the ratchet of a violation allowance: a count that fell must fall in the baseline too, and a rule's total over the client may not rise - by an entry added or by a count" || ko Q-L4 "$bad"

bad=""
ecase r5a dir=src/A.tsx:2 candir=src/A.tsx:3 trustdir=src/A.tsx:3; judge r5a 0
[ $RC = 1 ] && grep -qF 'lower it to 2' <<<"$OUT" || bad="$bad (a) trusted 3, observed 2, asked 3: $(show)"
ecase r5b dir=src/A.tsx:2 candir=src/A.tsx:2 trustdir=src/A.tsx:3; judge r5b 0
[ $RC = 0 ] || bad="$bad (b) trusted 3, observed 2, asked 2: $(show)"
ecase r5c dir=src/A.tsx:3 candir=src/A.tsx:3 trustdir=src/A.tsx:2; judge r5c 0
[ $RC = 1 ] && grep -qF 'no total may rise' <<<"$OUT" || bad="$bad (c) trusted 2, observed 3, asked 3: $(show)"
ecase r5d dir=src/A.tsx:1 candir=src/A.tsx:1; judge r5d 0
[ $RC = 1 ] && grep -qF 'no total may rise' <<<"$OUT" || bad="$bad (d) no trusted entry, observed 1, asked 1: $(show)"
# Claude at the gate (2026-11-13): a lane that moves a file carrying a suppression — the enterprise session's 525 moves three out of the
# registration page into extracted hooks. The entry moves with it, the client holds the same one, and the ratchet must not read the new
# path as an entry added.
ecase r5e files=src/A.tsx,src/B.tsx dir=src/B.tsx:1 candir=src/B.tsx:1 trustdir=src/A.tsx:1; judge r5e 0
[ $RC = 0 ] || bad="$bad (e) the same directive moved from A to B, trusted 1 in A, observed and asked 1 in B: $(show)"
[ -z "$bad" ] && ok "Q-L5 the same four for an inventory entry: a directive's total over the client only falls, so an entry moved to another file costs nothing and one added does not" || ko Q-L5 "$bad"

ecase boot dir=src/A.tsx:1 candir=src/A.tsx:1 notrust; judge boot 0 -
[ $RC = 0 ] && grep -qF 'bootstrap: the base tree holds no baseline' <<<"$OUT" && ok "Q-L6 a base tree holding no baseline: the candidate is the first one, said in the summary line, exit 0" || ko Q-L6 "$(show)"

bad=""
ecase f1 fatal=src/A.tsx; judge f1 1
[ $RC = 1 ] && grep -qF 'fatal: src/A.tsx' <<<"$OUT" || bad="$bad fatal: $(show)"
ecase f2 other=src/A.tsx; judge f2 1
[ $RC = 1 ] && grep -qF 'other rule: src/A.tsx' <<<"$OUT" || bad="$bad another rule: $(show)"
ecase f3 noid=src/A.tsx; judge f3 1
[ $RC = 1 ] && grep -qF 'no rule: src/A.tsx' <<<"$OUT" || bad="$bad no ruleId: $(show)"
[ -z "$bad" ] && ok "Q-L6a a fatal diagnostic, a diagnostic of another rule and one with no ruleId: each exit 1, whatever the baseline says" || ko Q-L6a "$bad"

bad=""
for shape in null object badjson nomessages; do
  ecase "s-$shape" files=src/A.tsx "report=$shape"; judge "s-$shape" 0
  [ $RC = 1 ] && grep -q '^UNVERIFIED: ' <<<"$OUT" || bad="$bad $shape: $(show)"
done
ecase s-empty files=src/A.tsx report=empty; judge s-empty 0
[ $RC = 1 ] && grep -qF 'not linted: src/A.tsx' <<<"$OUT" || bad="$bad an empty result array: $(show)"
ecase s-drop files=src/A.tsx,src/B.tsx report=drop; judge s-drop 0
[ $RC = 1 ] && grep -qF 'not linted: src/B.tsx' <<<"$OUT" || bad="$bad a file left out: $(show)"
ecase s-dup files=src/A.tsx,src/B.tsx report=dup; judge s-dup 0
[ $RC = 1 ] && grep -qF 'two results for' <<<"$OUT" || bad="$bad a file twice: $(show)"
ecase s-gone files=src/A.tsx; rm -f "$W/eslint/s-gone/report.json"; judge s-gone 0
[ $RC = 1 ] && grep -qF 'is unreadable' <<<"$OUT" || bad="$bad no report at all: $(show)"
[ -z "$bad" ] && ok "Q-L7 an output that is null, an object, unparsable or holds a message it cannot classify, an empty result array, an eligible file left unlinted, a file reported twice, and no report at all: each exit 1, naming it" || ko Q-L7 "$bad"

bad=""
for shape in badjson dup dupkey zero otherrule nosections; do
  ecase "b-$shape" obs=src/A.tsx:1 cand=src/A.tsx:1 trust=src/A.tsx:1 "baseline=$shape"; judge "b-$shape" 1
  [ $RC = 1 ] && grep -q '^UNVERIFIED: the baseline ' <<<"$OUT" || bad="$bad candidate $shape: $(show)"
done
ecase b-trusted obs=src/A.tsx:1 cand=src/A.tsx:1 trusted=badjson; judge b-trusted 1
[ $RC = 1 ] && grep -q "^UNVERIFIED: the base tree's baseline is unreadable" <<<"$OUT" || bad="$bad the base tree's: $(show)"
[ -z "$bad" ] && ok "Q-L8 a baseline that is unparsable, names a file and rule twice, gives the same key twice, holds a count of 0, allows a rule this step does not run or has no lists, and a base tree's baseline that is unparsable: each exit 1" || ko Q-L8 "$bad"

bad=""
ecase d1 "raw=src/A.tsx:/* eslint-disable */"; judge d1 0
[ $RC = 1 ] && grep -qF 'disables a rule for a block or a file' <<<"$OUT" || bad="$bad a block disable: $(show)"
ecase d2 "raw=src/A.tsx:const z = 1 // eslint-disable-line react-hooks/rules-of-hooks"; judge d2 0
[ $RC = 1 ] && grep -qF 'disables or lowers react-hooks/rules-of-hooks' <<<"$OUT" || bad="$bad a line disable of rules-of-hooks: $(show)"
ecase d3 "raw=src/A.tsx:const z = 1 // eslint-disable-line"; judge d3 0
[ $RC = 1 ] && grep -qF 'disables or lowers react-hooks/rules-of-hooks' <<<"$OUT" || bad="$bad a line disable of every rule: $(show)"
ecase d4 "raw=src/A.tsx:/* eslint react-hooks/rules-of-hooks: off */"; judge d4 0
[ $RC = 1 ] && grep -qF 'disables a rule for a block or a file' <<<"$OUT" || bad="$bad a configuration comment: $(show)"
# Lane 502, fix round 1: eslint trims a comment's text before reading a directive out of it, so a newline between /* and the
# word disables the rule for the whole file just as /* eslint-disable */ does. Run against eslint 10.14.0, the same conditional
# hook gives one rules-of-hooks violation without this comment and none with it, so the scanner must see it too.
ecase d5 "raw=src/A.tsx:/*\neslint-disable\n*/"; judge d5 0
[ $RC = 1 ] && grep -qF 'disables a rule for a block or a file' <<<"$OUT" || bad="$bad a block disable written over three lines: $(show)"
# Lane 502, fix round 2: eslint trims a comment's text with the language's own trim(), which removes a no-break space, so a
# line comment whose directive follows one suppresses the rule exactly as a space does. Run against eslint 10.14.0, the same
# conditional hook gives one rules-of-hooks violation without that comment and none with it.
ecase d6 "raw=src/A.tsx:const z = 1 //\heslint-disable-line react-hooks/rules-of-hooks"; judge d6 0
[ $RC = 1 ] && grep -qF 'disables or lowers react-hooks/rules-of-hooks' <<<"$OUT" || bad="$bad a line disable after a no-break space: $(show)"
# Lane 502, fix round 3: the language's own trim() removes U+FEFF too, which Python's whitespace class does not hold, so a
# line comment whose directive follows one suppresses the rule exactly as a space does. Run against eslint 10.14.0, the same
# conditional hook gives one rules-of-hooks violation without that comment and none with it.
ecase d7 "raw=src/A.tsx:const z = 1 //\feslint-disable-line react-hooks/rules-of-hooks"; judge d7 0
[ $RC = 1 ] && grep -qF 'disables or lowers react-hooks/rules-of-hooks' <<<"$OUT" || bad="$bad a line disable after a zero-width no-break space: $(show)"
ecase d8 "raw=src/A.tsx:const z = 1 // eslint-disable-line\freact-hooks/rules-of-hooks"; judge d8 0
[ $RC = 1 ] && grep -qF 'disables or lowers react-hooks/rules-of-hooks' <<<"$OUT" || bad="$bad a rule named after a zero-width no-break space: $(show)"
# Claude at the gate, after the lane's third round (Sol's standing finding): a directive written beside another on one line was hidden,
# because the scanner's tail ran to the end of the line and the next search began past it. Both are read now.
ecase d9 "raw=src/A.tsx:const z = 1 /* eslint-disable-line react-hooks/exhaustive-deps */ /* eslint-disable */"; judge d9 0
[ $RC = 1 ] && grep -qF 'disables a rule for a block or a file' <<<"$OUT" || bad="$bad a second block directive beside the first: $(show)"
[ -z "$bad" ] && ok "Q-L9 an inline directive that disables a rule for a block or a file (on one line, over three and beside another), one that names rules-of-hooks (after a space, a no-break space and a zero-width no-break space, and one whose rule follows a zero-width no-break space), one that names no rule at all, and a configuration comment: each exit 1, the file and the line named" || ko Q-L9 "$bad"

bad=""
ecase x1 obs=src/A.tsx:1 cand=src/A.tsx:1 trust=src/A.tsx:1; judge x1 2
[ $RC = 1 ] && grep -qF 'UNVERIFIED: eslint exited 2' <<<"$OUT" || bad="$bad exit 2: $(show)"
judge x1 0
[ $RC = 1 ] && grep -qF 'exited 0 and its output holds' <<<"$OUT" || bad="$bad exit 0 with a diagnostic: $(show)"
ecase x2 files=src/A.tsx; judge x2 1
[ $RC = 1 ] && grep -qF 'exited 1 and its output holds no diagnostic' <<<"$OUT" || bad="$bad exit 1 with none: $(show)"
[ -z "$bad" ] && ok "Q-L10 eslint exiting 2, exiting 0 with an error diagnostic, and exiting 1 with none: each exit 1, never read as zero violations" || ko Q-L10 "$bad"

mv "$CLIENT/node_modules/typescript-eslint" "$CLIENT/no-tseslint"; gate "" good; mv "$CLIENT/no-tseslint" "$CLIENT/node_modules/typescript-eslint"
[ $RC = 1 ] && ends 1 && [ "$CALLED" = "build tsc " ] && grep -qx 'skipped: vitest (eslint failed)' <<<"$OUT" \
  && grep -qF 'UNVERIFIED: frontend/project-web/node_modules/typescript-eslint is not installed' "$O/eslint.log" \
  && grep -qxF 'owed: cd frontend/project-web && npm install' "$O/eslint.log" && [ "$(tail -n 1 "$O/eslint.log")" = "exit=1" ] \
  && ok "Q-L11 a client whose lint packages are not installed: UNVERIFIED with the one command that is owed, no eslint call, the later checks skipped, exit=1" || ko Q-L11 "$(show) called: $CALLED; $(tr '\n' '|' < "$O/eslint.log")"

# Lane 502, fix round 3: a client whose eslint package holds no entry file. A linter resolved through a folder above the
# client would lint it all the same — the fake npx below is such a linter — and the step would be green on a run its own
# client never made, so the entry is asked for by name and its absence is UNVERIFIED with the command that is owed.
mv "$CLIENT/node_modules/eslint/bin/eslint.js" "$CLIENT/no-eslint-entry"; gate "" good; mv "$CLIENT/no-eslint-entry" "$CLIENT/node_modules/eslint/bin/eslint.js"
[ $RC = 1 ] && ends 1 && [ "$CALLED" = "build tsc " ] && grep -qx 'skipped: vitest (eslint failed)' <<<"$OUT" \
  && grep -qF 'UNVERIFIED: frontend/project-web/node_modules/eslint/bin/eslint.js is not installed' "$O/eslint.log" \
  && grep -qxF 'owed: cd frontend/project-web && npm install' "$O/eslint.log" && [ "$(tail -n 1 "$O/eslint.log")" = "exit=1" ] \
  && ok "Q-L11a a client whose eslint package holds no entry: UNVERIFIED with the one command that is owed, no linter above the client is run, the later checks skipped, exit=1" || ko Q-L11a "$(show) called: $CALLED; $(tr '\n' '|' < "$O/eslint.log")"

seed; rm -f "$O/../base.tree"; stubbed "" good
[ $RC = 1 ] && ends 1 && [ "$CALLED" = "build tsc " ] && grep -q '^UNVERIFIED: no base tree recorded in ' "$O/eslint.log" \
  && ok "Q-L12 a gate folder with no base tree recorded: UNVERIFIED, no eslint call, exit=1" || ko Q-L12 "$(show) called: $CALLED"
seed; echo 0000000000000000000000000000000000000000 > "$O/../base.tree"; stubbed "" good
[ $RC = 1 ] && ends 1 && grep -q '^UNVERIFIED: the base tree .* is no tree git knows$' "$O/eslint.log" \
  && ok "Q-L12a a base tree git does not know: UNVERIFIED, never read as no baseline, exit=1" || ko Q-L12a "$(show)"

# Lane 502, fix round 3: a base tree that names the baseline whose blob the object store no longer holds. Reading it with
# git cat-file -e fails exactly as it does for a tree that names no baseline at all, so the step asks the tree what it lists
# and a damaged store is UNVERIFIED, never «no baseline, bootstrap» — which would judge the candidate against nothing.
seed
gone=$(git -C "$GATE" hash-object --stdin <<< '{ "violations": [], "directives": [], "note": "this blob is never written" }')
gonetree=$(printf '100644 blob %s\teslint-baseline.json\n' "$gone" | git -C "$GATE" mktree --missing)
gonetree=$(printf '040000 tree %s\tproject-web\n' "$gonetree" | git -C "$GATE" mktree)
printf '040000 tree %s\tfrontend\n' "$gonetree" | git -C "$GATE" mktree > "$O/../base.tree"
stubbed "" good
[ $RC = 1 ] && ends 1 && [ "$CALLED" = "build tsc " ] && grep -q '^UNVERIFIED: the base tree names .*eslint-baseline.json and it could not be read$' "$O/eslint.log" && ! grep -q bootstrap "$O/eslint.log" \
  && ok "Q-L12b a base tree that names the baseline whose blob is gone: UNVERIFIED, never read as the bootstrap, exit=1" || ko Q-L12b "$(show) called: $CALLED; $(tr '\n' '|' < "$O/eslint.log")"

SCENARIO="$W/scenarios/eslint-new"; mkdir -p "$SCENARIO"
python "$W/eslint-case.py" "$SCENARIO/probe" obs=src/Clean.ts:1 > /dev/null
python -c "
import json, os, sys
r = json.load(open(sys.argv[1], encoding='utf-8'))
r[0]['filePath'] = os.path.join(sys.argv[2], 'src', 'Clean.ts')
r.append({'filePath': os.path.join(sys.argv[2], 'src', 'Clean.guard.test.ts'), 'messages': []})  # Lane 795: the scratch client's guard test is linted too
json.dump(r, open(sys.argv[3], 'w', encoding='utf-8'))
" "$SCENARIO/probe/report.json" "$CLIENT" "$SCENARIO/eslint.json"
echo 1 > "$SCENARIO/eslint.rc"; gate "" good; SCENARIO=
[ $RC = 1 ] && ends 1 && [ "$CALLED" = "build tsc eslint " ] && grep -qx 'skipped: vitest (eslint failed)' <<<"$OUT" && grep -qx 'skipped: suite (eslint failed)' <<<"$OUT" \
  && grep -qF 'violation: src/Clean.ts [react-hooks/exhaustive-deps]: 1, the baseline allows none' "$O/eslint.log" \
  && ok "Q-L13 one violation the baseline does not allow: the step is red, the file and the rule named, vitest, vite and the suite skipped, exit=1" || ko Q-L13 "$(show) called: $CALLED"

gate eslint good
[ $RC = 1 ] && ends 1 && [ "$CALLED" = "build tsc eslint " ] && grep -qF 'UNVERIFIED: eslint exited 9' "$O/eslint.log" \
  && ok "Q-L14 eslint exiting 9: UNVERIFIED, the later checks skipped, exit=1" || ko Q-L14 "$(show) called: $CALLED"

# Claude at the gate (2026-11-13): a gate cut before a work item landed carries neither the configuration nor the baseline, and the step
# stopped it before vitest, the client build and the suite, with no evidence produced at all. A check that cannot run is not one that
# failed: it says so and the gate goes on. A tree that holds the configuration and lacks the packages still fails (Q-L10).
seed; rm -f "$CLIENT/eslint-baseline.json"; stubbed "" good
# The step calls no tool when it skips, so eslint is not among the tools called — the gate's other checks still are, in their order.
[ $RC = 0 ] && ends 0 && [ "$CALLED" = "build tsc vitest vite suite " ] && grep -qF 'the gate tree predates the step' "$O/eslint.log" \
  && ok "Q-L15 a gate tree carrying no eslint-baseline.json — one cut before a work item: the step says UNVERIFIED, calls no linter, and the gate goes on through vitest, vite and the suite, exit=0" || ko Q-L15 "$(show) called: $CALLED"

after=$(git -C "$R" status --porcelain | wc -l)
hits=$(grep -nE '(^|[^[:alnum:]_-])git( -C "[^"]*")? (add|commit|stash|checkout|reset|restore|switch|push)([^[:alnum:]_-]|$)' "$P/make_gate.sh" "$P/gate_check.sh" "$P/merge_to_my_local_branch.sh" 2>/dev/null | grep -v ':[0-9]*:#' | wc -l)
[ "$before" = "$after" ] && [ -f "$P/merge_to_my_local_branch.sh" ] && [ "$hits" = 0 ] && ok "Q6 the tree is as it was ($after changed paths), and none of the three stages, commits, resets or pushes anything" || ko Q6 "changed paths $before -> $after; lines with such a git command: $hits; merge_to_my_local_branch.sh $([ -f "$P/merge_to_my_local_branch.sh" ] && echo present || echo missing)"
exit $failed

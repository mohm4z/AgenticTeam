#!/bin/bash
# gate_check.sh <gate folder> — the gate, step 1 (CLAUDE.md «The pipeline», the gate), run by Haiku from Claude's brief once
# every lane of the gate is merged in: the checks on the gate worktree $LANES/<gate folder>, one at a time, in this order —
# conflict markers left in its changed files, the client's packages (Azure 3264: «node_modules not linked: …»), the Release build, the client's types, React's two hook rules over its source,
# its suite — the files test_select.py selects — through the gate's wrapper config
# (<work folder>/<gate folder, lower case>.vitest.config.mts, written by make_gate.sh), its build, and last the server tests — one
# run per test project test_select.py selects (Lane 795, row 2140; CHECK runs the full suite once) — under
# Umm al-Qura by the test project's own default (TestRunCulture), BAYAN_TEST_CULTURE being unset here so no debugging value is
# inherited. The fast checks come first so a failure is told in minutes, and the first that fails stops the script (Mohammad,
# 2026-11-05): each later check is printed as «skipped: <name> (<failed check> failed)» and writes no log — it was not run, and is
# never reported as passed. So a skipped check has no old log to be read for this run's, every log and both suite artifacts
# are removed before the first check.
# Each check's log is <work folder>/<gate folder>/check/<name>.log with «exit=<code>» as its last line; one summary line
# per check, then «ALL DONE» and «exit=0» when no marker is left and every check exited 0, else «exit=1». After the suite, passed or
# failed, suite_times.py turns its suite.trx into suite-slowest.txt beside the logs, what each test class cost, and its 10 largest
# lines and two totals are printed; it measures and judges nothing, so its failure is one line and changes no exit. Nothing here
# installs or pulls (the build restores from the PC's own package cache); the suite's output stays under tests/Bayan.Tests/bin/
# and the client's dist/ is removed. BAYAN_CRASH_DUMP=1 runs the server suite under --blame-crash: a test host that dies
# (item 1125's 0xC0000005) leaves a full dump and the test it was running under <check>/dumps-suite/.
# The client's suite (items 1380 and 1359, Lane 360): its files are listed first (vitest-files.json), it runs with VITEST_WORKERS
# workers and writes vitest.json beside its log; when it exits non-zero with no test failed and every error in its log a worker that
# never started, the files whose worker never started — at most VITEST_RERUN_MAX — run once more (vitest-rerun.log and .json), and
# the check passes only when each of them passed there. A file that ran and failed is never run again.
# The eslint step (row 1732): react-hooks/rules-of-hooks and react-hooks/exhaustive-deps over frontend/bayan-web/src, through
# the client's own installed linter — run by its own entry file, so no linter in a folder above the client can stand in for
# it — and its eslint.config.js, which enables those two rules and no other. What it judges is
# frontend/bayan-web/eslint-baseline.json: red when a file and rule holds more violations than the baseline allows, when the
# baseline names a file and rule with none left, when an inline ESLint directive is not in the baseline's inventory or disables
# a rule for a block or a file or touches rules-of-hooks, and when the candidate baseline asks for more than the one in the
# gate's base tree (<work folder>/<gate folder>/base.tree, read with git show) - so a count only falls and the list only
# shrinks. A base tree that lists no baseline file is the bootstrap, said in the summary line; one that lists it and cannot
# answer with it is UNVERIFIED, never the bootstrap. A client whose packages are not
# installed, a lint that left an eligible file unlinted, an output eslint did not write whole and a baseline that cannot be read
# are each UNVERIFIED and red, with the command that is owed: nothing here installs anything, and a lint that did not complete
# is never read as zero violations. ESLINT_PY is that judgement, in two modes - compare, the step's, and observed, which prints
# the baseline a client's files and a report ask for (how eslint-baseline.json is written, and lowered after a fix).
source "$(dirname "${BASH_SOURCE[0]}")/common.sh"
[ $# -eq 1 ] || { echo "usage: gate_check.sh <gate folder, e.g. GATE66>  (env: PIPELINE_WORK and BAYAN_LANES, both optional)" >&2; exit 2; }
need_work
unset BAYAN_TEST_CULTURE
LANES=$(lanes_dir) || exit 2
G="$LANES/$1"; NAME="${1,,}"; O="$WORK_DIR/$1/check"; BASE_TREE="$WORK_DIR/$1/base.tree"
cd "$G" 2>/dev/null || { echo "no gate $G"; exit 1; }
mkdir -p "$O" || exit 1
# suite-umalqura.log is the second suite's log, which this script wrote until Lane 340: a gate folder made before it may still hold one.
for f in build.log tsc.log eslint.log eslint-report.json eslint-trusted.json vitest-files.log vitest-files.json vitest.log vitest.json vitest-rerun.log vitest-rerun.json vite.log suite.log suite-umalqura.log suite.trx suite-slowest.txt tooling.txt select.txt select.log change-diff.z change-untracked.z change.z change-paths.txt readers.z lane-rules.txt lane-rules.log check-lane-run-rules-gate.log; do
  rm -f "$O/$f" || { echo "cannot remove the old $O/$f"; echo "exit=1"; exit 1; }
done
# Lane 795: a test project beyond Bayan.Tests leaves suite-<X>.log and suite-<X>.trx, which an earlier gate may have left too.
for f in "$O"/suite-*.log "$O"/suite-*.trx; do
  rm -f "$f" || { echo "cannot remove the old $f"; echo "exit=1"; exit 1; }
done
FAILED=
# run <check> <command…>: the command's output to its log, the exit code as the log's last line, and FAILED set when it failed;
# after an earlier failure the «skipped» line instead. It returns 0 when the command ran, whatever it answered, so the check's
# summary follows it with &&.
run() { local name="$1" log="$O/$1.log" rc; shift; [ -z "$FAILED" ] || { echo "skipped: $name ($FAILED failed)"; return 1; }; "$@" > "$log" 2>&1; rc=$?; echo "exit=$rc" >> "$log"; [ $rc = 0 ] || FAILED=$name; return 0; }
# blame <suite>: the crash-dump arguments when BAYAN_CRASH_DUMP=1, nothing otherwise
blame() { [ "${BAYAN_CRASH_DUMP:-}" = 1 ] && echo "--blame-crash --blame-crash-dump-type full --results-directory $(winpath "$O")/dumps-$1"; }
# slowest: suite-slowest.txt from the suite's trx, its largest lines and its totals printed; anything else is one «suite-slowest:» line.
slowest() {
  local said
  [ -f "$O/suite.trx" ] || { echo "suite-slowest: the suite left no suite.trx, nothing measured"; return; }
  said=$(python "$PIPE_DIR/suite_times.py" "$(winpath "$O")/suite.trx" "$(winpath "$O")/suite-slowest.txt" 2>&1) \
    || { echo "suite-slowest: $(tail -n 1 <<<"$said")"; return; }
  head -n -2 "$O/suite-slowest.txt" | head -n 10; tail -n 2 "$O/suite-slowest.txt"
}
# The client's suite on a loaded PC (item 1380): vitest's worker start timeouts are constants, not options, so a worker that cannot
# start in time on a busy PC leaves its file unrun — counted neither passed nor failed, only as an «Unhandled Error» and an exit 1.
# The gate asks for 4 of this PC's 16 logical CPUs, where vite.config.ts's '50%' (8) stays for a developer's own run, and gives the
# files that never started one more run. More than VITEST_RERUN_MAX of them is no longer a few stalled workers, and stays red.
VITEST_WORKERS=4
VITEST_RERUN_MAX=40
CLIENT_CONFIG="$(winpath "$WORK_DIR")/$NAME.vitest.config.mts"
# The two judgements of the rerun, from the file list, the reports and the first log. «first <list> <report> <log> <max>»: the files
# of the list the report holds no assertion of, one per line, exit 0 — or exit 1 and why there is no second run: an artifact it
# cannot read, a test or suite that failed, no such file, more than <max>, or an error in the log that is not a worker start tied
# to one of them. «second <report> <file…>»: exit 0 when the report is readable, nothing in it failed and every file passed a test.
read -r -d '' UNSTARTED_PY <<'PY'
import json, os, re, sys
def norm(p): return p.replace('\\', '/').lower() if os.name == 'nt' else p.replace('\\', '/')
def load(path, what, shape):
    try:
        with open(path, encoding='utf-8') as f: data = json.load(f)
        why = None if shape(data) else 'not the expected shape'
    except (OSError, ValueError) as e: why = type(e).__name__
    if why: sys.exit(f'{what} is unreadable: {path}: {why}')
    return data
def report(path, what):
    return load(path, what, lambda r: isinstance(r, dict) and all(type(r.get(k)) is int for k in ('numFailedTests', 'numFailedTestSuites'))
                and isinstance(r.get('testResults'), list) and all(isinstance(t, dict) and isinstance(t.get('name'), str) and isinstance(t.get('assertionResults'), list) for t in r['testResults']))
def failed(r): return f"{r['numFailedTests']} test(s) and {r['numFailedTestSuites']} suite(s) failed" if r['numFailedTests'] or r['numFailedTestSuites'] else None
if sys.argv[1] == 'first':
    files = [x['file'] for x in load(sys.argv[2], 'the file list', lambda l: isinstance(l, list) and all(isinstance(x, dict) and isinstance(x.get('file'), str) for x in l))]
    first = report(sys.argv[3], 'the first report'); limit = int(sys.argv[5])
    ran = {norm(t['name']) for t in first['testResults'] if t['assertionResults']}
    unstarted = [f for f in files if norm(f) not in ran]; left = {norm(f) for f in unstarted}
    if failed(first): sys.exit(failed(first))
    if not unstarted: sys.exit('no file whose worker never started')
    if len(unstarted) > limit: sys.exit(f'{len(unstarted)} files whose worker never started, more than {limit}')
    try: log = re.sub(r'\x1b\[[0-9;]*m', '', open(sys.argv[4], encoding='utf-8', errors='replace').read().replace('\r', ''))
    except OSError as e: sys.exit(f'the first log is unreadable: {sys.argv[4]}: {type(e).__name__}')
    errors = re.search(r'^\s*Errors\s+(\d+) errors?$', log, re.M)
    named = [m.split(', ') for m in re.findall(r'^Error: \[vitest-pool\]: Failed to start forks worker for test files (.+)\.$', log, re.M)]
    timeouts = len(re.findall(r'^Error: \[vitest-pool\]: Timeout starting forks runner\.$', log, re.M)); tied = {norm(f) for n in named for f in n}
    if not errors or int(errors.group(1)) != len(named) + timeouts or not tied <= left or timeouts > len(left - tied): sys.exit('an error that is not a worker start')
    print('\n'.join(unstarted))
else:
    second = report(sys.argv[2], 'the second report'); held = {norm(t['name']): [a.get('status') for a in t['assertionResults'] if isinstance(a, dict)] for t in second['testResults']}
    def verdict(file, said):
        return f'never started: {file}' if not said else f'failed in the rerun: {file}' if 'failed' in said else None if 'passed' in said else f'no test passed in the rerun: {file}'
    bad = [v for v in (verdict(f, held.get(norm(f))) for f in sys.argv[3:]) if v] + ([failed(second)] if failed(second) else [])
    print('\n'.join(bad)); sys.exit(1 if bad else 0)
PY
# Row 2070 (Lane 793): the developer-tooling tests (the lanes board, the story boards and the Azure Boards client) run at the gate only
# when the gate's change touches a tooling path; CHECK and the lanes run them as before. tooling_scope judges the gate's change, which
# read_change below reads once — the tracked diff against HEAD and the untracked files, each command's exit apart, `/bin/` paths kept — and sets TOOLING=run when a
# path matches or the change cannot be read (never skip on doubt), TOOLING=skip otherwise; it fills SUITE_FILTER and VITEST_EXCLUDES
# for the skip, writes tooling.txt (the decision, its reason, the matched paths) and prints the first line. A path ending in «/» is a folder.
TOOLING_PATHS=(tools/ backend/Host/Bayan.Api/Controllers/DevLanesController.cs backend/Host/Bayan.Api/Controllers/DevBoardsController.cs
  backend/Bayan.Logic/DevLanes/ backend/Bayan.Logic/DevBoards/ backend/Bayan.Logic/Errors/Errors.DevBoards.cs
  backend/Modules/Integrations/Bayan.Integrations/AzureBoards/ frontend/bayan-web/src/pages/devlanes/ frontend/bayan-web/src/pages/devboards/
  frontend/bayan-web/src/shared/api/devLanes.ts frontend/bayan-web/src/shared/api/devBoards.ts frontend/bayan-web/src/shared/api/devBoards.test.ts
  frontend/bayan-web/src/shared/api/types/devLanes.ts frontend/bayan-web/src/shared/api/types/devBoards.ts
  tests/Bayan.Tests/DevLanes/ tests/Bayan.Tests/DevBoards/ tests/Bayan.Tests/AzureBoards/)
SUITE_FILTER=(); VITEST_EXCLUDES=(); TOOLING=run
# Lane 795 (row 2140, argue B4): the gate's change is read once, by read_change, into files under $O — the tracked diff and the untracked
# files, NUL-separated, each command's exit checked — and tooling_scope and test_scope both judge that one snapshot. CHANGE_OK=1 when it
# was read whole; else CHANGE_WHY names what failed, and both decisions run more, never less (never skip on doubt).
CHANGE_READ=0; CHANGE_OK=0; CHANGE_WHY=
# the characters a path may not hold, in variables: this bash reads a $'...' pattern wrongly inside a command substitution
UNSAFE_NL=$'\n'; UNSAFE_TAB=$'\t'; UNSAFE_CR=$'\r'
read_change() {
  local rc_tracked rc_untracked records paths rc_paths st p last
  [ "$CHANGE_READ" = 0 ] || return 0
  CHANGE_READ=1
  worktree_changes_z "$G" > "$O/change-diff.z" 2>/dev/null; rc_tracked=$?
  git -c core.quotePath=false -C "$G" ls-files --others --exclude-standard -z -- > "$O/change-untracked.z" 2>/dev/null; rc_untracked=$?
  if [ $rc_tracked != 0 ]; then CHANGE_WHY="git diff exited $rc_tracked"; return 0; fi
  if [ $rc_untracked != 0 ]; then CHANGE_WHY="git ls-files exited $rc_untracked"; return 0; fi
  # an untracked path is written «?», NUL, path, NUL — the diff's own form, so one list holds the whole change
  { cat "$O/change-diff.z" && while IFS= read -r -d '' p; do printf '?\0%s\0' "$p"; done < "$O/change-untracked.z"; } > "$O/change.z" 2>/dev/null \
    || { CHANGE_WHY="the change list could not be written"; return 0; }
  for p in change-diff.z change-untracked.z; do
    [ ! -s "$O/$p" ] || [ "$(tail -c 1 "$O/$p" | od -An -c | tr -d ' ')" = '\0' ] || { CHANGE_WHY="$p ends inside a record"; return 0; }
  done
  records=$(tr -cd '\0' < "$O/change.z" | wc -c)
  [ $((records % 2)) = 0 ] || { CHANGE_WHY="the change list holds a status with no path"; return 0; }
  # The paths are read with every command of the pipeline checked (pipefail): a read or sort that fails is doubt, never an empty
  # change (Lane 793, fix round 1); a path holding a newline or a tab cannot be written to the lists safely, so it is doubt too.
  paths=$(set -o pipefail; while IFS= read -r -d '' st && IFS= read -r -d '' p; do
      case "$p" in *"$UNSAFE_NL"*|*"$UNSAFE_TAB"*|*"$UNSAFE_CR"*) echo "a path holds a newline, a tab or a carriage return: $(printf %q "$p")" >&2; exit 3;; esac
      printf '%s\n' "$p"
    done < "$O/change.z" | sort -u); rc_paths=$?
  [ $rc_paths = 0 ] || { CHANGE_WHY="the changed paths could not be listed"; return 0; }
  printf '%s\n' "$paths" > "$O/change-paths.txt" 2>/dev/null || { CHANGE_WHY="the changed paths could not be written"; return 0; }
  CHANGE_OK=1
}
tooling_scope() {
  local path entry matched=() line
  TOOLING=run; SUITE_FILTER=(); VITEST_EXCLUDES=()
  read_change
  if [ "$CHANGE_OK" != 1 ]; then
    line="tooling: run — the gate's change could not be read"; echo "$line" > "$O/tooling.txt"; echo "$line"; return
  fi
  while IFS= read -r path; do
    [ -n "$path" ] || continue
    for entry in "${TOOLING_PATHS[@]}"; do
      if [ "$path" = "$entry" ] || { [ "${entry: -1}" = / ] && [ "${path#"$entry"}" != "$path" ]; }; then matched+=("$path"); break; fi
    done
  done < "$O/change-paths.txt"
  if [ ${#matched[@]} -gt 0 ]; then line="tooling: run — a tooling path is in the gate's change"
  else
    TOOLING=skip; line="tooling: skip — no tooling path in the gate's change"
    SUITE_FILTER=(--filter "FullyQualifiedName!~Bayan.Tests.DevLanes.&FullyQualifiedName!~Bayan.Tests.DevBoards.&FullyQualifiedName!~Bayan.Tests.AzureBoards.")
    VITEST_EXCLUDES=(--exclude "src/pages/devlanes/**" --exclude "src/pages/devboards/**" --exclude "src/shared/api/devBoards.test.ts")
  fi
  { echo "$line"; [ ${#matched[@]} -eq 0 ] || printf '%s\n' "${matched[@]}"; } > "$O/tooling.txt"; echo "$line"
}
# Azure 2223 (Lane 863): a gate that changes CLAUDE.md or the lane worker's file runs lane-run-rules (the check that holds both
# files to each other). Like tooling_scope it reads the one change list and never skips on doubt: an unread change (CHANGE_OK not 1),
# or a list that cannot be searched (grep's status 2 or more: missing, a folder, unreadable), is a run. LANE_RULES=run|skip.
lane_rules_scope() {
  local line why rc
  LANE_RULES=run; read_change
  if [ "$CHANGE_OK" != 1 ]; then why="the gate's change could not be read"
  else
    grep -qxF -e CLAUDE.md -e .claude/agents/bayan-lane-worker.md "$O/change-paths.txt" 2>/dev/null; rc=$?
    case $rc in
      0) why="a rules file is in the gate's change";;
      1) LANE_RULES=skip;;
      *) why="the gate's change list could not be searched";;
    esac
  fi
  if [ "$LANE_RULES" = run ]; then line="lane-rules: run — $why"; else line="lane-rules: skip — the change names neither file"; fi
  echo "$line" > "$O/lane-rules.txt"; echo "$line"
}
# Row 2140 (Lane 795): which tests the gate runs. test_scope runs test_select.py (its header holds the rules) on the one snapshot of the
# change and fills SUITE_PROJECTS (the test projects, tests/Bayan.Tests first) and VITEST_FILTERS (the client's folders, guards and readers;
# none for the whole client). The test projects Bayan.slnx lists are read first, on their own: a project it does not list, or an
# inventory that cannot run, is FAILED=select and no suite runs (CHECK's `dotnet test Bayan.slnx` would miss it). After that, a failure to
# read the change, to list the readers or to run the selector — and a «selection-doubt» line in select.txt — runs every project and the
# whole client with no tooling exclusion at all, «select: all — <reason>; tooling exclusions off»; a mapped broad selection (a shared
# path, an unowned one) keeps tooling_scope's own decision, which is no doubt. select.txt ends with the arguments of the runs.
SUITE_PROJECTS=(tests/Bayan.Tests); VITEST_FILTERS=(); INVENTORY=()
select_all() { # <reason>: the full-run decision, replacing any partial select.txt
  SUITE_FILTER=(); VITEST_EXCLUDES=(); VITEST_FILTERS=(); SUITE_PROJECTS=("${INVENTORY[@]}")
  { echo "server: all — $1"; echo "selection-doubt: server — $1"; printf 'server-project: %s\n' "${INVENTORY[@]}"
    echo "client: whole — $1"; echo "selection-doubt: client — $1"; echo "suite-projects: ${INVENTORY[*]}"; echo "suite-filter: none"; echo "vitest-excludes: none"; } > "$O/select.txt"
  [ "$TOOLING" != skip ] || echo "tooling exclusions off — the selection is in doubt" >> "$O/tooling.txt"
  echo "select: all — $1; tooling exclusions off"
}
test_scope() {
  local inv rc why line selector doubt_server=0 doubt_client=0 mode
  SUITE_PROJECTS=(tests/Bayan.Tests); VITEST_FILTERS=(); INVENTORY=()
  [ -z "$FAILED" ] || return 0
  selector="$(winpath "$PIPE_DIR")/test_select.py"
  inv=$(python -I "$selector" --check-inventory "$(winpath "$G")" 2>&1); rc=$?
  inv=${inv//$'\r'/}
  mapfile -t INVENTORY < <(grep '^tests/' <<<"$inv")
  if [ $rc != 0 ] || [ ${#INVENTORY[@]} = 0 ]; then
    why=$(grep -E '^(unregistered|error):' <<<"$inv" | tr '\n' ' '); [ -n "$why" ] || why=$(tail -n 1 <<<"$inv")
    echo "$inv" > "$O/select.log"; echo "exit=$rc" >> "$O/select.log"
    echo "select: failed — the test projects do not match Bayan.slnx (inventory exit $rc): $why"; FAILED=select; return 0
  fi
  SUITE_PROJECTS=("${INVENTORY[@]}")
  [ "$CHANGE_OK" = 1 ] || { select_all "the gate's change could not be read ($CHANGE_WHY)"; return 0; }
  client_readers "$G/frontend/bayan-web" "$O/readers.z" || { select_all "the client's reader list could not be made"; return 0; }
  rm -f "$O/select.txt"
  python -I "$selector" "$(winpath "$G")" "$(winpath "$O")/change.z" "$(winpath "$O")/readers.z" "$(winpath "$O")" > "$O/select.log" 2>&1; rc=$?
  echo "exit=$rc" >> "$O/select.log"
  [ $rc = 0 ] && [ -s "$O/select.txt" ] || { select_all "test_select.py exited $rc"; return 0; }
  if grep -q '^unregistered: ' "$O/select.txt"; then
    echo "select: failed — $(grep '^unregistered: ' "$O/select.txt" | tr '\n' ' ')is not in Bayan.slnx"; FAILED=select; return 0
  fi
  mapfile -t SUITE_PROJECTS < <(sed -n 's/^server-project: //p' "$O/select.txt" | tr -d '\r')
  [ "${SUITE_PROJECTS[0]}" = tests/Bayan.Tests ] || { select_all "test_select.py listed no tests/Bayan.Tests first"; return 0; }
  # «server: all» runs the inventory's list: the selector's own discovery is a second read, and on doubt it may have lost a folder
  ! grep -q '^server: all ' "$O/select.txt" || SUITE_PROJECTS=("${INVENTORY[@]}")
  grep -q '^selection-doubt: server' "$O/select.txt" && doubt_server=1
  grep -q '^selection-doubt: client' "$O/select.txt" && doubt_client=1
  mode=$(sed -n 's/^client: \([a-z]*\) .*/\1/p' "$O/select.txt" | head -n 1)
  mapfile -t VITEST_FILTERS < <(sed -n 's/^client-filter: //p' "$O/select.txt" | tr -d '\r')
  if [ "$mode" = whole ]; then VITEST_FILTERS=()
  elif [ "$mode" != folders ] && [ "$mode" != guards ] || [ ${#VITEST_FILTERS[@]} = 0 ]; then select_all "test_select.py gave the client no usable selection"; return 0
  fi
  # a doubt clears the tooling exclusion on its side only: the server's runs every project unfiltered, the client's the whole list
  [ $doubt_server = 0 ] || SUITE_FILTER=()
  [ $doubt_client = 0 ] || VITEST_EXCLUDES=()
  grep -E '^(server|client|selection-doubt):' "$O/select.txt" | tr -d '\r' | sed 's/^/select: /'
  { echo "suite-projects: ${SUITE_PROJECTS[*]}"; echo "suite-filter: ${SUITE_FILTER[*]:-none}"; echo "vitest-excludes: ${VITEST_EXCLUDES[*]:-none}"; } >> "$O/select.txt"
}
# rerun_unstarted: after a first run that exited non-zero, its files whose worker never started run once more, only when the first
# judgement allows it; FAILED is cleared only when that run exited 0 and the second judgement passed. Every other ending is said.
rerun_unstarted() {
  local said rc files
  [ "$LIST_RC" = 0 ] || { echo "vitest rerun: none (the file list is unreadable: $(winpath "$O")/vitest-files.json: vitest list exited $LIST_RC)"; return; }
  said=$(PYTHONUTF8=1 python -c "$UNSTARTED_PY" first "$(winpath "$O")/vitest-files.json" "$(winpath "$O")/vitest.json" "$(winpath "$O")/vitest.log" "$VITEST_RERUN_MAX" 2>&1)
  rc=$?; said=${said//$'\r'/}
  [ $rc = 0 ] || { echo "vitest rerun: none ($(tail -n 1 <<<"$said"))"; return; }
  mapfile -t files <<<"$said"
  npx vitest run --config "$CLIENT_CONFIG" --maxWorkers=$VITEST_WORKERS "${VITEST_EXCLUDES[@]}" --reporter=default --reporter=json --outputFile="$(winpath "$O")/vitest-rerun.json" "${files[@]}" > "$O/vitest-rerun.log" 2>&1
  rc=$?; echo "exit=$rc" >> "$O/vitest-rerun.log"
  echo "vitest rerun: ${#files[@]} file(s) whose worker never started, exit=$rc"; printf '%s\n' "${files[@]}"
  said=$(PYTHONUTF8=1 python -c "$UNSTARTED_PY" second "$(winpath "$O")/vitest-rerun.json" "${files[@]}" 2>&1) && [ $rc = 0 ] && { FAILED=; return; }
  said=${said//$'\r'/}; [ -n "$said" ] || said="the rerun exited $rc"
  sed 's/^/vitest: /' <<<"$said"
}
# Row 1732: the eslint step's judgement. compare <client> <report> <candidate baseline> <base tree's baseline, or -> <eslint's
# exit code>: exit 0 only when every eligible file was linted, every diagnostic is one of the two rules and not fatal, the
# candidate baseline equals the violation counts and the directive inventory exactly, and it asks for nothing more than the base
# tree's. observed <client> <report> prints the two lists those files and that report ask for. Each finding is one line naming
# its file; a line opening UNVERIFIED: is an input it could not judge, never a clean result.
read -r -d '' ESLINT_PY <<'PY'
import json, os, re, sys
RULES = ('react-hooks/rules-of-hooks', 'react-hooks/exhaustive-deps')
GUARDED = 'react-hooks/rules-of-hooks'
SKIPPED = ('node_modules', 'dist', 'obj', 'public')
GENERATED = re.compile(r'\.generated\.')
# eslint trims a comment's text before reading the directive out of it, with the language's own trim(), so any whitespace may
# stand between the opener and the word: in a line comment every one but a line terminator — a no-break space among them, so
# //<U+00A0>eslint-disable-line react-hooks/rules-of-hooks suppresses the rule — and in a block comment a newline too, where
# /*\neslint-disable\n*/ disables it for the whole file (both measured against eslint 10.14.0). The scanner reads each of them
# as the comment's own line does. The language's own whitespace holds U+FEFF, the zero-width no-break space, where Python's
# does not, so it is written into each class here and into the splitting of the rules a directive names: measured against
# eslint 10.14.0, //<U+FEFF>eslint-disable-line react-hooks/rules-of-hooks and // eslint-disable-line<U+FEFF>react-hooks/
# rules-of-hooks each suppress the rule exactly as a space does - the same conditional hook gives one rules-of-hooks
# diagnostic with no comment and none with either of them.
GAP = r'(?:[^\S\r\n\u2028\u2029]|\uFEFF)'
BLANK = r'(?:\s|\uFEFF)'
# The tail stops at the first */ (Claude at the gate, after the lane's third round): with ([^\n]*) it ran to the end of the line, so
# finditer resumed past a second directive written beside the first - /* eslint-disable-line a */ /* eslint-disable */ inventoried the
# first and hid the second. A line comment whose text holds */ therefore ends there too, and one that merely quotes /* eslint-disable */
# is read as that directive: both fail closed, which is the side this guard errs on.
DIRECTIVE = re.compile(r'(?://' + GAP + r'*|/\*' + BLANK + r'*)(eslint-disable-next-line|eslint-disable-line|eslint-disable|eslint-enable|eslint)(?![\w-])((?:[^\n*]|\*(?!/))*)')
NAMES = re.compile(r'[\s,\uFEFF]+')
def stop(why):
    print(f'UNVERIFIED: {why}'); sys.exit(1)
def kk(p): return p.lower() if os.name == 'nt' else p
def shown(f): return REAL.get(f, f)
def eligible(client):
    src = os.path.join(client, 'src')
    if not os.path.isdir(src): stop(f'{client} holds no src folder')
    out = []
    for root, dirs, names in os.walk(src):
        dirs[:] = [d for d in dirs if d not in SKIPPED]
        for n in names:
            if n.endswith('.ts') or n.endswith('.tsx'):
                rel = os.path.relpath(os.path.join(root, n), client).replace('\\', '/')
                if not GENERATED.search(rel): out.append(rel)
    return sorted(out)
# json keeps the last of two identical keys, so a baseline that gives «violations» twice would be read as what the file does
# not say; a duplicate key is invalid (row 1732), so every object this step reads refuses one.
class TwiceGiven(ValueError): pass
def once(pairs):
    out = {}
    for k, v in pairs:
        if k in out: raise TwiceGiven(k)
        out[k] = v
    return out
def read_json(path, what):
    try:
        with open(path, encoding='utf-8-sig') as f: return json.load(f, object_pairs_hook=once)
    except (OSError, ValueError) as e: stop(f'{what} is unreadable: {path}: {type(e).__name__}')
def results(path, client):
    data = read_json(path, "eslint's output")
    if not isinstance(data, list): stop(f"eslint's output is not an array of results: {path}")
    root = kk(os.path.abspath(client).replace('\\', '/'))
    held = {}
    for x in data:
        if not isinstance(x, dict) or not isinstance(x.get('filePath'), str) or not x['filePath'] or not isinstance(x.get('messages'), list):
            stop(f"eslint's output holds something that is not a result with a filePath and messages: {path}")
        p = kk(os.path.abspath(x['filePath']).replace('\\', '/'))
        if not p.startswith(root + '/'): stop(f"eslint's output names a file outside the client: {x['filePath']}")
        rel = p[len(root) + 1:]
        if rel in held: stop(f"eslint's output holds two results for {shown(rel)}")
        for m in x['messages']:
            if not isinstance(m, dict) or type(m.get('severity')) is not int or not (m.get('ruleId') is None or isinstance(m['ruleId'], str)) or m.get('fatal') not in (None, True, False):
                stop(f"eslint's output holds a message that cannot be classified, in {shown(rel)}")
        held[rel] = x['messages']
    return held
def coverage(held, files):
    want = {kk(f) for f in files}; got = set(held)
    missing = sorted(want - got); extra = sorted(got - want)
    if not missing and not extra: return
    for f in missing[:10]: print(f'not linted: {shown(f)}')
    for f in extra[:10]: print(f'not an eligible file: {f}')
    stop(f'eslint left {len(missing)} eligible file(s) unlinted and reported {len(extra)} file(s) that are not eligible')
def classify(held):
    counts, bad = {}, []
    for rel, messages in sorted(held.items()):
        for m in messages:
            rule, where = m.get('ruleId'), f'{shown(rel)}:{m.get("line", "?")}'
            said = str(m.get('message', ''))[:160]
            if m.get('fatal'): bad.append(f'fatal: {where}: {said}')
            elif rule is None: bad.append(f'no rule: {where}: {said}')
            elif rule not in RULES: bad.append(f'other rule: {where}: {rule}')
            else: counts[(rel, rule)] = counts.get((rel, rule), 0) + 1
    return counts, bad
def scan(client, files):
    found, bad = {}, []
    for rel in files:
        try:
            with open(os.path.join(client, rel), encoding='utf-8-sig') as f: text = f.read()
        except (OSError, ValueError) as e: stop(f'{rel} could not be read: {type(e).__name__}')
        for m in DIRECTIVE.finditer(text):
            word = m.group(1); rest = m.group(2).split('*/')[0].split('--')[0]
            named = [n for n in NAMES.split(rest) if n]
            said = ' '.join([word] + named); line = text.count('\n', 0, m.start()) + 1
            if word in ('eslint', 'eslint-disable', 'eslint-enable'):
                bad.append(f'directive: {rel}:{line}: {said} disables a rule for a block or a file')
            elif not named or GUARDED in named:
                bad.append(f'directive: {rel}:{line}: {said} disables or lowers {GUARDED}')
            else: found[(kk(rel), said)] = found.get((kk(rel), said), 0) + 1
    return found, bad
def baseline(path, what):
    data = read_json(path, what)
    if not isinstance(data, dict): stop(f'{what} is not an object: {path}')
    out = {}
    for section, field in (('violations', 'rule'), ('directives', 'directive')):
        rows = data.get(section); out[section] = {}
        if not isinstance(rows, list): stop(f'{what} has no {section} array: {path}')
        for row in rows:
            if not isinstance(row, dict) or not isinstance(row.get('file'), str) or not isinstance(row.get(field), str) or type(row.get('count')) is not int or row['count'] < 1:
                stop(f'{what} holds an entry that is not file, {field} and a count of 1 or more: {path}')
            f = row['file'].replace('\\', '/')
            if not f.startswith('src/') or '..' in f.split('/'): stop(f'{what} names {row["file"]}, which is no client path under src/')
            if section == 'violations' and row[field] not in RULES: stop(f'{what} allows {row[field]}, which this step does not run')
            k = (kk(f), row[field])
            if k in out[section]: stop(f'{what} names {row["file"]} and {row[field]} twice: {path}')
            out[section][k] = row['count']
    return out
def differ(observed, allowed, what):
    said = []
    for k in sorted(set(observed) | set(allowed)):
        o, a = observed.get(k, 0), allowed.get(k, 0)
        if o == a: continue
        if a == 0: said.append(f'{what}: {shown(k[0])} [{k[1]}]: {o}, the baseline allows none')
        elif o == 0: said.append(f'{what}: {shown(k[0])} [{k[1]}]: none left, the baseline still names {a} - remove the stale entry')
        elif o > a: said.append(f'{what}: {shown(k[0])} [{k[1]}]: {o}, the baseline allows {a}')
        else: said.append(f'{what}: {shown(k[0])} [{k[1]}]: {o}, the baseline names {a} - lower it to {o}')
    return said
def totals(counts):
    """What a rule, or a directive's text, comes to over the whole client — the baseline's rows name where, the total says how many."""
    out = {}
    for (f, r), n in counts.items(): out[r] = out.get(r, 0) + n
    return out
def ratchet(candidate, trusted, what):
    """
    Claude at the gate (2026-11-13), after a lane moved a file carrying a suppression: the ratchet reads the totals, not the rows. A
    file renamed, split or moved carries its entry to another path, which an entry-by-entry ratchet refused as «an entry added» while
    nothing of substance changed; so what may not rise is a rule's count, and a directive's, over the whole client. The rows still say
    exactly where each one is, and `differ` still holds them to what the client really has, so a moved entry must move in the baseline
    in the same change - it is only no longer read as a new one.
    """
    ct, tt = totals(candidate), totals(trusted)
    return [f"{what}: [{k}]: the baseline asks for {c} over the client, the base tree's allows {tt.get(k, 0)} - no total may rise"
            for k, c in sorted(ct.items()) if c > tt.get(k, 0)]
def rows(counts, field):
    return [{'file': shown(f), field: r, 'count': n} for (f, r), n in sorted(counts.items())]
mode = sys.argv[1]; client = sys.argv[2]
files = eligible(client)
REAL = {kk(f): f for f in files}
held = results(sys.argv[3], client)
coverage(held, files)
counts, bad = classify(held)
found, bad_directives = scan(client, files)
bad += bad_directives
if mode == 'observed':
    print(json.dumps({'violations': rows(counts, 'rule'), 'directives': rows(found, 'directive')}, ensure_ascii=False, indent=2))
    for line in bad: print(line, file=sys.stderr)
    sys.exit(1 if bad else 0)
if mode != 'compare': stop(f'unknown mode {mode}')
rc = sys.argv[6]
if rc not in ('0', '1'): stop(f'eslint exited {rc}')
if rc == '0' and counts: stop(f'eslint exited 0 and its output holds {sum(counts.values())} error diagnostic(s)')
if rc == '1' and not counts and not bad: stop('eslint exited 1 and its output holds no diagnostic')
candidate = baseline(sys.argv[4], 'the baseline')
boot = sys.argv[5] == '-'
trusted = None if boot else baseline(sys.argv[5], "the base tree's baseline")
bad += differ(counts, candidate['violations'], 'violation')
bad += differ(found, candidate['directives'], 'directive count')
if not boot:
    bad += ratchet(candidate['violations'], trusted['violations'], 'violation allowance')
    bad += ratchet(candidate['directives'], trusted['directives'], 'inventory entry')
for line in bad: print(line)
new = sum(max(0, n - candidate['violations'].get(k, 0)) for k, n in counts.items())
byrule = {r: sum(n for (f, rr), n in counts.items() if rr == r) for r in RULES}
print('summary: ' + '; '.join([
    ', '.join(f'{r.split("/")[1]} {byrule[r]}' for r in RULES) + f' in {len({f for f, r in counts})} file(s)',
    f'the baseline allows {sum(candidate["violations"].values())} in {len(candidate["violations"])} entries',
    f'new {new}', f'{sum(found.values())} directive(s) in {len({f for f, d in found})} file(s) inventoried',
    'bootstrap: the base tree holds no baseline' if boot else 'ratcheted against the base tree',
    'a violation replaced by another of the same rule in the same file is not seen (row 1732)']))
sys.exit(1 if bad else 0)
PY
# eslint_check: the step, run from frontend/bayan-web. The gate installs nothing, so a client whose linter or whose two config
# packages are missing is UNVERIFIED and red with the one command that is owed. eslint exits 0 with no finding and 1 with
# findings; any other code, an output it did not write and a baseline that cannot be read are the program's UNVERIFIED.
eslint_check() {
  local report="$O/eslint-report.json" trusted="$O/eslint-trusted.json" entry=node_modules/eslint/bin/eslint.js base path listed rc p
  # Claude at the gate (2026-11-13), after the step stopped a gate cut before row 1732 landed: a gate tree that carries no configuration
  # and no baseline is one the step does not apply to, not one that failed it. Such a gate says so and goes on, so that a lint step never
  # makes an older gate unmergeable; a tree that DOES carry them and lacks the packages still fails, because that install is owed and a
  # step silently skipped would never be run. Reported as CLAUDE.md «When rules conflict…» requires.
  # The baseline is what says the tree knows the step: it and the configuration landed in the one change, so a tree without it is a tree
  # cut before the rule. The configuration is not asked about here - a tree holding the baseline and no configuration is broken, not old,
  # and eslint's own failure must be read as the failure it is.
  if [ ! -f eslint-baseline.json ]; then
    echo "UNVERIFIED — eslint — the gate tree predates the step (no eslint-baseline.json) — the lanes' own tsc and vitest runs"
    return 0
  fi
  for p in eslint eslint-plugin-react-hooks typescript-eslint; do
    [ -d "node_modules/$p" ] || { echo "UNVERIFIED: frontend/bayan-web/node_modules/$p is not installed"; echo "owed: cd frontend/bayan-web && npm install"; return 1; }
  done
  # the client's own linter, asked for by its entry file: npx resolves a bin through the folders above the client too, so a
  # client whose own install is broken would be linted by another linter, and the step would be green on a lint its client
  # never made. The step installs nothing and falls back to nothing (row 1732).
  [ -f "$entry" ] || { echo "UNVERIFIED: frontend/bayan-web/$entry is not installed"; echo "owed: cd frontend/bayan-web && npm install"; return 1; }
  base=$(cat "$BASE_TREE" 2>/dev/null)
  [ -n "$base" ] || { echo "UNVERIFIED: no base tree recorded in $BASE_TREE"; return 1; }
  [ "$(git cat-file -t "$base" 2>/dev/null)" = tree ] || { echo "UNVERIFIED: the base tree $base is no tree git knows"; return 1; }
  path="$base:frontend/bayan-web/eslint-baseline.json"
  # what the tree lists, not what its object store can still answer with: a baseline whose blob is gone would read as a tree
  # that holds none, and the candidate would be judged against nothing.
  listed=$(git ls-tree --full-tree --name-only "$base" -- frontend/bayan-web/eslint-baseline.json 2>/dev/null) \
    || { echo "UNVERIFIED: the base tree $base could not be listed"; return 1; }
  if [ -n "$listed" ]; then
    git show "$path" > "$trusted" 2>/dev/null || { echo "UNVERIFIED: the base tree names $path and it could not be read"; return 1; }
  else
    trusted=-
  fi
  # src, not a pair of globs: the flat configuration's own files patterns pick the files under it, and a glob matching nothing
  # is eslint's own exit 2 («No files matching the pattern»), which would be red for no reason.
  node "$entry" src --format json --output-file "$(winpath "$report")"; rc=$?
  PYTHONUTF8=1 python -c "$ESLINT_PY" compare "$(winpath "$PWD")" "$(winpath "$report")" "$(winpath "$PWD")/eslint-baseline.json" \
    "$([ "$trusted" = - ] && echo - || winpath "$trusted")" "$rc"
}
M=0
while IFS= read -r f; do
  [ -f "$f" ] && grep -qE '^(<<<<<<< ours|>>>>>>> theirs)' "$f" && { echo "  markers: $f"; M=$((M+1)); }
done < <(git status --porcelain --untracked-files=all | cut -c4- | grep -v '^"')
echo "markers: $M (changed paths $(git status --porcelain --untracked-files=all | wc -l))"; [ $M = 0 ] || FAILED=markers
# Azure 3264: the client's packages before the build — a gate cut without its junction built for minutes, then failed tsc and ran no test
if [ -z "$FAILED" ] && [ -d "$G/frontend/bayan-web" ] && ! packages_linked "$G"; then echo "node_modules not linked: $G/frontend/bayan-web/node_modules has no vitest — link it to the primary checkout's (tools/pipeline/README.md «The client's packages in a lane»)"; FAILED=packages; fi
run build dotnet build backend/Host/Bayan.Api -c Release --nologo \
  && echo "build: $(grep -E '^\s*[0-9]+ (Warning|Error)\(s\)' "$O/build.log" | tr -s ' ' | tr '\n' ' ') $(tail -n 1 "$O/build.log")"
[ -n "$FAILED" ] || cd frontend/bayan-web 2>/dev/null || { echo "no client in $G"; FAILED=client; }
run tsc npx tsc --noEmit -p tsconfig.json \
  && echo "tsc: $(grep -c 'error TS' "$O/tsc.log") errors, $(tail -n 1 "$O/tsc.log")"
run eslint eslint_check \
  && echo "eslint: $(grep -m1 -E '^(summary|UNVERIFIED): ' "$O/eslint.log") $(tail -n 1 "$O/eslint.log")"
LIST_RC="not run"
tooling_scope
test_scope
lane_rules_scope
if [ "$LANE_RULES" = run ]; then
  export PIPELINE_WORK="$WORK_DIR"   # run_checks.sh keeps its scratch folders and its lock under it
  run lane-rules bash "$G/tools/pipeline/checks/run_checks.sh" "$G" "$O" gate lane-run-rules && echo "lane-rules: $(tail -n 1 "$O/lane-rules.log")"
fi
[ -n "$FAILED" ] || { npx vitest list --filesOnly "${VITEST_FILTERS[@]}" "${VITEST_EXCLUDES[@]}" --json="$(winpath "$O")/vitest-files.json" --config "$CLIENT_CONFIG" > "$O/vitest-files.log" 2>&1
  LIST_RC=$?; echo "exit=$LIST_RC" >> "$O/vitest-files.log"; }
run vitest npx vitest run --config "$CLIENT_CONFIG" --maxWorkers=$VITEST_WORKERS "${VITEST_FILTERS[@]}" "${VITEST_EXCLUDES[@]}" --reporter=default --reporter=json --outputFile="$(winpath "$O")/vitest.json" \
  && echo "vitest: $(grep -E '^\s*(Test Files|Tests) ' "$O/vitest.log" | tr -s ' ' | tr '\n' ' ') $(tail -n 1 "$O/vitest.log")" \
  && { [ "$FAILED" != vitest ] || rerun_unstarted; }
run vite npm run build \
  && { echo "vite: $(tail -n 1 "$O/vite.log")"; rm -rf dist; }
cd "$G" || { echo "no gate $G"; FAILED=${FAILED:-gate}; }
# Row 2140: one run per selected test project, in select.txt's order — tests/Bayan.Tests as «suite» (suite.log, suite.trx, suite-slowest.txt),
# every other as «suite-<X>», X its folder's last name (Azure 3237: tests/Modules/<Module>/<X>), with its own log, trx and summary line; the first that fails stops the rest.
for project in "${SUITE_PROJECTS[@]}"; do
  label=suite; [ "$project" = tests/Bayan.Tests ] || label="suite-${project##*/}"
  # shellcheck disable=SC2046 # blame's arguments are split as arguments are, none or several
  run "$label" dotnet test "$project" --nologo "${SUITE_FILTER[@]}" --logger "trx;LogFileName=$(winpath "$O")/$label.trx" $(blame "$label") \
    && { echo "$label: $(grep -E '^(Passed!|Failed!)' "$O/$label.log") $(tail -n 1 "$O/$label.log")"; [ "$label" != suite ] || slowest; }
done
echo "ALL DONE"
[ -z "$FAILED" ]; BAD=$?
echo "exit=$BAD"; exit $BAD

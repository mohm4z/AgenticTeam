#!/bin/bash
# run_checks.sh <tree> <log folder> <label> [check name…] — the kit's own checks: runs them against <tree>'s tools/pipeline,
# skills and documents, one at a time (every one when none is named), each log saved as <log folder>/check-<name>-<label>.log
# with «exit=<code>» as its last line; prints each check's PASS and FAIL counts and its exit code, and exits 1 when any failed.
# The label says which run it is (before, after, gate66 …). PIPELINE_WORK is required: the checks keep their scratch folders
# under $PIPELINE_WORK/checks-work/, and a run holds $PIPELINE_WORK/checks-work.lock for its whole time (a second run waits, up to
# 30 minutes, then exits 9; CHECKS_LOCK_HELD names the holder to its own children).
# No check reaches the internet, needs a real key or starts a listener: the key variable is the literal «dummy», the
# provider's address is a local port that refuses (env.check.sh), opencode and a direct call are stubs (stub-opencode.sh, stub-direct.sh),
# Bayan.Boards is a stand-in (stub-boards.sh, through BAYAN_BOARDS, for every check that sets none of its own — TSK-35 part 2), and
# direct_call.py's main() runs with a mocked transport (mock_transport.py); lane-run.js runs with stubbed agents
# (lane_run_harness.mjs); kit-flow runs the cut, the two merges and merge3.sh for real, in a scratch repository of its own under
# $PIPELINE_WORK/checks-work/ (kit-flow.check.sh) — a few minutes, most of it four waits of up to 20 s for a lock it frees itself.
# Forty-nine checks (Azure 3254 adds merge-moved: merge_trees across a move and a deletion the destination edited, in a scratch repository of its own; Azure 2597 adds team-branches: the team's branches, the task pull request and a lane's number, on a bare origin and the stand-in boards; Lane 958 adds lane-run-relay: what a job relays fits under the hook's cut; Lane 795 adds test-select: test_select.py on trees of its own; Lane 752 adds baseline-proof: baseline_proof.sh run for real in a scratch lane with a stub npx; Lane 792 adds lane-vitest: lane_vitest.sh run for real in a scratch lane with a stub npx): the fifteen of Lane 206, Lane 224's kit-flow, lane-run-handed and text-224, Lane 225's lane-state,
# work-dir, retention and argue (retention deletes scratch worktrees and a scratch junction of its own; argue runs argue.sh with
# the two stubs and a stand-in for Codex), binary-merge, session-guard, Lane 231's make-lane-flow-rows (make_lane_flow.py's
# ROWS.md, in a scratch repository with a stand-in for Bayan.Boards show), Lane 233's direct-call-413 (a provider's refusal for size,
# over the mocked transport, and its seat record through seats.sh's ask_direct with a stand-in direct_call.py), and
# Lane 235's main-record (merge_to_my_local_branch.sh's marker and its MAIN.jsonl line, run for real in a scratch repository of its own), and
# Lane 237's ipush-snapshot (the ipush-to-main-branches helper's PRS.json for the lanes board, over a stubbed transport and clock, and the skill's
# two lines that call it, with a failing and a hanging stand-in for the helper), and Lane 245's branch-cut (the next branch's
# marker, branch_cut.sh run for real in a scratch repository of its own), and Lane 278's hunt-sol (hunt-sol.sh with a stand-in for Codex
# and for git, in scratch repositories of its own), and Lane 340's suite-times (suite_times.py on trx fixtures of its own), and Lane 344's token-probe (token_probe.py with its remote, credential, requests and clock replaced, and boards_tool over the stand-in), and Lane 362's main-sync (main_sync.sh's check, wait and run for real in a scratch repository of its own with a bare origin.git, the branch, a gate and lanes brought up to its main — about four minutes), and Lane 600's spec-check (spec_check.py on the two committed fixtures, on the unfilled template, and on one change of a fixture per failure code) and lane-run-briefs (what lane-run.js tells its coder and its verifier, and the spec check at its check-status, through lane_run_harness.mjs with a mutant copy of the template for each case's fail-first proof), and Lane 700's lane-run-coder (the model of lane-run.js's code and fix agents, its filled CODER, and the result's `coder`, through lane_run_harness.mjs with a counting copy of the template, Azure 1984), and Lane 701's lane-run-tools (the tools left out of every lane agent, Azure 1998), and Lane 702's verify-sol (verify-sol.sh and verify_answer.py with a stand-in for Codex and for timeout, in scratch repositories of its own) and lane-run-verify (lane-run.js's verify stage with args.verify — the Sol job, the Sonnet last resort, the Sonnet verifier beside it, the Haiku verifier of the trial — and verify-verdict.schema.json, through lane_run_harness.mjs, Azure 2001, 2064), and Lane 746's verify-compare (verify_compare.py on lane folders written for it, and docs/token-usage/lane_cost.py on synthetic usage, Azure 2064), and Lane 747's rules-moved (every sentence the CLAUDE.md cut moved is in its details file, in its section, and the cut equals its baseline with the listed moves applied, Azure 2054, and Lane 810's second cut (row 2138: five sections moved whole into docs/rules/read-before-the-pipeline.md, fixtures/rules-moved-2138.txt with its baseline file)), and Lane 795's test-select (test_select.py, which tests the gate runs, on scratch trees of its own). FREE_SEATS=on is exported for every check — the free models' checks were written
# for them asked; each case of the postponed default (argue G9, hunt-sol, lane-run-seats J13–J17, make-lane-flow-rows) unsets or names it.
[ $# -ge 3 ] || { echo "usage: run_checks.sh <tree> <log folder> <label> [check name…]" >&2; exit 2; }
: "${PIPELINE_WORK:?PIPELINE_WORK is not set: the checks keep their scratch folders under it}"
R="$(cd "$1" && pwd)" || exit 2; mkdir -p "$2" && LOGS="$(cd "$2" && pwd)" || exit 2; LABEL="$3"; shift 3
C="$(cd "$(dirname "$0")" && pwd)"; P="$R/tools/pipeline"
# Azure 2100: two runs under one PIPELINE_WORK would share the checks' scratch folders and fail each other, so a run takes the
# work folder's lock and the second waits (CHECKS_LOCK_TRIES × CHECKS_LOCK_PAUSE seconds, 30 minutes by default; then exit 9, no
# check run). CHECKS_LOCK_HELD carries the owner text of the run that took the lock, exported for its children: a nested run
# skips the lock only when the lock's owner file holds exactly that text, and it never releases the parent's lock.
CHECKS_LOCK="$PIPELINE_WORK/checks-work.lock"; CHECKS_OWNER="run_checks $LABEL pid $$"
if [ -z "$CHECKS_LOCK_HELD" ] || [ "$(cat "$CHECKS_LOCK.owner" 2>/dev/null)" != "$CHECKS_LOCK_HELD" ]; then
  source "$P/common.sh"
  mkdir -p "$PIPELINE_WORK" || exit 2   # take_lock's mkdir makes no parent: a work folder not made yet would read as a lock held
  take_lock "$CHECKS_LOCK" "$CHECKS_OWNER" "${CHECKS_LOCK_TRIES:-90}" "${CHECKS_LOCK_PAUSE:-20}" >&2     || { echo "kit checks of another run hold the work folder: $(cat "$CHECKS_LOCK.owner" 2>/dev/null)" >&2; exit 9; }
  export CHECKS_LOCK_HELD="$CHECKS_OWNER"
fi
export BAYAN_BOARDS="${BAYAN_BOARDS:-bash $C/stub-boards.sh}"
export FREE_SEATS=on
names=("$@"); [ ${#names[@]} -gt 0 ] || names=(direct-call direct-call-413 rate-refusal seats seat-exits run-wait lock boundary-miro lane-run-seats lane-run-relay lane-run-failed l199-lane-run l199-cut-apply gate-kit kit-text text-206 kit-flow lane-run-handed text-224 lane-state work-dir retention argue binary-merge session-guard make-lane-flow-rows main-record ipush-snapshot branch-cut hunt-sol suite-times verify-compare token-probe main-sync delivery-steps spec-check rules-moved lane-run-briefs lane-run-coder lane-run-tools verify-sol lane-vitest test-select baseline-proof lane-run-verify lane-run-rules materialize team-branches merge-moved)
bad=0
for n in "${names[@]}"; do
  log="$LOGS/check-$n-$LABEL.log"
  {
    echo "kit check $n ($LABEL) — tree $R at $(git -C "$R" log -1 --format=%h), changed paths $(git -C "$R" status --porcelain | wc -l), $(date -u +%FT%TZ)"
    case "$n" in
      direct-call|seats|seat-exits|run-wait|lock|gate-kit|kit-text|kit-flow|text-224|l199-cut-apply|work-dir|argue|binary-merge|main-record|branch-cut|hunt-sol|main-sync|delivery-steps|lane-vitest|baseline-proof|materialize|team-branches|merge-moved) bash "$C/$n.check.sh" "$R";;
      text-206) bash "$C/text-206.check.sh" "$R";;
      boundary-miro) python -I "$C/boundary-miro.check.py" "$P/boundary_check.py";;
      rate-refusal) python -I "$C/rate-refusal.check.py" "$P/direct_call.py";;
      direct-call-413) python -I "$C/direct-call-413.check.py" "$P";;
      lane-state|retention|session-guard|make-lane-flow-rows|suite-times|token-probe|spec-check|verify-compare|rules-moved) python -I "$C/$n.check.py" "$P";;
      test-select) python -I "$C/test-select.check.py" "$P/test_select.py";;
      verify-sol) bash "$C/verify-sol.check.sh" "$P";;
      ipush-snapshot) python -I "$C/ipush-snapshot.check.py" "$R";;
      lane-run-seats|lane-run-relay|lane-run-failed|l199-lane-run|lane-run-handed|lane-run-briefs|lane-run-coder|lane-run-tools|lane-run-verify|lane-run-rules) node "$C/$n.check.mjs" "$P/lane-run.js";;
      *) echo "unknown check $n"; false;;
    esac
    echo "exit=$?"
  } > "$log" 2>&1
  [ "$(tail -n 1 "$log")" = "exit=0" ] || bad=1
  echo "$n ($LABEL): $(grep -c '^PASS' "$log") PASS, $(grep -c '^FAIL' "$log") FAIL, $(tail -n 1 "$log")"
done
exit $bad

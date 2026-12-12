#!/bin/bash
# verify-sol.sh <lane folder, e.g. L702> <the lane's worktree> <round> [small] — stage «verify» of every lane's run (a work item,
# the lead 2026-11-27: «Codex دائمًا»): Codex Sol 6.2 checks the coder's report against the files on disk in place of the Sonnet
# verifier. lane-run.js runs it each verify round when `verify` is absent or 'sol', except the rounds after a refusal in the same run;
# never in 'sonnet' or 'haiku-trial' mode. Run by Haiku from lane-run.js (its printed log is logs/verify-sol-r<round>.log, never
# logs/verify-r<round>.md, which this script writes), or by hand for the preflight (/pipeline-manual).
# The report is logs/code-r0.md for round 0; for round k ≥ 1, logs/code-r0.md and logs/fix-r<k>.md. verify/sol-prompt-r<k>.txt — an
# opening, then SPEC.md, PROMPT_VERIFY.md (the lane folder's own, else the pipeline-manual skill's — the one file the Sonnet verifier reads too)
# and the report(s), each under a «===== <name> =====» line — goes to Codex on stdin (ask_codex, seats.sh) with a workspace-write
# sandbox, so it can run one test class to check a claim, and 900 seconds at most; its answer is verify/sol-answer-r<k>.md and its
# output verify/sol-r<k>.log. The opening forbids the credential files and every git command that changes the index, a branch or a
# file, and says a test's outputs stay under bin/ or obj/ and anything else it made is deleted before it answers.
# The worktree is the proof: snapshot_tree (common.sh) before and after Codex. When the two differ the script prints «the verifier
# changed the worktree:» and each changed path once, in lexical order (tree_changes, common.sh, between the two snapshot trees — a
# change that was there before Codex and did not move is not one; like every listing of the kit's, it names no path under a bin/
# folder), writes no log, and ends sol=changed(<n> paths), exit 3: the run stops at verify for Claude. Otherwise an
# answer is checked by verify_answer.py against verify-verdict.schema.json: a verdict writes
# logs/verify-r<k>.json and logs/verify-r<k>.md (lane_state.py's input; «small» adds «standing») and prints its «VERDICT …» line; an
# answer that is no verdict is sol=silent(not a verdict: <verify_answer.py's line>) — never opening «refused: », which is an account
# refusal's (below) — and stays in verify/ for Claude, read by nothing.
# Every file of an earlier invocation of the same round — logs/verify-r<k>.md and .json, verify/'s prompt, answer and output of the
# round, and the seat's own file — is removed first, so a refused, silent or changed invocation leaves no verdict behind.
# The last line is always one SEAT line (seats.sh's seat_line): «SEAT verify answered=<k> asked=<m> :: sol=<state>(<detail>)» —
# answered, silent (Codex's exit, no answer, or the answer refused — or, when its log ends with an account refusal, «refused: <that
# line>» in place of the exit: seats.sh's answer_state, and the run then asks the Sonnet verifier), not-asked (codex.exe not found), or
# changed. A stop prints its
# message, then that line with sol=not-asked(error: <reason>) (seat_stop): exit 2 for usage and no work folder; exit 1 for no SPEC.md,
# the worktree is not a folder, no report, no PROMPT_VERIFY.md, a snapshot that could not be taken, a prompt that could not be made,
# and a file of an earlier invocation that could not be removed.
source "$(dirname "${BASH_SOURCE[0]}")/common.sh"
source "$PIPE_DIR/seats.sh"
LIMIT=900
USAGE="usage: verify-sol.sh <lane folder under the work folder, e.g. L702> <the lane's worktree> <round: 0, 1, …> [small]"
{ [ $# -eq 3 ] || { [ $# -eq 4 ] && [ "$4" = small ]; }; } && [[ "$3" =~ ^(0|[1-9][0-9]*)$ ]] || { echo "$USAGE" >&2; seat_stop 2 verify usage sol; }
K="$3"; SMALL="${4:-}"
WORK_DIR=$(work_dir) && WORK_DIR=$(cd "$WORK_DIR" && pwd) || seat_stop 2 verify "no work folder" sol   # absolute: the script works in verify/
L="$WORK_DIR/$1"; V="$L/verify"; case "$2" in /*|?:*) WT="$2";; *) WT="$PWD/$2";; esac

# not_prepared <what failed>: nothing half-made is left, and Codex is not asked
PROMPT=""; not_prepared() { echo "cannot prepare verify input: $1"; [ -z "$PROMPT" ] || rm -f "$PROMPT"; seat_stop 1 verify "cannot prepare verify input" sol; }
# a file of an earlier invocation that cannot be removed stops the run here: a changed run must leave no tree-r<k> behind
for earlier in "$L/logs/verify-r$K.md" "$L/logs/verify-r$K.json" "$V/sol-prompt-r$K.txt" "$V/sol-answer-r$K.md" "$V/sol-r$K.log" "$V/sol.seat" "$V/sol.log" "$V/sol.err" "$V/tree-r$K" "$V/changed-r$K.diff" "$V/excluded-r$K.txt" "$V/previous-blocking-r$K.json"; do
  rm -f "$earlier" 2>/dev/null || not_prepared "${earlier#"$L"/}"
done

[ -f "$L/SPEC.md" ] || { echo "no SPEC.md in $L"; seat_stop 1 verify "no SPEC.md" sol; }
[ -d "$WT" ] || { echo "no worktree $WT"; seat_stop 1 verify "the worktree is not a folder" sol; }
REPORTS=("$L/logs/code-r0.md"); [ "$K" = 0 ] || REPORTS+=("$L/logs/fix-r$K.md")
for report in "${REPORTS[@]}"; do [ -f "$report" ] || { echo "no report $report"; seat_stop 1 verify "no report logs/${report##*/}" sol; }; done
INSTRUCTIONS="$L/PROMPT_VERIFY.md"; [ -f "$INSTRUCTIONS" ] || INSTRUCTIONS="$SKILL_DIR/PROMPT_VERIFY.md"
[ -f "$INSTRUCTIONS" ] || { echo "no PROMPT_VERIFY.md in $L or the pipeline-manual skill"; seat_stop 1 verify "no PROMPT_VERIFY.md" sol; }
mkdir -p "$V" && cd "$V" || seat_stop 1 verify "no verify folder" sol
PROMPT="./sol-prompt-r$K.txt"; ANSWER="./sol-answer-r$K.md"
BEFORE=$(snapshot_tree "$WT" "$V/idx-$$") && [ -n "$BEFORE" ] || not_prepared "the snapshot of $WT"

# K2: from round 1, when the round before left its tree and its verdict, Codex is given that round's blocking items and the
# lines the fix changed — the changed paths between the two trees, a credential file listed in excluded-r<k>.txt instead of diffed (as
# hunt-sol.sh does) — and checks only those; otherwise the whole report as before.
# a work item (R11): the previous blocking items are the ones the fixer was given — when STATE.jsonl holds a refute line of that round written
# after its last hunt line (an accepted refute; a hunt by the last resort has none) and logs/refute-r<k-1>.json judges the verifier's items
# (source «verify»), only the blocking items whose 1-based position is the index of such an item with refuted false; otherwise every one.
DELTA=no; SCOPE_LINE="SCOPE full (round 0)"
if [ "$K" != 0 ]; then
  PREV=$((K - 1)); PREV_TREE=$(tr -d '[:space:]' < "$V/tree-r$PREV" 2>/dev/null)
  if [ -z "$PREV_TREE" ] || [ "$(git -C "$WT" cat-file -t "$PREV_TREE" 2>/dev/null)" != tree ]; then SCOPE_LINE="SCOPE full (no tree of round $PREV)"
  else
    REFUTE_ARG=()
    refuted_after_hunt=$(python -I -c '
import json, sys
k, hunt, refute = int(sys.argv[2]), -1, -1
try:
    rows = open(sys.argv[1], encoding="utf-8").read().split("\n")
except OSError:
    rows = []
for n, raw in enumerate(rows):
    try:
        line = json.loads(raw)
    except ValueError:
        continue
    if isinstance(line, dict) and type(line.get("round")) is int and line["round"] == k:
        if line.get("stage") == "hunt": hunt = n
        if line.get("stage") == "refute": refute = n
print("yes" if hunt >= 0 and refute > hunt else "no")   # fix r1: a refute line with no hunt line of its round is no accepted refute
' "$L/STATE.jsonl" "$PREV" 2>/dev/null)
    [ "$refuted_after_hunt" = yes ] && REFUTE_ARG=("$L/logs/refute-r$PREV.json")
    # exit 1: the previous file is no verdict (a full scope); exit 2: a verdict whose blocking items could not be written (not prepared)
    blocking_count=$(python -I -c '
import json, sys
def not_json(constant):
    raise ValueError(f"{constant} is not JSON")
def not_whole(number):
    # a number with a fraction or an exponent comes back from float() rounded, or as Infinity (1e400), so the item written
    # below would not be the item the verifier wrote (verify of round 4): the verdict is no verdict and the scope is full
    raise ValueError(f"{number} would not be written back whole")
try:
    verdict = json.load(open(sys.argv[1], encoding="utf-8"), parse_constant=not_json, parse_float=not_whole)
except Exception:
    sys.exit(1)
items = verdict.get("discrepancies") if isinstance(verdict, dict) else None
if verdict.get("verdict") not in ("matches", "matches-with-minor-gaps", "does-not-match") or not isinstance(items, list):
    sys.exit(1)
if not all(isinstance(i, dict) and i.get("severity") in ("blocking", "minor", "note") for i in items):
    sys.exit(1)
blocking = [i for i in items if i["severity"] == "blocking"]
# a work item: an accepted refute that judged the items of the verifier keeps only those it left standing, by their 1-based position
def standing_positions(path):
    try:
        refute = json.load(open(path, encoding="utf-8"))
    except Exception:
        return None
    judged = [i for i in refute.get("items") if isinstance(i, dict) and i.get("source") == "verify"] if isinstance(refute, dict) and isinstance(refute.get("items"), list) else []
    if not judged:
        return None
    whole = lambda n: n if type(n) is int else int(n) if type(n) is float and n.is_integer() else None
    return {whole(i.get("index")) for i in judged if isinstance(i.get("verdict"), dict) and i["verdict"].get("refuted") is False} - {None}
kept = standing_positions(sys.argv[3]) if len(sys.argv) > 3 else None
if kept is not None:
    blocking = [i for n, i in enumerate(items, 1) if i["severity"] == "blocking" and n in kept]
try:
    with open(sys.argv[2], "w", encoding="utf-8") as out:
        json.dump(blocking, out, ensure_ascii=False, indent=2)
        out.write("\n")
except (OSError, UnicodeError):
    sys.exit(2)
print(len(blocking))
' "$L/logs/verify-r$PREV.json" "./previous-blocking-r$K.json" "${REFUTE_ARG[@]}" 2>/dev/null)
    case $? in
      0) DELTA=yes ;;
      1) SCOPE_LINE="SCOPE full (no verdict of round $PREV)" ;;
      *) not_prepared "verify/previous-blocking-r$K.json" ;;
    esac
  fi
  if [ "$DELTA" = yes ]; then
    : > "./changed-r$K.diff" && : > "./excluded-r$K.txt" || not_prepared "verify/changed-r$K.diff or verify/excluded-r$K.txt"
    tree_changes_z "$WT" "$PREV_TREE" "$BEFORE" > "./changed-r$K.z" || not_prepared "the list of changed paths"
    kept=0
    while IFS= read -r -d '' status; do
      IFS= read -r -d '' path || break
      if credential "$path"; then printf '%s\n' "$path" >> "./excluded-r$K.txt" || not_prepared "verify/excluded-r$K.txt"; continue; fi
      git --literal-pathspecs -c core.quotePath=false -C "$WT" diff --no-ext-diff --no-color --no-renames "--diff-filter=${status:0:1}" "$PREV_TREE" "$BEFORE" -- "$path" >> "./changed-r$K.diff" || not_prepared "the diff of $path"
      kept=$((kept + 1))
    done < "./changed-r$K.z"
    rm -f "./changed-r$K.z"
    SCOPE_LINE="SCOPE delta previous-blocking=$blocking_count paths=$kept not-shown=$(grep -c . "./excluded-r$K.txt")"
  fi
fi
names=""; for report in "${REPORTS[@]}"; do names="$names${names:+ and }${report##*/}"; done
OPENING="You verify the report of the coder of a lane of Project, round $K. Your working folder is the lane's git worktree, $(winpath "$WT"); the lane's logs are in $(winpath "$L/logs"). Below this opening come SPEC.md, PROMPT_VERIFY.md and the report ($names), each under its own «===== <name> =====» line: do exactly what PROMPT_VERIFY.md says. Your final message is one JSON object of the shape PROMPT_VERIFY.md gives, and nothing else. Never open, read or print any \`appsettings*.json\`, any \`*.lic\`, \`tools/postman/postman.settings.json\` or any file holding a credential. Never run git add, git commit, git stash, git checkout, git reset, git restore, git switch or git clean, nor any other git command that changes the index, a branch or a file. Edit no file. You may run a test to check a claim, one test class at a time (dotnet test <project> --filter <the class>), never a whole suite; its outputs only under bin/ or obj/, and anything else you made deleted before you answer: a file left changed, added or deleted in the worktree outside bin/ and obj/ refuses your whole answer. Respond in English."
[ "$DELTA" = yes ] && OPENING="$OPENING This is a later round: after the reports come the previous round's blocking items and the lines this round's fix changed; check them as PROMPT_VERIFY.md says for a later round."
compose() {
  printf '%s\n\n===== SPEC.md =====\n' "$OPENING" && cat "$L/SPEC.md" && printf '\n\n===== PROMPT_VERIFY.md =====\n' && cat "$INSTRUCTIONS" || return 1
  for report in "${REPORTS[@]}"; do printf '\n\n===== %s =====\n' "${report##*/}" && cat "$report" || return 1; done
  [ "$DELTA" = yes ] || return 0
  printf '\n\n===== previous blocking items (verify-r%s.json) =====\n' "$PREV" && cat "./previous-blocking-r$K.json" || return 1
  printf '\n===== the fix'"'"'s changed lines (round %s → round %s) =====\n' "$PREV" "$K" || return 1
  if [ -s "./changed-r$K.diff" ]; then cat "./changed-r$K.diff"; else echo "no line changed"; fi
}
compose > "$PROMPT" || not_prepared "verify/sol-prompt-r$K.txt"

echo "$SCOPE_LINE"
echo "round $K: Codex Sol 6.2 verifies ${names} in $WT — write access, $LIMIT s at most"
ask_codex sol "$ANSWER" "$WT" "$PROMPT" workspace-write "$LIMIT"
[ ! -f ./sol.log ] || mv -f ./sol.log "./sol-r$K.log"
read -r state seconds detail < ./sol.seat

# changed <detail>: the worktree is not what it was before Codex — no verdict, the run stops for Claude
changed() { rm -f "$ANSWER"; echo "changed $seconds $1" > ./sol.seat; seat_line verify sol; exit 3; }
AFTER=$(snapshot_tree "$WT" "$V/idx-$$")
[ -n "$AFTER" ] || { echo "the verifier changed the worktree: its snapshot after the run could not be taken"; changed "the snapshot after could not be taken"; }
if [ "$BEFORE" != "$AFTER" ]; then
  paths=$(tree_changes "$WT" "$BEFORE" "$AFTER" | cut -f 2- | LC_ALL=C sort -u)
  echo "the verifier changed the worktree:"; printf '%s\n' "$paths"
  changed "$(grep -c . <<<"$paths") paths"
fi
# a run that stops with sol=changed leaves no tree: the next round's delta starts from a tree no verifier touched
printf '%s\n' "$BEFORE" > "./tree-r$K" || not_prepared "verify/tree-r$K"

if [ "$state" = answered ]; then
  said=$(python -I "$PIPE_DIR/verify_answer.py" "$ANSWER" "$PIPE_DIR/verify-verdict.schema.json" "$L/logs/verify-r$K" ${SMALL:+small} 2>&1); rc=$?
  said=$(printf '%s\n' "$said" | tr -d '\r' | grep . | tail -n 1)
  if [ $rc = 0 ]; then echo "$said"; else echo "the answer is not a verdict: $said"; echo "silent $seconds not a verdict: ${said:-verify_answer.py exit $rc}" > ./sol.seat; fi
fi
seat_line verify sol

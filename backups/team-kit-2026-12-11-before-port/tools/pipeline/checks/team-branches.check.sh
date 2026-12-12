#!/bin/bash
# The kit's check of the team's branches: bash team-branches.check.sh <tree>
# The kit of <tree> (tools/pipeline, the pull-request helper and the pull-request template) is committed into a scratch repository
# under $PIPELINE_WORK/checks-work/team-branches/, pushed to a bare origin.git, and cloned — a developer's fresh clone is on main —
# so every script runs in place, as it does on a developer's PC. The stand-in Boards (stub-boards.sh) answers `task`, `show`
# and `column`; the pull-request helper of the scratch kit has a fake `call` appended, answering from a file, so nothing reaches
# Azure DevOps and nothing leaves the PC: origin is a folder. T1–T2 sprint branches from a CR branch and from a sprint, T2b (last) the
# next sprint's name made during the push left as it was; T3–T10 a task branch made, pushed empty and refused, T4t and T17t the task's
# pushes sending no tag under push.followTags; T10c–T10e the lead's run asking `task <id> --take` and printing its took line or its refusal
# (after a warning too), a developer's asking `task <id>` alone; T11 two branches for one id reported, T11b the exact name made during the push left as it was;
# T12 a task branch brought up to its sprint, T12b one with no sprint refused; T13–T14c the template, the dry run and the helper's
# names; T15–T19 the pull request refused, made, retried and reused, T19e refused once the sprint moved past its CHECK, T19f0–T19f the commit CHECK passed is the
# one pushed, T19g the sprint's tip the fetch reported is the one compared, T19h a stalled fetch cut at its limit; T20–T22b a lane's and a gate's number; T23–T24b and T26–T26b a linked task
# checkout's sync and gate; T25 a task's sync in a shared sprint folder, its journal and its gate alone; T27–T27c the hold lowered by the
# branch that raised it alone, T27d read and lowered under the admission lock, T27e a hold not removed is no sync done. A case whose setup fails is
# reported and the next ones still run, so a run against the code before a change names every case it fails.
# One line per case, PASS or FAIL; exit 1 when any fails.
: "${PIPELINE_WORK:?PIPELINE_WORK is not set: the checks keep their scratch folders under it}"
R="$(cd "$1" && pwd)"; mkdir -p "$PIPELINE_WORK/checks-work" && W="$(cd "$PIPELINE_WORK/checks-work" && pwd)/team-branches"
rm -rf "$W"; mkdir -p "$W/lanes" "$W/work"
O="$W/origin.git"; S="$W/seed"; LANES="$W/lanes"; WORK="$W/work"; STUB="$R/tools/pipeline/checks/stub-boards.sh"; CALLS="$W/calls.txt"
TEMPLATE="${PR_TEMPLATE_FILE:-$R/docs/pull_request_template.md}"
export GIT_AUTHOR_NAME=kit-check GIT_AUTHOR_EMAIL=kit-check GIT_COMMITTER_NAME=kit-check GIT_COMMITTER_EMAIL=kit-check
failed=0
ok() { echo "PASS $1"; }; ko() { echo "FAIL $1 — $2"; failed=1; }
ENVS=(KIT_LANES="$LANES" PIPELINE_WORK="$WORK" KIT_BOARDS="bash $STUB" BOARDS_CALLS="$CALLS" FAKE_AZURE_STATE="$W/fake-azure.json")
XENV=()
# run <checkout> <script> <argument>…: OUT and RC of the checkout's own kit script, XENV added to the environment
run() { local d="$1" s="$2"; shift 2; OUT=$(cd "$d" && env "${ENVS[@]}" "${XENV[@]}" bash "$d/tools/pipeline/$s" "$@" 2>&1); RC=$?; OUT=${OUT//$'\r'/}; }
show() { echo "exit $RC «$(tr '\n' '|' <<<"$OUT" | sed "s|$W|<w>|g" | cut -c1-400)»"; }
last_is_exit() { [ "$(tail -n 1 <<<"$OUT")" = "exit=$RC" ]; }
refs() { git -C "$O" for-each-ref | tr '\n' ';'; }
clone() { rm -rf "$1"; git clone -q -c core.autocrlf=false "$O" "$1"; }
calls() { local n; n=$(grep -c "$1" "$CALLS" 2>/dev/null); echo "${n:-0}"; }

# ---- the scratch origin: main holds the kit; the pull-request helper has a fake call (a state file) appended before its entry point
mkdir -p "$S/tools/pipeline" "$S/.claude/skills/ipush-to-main-branches" "$S/docs"
git init -q -b main "$S" && git -C "$S" config core.autocrlf false || { echo "FAIL setup — git init"; exit 1; }
cp "$R"/tools/pipeline/*.sh "$R"/tools/pipeline/*.py "$S/tools/pipeline/"
[ -f "$TEMPLATE" ] && cp "$TEMPLATE" "$S/docs/pull_request_template.md"
python -I - "$R/.claude/skills/ipush-to-main-branches/ipush-pr.py" "$S/.claude/skills/ipush-to-main-branches/ipush-pr.py" <<'PYEOF'
import sys
source, target = sys.argv[1:3]
text = open(source, encoding="utf-8").read().replace("\r\n", "\n")
fake = '''
def call(method, path, body=None, timeout=60):
    """The check's stand-in for Azure DevOps: the pull requests live in the file $FAKE_AZURE_STATE."""
    state_file = os.environ["FAKE_AZURE_STATE"]
    state = json.load(open(state_file)) if os.path.exists(state_file) else {"prs": [], "log": []}
    state["log"].append(method + " " + path.split("?")[0])
    r = {"org": "org", "project": "project", "repo": "repo"}
    answer = (200, {"value": []}, r)
    if method == "GET" and path.startswith("pullrequests?"):
        source = re.search(r"sourceRefName=refs/heads/([^&]+)", path).group(1)
        target = re.search(r"targetRefName=refs/heads/([^&]+)", path).group(1)
        answer = (200, {"value": [{"pullRequestId": p["id"]} for p in state["prs"] if p["source"] == source and p["target"] == target]}, r)
    elif method == "GET" and "/workitems" in path:
        pid = int(re.search(r"pullRequests/([0-9]+)/workitems", path).group(1))
        answer = (200, {"value": [{"id": i} for p in state["prs"] if p["id"] == pid for i in p["items"]]}, r)
    elif method == "POST" and path == "pullrequests":
        pid = 55 + len(state["prs"])
        state["prs"].append({"id": pid, "source": body["sourceRefName"][len("refs/heads/"):], "target": body["targetRefName"][len("refs/heads/"):], "items": [w["id"] for w in body["workItemRefs"]]})
        answer = (201, {"pullRequestId": pid}, r)
    json.dump(state, open(state_file, "w"))
    return answer


'''
entry = 'if __name__ == "__main__":'
assert text.count(entry) == 1
open(target, "w", encoding="utf-8", newline="\n").write(text.replace(entry, fake.lstrip("\n") + entry))
PYEOF
git -C "$S" add -A && git -C "$S" commit -q -m "the kit" && git -C "$S" branch CRs/the change request \
  && git init -q --bare -b main "$O" && git -C "$S" remote add origin "$O" && git -C "$S" push -q origin main CRs/the change request || { echo "FAIL setup — the scratch origin"; exit 1; }

# ---- T1, T2: sprint/01 from a CR branch, sprint/02 from sprint/01
M1="$W/m1"; clone "$M1" && git -C "$M1" switch -q CRs/the change request
run "$M1" next_branch.sh 1
[ $RC = 0 ] && [[ "$OUT" == *"verify ok "* ]] && [ -n "$(git -C "$M1" ls-remote origin refs/heads/sprint/01)" ] && last_is_exit && [ "$(git -C "$M1" branch --show-current)" = sprint/01 ] \
  && ok "T1 sprint/01 from a CR branch: verify ok, sprint/01 on origin" || ko T1 "$(show)"
run "$M1" next_branch.sh 1; [ $RC = 2 ] && [[ "$OUT" == *"is not sprint/01 + 1"* ]] && ok "T1b sprint/01 asked again from sprint/01: refused" || ko T1b "$(show)"
run "$M1" next_branch.sh 2
[ $RC = 0 ] && [ -n "$(git -C "$M1" ls-remote origin refs/heads/sprint/02)" ] && last_is_exit && ok "T2 sprint/02 from sprint/01: on origin" || ko T2 "$(show)"

# ---- T3: the template
if [ -f "$TEMPLATE" ]; then
  headings=$(grep '^## ' "$TEMPLATE" | tr -d '\r' | sed 's/^## //' | tr '\n' ' '); first=$(head -n 1 "$TEMPLATE" | tr -d '\r')
  [ "$headings" = "RESULT SCOPE REUSE CLEANUP TESTS MODELS UNVERIFIED RISKS " ] && [ "$first" = 'AB#<id>' ] && ok "T3 template headings: RESULT SCOPE REUSE CLEANUP TESTS MODELS UNVERIFIED RISKS in order, AB#<id> on line 1" || ko T3 "«$headings» «$first»"
else
  ko T3 "$TEMPLATE does not exist"
fi

# ---- T4: feature/9999-test-run made and pushed empty
M2="$W/m2"; clone "$M2"; before=$(refs)
# the developer's checkout pushes annotated tags with every push (push.followTags) and holds one on the sprint's tip that origin lacks:
# the task's pushes (T4t here, T17t below) still send the branch alone
git -C "$M2" config push.followTags true && git -C "$M2" tag -a -m "a local tag" kit-tag-t4 origin/sprint/01 || ko "T4t setup" "push.followTags and the local tag"
XENV=(KIT_ROLE=developer BOARDS_OUT_TASK=$'9999\tTask\t01')
run "$M2" task_branch.sh 9999 test-run
[ $RC = 0 ] && [[ "$OUT" == *"verify ok "*" feature/9999-test-run"* ]] && last_is_exit && [ "$(git -C "$O" rev-parse refs/heads/feature/9999-test-run)" = "$(git -C "$O" rev-parse refs/heads/sprint/01)" ] \
  && [ "$(git -C "$M2" config branch.feature/9999-test-run.kitTask)" = 9999 ] && [ "$(git -C "$M2" config branch.feature/9999-test-run.kitSprint)" = 01 ] && [ "$(git -C "$M2" branch --show-current)" = feature/9999-test-run ] \
  && ok "T4 feature/9999-test-run made and pushed empty: verify ok, origin's tip is origin's sprint/01, kitTask=9999, kitSprint=01" || ko T4 "$(show)"
[ -z "$(git -C "$O" for-each-ref refs/tags)" ] && ok "T4t task_branch.sh with push.followTags=true and a local annotated tag on the sprint's tip: the branch alone sent, no tag on origin" \
  || ko T4t "origin's tags: $(git -C "$O" for-each-ref --format='%(refname)' refs/tags | tr '\n' ' ')"

# ---- T5-T10: the refusals, each leaving origin's refs as they were
M3="$W/m3"; clone "$M3"; before=$(refs)
run "$M3" task_branch.sh 9999 ""; [ $RC = 2 ] && [ "$(refs)" = "$before" ] && [ "$(git -C "$M3" branch --show-current)" = main ] && ok "T5 empty slug refused: usage, exit 2, no branch" || ko T5 "$(show)"
XENV=(KIT_ROLE="  " BOARDS_OUT_TASK=$'9999\tTask\t01'); run "$M3" task_branch.sh 9999 test-two
[ $RC = 2 ] && [[ "$OUT" == *"refused: set KIT_ROLE to lead or developer"* ]] && [ "$(refs)" = "$before" ] && ok "T6 blank role refused" || ko T6 "$(show)"
XENV=(KIT_ROLE=developer BOARDS_OUT_TASK=$'9999\tTask\t01'); run "$M3" task_branch.sh 9999 a-b-c-d-e-f
[ $RC = 2 ] && [[ "$OUT" == *"refused: the slug is two to five lower-case words"* ]] && [ "$(refs)" = "$before" ] && ok "T7 six-word slug refused" || ko T7 "$(show)"
XENV=(KIT_ROLE=developer BOARDS_OUT_TASK=$'9999	Task	01'); run "$M3" task_branch.sh 9999 test
[ $RC = 2 ] && [[ "$OUT" == *"refused: the slug is two to five lower-case words"* ]] && [ "$(refs)" = "$before" ] && ok "T7b one-word slug refused (verify r4: the approved rule's two to five words)" || ko T7b "$(show)"
run "$M3" task_branch.sh 9999 test-run
[ $RC = 1 ] && [[ "$OUT" == *"taken: feature/9999-test-run"* ]] && [ "$(refs)" = "$before" ] && last_is_exit && ok "T8 taken name: taken, exit 1, nothing pushed" || ko T8 "$(show)"
run "$M3" task_branch.sh 9999 other-task
[ $RC = 1 ] && [[ "$OUT" == *"refused: 9999 already has feature/9999-test-run"* ]] && [ "$(refs)" = "$before" ] && last_is_exit && ok "T9 one branch per item: refused, exit 1, nothing pushed" || ko T9 "$(show)"
XENV=(KIT_ROLE=developer BOARDS_EXIT_TASK=1 BOARDS_ERR="not assigned to you"); run "$M3" task_branch.sh 7777 my-task
[ $RC = 1 ] && [[ "$OUT" == *"refused: 7777 is not assigned to you"* ]] && [ "$(refs)" = "$before" ] && last_is_exit && ok "T10a not mine refused" || ko T10a "$(show)"
XENV=(KIT_ROLE=developer BOARDS_EXIT_TASK=1 BOARDS_ERR="in no Sprint NN"); run "$M3" task_branch.sh 7777 my-task
[ $RC = 1 ] && [[ "$OUT" == *"refused: 7777 is in no Sprint NN"* ]] && [ "$(refs)" = "$before" ] && ok "T10b no sprint refused" || ko T10b "$(show)"

# ---- T10c-T10e: the lead's run asks `task <id> --take` and prints its took line; a developer's asks `task <id>` alone
M3T="$W/m3t"; clone "$M3T"
# the address file's warning (BoardsAddressFile) may come first on the error output of a take (refute r1 and r2 of lane 3242): T10c's took
# line and T10d's refusal reason are each proved after it too, in the same case
WARNED=$'the address file x was not written (denied): an API run from a build folder will not find its team\n'
XENV=(KIT_ROLE=lead BOARDS_OUT_TASK=$'7771\tBug\t01' BOARDS_ERR="took 7771: assigned to you and put in Sprint 01"); run "$M3T" task_branch.sh 7771 lead-take
[ $RC = 0 ] && [[ "$OUT" == *"verify ok "* ]] && [[ "$OUT" == *"took 7771: assigned to you and put in Sprint 01"* ]] && grep -q $'\ttask 7771 --take$' "$CALLS"; plain=$?; plain_out=$(show)
git -C "$M3T" switch -q main
XENV=(KIT_ROLE=lead BOARDS_OUT_TASK=$'7774\tTask\t01' BOARDS_ERR="${WARNED}took 7774: assigned to you"); run "$M3T" task_branch.sh 7774 lead-warned
[ $plain = 0 ] && [ $RC = 0 ] && [[ "$OUT" == *"verify ok "* ]] && [[ "$OUT" == *"took 7774: assigned to you"* ]] \
  && ok "T10c the lead's run: task 7771 --take asked, its took line printed (after the address file's warning too), verify ok" || ko T10c "$plain_out / $(show)"
git -C "$M3T" switch -q main; before=$(refs)
XENV=(KIT_ROLE=lead BOARDS_EXIT_TASK=1 BOARDS_ERR="not assigned to you"); run "$M3T" task_branch.sh 7772 lead-refused
[ $RC = 1 ] && [[ "$OUT" == *"refused: 7772 is not assigned to you"* ]] && [ "$(refs)" = "$before" ] && grep -q $'\ttask 7772 --take$' "$CALLS"; plain=$?; plain_out=$(show)
XENV=(KIT_ROLE=lead BOARDS_EXIT_TASK=1 BOARDS_ERR="${WARNED}not assigned to you"); run "$M3T" task_branch.sh 7775 lead-warned-refused
[ $plain = 0 ] && [ $RC = 1 ] && [[ "$OUT" == *"refused: 7775 is not assigned to you"* ]] && [ "$(refs)" = "$before" ] \
  && ok "T10d the lead's take refused: task 7772 --take asked, refused (after the address file's warning too), nothing pushed" || ko T10d "$plain_out / $(show)"
tip=$(git -C "$O" rev-parse refs/heads/sprint/01); absent=$(git -C "$O" for-each-ref refs/heads/feature/7773-dev-task)
XENV=(KIT_ROLE=developer BOARDS_OUT_TASK=$'7773\tTask\t01'); run "$M3T" task_branch.sh 7773 dev-task
[ $RC = 0 ] && [ -z "$absent" ] && grep -q $'\ttask 7773$' "$CALLS" && ! grep -q $'\ttask 7773 --take$' "$CALLS" \
  && [ "$(git -C "$O" rev-parse refs/heads/feature/7773-dev-task)" = "$tip" ] \
  && ok "T10e the developer's run: task 7773 asked without --take, feature/7773-dev-task pushed at sprint/01's tip" || ko T10e "$(show)"

# ---- T11: two branches for one id made at the same moment — a pre-push hook pushes the other one while this one is pushed
printf '#!/bin/bash\n[ -z "$KIT_IN_HOOK" ] || exit 0\nKIT_IN_HOOK=1 git push -q origin HEAD:refs/heads/feature/8888-other-task >/dev/null 2>&1\nexit 0\n' > "$M3/.git/hooks/pre-push"; chmod +x "$M3/.git/hooks/pre-push"
XENV=(KIT_ROLE=developer BOARDS_OUT_TASK=$'8888\tTask\t01'); run "$M3" task_branch.sh 8888 test-run
[ $RC = 1 ] && [[ "$OUT" == *"refused: two branches for 8888: feature/8888-other-task feature/8888-test-run"* ]] && last_is_exit \
  && [ "$(git -C "$O" for-each-ref --format='%(refname)' 'refs/heads/feature/8888-*' | tr '\n' ' ')" = "refs/heads/feature/8888-other-task refs/heads/feature/8888-test-run " ] \
  && ok "T11 two branches for one id reported: both named, exit 1, nothing deleted — both still on origin" || ko T11 "$(show) origin: $(git -C "$O" for-each-ref --format='%(refname)' 'refs/heads/feature/8888-*' | tr '\n' ' ')"
rm -f "$M3/.git/hooks/pre-push"

# ---- T12: a task branch brought up to its sprint — a commit of its own, a commit on origin's sprint/01, then main_sync.sh run
(cd "$M2" && git switch -q feature/9999-test-run && printf 'mine\n' > mine.txt && git add mine.txt && git commit -q -m "task work") || ko "T12 setup" "feature/9999-test-run could not take a commit of its own"
X="$W/x"; clone "$X" && git -C "$X" switch -q sprint/01 && printf 'theirs\n' > "$X/theirs.txt" && git -C "$X" add theirs.txt && git -C "$X" commit -q -m "sprint moves" && git -C "$X" push -q origin sprint/01
XENV=(KIT_ROLE=developer); run "$M2" main_sync.sh run
[ "$(git -C "$M2" log -1 --format=%s)" = "Merge origin/sprint/01 into feature/9999-test-run" ] && [ -f "$M2/theirs.txt" ] && [ -f "$M2/mine.txt" ] && ok "T12 task branch synced to its sprint: Merge origin/sprint/01 into feature/9999-test-run" || ko T12 "$(show) head «$(git -C "$M2" log -1 --format=%s)»"
# ---- T12b: a task branch with no recorded sprint, PIPELINE_WORK given (so the work folder is named without it): never synced to
# origin/main in its place — refused, nothing merged, though origin's main has moved past the branch
N1="$W/n1"; clone "$N1" && git -C "$N1" switch -q --no-track -c feature/4444-no-sprint origin/sprint/01 && git -C "$N1" config branch.feature/4444-no-sprint.kitTask 4444
Y="$W/y"; clone "$Y" && printf 'main moves\n' > "$Y/main-moves.txt" && git -C "$Y" add main-moves.txt && git -C "$Y" commit -q -m "main moves" && git -C "$Y" push -q origin main
nosprint_head=$(git -C "$N1" rev-parse HEAD)
XENV=(KIT_ROLE=developer); run "$N1" main_sync.sh run
[ $RC != 0 ] && [[ "$OUT" == *"feature/4444-no-sprint has no sprint recorded"* ]] && [ "$(git -C "$N1" rev-parse HEAD)" = "$nosprint_head" ] && [ ! -f "$N1/main-moves.txt" ] \
  && ok "T12b a task branch with no recorded sprint is refused by the sync: no sprint named, nothing merged, never origin/main in its place" || ko T12b "$(show) head «$(git -C "$N1" log -1 --format=%s)»"

# ---- T11b: the exact name made elsewhere between the name check and the push, at an older sprint tip (sprint/01's parent, which a plain
# push would fast-forward) — a post-checkout hook pushes it when the script switches to its new branch, before the push asks origin for
# its refs; its pre-push twin pushes it after origin answered. Either way the push creates nothing and moves nothing: taken, the name
# and its tip, that tip still the one it was made at; the one branch for the id left is that name, nothing deleted.
older=$(git -C "$O" rev-parse 'refs/heads/sprint/01~1')
for hook in post-checkout pre-push; do
  id=$([ $hook = post-checkout ] && echo 7777 || echo 6666)
  printf '#!/bin/bash\n[ -z "$KIT_IN_HOOK" ] || exit 0\nKIT_IN_HOOK=1 git push -q origin %s:refs/heads/feature/%s-race-run >/dev/null 2>&1\nexit 0\n' "$older" "$id" > "$M3/.git/hooks/$hook"; chmod +x "$M3/.git/hooks/$hook"
  XENV=(KIT_ROLE=developer BOARDS_OUT_TASK="$id"$'\tTask\t01'); run "$M3" task_branch.sh "$id" race-run
  [ $RC = 1 ] && [[ "$OUT" == *"taken: feature/$id-race-run (made elsewhere while this push ran; its tip is now "* ]] && last_is_exit \
    && [ "$(git -C "$O" for-each-ref --format='%(refname)' "refs/heads/*/$id-*")" = "refs/heads/feature/$id-race-run" ] \
    && [ "$(git -C "$O" rev-parse "refs/heads/feature/$id-race-run")" = "$older" ] && [[ "$OUT" == *"its tip is now $older)"* ]] \
    && ok "T11b the exact name made elsewhere during the push ($hook): taken, named with its tip, exit 1, one branch for $id on origin, its tip still the one it was made at — never moved by this push" \
    || ko "T11b ($hook)" "$(show) origin's tip $(git -C "$O" rev-parse "refs/heads/feature/$id-race-run" 2>/dev/null), made at $older"
  rm -f "$M3/.git/hooks/$hook"
done

# ---- T13-T19: the task pull request. The CHECK record and the two texts are written for tree $tree in <work folder>/task-9999/
tree=$(git -C "$M2" rev-parse 'HEAD^{tree}'); T="$WORK/task-9999"; mkdir -p "$T"
texts() {
  printf 'AB#9999 the test task\n' > "$T/pr-title.txt"
  { echo "AB#9999"; grep '^## ' "$TEMPLATE" 2>/dev/null | tr -d '\r' | while IFS= read -r h; do echo; echo "$h"; echo "text"; done; } > "$T/pr-description.md"
}
record() { printf 'tree=%s\nresult=PASS\nexit.server=0\ncounts.server=3/0/0\n' "$tree" > "$T/check-$tree.txt"; }
texts; record; before=$(refs)
XENV=(KIT_ROLE=developer KIT_DRY_RUN=1); run "$M2" task_pr.sh 9999
body=$(grep -A1 '^DRY-RUN POST pullrequests' <<<"$OUT" | tail -n 1)
[ $RC = 0 ] && grep -q '^DRY-RUN POST pullrequests' <<<"$OUT" && [[ "$OUT" == *"DRY-RUN push origin feature/9999-test-run"* ]] && last_is_exit && [ "$(refs)" = "$before" ] && [ ! -f "$W/fake-azure.json" ] && [ "$(calls column)" = 0 ] \
  && ok "T13 feature/9999-test-run opened into sprint/01 (dry run): the dry-run line, nothing pushed, nothing written, no column moved" || ko T13 "$(show)"
printf '%s' "$body" | python -I -c 'import json,sys; b=json.load(sys.stdin); assert b["targetRefName"]=="refs/heads/sprint/01" and b["sourceRefName"]=="refs/heads/feature/9999-test-run" and b["workItemRefs"]==[{"id":"9999"}] and b["title"].startswith("AB#9999 ")' 2>/dev/null \
  && ok "T14 dry-run body: target refs/heads/sprint/01, source refs/heads/feature/9999-test-run, workItemRefs [{id: 9999}]" || ko T14 "body «$body»"
# ---- T13u: PIPELINE_WORK and KIT_WORK unset — a developer's own run. task_pr.sh is under `set -u`. The work folder is the
# default, <primary>/../work/sprint-01, and its texts and CHECK record are read from there. The run must never stop on an unbound variable.
U="$W/work/sprint-01/task-9999"; mkdir -p "$U" && cp "$T/pr-title.txt" "$T/pr-description.md" "$T/check-$tree.txt" "$U/"
OUT=$(cd "$M2" && env "${ENVS[@]}" KIT_ROLE=developer KIT_DRY_RUN=1 env -u PIPELINE_WORK -u KIT_WORK bash "$M2/tools/pipeline/task_pr.sh" 9999 2>&1); RC=$?; OUT=${OUT//$'\r'/}
[ $RC = 0 ] && [[ "$OUT" == *"DRY-RUN push origin feature/9999-test-run"* ]] && [[ "$OUT" != *"unbound variable"* ]] && last_is_exit && [ "$(refs)" = "$before" ] \
  && ok "T13u PIPELINE_WORK and KIT_WORK unset: task_pr.sh reads <primary>/../work/sprint-01/task-9999, the dry run passes, nothing pushed" || ko T13u "$(show)"
rm -rf "$W/work/sprint-01"
# ---- T14b: the helper itself refuses a source that is not a whole task branch of the id (no slug, an upper-case or a six-word slug)
bad=""
for source in feature/9999 feature/9999- feature/9999-Bad feature/9999-a-b-c-d-e-f bugfix/99990-x-y $'feature/9999-test-run\n'; do
  said=$(cd "$M2" && python -I .claude/skills/ipush-to-main-branches/ipush-pr.py task "$source" sprint/01 9999 "$T/pr-title.txt" "$T/pr-description.md" --dry-run 2>&1); rc=$?
  { [ $rc != 0 ] && [[ "$said" == *"is not a task branch of work item 9999"* ]] && [[ "$said" != *"DRY-RUN"* ]]; } || bad="$bad ${source//$'\n'/\\n}: exit $rc «${said//$'\n'/|}»;"
done
# the target and the id are read whole as well: sprint/01 or 9999 followed by a line break is refused
said=$(cd "$M2" && python -I .claude/skills/ipush-to-main-branches/ipush-pr.py task feature/9999-test-run $'sprint/01\n' 9999 "$T/pr-title.txt" "$T/pr-description.md" --dry-run 2>&1) && bad="$bad the target sprint/01 and a line break accepted;"
said=$(cd "$M2" && python -I .claude/skills/ipush-to-main-branches/ipush-pr.py task feature/9999-test-run sprint/01 $'9999\n' "$T/pr-title.txt" "$T/pr-description.md" --dry-run 2>&1) && bad="$bad the id 9999 and a line break accepted;"
[ -z "$bad" ] && ok "T14b ipush-pr.py task refuses feature/9999, feature/9999-, feature/9999-Bad, a six-word slug, another id's branch, and a branch, a target or an id followed by a line break: nothing sent" || ko T14b "$bad"
# ---- T14c (A12): a sprint's number is two or three digits, so sprint/00 is a sprint branch as the readers in C#, bash and Python all read it
said=$(cd "$M2" && python -I .claude/skills/ipush-to-main-branches/ipush-pr.py task feature/9999-test-run sprint/00 9999 "$T/pr-title.txt" "$T/pr-description.md" --dry-run 2>&1); rc=$?
[ $rc = 0 ] && grep -q '"targetRefName": "refs/heads/sprint/00"' <<<"$said" && ok "T14c the target sprint/00 is a sprint branch: the dry-run body names refs/heads/sprint/00" || ko T14c "exit $rc «${said//$'\n'/|}»"

sed -i '/^## REUSE$/d' "$T/pr-description.md"; XENV=(KIT_ROLE=developer); run "$M2" task_pr.sh 9999
[ $RC = 1 ] && [[ "$OUT" == *"refused: the description lacks REUSE"* ]] && [ "$(refs)" = "$before" ] && ok "T15 missing heading refused: the description lacks REUSE, exit 1, nothing pushed" || ko T15 "$(show)"
texts; rm -f "$T/check-$tree.txt"; run "$M2" task_pr.sh 9999
[ $RC = 1 ] && [[ "$OUT" == *"refused: no passing CHECK for tree $tree"* ]] && [ "$(refs)" = "$before" ] && ok "T16 no CHECK record for the tree: refused, exit 1, nothing pushed" || ko T16 "$(show)"
printf 'tree=%s\nresult=FAIL\n' "$tree" > "$T/check-$tree.txt"; run "$M2" task_pr.sh 9999
[ $RC = 1 ] && [[ "$OUT" == *"refused: no passing CHECK"* ]] && [ "$(refs)" = "$before" ] && ok "T16b a CHECK record that says FAIL: refused" || ko T16b "$(show)"
record
# ---- T19d: the work item named in the description is the id itself, never a longer one that begins with it
sed -i 's/^AB#9999$/AB#99990/' "$T/pr-description.md"; XENV=(KIT_ROLE=developer); run "$M2" task_pr.sh 9999
[ $RC = 1 ] && [[ "$OUT" == *"refused: the description lacks AB#9999"* ]] && [ "$(refs)" = "$before" ] && ok "T19d a description naming AB#99990 alone: refused, exit 1, nothing pushed" || ko T19d "$(show)"
texts

# a pull request made while the board command fails, then run again: REUSED, the board retried, one pull request in all
git -C "$M2" tag -a -m "a local tag" kit-tag-t17 HEAD || ko "T17t setup" "the local tag on the task's head"
printf '1\n0\n' > "$W/column-exits.txt"; XENV=(KIT_ROLE=developer BOARDS_COLUMN_EXITS="$W/column-exits.txt"); run "$M2" task_pr.sh 9999; first="$OUT"; first_rc=$RC
run "$M2" task_pr.sh 9999
posts=$(python -I -c 'import json,sys; print(sum(1 for l in json.load(open(sys.argv[1]))["log"] if l=="POST pullrequests"))' "$W/fake-azure.json")
[ $first_rc = 1 ] && [[ "$first" == *"CREATED 55 "* ]] && [ $RC = 0 ] && [[ "$OUT" == *"REUSED 55 "* ]] && last_is_exit && [ "$posts" = 1 ] && [ "$(calls 'column 9999 review')" = 2 ] \
  && [ "$(git -C "$O" rev-parse refs/heads/feature/9999-test-run)" = "$(git -C "$M2" rev-parse HEAD)" ] \
  && ok "T17 retry after board failure: first run exit=1 with the pull request CREATED, second exit=0 REUSED, one pull request, two column calls" || ko T17 "first $first_rc «$(tr '\n' '|' <<<"$first")» then $(show) posts $posts"
[ -z "$(git -C "$O" for-each-ref refs/tags/kit-tag-t17)" ] && ok "T17t task_pr.sh with push.followTags=true and a local annotated tag on the task's head: the branch alone sent, no tag on origin" \
  || ko T17t "origin's tags: $(git -C "$O" for-each-ref --format='%(refname)' refs/tags | tr '\n' ' ')"
git -C "$M2" config --unset push.followTags
run "$M2" task_pr.sh 9999
[ $RC = 0 ] && [[ "$OUT" == *"REUSED 55 "* ]] && [ "$(calls 'column 9999 review')" = 3 ] && ok "T18 second task_pr reuses: REUSED, nothing created, the column moved again" || ko T18 "$(show)"
python -I -c 'import json,sys; s=json.load(open(sys.argv[1])); s["prs"][0]["items"]=[]; json.dump(s,open(sys.argv[1],"w"))' "$W/fake-azure.json"
run "$M2" task_pr.sh 9999
[ $RC = 1 ] && [[ "$OUT" == *"REUSED 55 "*"work item 9999 not linked; link it in the pull request"* ]] && [ "$(calls 'column 9999 review')" = 3 ] && ok "T19 reused unlinked pull request: named, exit 1, no column moved" || ko T19 "$(show)"

# ---- T19f, T19g (verify r7): a git on PATH acts at the one moment between task_pr.sh's fetch of the sprint and its push — T19f commits a
# new file on the task branch (the head moves away from the tree CHECK passed), T19g moves origin/sprint/01's tracking ref back to a
# commit the head holds (the tip read must be the one the fetch reported, never the ref read again)
GSHIM="$W/git-shim"; mkdir -p "$GSHIM"
cat > "$GSHIM/git" <<'EOF'
#!/bin/bash
# stall: a fetch that does not answer for 30 s, then marks that it ran to its end — a time limit ends it before the mark
if [ "${1:-}" = fetch ] && [ "${SHIM_ON_FETCH:-}" = stall ]; then sleep 30 </dev/null >/dev/null 2>&1; : > "$SHIM_STALL_MARK"; exit 1; fi
# stubborn (T19i): the same, but TERM is recorded and ignored — only a kill ends it before its mark
if [ "${1:-}" = fetch ] && [ "${SHIM_ON_FETCH:-}" = stubborn ]; then exec bash "$(dirname "$0")/stubborn-fetch"; fi
"$SHIM_REAL_GIT" "$@"; rc=$?
if [ "${1:-}" = fetch ]; then
  case "$SHIM_ON_FETCH" in
    commit) printf 'moved\n' > moved-during-fetch.txt && "$SHIM_REAL_GIT" add moved-during-fetch.txt && "$SHIM_REAL_GIT" commit -q -m "moved during the fetch" >/dev/null 2>&1;;
    rewind:*) "$SHIM_REAL_GIT" update-ref refs/remotes/origin/sprint/01 "${SHIM_ON_FETCH#rewind:}";;
  esac
fi
exit $rc
EOF
chmod +x "$GSHIM/git"; REAL_GIT=$(command -v git)
checked=$(git -C "$M2" rev-parse HEAD)
# origin's branch first put one commit back, so that only a push of the checked commit brings it there: T19f0, a dry run
# that sends nothing, leaves it one commit back — the assertion of T19f tells a push from none
git -C "$O" update-ref refs/heads/feature/9999-test-run "$checked~1" || ko "T19f setup" "origin's branch could not be put back"
XENV=(KIT_ROLE=developer KIT_DRY_RUN=1 PATH="$GSHIM:$PATH" SHIM_REAL_GIT="$REAL_GIT" SHIM_ON_FETCH=commit); run "$M2" task_pr.sh 9999
[ "$(git -C "$O" rev-parse refs/heads/feature/9999-test-run)" = "$(git -C "$M2" rev-parse "$checked~1")" ] \
  && ok "T19f0 a run that pushes nothing leaves origin's branch one commit back: only a push makes T19f pass" || ko T19f0 "$(show)"
git -C "$M2" reset -q --hard "$checked"
XENV=(KIT_ROLE=developer PATH="$GSHIM:$PATH" SHIM_REAL_GIT="$REAL_GIT" SHIM_ON_FETCH=commit); run "$M2" task_pr.sh 9999
[ "$(git -C "$O" rev-parse refs/heads/feature/9999-test-run)" = "$checked" ] && [ "$(git -C "$M2" rev-parse HEAD)" != "$checked" ] \
  && ok "T19f the head moves between the fetch and the push: the commit CHECK passed is pushed (origin moved from one commit back to it), never the new head" \
  || ko T19f "$(show) origin's tip $(git -C "$O" rev-parse refs/heads/feature/9999-test-run 2>/dev/null), checked $checked, head $(git -C "$M2" rev-parse HEAD)"
git -C "$M2" reset -q --hard "$checked"
XENV=(KIT_ROLE=developer)

# ---- T19b: a branch whose recorded task is not the one its name carries
git -C "$M2" switch -q -c feature/12-x-y && git -C "$M2" config branch.feature/12-x-y.kitTask 9999 && git -C "$M2" config branch.feature/12-x-y.kitSprint 01; before=$(refs)
run "$M2" task_pr.sh 9999
[ $RC = 2 ] && [[ "$OUT" == *"refused: feature/12-x-y is not the branch of 9999"* ]] && [ "$(refs)" = "$before" ] && ok "T19b stale config refused: exit 2, nothing pushed" || ko T19b "$(show)"
# ---- T19c: a checkout that is no task branch at all (M1 is on sprint/02) is refused with the same sentence, on a developer's PC too
XENV=(KIT_ROLE=developer); before=$(refs); run "$M1" task_pr.sh 9999
[ $RC = 2 ] && [[ "$OUT" == *"refused: sprint/02 is not the branch of 9999"* ]] && last_is_exit && [ "$(refs)" = "$before" ] && ok "T19c a sprint branch's checkout: refused: sprint/02 is not the branch of 9999, exit 2, nothing pushed" || ko T19c "$(show)"
git -C "$M2" switch -q feature/9999-test-run
# ---- T19e (verify r6): a CHECK that passed before the sprint moved opens no pull request — the sprint's tip must be in the task's head
printf 'sprint moves before the pull request\n' > "$X/t19e.txt" && git -C "$X" add t19e.txt && git -C "$X" commit -q -m "sprint moves before the pull request" && git -C "$X" push -q origin sprint/01 \
  || ko "T19e setup" "origin's sprint/01 could not move"
XENV=(KIT_ROLE=developer KIT_DRY_RUN=1); before=$(refs); run "$M2" task_pr.sh 9999
[ $RC = 1 ] && [[ "$OUT" == *"refused: origin/sprint/01 has moved past feature/9999-test-run — run main_sync.sh run, then CHECK"* ]] && [[ "$OUT" != *"DRY-RUN"* ]] && last_is_exit && [ "$(refs)" = "$before" ] \
  && ok "T19e a passing CHECK, then origin's sprint/01 moves: refused, exit 1, no pull request, nothing pushed" || ko T19e "$(show)"
XENV=(KIT_ROLE=developer KIT_DRY_RUN=1 PATH="$GSHIM:$PATH" SHIM_REAL_GIT="$REAL_GIT" SHIM_ON_FETCH="rewind:$(git -C "$M2" rev-parse HEAD)"); before=$(refs); run "$M2" task_pr.sh 9999
[ $RC = 1 ] && [[ "$OUT" == *"refused: origin/sprint/01 has moved past feature/9999-test-run"* ]] && [[ "$OUT" != *"DRY-RUN"* ]] && [ "$(refs)" = "$before" ] \
  && ok "T19g the tracking ref moved back after the fetch: the tip the fetch reported is the one compared — refused, no pull request" || ko T19g "$(show)"
# T19h: a fetch of the sprint that never answers is cut at its time limit (FETCH_IDS_SECONDS, here 1 s): refused, nothing sent
STALL_MARK="$W/stall-ran-out.mark"; rm -f "$STALL_MARK"
XENV=(KIT_ROLE=developer KIT_DRY_RUN=1 FETCH_IDS_SECONDS=1 PATH="$GSHIM:$PATH" SHIM_REAL_GIT="$REAL_GIT" SHIM_ON_FETCH=stall SHIM_STALL_MARK="$STALL_MARK"); before=$(refs); run "$M2" task_pr.sh 9999
[ $RC = 1 ] && [[ "$OUT" == *"refused: origin/sprint/01 could not be read"* ]] && [[ "$OUT" != *"DRY-RUN"* ]] && [ "$(refs)" = "$before" ] && [ ! -e "$STALL_MARK" ] \
  && ok "T19h a sprint fetch that does not answer: ended at its time limit before it ran out (no mark), «could not be read», exit 1, nothing sent" \
  || ko T19h "$(show) the stalled fetch $([ -e "$STALL_MARK" ] && echo 'ran to its end: no time limit' || echo 'was ended')"
# T19i: a fetch that ignores TERM is killed after the grace (FETCH_KILL_SECONDS, 5 by default): the shim records TERM and
# goes on, its own sleep ignoring TERM; only the kill ends it before its done mark. A timeout stand-in records the arguments it was given.
cat > "$GSHIM/stubborn-fetch" <<'EOF'
#!/bin/bash
echo $$ > "$SHIM_PID_FILE"; trap ': > "$SHIM_TERM_MARK"' TERM
( trap '' TERM; exec sleep 30 ) & s=$!
while kill -0 "$s" 2>/dev/null; do wait "$s"; done
: > "$SHIM_STALL_MARK"; exit 1
EOF
TSHIM="$W/timeout-shim"; mkdir -p "$TSHIM"; REAL_TIMEOUT=$(command -v timeout)
printf '#!/bin/bash\nprintf "%%s\\n" "$*" >> "$TIMEOUT_ARGS"\nexec "%s" "$@"\n' "$REAL_TIMEOUT" > "$TSHIM/timeout"; chmod +x "$TSHIM/timeout"
unset FETCH_KILL_SECONDS   # the default case is the script's own 5, never a value the caller's shell passed down
for grace in default 2 0; do   # 0 is no grace at all: the 5 seconds stand
  for f in pid term stall args; do rm -f "$W/t19i.$f"; done
  extra=(); [ "$grace" = default ] || extra=(FETCH_KILL_SECONDS="$grace")
  XENV=(KIT_ROLE=developer KIT_DRY_RUN=1 FETCH_IDS_SECONDS=1 "${extra[@]}" PATH="$TSHIM:$GSHIM:$PATH" SHIM_REAL_GIT="$REAL_GIT" SHIM_ON_FETCH=stubborn \
    SHIM_PID_FILE="$W/t19i.pid" SHIM_TERM_MARK="$W/t19i.term" SHIM_STALL_MARK="$W/t19i.stall" TIMEOUT_ARGS="$W/t19i.args"); before=$(refs); run "$M2" task_pr.sh 9999
  shim_pid=$(cat "$W/t19i.pid" 2>/dev/null); still=no; [ -n "$shim_pid" ] && kill -0 "$shim_pid" 2>/dev/null && still=yes
  want="-k $( { [ "$grace" = default ] || [ "$grace" = 0 ]; } && echo 5 || echo "$grace") 1 git fetch"
  [ $RC = 1 ] && [[ "$OUT" == *"refused: origin/sprint/01 could not be read"* ]] && [ "$(refs)" = "$before" ] && [ -e "$W/t19i.term" ] && [ ! -e "$W/t19i.stall" ] \
    && [ -n "$shim_pid" ] && [ $still = no ] && grep -q "^$want" "$W/t19i.args" \
    && ok "T19i a fetch that ignores TERM ($grace grace): it got TERM, was killed before its end, gone when task_pr.sh returned; timeout given «$want …»; refused, nothing sent" \
    || ko "T19i ($grace)" "$(show) term=$([ -e "$W/t19i.term" ] && echo yes || echo no) ended=$([ -e "$W/t19i.stall" ] && echo yes || echo no) still=$still args «$(grep 'git fetch' "$W/t19i.args" 2>/dev/null | head -n 1 | cut -c1-80)»"
  [ -z "$shim_pid" ] || kill -9 "$shim_pid" 2>/dev/null
done
rm -rf "$TSHIM"
XENV=(KIT_ROLE=developer); rm -rf "$GSHIM"

# ---- T20-T22: in a sprint's work folder a lane's number is its work item, a gate's its task's id
WS="$W/work-sprint/sprint-01"; mkdir -p "$WS/L4242"; printf '# Lane 4242 — a lane\n' > "$WS/L4242/SPEC.md"
# Each refusal alone: T20's item is a Task, so only the spec's row refuses it; T21's spec names the row, so only the Claude item does
XENV=(KIT_ROLE=developer PIPELINE_WORK="$WS" BOARDS_OUT_SHOW=$'4242\tTask\tActive\tx'); run "$M2" cut_lane.sh GATE1 4242
[ $RC = 1 ] && [[ "$OUT" == *"refused: lane 4242 carries no work item 4242"* ]] && last_is_exit && ok "T20 lane number is its spec's row: L4242 whose heading says a work item refused though 4242 is a Task" || ko T20 "$(show)"
printf '# Lane 4242 — a lane\n' > "$WS/L4242/SPEC.md"
XENV=(KIT_ROLE=developer PIPELINE_WORK="$WS" BOARDS_OUT_SHOW=$'4242\tClaude\tActive\tx'); run "$M2" cut_lane.sh GATE1 4242
[ $RC = 1 ] && [[ "$OUT" == *"refused: lane 4242 carries no work item 4242"* ]] && last_is_exit && ok "T21 lane number is a work item: the spec names a work item and show answers a Claude item, refused: lane 4242 carries no work item 4242, exit 1" || ko T21 "$(show)"
XENV=(KIT_ROLE=developer PIPELINE_WORK="$WS" BOARDS_OUT_SHOW=$'4242\tTask\tActive\tx'); run "$M2" cut_lane.sh GATE1 4242
[[ "$OUT" != *"carries no work item"* ]] && [[ "$OUT" == *"no gate "*"/GATE1"* ]] && ok "T21b the spec names a work item and show answers a Task: the lane's number passes, and the cut goes on to its next step (no gate GATE1 here)" || ko T21b "$(show)"
XENV=(KIT_ROLE=developer PIPELINE_WORK="$WS"); run "$M2" make_gate.sh 5
[ $RC = 1 ] && [[ "$OUT" == *"refused: a team gate is its task's id"* ]] && last_is_exit && [ ! -e "$LANES/GATE5" ] && ok "T22 a team gate is its task's id: gate 5 on the branch of 9999 refused" || ko T22 "$(show)"
# ---- T22b: a sprint branch's checkout is no task, whatever its config says: gate 5 from sprint/02 with branch.sprint/02.kitTask=5 refused
git -C "$M1" config branch.sprint/02.kitTask 5
XENV=(KIT_ROLE=lead PIPELINE_WORK="$WS"); run "$M1" make_gate.sh 5
[ $RC = 1 ] && [[ "$OUT" == *"refused: a team gate is its task's id"* ]] && last_is_exit && [ ! -e "$LANES/GATE5" ] && ok "T22b a sprint checkout recording a task is no task branch: gate 5 refused, no worktree made" || ko T22b "$(show)"
git -C "$M1" config --unset branch.sprint/02.kitTask


# ---- T23-T24: a developer's linked checkout of a task branch while the primary checkout is on another task of another sprint —
# the sync and the gate act on the calling checkout, as its work folder does (A13)
P1="$W/p1"; clone "$P1" && git -C "$P1" switch -q -c feature/5-x-y origin/sprint/02 && git -C "$P1" config branch.feature/5-x-y.kitTask 5 && git -C "$P1" config branch.feature/5-x-y.kitSprint 02
git -C "$P1" branch -q feature/9999-test-run origin/feature/9999-test-run && git -C "$P1" config branch.feature/9999-test-run.kitTask 9999 && git -C "$P1" config branch.feature/9999-test-run.kitSprint 01
git -C "$P1" worktree add -q "$W/p1-task" feature/9999-test-run >/dev/null 2>&1 || ko "T23 setup" "the linked worktree"
printf 'again\n' > "$X/again.txt" && git -C "$X" add again.txt && git -C "$X" commit -q -m "sprint moves again" && git -C "$X" push -q origin sprint/01
primary_head=$(git -C "$P1" rev-parse HEAD)
XENV=(KIT_ROLE=developer); run "$W/p1-task" main_sync.sh run
[ "$(git -C "$W/p1-task" log -1 --format=%s)" = "Merge origin/sprint/01 into feature/9999-test-run" ] && [ -f "$W/p1-task/again.txt" ] && [ "$(git -C "$P1" rev-parse HEAD)" = "$primary_head" ]   && ok "T23 a linked task checkout synced to its own sprint: Merge origin/sprint/01 into feature/9999-test-run there, the primary's feature/5-x-y untouched" || ko T23 "$(show) linked head «$(git -C "$W/p1-task" log -1 --format=%s)»"
XENV=(KIT_ROLE=developer PIPELINE_WORK="$WS"); run "$W/p1-task" make_gate.sh 5
[ $RC = 1 ] && [[ "$OUT" == *"refused: a team gate is its task's id"* ]] && last_is_exit && [ ! -e "$LANES/GATE5" ]   && ok "T24 a team gate from a linked task checkout is its own task's id: gate 5 (the primary's task) refused" || ko T24 "$(show)"
run "$W/p1-task" make_gate.sh 9999
[ $RC = 0 ] && [ -d "$LANES/GATE9999" ] && [ "$(git -C "$LANES/GATE9999" rev-parse HEAD)" = "$(git -C "$W/p1-task" rev-parse HEAD)" ]   && ok "T24b gate 9999 from the linked feature/9999-test-run: made, from that checkout's head" || ko T24b "$(show)"

# ---- T25: a task's sync is that task's alone, in a sprint folder several tasks share. The primary's feature/5-x-y has its gate, GATE5.
XENV=(KIT_ROLE=developer PIPELINE_WORK="$WS"); run "$P1" make_gate.sh 5
[ $RC = 0 ] && [ -d "$LANES/GATE5" ] || ko "T25 setup" "gate 5 from feature/5-x-y: $(show)"
gate5_head=$(git -C "$LANES/GATE5" rev-parse HEAD 2>/dev/null); gate5_tree=$(cat "$WS/GATE5/base.tree" 2>/dev/null)
# T25a: a journal another task's interrupted sync left in the sprint folder is not this task's: never loaded, left as it was
mkdir -p "$WS/main-sync"; printf '{"branch": "feature/5-x-y", "old": "%s"}\n' "$gate5_head" > "$WS/main-sync/JOURNAL.json"; shared_journal=$(cat "$WS/main-sync/JOURNAL.json")
# T25b: a journal in this task's own place written for another branch stops the sync before anything moves
mkdir -p "$WS/task-9999/main-sync"; printf '{"branch": "feature/5-x-y"}\n' > "$WS/task-9999/main-sync/JOURNAL.json"
task_head=$(git -C "$W/p1-task" rev-parse HEAD)
run "$W/p1-task" main_sync.sh run
[ $RC = 1 ] && [[ "$OUT" == *"is the sync of feature/5-x-y, not of feature/9999-test-run"* ]] && [ "$(git -C "$W/p1-task" rev-parse HEAD)" = "$task_head" ] \
  && ok "T25b a journal of another branch in the task's own place: refused, nothing moved" || ko T25b "$(show)"
rm -f "$WS/task-9999/main-sync/JOURNAL.json"
printf 'and again\n' > "$X/again2.txt" && git -C "$X" add again2.txt && git -C "$X" commit -q -m "sprint moves a third time" && git -C "$X" push -q origin sprint/01
run "$W/p1-task" main_sync.sh run
[ $RC = 0 ] && [[ "$OUT" == *"GATE9999: synced"* ]] && [[ "$OUT" != *"GATE5"* ]] && [[ "$OUT" == *"SYNC DONE — feature/9999-test-run at "* ]] && [ -f "$W/p1-task/again2.txt" ] \
  && [ "$(git -C "$LANES/GATE5" rev-parse HEAD)" = "$gate5_head" ] && [ -z "$(git -C "$LANES/GATE5" status --porcelain)" ] && [ "$(cat "$WS/GATE5/base.tree")" = "$gate5_tree" ] \
  && [ "$(cat "$WS/main-sync/JOURNAL.json")" = "$shared_journal" ] \
  && ok "T25a feature/9999-test-run's sync in the shared sprint folder: its own journal, GATE9999 synced, GATE5 (another task's) untouched, the other journal left as it was" \
  || ko T25a "$(show) GATE5 head $(git -C "$LANES/GATE5" rev-parse HEAD 2>/dev/null) status «$(git -C "$LANES/GATE5" status --porcelain 2>/dev/null | head -n 3 | tr '\n' ' ')»"

# ---- T26 (verify r4): merge-to-my-local-branch writes into the checkout the gate was cut from — the linked task checkout — and, in a
# sprint's folder, refuses a checkout that is not on the gate's task branch (the primary, on feature/5-x-y)
printf 'from the gate
' > "$LANES/GATE9999/from-gate.txt"
run "$P1" merge_to_my_local_branch.sh GATE9999
[ $RC = 1 ] && [[ "$OUT" == *"refused: a team gate merges into the checkout on task 9999's branch"* ]] && [ ! -e "$P1/from-gate.txt" ] && [ ! -e "$W/p1-task/from-gate.txt" ]   && ok "T26 merge-to-my-local-branch of GATE9999 run from the primary checkout on feature/5-x-y: refused, nothing written" || ko T26 "$(show)"
run "$W/p1-task" merge_to_my_local_branch.sh GATE9999
[ $RC = 0 ] && last_is_exit && [ "$(cat "$W/p1-task/from-gate.txt" 2>/dev/null)" = "from the gate" ] && [ ! -e "$P1/from-gate.txt" ]   && ok "T26b merge-to-my-local-branch of GATE9999 run from the linked feature/9999-test-run: merged there, the primary checkout untouched" || ko T26b "$(show)"
rm -f "$W/p1-task/from-gate.txt"

# ---- T27: in a sprint folder several tasks share, the hold names the branch that raised it, and only that branch's sync
# lowers it — feature/5-x-y falls behind origin/sprint/02 and its lane's check raises the hold; feature/9999-test-run, not behind, syncs
HOLD27="$WS/main-sync.hold"; rm -f "$HOLD27"
git -C "$X" fetch -q origin sprint/02 && moved=$(git -C "$X" commit-tree "FETCH_HEAD^{tree}" -p FETCH_HEAD -m "sprint 02 moves") && git -C "$X" push -q origin "$moved:refs/heads/sprint/02" \
  || ko "T27 setup" "origin's sprint/02 could not move"
run "$P1" main_sync.sh check L5
[ "$OUT" = "MAIN BEHIND 1" ] && grep -qE '^[0-9T:-]+Z behind=1 by=L5 branch=feature/5-x-y$' "$HOLD27" \
  && ok "T27 feature/5-x-y's lane behind its sprint: MAIN BEHIND 1, the hold names the branch that raised it" || ko T27 "$(show) hold «$(cat "$HOLD27" 2>/dev/null)»"
raised=$(cat "$HOLD27" 2>/dev/null)
run "$W/p1-task" main_sync.sh run
[ $RC = 0 ] && [[ "$OUT" == *"the hold stays: feature/5-x-y raised it"* ]] && [[ "$OUT" == *"SYNC DONE — feature/9999-test-run is not behind origin/sprint/01"* ]] && [ "$(cat "$HOLD27" 2>/dev/null)" = "$raised" ] \
  && ok "T27b feature/9999-test-run's sync, not behind: the hold feature/5-x-y raised is left up for its own sync" || ko T27b "$(show) hold «$(cat "$HOLD27" 2>/dev/null)»"
run "$P1" main_sync.sh run
[ $RC = 0 ] && [[ "$OUT" == *"SYNC DONE — feature/5-x-y at "* ]] && [ ! -e "$HOLD27" ] \
  && ok "T27c feature/5-x-y's own sync: merged, and the hold it raised lowered" || ko T27c "$(show) hold «$(cat "$HOLD27" 2>/dev/null)»"
rm -f "$HOLD27"
# T27d (verify r6): the read and the removal are one step under the admission lock raise_hold takes. A sed on PATH stands in for
# feature/5-x-y's check at the one moment that matters: when feature/9999-test-run's sync reads the hold, it raises its own hold
# through that lock as raise_hold does — «raised» if the lock was free (the read is not guarded: its hold is then removed by a sync
# that never saw it), «blocked» if the sync held it
SHIM="$W/sed-shim"; mkdir -p "$SHIM"; SHIM_LOG="$W/sed-shim.log"; rm -f "$SHIM_LOG"
cat > "$SHIM/sed" <<'EOF'
#!/bin/bash
"$SHIM_REAL_SED" "$@"; rc=$?
case "${@: -1}" in
  *main-sync.hold)
    if mkdir "$SHIM_LOCK" 2>/dev/null; then echo "$(date -u +%FT%TZ) behind=1 by=L5 branch=feature/5-x-y" > "${@: -1}"; rmdir "$SHIM_LOCK"; echo raised >> "$SHIM_LOG"
    else echo blocked >> "$SHIM_LOG"; fi;;
esac
exit $rc
EOF
chmod +x "$SHIM/sed"
XENV=(KIT_ROLE=developer PIPELINE_WORK="$WS" PATH="$SHIM:$PATH" SHIM_REAL_SED="$(command -v sed)" SHIM_LOCK="$LANES/admission.lock" SHIM_LOG="$SHIM_LOG")
run "$W/p1-task" main_sync.sh run
XENV=(KIT_ROLE=developer PIPELINE_WORK="$WS")
[ $RC = 0 ] && [ "$(cat "$SHIM_LOG" 2>/dev/null)" = blocked ] && [[ "$OUT" == *"SYNC DONE — feature/9999-test-run is not behind"* ]] \
  && ok "T27d the hold read and lowered under the admission lock: another task's check finds the lock held at that moment, never a hold lost" \
  || ko T27d "$(show) the other task's check: «$(tr '\n' ' ' < "$SHIM_LOG" 2>/dev/null)» hold «$(cat "$HOLD27" 2>/dev/null)»"
rm -f "$HOLD27"; rm -rf "$SHIM"
# T27e (verify r7): a hold that cannot be removed (here a folder in its place) is no sync done — the sync says so and exits 1
mkdir -p "$HOLD27"
run "$W/p1-task" main_sync.sh run
[ $RC = 1 ] && [[ "$OUT" == *"the hold could not be removed"* ]] && [[ "$OUT" != *"SYNC DONE"* ]] \
  && ok "T27e a hold that cannot be removed: «the hold could not be removed», exit 1, never SYNC DONE" || ko T27e "$(show)"
rm -rf "$HOLD27"

# ---- T2b: the next sprint's name made elsewhere after next_branch.sh's name check, at main's previous tip — a post-checkout hook pushes
# it when the script switches to main, before its push reads origin. The push creates nothing and moves nothing: refused, origin's
# sprint/03 still at the tip it was made at, never fast-forwarded to main's. Last, so that main's new commit touches no other case.
Z="$W/z"; clone "$Z" && printf 'main moves for T2b\n' > "$Z/t2b.txt" && git -C "$Z" add t2b.txt && git -C "$Z" commit -q -m "main moves for T2b" && git -C "$Z" push -q origin main \
  || ko "T2b setup" "origin's main could not move"
older=$(git -C "$O" rev-parse 'refs/heads/main~1')
printf '#!/bin/bash\n[ -z "$KIT_IN_HOOK" ] || exit 0\nKIT_IN_HOOK=1 git push -q origin %s:refs/heads/sprint/03 >/dev/null 2>&1\nexit 0\n' "$older" > "$M1/.git/hooks/post-checkout"; chmod +x "$M1/.git/hooks/post-checkout"
XENV=(KIT_ROLE=lead); run "$M1" next_branch.sh 3
[ $RC = 1 ] && [[ "$OUT" == *"push refused"* ]] && last_is_exit && [ "$(git -C "$O" rev-parse refs/heads/sprint/03)" = "$older" ] \
  && ok "T2b sprint/03 made elsewhere during next_branch.sh's push: push refused, exit 1, origin's sprint/03 still at the tip it was made at — never moved by this push" \
  || ko T2b "$(show) origin's sprint/03 $(git -C "$O" rev-parse refs/heads/sprint/03 2>/dev/null), made at $older"
rm -f "$M1/.git/hooks/post-checkout"

exit $failed

#!/bin/bash
# task_branch.sh <work item id> <slug> — a task's branch (CLAUDE.md «Delivery», a work item): the lead or a developer starts a task from
# the sprint's branch. KIT_ROLE (lead or developer, set once per PC) must be set. Boards `task <id>` says whether the item is the
# token owner's, open, and in which Sprint NN and of which type; the branch is bugfix/<id>-<slug> for a Bug, feature/<id>-<slug> for
# anything else, cut from the fetched origin/sprint/NN, pushed at once, empty, as a new ref — never forced — with git config
# branch.<b>.kitTask=<id> and branch.<b>.kitSprint=NN recorded, and the remote tip verified equal to origin/sprint/NN. One branch per
# item: a second one for the same id is refused, and a recheck after the push reports two made at the same moment from two PCs (nothing
# is deleted). The push sends the branch alone and only creates, never updates (R6; common.sh's push_new_ref): the exact name made on
# another PC after the name check is left as it was and reported «taken». Prints one result line, then «exit=<code>»:
#   0 «verify ok <sha> <branch>»
#   1 «delivery busy», «git operation in progress», «commit first», «refused: <id> is not assigned to you» / «is in no Sprint NN» /
#     «is closed», «fetch failed», «remote name check failed», «taken: <branch>» (with «(made elsewhere while this push
#     ran; its tip is now <sha>)» when it appeared during the push), «refused: <id> already has <branch>», «switch failed», «push refused»
#     (no remote tip), «verify failed», «refused: two branches for <id>: <names>»
#   2 usage, «refused: set KIT_ROLE to lead or developer», «refused: the slug is two to five lower-case words»
# a work item: a lead's run asks `task <id> --take` (an open item assigned to the lead and put in the current sprint first) and prints its took line.
source "$(dirname "${BASH_SOURCE[0]}")/common.sh"
set -u
USAGE="usage: task_branch.sh <work item id> <slug>  (env: KIT_ROLE lead|developer; KIT_LANES, optional)"
DELIVERY_ANY_BRANCH=1
delivery_begin task_branch.sh "$USAGE" "$#" 2
id="${1:-}"; slug="${2:-}"
[[ "$id" =~ ^[1-9][0-9]{0,8}$ ]] && [ -n "$slug" ] || { echo "$USAGE" >&2; exit 2; }
# the slug is checked once, by branch_kind on the name it makes (a Bug's bugfix/ and anything else's feature/ take the same slug)
[ "$(branch_kind "feature/$id-$slug" 2>/dev/null)" = "task $id feature" ] || { echo "refused: the slug is two to five lower-case words"; exit 2; }
team_role >/dev/null || { echo "refused: set KIT_ROLE to lead or developer"; exit 2; }
[ -z "$(git status --porcelain)" ] || { echo "commit first"; exit 1; }

# the item: Boards task prints «<id>, a tab, the type, a tab, NN» for an item that is the token owner's, open and in a Sprint NN
errs=$(mktemp) || exit 1
take=(); [ "$(team_role)" = lead ] && take=(--take)
answer=$(boards_run task "$id" "${take[@]}" 2>"$errs"); rc=$?
# the reason of a refusal is its first line but the address file's warning (BoardsAddressFile), which a take may write before it
why=$(tr -d '\r' <"$errs" | grep . | grep -v '^the address file .* was not written (' | head -n 1); took=$(tr -d '\r' <"$errs" | grep -m 1 '^took '); rm -f "$errs"
if [ "$rc" = 1 ] && [ -n "$why" ]; then echo "refused: $id is $why"; exit 1; fi
[ "$rc" = 0 ] || { echo "refused: Boards task $id failed (exit $rc)"; exit 1; }
# the lead's take says what it wrote in one line on the error output, printed as it is — after the address file's warning, when one came first
[ -z "$took" ] || echo "$took"
IFS=$'\t' read -r got_id type sprint <<<"${answer//$'\r'/}"
[ "$got_id" = "$id" ] && is_sprint_number "$sprint" || { echo "refused: Boards task $id answered «$answer»"; exit 1; }
[ "$type" = Bug ] && kind=bugfix || kind=feature
new="$kind/$id-$slug"

base=$(fetch_ids "sprint/$sprint") || { echo "fetch failed"; exit 1; }
# one branch per item: the names origin holds for the id, by git's own pattern match on the whole ref
others() {
  local out; out=$(git ls-remote --heads origin "refs/heads/feature/$id-*" "refs/heads/bugfix/$id-*" 2>/dev/null) || return 1
  cut -f2 <<<"$out" | sed 's#^refs/heads/##' | grep . | LC_ALL=C sort
  return 0
}
held=$(others) || { echo "remote name check failed"; exit 1; }
if grep -qxF "$new" <<<"$held"; then echo "taken: $new"; exit 1; fi
if [ -n "$held" ]; then echo "refused: $id already has $(head -n 1 <<<"$held")"; exit 1; fi
! git show-ref --verify -q "refs/heads/$new" || { echo "taken: $new"; exit 1; }

back() { [ -z "$BRANCH" ] || git switch -q --no-overwrite-ignore "$BRANCH" >/dev/null 2>&1; }
git switch -q --no-track -c "$new" "$base" >/dev/null 2>&1 || { echo "switch failed"; exit 1; }
[ "$(git rev-parse HEAD)" = "$base" ] || { back; echo "verify failed"; exit 1; }
git config "branch.$new.kitTask" "$id" && git config "branch.$new.kitSprint" "$sprint" || { back; echo "switch failed"; exit 1; }
pushed=$(push_new_ref "refs/heads/$new"); rc=$?
tip() { git ls-remote origin "refs/heads/$new" 2>/dev/null | cut -f1; }
if [ "$rc" != 0 ] || ! push_created_new_ref "refs/heads/$new" <<<"$pushed"; then
  # the name was made elsewhere between the check above and this push: the create-only test refused the push (made before the push read
  # origin's refs), or origin refused the create (made after); either way it is not this run's branch, and its tip is as it was made
  now=$(tip); [ -z "$now" ] || { echo "taken: $new (made elsewhere while this push ran; its tip is now $now)"; exit 1; }
  echo "push refused; remote tip: none local: $base"; exit 1
fi
[ "$(tip)" = "$base" ] || { echo "verify failed"; exit 1; }
held=$(others) || { echo "remote name check failed"; exit 1; }
[ "$(grep -c . <<<"$held")" = 1 ] || { echo "refused: two branches for $id: $(tr '\n' ' ' <<<"$held" | sed 's/ $//')"; exit 1; }
echo "verify ok $base $new"

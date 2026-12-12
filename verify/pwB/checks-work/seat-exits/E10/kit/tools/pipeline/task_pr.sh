#!/bin/bash
# task_pr.sh <work item id> — a task's pull request into its sprint (CLAUDE.md «Delivery», Azure 2597), run on the task branch whose
# git config branch.<b>.bayanTask is <id>. The branch is the id's own and its tree has a passing CHECK: <work folder>/task-<id>/
# check-<tree id>.txt holds the lines «tree=<tree id>» and «result=PASS» (written by the job that ran CHECK, from its own results), and
# origin's sprint/NN, fetched then, is in its head — CHECK ran with the sprint merged in (verify r6).
# <work folder>/task-<id>/pr-title.txt (starting «AB#<id> ») and pr-description.md (every «## » heading of
# docs/pull_request_template.md, and «AB#<id>») are the pull request's text. The branch is pushed alone (never forced, no tag, the remote tip
# verified), ipush-pr.py opens the pull request into sprint/NN with the work item linked — or finds the active one — and then
# Bayan.Boards moves the item to the review column. A failed pull request moves nothing; a pull request made with the board command
# failing is reported with that command's exit, and a run again finds the pull request and retries the board. BAYAN_DRY_RUN=1 pushes
# nothing, writes nothing to Azure and moves no column: it prints what would be sent. One result line, then «exit=<code>»:
#   0 the PR line («CREATED <pr> <link>», «REUSED <pr> <link>», or «DRY-RUN push …» and «DRY-RUN POST pullrequests» with the body)
#   1 «delivery busy», «git operation in progress», «commit first», «refused: no passing CHECK for tree <id>», «refused: origin/sprint/NN could not be read»,
#     «refused: origin/sprint/NN has moved past <branch> — run main_sync.sh run, then CHECK», «refused: <file> is
#     missing», «refused: the description lacks <HEADING>», «refused: the description is <n> characters; Azure takes at most 4000 …»
#     (ipush-pr.py check-description, Azure 3249 — asked before the push), «push refused», «verify failed», the helper's own exit, the board command's
#   2 usage, «refused: <branch> is not the branch of <id>» (any branch that is not that id's task branch, a developer's PC included),
#     «refused: <branch> has no sprint recorded …»
source "$(dirname "${BASH_SOURCE[0]}")/common.sh"
set -u
USAGE="usage: task_pr.sh <work item id>  (env: BAYAN_DRY_RUN=1, BAYAN_LANES, optional)"
# any branch is let through delivery_begin, so that one of another kind meets the sentence below (A18) — a developer's PC included
DELIVERY_ANY_BRANCH=1
delivery_begin task_pr.sh "$USAGE" "$#" 1
id="${1:-}"; [[ "$id" =~ ^[1-9][0-9]{0,8}$ ]] || { echo "$USAGE" >&2; exit 2; }
# the branch is the id's own: its name, its recorded task and a recorded sprint agree (a branch renamed or copied by hand is refused)
read -r kind named_id _ <<<"$(branch_kind "$BRANCH")"
[ "${kind:-}" = task ] && [ "$named_id" = "$id" ] && [ "$(git config --get "branch.$BRANCH.bayanTask" | tr -d '\r')" = "$id" ] || { echo "refused: ${BRANCH:-a detached HEAD} is not the branch of $id"; exit 2; }
sprint=$(sprint_of_branch "$BRANCH") || { echo "refused: $BRANCH has no sprint recorded (git config branch.$BRANCH.bayanSprint)"; exit 2; }
[ -z "$(git status --porcelain)" ] || { echo "commit first"; exit 1; }

need_work
# the commit read once here is the one checked, compared and pushed (verify r7): a head that moves later is never what is sent
task_dir="$WORK_DIR/task-$id"; head=$(git rev-parse HEAD); tree=$(git rev-parse "$head^{tree}")
record="$task_dir/check-$tree.txt"
{ [ -f "$record" ] && tr -d '\r' <"$record" | grep -qxF "tree=$tree" && tr -d '\r' <"$record" | grep -qxF "result=PASS"; } || { echo "refused: no passing CHECK for tree $tree"; exit 1; }
# CHECK passed with the sprint merged in (the Delivery rule): the sprint's tip on origin, read now, is in this head — else a CHECK that
# passed before the sprint moved would open the pull request (verify r6)
# (verify r7) the tip compared is the one the fetch reported (common.sh's fetch_ids), never the tracking ref read again
tip=$(fetch_ids "sprint/$sprint") || { echo "refused: origin/sprint/$sprint could not be read"; exit 1; }
git merge-base --is-ancestor "$tip" "$head" \
  || { echo "refused: origin/sprint/$sprint has moved past $BRANCH — run main_sync.sh run, then CHECK"; exit 1; }
title_file="$task_dir/pr-title.txt"; description_file="$task_dir/pr-description.md"; template="$REPO_DIR/docs/pull_request_template.md"
for f in "$title_file" "$description_file" "$template"; do [ -f "$f" ] || { echo "refused: $f is missing"; exit 1; }; done
case "$(head -n 1 "$title_file" | tr -d '\r')" in "AB#$id "?*) ;; *) echo "refused: the title does not start with «AB#$id »"; exit 1 ;; esac
grep -qE "AB#$id([^0-9]|$)" "$description_file" || { echo "refused: the description lacks AB#$id"; exit 1; }   # AB#99990 is not AB#9999
while IFS= read -r heading; do
  grep -qxF "$heading" < <(tr -d '\r' <"$description_file") || { echo "refused: the description lacks ${heading#\#\# }"; exit 1; }
done < <(tr -d '\r' <"$template" | grep '^## ')
# Azure 3249: the description's length, as Azure counts it, before anything is sent — a refusal after the push left the branch on origin
# with no pull request
said=$(python -I "$REPO_DIR/.claude/skills/ipush-to-main-branches/ipush-pr.py" check-description "$description_file" 2>&1) \
  || { echo "${said:-refused: the length of the description could not be checked}"; exit 1; }

dry=""; [ "${BAYAN_DRY_RUN:-}" != 1 ] || dry="--dry-run"
if [ -n "$dry" ]; then
  echo "DRY-RUN push origin $BRANCH"
else
  # the branch alone: --no-follow-tags, so a push.followTags of the checkout or the user sends no tag with it
  git push -q --no-follow-tags -u origin "$head:refs/heads/$BRANCH" >/dev/null 2>&1 || { echo "push refused"; exit 1; }
  [ "$(git ls-remote origin "refs/heads/$BRANCH" 2>/dev/null | cut -f1)" = "$head" ] || { echo "verify failed"; exit 1; }
fi
python -I "$REPO_DIR/.claude/skills/ipush-to-main-branches/ipush-pr.py" task "$BRANCH" "sprint/$sprint" "$id" "$title_file" "$description_file" $dry; rc=$?
[ "$rc" = 0 ] || exit "$rc"
if [ -n "$dry" ]; then echo "board: column not moved (BAYAN_DRY_RUN=1)"; exit 0; fi
boards_run column "$id" review >&2; rc=$?
[ "$rc" = 0 ] || { echo "the board column of $id was not moved: Bayan.Boards column exit $rc; run task_pr.sh again" >&2; exit "$rc"; }
exit 0

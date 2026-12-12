#!/bin/bash
# merge_main_in.sh — the merge of /ipush-to-main-branches (CLAUDE.md «Delivery», a work item): Haiku runs it on the CR branch, after the
# commit. It fetches origin's main and the CR branch's own ref, refuses when origin's CR branch is ahead, and merges origin/main
# in with the message «Merge origin/main into <branch>» — both by the ids that fetch reported (common.sh's fetch_ids).
# The merge is Git's own, so a conflict stays in the tree for Claude, except
# on a protected path (common.sh's PROTECTED), which is never resolved by hand: the merge is aborted. Prints one result line, then
# «exit=<code>»:
#   0 «already up to date», «fast-forward <sha>», «merged <sha>»
#   1 «delivery busy», «git operation in progress», «commit first» (a dirty tree), «remote branch missing», «fetch failed»,
#     «origin ahead: <k>», «merge failed» (no unmerged path: an ignored file in the way, say; any merge this call started is aborted)
#   2 usage, «refused: <branch>» (not CRs/CR-<n> or sprint/NN), «refused: the lead's step» (a task branch)
#   3 «conflicts: <paths>» — the merge left in progress for Claude
#   4 «protected: <paths>» — the merge aborted
source "$(dirname "${BASH_SOURCE[0]}")/common.sh"
set -u
USAGE="usage: merge_main_in.sh  (no argument; env: KIT_LANES, optional)"
delivery_begin merge_main_in.sh "$USAGE" "$#" 0
[ "$BRANCH_KIND" != task ] || { echo "refused: the lead's step"; exit 2; }   # a task branch is brought up to its sprint by main_sync.sh
[ -z "$(git status --porcelain)" ] || { echo "commit first"; exit 1; }
git ls-remote --exit-code --refs origin "refs/heads/$BRANCH" >/dev/null 2>&1; rc=$?
[ "$rc" != 2 ] || { echo "remote branch missing"; exit 1; }
[ "$rc" = 0 ] && ids=$(fetch_ids main "$BRANCH") || { echo "fetch failed"; exit 1; }
{ read -r main_id; read -r branch_id; } <<<"$ids"
ahead=$(git rev-list --count "HEAD..$branch_id")
[ "$ahead" = 0 ] || { echo "origin ahead: $ahead"; exit 1; }
git merge-base --is-ancestor "$main_id" HEAD && { echo "already up to date"; exit 0; }
git merge-base --is-ancestor HEAD "$main_id" && how="fast-forward" || how="merged"
# --ff wins over a merge.ff=false in the user's config, so a merge reported as a fast-forward is one
if git merge --ff --no-edit --no-overwrite-ignore -m "Merge origin/main into $BRANCH" "$main_id" >/dev/null 2>&1; then
  echo "$how $(git rev-parse HEAD)"; exit 0
fi
# the names are read NUL-delimited and tested as they are, before any message is made of them (core.quotePath would change them)
conflicted=(); bad=()
while IFS= read -r -d '' p; do conflicted+=("$p"); if protected "$p"; then bad+=("$p"); fi; done < <(git diff --name-only --diff-filter=U -z)
if [ ${#bad[@]} -gt 0 ]; then git merge --abort; echo "protected: ${bad[*]}"; exit 4; fi
[ ${#conflicted[@]} -eq 0 ] || { echo "conflicts: ${conflicted[*]}"; exit 3; }
[ ! -e "$(git rev-parse --git-path MERGE_HEAD)" ] || git merge --abort
echo "merge failed"; exit 1

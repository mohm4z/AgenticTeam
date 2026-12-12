#!/bin/bash
# next_branch.sh <next number> — the next branch's git work (CLAUDE.md «Delivery», a work item): Haiku runs it on CRs/CR-<n> (the next is sprint/01 alone) or
# on sprint/NN (the next is sprint/NN+1, up to sprint/999) once the lead has completed the pull requests, with <next number> the
# new sprint's number; branch_cut.sh follows. It fast-forwards local main to origin/main, makes the new branch from it and pushes it at once, empty, as a new ref and alone — never forced, never an update of a ref that already exists, even one made after the name check (common.sh's push_new_ref) — and
# verifies the remote tip equals the fetched origin/main. Prints one result line, then «exit=<code>»:
#   0 «verify ok <sha>»
#   1 «delivery busy», «git operation in progress», «commit first», «fetch failed», «main cannot fast-forward», «remote name check
#     failed», «taken: <branch>», «main fast-forward failed», «switch failed», «verify failed», «push refused» (the remote tip as found
#     follows); every refusal before the push leaves the CR branch checked out and no new branch, locally or on origin
#   2 usage, «refused: <branch>», «refused: the lead's step» (a task branch), or a number that is not the next one
source "$(dirname "${BASH_SOURCE[0]}")/common.sh"
set -u
USAGE="usage: next_branch.sh <next number>  (env: KIT_LANES, optional)"
delivery_begin next_branch.sh "$USAGE" "$#" 1
m="${1:-}"; [[ "$m" =~ ^[0-9]+$ ]] || { echo "$USAGE" >&2; exit 2; }
# the lead's step: a developer's task branch never makes the next branch (the developer's PC is refused earlier, the lead's own PC here)
[ "$BRANCH_KIND" != task ] || { echo "refused: the lead's step"; exit 2; }
# bash arithmetic wraps past 2^63 - 1 (2^64 + 8 would read as 8), so a number of more than 18 digits, leading zeros aside, is refused
# before any arithmetic: no sprint is that far from the current one
[[ "$m" =~ ^0*[0-9]{1,18}$ ]] || { echo "refused: $m is not the next branch of $BRANCH"; exit 2; }
m=$(( 10#$m ))
# CRs/the change request is the last CR branch (the lead, 2026-12-03): a CR branch is followed by sprint/01 alone, a sprint by the next sprint
if [ "$BRANCH_KIND" = cr ]; then
  [ "$m" = 1 ] || { echo "refused: $m is not the next branch of $BRANCH (sprint/01)"; exit 2; }
else
  cur="${BRANCH#sprint/}"
  [ "$m" = $(( 10#$cur + 1 )) ] || { echo "refused: $m is not $BRANCH + 1"; exit 2; }
  [ "$m" -le 999 ] || { echo "refused: $BRANCH is the last"; exit 2; }
fi
printf -v new 'sprint/%02d' "$m"
[ -z "$(git status --porcelain)" ] || { echo "commit first"; exit 1; }
target=$(fetch_ids main) || { echo "fetch failed"; exit 1; }
if git show-ref --verify -q refs/heads/main; then
  git merge-base --is-ancestor refs/heads/main "$target" || { echo "main cannot fast-forward"; exit 1; }
fi
git ls-remote --exit-code origin "refs/heads/$new" >/dev/null 2>&1; rc=$?
[ "$rc" != 0 ] || { echo "taken: $new"; exit 1; }
[ "$rc" = 2 ] || { echo "remote name check failed"; exit 1; }
# --no-overwrite-ignore: a switch, like the merges, refuses rather than overwrite an ignored local file a branch tracks
back() { git switch -q --no-overwrite-ignore "$BRANCH" >/dev/null 2>&1; }
git switch -q --no-overwrite-ignore main >/dev/null 2>&1 || { echo "switch failed"; exit 1; }
git merge -q --ff-only --no-overwrite-ignore "$target" >/dev/null 2>&1 || { back; echo "main fast-forward failed"; exit 1; }
[ "$(git rev-parse HEAD)" = "$target" ] || { back; echo "verify failed"; exit 1; }
git switch -q -c "$new" main >/dev/null 2>&1 || { back; echo "switch failed"; exit 1; }
pushed=$(push_new_ref "refs/heads/$new"); rc=$?
tip() { git ls-remote origin "refs/heads/$new" 2>/dev/null | cut -f1; }
if [ "$rc" != 0 ] || ! push_created_new_ref "refs/heads/$new" <<<"$pushed"; then echo "push refused; remote tip: $(tip) local: $target"; exit 1; fi
[ "$(tip)" = "$target" ] || { echo "verify failed"; exit 1; }
echo "verify ok $target"

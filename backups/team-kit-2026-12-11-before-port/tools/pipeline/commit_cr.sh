#!/bin/bash
# commit_cr.sh <message file> <paths file> — the commit of /ipush-to-main-branches (CLAUDE.md «Delivery», a work item): Haiku runs it from the
# two files Claude wrote. It commits exactly the listed paths on the CR branch and nothing else; it never stages by directory, by
# pattern or by «-A», and it leaves the index as empty as it found it when anything fails. Prints one result line, then «exit=<code>»:
#   0 «commit <sha> paths <k>», or «nothing to commit» (an empty list)
#   1 «delivery busy», «git operation in progress», «already staged: …», «no change at <path>», «staging failed», «staged set differs»,
#     «commit failed», «index cleanup failed: …»
#   2 usage, a missing file, «refused: <branch>» (not CRs/CR-<n>, sprint/NN or a task branch; a developer's PC: any but a task branch), «refused path: <line>»
# Each line of the paths file is one literal repository-relative file path that `git status` shows changed.
source "$(dirname "${BASH_SOURCE[0]}")/common.sh"
set -u
USAGE="usage: commit_cr.sh <message file> <paths file>  (env: KIT_LANES, optional)"
abs() { local d; d=$(cd "$(dirname "$1")" 2>/dev/null && pwd) && echo "$d/$(basename "$1")"; }
MSG=$(abs "${1:-}"); LIST=$(abs "${2:-}")
delivery_begin commit_cr.sh "$USAGE" "$#" 2
[ -f "$MSG" ] && [ -f "$LIST" ] || { echo "$USAGE" >&2; exit 2; }
mapfile -t paths < <(tr -d '\r' < "$LIST" | sed '/^[[:space:]]*$/d')
# refused before anything is staged: a directory or a pathspec would stage more than the list says
for p in "${paths[@]}"; do
  case "$p" in .|-A|--all|-*|:*|/*|*'*'*|*'?'*|..|../*|*/../*|*/..|*/) echo "refused path: $p"; exit 2;; esac
  [ ! -d "$p" ] || { echo "refused path: $p"; exit 2; }
done
staged=$(git diff --cached --name-only --no-renames | tr '\n' ' ')
[ -z "$staged" ] || { echo "already staged: $staged"; exit 1; }
[ ${#paths[@]} -gt 0 ] || { echo "nothing to commit"; exit 0; }
changed=$(mktemp); pathspec="$(git rev-parse --git-dir)/commit_cr.pathspec"
trap 'rc=$?; rm -f "$changed" "$pathspec"; release_locks; echo "exit=$rc"' EXIT
# the paths go to git through a NUL-separated file, never the command line: Windows refuses a long one (978 paths, the change request)
printf '%s\0' "${paths[@]}" > "$pathspec"
git -c core.quotePath=false status --porcelain=v1 -z --untracked-files=all --no-renames | tr '\0' '\n' | cut -c4- > "$changed"
for p in "${paths[@]}"; do
  LC_ALL=C grep -qxF -- "$p" "$changed" || { echo "no change at $p"; exit 1; }
done
want=$(printf '%s\n' "${paths[@]}" | LC_ALL=C sort -u); k=$(wc -l <<<"$want" | tr -d ' ')
# the index was empty when this began, so a reset of the listed paths puts it back; the working tree is never touched
unstage() {
  git --literal-pathspecs reset -q --pathspec-from-file="$pathspec" --pathspec-file-nul HEAD >/dev/null 2>&1; local left; left=$(git diff --cached --name-only --no-renames | tr '\n' ' ')
  [ -z "$left" ] || { echo "index cleanup failed: $left"; exit 1; }
}
git -c core.quotePath=false --literal-pathspecs add --pathspec-from-file="$pathspec" --pathspec-file-nul || { unstage; echo "staging failed"; exit 1; }
have=$(git diff --cached --name-only --no-renames -z | tr '\0' '\n' | LC_ALL=C sort)
[ "$have" = "$want" ] || { unstage; echo "staged set differs"; exit 1; }
git commit -q -F "$MSG" || { unstage; echo "commit failed"; exit 1; }
echo "commit $(git rev-parse HEAD) paths $k"

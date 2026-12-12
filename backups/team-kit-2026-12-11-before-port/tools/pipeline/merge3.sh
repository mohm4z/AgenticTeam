#!/bin/bash
# merge3.sh <worktree> <ours-tree> <patch> <file>... — stage «merge-in-gate» and «merge-to-my-local-branch» (a patch, not a lane worktree), run by Haiku from Claude's brief.
# A true 3-way merge per file with every side read through git (so LF, no CRLF-vs-LF whole-file conflicts): base = HEAD:file,
# ours = <ours-tree>:file (a write-tree of the worktree taken before the patch), theirs = (HEAD + patch):file. Writes the
# result over the worktree file through merge_file of common.sh (written as the worktree's checkout writes it; every
# .gitattributes named goes first, a parent's before a nested one's). Temporary files go beside
# the patch. Exits 1 on a conflict; a git merge-file that could not run is no conflict — the file is left as it was and the
# script ends at once with merge-file's own code (128 or more). A file that could not be written is no merged file: «write
# failed: <file>», and the script ends at once with 128.
source "$(dirname "${BASH_SOURCE[0]}")/common.sh"
[ $# -ge 4 ] || { echo "usage: merge3.sh <worktree> <ours-tree> <patch> <file>..." >&2; exit 2; }
W="$1"; OURS="$2"; P="$(cd "$(dirname "$3")" && pwd)/$(basename "$3")"; shift 3; S="$(dirname "$P")"; cd "$W" || exit 1; W="$PWD"
export GIT_INDEX_FILE="$S/idx-m3-$$"; git read-tree HEAD && git apply --cached "$P" || { echo "patch does not apply to HEAD"; exit 1; }
T1=$(git write-tree); unset GIT_INDEX_FILE; rm -f "$S/idx-m3-$$"
CONF=0
mapfile -t files < <(printf '%s\n' "$@" | attributes_first)
for f in "${files[@]}"; do
  git show "HEAD:$f" > "$S/m3-base.tmp"; git show "$OURS:$f" > "$S/m3-ours.tmp"; git show "$T1:$f" > "$S/m3-theirs.tmp"
  merge_file "$S/m3-ours.tmp" "$S/m3-base.tmp" "$S/m3-theirs.tmp" "$f" checkout "$S/m3-out.tmp" "$W" "$f"; n=$?
  if [ $n -ge 128 ]; then rm -f "$S"/m3-*.tmp; exit $n; fi
  if [ $n = 0 ]; then echo "  merged: $f"; else echo "  CONFLICT ($n): $f"; grep -n '^<<<<<<< \|^=======$\|^>>>>>>> ' "$f" | head -30; CONF=$((CONF+n)); fi
done
rm -f "$S"/m3-*.tmp
echo "conflicts: $CONF"; exit $(( CONF > 0 ))

#!/bin/bash
# lane_vitest.sh <work folder> <lane n> [--dry-run] — a lane's client run (Lane 792, a work item part P2): only the vitest files the
# lane's own change reaches. The lane's own change is its worktree against <work folder>/L<n>/baseline.tree (the tree the lane was
# cut with), never `git status` or `vitest --changed`: the gate's uncommitted snapshot is in the lane's tree and is not the lane's.
# Mode whole (vitest run, every file): a config, package or test-setup file changed, a client file was deleted or renamed away, the
# baseline is not a tree, or a discovery failed — never a silent «none». Mode none: no file under frontend/project-web changed — no
# vitest starts. Mode related: `vitest related` on the changed client paths plus every test file that may read source files from
# disk (grep, so a new guard is picked up). CHECK keeps the whole suite and the gate runs test_select.py's selection; this script is the lane's only.
# Prints «lane-vitest: mode=<mode> reason=<reason> files=<k>», each selected path (shell-quoted), runs vitest through the lane's
# wrapper config (the packages are the primary checkout's, by junction — LB10) and ends with «exit=<vitest's exit>». --dry-run runs
# nothing and ends «exit=0».
source "$(dirname "${BASH_SOURCE[0]}")/common.sh"
[ $# -eq 2 ] || { [ $# -eq 3 ] && [ "$3" = "--dry-run" ]; } \
  || { echo "usage: lane_vitest.sh <work folder> <lane number> [--dry-run]" >&2; exit 2; }
WORK="$1"; N="$2"; DRY=0; [ "${3:-}" = "--dry-run" ] && DRY=1
LANES=$(lanes_dir) || exit 2
L="$LANES/L$N"; [ -d "$L" ] || { echo "no lane $L" >&2; exit 2; }
CLIENT="frontend/project-web"; CONFIG="$WORK/l$N.vitest.config.mts"
TMP=$(mktemp -d) || exit 2; trap 'rm -rf "$TMP"' EXIT

finish() { # mode reason — print the first line and the selected paths, then run or stop
  local mode="$1" reason="$2" p rc=0
  echo "lane-vitest: mode=$mode reason=$reason files=${#SELECTED[@]}"
  for p in "${SELECTED[@]}"; do printf '%q\n' "$p"; done
  if [ "$DRY" = 1 ] || [ "$mode" = none ]; then echo "exit=0"; exit 0; fi
  local args=()
  if [ "$mode" = related ]; then
    for p in "${SELECTED[@]}"; do case "$p" in -*) args+=("./$p");; *) args+=("$p");; esac; done
    (cd "$L/$CLIENT" && npx --no-install vitest related "${args[@]}" --run --config "$CONFIG" --maxWorkers=4); rc=$?
  else
    (cd "$L/$CLIENT" && npx --no-install vitest run --config "$CONFIG" --maxWorkers=4); rc=$?
  fi
  echo "exit=$rc"; exit "$rc"
}
SELECTED=()

BASE=$({ tr -d '\r\n' < "$WORK/L$N/baseline.tree"; } 2>/dev/null)
if ! [[ "$BASE" =~ ^([0-9a-f]{40}|[0-9a-f]{64})$ ]] || [ "$(git -C "$L" cat-file -t "$BASE" 2>/dev/null)" != tree ]; then
  finish whole invalid-baseline
fi

git -C "$L" diff --no-renames --name-only -z "$BASE" -- > "$TMP/diff" 2>/dev/null \
  && git -C "$L" ls-files --others --exclude-standard -z > "$TMP/untracked" 2>/dev/null \
  || finish whole change-discovery-failed
# A path the worktree holds byte for byte as the baseline tree does is the gate's snapshot, not the lane's change: cut_lane.sh
# applies the gate's new files without the index, so `git diff <tree>` lists them and `ls-files --others` too.
baseline_copy() { [ -f "$L/$1" ] && [ "$(git -C "$L" rev-parse --verify -q "$BASE:$1" 2>/dev/null)" = "$(git -C "$L" hash-object -- "$1" 2>/dev/null)" ]; }
declare -A SEEN=()
CHANGED=()
while IFS= read -r -d '' p; do
  [ -n "${SEEN[$p]+x}" ] && continue; SEEN[$p]=1
  case "$p" in "$CLIENT"/*) ;; *) continue;; esac
  baseline_copy "$p" && continue
  CHANGED+=("${p#"$CLIENT"/}")
done < <(cat "$TMP/diff" "$TMP/untracked")

[ ${#CHANGED[@]} -gt 0 ] || finish none no-client-file
for p in "${CHANGED[@]}"; do
  [ -e "$L/$CLIENT/$p" ] || finish whole deleted-file
  case "$p" in
    */*) [ "$p" = src/ll150.test-setup.ts ] && finish whole config-or-package-file;;
    vite*.config.ts|package.json|package-lock.json|tsconfig*.json) finish whole config-or-package-file;;
  esac
done

# common.sh's client_readers: a test file that reads files from disk may guard a file the lane did not touch; no static rule finds
# every indirect read, the gate's whole run catches the rest (AC4). A failed discovery drops the partial list for the whole run.
client_readers "$L/$CLIENT" "$TMP/readers" || finish whole reader-discovery-failed
declare -A TAKEN=()
for p in "${CHANGED[@]}"; do TAKEN[$p]=1; SELECTED+=("$p"); done
while IFS= read -r -d '' p; do
  [ -n "${TAKEN[$p]+x}" ] && continue; TAKEN[$p]=1; SELECTED+=("$p")
done < "$TMP/readers"
finish related client-files

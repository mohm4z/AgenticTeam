#!/bin/bash
# export_hunt_patches.sh <lane number>... — stage «hunt» (its input), run by Haiku from Claude's brief.
# Writes the diff of each finished lane for the hunters and for verify_port.py: the lane's baseline tree (cut_lane.sh's
# <work folder>/L<n>/baseline.tree) -> a snapshot of its final tree, renames detected, to <work folder>/L<n>.patch.
# Read-only on the worktrees (a temporary index only). Prints one line per lane: its file count.
source "$(dirname "${BASH_SOURCE[0]}")/common.sh"
[ $# -ge 1 ] || { echo "usage: export_hunt_patches.sh <lane number>...  (env: PIPELINE_WORK and BAYAN_LANES, both optional)" >&2; exit 2; }
need_work
LANES=$(lanes_dir) || exit 2
RC=0
for n in "$@"; do
  L="$LANES/L$n"; S="$WORK_DIR/L$n"
  BASE=$(cat "$S/baseline.tree" 2>/dev/null) || { echo "L$n: no $S/baseline.tree — not cut with cut_lane.sh"; RC=1; continue; }
  T=$(snapshot_tree "$L" "$S/idx-hp-$$") || { echo "L$n: snapshot failed"; RC=1; continue; }
  git -C "$L" diff --binary --no-textconv -M "$BASE" "$T" > "$WORK_DIR/L$n.patch"
  echo "L$n: $(grep -c '^diff --git' "$WORK_DIR/L$n.patch") files"
done
echo "exit=$RC"; exit $RC

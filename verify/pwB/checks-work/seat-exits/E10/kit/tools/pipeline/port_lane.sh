#!/bin/bash
# port_lane.sh <gate folder> <lane number> [baseline tree] — stage «merge-in-gate», run by port_locked.sh only, under the gate's
# merge lock, and only after the coder's final report (never while it runs). Run alone it is refused (exit 2): port_locked.sh
# names the lock it holds in MERGE_LOCK_HELD, and a fix round by hand goes through port_locked.sh with its third argument.
# Merges a lane cut from the gate's own tree (cut_lane.sh) through merge_trees of common.sh: for every path whose content
# differs between the lane's baseline tree and the lane's final tree, a true 3-way merge — base = the baseline tree, ours = a
# snapshot of the gate now, theirs = the lane's final tree — all read through git (no CRLF whole-file conflicts). New files are
# written, deleted files removed (and dropped from the gate's index), CRLF kept where the lane's file has it. Prints the
# conflicts and the files left holding conflict markers; exits 1 when there is a conflict. A git merge-file that could not run
# is no conflict, and a file that could not be written is no merged path: the merge stops there, «exit=1», and merged.tree is
# not written.
# Paths: the gate $LANES/<gate folder>, the lane $LANES/L<n>, the base from <work folder>/L<n>/baseline.tree unless given;
# the gate's snapshot is saved as <work folder>/L<n>/gate-snapshot-before-L<n>.tree, and the lane's tree this run merged
# («theirs») as <work folder>/L<n>/merged.tree, on every run that reached its end — the base of a later fix round's merge
# (port_locked.sh's third argument). Then check with verify_port.py.
source "$(dirname "${BASH_SOURCE[0]}")/common.sh"
[ $# -eq 2 ] || [ $# -eq 3 ] || { echo "usage: port_lane.sh <gate folder, e.g. GATE61> <lane number> [baseline tree — a fix round: the lane's merged.tree]  (env: PIPELINE_WORK and BAYAN_LANES, both optional)" >&2; exit 2; }
need_work
LANES=$(lanes_dir) || exit 2
[ "$MERGE_LOCK_HELD" = "$(merge_lock "$LANES" "$1")" ] && [ -d "$MERGE_LOCK_HELD" ] \
  || { echo "port_lane.sh runs under the gate's merge lock: bash port_locked.sh <gate folder> <lane number> [base tree]" >&2; exit 2; }
G="$LANES/$1"; L="$LANES/L$2"; S="$WORK_DIR/L$2"
BASE="${3:-$(cat "$S/baseline.tree" 2>/dev/null)}"
[ -n "$BASE" ] || { echo "no baseline tree: pass it, or keep $S/baseline.tree from cut_lane.sh"; exit 2; }
[ -d "$L" ] || { echo "no lane $L"; exit 1; }
[ -d "$G" ] || { echo "no gate $G"; exit 1; }
OURS=$(snapshot_tree "$G" "$S/idx-pl-$$-g") && THEIRS=$(snapshot_tree "$L" "$S/idx-pl-$$-l") || { echo "snapshot failed"; exit 1; }
echo "base $BASE  ours $OURS  theirs $THEIRS"; echo "$OURS" > "$S/gate-snapshot-before-L$2.tree"
merge_trees "$G" "$L" "$BASE" "$OURS" "$THEIRS" "$S" pl index || { echo "exit=1"; exit 1; }
echo "$THEIRS" > "$S/merged.tree"
echo "paths $MERGE_PATHS, conflicts $MERGE_CONFLICTS"; exit $(( MERGE_CONFLICTS > 0 ))

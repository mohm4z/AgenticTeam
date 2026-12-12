#!/bin/bash
# port_locked.sh <gate folder> <lane number> [base tree] — stage «merge-in-gate», a phase of a lane's run (lane-run.js),
# run by Haiku.
# Merges a finished lane into the gate, one lane at a time: takes the gate's merge lock (take_lock on merge_lock of common.sh —
# the lock a cut from this gate and a merge-to-my-local-branch of it take for their snapshot), waiting up to 60 minutes for another lane's
# merge-in-gate to finish, runs port_lane.sh under it (true 3-way, base = the lane's baseline tree), names the files it left
# holding conflict markers — tracked in the lane or new in it — and counts them, and releases the lock when it exits. The gate's
# snapshot before the merge is kept (<work folder>/L<n>/gate-snapshot-before-L<n>.tree) so a merge can be taken back.
# A fix round after the lane was merged passes the tree the gate already holds of it as [base tree], so only the round's own
# edits move: port_locked.sh <gate folder> <n> "$(cat <work folder>/L<n>/merged.tree)" (port_lane.sh writes merged.tree on
# every run that reached its end). Prints the merge's summary and «exit=<code>» (0 = merged clean).
# Azure 1429: before the lock the merge is admitted (common.sh's admit, <work folder>/L<n>/port.running while it runs) — under the
# main-branch sync's hold it waits up to 60 minutes more, then «exit=9».
source "$(dirname "${BASH_SOURCE[0]}")/common.sh"
[ $# -eq 2 ] || [ $# -eq 3 ] || { echo "usage: port_locked.sh <gate folder, e.g. GATE61> <lane number> [base tree — a fix round: the lane's merged.tree]  (env: PIPELINE_WORK and BAYAN_LANES, both optional)" >&2; exit 2; }
need_work
LANES=$(lanes_dir) || exit 2
S="$WORK_DIR/L$2"
BASE="${3:-$(cat "$S/baseline.tree" 2>/dev/null)}"
[ -n "$BASE" ] || { echo "no $S/baseline.tree — not cut with cut_lane.sh"; echo "exit=2"; exit 2; }
LOCK=$(merge_lock "$LANES" "$1")
# Azure 1429 (A1): a merge-in-gate is admitted work, before the gate's lock — a merge waiting for the main-branch sync never holds a
# lock the sync needs. Inside a lane's stage that admitted itself (MAIN_SYNC_ADMITTED) it is not asked again.
admit "$WORK_DIR" "$LANES" "$S/port.running" 180 || { echo "exit=9"; exit 9; }
take_lock "$LOCK" "Lane $2" 180 || { echo "lock not taken after 60 minutes (held by $(cat "$LOCK.owner" 2>/dev/null))"; echo "exit=9"; exit 9; }
OUT=$(MERGE_LOCK_HELD="$LOCK" bash "$PIPE_DIR/port_lane.sh" "$1" "$2" "$BASE" 2>&1); rc=$?
MARKED=$(grep '^  markers: ' <<<"$OUT")
grep -v '^  markers: ' <<<"$OUT" | tail -15
[ -z "$MARKED" ] || echo "$MARKED"
M=$(grep -c . <<<"$MARKED")
echo "conflict-marker files: $M"
echo "exit=$(( rc != 0 || M > 0 ))"

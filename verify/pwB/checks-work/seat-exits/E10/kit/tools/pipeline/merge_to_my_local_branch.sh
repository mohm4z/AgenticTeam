#!/bin/bash
# merge_to_my_local_branch.sh <gate folder> [base tree] — stage «merge-to-my-local-branch» (CLAUDE.md «The pipeline», the order), run by Haiku from
# Claude's brief on Mohammad's word, after the gate passed: the gate's tree into the checkout it was made from (common.sh's
# merge_destination: a developer's linked task checkout, or the primary checkout; in a sprint, GATE<id>'s task branch), three-way per file,
# through merge_trees of common.sh. For every path whose content differs between the gate's base tree and the gate's tree
# now: base = the base tree (what the gate was made from — <work folder>/<gate folder>/base.tree of make_gate.sh, unless
# given), ours = a snapshot of the primary checkout now, theirs = a snapshot of the gate — all read through git (no CRLF
# whole-file conflicts). New files are written, deleted files removed, CRLF kept where the gate's file has it; nothing is
# staged or committed. A file the gate deleted or moved that the checkout changed is kept and named «CONFLICT(modify/delete): <path>
# (the source moved it to <new path>)», and a file the checkout added in a folder the gate removed is named «CONFLICT(left in a folder
# the source removed): <path>» — each a conflict, so the run ends exit=1, never «conflicts 0» (Azure 3254).
# Two locks (merge_lock of common.sh), up to 15 minutes waited for each, not taken → «exit=9»: the primary checkout's, held
# until the script exits — one merge-to-my-local-branch at a time, and make_gate.sh never snapshots a checkout in the middle of one; and
# the gate's own, held for the two snapshots alone — a merge-in-gate (port_locked.sh) never has a part of its paths in them.
# The checkout's snapshot before the merge is saved as <work folder>/<gate folder>/main-snapshot-before.tree, so the merge
# can be taken back. Prints each conflict, the files left holding conflict markers, and «exit=<code>» (0 = merged clean). A
# git merge-file that could not run is no conflict, and a file that could not be written is no merged path: the merge stops
# there, «exit=1».
# The board's record (EH-70): once the primary checkout's lock is held, every <work folder>/*/merge-to-my-local-branch.running is a dead
# run's — no live one can hold that lock — so each is removed and this run writes <work folder>/<gate folder>/merge-to-my-local-branch.running
# (one line: its start, UTC ISO 8601); the EXIT trap removes it only when this run wrote it, before the locks are given back.
# Every run that reached the lock (exit 9 included: no marker then) appends one JSON line to <work folder>/MAIN.jsonl:
# {"at", "gate", "paths", "conflicts", "markers", "exit"} — paths, conflicts and markers 0 when the merge never started.
# A refusal of the arguments (exit 1 or 2) is no run and records nothing.
# Azure 1429: the marker is written through common.sh's admit — under the main-branch sync's hold the run waits up to 15 minutes
# for it, then «exit=9», with nothing merged.
# A schema change's migration is produced after this, in the primary checkout (CLAUDE.md «Database schema», rule 2).
source "$(dirname "${BASH_SOURCE[0]}")/common.sh"
[ $# -eq 1 ] || [ $# -eq 2 ] || { echo "usage: merge_to_my_local_branch.sh <gate folder, e.g. GATE66> [base tree — default: the gate's base.tree]  (env: PIPELINE_WORK and BAYAN_LANES, both optional)" >&2; exit 2; }
need_work
LANES=$(lanes_dir) || exit 2
L="$LANES/$1"; S="$WORK_DIR/$1"
[ -d "$L" ] || { echo "no gate $L"; exit 1; }
BASE="${2:-$(cat "$S/base.tree" 2>/dev/null)}"
[ -n "$BASE" ] || { echo "no base tree: pass it, or keep $S/base.tree from make_gate.sh"; exit 2; }
G=$(merge_destination "$L") || exit $?
MAIN_LOCK=$(merge_lock "$LANES" main); GATE_LOCK=$(merge_lock "$LANES" "$1")
RUNNING="$S/merge-to-my-local-branch.running"; MARKED=""; MERGE_PATHS=0; MERGE_CONFLICTS=0; MERGE_MARKERS=0
# record_run <exit code>: the run's line in MAIN.jsonl, then this run's marker removed, then every lock given back
record_run() {
  local bs='\' q='"' gate; gate="${GATE_NAME//"$bs"/"$bs$bs"}"; gate="${gate//"$q"/"$bs$q"}"
  printf '{"at": "%s", "gate": "%s", "paths": %d, "conflicts": %d, "markers": %d, "exit": %d}\n' \
    "$(date -u +%Y-%m-%dT%H:%M:%SZ)" "$gate" "$MERGE_PATHS" "$MERGE_CONFLICTS" "$MERGE_MARKERS" "$1" >> "$WORK_DIR/MAIN.jsonl"
  [ -z "$MARKED" ] || rm -f "$RUNNING"
  release_locks
}
GATE_NAME="$1"; trap 'record_run $?' EXIT; LOCKS_TRAP=set
take_lock "$MAIN_LOCK" "merge-to-my-local-branch $1" 45 || { echo "merge lock of main not taken after 15 minutes (held by $(cat "$MAIN_LOCK.owner" 2>/dev/null))"; echo "exit=9"; exit 9; }
mkdir -p "$S" || exit 1
rm -f "$WORK_DIR"/*/merge-to-my-local-branch.running
# Azure 1429 (A1): a merge-to-my-local-branch is admitted work — its marker is published only while no main-branch sync holds the lanes,
# or it waits up to 15 minutes, then «exit=9»; nothing is merged before the marker exists.
admit "$WORK_DIR" "$LANES" "$RUNNING" 45 || { echo "exit=9"; exit 9; }
MARKED=1
take_lock "$GATE_LOCK" "merge-to-my-local-branch $1 source" 45 || { echo "merge lock of $1 not taken after 15 minutes (held by $(cat "$GATE_LOCK.owner" 2>/dev/null))"; echo "exit=9"; exit 9; }
OURS=$(snapshot_tree "$G" "$S/idx-mm-$$-m") || { echo "snapshot of $G failed"; echo "exit=1"; exit 1; }
THEIRS=$(snapshot_tree "$L" "$S/idx-mm-$$-g"); rc=$?
release_lock "$GATE_LOCK"
[ $rc = 0 ] || { echo "snapshot of $L failed"; echo "exit=1"; exit 1; }
echo "base $BASE  ours $OURS  theirs $THEIRS"; echo "$OURS" > "$S/main-snapshot-before.tree"
merge_trees "$G" "$L" "$BASE" "$OURS" "$THEIRS" "$S" mm files || { echo "exit=1"; exit 1; }
echo "paths $MERGE_PATHS, conflicts $MERGE_CONFLICTS, conflict-marker files: $MERGE_MARKERS"
echo "exit=$(( MERGE_CONFLICTS > 0 || MERGE_MARKERS > 0 ))"; exit $(( MERGE_CONFLICTS > 0 || MERGE_MARKERS > 0 ))

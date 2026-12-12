#!/bin/bash
# cut_lane.sh <gate folder> <lane number> — the private-git step of a lane's run (lane-run.js; the script keeps its name), run by Haiku.
# Cuts lane <n> from the gate's current tree through cut_worktree of common.sh: a snapshot tree of the gate (HEAD + every
# uncommitted path, bin/ and node_modules/ left out, via a temporary index — the gate's own index is never touched), a detached
# worktree at the gate's HEAD, the snapshot applied on top as working-tree changes, and the snapshot's id saved as
# baseline.tree (port_lane.sh's base later). Paths: the gate is $LANES/<gate folder> (e.g. GATE61), the lane $LANES/L<n>, its
# scratch folder <work folder>/L<n> (baseline.tree, baseline.patch). LANES is BAYAN_LANES or <primary checkout>/../lanes.
# Then link_packages links the client's node_modules to the primary checkout's (a junction) and writes the vitest wrapper
# config to <work folder>/l<n>.vitest.config.mts. Prints the head, the baseline tree and the changed paths, then «exit=0».
# A rerun on a lane already cut — its folder exists and its baseline.tree names a tree — changes nothing: «already cut …» and
# «exit=0». A folder whose cut never reached its end (no baseline.tree, or one that names no tree) is not «already cut»:
# «incomplete worktree: …», «exit=1», and nothing is removed.
# Two locks, both taken by cut_worktree: the lanes folder's cut lock for the whole cut (one cut at a time, whichever gate),
# and the gate's merge lock for the snapshot alone, so a lane is never cut from a gate in the middle of a merge-in-gate
# (port_locked.sh holds the same lock). Up to 15 minutes are waited for each; not taken → «exit=9».
# Azure 1429: a lane's cut is admitted work (cut_worktree's admit, <work folder>/L<n>/cut.running while it runs) — inside the
# lane's private-git stage, which admitted itself, it is not asked again; run alone under the main-branch sync's hold it waits up
# to 15 minutes, then «exit=9», with no worktree made.
source "$(dirname "${BASH_SOURCE[0]}")/common.sh"
[ $# -eq 2 ] || { echo "usage: cut_lane.sh <gate folder, e.g. GATE61> <lane number, e.g. 193>  (env: PIPELINE_WORK and BAYAN_LANES, both optional)" >&2; exit 2; }
need_work
LANES=$(lanes_dir) || exit 2
G="$LANES/$1"; L="$LANES/L$2"; S="$WORK_DIR/L$2"
# Azure 2597: in a team sprint's folder a lane's number is its work item's Azure id — the item its spec's heading «(rows …)» names, and a
# real item of a type other than «Claude» (the kit's own items); a CR folder's numbers are as they were
if is_sprint_folder "$WORK_DIR"; then
  rows=$(head -n 1 "$S/SPEC.md" 2>/dev/null | tr -d '\r' | grep -oE '\(rows[^)]*\)' | tail -n 1 | grep -oE '[0-9]+')
  grep -qxF "$2" <<<"$rows" || { echo "refused: lane $2 carries no work item $2"; echo "exit=1"; exit 1; }
  shown=$(boards_run show "$2" 2>/dev/null | tr -d '\r' | head -n 1)
  IFS=$'\t' read -r shown_id shown_type _ <<<"$shown"
  { [ "$shown_id" = "$2" ] && [ -n "$shown_type" ] && [ "$shown_type" != Claude ]; } || { echo "refused: lane $2 carries no work item $2"; echo "exit=1"; exit 1; }
fi
[ -d "$G" ] || { echo "no gate $G"; exit 1; }
if [ -e "$L" ]; then   # already cut (a rerun of the same lane's run): report it and stop
  cut_recorded "$L" "$S/baseline.tree" || { echo "incomplete worktree: $L; completion record missing or invalid"; echo "exit=1"; exit 1; }
  echo "already cut: head $(git -C "$L" log -1 --format=%h)  baseline $(cat "$S/baseline.tree")  changed paths $(git -C "$L" status --porcelain | wc -l)"; echo "exit=0"; exit 0
fi
cut_worktree "$LANES" "$G" "$1" "$L" "$S" baseline "Lane $2 cut"; rc=$?
[ $rc != 9 ] || { echo "exit=9"; exit 9; }
[ $rc = 0 ] || { echo "exit=1"; exit 1; }
if MAIN=$(primary_dir "$G"); then
  link_packages "$L" "$MAIN" "$WORK_DIR/l$2.vitest.config.mts" "Lane $2"
else
  echo "node_modules junction: skipped (no primary checkout found; link it by hand, docs: tools/pipeline/README.md)"
fi
echo "head $(git -C "$L" log -1 --format=%h)  baseline $CUT_TREE  changed paths $(git -C "$L" status --porcelain | wc -l)"
echo "exit=0"

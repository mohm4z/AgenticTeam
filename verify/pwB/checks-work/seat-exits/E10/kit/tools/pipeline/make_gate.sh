#!/bin/bash
# make_gate.sh <gate number> — before a gate's first lane is cut, run by Haiku from Claude's brief (CLAUDE.md «Parallel lanes,
# one gate»): makes the gate worktree $LANES/GATE<n> from the primary checkout as it is now, through cut_worktree of common.sh —
# detached at its HEAD, with a snapshot of its uncommitted state (the gates merged in and not committed yet; bin/ and
# node_modules/ left out, via a temporary index — the checkout's own index is never touched) applied on top as working-tree
# changes. The snapshot's id is saved as <work folder>/GATE<n>/base.tree — the base merge_to_my_local_branch.sh merges from later —
# beside base.patch. Then link_packages links the client's node_modules to the primary checkout's (a junction, never npm
# install in a gate) and writes the vitest wrapper config to <work folder>/gate<n>.vitest.config.mts (gate_check.sh runs
# vitest through it). LANES is BAYAN_LANES or <primary checkout>/../lanes. Prints the head, the base tree and the changed
# paths, then «exit=0».
# Azure 3264: the packages are the primary checkout's (primary_dir), never the checkout the gate is cut from — a developer's linked task
# checkout holds none; when the primary holds none either, the gate is left as made and the run ends «node_modules not linked: …»,
# «exit=1» (an «already made» rerun changes nothing, and gate_check.sh stops at once on a gate whose packages are missing).
# A rerun on a gate already made changes nothing: «already made …» and «exit=0» — when its base.tree names a tree, or when
# this work folder holds nothing of the gate (another session made it: «base not recorded in this work folder»). A gate
# whose folder in this work folder holds no base.tree, or one that names no tree, was never made to its end: «incomplete
# worktree: …», «exit=1», and nothing is removed.
# Azure 2597: in a sprint's work folder (sprint-NN) the gate's number is its task's id, the checkout's task branch's recorded work item.
# TSK-35 part 2: on every exit=0 — made, or already made — the gate's item in Azure Boards, under the developer's current branch
# (`Bayan.Boards gate GATE<n>`, common.sh's boards_step: a second run finds it and makes nothing); its output on stderr, and its
# failure never changes the exit — but for Azure refusing the token (Azure 1386): «exit=3», exit 3, the gate left as it is.
# Two locks, both taken by cut_worktree: the lanes folder's cut lock, as a lane's cut does (every worktree shares one object
# store), and the primary checkout's merge lock for the snapshot alone, so a gate is never made from a checkout in the middle
# of a merge-to-my-local-branch (merge_to_my_local_branch.sh holds the same lock). Up to 15 minutes are waited for each; not taken → «exit=9».
# Azure 1429: a gate's cut is admitted work (cut_worktree's admit, <work folder>/GATE<n>/cut.running while it runs): under the
# main-branch sync's hold it waits up to 15 minutes, then «exit=9», with no worktree made.
source "$(dirname "${BASH_SOURCE[0]}")/common.sh"
[ $# -eq 1 ] && [[ "$1" =~ ^[0-9]+$ ]] || { echo "usage: make_gate.sh <gate number, e.g. 66>  (env: PIPELINE_WORK and BAYAN_LANES, both optional)" >&2; exit 2; }
need_work
LANES=$(lanes_dir) || exit 2
G="$LANES/GATE$1"; S="$WORK_DIR/GATE$1"
# the checkout the gate is cut from: the calling one when it is on a sprint or task branch (a developer's linked worktree), the primary
# otherwise — the one work_dir names the folder from (common.sh's home_checkout)
MAIN=$(home_checkout) || exit 2
PACKAGES=$(primary_dir "$MAIN") || exit 2
# link_gate: the gate's client linked to the primary checkout's packages (Azure 3264), or the refusal and «exit=1»
link_gate() {
  link_packages "$G" "$PACKAGES" "$WORK_DIR/gate$1.vitest.config.mts" "Gate $1"
  packages_linked "$G" || { packages_missing "$PACKAGES"; echo "exit=1"; exit 1; }
}
# Azure 2597: in a team sprint's folder a gate's number is its task's id — that checkout is on a task branch whose name carries the id
# and whose recorded work item is the same id (a sprint branch is no task, whatever its config records)
if is_sprint_folder "$WORK_DIR"; then
  is_task_checkout_of "$MAIN" "$1" || { echo "refused: a team gate is its task's id"; echo "exit=1"; exit 1; }
fi
if [ -e "$G" ]; then   # already made: report it and stop
  [ -e "$S" ] || { echo "already made: $G  base not recorded in this work folder"; boards_step gate "GATE$1"; echo "exit=0"; exit 0; }
  cut_recorded "$G" "$S/base.tree" || { echo "incomplete worktree: $G; completion record missing or invalid"; echo "exit=1"; exit 1; }
  echo "already made: $G  base $(cat "$S/base.tree")"; boards_step gate "GATE$1"; echo "exit=0"; exit 0
fi
cut_worktree "$LANES" "$MAIN" main "$G" "$S" base "Gate $1"; rc=$?
[ $rc != 9 ] || { echo "exit=9"; exit 9; }
[ $rc = 0 ] || { echo "exit=1"; exit 1; }
link_gate "$1"
echo "head $(git -C "$G" log -1 --format=%h)  base $CUT_TREE  changed paths $(git -C "$G" status --porcelain | wc -l)"
boards_step gate "GATE$1"
echo "exit=0"

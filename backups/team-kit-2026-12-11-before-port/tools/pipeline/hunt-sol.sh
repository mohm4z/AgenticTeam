#!/bin/bash
# hunt-sol.sh <lane folder, e.g. L278> <the lane's worktree> — stage «hunt» while the free models are postponed (seats.sh's
# FREE_SEATS; the lead, 2026-11-02, a work item): Codex Sol 6.2 hunts the lane's real change in place of the hunt seat's two free
# hunters, GLM 5.3 Flash and Qwen 3.8, which are recorded not-asked(postponed by the lead, 2026-11-02). Run by Haiku from a lane's
# run (lane-run.js gives FREE_SEATS on the command line), or by hand (/pipeline-manual). With FREE_SEATS=on the hunt is free_hunt.sh's and
# this script refuses.
# The change is the script's to make, never Sol's to find: the lane's tree as it is now (snapshot_tree, common.sh — staged, unstaged
# and new files, in a temporary index under hunt/) against <work folder>/<lane>/baseline.tree, the tree the lane was made from and
# the base port_lane.sh merges from — so neither HEAD nor the gate's own uncommitted work is taken for the lane's. Path by path (both
# paths of a rename), every appsettings*.json, *.lic and tools/postman/postman.settings.json is left out, named in hunt/excluded.txt
# and in the message as «not shown»; the rest is hunt/CHANGE.diff, each path diffed by its literal name. hunt/sol-prompt.txt — an
# opening, SPEC.md, PROMPT_HUNT.md (the lane folder's own, else the pipeline-manual skill's, copied into hunt/ for the last resort) and
# CHANGE.diff — goes to Codex on stdin (ask_codex, seats.sh), working in the worktree with a read-only sandbox; its answer is
# hunt/HUNT-sol.md, written only when it answered. Every file of an earlier invocation is removed first, so nothing earlier is sent.
# Prints one SEAT line, its last: «SEAT hunt answered=<k> asked=<m> :: sol=<state>(<detail>) ; glm=… ; qwen=…» (seats.sh).
# Nothing left to hunt is sol=not-asked(no change to hunt), exit 0 — asked=0, which ends a postponed lane's run at the hunt for
# Claude to read. A stop prints its message, then that line with every label not-asked(error: <reason>) (seat_stop): exit 2 for
# usage, free models are on, no work folder; exit 1 for no SPEC.md, the worktree is not a folder, no baseline tree, and an input
# that could not be made — the prompt, the snapshot, the path list, excluded.txt, the diff, the message («cannot prepare hunt input»).
source "$(dirname "${BASH_SOURCE[0]}")/common.sh"
source "$PIPE_DIR/seats.sh"
LABELS="sol $HUNT_LABELS"
[ $# -eq 2 ] || { echo "usage: hunt-sol.sh <lane folder under the work folder, e.g. L278> <the lane's worktree>" >&2; seat_stop 2 hunt "usage" $LABELS; }
[ "$FREE_SEATS" = postponed ] || { echo "FREE_SEATS=on: the free models hunt (free_hunt.sh)"; seat_stop 2 hunt "free models are on" $LABELS; }
WORK_DIR=$(work_dir) && WORK_DIR=$(cd "$WORK_DIR" && pwd) || seat_stop 2 hunt "no work folder" $LABELS   # absolute: a relative PIPELINE_WORK would not survive the cd into hunt/
L="$WORK_DIR/$1"; H="$L/hunt"; case "$2" in /*|?:*) WT="$2";; *) WT="$PWD/$2";; esac   # the script works in hunt/
mkdir -p "$H" && cd "$H" || seat_stop 1 hunt "no hunt folder" $LABELS
seat_clear HUNT $LABELS; rm -f ./CHANGE.diff ./excluded.txt ./sol-prompt.txt ./changed.z ./PROMPT_HUNT.md
[ -f "$L/SPEC.md" ] || { echo "no SPEC.md in $L"; seat_stop 1 hunt "no SPEC.md" $LABELS; }
[ -d "$WT" ] || { echo "no worktree $WT"; seat_stop 1 hunt "the worktree is not a folder" $LABELS; }
BASE=$(tr -d '[:space:]' < "$L/baseline.tree" 2>/dev/null)
[ -n "$BASE" ] && [ "$(git -C "$WT" cat-file -t "$BASE" 2>/dev/null)" = tree ] || { echo "no baseline tree in $L/baseline.tree"; seat_stop 1 hunt "no baseline tree" $LABELS; }

# not_prepared <what failed>: nothing half-made is left to be sent, and no model is asked
not_prepared() { echo "cannot prepare hunt input: $1"; rm -f ./CHANGE.diff ./sol-prompt.txt ./changed.z; seat_stop 1 hunt "cannot prepare hunt input" $LABELS; }
if [ -f "$L/PROMPT_HUNT.md" ]; then cp "$L/PROMPT_HUNT.md" ./PROMPT_HUNT.md; else cp "$SKILL_DIR/PROMPT_HUNT.md" ./PROMPT_HUNT.md; fi 2>/dev/null \
  || not_prepared "no PROMPT_HUNT.md in $L or the pipeline-manual skill"
CUR=$(snapshot_tree "$WT" "$H/idx-$$") && [ -n "$CUR" ] || not_prepared "the snapshot of $WT"
git -C "$WT" diff --name-status -z "$BASE" "$CUR" > ./changed.z || not_prepared "the list of changed paths"
: > ./excluded.txt && : > ./CHANGE.diff || not_prepared "hunt/excluded.txt or hunt/CHANGE.diff"
kept=0
while IFS= read -r -d '' status; do
  paths=(); IFS= read -r -d '' path || break; paths+=("$path")
  case "$status" in R*|C*) IFS= read -r -d '' path && paths+=("$path");; esac
  hidden=no; for path in "${paths[@]}"; do credential "$path" && hidden=yes; done
  if [ $hidden = yes ]; then printf '%s\n' "${paths[@]}" >> ./excluded.txt || not_prepared "hunt/excluded.txt"; continue; fi
  git --literal-pathspecs -C "$WT" diff --no-ext-diff --no-color "$BASE" "$CUR" -- "${paths[@]}" >> ./CHANGE.diff || not_prepared "the diff of ${paths[*]}"
  kept=$((kept + 1))
done < ./changed.z
rm -f ./changed.z
shown=$(grep -c . ./excluded.txt)
seat_not_asked "$POSTPONED_REASON" $HUNT_LABELS
if [ $kept = 0 ]; then
  seat_not_asked "no change to hunt" sol
  echo "nothing to hunt: the lane's tree differs from its baseline in no path that may be shown ($shown not shown, hunt/excluded.txt)"
  seat_line hunt $LABELS; exit 0
fi
OPENING="You hunt the written code of a lane of Project, not its spec. The lane's whole change is the diff at the end of this message, under «===== CHANGE.diff =====» — the lane's tree as it is now against the tree the lane was made from: hunt it. Paths the kit left out are listed above the diff, each as «not shown»; they are credential files and are never shown. Your working folder is the lane's git worktree: you may read its files for the context around a hunk. Never open, read or print any \`appsettings*.json\`, any \`*.lic\`, \`tools/postman/postman.settings.json\` or any file holding a credential, and run no git command that prints file contents (no \`git diff\`, \`git show\`, \`git log -p\`). Read only: write no file, and run no build, no test and nothing that writes. Print your findings, in the format PROMPT_HUNT.md below gives, as your final message. Respond in English."
{ printf '%s\n\n===== SPEC.md =====\n' "$OPENING" && cat "$L/SPEC.md" && printf '\n\n===== PROMPT_HUNT.md =====\n' && cat ./PROMPT_HUNT.md \
  && printf '\n\n===== CHANGE.diff =====\n' && { sed 's/^/not shown (a credential file, left out by the kit): /' ./excluded.txt; [ "$shown" != 0 ] || echo "not shown: none."; } \
  && printf '\n' && cat ./CHANGE.diff; } > ./sol-prompt.txt || not_prepared "hunt/sol-prompt.txt"
echo "the change: $kept path(s) in hunt/CHANGE.diff, $shown not shown (hunt/excluded.txt) — Codex Sol 6.2 hunts it"
ask_codex sol ./HUNT-sol.md "$WT" ./sol-prompt.txt
seat_line hunt $LABELS

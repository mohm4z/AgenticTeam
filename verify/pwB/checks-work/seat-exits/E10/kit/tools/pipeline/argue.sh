#!/bin/bash
# argue.sh <lane folder, e.g. L226> [<gate folder, e.g. GATE229>] — step 5 of the order (CLAUDE.md «The pipeline»): the argue of a lane's spec, before
# Mohammad's yes and before any code. Run by Haiku from Claude's brief, or by the main session itself when a message of
# Mohammad's is in the turn (CLAUDE.md «Workers»).
# Starts the argue's two scripts for the folder together, as they are, and waits for both: Codex (argue-codex-inline.sh) and the
# argue seat's free models (free_argue.sh — the boundary check first). Each script's whole output goes to the lane folder's
# logs/argue-codex.log and logs/argue-free.log; then each one's exit code is printed with its last lines and, last, the argue
# seat's line («SEAT argue answered=<k> asked=<m> :: …» — who answered, who was silent and why). Each call to a model ends by
# its own cap of ten minutes (the two scripts, seats.sh, direct_call.py): this script adds no cap and no way of its own to ask
# a model.
# Before any model is asked, the spec's own shape is checked: spec_check.py on the folder's SPEC.md — against the gate's tree
# when the gate is given (`--root`, Azure 2361), the tree the run's check-status uses; else the script's own — its whole output in
# logs/spec-check.log with «exit=<code>» as the last line (Azure 1894, 1895). A spec that does not pass stops the argue here —
# the output printed, exit 1, no model asked and no SEAT line — so a plan that misses a heading, carries an unnumbered
# requirement or still holds an open clarification marker is never argued.
# Exit 0 when both ran — a silent model is the seat's business, read in its line (answered=0 with asked ≥ 1 asks the last
# resort: /icode) — otherwise the higher of the two scripts' exit codes; 2 for usage, no work folder or, with a gate, no lanes
# folder, 1 for a folder that is not there or a spec that does not pass the check.
source "$(dirname "${BASH_SOURCE[0]}")/common.sh"
USAGE="usage: argue.sh <lane folder under the work folder, e.g. L226> [<gate folder under the lanes folder, e.g. GATE229>]"
{ [ $# -eq 1 ] || [ $# -eq 2 ]; } || { echo "$USAGE" >&2; exit 2; }
# The gate is one folder name, never a path (Azure 2361): letters, digits, «-» and «_» only, as make_lane_flow.py reads it — so
# empty, blank, «.», «..», a separator, a drive prefix, and a trailing dot or space (Windows drops them: «. » and «...» would name the
# lanes folder itself, lane 907's verify r4) are usage.
if [ $# -eq 2 ]; then
  [[ "$2" =~ ^[A-Za-z0-9][A-Za-z0-9_-]*$ ]] || { echo "$USAGE" >&2; exit 2; }
fi
need_work
L="$WORK_DIR/$1"; LOGS="$L/logs"
[ -d "$L" ] || { echo "no folder $L"; exit 1; }
ROOT=()
if [ $# -eq 2 ]; then
  # a lanes folder that cannot be found stops here, with lanes_dir's reason — the `|| exit 2` form of argue-codex.sh, gate_check.sh
  # and most of the kit's scripts — never «/<gate>»
  LANES=$(lanes_dir) || exit 2
  G="$LANES/$2"
  [ -d "$G" ] || { echo "no gate $G"; exit 1; }
  ROOT=(--root "$G")
fi
mkdir -p "$LOGS" || exit 1
python -I "$PIPE_DIR/spec_check.py" "${ROOT[@]}" "$L/SPEC.md" > "$LOGS/spec-check.log" 2>&1; spec=$?
echo "exit=$spec" >> "$LOGS/spec-check.log"
[ $spec -eq 0 ] || { cat "$LOGS/spec-check.log"; exit 1; }
CODEX=argue-codex-inline.sh; FREE=free_argue.sh
bash "$PIPE_DIR/$CODEX" "$1" > "$LOGS/argue-codex.log" 2>&1 & codex=$!
bash "$PIPE_DIR/$FREE" "$1" > "$LOGS/argue-free.log" 2>&1 & free=$!
wait $codex; codex=$?
wait $free; free=$?
echo "== $CODEX (exit $codex) — $LOGS/argue-codex.log"; tail -n 8 "$LOGS/argue-codex.log"
echo "== $FREE (exit $free) — $LOGS/argue-free.log"; tail -n 8 "$LOGS/argue-free.log"
grep '^SEAT argue ' "$LOGS/argue-free.log" | tail -n 1 | grep . || echo "no SEAT argue line in $LOGS/argue-free.log"
exit $(( codex > free ? codex : free ))

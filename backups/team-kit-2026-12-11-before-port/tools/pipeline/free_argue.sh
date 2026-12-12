#!/bin/bash
# free_argue.sh <lane folder, e.g. L198> — stage «argue», the free models' half; argue.sh starts it beside Codex, before
# the lead's yes. boundary_check.py writes <work folder>/<lane>/free/SPEC.md (paths, the user's name, session ids and the
# owner's name removed) and refuses (exit 2, prints the lines) when anything that looks like a host, address, e-mail, key or
# long number is left; only then argue-free.sh runs the argue seat on that copy, and the answers it wrote —
# ARGUE-deepseek.md, ARGUE-mimo.md, ARGUE-gpt-oss.md, ARGUE-minimax.md, each only when its model answered — are
# copied up into the lane folder; the lane folder's copies of an earlier invocation are removed first. The output holds one
# SEAT line (seats.sh). A refusal skips the free argue and still exits 0: its SEAT line says answered=0 asked=0, every model
# not-asked(the boundary refused the spec), then «skipped». A stop on a missing input — the argument or the work folder (exit 2),
# SPEC.md, free/ or the prompt (exit 1) — is not a skip: it prints its message, then the SEAT line with every model
# not-asked(error: <reason>) (seat_stop). A failed argue-free.sh ends this script with the child's exit code and the child's line.
# While the free models are postponed (seats.sh's FREE_SEATS, the lead 2026-11-02), the inputs are checked as above and then no
# boundary check and no model is run: the SEAT line says answered=0 asked=0, every model not-asked(postponed by the lead,
# 2026-11-02) — no Sonnet last resort — then «free models postponed — free argue skipped», exit 0; Codex argues alone.
source "$(dirname "${BASH_SOURCE[0]}")/common.sh"
source "$PIPE_DIR/seats.sh"
[ $# -eq 1 ] || { echo "usage: free_argue.sh <lane folder under the work folder, e.g. L198>" >&2; seat_stop 2 argue "usage" $ARGUE_LABELS; }
WORK_DIR=$(work_dir) || seat_stop 2 argue "no work folder" $ARGUE_LABELS
L="$WORK_DIR/$1"; F="$L/free"
# An earlier invocation's answers and states go first, before any check can stop the script: the lane folder's copies, then free/'s.
for label in $ARGUE_LABELS; do rm -f "$L/ARGUE-$label.md"; done
[ ! -d "$F" ] || (cd "$F" && seat_clear ARGUE $ARGUE_LABELS) || seat_stop 1 argue "no free folder" $ARGUE_LABELS
[ -f "$L/SPEC.md" ] || { echo "no SPEC.md in $L"; seat_stop 1 argue "no SPEC.md" $ARGUE_LABELS; }
mkdir -p "$F" || seat_stop 1 argue "no free folder" $ARGUE_LABELS
if [ -f "$L/PROMPT_ARGUE.md" ]; then cp "$L/PROMPT_ARGUE.md" "$F/"; else cp "$SKILL_DIR/PROMPT_ARGUE.md" "$F/"; fi || seat_stop 1 argue "no PROMPT_ARGUE.md" $ARGUE_LABELS
if [ "$FREE_SEATS" = postponed ]; then
  (cd "$F" && seat_not_asked "$POSTPONED_REASON" $ARGUE_LABELS && seat_line argue $ARGUE_LABELS)
  echo "free models postponed — free argue skipped"; exit 0
fi
python "$PIPE_DIR/boundary_check.py" "$L/SPEC.md" "$F/SPEC.md"; rc=$?
if [ $rc != 0 ]; then
  (cd "$F" && seat_not_asked "the boundary refused the spec" $ARGUE_LABELS && seat_line argue $ARGUE_LABELS)
  echo "boundary check refused (exit $rc) — free argue skipped"; exit 0
fi
bash "$PIPE_DIR/argue-free.sh" "$1/free" || exit $?   # the child printed its own SEAT line: its failure is this script's, said once
for label in $ARGUE_LABELS; do [ -s "$F/ARGUE-$label.md" ] && cp "$F/ARGUE-$label.md" "$L/"; done
echo "free argue done"

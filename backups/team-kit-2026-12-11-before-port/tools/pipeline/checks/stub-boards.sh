#!/bin/bash
# The kit's checks' stand-in for Boards: KIT_BOARDS="bash <this file>", so no check reaches Azure DevOps —
# run_checks.sh sets it for every check that does not set its own. It prints nothing on its output (but $BOARDS_OUT, below); it appends one line to
# $BOARDS_CALLS when that is set — the folder it ran in, a tab, its arguments — and ends with $BOARDS_EXIT (0 when unset), saying
# «stand-in: Azure DevOps refused it» on stderr when that is not 0. With $BOARDS_TMP set it writes there the TMP it was given, so a
# check can see a script hand the tool the temp folder it was itself given (branch_cut.sh once emptied it; 2026-10-29).
[ -z "$BOARDS_CALLS" ] || printf '%s\t%s\n' "$(pwd)" "$*" >> "$BOARDS_CALLS"
[ -z "$BOARDS_TMP" ] || printf '%s
' "$TMP" > "$BOARDS_TMP"
# a work item: $BOARDS_OUT is printed on its output and $BOARDS_ERR on its error output when set; $BOARDS_EXIT_LANE, when set, is the exit of the
# command `lane` alone (the others keep $BOARDS_EXIT) — so a check can have `open` answer and the item's write fail.
code="${BOARDS_EXIT:-0}"
[ "$1" != lane ] || code="${BOARDS_EXIT_LANE:-$code}"
# a work item: a command's own answer — $BOARDS_OUT_<COMMAND> (printed instead of $BOARDS_OUT) and $BOARDS_EXIT_<COMMAND> (instead of $BOARDS_EXIT), the
# command upper-cased (task, column, show …); and $BOARDS_COLUMN_EXITS, a file of one exit code per line, one consumed by each `column` call, so a
# check can have the first call fail and the retry succeed.
cmd=$(printf '%s' "$1" | tr 'a-z' 'A-Z'); out_name="BOARDS_OUT_$cmd"; exit_name="BOARDS_EXIT_$cmd"
[ -z "${!exit_name:-}" ] || code="${!exit_name}"
if [ "$1" = column ] && [ -n "${BOARDS_COLUMN_EXITS:-}" ] && [ -s "$BOARDS_COLUMN_EXITS" ]; then
  code=$(head -n 1 "$BOARDS_COLUMN_EXITS"); tail -n +2 "$BOARDS_COLUMN_EXITS" > "$BOARDS_COLUMN_EXITS.next"; mv "$BOARDS_COLUMN_EXITS.next" "$BOARDS_COLUMN_EXITS"
fi
if [ -n "${!out_name:-}" ]; then printf '%s
' "${!out_name}"; elif [ -n "$BOARDS_OUT" ]; then printf '%s
' "$BOARDS_OUT"; fi
[ -z "$BOARDS_ERR" ] || printf '%s
' "$BOARDS_ERR" >&2
[ "$code" = 0 ] || echo "stand-in: Azure DevOps refused it" >&2
exit "$code"

#!/bin/bash
# Stub in front of python (env.check.sh keeps it as «python» in STUB_DIRECT_DIR) for the cases that need a direct call to ANSWER (or to be recorded) without a listener:
# only a call of direct_call.py is taken over — one line in $STUB_CALLS (provider, model, the effort variable, the files), then
# STUB_DIRECT=answer (the default) prints an answer and exits 0, anything else prints one failure line and exits 1.
# Every other python call goes to the real interpreter unchanged.
case "$1" in
  */direct_call.py)
    [ -n "$STUB_CALLS" ] && echo "direct $2 $3 effort=${DIRECT_CALL_EFFORT:-unset} files=${*:4}" >> "$STUB_CALLS"
    if [ "${STUB_DIRECT:-answer}" = answer ]; then echo "(answered by $3 on $2, 0 characters sent, 0s)"; echo "stub finding from a direct call"; exit 0; fi
    echo "$2 $3 failed after 0s — stub: no provider" >&2; exit 1;;
esac
exec "$REAL_PYTHON" "$@"

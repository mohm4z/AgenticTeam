#!/bin/bash
# Stub of the opencode program for the kit's checks (env.check.sh puts it on PATH as «opencode»): it never calls a model.
# STUB_OPENCODE: silent (the default) exits 1 · answer writes the answer file its instruction names and exits 0 ·
# nofile exits 0 and writes nothing · blank writes a file of spaces and exits 0. STUB_OPENCODE_SILENT=<model>: a call of that
# model is silent whatever STUB_OPENCODE says (one starter silent beside another that answers). Every call is one line in $STUB_CALLS,
# ending « fence=<OPENCODE_CONFIG_CONTENT, or none> skills=<OPENCODE_DISABLE_EXTERNAL_SKILLS, or none>» — the fence the call was
# given and whether opencode's discovery of skill folders was off.
[ -n "$STUB_CALLS" ] && echo "opencode $* fence=${OPENCODE_CONFIG_CONTENT:-none} skills=${OPENCODE_DISABLE_EXTERNAL_SKILLS:-none}" >> "$STUB_CALLS"
instruction="${!#}"
file=$(sed -nE 's/.*Write your findings to (\.\/[A-Za-z0-9._-]+\.md).*/\1/p' <<<"$instruction")
mode="${STUB_OPENCODE:-silent}"; [ -n "$STUB_OPENCODE_SILENT" ] && [ "$2 $3" = "-m $STUB_OPENCODE_SILENT" ] && mode=silent
case "$mode" in
  answer) echo "stub finding from opencode" > "$file"; exit 0;;
  nofile) exit 0;;
  blank) printf '  \n\n' > "$file"; exit 0;;
  *) echo "stub: no model"; exit 1;;
esac

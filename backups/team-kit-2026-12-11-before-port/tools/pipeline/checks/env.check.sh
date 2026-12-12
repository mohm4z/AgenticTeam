#!/bin/bash
# env.check.sh — sourced by the kit's checks that run the seat scripts or direct_call.py; runs nothing of the kit on its own.
# Nothing here reaches the internet, needs a real key or starts a listener: the key variable is the literal «dummy» in this
# process only, the provider's address override points at a local port that refuses a connection (9, else 1, else 7 — asserted
# first; none refusing stops the check), and a stub named opencode comes first on PATH (stub-opencode.sh).
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REAL_PYTHON="$(command -v python)"; export REAL_PYTHON
refuses() {
  "$REAL_PYTHON" -I -c "import socket, sys
s = socket.socket(); s.settimeout(3)
try: s.connect(('127.0.0.1', int(sys.argv[1]))); sys.exit(1)
except ConnectionRefusedError: sys.exit(0)
except Exception: sys.exit(1)" "$1"
}
PORT=""; for p in 9 1 7; do refuses $p && { PORT=$p; break; }; done
[ -n "$PORT" ] || { echo "STOP: 127.0.0.1 ports 9, 1 and 7 all accept a connection — no refusing port to point the calls at"; exit 1; }
echo "local port $PORT refuses a connection — the provider's address points there"
export GROQ_API_KEY=dummy
export GROQ_API_URL="http://127.0.0.1:$PORT/"
unset DIRECT_CALL_EFFORT DIRECT_CALL_IDLE_SECONDS
# The stubs are kept as stub-opencode.sh and stub-direct.sh — a .sh stays LF in every checkout — and are put on PATH under the
# names they stand in for: opencode always; python (STUB_DIRECT_DIR) only by the cases that ask for it.
# The folder is taken through «cd … && pwd»: PIPELINE_WORK written with a drive letter (C:/…) would be cut in two at its colon
# inside PATH, the stub would not be found, and the real opencode would be asked (it happened once, Lane 206, 2026-10-10). So
# the check stops unless the opencode and the python that PATH finds are the stubs themselves.
: "${PIPELINE_WORK:?PIPELINE_WORK is not set: the checks keep their scratch folders under it}"
mkdir -p "$PIPELINE_WORK/checks-work/stubs/opencode" "$PIPELINE_WORK/checks-work/stubs/direct" && STUBS="$(cd "$PIPELINE_WORK/checks-work/stubs" && pwd)" \
  && cp "$HERE/stub-opencode.sh" "$STUBS/opencode/opencode" && cp "$HERE/stub-direct.sh" "$STUBS/direct/python" \
  && chmod +x "$STUBS/opencode/opencode" "$STUBS/direct/python" || { echo "STOP: the stubs could not be put under $PIPELINE_WORK/checks-work/stubs"; exit 1; }
export PATH="$STUBS/opencode:$PATH"; STUB_DIRECT_DIR="$STUBS/direct"
[ "$(command -v opencode)" = "$STUBS/opencode/opencode" ] && [ "$(PATH="$STUB_DIRECT_DIR:$PATH" command -v python)" = "$STUB_DIRECT_DIR/python" ] \
  || { echo "STOP: PATH does not find the stubs first (opencode: $(command -v opencode)) — no case is run, so that no model can be asked"; exit 1; }

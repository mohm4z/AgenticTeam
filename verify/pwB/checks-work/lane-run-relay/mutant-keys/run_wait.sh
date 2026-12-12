#!/bin/bash
# run_wait.sh start <log> <script> [args...]  — every stage a worker runs from a lane's run (lane-run.js): starts the script
#                                               detached, its output to <log>, then waits like «wait».
# run_wait.sh wait  <log>                     — waits up to ~9.5 minutes, polling every 5 seconds, until the script has ended or
#                                               <log> holds a line starting with «exit=», «script-exit=» or «ALL DONE», or
#                                               the word «skipped»; then prints the log's last 40 lines (cut to 3,800 bytes with the RUN line, from their start) and «RUN DONE» or
#                                               «RUN STILL RUNNING». A script prints one of these only when no model call and
#                                               no lock wait is left ahead of it: a marker printed earlier ends every wait at once.
# For a worker that must return a long script's output in ONE turn: call «start», then call «wait» again while it says STILL
# RUNNING. The Bash tool's foreground cap is 10 minutes; this keeps every call under it and never leaves an orphan the worker
# forgets. The environment (PIPELINE_WORK, BAYAN_LANES) passes through to the script.
[ $# -ge 2 ] && { [ "$1" = wait ] || { [ "$1" = start ] && [ $# -ge 3 ]; }; } \
  || { echo "usage: run_wait.sh start <log> <script> [args...] | run_wait.sh wait <log>" >&2; exit 2; }
mode="$1"; LOG="$2"; shift 2
if [ "$mode" = start ]; then
  mkdir -p "$(dirname "$LOG")" || exit 1
  [ -f "$LOG.running" ] && BANNER="already running: $LOG" || { : > "$LOG"; touch "$LOG.running"; ( bash "$@" > "$LOG" 2>&1; echo "script-exit=$?" >> "$LOG"; rm -f "$LOG.running" ) & disown; BANNER="started: $*"; }
fi
for i in $(seq 1 114); do
  [ -f "$LOG.running" ] || break
  grep -qE '^(exit=|script-exit=|ALL DONE)|skipped' "$LOG" 2>/dev/null && break
  sleep 5
done
# What a worker relays must stay under the PostToolUse hook's 4,096-byte cut (context-mode hook.mjs:2): «start»'s banner (its first
# BANNER_BYTES, at a character boundary) and the RUN line are rendered first and their bytes reserved, then the newest whole lines of
# the log's last 40 that fit the rest; a newest line that alone is longer keeps its trailing bytes. RELAY_BYTES is lane_state.py's;
# lane-run-relay holds the two equal.
RELAY_BYTES=3800
BANNER_BYTES=600
# «start»'s wrapper writes «script-exit=<n>» last and removes the marker after it: a wait that read that line between the two is done
# too — the marker alone would call an ended run still running (R3f under load, Azure 3222)
if [ -f "$LOG.running" ] && ! tail -n 1 "$LOG" 2>/dev/null | grep -qE '^script-exit=[0-9]+$'; then RUN="RUN STILL RUNNING — call: bash $0 wait $LOG"; else RUN="RUN DONE"; fi
ROOM=$((RELAY_BYTES - $(printf '%s\n' "$RUN" | wc -c)))
tail -n 40 "$LOG" | python -I -c '
import sys
room = int(sys.argv[1])
banner = sys.argv[2].encode("utf-8", "surrogateescape")[:int(sys.argv[3])].decode("utf-8", "ignore").encode("utf-8")
if banner: banner += b"\n"; room -= len(banner)
# a line ends at a line feed only: bytes.splitlines() also ends one at a bare CR and would relay only what follows it (fix r5)
parts = sys.stdin.buffer.read().split(b"\n")
lines = [part + b"\n" for part in parts[:-1]] + ([parts[-1]] if parts[-1] else [])
if lines and not lines[-1].endswith(b"\n"): lines[-1] += b"\n"
kept, used = [], 0
for line in reversed(lines):
    if used + len(line) > room: break
    kept.append(line); used += len(line)
out = b"".join(reversed(kept))
if not kept and lines: out = lines[-1][-room:]
sys.stdout.buffer.write(banner + out)
' "$ROOM" "${BANNER:-}" "$BANNER_BYTES"
echo "$RUN"

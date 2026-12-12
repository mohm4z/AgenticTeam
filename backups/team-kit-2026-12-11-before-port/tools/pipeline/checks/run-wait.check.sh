#!/bin/bash
# Lane 202 check of tools/pipeline/run_wait.sh: bash run-wait.check.sh <tree>
# R1 a script that prints «glm exit=0» and still has work ahead (one real 7 s sleep, longer than one 5 s poll) is waited for
# to its end; R2 a script whose last line is «exit=0» still ends the wait. One line per case; exit 1 when any fails.
R="$(cd "$1" && pwd)"; HERE="$(cd "$(dirname "$0")" && pwd)"; W="${PIPELINE_WORK:?PIPELINE_WORK is not set}/checks-work/run-wait"; rm -rf "$W"; mkdir -p "$W"
failed=0
ok() { echo "PASS $1"; }; ko() { echo "FAIL $1 — $2"; failed=1; }
printf '#!/bin/bash\necho "glm exit=0"\nsleep 7\necho end\n' > "$W/slow.sh"
printf '#!/bin/bash\necho working\necho "exit=0"\n' > "$W/quick.sh"

out=$(bash "$R/tools/pipeline/run_wait.sh" start "$W/slow.log" "$W/slow.sh" 2>&1)
for i in $(seq 1 30); do [ -f "$W/slow.log.running" ] || break; sleep 1; done   # an early return leaves the script running: let it end before reading its log
[ "$(tail -n 1 <<<"$out")" = "RUN DONE" ] && [ "$(tail -n 1 "$W/slow.log")" = "script-exit=0" ] && grep -q '^end$' <<<"$out" \
  && ok "R1 «glm exit=» is no end marker: the wait runs to the script's end — RUN DONE, the log's last line script-exit=0" || ko R1 "the wait's last line «$(tail -n 1 <<<"$out")», the log's last line «$(tail -n 1 "$W/slow.log")»"

out=$(bash "$R/tools/pipeline/run_wait.sh" start "$W/quick.log" "$W/quick.sh" 2>&1)
[ "$(tail -n 1 <<<"$out")" = "RUN DONE" ] && grep -q '^exit=0$' <<<"$out" && ok "R2 a script whose last line is «exit=0» ends the wait — RUN DONE" || ko R2 "the wait's last line «$(tail -n 1 <<<"$out")»"

# R3 (lane 958): what a worker relays stays under the hook's cut — the RUN line first, then the newest whole lines of the log's last 40 that fit 3,800 bytes
size() { printf '%s\n' "$1" | wc -c; }
python -I -c "
for i in range(40): print(f'{i:02d} ' + 'x' * 196)
print('script-exit=0')" > "$W/long.log"
out=$(bash "$R/tools/pipeline/run_wait.sh" wait "$W/long.log" 2>&1)
[ "$(size "$out")" -le 3800 ] && [ "$(tail -n 2 <<<"$out" | head -n 1)" = "script-exit=0" ] && [ "$(tail -n 1 <<<"$out")" = "RUN DONE" ] \
  && ok "R3 a finished log of 40 lines of 200 bytes: at most 3,800 bytes, the log's last line script-exit=0, then RUN DONE" || ko R3 "$(size "$out") bytes, last lines «$(tail -n 2 <<<"$out" | tr '\n' '|')»"
python -I -c "
print('start'); print('y' * 5000); print('script-exit=0')" > "$W/wide.log"
out=$(bash "$R/tools/pipeline/run_wait.sh" wait "$W/wide.log" 2>&1)
[ "$(size "$out")" -le 3800 ] && [ "$(tail -n 2 <<<"$out" | head -n 1)" = "script-exit=0" ] && [ "$(tail -n 1 <<<"$out")" = "RUN DONE" ] \
  && ok "R3b a finished log with a 5,000-byte line before its short last one: the newest whole lines that fit, the long one dropped, at most 3,800 bytes" || ko R3b "$(size "$out") bytes"
# a 5,000-byte line whose start, middle and end differ (fix r4, verify r3): the line before the RUN line is its trailing bytes — a suffix
# of the newest line, shorter than it — never its start, nor nothing
newest() { python -I -c "import sys; print(sys.argv[1] + 'm' * 4990 + 'END')" "$1"; }
trailing() { local line; line=$(tail -n 2 <<<"$2" | head -n 1); [ -n "$line" ] && [ "${#line}" -lt "${#1}" ] && [ "${1: -${#line}}" = "$line" ]; }
python -I -c "print('script-exit=0')" > "$W/last.log"; newest ZSTART >> "$W/last.log"
out=$(bash "$R/tools/pipeline/run_wait.sh" wait "$W/last.log" 2>&1)
trailing "$(newest ZSTART)" "$out" && [ "$(size "$out")" -le 3800 ] && [ "$(tail -n 1 <<<"$out")" = "RUN DONE" ] \
  && ok "R3c a finished log whose newest line is 5,000 bytes: its trailing bytes, then RUN DONE, at most 3,800 bytes" || ko R3c "$(size "$out") bytes"
python -I -c "print('exit=0')" > "$W/run-ning.log"; newest WSTART >> "$W/run-ning.log"; touch "$W/run-ning.log.running"
out=$(bash "$R/tools/pipeline/run_wait.sh" wait "$W/run-ning.log" 2>&1); rm -f "$W/run-ning.log.running"
want="RUN STILL RUNNING — call: bash $R/tools/pipeline/run_wait.sh wait $W/run-ning.log"
trailing "$(newest WSTART)" "$out" &&[ "$(tail -n 1 <<<"$out")" = "$want" ] && [ "$(size "$out")" -le 3800 ] \
  && ok "R3d a running log whose newest line is 5,000 bytes: its trailing bytes, then the exact RUN STILL RUNNING line, at most 3,800 bytes" || ko R3d "$(size "$out") bytes, last «$(tail -n 1 <<<"$out")»"
mkdir -p "$W/مسار"; python -I -c "print('exit=0')" > "$W/مسار/a.log"; newest VSTART >> "$W/مسار/a.log"; touch "$W/مسار/a.log.running"
out=$(bash "$R/tools/pipeline/run_wait.sh" wait "$W/مسار/a.log" 2>&1); rm -f "$W/مسار/a.log.running"
trailing "$(newest VSTART)" "$out" && [ "$(tail -n 1 <<<"$out")" = "RUN STILL RUNNING — call: bash $R/tools/pipeline/run_wait.sh wait $W/مسار/a.log" ] && [ "$(size "$out")" -le 3800 ] \
  && ok "R3e a log path of Arabic letters: the RUN line's bytes (not its characters) are reserved, at most 3,800 bytes, the newest line's trailing bytes, then the RUN line whole" || ko R3e "$(size "$out") bytes, the line before the RUN line «$(tail -n 2 <<<"$out" | head -n 1 | cut -c1-12)…»"
# R3f (fix r1): «start» prints its banner in the same output, so the banner's bytes are reserved too — an argument of 700 bytes and a log
# of 40 lines of 200 bytes stay at most 3,800 bytes, the banner first, the log's last line before RUN DONE
printf '#!/bin/bash\nfor i in $(seq 10 49); do printf "%%s %%0196d\\n" "$i" 0; done\n' > "$W/banner.sh"
out=$(bash "$R/tools/pipeline/run_wait.sh" start "$W/banner.log" "$W/banner.sh" "$(printf 'a%.0s' $(seq 1 700))" 2>&1)
[ "$(size "$out")" -le 3800 ] && head -n 1 <<<"$out" | grep -q '^started: ' && [ "$(tail -n 2 <<<"$out" | head -n 1)" = "script-exit=0" ] && [ "$(tail -n 1 <<<"$out")" = "RUN DONE" ] \
  && ok "R3f «start» with a 700-byte argument and a log of 40 lines of 200 bytes: the banner first, then the log's newest lines and RUN DONE, at most 3,800 bytes in all" || ko R3f "$(size "$out") bytes, first «$(head -n 1 <<<"$out" | cut -c1-40)», last «$(tail -n 2 <<<"$out" | tr '\n' '|')»"
# R3g (fix r5: verify r4, item 4): a line ends at a line feed only — a bare CR inside the newest line is part of it, so a newest line too
# long to fit relays its trailing bytes (3,791 of them before RUN DONE), never only what follows the CR
python -I -c "import sys; sys.stdout.buffer.write(b'A' * 3700 + b'\r' + b'B' * 100 + b'\n')" > "$W/cr.log"
bash "$R/tools/pipeline/run_wait.sh" wait "$W/cr.log" > "$W/cr.out" 2>&1
python -I -c "
import sys
out, line, run = open(sys.argv[1], 'rb').read(), open(sys.argv[2], 'rb').read(), b'RUN DONE\n'
sys.exit(0 if out.endswith(run) and len(out) <= 3800 and out[:-len(run)] == line[-(3800 - len(run)):] else 1)" "$W/cr.out" "$W/cr.log" \
  && ok "R3g a newest line of 3,700 bytes, a bare CR and 100 bytes: its trailing 3,791 bytes (the CR among them), then RUN DONE, 3,800 bytes in all" || ko R3g "$(wc -c < "$W/cr.out") bytes relayed"
# R3h: the wrapper's «script-exit=» is the log's last line but its marker is not removed yet — the run has ended: RUN DONE,
# never RUN STILL RUNNING (the moment between the wrapper's two writes, held still here)
printf 'working\nscript-exit=0\n' > "$W/between.log"; : > "$W/between.log.running"
out=$(bash "$R/tools/pipeline/run_wait.sh" wait "$W/between.log" 2>&1); rm -f "$W/between.log.running"
[ "$(tail -n 1 <<<"$out")" = "RUN DONE" ] && [ "$(tail -n 2 <<<"$out" | head -n 1)" = "script-exit=0" ] \
  && ok "R3h the log ends with the wrapper's script-exit=0 while its marker still stands: RUN DONE" || ko R3h "the wait's last line «$(tail -n 1 <<<"$out")»"
exit $failed

#!/bin/bash
# The kit's check of the argue's one command (Lane 225, TSK-29): bash argue.check.sh <tree>
# argue.sh of <tree> is run on scratch lane folders under $PIPELINE_WORK/checks-work/argue/. No model is asked: opencode and a
# direct call are the two stubs of the seat checks (stub-opencode.sh, stub-direct.sh — env.check.sh), and Codex is a stand-in this
# check writes, found the way argue-codex-inline.sh finds the real one (under a fixture LOCALAPPDATA).
# «Together, not in turn» is proved from both sides, each stand-in waiting for the other's start before it goes on: Codex's
# stand-in records its start and ends only once a free arguer's stub was called; the free side's first python (the boundary
# check) is held until Codex's start is recorded. Run in turn, in either order, one of the two waits out its 30 seconds and
# says so. One line per case, PASS or FAIL; exit 1 when any fails.
# Lane 278: G1–G8 run with FREE_SEATS=on — the free arguers asked, as before they were postponed; G9 runs with the
# variable unset, seats.sh's default (postponed): Codex alone, no free arguer called; G10 an empty FREE_SEATS stops free_argue.sh.
# Lane 600: every case's lane folder is given the committed fixture fixtures/spec-check/good-min.md as its SPEC.md,
# because argue.sh now checks the spec's shape before it starts a model; G11 is the one case with a spec that does not pass —
# exit 1, no model asked, no SEAT line, and logs/spec-check.log ending exit=1.
# Lane 907: argue.sh takes an optional gate folder and then checks the spec against the gate's tree (--root); G13–G22 are
# its cases, each on a scratch copy of the kit whose own tree holds no excerpt file, so the root that was read shows in the answer;
# their stderr is read apart from stdout (ERR_FILE), and their models' calls are counted in a call log each invocation starts without.
: "${PIPELINE_WORK:?PIPELINE_WORK is not set: the checks keep their scratch folders under it}"
R="$(cd "$1" && pwd)"; C="$(cd "$(dirname "$0")" && pwd)"; GOOD_SPEC="$C/fixtures/spec-check/good-min.md"
source "$(dirname "$0")/env.check.sh"
[ -f "$GOOD_SPEC" ] || { echo "STOP: no $GOOD_SPEC — the lane folders' valid plan"; exit 1; }
P="$R/tools/pipeline"; mkdir -p "$PIPELINE_WORK/checks-work" && W="$(cd "$PIPELINE_WORK/checks-work" && pwd)/argue"; rm -rf "$W"; mkdir -p "$W/data/OpenAI/Codex/bin/1" "$W/bin"
export FREE_SEATS=on
failed=0
ok() { echo "PASS $1"; }; ko() { echo "FAIL $1 — $2"; failed=1; }
show() { echo "exit $RC «$(tr '\n' '|' <<<"$OUT" | sed "s|$W|<work>|g" | cut -c1-600)» calls «$({ tr '\n' '|' < "$STUB_CALLS"; } 2>/dev/null | cut -c1-300)»"; }

# Codex's stand-in: CODEX_STUB=answer (the default) writes the file -o names, nofile writes none; both wait for a free arguer's call
# — up to CODEX_WAIT tries of 0.2 s (150; 0 where no free arguer is asked).
cat > "$W/data/OpenAI/Codex/bin/1/codex.exe" <<'STUB'
#!/bin/bash
echo "codex start" >> "$STUB_CALLS"
seen=unseen; for i in $(seq 1 "${CODEX_WAIT:-150}"); do grep -qE '^(opencode|direct) ' "$STUB_CALLS" && { seen=seen; break; }; sleep 0.2; done
cat > /dev/null
out=""; while [ $# -gt 0 ]; do [ "$1" = -o ] && out="$2"; shift; done
[ "${CODEX_STUB:-answer}" = answer ] && echo "stub finding from codex" > "$out"
echo "codex end $seen" >> "$STUB_CALLS"
STUB
# the free side's python, behind stub-direct.sh: the boundary check is held until Codex's stand-in has started — every other
# python call (argue.sh's own spec check, which runs before either script) goes straight through
cat > "$W/bin/held-python" <<'STUB'
#!/bin/bash
case "$*" in
  *boundary_check.py*) ;;
  *) exec "$TRUE_PYTHON" "$@";;
esac
seen=unseen; for i in $(seq 1 150); do grep -q '^codex start' "$STUB_CALLS" && { seen=seen; break; }; sleep 0.2; done
echo "free go $seen" >> "$STUB_CALLS"
exec "$TRUE_PYTHON" "$@"
STUB
chmod +x "$W/data/OpenAI/Codex/bin/1/codex.exe" "$W/bin/held-python"
# new_case <name>: $CASE/Lx with a spec and a prompt, an empty calls log
new_case() {
  CASE="$W/$1"; mkdir -p "$CASE/Lx"; export STUB_CALLS="$CASE/calls.log"; : > "$STUB_CALLS"
  cp "$GOOD_SPEC" "$CASE/Lx/SPEC.md"; echo "argue prompt" > "$CASE/Lx/PROMPT_ARGUE.md"
}
# run [VAR=value …] -- <kit folder> <arguments>: argue.sh of that folder on this case — OUT and RC; OUT holds stdout and stderr
# together, in order, unless ERR_FILE names a file: then stderr goes to that file alone and OUT holds stdout (lane 907, A4)
run() {
  local -a pre=(); while [ "$1" != -- ]; do pre+=("$1"); shift; done; shift
  local -a argue=(env PATH="$STUB_DIRECT_DIR:$PATH" TRUE_PYTHON="$REAL_PYTHON" REAL_PYTHON="$W/bin/held-python" LOCALAPPDATA="$W/data" PIPELINE_WORK="$CASE" "${pre[@]}" bash "$1/argue.sh" "${@:2}")
  if [ -n "$ERR_FILE" ]; then OUT=$("${argue[@]}" 2>"$ERR_FILE"); else OUT=$("${argue[@]}" 2>&1); fi; RC=$?; OUT=${OUT//$'\r'/}
}
order() { grep -nE "$1" "$STUB_CALLS" | head -1 | cut -d: -f1; }

new_case G1; run STUB_DIRECT=answer STUB_OPENCODE=answer -- "$P" Lx
start=$(order '^codex start'); go=$(order '^free go'); call=$(order '^(opencode|direct) '); end=$(order '^codex end')
[ -n "$start" ] && [ -n "$call" ] && [ -n "$end" ] && [ "$start" -lt "$call" ] && [ "$call" -lt "$end" ] && grep -qx 'codex end seen' "$STUB_CALLS" && grep -qx 'free go seen' "$STUB_CALLS" \
  && ok "G1 both scripts are started for the folder, together: Codex's stand-in had started before the free arguers' stubs were called, and it ended only after one was — neither waited out its 30 seconds" || ko G1 "$(show)"

[ $RC = 0 ] && grep -q 'stub finding from codex' "$CASE/Lx/ARGUE-codex.md" 2>/dev/null && grep -q 'stub finding' "$CASE/Lx/ARGUE-mimo.md" 2>/dev/null && grep -q 'stub finding' "$CASE/Lx/ARGUE-deepseek.md" 2>/dev/null \
  && [ "$(grep -c '^codex start' "$STUB_CALLS")" = 1 ] && [ "$(grep -c '^opencode ' "$STUB_CALLS")" = 2 ] && [ "$(grep -c '^direct ' "$STUB_CALLS")" = 0 ] \
  && ok "G2 both ran: exit 0, Codex's answer and the two starters' answers (DeepSeek and MiMo, both through opencode) are in the lane folder, each asked once, no bench model asked" || ko G2 "$(show) files: $(ls "$CASE/Lx" | tr '\n' ' ')"

seat=$(grep '^SEAT argue ' "$CASE/Lx/logs/argue-free.log" 2>/dev/null | tail -n 1)
grep -q '^codex exit=0$' <<<"$OUT" && grep -q '^free argue done$' <<<"$OUT" && [ -n "$seat" ] && [ "$(grep -cxF "$seat" <<<"$OUT")" -ge 1 ] && [ "$(tail -n 1 <<<"$OUT")" = "$seat" ] && grep -q 'answered=2 asked=2' <<<"$seat" \
  && grep -q 'codex exit=0' "$CASE/Lx/logs/argue-codex.log" && ok "G3 it prints each script's last lines and, last, the argue seat's line (answered=2 asked=2); each script's whole output is in logs/argue-codex.log and logs/argue-free.log" || ko G3 "$(show)"

new_case G4; run STUB_DIRECT=fail STUB_OPENCODE=silent -- "$P" Lx
grep -q 'SEAT argue answered=0 asked=4' <<<"$OUT" && [ $RC = 0 ] && ok "G4 every free arguer silent, Codex answering: still exit 0 — a silent model is the seat's business — and the seat's line says answered=0 asked=4, the last resort's sign" || ko G4 "$(show)"

new_case G5; run CODEX_STUB=nofile STUB_DIRECT=answer STUB_OPENCODE=answer -- "$P" Lx
codex_rc=$(cd "$CASE/Lx" && ls ./ARGUE-codex.md >/dev/null 2>&1; echo $?)
[ $RC != 0 ] && [ $RC = "$codex_rc" ] && grep -q 'answered=2 asked=2' <<<"$OUT" && grep -q "^== argue-codex-inline.sh (exit $RC)" <<<"$OUT" && grep -q '^== free_argue.sh (exit 0)' <<<"$OUT" \
  && ok "G5 one stopped — Codex left no answer, so argue-codex-inline.sh ended $RC while free_argue.sh ended 0: argue.sh exits with the higher code, $RC, and still prints the seat's line" || ko G5 "$(show) codex's own code: $codex_rc"

# a copy of the kit whose argue-free.sh is a stand-in that fails with 7: free_argue.sh passes that code on
new_case G6; K="$CASE/kit/tools/pipeline"; mkdir -p "$K"; cp "$P"/*.sh "$P"/*.py "$K/" 2>/dev/null
printf '%s\n' '#!/bin/bash' 'echo "opencode stand-in" >> "$STUB_CALLS"' 'echo "SEAT argue answered=0 asked=0 :: deepseek=not-asked(error: stand-in) ; mimo=not-asked(error: stand-in) ; gpt-oss=not-asked(error: stand-in) ; minimax=not-asked(error: stand-in)"' 'exit 7' > "$K/argue-free.sh"
run CODEX_STUB=nofile -- "$K" Lx
[ $RC = 7 ] && grep -q '^== free_argue.sh (exit 7)' <<<"$OUT" && grep -q 'not-asked(error: stand-in)' <<<"$(tail -n 1 <<<"$OUT")" && ok "G6 both stopped, free_argue.sh with 7 and argue-codex-inline.sh with less: exit 7, the higher of the two" || ko G6 "$(show)"

new_case G7; : > "$STUB_CALLS"
OUT=$(env PIPELINE_WORK="$CASE" bash "$P/argue.sh" 2>&1); RC=$?; usage="$RC $(grep -c '^usage: argue.sh ' <<<"$OUT")"
OUT=$(env PIPELINE_WORK="$CASE" bash "$P/argue.sh" Lnone 2>&1); RC=$?
[ "$usage" = "2 1" ] && [ $RC = 1 ] && grep -q "^no folder .*/Lnone$" <<<"$OUT" && [ ! -e "$CASE/Lnone" ] && [ ! -s "$STUB_CALLS" ] \
  && ok "G7 no argument: the usage line, exit 2; a lane folder that does not exist: «no folder …», exit 1, nothing made and no script started" || ko G7 "usage: $usage; $(show)"

code=$(grep -v '^[[:space:]]*#' "$P/argue.sh" 2>/dev/null)
[ "$(grep -c 'argue-codex-inline\.sh' <<<"$code")" = 1 ] && [ "$(grep -c 'free_argue\.sh' <<<"$code")" = 1 ] && ! grep -qE 'timeout|codex(\.exe| exec)|opencode|direct_call|seat_line|echo "SEAT' <<<"$code" \
  && ok "G8 argue.sh starts the two scripts as they are, each named once, and adds nothing of its own: no second cap (no timeout), no call of a model, no SEAT line of its own" || ko G8 "codex script: $(grep -c 'argue-codex-inline\.sh' <<<"$code"), free script: $(grep -c 'free_argue\.sh' <<<"$code"), other: $(grep -cE 'timeout|codex(\.exe| exec)|opencode|direct_call|seat_line|echo "SEAT' <<<"$code")"

# ---- Lane 278: the free models postponed (seats.sh's default)
new_case G9; OUT=$(env -u FREE_SEATS PATH="$STUB_DIRECT_DIR:$PATH" TRUE_PYTHON="$REAL_PYTHON" REAL_PYTHON="$W/bin/held-python" LOCALAPPDATA="$W/data" PIPELINE_WORK="$CASE" CODEX_WAIT=0 STUB_DIRECT=answer STUB_OPENCODE=answer bash "$P/argue.sh" Lx 2>&1); RC=$?; OUT=${OUT//$'\r'/}
P9="not-asked(postponed by the lead, 2026-11-02)"; seat=$(grep '^SEAT argue ' "$CASE/Lx/logs/argue-free.log" 2>/dev/null | tail -n 1)
[ $RC = 0 ] && grep -q 'stub finding from codex' "$CASE/Lx/ARGUE-codex.md" 2>/dev/null && [ "$(grep -c '^codex start' "$STUB_CALLS")" = 1 ] && ! grep -qE '^(opencode|direct|free go) ' "$STUB_CALLS" \
  && [ "$seat" = "SEAT argue answered=0 asked=0 :: deepseek=$P9 ; mimo=$P9 ; gpt-oss=$P9 ; minimax=$P9" ] && [ "$(tail -n 1 <<<"$OUT")" = "$seat" ] \
  && grep -qx 'free models postponed — free argue skipped' "$CASE/Lx/logs/argue-free.log" && ! ls "$CASE/Lx"/ARGUE-{deepseek,mimo,gpt-oss,minimax}.md >/dev/null 2>&1 \
  && ok "G9 FREE_SEATS unset — seats.sh's default, postponed: Codex's stand-in answers, no opencode, direct call or boundary check is run, the seat's line says answered=0 asked=0 with all four not-asked(postponed by the lead, 2026-11-02), exit 0" || ko G9 "$(show) seat «$seat»"

new_case G10; OUT=$(env PATH="$STUB_DIRECT_DIR:$PATH" PIPELINE_WORK="$CASE" FREE_SEATS= STUB_DIRECT=answer STUB_OPENCODE=answer bash "$P/free_argue.sh" Lx 2>&1); RC=$?; OUT=${OUT//$'\r'/}
[ $RC = 2 ] && grep -q 'neither on nor postponed' <<<"$OUT" && [ ! -s "$STUB_CALLS" ] && [ ! -e "$CASE/Lx/free" ] \
  && ok "G10 FREE_SEATS set to the empty string: free_argue.sh stops with exit 2 and its message before any model call — never read as either value" || ko G10 "$(show)"

# ---- Lane 600: the spec's shape, checked before either script is started
new_case G11; printf '# Lane 600 — a spec in the old shape\n\nIt has none of the ten headings.\n' > "$CASE/Lx/SPEC.md"
run STUB_DIRECT=answer STUB_OPENCODE=answer -- "$P" Lx
tail=$(tail -n 1 "$CASE/Lx/logs/spec-check.log" 2>/dev/null)
[ $RC = 1 ] && [ ! -s "$STUB_CALLS" ] && grep -q '^FAIL S1 ' <<<"$OUT" && [ "$tail" = "exit=1" ] && ! grep -q '^SEAT argue ' <<<"$OUT" \
  && [ ! -e "$CASE/Lx/ARGUE-codex.md" ] && [ ! -e "$CASE/Lx/logs/argue-codex.log" ] \
  && ok "G11 a spec that does not pass spec_check.py: argue.sh prints the failures and exits 1 before either script — no model asked, no SEAT line, no ARGUE file, and logs/spec-check.log ends exit=1" \
  || ko G11 "exit $RC, log tail «$tail», $(show)"

new_case G12; run STUB_DIRECT=answer STUB_OPENCODE=answer -- "$P" Lx
tail=$(tail -n 1 "$CASE/Lx/logs/spec-check.log" 2>/dev/null)
[ $RC = 0 ] && [ "$tail" = "exit=0" ] && grep -q 'spec-check: 0 failure(s)' "$CASE/Lx/logs/spec-check.log" \
  && ok "G12 the fixture spec passes: logs/spec-check.log holds «spec-check: 0 failure(s)» and ends exit=0, and both scripts ran" || ko G12 "exit $RC, log tail «$tail», $(show)"

# ---- a work item (lane 907): the optional gate — the spec's shape is checked against the gate's tree, never the primary's
# The plan these cases argue is R3's: the committed good.md with one «Current code» excerpt of excerpt.txt, its lines 2-3 (the
# lines SC-root quotes) — the excerpt of line 5 and its location taken out here, so no second fixture file is kept.
EXC=tools/pipeline/checks/fixtures/spec-check/excerpt.txt; FENCE='```'; NL=$'\n'
EXC_SPEC=$(tr -d '\r' < "$C/fixtures/spec-check/good.md")
EXC_SPEC=${EXC_SPEC/"- \`$EXC:5\` — its last line.$NL"/}
EXC_SPEC=${EXC_SPEC/"\`$EXC:5-5\`$NL$FENCE${NL}fourth line of the excerpt$NL$FENCE$NL$NL"/}
[ "$(grep -c "^\`$EXC:[0-9]*-[0-9]*\`\$" <<<"$EXC_SPEC")" = 1 ] && grep -qxF "\`$EXC:2-3\`" <<<"$EXC_SPEC" \
  || { echo "STOP: good.md no longer gives a plan with the one excerpt excerpt.txt:2-3 once its line-5 excerpt is taken out"; exit 1; }
EXC_TXT=$(tr -d '\r' < "$C/fixtures/spec-check/excerpt.txt"); EXC_OTHER=${EXC_TXT//of the excerpt/of another excerpt}
USAGE='usage: argue.sh <lane folder under the work folder, e.g. L226> [<gate folder under the lanes folder, e.g. GATE229>]'
# kit_case <name>: a fresh case whose argue.sh is a scratch copy of the kit (its own tree is the case's "primary", holding no excerpt
# file), with R3's plan as its SPEC.md, a lanes folder holding GATE1 and GATE2, and — A4 — its models' call log model-calls.log,
# which every stub appends a line to when it starts (Codex's stand-in «codex start», opencode «opencode run -m <model> …»)
kit_case() {
  rm -rf "$W/$1"; new_case "$1"; rm -f "$STUB_CALLS"; export STUB_CALLS="$CASE/model-calls.log"
  KROOT="$CASE/kit"; K="$KROOT/tools/pipeline"; mkdir -p "$K" "$CASE/lanes/GATE1" "$CASE/lanes/GATE2"
  find "$P" -maxdepth 1 -type f -exec cp {} "$K/" \; ; printf '%s\n' "$EXC_SPEC" > "$CASE/Lx/SPEC.md"
}
# put_excerpt <tree> <text>: the excerpt's file in that tree
put_excerpt() { mkdir -p "$(dirname "$1/$EXC")"; printf '%s\n' "$2" > "$1/$EXC"; }
# gate_run [<argument>…]: argue.sh of the case's scratch kit with its lanes folder (CASE_LANES, else the case's own), answering
# stubs, the call log removed first so each invocation starts with none — OUT (stdout), ERR (stderr) and RC
gate_run() {
  rm -f "$STUB_CALLS"
  ERR_FILE="$CASE/stderr.log" run KIT_LANES="${CASE_LANES:-$CASE/lanes}" STUB_DIRECT=answer STUB_OPENCODE=answer -- "$K" Lx "$@"
  ERR=$(tr -d '\r' < "$CASE/stderr.log")
}
no_spec_log() { [ ! -f "$CASE/Lx/logs/spec-check.log" ]; }
no_call() { [ ! -s "$STUB_CALLS" ]; }
# the usage line alone on stderr, nothing of it on stdout, exit 2
usage_only() { [ $RC -eq 2 ] && [ "$ERR" = "$USAGE" ] && ! grep -qF "usage: argue.sh" <<<"$OUT"; }
# each_model_once: Codex's stand-in started once, and each of the two starters — DeepSeek and MiMo, both through opencode — once; no other
# opencode call and no direct call
calls_of() { grep -cE "$1" "$STUB_CALLS" 2>/dev/null; }
each_model_once() {
  [ "$(calls_of '^codex start')" = 1 ] && [ "$(calls_of '^opencode run -m [^ ]*deepseek')" = 1 ] && [ "$(calls_of '^opencode run -m [^ ]*mimo')" = 1 ] \
    && [ "$(calls_of '^opencode ')" = 2 ] && [ "$(calls_of '^direct ')" = 0 ]
}
log_tail() { tail -n 1 "$CASE/Lx/logs/spec-check.log" 2>/dev/null; }

bad=""
for v in "" " "; do
  kit_case G13; gate_run "$v"
  { usage_only && no_spec_log && no_call; } || bad="$bad [«$v» exit $RC, stderr «$ERR»]"
done
[ -z "$bad" ] && ok "G13 an empty or blank gate, each a fresh case: exit 2, the usage line alone on stderr, no spec-check.log, no model asked" || ko G13 "$bad $(show)"

kit_case G14; gate_run GATE1 extra
usage_only && no_spec_log && no_call \
  && ok "G14 a third argument: exit 2, the usage line alone on stderr, no model asked" || ko G14 "$(show) stderr «$ERR»"

kit_case G15; gate_run GATE404; lanes_here="$(cd "$CASE/lanes" && pwd)"; bad=""
{ [ $RC -eq 1 ] && grep -qxF "no gate $lanes_here/GATE404" <<<"$OUT" && no_spec_log && no_call; } || bad="missing: exit $RC"
kit_case G15; : > "$CASE/lanes/GATE404"; gate_run GATE404
{ [ $RC -eq 1 ] && grep -qxF "no gate $(cd "$CASE/lanes" && pwd)/GATE404" <<<"$OUT" && no_spec_log && no_call; } || bad="$bad; a file: exit $RC"
[ -z "$bad" ] && ok "G15 a gate that is not there, or is a file: exit 1, «no gate <lanes>/GATE404» before the check, no spec-check.log, no model asked" || ko G15 "$bad $(show)"

kit_case G16; put_excerpt "$CASE/lanes/GATE1" "$EXC_TXT"; gate_run GATE1; with_rc=$RC; with_tail=$(log_tail); with_called=0; each_model_once && with_called=1
kit_case G16; put_excerpt "$CASE/lanes/GATE1" "$EXC_TXT"; gate_run
{ [ $with_rc -eq 0 ] && [ "$with_tail" = "exit=0" ] && [ $with_called = 1 ] && [ $RC -eq 1 ] && grep -q 'S11' <<<"$OUT" && no_call; } \
  && ok "G16 the gate's excerpt: with GATE1 the check ends exit=0 and Codex and each starter were asked once; without a gate, the script's own tree lacking the file, exit 1 with S11 and no model asked" \
  || ko G16 "with: exit $with_rc, tail «$with_tail», each once $with_called; without: $(show)"

# A1: the gate given is the one read — GATE2 alone, then GATE2 alone lacking
kit_case G17; put_excerpt "$KROOT" "$EXC_OTHER"; put_excerpt "$CASE/lanes/GATE1" "$EXC_OTHER"; put_excerpt "$CASE/lanes/GATE2" "$EXC_TXT"; gate_run GATE2
a_rc=$RC; a_tail=$(log_tail); a_called=0; each_model_once && a_called=1
kit_case G17; put_excerpt "$KROOT" "$EXC_TXT"; put_excerpt "$CASE/lanes/GATE1" "$EXC_TXT"; put_excerpt "$CASE/lanes/GATE2" "$EXC_OTHER"; gate_run GATE2
{ [ $a_rc -eq 0 ] && [ "$a_tail" = "exit=0" ] && [ $a_called = 1 ] && [ $RC -eq 1 ] && grep -q 'S11' <<<"$OUT" && grep -q 'S11' "$CASE/Lx/logs/spec-check.log" && no_call; } \
  && ok "G17 the requested gate decides: GATE2 holding the quoted lines passes though the primary and GATE1 hold others; GATE2 holding others is refused with S11 though they hold the quoted lines" \
  || ko G17 "a: exit $a_rc, tail «$a_tail», each once $a_called; b: $(show)"

# A2, A10: the gate is one folder name — a path, a dot or a drive prefix is usage, never a lookup
bad=""
for v in . .. ../outside GATE1/sub 'GATE1\sub'; do
  kit_case G18; mkdir -p "$CASE/lanes/GATE1/sub" "$CASE/outside"; gate_run "$v"
  { usage_only && no_spec_log && no_call; } || bad="$bad [«$v» exit $RC, stderr «$ERR»]"
done
[ -z "$bad" ] && ok "G18 a gate name is not a path (., .., ../outside, GATE1/sub, GATE1\sub): exit 2, the usage line alone on stderr, no spec-check.log, no model asked" || ko G18 "$bad"

# A6: an earlier pass never skips the gate check. «Rewritten» is read as the second run's one exit line and no exit=0 left: a log
# the second run appended to would also hold S11 and end exit=1 (lane 907's verify r2)
kit_case G19; put_excerpt "$CASE/lanes/GATE1" "$EXC_TXT"; gate_run GATE1
first_rc=$RC; first_tail=$(log_tail); first_called=0; each_model_once && first_called=1; first_argue=0; [ -e "$CASE/Lx/ARGUE-codex.md" ] && first_argue=1
put_excerpt "$CASE/lanes/GATE1" "$EXC_OTHER"; gate_run GATE1
exit_lines=$(grep -c '^exit=' "$CASE/Lx/logs/spec-check.log" 2>/dev/null)
{ [ $first_rc -eq 0 ] && [ "$first_tail" = "exit=0" ] && [ $first_called = 1 ] && [ $first_argue = 1 ] && [ $RC -eq 1 ] && grep -q 'S11' <<<"$OUT" && grep -q 'S11' "$CASE/Lx/logs/spec-check.log" && [ "$(log_tail)" = "exit=1" ] \
  && [ "$exit_lines" = 1 ] && ! grep -qx 'exit=0' "$CASE/Lx/logs/spec-check.log" && no_call; } \
  && ok "G19 an earlier pass does not skip the gate check: the same call after the gate's file changed exits 1 with S11, the log rewritten — its one exit line exit=1, the first run's exit=0 gone — no model asked" \
  || ko G19 "first: exit $first_rc, tail «$first_tail»; again: $(show), exit lines in the log $exit_lines"

# A7: one argument — the script's own tree, whatever the working folder
kit_case G20; put_excerpt "$KROOT" "$EXC_TXT"; put_excerpt "$CASE/lanes/GATE1" "$EXC_OTHER"; cd "$W"; gate_run; cd "$R"
{ [ $RC -eq 0 ] && [ "$(log_tail)" = "exit=0" ] && each_model_once; }   && ok "G20 one argument still reads the script's own tree: the quoted lines only in the scratch checkout holding spec_check.py, other lines under GATE1, run from a folder outside it: exit 0, exit=0, Codex and each starter asked once"   || ko G20 "$(show) tail «$(log_tail)»"

# lane 907's hunt (r0): a lanes folder that cannot be found stops the argue with lanes_dir's reason and exit 2, the `|| exit 2` form
# of most of the kit's scripts — the gate is never looked up as «/<gate>»
kit_case G21; CASE_LANES="$CASE/no-lanes" gate_run GATE1
{ [ $RC -eq 2 ] && grep -qxF "KIT_LANES=$CASE/no-lanes is not a folder" <<<"$ERR" && ! grep -q '^no gate ' <<<"$OUT" && no_spec_log && no_call; } \
  && ok "G21 no lanes folder: KIT_LANES naming a folder that is not there stops the argue with exit 2 and lanes_dir's reason on stderr, before any gate is looked up — no spec-check.log, no model asked" \
  || ko G21 "$(show) stderr «$ERR»"

# A10: a drive prefix is usage too; and a trailing dot or space (lane 907's verify r4) — Windows drops them, so «. », «.. » and «...»
# name the lanes folder itself and «GATE1.» and «GATE1 » GATE1 by another spelling
bad=""
for v in D: D:GATE1 ". " ".. " "..." "GATE1." "GATE1 "; do
  kit_case G22; gate_run "$v"
  { usage_only && no_spec_log && no_call; } || bad="$bad [«$v» exit $RC, stderr «$ERR»]"
done
[ -z "$bad" ] && ok "G22 a gate name is letters, digits, «-» and «_» only (D:, D:GATE1, «. », «.. », «...», «GATE1.», «GATE1 »): exit 2, the usage line alone on stderr, no spec-check.log, no model asked" || ko G22 "$bad"
exit $failed

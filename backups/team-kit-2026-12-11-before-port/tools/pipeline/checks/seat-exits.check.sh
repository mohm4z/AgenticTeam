#!/bin/bash
# The kit's check of the seat scripts' stops: bash seat-exits.check.sh <tree>
# Runs argue-free.sh, free_argue.sh, hunt-free.sh and free_hunt.sh of <tree> on a missing input, in scratch folders under
# $PIPELINE_WORK/checks-work/seat-exits/. No model is called: every case stops before one, and the stubs of opencode (stub-opencode.sh) and
# of a direct call (stub-direct.sh) would record a call all the same. One line per case, PASS or FAIL; exit 1 when any fails.
# E1–E9 a stop prints its message, then ONE SEAT line, the script's last, «answered=0 asked=0», every label of the seat
# not-asked(error: <reason>), never «skipped», with today's exit code; E3 also: free/'s old files are gone before the stop;
# E10 free_argue.sh passes a failed argue-free.sh on, with the child's one SEAT line; T1–T5 the text and seat_stop itself.
: "${PIPELINE_WORK:?PIPELINE_WORK is not set: the checks keep their scratch folders under it}"
R="$(cd "$1" && pwd)"; source "$(dirname "$0")/env.check.sh"
P="$R/tools/pipeline"; W="$PIPELINE_WORK/checks-work/seat-exits"; rm -rf "$W"; mkdir -p "$W"
source "$P/seats.sh"   # ARGUE_LABELS and HUNT_LABELS: each seat's own labels
failed=0
ok() { echo "PASS $1"; }; ko() { echo "FAIL $1 — $2"; failed=1; }
new_case() { CASE="$W/$1"; mkdir -p "$CASE"; export STUB_CALLS="$CASE/calls.log"; : > "$STUB_CALLS"; }
# run <script> <arguments>: the script of the tree with this case's folder as PIPELINE_WORK; run_no_work: with it unset. OUT and RC
run() { OUT=$(env PATH="$STUB_DIRECT_DIR:$PATH" PIPELINE_WORK="$CASE" bash "$P/$1" "${@:2}" 2>&1); RC=$?; OUT=${OUT//$'\r'/}; }
run_no_work() { OUT=$(env -u PIPELINE_WORK -u KIT_WORK GIT_DIR="$W/no-such-git-dir" PATH="$STUB_DIRECT_DIR:$PATH" bash "$P/$1" "${@:2}" 2>&1); RC=$?; OUT=${OUT//$'\r'/}; }
show() { echo "exit $RC, output «$(tr '\n' '|' <<<"$OUT" | sed "s|$W|<work>|g" | cut -c1-360)»"; }
# stopped <exit> <seat> <reason> <label>…: what every stop must look like; WHY says what is wrong
stopped() {
  local rc="$1" seat="$2" reason="$3" label line; shift 3; WHY=""
  line=$(grep '^SEAT ' <<<"$OUT")
  [ "$RC" = "$rc" ] || WHY="$WHY exit $RC, not $rc;"
  [ "$(grep -c '^SEAT ' <<<"$OUT")" = 1 ] || WHY="$WHY $(grep -c '^SEAT ' <<<"$OUT") SEAT lines;"
  [ "$(tail -n 1 <<<"$OUT" | cut -c1-5)" = "SEAT " ] || WHY="$WHY the SEAT line is not last;"
  grep -qF "SEAT $seat answered=0 asked=0 :: " <<<"$line" || WHY="$WHY no «SEAT $seat answered=0 asked=0»;"
  for label in "$@"; do grep -qF "$label=not-asked(error: $reason)" <<<"$line" || WHY="$WHY $label is not not-asked(error: $reason);"; done
  grep -q skipped <<<"$OUT" && WHY="$WHY the word «skipped»;"
  [ -s "$STUB_CALLS" ] && WHY="$WHY a model was called;"
  [ -z "$WHY" ]
}
old_files() { local d="$1" p="$2" l; shift 2; for l in "$@"; do echo "an old finding" > "$d/$p-$l.md"; echo "answered 5" > "$d/$l.seat"; echo old > "$d/$l.err"; echo old > "$d/$l.log"; done; }
files_in() { ls "$1" | wc -l | tr -d ' '; }

new_case E1; mkdir -p "$CASE/Lx/free"; run argue-free.sh Lx/free
stopped 1 argue "no SPEC.md" $ARGUE_LABELS && grep -qF "no SPEC.md in " <<<"$OUT" && ok "E1 argue-free.sh, no SPEC.md in the folder: its message, one SEAT line (no SPEC.md), exit 1" || ko E1 "$WHY $(show)"

new_case E2; run argue-free.sh Lx/free
stopped 1 argue "no folder" $ARGUE_LABELS && grep -qF "no folder " <<<"$OUT" && ok "E2 argue-free.sh, the folder does not exist: its message, one SEAT line (no folder), exit 1" || ko E2 "$WHY $(show)"

new_case E3; mkdir -p "$CASE/Lx/free"; old_files "$CASE/Lx/free" ARGUE $ARGUE_LABELS; before=$(files_in "$CASE/Lx/free"); run free_argue.sh Lx
stopped 1 argue "no SPEC.md" $ARGUE_LABELS && [ "$before" = 16 ] && [ "$(files_in "$CASE/Lx/free")" = 0 ] \
  && ok "E3 free_argue.sh, no SPEC.md and 16 files of an earlier invocation in free/: one SEAT line (no SPEC.md), exit 1, none of the 16 left" || ko E3 "$WHY free/ held $before, holds $(files_in "$CASE/Lx/free"); $(show)"

new_case E4; mkdir -p "$CASE/Lx/hunt"; echo "hunt prompt" > "$CASE/Lx/hunt/PROMPT_HUNT.md"; run hunt-free.sh Lx/hunt
stopped 1 hunt "no FILE.ts" $HUNT_LABELS && grep -qF "missing FILE.ts in " <<<"$OUT" && ok "E4 hunt-free.sh, no FILE.ts in the folder: its message, one SEAT line (no FILE.ts), exit 1" || ko E4 "$WHY $(show)"

new_case E5; run hunt-free.sh Lx/hunt
stopped 1 hunt "no folder" $HUNT_LABELS && ok "E5 hunt-free.sh, the folder does not exist: one SEAT line (no folder), exit 1" || ko E5 "$WHY $(show)"

new_case E6; mkdir -p "$CASE/Lx/hunt"; printf 'const total = 1\nreturn total\n' > "$CASE/Lx/hunt/FILE.ts"; run free_hunt.sh Lx "$R"
stopped 1 hunt "no SPEC.md" $HUNT_LABELS && ok "E6 free_hunt.sh, an excerpt and no SPEC.md in the lane folder: one SEAT line (no SPEC.md), exit 1" || ko E6 "$WHY $(show)"

new_case E7; run free_argue.sh Lx
stopped 1 argue "no SPEC.md" $ARGUE_LABELS && ok "E7 free_argue.sh, the lane folder does not exist: one SEAT line (no SPEC.md), exit 1" || ko E7 "$WHY $(show)"

new_case E8; bad=""
for s in "argue-free.sh argue Lx/free" "free_argue.sh argue Lx" "hunt-free.sh hunt Lx/hunt" "free_hunt.sh hunt Lx"; do
  set -- $s; run_no_work "$1" "$3"; [ "$2" = argue ] && labels=$ARGUE_LABELS || labels=$HUNT_LABELS
  stopped 2 "$2" "no work folder" $labels && grep -qF "PIPELINE_WORK is not set" <<<"$OUT" || bad="$bad $1:$WHY $(show)"
done
[ -z "$bad" ] && ok "E8 each of the four with PIPELINE_WORK unset: need_work's message, one SEAT line (no work folder), exit 2" || ko E8 "$bad"

new_case E9; bad=""
for s in "argue-free.sh argue" "free_argue.sh argue" "hunt-free.sh hunt" "free_hunt.sh hunt"; do
  set -- $s; run "$1"; [ "$2" = argue ] && labels=$ARGUE_LABELS || labels=$HUNT_LABELS
  stopped 2 "$2" "usage" $labels && grep -qF "usage: $1" <<<"$OUT" || bad="$bad $1:$WHY $(show)"
done
[ -z "$bad" ] && ok "E9 each of the four with no argument: its usage line, one SEAT line (usage), exit 2" || ko E9 "$bad"

# E10: free_argue.sh of the tree beside a child that fails — a copy of the kit whose argue-free.sh is a stub that leaves an answer
# in free/, prints one SEAT error line and exits 1
new_case E10; K="$CASE/kit/tools/pipeline"; mkdir -p "$K" "$CASE/Lx"; cp "$P"/*.sh "$P"/*.py "$K/"
cat > "$K/argue-free.sh" <<'STUB'
#!/bin/bash
echo "stub finding" > "$PIPELINE_WORK/$1/ARGUE-mimo.md"
echo "no SPEC.md in the stub"
echo "SEAT argue answered=0 asked=0 :: deepseek=not-asked(error: no SPEC.md) ; mimo=not-asked(error: no SPEC.md) ; gpt-oss=not-asked(error: no SPEC.md) ; minimax=not-asked(error: no SPEC.md)"
exit 1
STUB
printf 'A plain requirement line with no name in it.\n' > "$CASE/Lx/SPEC.md"; echo "argue prompt" > "$CASE/Lx/PROMPT_ARGUE.md"
OUT=$(env PATH="$STUB_DIRECT_DIR:$PATH" PIPELINE_WORK="$CASE" bash "$K/free_argue.sh" Lx 2>&1); RC=$?; OUT=${OUT//$'\r'/}
stopped 1 argue "no SPEC.md" $ARGUE_LABELS && [ ! -e "$CASE/Lx/ARGUE-mimo.md" ] && [ -s "$CASE/Lx/free/ARGUE-mimo.md" ] && ! grep -q "free argue done" <<<"$OUT" \
  && ok "E10 free_argue.sh when argue-free.sh exits 1 with its SEAT line: exit 1, that one SEAT line last, no answer copied up, no «free argue done»" || ko E10 "$WHY lane files: $(ls "$CASE/Lx" | tr '\n' ' ') $(show)"

# ---- the text, and seat_stop itself
FOUR="argue-free.sh free_argue.sh hunt-free.sh free_hunt.sh"
n=$(cat "$P"/*.sh | grep -c 'echo "SEAT')
[ "$n" = 1 ] && ok "T1 the SEAT line is spelled once in tools/pipeline/*.sh" || ko T1 "$n line(s) hold «echo \"SEAT»"

bare=""; for f in $FOUR; do hits=$(grep -v '^[[:space:]]*#' "$P/$f" | grep -cE '(^|[^[:alnum:]_])exit [12]([^0-9]|$)'); [ "$hits" = 0 ] || bare="$bare $f:$hits"; done
[ -z "$bare" ] && ok "T2 no line of the four scripts holds a bare «exit 1» or «exit 2»" || ko T2 "lines with one:$bare"

clear=$(grep -n 'seat_clear' "$P/free_argue.sh" | grep -v '^[0-9]*:[[:space:]]*#'); spec=$(grep -n 'no SPEC.md' "$P/free_argue.sh" | grep -v '^[0-9]*:[[:space:]]*#' | head -1 | cut -d: -f1)
[ "$(grep -c . <<<"$clear")" = 1 ] && [ -n "$spec" ] && [ "$(cut -d: -f1 <<<"$clear")" -lt "$spec" ] \
  && ok "T3 free_argue.sh holds seat_clear on one line, before the line of «no SPEC.md» (line $(cut -d: -f1 <<<"$clear") < $spec)" || ko T3 "seat_clear at line(s) $(cut -d: -f1 <<<"$clear" | tr '\n' ' '), «no SPEC.md» at line ${spec:-none}"

grep -v '^[[:space:]]*#' "$P/free_argue.sh" | grep -qE 'argue-free\.sh" "\$1/free" \|\| exit \$\?' \
  && ok "T4 free_argue.sh passes argue-free.sh's non-zero exit on (… || exit \$?)" || ko T4 "«$(grep -n 'argue-free.sh" ' "$P/free_argue.sh" | cut -c1-120)»"

mkdir -p "$W/T5/gone"
out=$(cd "$W/T5/gone" && { rmdir "$W/T5/gone" 2>/dev/null; bash -c 'source "$1/common.sh"; source "$1/seats.sh"; seat_stop 7 hunt "no folder" $HUNT_LABELS; echo "not reached"' _ "$P" 2>&1; }); rc=$?
[ "$rc" = 7 ] && [ "${out//$'\r'/}" = "SEAT hunt answered=0 asked=0 :: glm=not-asked(error: no folder) ; qwen=not-asked(error: no folder)" ] && [ "$(find "$W/T5" -type f | wc -l | tr -d ' ')" = 0 ] \
  && ok "T5 seat_stop from a folder that is gone (or empty): the one SEAT line, the exit code it was given, no file left behind" || ko T5 "exit $rc, «$(tr '\n' '|' <<<"$out" | cut -c1-240)», files left: $(find "$W/T5" -type f | wc -l | tr -d ' ')"
exit $failed

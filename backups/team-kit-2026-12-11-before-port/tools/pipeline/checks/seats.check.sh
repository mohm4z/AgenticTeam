#!/bin/bash
# Lane 202 check of the review seats' scripts: bash seats.check.sh <tree>
# Runs argue-free.sh, free_argue.sh, hunt-free.sh and free_hunt.sh of <tree> in scratch folders under seats-work/. No model is
# called: every direct call is refused by a local port (env.check.sh) or taken over by the python stub (stub-direct.sh), and
# opencode is the stub stub-opencode.sh. One line per case, PASS or FAIL; exit 1 when any fails.
# A1–A4, H1, H2, T1–T3 are the spec's cases (A2 and A3 as amendments H2 and H3 word them); A5, A6, H6 are Codex's stale-file
# cases (H4); A7, H4, H5 the skipped steps' SEAT line (H5); H3 Qwen alone on a refused spec (H6); A8, H7 what each direct call
# is given (H1: no effort for Qwen, no spec among its files). Lane 233: DeepSeek V4.1 Flash is the first starter,
# through opencode beside MiMo, and a message over Groq's limit is not-asked(over the provider's limit: …). Lane 248: F1
# every opencode call carries seats.sh's OPENCODE_FENCE, read from the file without running it, and A8 compares whole lines
# with it; F2 no script outside checks/ calls opencode but ask_opencode. Lane 250: F1 and A8 also ask skills=1 — every
# opencode call runs with opencode's discovery of skill folders off.
R="$(cd "$1" && pwd)"; source "$(dirname "$0")/env.check.sh"
P="$R/tools/pipeline"; W="${PIPELINE_WORK:?PIPELINE_WORK is not set}/checks-work/seats"; rm -rf "$W"; mkdir -p "$W"
export FREE_SEATS=on   # Lane 278: these are the free models' cases, asked as before they were postponed (hunt-sol.check.sh has the postponed ones)
failed=0; T3=""
ok() { echo "PASS $1"; }; ko() { echo "FAIL $1 — $2"; failed=1; }
has() { grep -qF -- "$2" <<<"$1"; }
has_line() { grep -qxF -- "$2" <<<"$1"; }
count() { grep -oF -- "$2" <<<"$1" | wc -l | tr -d ' '; }
show() { tail -n 4 <<<"$OUT" | cut -c1-400 | tr '\n' '|'; }
# new_case <name> <spec characters>: $CASE/Lx with SPEC.md, and free/ and hunt/ ready the way the wrappers leave them
new_case() {
  CASE="$W/$1"; mkdir -p "$CASE/Lx/free" "$CASE/Lx/hunt"
  "$REAL_PYTHON" -I -c "import sys; open(sys.argv[1], 'w', encoding='utf-8', newline='\n').write(('A plain requirement line with no name in it.\n' * 2000)[:int(sys.argv[2])])" "$CASE/Lx/SPEC.md" "$2"
  cp "$CASE/Lx/SPEC.md" "$CASE/Lx/free/SPEC.md"; cp "$CASE/Lx/SPEC.md" "$CASE/Lx/hunt/SPEC.md"
  echo "argue prompt" > "$CASE/Lx/PROMPT_ARGUE.md"; echo "argue prompt" > "$CASE/Lx/free/PROMPT_ARGUE.md"; echo "hunt prompt" > "$CASE/Lx/hunt/PROMPT_HUNT.md"
  printf 'const total = items.length + 1\nreturn total\n' > "$CASE/Lx/hunt/FILE.ts"
  export STUB_CALLS="$CASE/calls.log"; : > "$STUB_CALLS"
}
# run [VAR=value …] -- <script> <arguments>: the script of the tree, in this case's scratch folder; OUT and RC
run() {
  local -a pre=(); while [ "$1" != -- ]; do pre+=("$1"); shift; done; shift
  OUT=$(env "${pre[@]}" PIPELINE_WORK="$CASE" bash "$P/$1" "${@:2}" 2>&1); RC=$?; OUT=${OUT//$'\r'/}
}
# the SEAT line is the script's last line and no earlier line holds «skipped» (T3)
seat_last() { [ "$(tail -n 1 <<<"$OUT" | cut -c1-5)" = "SEAT " ] && ! sed '$d' <<<"$OUT" | grep -q skipped || T3="$T3 $1"; }
# the fence seats.sh declares, read without running the file — the one copy of it; an empty read is a printed FAIL
FENCE=$(sed -n "s/^OPENCODE_FENCE='\(.*\)'$/\1/p" "$P/seats.sh")
[ -n "$FENCE" ] || { echo "FAIL LL260: seats.sh declares no OPENCODE_FENCE"; failed=1; }
# stale <folder> <prefix> <label>…: a previous run's answer and state for each label
stale() { local d="$1" p="$2" l; shift 2; for l in "$@"; do echo "an old finding" > "$d/$p-$l.md"; echo "answered 5" > "$d/$l.seat"; echo "old" > "$d/$l.err"; echo "old" > "$d/$l.log"; done; }

# ---- the argue seat
new_case A1 2000; run STUB_OPENCODE=silent -- argue-free.sh Lx/free; seat_last A1; line=$(grep '^SEAT argue ' <<<"$OUT")
has "$line" "SEAT argue answered=0 asked=4" && [ "$(count "$line" 'silent(')" = 4 ] && ok "A1 a short spec, every model silent: answered=0 asked=4, four silent" || ko A1 "$(show)"

new_case A2 2000; run STUB_OPENCODE=answer STUB_OPENCODE_SILENT=opencode/deepseek-v4.1-flash-free -- argue-free.sh Lx/free; seat_last A2; line=$(grep '^SEAT argue ' <<<"$OUT")
has "$line" "SEAT argue answered=1 asked=3" && has "$line" "deepseek=silent(" && has "$line" "mimo=answered("&& has "$line" "gpt-oss=silent(" && has "$line" "minimax=not-asked(not needed)" && [ -s "$CASE/Lx/free/ARGUE-mimo.md" ] \
  && ok "A2 MiMo answers, one starter silent: the first bench model is asked once, the second is not needed (H2) — answered=1 asked=3" || ko A2 "$(show)"

new_case A3 30000; run STUB_OPENCODE=silent -- argue-free.sh Lx/free; seat_last A3; line=$(grep '^SEAT argue ' <<<"$OUT")
has "$line" "SEAT argue answered=0 asked=3" && grep -qE "gpt-oss=not-asked\(over the provider's limit: too long: [0-9]+ characters, limit 24000\)" <<<"$line" && [ "$(wc -c < "$CASE/Lx/free/SPEC.md")" = 30000 ] \
  && ok "A3 a 30,000-character spec: gpt-oss not-asked(over the provider's limit: too long …), the spec not cut (H3), answered=0 asked=3" || ko A3 "$(show)"

new_case A4 2000; run STUB_OPENCODE=silent -- argue-free.sh Lx/free; seat_last A4; line=$(grep '^SEAT argue ' <<<"$OUT")
has "$line" "minimax=silent(exit 1)" && has "$line" "deepseek=silent(" && has "$line" "mimo=silent(" && has "$line" "gpt-oss=silent(" && has "$line" "SEAT argue answered=0 asked=4" \
  && grep -q 'opencode/minimax-m3.1-flash-free' "$STUB_CALLS" && [ -f "$CASE/Lx/free/minimax.log" ] && [ ! -e "$CASE/Lx/free/minimax.err" ] && [ ! -e "$CASE/Lx/free/ARGUE-minimax.md" ] \
  && ok "A4 MiniMax M3.1 Flash silent in its opencode stand-in: minimax=silent(exit 1), its opencode log and no answer; DeepSeek, MiMo and GPT-OSS still asked, answered=0 asked=4" || ko A4 "$(show)"

new_case A5 2000; stale "$CASE/Lx/free" ARGUE deepseek mimo gpt-oss minimax
run STUB_OPENCODE=nofile -- argue-free.sh Lx/free; seat_last A5; line=$(grep '^SEAT argue ' <<<"$OUT")
has "$line" "deepseek=silent(exit 0, no file)" && has "$line" "mimo=silent(exit 0, no file)" && has "$line" "SEAT argue answered=0 asked=4" && ! ls "$CASE/Lx/free"/ARGUE-*.md >/dev/null 2>&1 \
  && ok "A5 old files of every label, opencode exits 0 and writes nothing: deepseek and mimo silent(exit 0, no file), no old answer left (H4)" || ko A5 "$(show) files: $(ls "$CASE/Lx/free" | tr '\n' ' ')"

new_case A6 2000; stale "$CASE/Lx/free" ARGUE gpt-oss minimax; echo "an old finding" > "$CASE/Lx/ARGUE-gpt-oss.md"; echo "an old finding" > "$CASE/Lx/ARGUE-minimax.md"
run PATH="$STUB_DIRECT_DIR:$PATH" STUB_DIRECT=answer STUB_OPENCODE=answer -- free_argue.sh Lx; line=$(grep '^SEAT argue ' <<<"$OUT")
has "$line" "SEAT argue answered=2 asked=2" && has "$line" "gpt-oss=not-asked(not needed)" && has "$line" "minimax=not-asked(not needed)" \
  && [ ! -e "$CASE/Lx/ARGUE-gpt-oss.md" ] && [ ! -e "$CASE/Lx/ARGUE-minimax.md" ] && grep -q 'stub finding' "$CASE/Lx/ARGUE-mimo.md" 2>/dev/null && grep -q 'stub finding' "$CASE/Lx/ARGUE-deepseek.md" 2>/dev/null \
  && ok "A6 both starters answer, old bench files lie around: both bench labels not-asked(not needed), no old bench answer copied up (H4)" || ko A6 "$(show) lane files: $(ls "$CASE/Lx" | tr '\n' ' ')"

new_case A7 2000; echo "Write to someone@example.com about it." >> "$CASE/Lx/SPEC.md"; stale "$CASE/Lx/free" ARGUE mimo; echo "an old finding" > "$CASE/Lx/ARGUE-mimo.md"
run STUB_OPENCODE=answer -- free_argue.sh Lx; line=$(grep '^SEAT argue ' <<<"$OUT")
has "$line" "SEAT argue answered=0 asked=0" && [ "$(count "$line" 'not-asked(the boundary refused the spec)')" = 4 ] && has "$OUT" "skipped" && [ ! -s "$STUB_CALLS" ] && [ ! -e "$CASE/Lx/ARGUE-mimo.md" ] \
  && ok "A7 a spec the boundary refuses: one SEAT line, answered=0 asked=0, four not-asked(the boundary refused the spec), no model called (H5)" || ko A7 "$(show)"

new_case A8 2000; run PATH="$STUB_DIRECT_DIR:$PATH" STUB_DIRECT=silent STUB_OPENCODE=silent -- argue-free.sh Lx/free; calls=$(sort "$STUB_CALLS")
has_line "$calls" "opencode run -m opencode/deepseek-v4.1-flash-free Read ./SPEC.md then read ./PROMPT_ARGUE.md and do exactly what that prompt file says. Write your findings to ./ARGUE-deepseek.md and output nothing else. Respond in English. fence=$FENCE skills=1" \
  && has_line "$calls" "opencode run -m opencode/mimo-v2.6-flash-free Read ./SPEC.md then read ./PROMPT_ARGUE.md and do exactly what that prompt file says. Write your findings to ./ARGUE-mimo.md and output nothing else. Respond in English. fence=$FENCE skills=1" \
  && has_line "$calls" "opencode run -m opencode/minimax-m3.1-flash-free Read ./SPEC.md then read ./PROMPT_ARGUE.md and do exactly what that prompt file says. Write your findings to ./ARGUE-minimax.md and output nothing else. Respond in English. fence=$FENCE skills=1" \
  && has "$calls" "direct groq openai/gpt-oss-120b effort=high files=./PROMPT_ARGUE.md ./SPEC.md" && ! grep -q -- '--variant' <<<"$calls" \
  && [ "$(grep -c '^opencode ' <<<"$calls")" = 3 ] && [ "$(grep -c '^direct ' <<<"$calls")" = 1 ] && [ "$(wc -l <<<"$calls")" = 4 ] \
  && ok "A8 the four argue calls: DeepSeek, MiMo and MiniMax M3.1 Flash through opencode with no --variant, one instruction each naming its own answer file, each fenced with the skill discovery off; GPT-OSS at high, the prompt then the spec" || ko A8 "$(tr '\n' '|' <<<"$calls" | cut -c1-600)"

# ---- the fence (Lane 248, LL260)
new_case F1 2000; run PATH="$STUB_DIRECT_DIR:$PATH" STUB_DIRECT=silent STUB_OPENCODE=silent -- argue-free.sh Lx/free
run PATH="$STUB_DIRECT_DIR:$PATH" STUB_DIRECT=silent STUB_OPENCODE=silent -- hunt-free.sh Lx/hunt; calls=$(grep '^opencode ' "$STUB_CALLS")
fenced=0; while IFS= read -r l; do [ -n "$FENCE" ] && [[ "$l" == *" fence=$FENCE skills=1" ]] && fenced=$((fenced + 1)); done <<<"$calls"
each=0; for m in deepseek-v4.1-flash-free mimo-v2.6-flash-free minimax-m3.1-flash-free glm-5.3-flash-free; do [ "$(grep -cF -- "-m opencode/$m " <<<"$calls")" = 1 ] && each=$((each + 1)); done
[ "$(grep -c '^opencode ' "$STUB_CALLS")" = 4 ] && [ "$fenced" = 4 ] && [ "$each" = 4 ] \
  && ok "F1 LL260: an argue with both starters silent and a hunt make 4 opencode calls — DeepSeek, MiMo, MiniMax, GLM, one each — and every one carries the fence seats.sh declares and skills=1" \
  || ko F1 "LL260, ML113: $fenced of $(grep -c '^opencode ' "$STUB_CALLS") opencode calls carry seats.sh's OPENCODE_FENCE and skills=1, $each of 4 models once: $(sed 's/ Read .* fence=/ … fence=/' <<<"$calls" | tr '\n' '|' | cut -c1-600)"
hits=$(grep -rn --exclude-dir=checks --include='*.sh' --include='*.py' --include='*.js' --include='*.mjs' --include='*.ps1' -- 'opencode run' "$P")
[ "$(grep -c . <<<"$hits")" = 1 ] && grep -qF 'seats.sh:' <<<"$hits" && grep -qF 'OPENCODE_CONFIG_CONTENT="$OPENCODE_FENCE" timeout 600 opencode run' <<<"$hits" \
  && ok "F2 LL260: no script under tools/pipeline outside checks/ holds «opencode run» but ask_opencode's one fenced line" || ko F2 "LL260: $(sed "s|$P/||" <<<"$hits" | tr '\n' '|' | cut -c1-400)"

# ---- the hunt seat
new_case H1 2000; run STUB_OPENCODE=silent -- hunt-free.sh Lx/hunt; seat_last H1; line=$(grep '^SEAT hunt ' <<<"$OUT")
has "$line" "SEAT hunt answered=0 asked=2" && has "$line" "glm=silent(" && has "$line" "qwen=silent(" && ok "H1 both hunters silent: answered=0 asked=2" || ko H1 "$(show)"

new_case H2 2000; run STUB_OPENCODE=answer -- hunt-free.sh Lx/hunt; seat_last H2; line=$(grep '^SEAT hunt ' <<<"$OUT")
has "$line" "SEAT hunt answered=1 asked=2" && has "$line" "glm=answered(" && [ -s "$CASE/Lx/hunt/HUNT-glm.md" ] && [ ! -e "$CASE/Lx/hunt/HUNT-qwen.md" ] && ok "H2 GLM answers: answered=1 asked=2, glm=answered" || ko H2 "$(show)"

new_case H3 2000; echo "Write to someone@example.com about it." >> "$CASE/Lx/SPEC.md"
run STUB_OPENCODE=answer -- free_hunt.sh Lx "$R"; line=$(grep '^SEAT hunt ' <<<"$OUT")
has "$line" "SEAT hunt answered=0 asked=1" && has "$line" "glm=not-asked(the boundary refused the spec)" && has "$line" "qwen=silent(" && ! grep -q skipped <<<"$OUT" && ! grep -q opencode "$STUB_CALLS" && [ ! -e "$CASE/Lx/hunt/SPEC.md" ] \
  && ok "H3 a refused spec with an excerpt: GLM not-asked(the boundary refused the spec), Qwen still asked, no refused copy left, the word «skipped» not printed (H6)" || ko H3 "$(show)"

new_case H4 2000; rm -f "$CASE/Lx/hunt/FILE.ts"; stale "$CASE/Lx/hunt" HUNT glm qwen
run STUB_OPENCODE=answer -- free_hunt.sh Lx "$R"; line=$(grep '^SEAT hunt ' <<<"$OUT")
has "$line" "SEAT hunt answered=0 asked=0" && [ "$(count "$line" 'not-asked(no excerpt)')" = 2 ] && has "$OUT" "skipped" && [ $RC = 0 ] && [ ! -s "$STUB_CALLS" ] && ! ls "$CASE/Lx/hunt"/HUNT-*.md >/dev/null 2>&1 \
  && ok "H4 no excerpt: one SEAT line, answered=0 asked=0, both not-asked(no excerpt), old answers gone, no model called (H5, H4)" || ko H4 "$(show)"

new_case H5 2000; name=$(grep -rhoE '\bclass [A-Z][A-Za-z]{11,}' "$R/backend/Project.Logic" --include=*.cs | head -1 | cut -d' ' -f2); printf 'const first = new %s()\nreturn %s.length\n' "$name" "$name" > "$CASE/Lx/hunt/FILE.ts"
run STUB_OPENCODE=answer -- free_hunt.sh Lx "$R"; line=$(grep '^SEAT hunt ' <<<"$OUT")
[ -n "$name" ] && has "$line" "SEAT hunt answered=0 asked=0" && [ "$(count "$line" 'not-asked(every excerpt line stripped)')" = 2 ] && has "$OUT" "skipped" && [ ! -s "$STUB_CALLS" ] \
  && ok "H5 every excerpt line names one of Project's names ($name): answered=0 asked=0, both not-asked(every excerpt line stripped) (H5)" || ko H5 "name «$name» $(show)"

new_case H6 2000; stale "$CASE/Lx/hunt" HUNT glm qwen
run STUB_OPENCODE=nofile -- hunt-free.sh Lx/hunt; seat_last H6; line=$(grep '^SEAT hunt ' <<<"$OUT")
has "$line" "glm=silent(exit 0, no file)" && has "$line" "SEAT hunt answered=0 asked=2" && ! ls "$CASE/Lx/hunt"/HUNT-*.md >/dev/null 2>&1 \
  && ok "H6 old files of both hunters, opencode exits 0 and writes nothing: glm=silent(exit 0, no file), no old answer left (H4)" || ko H6 "$(show)"

new_case H7 2000; run PATH="$STUB_DIRECT_DIR:$PATH" STUB_DIRECT=answer STUB_OPENCODE=answer -- free_hunt.sh Lx "$R"; line=$(grep '^SEAT hunt ' <<<"$OUT"); calls=$(cat "$STUB_CALLS")
has "$line" "SEAT hunt answered=2 asked=2" && has "$calls" "direct groq qwen/qwen3.8-27b effort=unset files=./PROMPT_HUNT.md ./FILE.ts" && [ "$(grep -c '^direct ' <<<"$calls")" = 1 ] \
  && has "$calls" "opencode run -m opencode/glm-5.3-flash-free Read ./SPEC.md then read ./FILE.ts" && [ "$(tail -n 1 <<<"$OUT" | cut -c1-5)" = "SEAT " ] && ! grep -q skipped <<<"$OUT" \
  && ok "H7 the whole free hunt, both answer: Qwen is given the prompt and the excerpt, no spec and no effort (H1); GLM at its default effort; the SEAT line last" || ko H7 "$(show) calls: $(tr '\n' '|' <<<"$calls" | cut -c1-400)"

# ---- the text
qwen=$(grep -F 'qwen/qwen3.8-27b' "$P/hunt-free.sh" | grep -v '^#')
[ -n "$qwen" ] && ! grep -q 'SPEC\.md' <<<"$qwen" && ok "T1 the line of hunt-free.sh naming qwen/qwen3.8-27b does not name SPEC.md" || ko T1 "«$(cut -c1-200 <<<"$qwen")»"
grep -q 'sleep' "$P/hunt-free.sh" && ko T2 "hunt-free.sh still holds «sleep»: $(grep -n sleep "$P/hunt-free.sh" | head -2 | cut -c1-120)" || ok "T2 hunt-free.sh holds no sleep"
[ -z "$T3" ] && ok "T3 in A1–A5, H1, H2 and H6 the SEAT line is the script's last line and no earlier line holds «skipped»" || ko T3 "not so in:$T3"
exit $failed

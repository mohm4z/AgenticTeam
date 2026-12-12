#!/bin/bash
# The kit's check of verify-sol.sh, verify_answer.py and ask_codex's two new arguments (Lane 702, a work item — Codex Sol verifies
# the coder's report on a trial run): bash verify-sol.check.sh <tools/pipeline folder>
# verify-sol.sh of that folder is run on scratch lane folders under $PIPELINE_WORK/checks-work/verify-sol/, each with a scratch git
# repository as the lane's worktree (bin/ and obj/ ignored, as the repository's own .gitignore does). No model is asked: Codex is a
# stand-in this check writes, found the way common.sh's codex_bin finds the real one (under a fixture LOCALAPPDATA); it records its
# arguments and its stdin and answers by CODEX_STUB — answer (a verdict after a sentence, the default), blocking (a verdict with a
# blocking discrepancy), nojson, fail3 (exit 3), empty, nofile, hang (exit 124, as timeout does), edit / add / delete (a tracked file
# changed, a not-ignored file added, a tracked file deleted, each with a verdict written), bin (outputs under bin/ and obj/ only).
# timeout is a stand-in on PATH that records its limit and runs the rest.
# V1 ask_codex with four and six arguments · V2 usage and each missing input · V3 the prompt · V4 a changed worktree (A1, A4) ·
# V5 verify_answer.py (A5) · V6 the SEAT line last in every case, and the silent and not-asked states · V7 a silent
# Codex whose log ends with an account refusal says so in its SEAT line — the stand-in's CODEX_STUB refuse, refusefar, words, fail1,
# failed — and a python stand-in on PATH records every `refusal` call.
# One line per case, PASS or FAIL; exit 1 when any fails.
: "${PIPELINE_WORK:?PIPELINE_WORK is not set: the checks keep their scratch folders under it}"
P="$(cd "$1" && pwd)" || { echo "FAIL V0 — usage: bash verify-sol.check.sh <tools/pipeline folder>"; exit 1; }
SKILL_PROMPT="$P/../../.claude/skills/pipeline-manual/PROMPT_VERIFY.md"
mkdir -p "$PIPELINE_WORK/checks-work" && W="$(cd "$PIPELINE_WORK/checks-work" && pwd)/verify-sol"; rm -rf "$W"
mkdir -p "$W/data/OpenAI/Codex/bin/1" "$W/none" "$W/tbin"
failed=0
ok() { echo "PASS $1"; }; ko() { echo "FAIL $1 — $2"; failed=1; }
VALID='{"lane": 7, "claimsChecked": 3, "discrepancies": [{"claim": "c", "found": "f", "file": "a.js:1", "severity": "minor"}], "missingFromReport": [], "verdict": "matches-with-minor-gaps"}'
BLOCKING='{"lane": 7, "claimsChecked": 2, "discrepancies": [{"claim": "c", "found": "f", "severity": "blocking"}], "missingFromReport": ["m"], "verdict": "matches"}'
export VALID BLOCKING

# Codex's stand-in
cat > "$W/data/OpenAI/Codex/bin/1/codex.exe" <<'STUB'
#!/bin/bash
printf '%s\n' "$@" > "$CODEX_ARGS"
cat > "$CODEX_STDIN"
out=""; dir=""; prev=""; for a in "$@"; do [ "$prev" = -o ] && out="$a"; [ "$prev" = -C ] && dir="$(cygpath -u "$a")"; prev="$a"; done
verdict() { printf 'I checked the report.\n```json\n%s\n```\n' "$1" > "$out"; }
case "${CODEX_STUB:-answer}" in
  answer|bin) verdict "$VALID";;
  blocking) verdict "$BLOCKING";;
  nojson) echo "no verdict here, only words" > "$out";;
  empty) printf '  \n\n' > "$out";;
  fail3) exit 3;;
  hang) exit 124;;
  refuse) echo "ERROR: insufficient balance on your account"; exit 1;;
  refuselong) printf 'ERROR: insufficient balance on your account %0200d\n' 0; exit 1;;
  refusefar) for n in $(seq 1 60); do [ $n = 3 ] && echo "ERROR: account quota exhausted" || echo "log line $n"; done; exit 1;;
  words) echo "ERROR: account quota exhausted"; verdict "$VALID";;
  fail1) exit 1;;
  failed) echo failed; exit 1;;
  edit) echo "EDITED BY THE VERIFIER" >> "$dir/a.js"; verdict "$VALID";;
  add) echo "ADDED" > "$dir/new.txt"; verdict "$VALID";;
  delete) rm -f "$dir/b.js"; verdict "$VALID";;
esac
[ "${CODEX_STUB:-}" = bin ] && { mkdir -p "$dir/proj/bin/Debug" "$dir/proj/obj"; echo out > "$dir/proj/bin/Debug/t.dll"; echo o > "$dir/proj/obj/t.json"; }
exit 0
STUB
# timeout's stand-in: the limit it was given, then the command
cat > "$W/tbin/timeout" <<'STUB'
#!/bin/bash
echo "$1" > "$TIMEOUT_ARG"; shift; exec "$@"
STUB
chmod +x "$W/data/OpenAI/Codex/bin/1/codex.exe" "$W/tbin/timeout"

g() { git -C "$REPO" "$@"; }
# new_case <name>: $L (the lane folder: SPEC.md, its own PROMPT_VERIFY.md, logs/code-r0.md) and $REPO (the worktree: a.js, b.js,
# c.js committed, bin/ and obj/ ignored)
new_case() {
  CASE="$W/$1"; REPO="$CASE/repo"; L="$CASE/Lx"; mkdir -p "$L/logs" "$REPO"
  export CODEX_ARGS="$CASE/codex.args" CODEX_STDIN="$CASE/codex.stdin" TIMEOUT_ARG="$CASE/timeout.arg"
  printf 'SPEC-LINE-%s, a plain requirement.\n' "$1" > "$L/SPEC.md"; echo "LANE-VERIFY-PROMPT-TEXT" > "$L/PROMPT_VERIFY.md"
  echo "CODE-REPORT-TEXT" > "$L/logs/code-r0.md"
  g init -q && g config core.autocrlf false
  for f in a b c; do printf 'line one of %s\n' $f > "$REPO/$f.js"; done; printf 'bin/\nobj/\n' > "$REPO/.gitignore"
  g add -A && g -c user.name=kit -c user.email=kit@example.invalid commit -q -m base
}
# stale <round>: what an earlier invocation of the round left — the two logs and verify/'s files — each holding a sentinel
stale() { mkdir -p "$L/verify"; local f; for f in "logs/verify-r$1.md" "logs/verify-r$1.json" "verify/sol-prompt-r$1.txt" "verify/sol-answer-r$1.md" verify/sol.seat; do echo "STALE-SENTINEL" > "$L/$f"; done; }
no_logs() { [ ! -e "$L/logs/verify-r${1:-0}.md" ] && [ ! -e "$L/logs/verify-r${1:-0}.json" ]; }
SEATLESS=""
# run [VAR=value …] -- <arguments>: verify-sol.sh of $KIT (default the folder given) on this case — OUT and RC; a run whose last line
# is not its one SEAT line is remembered for V6
run() {
  local -a pre=(); while [ "$1" != -- ]; do pre+=("$1"); shift; done; shift
  OUT=$(env -u FREE_SEATS LOCALAPPDATA="$W/data" PIPELINE_WORK="$CASE" PATH="$W/tbin:$PATH" "${pre[@]}" bash "${KIT:-$P}/verify-sol.sh" "$@" 2>&1); RC=$?; OUT=${OUT//$'\r'/}
  last_is_seat || SEATLESS="$SEATLESS ${CASE##*/}"
}
seat() { grep '^SEAT ' <<<"$OUT"; }
last_is_seat() { [ "$(grep -c '^SEAT ' <<<"$OUT")" = 1 ] && [ "$(tail -n 1 <<<"$OUT" | cut -c1-5)" = "SEAT " ]; }
called() { [ -f "$CASE/codex.args" ] && echo "codex called" || echo "codex not called"; }
show() { echo "exit $RC «$(tr '\n' '|' <<<"$OUT" | sed "s|$W|<work>|g" | cut -c1-600)» $(called); logs/: $(ls "$L/logs" 2>/dev/null | tr '\n' ' ')"; }
# stopped <exit> <reason> [round, or - when the call names none]: a stop — that exit, the SEAT line last with
# sol=not-asked(error: <reason>), no Codex, and no verdict log of the round (A4: removed before the inputs are checked)
stopped() { [ "$RC" = "$1" ] && last_is_seat && [ "$(seat)" = "SEAT verify answered=0 asked=0 :: sol=not-asked(error: $2)" ] && [ ! -f "$CASE/codex.args" ] && { [ "${3:-0}" = - ] || no_logs "${3:-0}"; }; }
pair() { awk -v a="$1" -v b="$2" 'prev == a && $0 == b { f = 1 } { prev = $0 } END { exit !f }' "$CODEX_ARGS" 2>/dev/null; }
# in_order <file> <text>…: each text is in the file, each first found after the one before it
in_order() {
  local file="$1" at=0 n; shift
  for t in "$@"; do n=$(grep -nF -- "$t" "$file" 2>/dev/null | head -n 1 | cut -d: -f1); [ -n "$n" ] && [ "$n" -gt "$at" ] || return 1; at=$n; done
}

# ---- V1 ask_codex: four arguments as before, six pass the sandbox and the limit
new_case V1; mkdir -p "$CASE/seat"; echo "PROMPT" > "$CASE/seat/prompt.txt"
ask() { (cd "$CASE/seat" && rm -f "$CODEX_ARGS" "$TIMEOUT_ARG" && LOCALAPPDATA="$W/data" PATH="$W/tbin:$PATH" CODEX_STUB="$1" P="$P" REPO="$REPO" bash -c 'shift; source "$P/common.sh" && source "$P/seats.sh" && ask_codex sol ./A.md "$REPO" ./prompt.txt "$@"; cat ./sol.seat' -- "$@" 2>&1); }
WIN=$(cygpath -m "$REPO"); OUTFILE="$(cygpath -m "$CASE/seat")/A.md"
want() { printf '%s\n' exec -C "$WIN" -s "$1" -m gpt-6.2-sol -c 'model_reasoning_effort="high"' --skip-git-repo-check -o "$OUTFILE" -; }
four=$(ask answer); four_args=$(cat "$CODEX_ARGS" 2>/dev/null); four_limit=$(cat "$TIMEOUT_ARG" 2>/dev/null)
six=$(ask answer workspace-write 900); six_args=$(cat "$CODEX_ARGS" 2>/dev/null); six_limit=$(cat "$TIMEOUT_ARG" 2>/dev/null)
hung=$(ask hang workspace-write 900); hung4=$(ask hang)
[ "$four_args" = "$(want read-only)" ] && [ "$four_limit" = 600 ] && [[ "$four" == answered* ]] \
  && [ "$six_args" = "$(want workspace-write)" ] && [ "$six_limit" = 900 ] && [[ "$six" == answered* ]] \
  && [[ "$hung" =~ ^silent\ [0-9]+\ no\ answer\ in\ 900\ s$ ]] && [[ "$hung4" =~ ^silent\ [0-9]+\ no\ answer\ in\ 600\ s$ ]] \
  && ok "V1 ask_codex with four arguments runs the same command line as before — exec -C <folder> -s read-only -m gpt-6.2-sol -c model_reasoning_effort=\"high\" --skip-git-repo-check -o <answer> -, under timeout 600; with six, -s workspace-write under timeout 900; a call that runs out says «no answer in 900 s» (600 with four)" \
  || ko V1 "four: $(tr '\n' '|' <<<"$four_args") limit $four_limit seat «$four»; six: $(tr '\n' '|' <<<"$six_args") limit $six_limit seat «$six»; hung «$hung» «$hung4»"

# ---- V2 usage and each missing input
bad=""
i=0
for args in "" "Lx" "Lx REPO" "Lx REPO x" "Lx REPO 01" "Lx REPO 0 big" "Lx REPO 0 small extra"; do
  i=$((i + 1)); new_case "V2-usage-$i"; read -r -a a <<<"${args//REPO/$REPO}"; run -- "${a[@]}"
  stopped 2 usage - && grep -q '^usage: verify-sol.sh ' <<<"$OUT" || bad="$bad «$args»: $(show)"
done
new_case V2-work; OUT=$(env -u FREE_SEATS -u PIPELINE_WORK -u KIT_WORK GIT_DIR="$W/no-such-git-dir" bash "$P/verify-sol.sh" Lx "$REPO" 0 2>&1); RC=$?; OUT=${OUT//$'\r'/}
last_is_seat || SEATLESS="$SEATLESS V2-work"; stopped 2 "no work folder" - || bad="$bad work: $(show)"
new_case V2-spec; stale 0; rm -f "$L/SPEC.md"; run -- Lx "$REPO" 0; stopped 1 "no SPEC.md" || bad="$bad spec: $(show)"
new_case V2-tree; stale 0; run -- Lx "$CASE/no-such-folder" 0; stopped 1 "the worktree is not a folder" || bad="$bad tree: $(show)"
new_case V2-code; stale 0; rm -f "$L/logs/code-r0.md"; run -- Lx "$REPO" 0; stopped 1 "no report logs/code-r0.md" || bad="$bad code: $(show)"
new_case V2-fix; stale 1; run -- Lx "$REPO" 1; stopped 1 "no report logs/fix-r1.md" 1 || bad="$bad fix: $(show)"
new_case V2-fixcode; stale 1; echo FIX > "$L/logs/fix-r1.md"; rm -f "$L/logs/code-r0.md"; run -- Lx "$REPO" 1; stopped 1 "no report logs/code-r0.md" 1 || bad="$bad fix without code: $(show)"
new_case V2-prompt; stale 0; rm -f "$L/PROMPT_VERIFY.md"; KIT="$CASE/kit/tools/pipeline"; mkdir -p "$KIT"; cp "$P"/*.sh "$P"/*.py "$P"/*.json "$KIT/"
run -- Lx "$REPO" 0; KIT=""; stopped 1 "no PROMPT_VERIFY.md" || bad="$bad prompt: $(show)"
[ -z "$bad" ] && ok "V2 each wrong call (no argument, one, two, a round that is no number or has a leading zero, a fourth that is not «small», five) stops with exit 2 and sol=not-asked(error: usage), and no work folder with 2; no SPEC.md, the worktree not a folder, no logs/code-r0.md, round 1 without logs/fix-r1.md, round 1 without logs/code-r0.md, no PROMPT_VERIFY.md in the lane or the skill (1) — each with its reason, no Codex call, and the round's logs/verify-r<k>.md and .json seeded before it gone after (A4)" || ko V2 "$bad"

# ---- V3 the prompt: the opening, then SPEC, PROMPT_VERIFY and the round's reports, in order
new_case V3; stale 0; run -- Lx "$REPO" 0
LOGS_WIN=$(cygpath -m "$L/logs"); WIN=$(cygpath -m "$REPO")
missing=""; for t in "round 0" "$WIN" "$LOGS_WIN" "one JSON object of the shape PROMPT_VERIFY.md gives, and nothing else" 'appsettings*.json' '*.lic' 'tools/postman/postman.settings.json' 'holding a credential' \
  'git add, git commit, git stash, git checkout, git reset, git restore, git switch or git clean' 'changes the index, a branch or a file' 'one test class at a time' 'only under bin/ or obj/' 'deleted before you answer'; do
  head -n 1 "$CODEX_STDIN" 2>/dev/null | grep -qF -- "$t" || missing="$missing «$t»"; done
in_order "$CODEX_STDIN" "round 0" "===== SPEC.md =====" "SPEC-LINE-V3" "===== PROMPT_VERIFY.md =====" "LANE-VERIFY-PROMPT-TEXT" "===== code-r0.md =====" "CODE-REPORT-TEXT" && order0=yes
cmp -s "$CODEX_STDIN" "$L/verify/sol-prompt-r0.txt" && same=yes
new_case V3-fix; stale 1; echo "FIX-REPORT-ONE" > "$L/logs/fix-r1.md"; rm -f "$L/PROMPT_VERIFY.md"; run -- Lx "$REPO" 1
in_order "$CODEX_STDIN" "round 1" "===== SPEC.md =====" "===== PROMPT_VERIFY.md =====" "## What to check" "===== code-r0.md =====" "CODE-REPORT-TEXT" "===== fix-r1.md =====" "FIX-REPORT-ONE" && order1=yes
grep -qF "$(head -n 1 "$SKILL_PROMPT" | tr -d '\r')" "$CODEX_STDIN" && skill=yes
grep -rqs STALE-SENTINEL "$CODEX_STDIN" "$CASE/../V3/codex.stdin" && stale_sent=yes
[ -z "$missing" ] && [ "$order0" = yes ] && [ "$same" = yes ] && [ "$order1" = yes ] && [ "$skill" = yes ] && [ -z "$stale_sent" ] \
  && ok "V3 Codex's stdin is verify/sol-prompt-r<k>.txt: its opening names the round, the worktree and the logs folder, asks one JSON object of PROMPT_VERIFY.md's shape and nothing else, forbids the credential files and every git command that changes the index, a branch or a file, and allows one test class at a time with its outputs under bin/ or obj/; then SPEC.md, PROMPT_VERIFY.md (the lane's own; the skill's when the lane has none) and the reports — code-r0.md, then fix-r1.md in round 1 — each under its «===== <name> =====» line; nothing of an earlier invocation" \
  || ko V3 "missing in the opening:${missing:- none}; order r0 ${order0:-no}, prompt file = stdin ${same:-no}; order r1 ${order1:-no}, skill's prompt ${skill:-no}, stale sent ${stale_sent:-no}"

# ---- V4 a verifier that changes the worktree (A1, A4): exit 3, sol=changed(1 paths), no verdict
bad=""
for c in "edit a.js" "add new.txt" "delete b.js"; do
  mode=${c%% *}; path=${c#* }; new_case "V4-$mode"; stale 0
  echo "A CHANGE MADE BEFORE THE VERIFIER" >> "$REPO/c.js"   # unrelated, already there: neither printed nor counted
  run CODEX_STUB="$mode" -- Lx "$REPO" 0
  listed=$(sed -n '/^the verifier changed the worktree:$/,/^SEAT /p' <<<"$OUT" | sed '1d;$d')
  [ "$RC" = 3 ] && last_is_seat && [ "$(seat)" = "SEAT verify answered=0 asked=1 :: sol=changed(1 paths)" ] && [ "$listed" = "$path" ] \
    && ! grep -q 'c\.js' <<<"$OUT" && no_logs 0 && [ ! -e "$L/verify/sol-answer-r0.md" ] && [ -f "$CASE/codex.args" ] || bad="$bad $mode: listed «$listed» $(show)"
done
new_case V4-bin; stale 0; run CODEX_STUB=bin -- Lx "$REPO" 0
[ "$RC" = 0 ] && [ -f "$REPO/proj/bin/Debug/t.dll" ] && grep -qE '^SEAT verify answered=1 asked=1 :: sol=answered\([0-9]+s\)$' <<<"$(seat)" && [ -f "$L/logs/verify-r0.json" ] || bad="$bad bin: $(show)"
[ -z "$bad" ] && ok "V4 a stand-in Codex that edits a tracked file, adds a not-ignored file or deletes a tracked file — each beside a tracked change made before it ran: exit 3, «the verifier changed the worktree:» and that one path (never the earlier change), sol=changed(1 paths) asked=1 last, and neither logs/verify-r0.md nor .json (seeded before) nor an answer left; outputs under bin/ and obj/ only are no change (answered, the verdict written)" || ko V4 "$bad"

# ---- V5 verify_answer.py (R5, A5)
V5=$(VA="$P/verify_answer.py" SCHEMA="$P/verify-verdict.schema.json" OUTDIR="$W/V5" python -I - <<'PY'
import json, os, subprocess, sys
va, schema, out = os.environ["VA"], os.environ["SCHEMA"], os.environ["OUTDIR"]
os.makedirs(out, exist_ok=True)
valid = json.loads(os.environ["VALID"]); n = [0]; bad = []
def run(text, small=False):
    n[0] += 1; base = os.path.join(out, f"c{n[0]}"); answer = base + ".answer"
    with open(answer, "w", encoding="utf-8", newline="") as f: f.write(text)
    p = subprocess.run([sys.executable, "-I", va, answer, schema, base] + (["small"] if small else []), capture_output=True, text=True)
    lines = (p.stdout + p.stderr).strip().splitlines()
    return p.returncode, lines, base
def refused(name, text):
    rc, lines, base = run(text)
    if not (rc == 1 and len(lines) == 1 and not os.path.exists(base + ".json") and not os.path.exists(base + ".md")):
        bad.append(f"{name}: exit {rc}, {len(lines)} line(s) {lines[:2]}, files {[e for e in ('.json', '.md') if os.path.exists(base + e)]}")
rc, lines, base = run("Before the verdict.\n" + json.dumps(valid) + "\n")
if not (rc == 0 and lines == ["VERDICT matches-with-minor-gaps discrepancies=1 blocking=0"] and json.load(open(base + ".json")) == valid
        and open(base + ".md", encoding="utf-8").read() == "Before the verdict.\n" + json.dumps(valid) + "\n"):
    bad.append(f"valid control: exit {rc} {lines}")
blocking = json.loads(os.environ["BLOCKING"])
rc, lines, base = run(json.dumps(blocking), small=True)
if not (rc == 0 and lines == ["VERDICT matches discrepancies=1 blocking=1"] and json.load(open(base + ".json")) == {**blocking, "standing": True}): bad.append(f"small blocking: {rc} {lines}")
rc, lines, base = run(json.dumps(valid), small=True)
if not (rc == 0 and json.load(open(base + ".json")).get("standing") is False): bad.append(f"small minor: {rc} {lines}")
rc, lines, base = run(json.dumps({**valid, "verdict": "does-not-match", "discrepancies": []}), small=True)
if not (rc == 0 and json.load(open(base + ".json")).get("standing") is False): bad.append(f"small does-not-match: {rc} {lines}")
rc, lines, base = run(json.dumps({**valid, "verdict": "x"}) + "\nand later\n" + json.dumps(valid))
if rc != 0: bad.append("the last object is the one read: an earlier invalid one refused the answer")
refused("the last object invalid, an earlier one valid", json.dumps(valid) + "\nthen\n" + json.dumps({**valid, "lane": "7"}))
refused("no JSON", "no verdict here")
refused("an empty answer", "")
for key in ["state", "other", "standing"]:
    refused(f"extra key {key}", json.dumps({**valid, key: "x"}))
for key in valid:
    refused(f"no {key}", json.dumps({k: v for k, v in valid.items() if k != key}))
for key in ["claim", "found", "severity"]:
    item = {k: v for k, v in valid["discrepancies"][0].items() if k != key}
    refused(f"no discrepancies[0].{key}", json.dumps({**valid, "discrepancies": [item]}))
refused("verdict outside its enum", json.dumps({**valid, "verdict": "fine"}))
refused("severity outside its enum", json.dumps({**valid, "discrepancies": [{**valid["discrepancies"][0], "severity": "major"}]}))
values = {"null": None, "true": True, "0": 0, '"x"': "x", "[]": [], "{}": {}}
allowed = {"number": ["0"], "string": ['"x"'], "enum": [], "array": ["[]"], "object": ["{}"]}
def at(place, value):
    v = json.loads(json.dumps(valid)); item = v["discrepancies"][0]
    if place.startswith("discrepancies[0]."): item[place.split(".")[1]] = value
    elif place == "discrepancies[0]": v["discrepancies"][0] = value
    elif place == "missingFromReport[0]": v["missingFromReport"] = [value]
    else: v[place] = value
    return v
places = {"lane": "number", "claimsChecked": "number", "discrepancies": "array", "discrepancies[0]": "object", "discrepancies[0].claim": "string",
          "discrepancies[0].found": "string", "discrepancies[0].file": "string", "discrepancies[0].severity": "enum", "missingFromReport": "array",
          "missingFromReport[0]": "string", "verdict": "enum"}
cases = 0
for place, kind in places.items():
    for name, value in values.items():
        if name in allowed[kind]: continue
        cases += 1; refused(f"{place} = {name}", json.dumps(at(place, value)))
print(f"typed cases {cases}")
for b in bad: print("BAD " + b)
PY
)
! grep -q '^BAD ' <<<"$V5" && grep -q '^typed cases [1-9]' <<<"$V5" \
  && ok "V5 verify_answer.py: the valid control (a sentence, then the verdict) exits 0, prints VERDICT matches-with-minor-gaps discrepancies=1 blocking=0 and writes the object and the whole answer; small adds standing (true for a blocking item whatever the verdict, false otherwise — does-not-match with no blocking item included); the last object is the one read; no JSON, an empty answer, an array, an extra key (state, standing, other), each required key removed in turn (the discrepancy's too), each enum value outside it, and at each typed place each of null, true, 0, \"x\", [], {} not allowed there ($(grep '^typed cases' <<<"$V5" | cut -d' ' -f3) cases) — each exits 1 with one line and writes neither file" \
  || ko V5 "$(grep '^BAD \|Traceback\|Error' <<<"$V5" | head -n 8 | tr '\n' '|')"

# ---- V6 the SEAT line is the last line in every case; the answered, silent and not-asked states
bad=""
new_case V6-answered; stale 0; run -- Lx "$REPO" 0
[ "$RC" = 0 ] && grep -qE '^SEAT verify answered=1 asked=1 :: sol=answered\([0-9]+s\)$' <<<"$(seat)" && [ "$(tail -n 2 <<<"$OUT" | head -n 1)" = "VERDICT matches-with-minor-gaps discrepancies=1 blocking=0" ] \
  && python -I -c "import json,os,sys; sys.exit(json.load(open(sys.argv[1])) != json.loads(os.environ['VALID']))" "$L/logs/verify-r0.json" && grep -q '^I checked the report.$' "$L/logs/verify-r0.md" \
  && pair -s workspace-write && [ "$(cat "$TIMEOUT_ARG" 2>/dev/null)" = 900 ] && [ -f "$L/verify/sol-r0.log" ] || bad="$bad answered: $(show)"
new_case V6-small; run CODEX_STUB=blocking -- Lx "$REPO" 0 small
[ "$RC" = 0 ] && grep -q '"standing": true' "$L/logs/verify-r0.json" && [ "$(tail -n 2 <<<"$OUT" | head -n 1)" = "VERDICT matches discrepancies=1 blocking=1" ] || bad="$bad small: $(show)"
for c in "fail3 silent(exit 3)" "empty silent(an empty answer)" "nofile silent(exit 0, no file)" "nojson silent(not a verdict: refused: the answer holds no JSON object)"; do
  mode=${c%% *}; state=${c#* }; new_case "V6-$mode"; stale 0; run CODEX_STUB="$mode" -- Lx "$REPO" 0
  [ "$RC" = 0 ] && [ "$(seat)" = "SEAT verify answered=0 asked=1 :: sol=$state" ] && no_logs 0 || bad="$bad $mode: $(show)"
done
new_case V6-nocodex; stale 0; run LOCALAPPDATA="$W/none" -- Lx "$REPO" 0
[ "$RC" = 0 ] && [ "$(seat)" = "SEAT verify answered=0 asked=0 :: sol=not-asked(codex.exe not found)" ] && no_logs 0 || bad="$bad no codex: $(show)"
[ -z "$bad" ] && [ -z "$SEATLESS" ] \
  && ok "V6 every run of this check ended with its one SEAT line; answered: exit 0, the VERDICT line right before it, logs/verify-r0.json the object and .md the whole answer, Codex run with write access under timeout 900, its output in verify/sol-r0.log; small: standing true for a blocking item; Codex exit 3, a blank answer, no file, an answer with no JSON: sol=silent(<why>) asked=1, exit 0, no verdict log; no codex.exe: sol=not-asked(codex.exe not found) asked=0" \
  || ko V6 "${bad:-}${SEATLESS:+ runs whose last line is not their one SEAT line:$SEATLESS}"

# ---- V7 a refusal of the account is told by the SEAT line: only a silent Codex's log is read, its last 20 lines, this round's alone
REALPY=$(command -v python); mkdir -p "$W/pbin"
printf '#!/bin/bash\nfor a in "$@"; do [ "$a" = refusal ] && echo x >> "$PYCALLS"; done\nexec "%s" "$@"\n' "$REALPY" > "$W/pbin/python"; chmod +x "$W/pbin/python"
new_case V-refused; stale 0; run CODEX_STUB=refuse -- Lx "$REPO" 0
[ "$RC" = 0 ] && [[ "$(seat)" =~ ^SEAT\ verify\ answered=0\ asked=1\ ::\ sol=silent\(refused:\ ERROR:\ insufficient\ balance\ on\ your\ account\)$ ]] && no_logs 0 \
  && ok "V-refused a Codex that exits 1 with «ERROR: insufficient balance on your account» as its log's last line: sol=silent(refused: <that line>), asked=1, no verdict log" || ko V-refused "$(show)"
new_case V-refused-long; stale 0; run CODEX_STUB=refuselong -- Lx "$REPO" 0
[ "$(seat)" = "SEAT verify answered=0 asked=1 :: sol=silent(refused: ERROR: insufficient balance on your account 00000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000)" ] \
  && ok "V-refused-long a refusal line of 244 characters: «refused: » and its first 160 characters, the prefix not counted in the 160" || ko V-refused-long "$(show)"
new_case V-refused-far; stale 0; run CODEX_STUB=refusefar -- Lx "$REPO" 0
[[ "$(seat)" =~ sol=silent\(exit\ 1\)$ ]] \
  && ok "V-refused-far the refusal on line 3 of a 60-line log is outside its last 20 lines: sol=silent(exit 1)" || ko V-refused-far "$(show)"
new_case V-answered-words; stale 0; export PYCALLS="$CASE/python.calls"; : > "$PYCALLS"; run PATH="$W/pbin:$W/tbin:$PATH" CODEX_STUB=words -- Lx "$REPO" 0
[[ "$(seat)" == *"sol=answered("* ]] && [ ! -s "$PYCALLS" ] \
  && ok "V-answered-words a Codex that answered with refusal words in its log is answered, and no refusal call of direct_call.py was made" || ko V-answered-words "$(show) python calls: $(wc -c < "$PYCALLS")"
new_case V-silent-empty; stale 0; run CODEX_STUB=fail1 -- Lx "$REPO" 0
[[ "$(seat)" =~ sol=silent\(exit\ 1\)$ ]] \
  && ok "V-silent-empty a Codex that writes nothing and exits 1: sol=silent(exit 1)" || ko V-silent-empty "$(show)"
new_case V-refused-old-round; stale 1; echo FIX > "$L/logs/fix-r1.md"; mkdir -p "$L/verify"; echo "ERROR: insufficient balance on your account" > "$L/verify/sol-r0.log"
run CODEX_STUB=failed -- Lx "$REPO" 1
[[ "$(seat)" =~ sol=silent\(exit\ 1\)$ ]] \
  && ok "V-refused-old-round round 0's log (verify/sol-r0.log) holds a refusal, round 1's log does not: sol=silent(exit 1)" || ko V-refused-old-round "$(show)"
# an answer that is no verdict (verify_answer.py's «refused: …») is no account refusal: its detail never opens with «refused: »,
# which is what lane-run.js reads as Codex's balance or quota (Lane 868, fix round 1)
new_case V-nojson-not-refusal; stale 0; run CODEX_STUB=nojson -- Lx "$REPO" 0
[ "$(seat)" = "SEAT verify answered=0 asked=1 :: sol=silent(not a verdict: refused: the answer holds no JSON object)" ] \
  && ! [[ "$(seat)" =~ sol=silent\(([0-9]+\ )?refused:\  ]] \
  && ok "V-nojson-not-refusal an answer with no JSON object: sol=silent(not a verdict: <verify_answer.py's line>), never read as an account refusal" || ko V-nojson-not-refusal "$(show)"
# ---- V7-* the scope of a later round: verify/tree-r<k> kept; from round 1 the previous blocking items and the fix's changed lines
BLOCK_ONE='{"lane": 7, "claimsChecked": 2, "discrepancies": [{"claim": "BLOCK-ONE", "found": "f", "severity": "blocking"}, {"claim": "MINOR-ONE", "found": "f", "severity": "minor"}], "missingFromReport": [], "verdict": "does-not-match"}'
MINOR_ONLY='{"lane": 7, "claimsChecked": 2, "discrepancies": [{"claim": "MINOR-ONE", "found": "f", "severity": "minor"}], "missingFromReport": [], "verdict": "matches-with-minor-gaps"}'
# round0 <case name> [stub]: the case with its round 0 run (writes verify/tree-r0 and logs/verify-r0.json); then the fix's report
round0() { new_case "$1"; run CODEX_STUB="${2:-answer}" -- Lx "$REPO" 0; echo "FIX-REPORT" > "$L/logs/fix-r1.md"; }
tree_named() { [ -s "$1" ] && [ "$(git -C "$REPO" cat-file -t "$(tr -d '[:space:]' < "$1")" 2>/dev/null)" = tree ]; }

new_case V7-tree; run -- Lx "$REPO" 0
if tree_named "$W/V7-tree/Lx/verify/tree-r0" && grep -qx 'SCOPE full (round 0)' <<<"$OUT"    && [ "$(sed 's/V7-tree/V3/g' "$CODEX_STDIN")" = "$(cat "$W/V3/codex.stdin")" ] && ! grep -q 'previous blocking items\|later round' "$CODEX_STDIN"; then
  ok "V7-tree round 0 keeps verify/tree-r0, a tree of the worktree before Codex; it prints «SCOPE full (round 0)» and its stdin is V3's for the same inputs"
else ko V7-tree "tree-r0 $(cat "$W/V7-tree/Lx/verify/tree-r0" 2>/dev/null) scope «$(grep '^SCOPE' <<<"$OUT")»"; fi

round0 V7-changed edit; changed_rc=$RC; changed_tree=no; [ -e "$L/verify/tree-r0" ] && changed_tree=yes
round0 V7-changed-quiet fail3
if [ "$changed_rc" = 3 ] && [ "$changed_tree" = no ] && tree_named "$L/verify/tree-r0"; then
  ok "V7-changed a verifier that changed the worktree (exit 3) leaves no verify/tree-r0; a silent one that changed nothing leaves one naming a tree"
else ko V7-changed "rc $changed_rc, tree after a change: $changed_tree, after a quiet run: $(cat "$L/verify/tree-r0" 2>/dev/null)"; fi
# a file of an earlier invocation that cannot be removed (a folder at verify/tree-r0's path) stops the run before Codex, so a
# verifier that changes the worktree never leaves an earlier tree-r0 behind for the next round's delta
new_case V7-unremovable; mkdir -p "$L/verify/tree-r0"; echo STALE-SENTINEL > "$L/verify/tree-r0/x"
run CODEX_STUB=edit -- Lx "$REPO" 0
if stopped 1 "cannot prepare verify input" 0 && grep -qx 'cannot prepare verify input: verify/tree-r0' <<<"$OUT" && ! grep -q '^SCOPE' <<<"$OUT"; then
  ok "V7-unremovable a verify/tree-r0 that cannot be removed (a folder at its path) stops with «cannot prepare verify input: verify/tree-r0» (exit 1), no SCOPE line and no Codex"
else ko V7-unremovable "$(show)"; fi

# delta_case <name> <verdict json of round 0>: round 0 run, its verdict replaced, a tracked file edited and a credential file added
delta_case() {
  round0 "$1"; printf '%s\n' "$2" > "$L/logs/verify-r0.json"
  echo "FIX-LINE" >> "$REPO/a.js"; echo "CRED-TEXT" > "$REPO/appsettings.Local.json"
  run -- Lx "$REPO" 1
}
delta_case V7-delta "$BLOCK_ONE"
if grep -qx 'SCOPE delta previous-blocking=1 paths=1 not-shown=1' <<<"$OUT" \
   && in_order "$CODEX_STDIN" "===== fix-r1.md =====" "===== previous blocking items (verify-r0.json) =====" "BLOCK-ONE" "===== the fix's changed lines (round 0 → round 1) =====" "FIX-LINE" \
   && ! grep -q 'MINOR-ONE\|CRED-TEXT' "$CODEX_STDIN" && [ "$(cat "$L/verify/excluded-r1.txt")" = appsettings.Local.json ] \
   && grep -q 'This is a later round' "$CODEX_STDIN" && tree_named "$L/verify/tree-r1" \
   && python -I -c "import json,sys; v=json.load(open(sys.argv[1], encoding='utf-8')); sys.exit(not (len(v)==1 and v[0]['claim']=='BLOCK-ONE'))" "$L/verify/previous-blocking-r1.json"; then delta_ok=yes; fi
delta_case V7-delta-minor "$MINOR_ONLY"
if [ "$delta_ok" = yes ] && grep -qx 'SCOPE delta previous-blocking=0 paths=1 not-shown=1' <<<"$OUT" && [ "$(tr -d '[:space:]' < "$L/verify/previous-blocking-r1.json")" = '[]' ] \
   && in_order "$CODEX_STDIN" "===== previous blocking items (verify-r0.json) =====" "[]" "===== the fix's changed lines"; then
  ok "V7-delta round 1 after round 0's tree and verdict: «SCOPE delta previous-blocking=1 paths=1 not-shown=1», the prompt holds the fix report, then the previous blocking items (the blocking one only), then the changed lines; the minor item and the credential file's text are not in it, the credential's path is in verify/excluded-r1.txt; with a minor item alone the part holds []"
else ko V7-delta "first ${delta_ok:-no}; $(show)"; fi

new_case V7-dir; mkdir -p "$REPO/config"; echo CRED-DIR-TEXT > "$REPO/config/appsettings.Local.json"
run -- Lx "$REPO" 0; printf '%s\n' "$VALID" > "$L/logs/verify-r0.json"; echo "FIX-REPORT" > "$L/logs/fix-r1.md"
rm -rf "$REPO/config"; echo FIX-REGULAR > "$REPO/config"
run -- Lx "$REPO" 1
if grep -qx 'SCOPE delta previous-blocking=0 paths=1 not-shown=1' <<<"$OUT" && grep -q FIX-REGULAR "$CODEX_STDIN" \
   && ! grep -q CRED-DIR-TEXT "$CODEX_STDIN" "$L/verify/changed-r1.diff" && [ "$(cat "$L/verify/excluded-r1.txt")" = config/appsettings.Local.json ]; then
  ok "V7-dir a folder holding a credential file replaced by a regular file: the file's diff is shown, the credential's text never — the per-path diff keeps its deleted descendants out"
else ko V7-dir "$(show)"; fi

round0 V7-empty; printf '%s\n' "$BLOCK_ONE" > "$L/logs/verify-r0.json"; run -- Lx "$REPO" 1
if grep -qx 'SCOPE delta previous-blocking=1 paths=0 not-shown=0' <<<"$OUT" && in_order "$CODEX_STDIN" "===== the fix's changed lines (round 0 → round 1) =====" "no line changed"; then
  ok "V7-empty a fix that changed no line: «SCOPE delta previous-blocking=1 paths=0 not-shown=0» and the one line «no line changed»"
else ko V7-empty "$(show)"; fi

new_case V7-full-1; echo "FIX-REPORT" > "$L/logs/fix-r1.md"; printf '%s\n' "$BLOCK_ONE" > "$L/logs/verify-r0.json"; run -- Lx "$REPO" 1; OUT1=$OUT; STDIN1=$CODEX_STDIN
round0 V7-full-2; echo '{}' > "$L/logs/verify-r0.json"; run -- Lx "$REPO" 1; OUT2=$OUT; STDIN2=$CODEX_STDIN
if grep -qx 'SCOPE full (no tree of round 0)' <<<"$OUT1" && grep -qx 'SCOPE full (no verdict of round 0)' <<<"$OUT2" && ! grep -q '===== previous blocking items' "$STDIN1" "$STDIN2" \
   && ! grep -q 'This is a later round' "$STDIN1" "$STDIN2"; then
  ok "V7-full round 1 without a tree of round 0, or with a verdict file that is {}: «SCOPE full (no tree of round 0)» and «SCOPE full (no verdict of round 0)», no previous-blocking or changed-lines part"
else ko V7-full "«$(grep '^SCOPE' <<<"$OUT1")» «$(grep '^SCOPE' <<<"$OUT2")»"; fi

bad=""
for shape in '[null]' '[{"claim": "c"}]' '[{"claim": NaN, "found": "f", "severity": "blocking"}]'              '[{"claim": "c", "found": "f", "severity": "blocking", "line": 1e400}]' '[{"claim": "c", "found": "f", "severity": "blocking", "line": 0.10000000000000000001}]'; do
  round0 "V7-malformed-$RANDOM"; printf '{"lane": 7, "claimsChecked": 1, "discrepancies": %s, "missingFromReport": [], "verdict": "does-not-match"}\n' "$shape" > "$L/logs/verify-r0.json"; run -- Lx "$REPO" 1
  [ "$(grep '^SCOPE' <<<"$OUT")" = "SCOPE full (no verdict of round 0)" ] && ! grep -q '===== previous blocking items' "$CODEX_STDIN" || bad="$bad $shape: $(grep '^SCOPE' <<<"$OUT")"
done
[ -z "$bad" ] && ok "V7-malformed a previous verdict whose discrepancies hold null, an item with no severity, a NaN (no JSON) or a number with a fraction or an exponent (written back it would not be the same item: 1e400 becomes Infinity) is no verdict: «SCOPE full (no verdict of round 0)», no previous-blocking part" || ko V7-malformed "$bad"

new_case V7-stale; mkdir -p "$L/verify"; echo "FIX-REPORT" > "$L/logs/fix-r1.md"
for f in tree-r1 changed-r1.diff excluded-r1.txt previous-blocking-r1.json; do echo STALE-SENTINEL > "$L/verify/$f"; done
run -- Lx "$REPO" 1
if ! grep -rqs STALE-SENTINEL "$L/verify/tree-r1" "$L/verify/changed-r1.diff" "$L/verify/excluded-r1.txt" "$L/verify/previous-blocking-r1.json" && tree_named "$L/verify/tree-r1"; then
  ok "V7-stale the files of an earlier invocation of round 1 (tree, changed lines, excluded list, previous blocking items) are removed before any check; the tree is written again"
else ko V7-stale "$(show)"; fi

# a valid previous verdict whose blocking items cannot be written (a folder at their path, which the removal of the round's earlier
# files already cannot remove): a stop through not_prepared, never a full scope
round0 V7-unwritable; printf '%s\n' "$BLOCK_ONE" > "$L/logs/verify-r0.json"; mkdir -p "$L/verify/previous-blocking-r1.json"; rm -f "$CASE/codex.args"
run -- Lx "$REPO" 1
if stopped 1 "cannot prepare verify input" 1 && grep -qx 'cannot prepare verify input: verify/previous-blocking-r1.json' <<<"$OUT" && ! grep -q '^SCOPE' <<<"$OUT"; then
  ok "V7-unwritable a valid previous verdict whose blocking items cannot be written stops with «cannot prepare verify input» (exit 1), no SCOPE line and no Codex"
else ko V7-unwritable "$(show)"; fi
# a valid previous verdict whose blocking item holds text UTF-8 cannot encode (a lone surrogate, «\ud800» in the JSON): the same stop
UNENCODABLE='{"lane": 7, "claimsChecked": 1, "discrepancies": [{"claim": "BLOCK-\ud800", "found": "f", "severity": "blocking"}], "missingFromReport": [], "verdict": "does-not-match"}'
round0 V7-unencodable; printf '%s\n' "$UNENCODABLE" > "$L/logs/verify-r0.json"; rm -f "$CASE/codex.args"
run -- Lx "$REPO" 1
if stopped 1 "cannot prepare verify input" 1 && grep -qx 'cannot prepare verify input: verify/previous-blocking-r1.json' <<<"$OUT" && ! grep -q '^SCOPE' <<<"$OUT"; then
  ok "V7-unencodable a valid previous verdict whose blocking item UTF-8 cannot encode stops with «cannot prepare verify input» (exit 1), no SCOPE line and no Codex"
else ko V7-unencodable "$(show)"; fi
# ---- V8: previous-blocking-r<k>.json keeps only the blocking items the fixer was given — those an accepted refute of the
# round before left standing (a refute line of that round after its last hunt line in STATE.jsonl); with no refute file, a refute file
# holding only a hunt finding, or a refute file but no accepted refute line (a hunt by the last resort), every blocking item, in order
TWO_BLOCK='{"lane": 7, "claimsChecked": 3, "discrepancies": [{"claim": "first", "found": "f", "severity": "blocking"}, {"claim": "a minor", "found": "f", "severity": "minor"}, {"claim": "second", "found": "f", "severity": "blocking"}], "missingFromReport": [], "verdict": "does-not-match"}'
REFUTED_FIRST='{"standing": true, "items": [{"source": "verify", "index": 1, "title": "first", "verdict": {"refuted": true, "severity": "note", "inScope": true, "reason": "r"}}, {"source": "verify", "index": 3, "title": "second", "verdict": {"refuted": false, "severity": "high", "inScope": true, "reason": "r"}}]}'
HUNT_ONLY='{"standing": false, "items": [{"source": "glm", "title": "f", "verdict": {"refuted": true, "severity": "low", "inScope": true, "reason": "r"}}]}'
ACCEPTED=$'{"at": "2026-12-06T10:00:00Z", "stage": "hunt", "round": 0, "data": {"seat": null}}\n{"at": "2026-12-06T10:01:00Z", "stage": "refute", "round": 0, "data": null}'
LAST_RESORT=$'{"at": "2026-12-06T10:00:00Z", "stage": "refute", "round": 0, "data": null}\n{"at": "2026-12-06T10:01:00Z", "stage": "hunt", "round": 0, "data": {"lastResort": true}}'
# v8_case <name> <refute file or empty> <STATE.jsonl or empty>: round 0 run, its verdict TWO_BLOCK, then round 1 after a fix
v8_case() {
  round0 "$1"; printf '%s\n' "$TWO_BLOCK" > "$L/logs/verify-r0.json"
  [ -z "$2" ] || printf '%s\n' "$2" > "$L/logs/refute-r0.json"; [ -z "$3" ] || printf '%s\n' "$3" > "$L/STATE.jsonl"
  echo "FIX-LINE" >> "$REPO/a.js"; run -- Lx "$REPO" 1
}
held() { python -I -c 'import json,sys; d=json.load(open(sys.argv[1], encoding="utf-8")); print(len(d), " ".join(i["claim"] for i in d))' "$L/verify/previous-blocking-r1.json" 2>/dev/null; }
v8_case V8-refuted "$REFUTED_FIRST" "$ACCEPTED"; refuted_held=$(held); refuted_scope=$(grep '^SCOPE' <<<"$OUT")
v8_case V8-nofile "" "$ACCEPTED"; nofile_count=$(held | cut -d' ' -f1); nofile_held=$(held); nofile_scope=$(grep '^SCOPE' <<<"$OUT")
v8_case V8-huntonly "$HUNT_ONLY" "$ACCEPTED"; huntonly_count=$(held | cut -d' ' -f1); huntonly_held=$(held); huntonly_scope=$(grep '^SCOPE' <<<"$OUT")
v8_case V8-lastresort "$REFUTED_FIRST" "$LAST_RESORT"; lastresort_held=$(held); lastresort_scope=$(grep '^SCOPE' <<<"$OUT")
if [ "$refuted_held" = '1 second' ] && grep -q 'previous-blocking=1' <<<"$refuted_scope" && [ "$nofile_count" = 2 ] && [ "$huntonly_count" = 2 ] \
   && [ "$nofile_held" = '2 first second' ] && [ "$huntonly_held" = '2 first second' ] && [ "$lastresort_held" = '2 first second' ] \
   && grep -q 'previous-blocking=2' <<<"$nofile_scope" && grep -q 'previous-blocking=2' <<<"$huntonly_scope" && grep -q 'previous-blocking=2' <<<"$lastresort_scope"; then
  ok "V8 round 1 after a refute of round 0 that refuted index 1 and left index 3 standing: previous-blocking-r1.json holds the second item alone and the SCOPE line says previous-blocking=1; with no refute file, one holding only a hunt finding, or the filtering file with no accepted refute line (a last-resort hunt after it), both items in order and previous-blocking=2"
else ko V8 "refuted «$refuted_held» «$refuted_scope»; no file «$nofile_held» «$nofile_scope»; hunt only «$huntonly_held» «$huntonly_scope»; last resort «$lastresort_held» «$lastresort_scope»"; fi
# V8b: a refute line of round 0 with no hunt line of round 0 before it is no accepted refute — every blocking item
NO_HUNT='{"at": "2026-12-06T10:01:00Z", "stage": "refute", "round": 0, "data": null}'
v8_case V8b-nohunt "$REFUTED_FIRST" "$NO_HUNT"; nohunt_held=$(held); nohunt_scope=$(grep '^SCOPE' <<<"$OUT")
if [ "$nohunt_held" = '2 first second' ] && grep -q 'previous-blocking=2' <<<"$nohunt_scope"; then
  ok "V8b round 1 after a STATE.jsonl that holds a refute line of round 0 and no hunt line of round 0, beside the filtering refute file: both items in order and previous-blocking=2"
else ko V8b "no hunt line «$nohunt_held» «$nohunt_scope»"; fi
[ -z "$SEATLESS" ] && ok "V7 every run of V-* ended with its one SEAT line" || ko V7 "runs whose last line is not their one SEAT line:$SEATLESS"
exit $failed

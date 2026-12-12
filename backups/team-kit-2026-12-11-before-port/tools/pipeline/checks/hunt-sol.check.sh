#!/bin/bash
# The kit's check of hunt-sol.sh (Lane 278, a work item — the free models postponed, Codex Sol 6.2 hunts the lane's real change):
# bash hunt-sol.check.sh <tree>
# hunt-sol.sh of <tree> is run on scratch lane folders under $PIPELINE_WORK/checks-work/hunt-sol/, each with a scratch git
# repository as the lane's worktree: HEAD holds the files, the baseline tree adds a gate's uncommitted change on top of HEAD (as
# cut_lane.sh leaves a lane), and the lane's change comes after it. No model is asked: Codex is a stand-in this check writes, found
# the way common.sh's codex_bin finds the real one (under a fixture LOCALAPPDATA); it records its arguments and its stdin and answers
# by CODEX_STUB — answer (the default), fail3 (exit 3), empty (a blank answer), nofile (exit 0, no file). git is the real one, or a
# stand-in on PATH that fails one step (GIT_FAIL: snapshot — write-tree; listing — diff --name-status; diff — the content diff).
# run_checks.sh exports FREE_SEATS=on for the free models' checks: every case here unsets it unless it names a value.
# S1–S3 an answered hunt (the default, postponed, with the variable unset): the SEAT line, Codex's flags, what its stdin holds and
# what it never holds; S4 Codex silent three ways; S5 no codex.exe; S7 nothing to hunt (A8); S8 names a pathspec would misread
# (A10); S9 an input that cannot be prepared (A11); S10 the stops (R4b, A6); S12 a relative PIPELINE_WORK; S11 the switch (R4, A4).
# One line per case, PASS or FAIL; exit 1 when any fails.
: "${PIPELINE_WORK:?PIPELINE_WORK is not set: the checks keep their scratch folders under it}"
R="$(cd "$1" && pwd)"; P="$R/tools/pipeline"
mkdir -p "$PIPELINE_WORK/checks-work" && W="$(cd "$PIPELINE_WORK/checks-work" && pwd)/hunt-sol"; rm -rf "$W"
mkdir -p "$W/data/OpenAI/Codex/bin/1" "$W/none" "$W/gitbin"
failed=0
ok() { echo "PASS $1"; }; ko() { echo "FAIL $1 — $2"; failed=1; }
POSTPONED="not-asked(postponed by the lead, 2026-11-02)"
called() { [ -f "$CASE/codex.args" ] && echo "codex called" || echo "codex not called"; }
show() { echo "exit $RC «$(tr '\n' '|' <<<"$OUT" | sed "s|$W|<work>|g" | cut -c1-500)» $(called); hunt/: $(ls "$L/hunt" 2>/dev/null | tr '\n' ' ')"; }

# Codex's stand-in: its arguments one per line in $CODEX_ARGS, its stdin in $CODEX_STDIN, then the answer CODEX_STUB names
cat > "$W/data/OpenAI/Codex/bin/1/codex.exe" <<'STUB'
#!/bin/bash
printf '%s\n' "$@" > "$CODEX_ARGS"
cat > "$CODEX_STDIN"
out=""; prev=""; for a in "$@"; do [ "$prev" = -o ] && out="$a"; prev="$a"; done
case "${CODEX_STUB:-answer}" in
  answer) echo "stub finding from sol" > "$out";;
  empty) printf '  \n\n' > "$out";;
  fail3) exit 3;;
esac
exit 0
STUB
# git's stand-in: one step fails, every other call is the real git's
REAL_GIT="$(command -v git)"; export REAL_GIT
cat > "$W/gitbin/git" <<'STUB'
#!/bin/bash
case "${GIT_FAIL:-}" in
  snapshot) [[ " $* " == *" write-tree "* ]] && { echo "stand-in: write-tree failed" >&2; exit 1; };;
  listing) [[ " $* " == *" --name-status "* ]] && { echo "stand-in: the listing failed" >&2; exit 1; };;
  diff) [[ " $* " == *" diff "* && " $* " != *" --name-status "* ]] && { echo "stand-in: the diff failed" >&2; exit 1; };;
esac
exec "$REAL_GIT" "$@"
STUB
chmod +x "$W/data/OpenAI/Codex/bin/1/codex.exe" "$W/gitbin/git"

g() { git -C "$REPO" "$@"; }
# new_case <name>: $L (the lane folder: SPEC.md, PROMPT_HUNT.md, baseline.tree) and $REPO (the worktree). HEAD holds a.js, b.js,
# c.js, «src/two words.js», gate.txt, appsettings.json and appsettings.Local.json; the baseline adds gate.txt's uncommitted change,
# which is in the worktree too — so it is never the lane's change.
new_case() {
  CASE="$W/$1"; REPO="$CASE/repo"; L="$CASE/Lx"; mkdir -p "$L" "$REPO/src"
  export CODEX_ARGS="$CASE/codex.args" CODEX_STDIN="$CASE/codex.stdin"
  printf 'SPEC-LINE-%s, a plain requirement.\n' "$1" > "$L/SPEC.md"; echo "HUNT-PROMPT-TEXT" > "$L/PROMPT_HUNT.md"
  g init -q && g config core.autocrlf false
  for f in a b c; do printf 'line one of %s\nline two of %s\n' $f $f > "$REPO/$f.js"; done
  printf 'two words, base\n' > "$REPO/src/two words.js"; printf 'gate base\n' > "$REPO/gate.txt"
  printf '{ "Secrets": "BASE-SECRET" }\n' > "$REPO/appsettings.Local.json"; printf '{ "Secrets": "BASE-SECRET-2" }\n' > "$REPO/appsettings.json"
  g add -A && g -c user.name=kit -c user.email=kit@example.invalid commit -q -m base
  printf 'gate change GATE-ONLY\n' > "$REPO/gate.txt"
  GIT_INDEX_FILE="$CASE/idx" g read-tree HEAD && GIT_INDEX_FILE="$CASE/idx" g add gate.txt && GIT_INDEX_FILE="$CASE/idx" g write-tree > "$L/baseline.tree"; rm -f "$CASE/idx"
}
# lane_change: a staged-only change, an unstaged-only one, a file with both, a new file inside an untracked folder, and a changed
# appsettings.Local.json holding a sentinel
lane_change() {
  printf 'line one of a\nSTAGED-ONLY-CHANGE\n' > "$REPO/a.js"; g add a.js
  printf 'line one of b\nUNSTAGED-ONLY-CHANGE\n' > "$REPO/b.js"
  printf 'line one of c\nSTAGED-PART\n' > "$REPO/c.js"; g add c.js; printf 'line one of c\nSTAGED-PART\nUNSTAGED-PART\n' > "$REPO/c.js"
  mkdir -p "$REPO/newdir/inner"; printf 'NEW-FILE-IN-UNTRACKED-FOLDER\n' > "$REPO/newdir/inner/d.js"
  printf '{ "Secrets": "APPSETTINGS-SENTINEL" }\n' > "$REPO/appsettings.Local.json"
}
# stale: the files an earlier invocation leaves in hunt/, each holding a sentinel
stale() { local f; mkdir -p "$L/hunt"; for f in CHANGE.diff excluded.txt sol-prompt.txt HUNT-sol.md sol.seat sol.log; do echo "STALE-SENTINEL" > "$L/hunt/$f"; done; }
# run [VAR=value …] -- <arguments>: hunt-sol.sh of $KIT (default the tree's kit) on this case, FREE_SEATS unset unless given — OUT and RC
run() {
  local -a pre=(); while [ "$1" != -- ]; do pre+=("$1"); shift; done; shift
  OUT=$(env -u FREE_SEATS LOCALAPPDATA="$W/data" PIPELINE_WORK="$CASE" "${pre[@]}" bash "${KIT:-$P}/hunt-sol.sh" "$@" 2>&1); RC=$?; OUT=${OUT//$'\r'/}
}
seat() { grep '^SEAT ' <<<"$OUT"; }
last_is_seat() { [ "$(grep -c '^SEAT ' <<<"$OUT")" = 1 ] && [ "$(tail -n 1 <<<"$OUT" | cut -c1-5)" = "SEAT " ]; }
# pair <a> <b>: Codex was given argument <a> followed by <b>
pair() { awk -v a="$1" -v b="$2" 'prev == a && $0 == b { f = 1 } { prev = $0 } END { exit !f }' "$CODEX_ARGS" 2>/dev/null; }
# stopped <exit> <reason>: a stop — that exit, one SEAT line last, answered=0 asked=0, all three labels not-asked(error: <reason>), no Codex
stopped() {
  [ "$RC" = "$1" ] && last_is_seat && [ "$(seat)" = "SEAT hunt answered=0 asked=0 :: sol=not-asked(error: $2) ; glm=not-asked(error: $2) ; qwen=not-asked(error: $2)" ] \
    && [ ! -f "$CASE/codex.args" ] && [ ! -e "$L/hunt/HUNT-sol.md" ]
}
has() { grep -qF -- "$1" "$CODEX_STDIN" 2>/dev/null; }

# ---- an answered hunt
new_case S1; lane_change; stale; run -- Lx "$REPO"
[ $RC = 0 ] && last_is_seat && grep -qxE "SEAT hunt answered=1 asked=1 :: sol=answered\([0-9]+s\) ; glm=not-asked\(postponed by the lead, 2026-11-02\) ; qwen=not-asked\(postponed by the lead, 2026-11-02\)" <<<"$(seat)" \
  && [ "$(cat "$L/hunt/HUNT-sol.md" 2>/dev/null)" = "stub finding from sol" ] && grep -qx HUNT-PROMPT-TEXT "$L/hunt/PROMPT_HUNT.md" 2>/dev/null \
  && ok "S1 FREE_SEATS unset (seats.sh's default, postponed), Codex answers: exit 0, HUNT-sol.md is its answer, the lane's PROMPT_HUNT.md is copied into hunt/ for the last resort, and the SEAT line is last — sol answered, glm and qwen $POSTPONED" || ko S1 "$(show)"

WIN=$(cygpath -m "$REPO"); OUTFILE=$(cygpath -m "$L/hunt")/HUNT-sol.md
[ "$(head -n 1 "$CODEX_ARGS" 2>/dev/null)" = exec ] && pair -C "$WIN" && pair -s read-only && pair -m gpt-6.2-sol && pair -c 'model_reasoning_effort="high"' && pair -o "$OUTFILE" \
  && grep -qx -- '--skip-git-repo-check' "$CODEX_ARGS" && [ "$(tail -n 1 "$CODEX_ARGS")" = - ] \
  && ok "S2 one codex exec in the worktree (-C $WIN), read-only, gpt-6.2-sol at high effort, --skip-git-repo-check, the answer to hunt/HUNT-sol.md (-o) and the message on stdin (-)" || ko S2 "arguments: $(tr '\n' '|' < "$CODEX_ARGS" 2>/dev/null | sed "s|$W|<work>|g; s|$(cygpath -m "$W")|<work>|g")"

missing=""; for w in "SPEC-LINE-S1" "===== SPEC.md =====" "===== PROMPT_HUNT.md =====" "HUNT-PROMPT-TEXT" "===== CHANGE.diff =====" "STAGED-ONLY-CHANGE" "UNSTAGED-ONLY-CHANGE" "STAGED-PART" "UNSTAGED-PART" "NEW-FILE-IN-UNTRACKED-FOLDER" \
  'appsettings*.json' '*.lic' 'tools/postman/postman.settings.json' 'holding a credential' 'run no git command that prints file contents' '`git diff`' '`git show`' '`git log -p`' 'appsettings.Local.json'; do has "$w" || missing="$missing «$w»"; done
present=""; for w in GATE-ONLY APPSETTINGS-SENTINEL BASE-SECRET STALE-SENTINEL; do has "$w" && present="$present «$w»"; done
[ -z "$missing" ] && [ -z "$present" ] && [ "$(cat "$L/hunt/excluded.txt" 2>/dev/null)" = appsettings.Local.json ] && grep -F 'appsettings.Local.json' "$CODEX_STDIN" | grep -qF 'not shown' \
  && ok "S3 Codex's stdin holds the spec, the hunt prompt, the credential sentence, the ban on a git command that prints contents, and the four code changes (staged, unstaged, both, a new file in an untracked folder) measured against the baseline — not the gate's change, no line of appsettings.Local.json (named «not shown» and in excluded.txt), nothing of an earlier invocation" \
  || ko S3 "missing:${missing:- none}; present:${present:- none}; excluded.txt «$(tr '\n' '|' < "$L/hunt/excluded.txt" 2>/dev/null)»"

# ---- Codex silent, or not there
bad=""
for c in "fail3 silent(exit 3)" "empty silent(an empty answer)" "nofile silent(exit 0, no file)"; do
  mode=${c%% *}; want=${c#* }; new_case "S4-$mode"; lane_change; run CODEX_STUB="$mode" -- Lx "$REPO"
  [ $RC = 0 ] && last_is_seat && [ "$(seat)" = "SEAT hunt answered=0 asked=1 :: sol=$want ; glm=$POSTPONED ; qwen=$POSTPONED" ] && [ ! -e "$L/hunt/HUNT-sol.md" ] || bad="$bad $mode: $(show)"
done
[ -z "$bad" ] && ok "S4 Codex exits 3, answers blank, or exits 0 with no file: sol=silent(exit 3), silent(an empty answer), silent(exit 0, no file) — answered=0 asked=1, the last resort's sign — and no answer file left" || ko S4 "$bad"

new_case S5; lane_change; run LOCALAPPDATA="$W/none" -- Lx "$REPO"
[ $RC = 0 ] && last_is_seat && [ "$(seat)" = "SEAT hunt answered=0 asked=0 :: sol=not-asked(codex.exe not found) ; glm=$POSTPONED ; qwen=$POSTPONED" ] && [ ! -e "$L/hunt/HUNT-sol.md" ] \
  && ok "S5 no codex.exe under LOCALAPPDATA: sol=not-asked(codex.exe not found), answered=0 asked=0, no HUNT-sol.md" || ko S5 "$(show)"

# ---- nothing to hunt (A8)
new_case S7a; run -- Lx "$REPO"; a="$RC|$(seat)|$(called)|$([ -f "$L/hunt/CHANGE.diff" ] && [ ! -s "$L/hunt/CHANGE.diff" ] && echo empty-diff)|$([ -e "$L/hunt/HUNT-sol.md" ] && echo answer)"
new_case S7b; printf '{ "Secrets": "APPSETTINGS-SENTINEL" }\n' > "$REPO/appsettings.Local.json"; run -- Lx "$REPO"
b="$RC|$(seat)|$(called)|$([ -f "$L/hunt/CHANGE.diff" ] && [ ! -s "$L/hunt/CHANGE.diff" ] && echo empty-diff)|$([ -e "$L/hunt/HUNT-sol.md" ] && echo answer)"
want="0|SEAT hunt answered=0 asked=0 :: sol=not-asked(no change to hunt) ; glm=$POSTPONED ; qwen=$POSTPONED|codex not called|empty-diff|"
[ "$a" = "$want" ] && [ "$b" = "$want" ] && last_is_seat && [ "$(cat "$L/hunt/excluded.txt" 2>/dev/null)" = appsettings.Local.json ] && ! grep -rqs APPSETTINGS-SENTINEL "$L/hunt" \
  && ok "S7 a tree equal to its baseline, and a tree whose only change is appsettings.Local.json: exit 0, sol=not-asked(no change to hunt), answered=0 asked=0, an empty CHANGE.diff, no Codex call, no HUNT-sol.md; the second names the file in excluded.txt and its sentinel is in no file under hunt/" \
  || ko S7 "unchanged «$a»; only appsettings «$b»; excluded «$(cat "$L/hunt/excluded.txt" 2>/dev/null)»; sentinel in: $(grep -rls APPSETTINGS-SENTINEL "$L/hunt" | sed "s|$W|<work>|g" | tr '\n' ' ')"

# ---- names a pathspec would misread (A10)
new_case S8; printf 'two words, TWO-WORDS-CHANGE\n' > "$REPO/src/two words.js"; printf 'BRACKET-NAME-CHANGE\n' > "$REPO/appsettings.[j]son"
printf '{ "Secrets": "APPSETTINGS-JSON-SENTINEL" }\n' > "$REPO/appsettings.json"; run -- Lx "$REPO"
[ $RC = 0 ] && has TWO-WORDS-CHANGE && has BRACKET-NAME-CHANGE && ! has APPSETTINGS-JSON-SENTINEL && ! has BASE-SECRET-2 && [ "$(cat "$L/hunt/excluded.txt" 2>/dev/null)" = appsettings.json ] \
  && ok "S8 a changed «src/two words.js» and a new «appsettings.[j]son» (no .json ending: kept, diffed by its literal name) reach Codex; appsettings.json beside them is excluded — its sentinel nowhere in the message, the one line of excluded.txt" \
  || ko S8 "$(show) excluded «$(tr '\n' '|' < "$L/hunt/excluded.txt" 2>/dev/null)» two words: $(has TWO-WORDS-CHANGE && echo in || echo out), bracket: $(has BRACKET-NAME-CHANGE && echo in || echo out), sentinel: $(has APPSETTINGS-JSON-SENTINEL && echo in || echo out)"

# ---- an input that cannot be prepared (A11): fail-closed, nothing earlier sent
bad=""
new_case S9-prompt; lane_change; stale; KIT="$CASE/kit/tools/pipeline"; mkdir -p "$KIT"; cp "$P"/*.sh "$P"/*.py "$KIT/"; rm -f "$L/PROMPT_HUNT.md"
run -- Lx "$REPO"; KIT=""
stopped 1 "cannot prepare hunt input" && grep -q '^cannot prepare hunt input: ' <<<"$OUT" && ! grep -rqs STALE-SENTINEL "$L/hunt" || bad="$bad prompt: $(show)"
for step in snapshot listing diff; do
  new_case "S9-$step"; lane_change; stale; run PATH="$W/gitbin:$PATH" GIT_FAIL=$step -- Lx "$REPO"
  stopped 1 "cannot prepare hunt input" && grep -q '^cannot prepare hunt input: ' <<<"$OUT" && ! grep -rqs STALE-SENTINEL "$L/hunt" && [ ! -e "$L/hunt/sol-prompt.txt" ] || bad="$bad $step: $(show)"
done
[ -z "$bad" ] && ok "S9 no PROMPT_HUNT.md in the lane folder or the skill, and a snapshot, a path listing or a diff that fails: each prints «cannot prepare hunt input: …» and stops with exit 1 — answered=0 asked=0, no Codex call, no HUNT-sol.md — and no file of an earlier invocation is left in hunt/" || ko S9 "$bad"

# ---- the stops (R4b, A6)
bad=""
new_case S10-usage; run -- Lx; stopped 2 usage && grep -q '^usage: hunt-sol.sh ' <<<"$OUT" || bad="$bad usage: $(show)"
new_case S10-work; lane_change; OUT=$(env -u FREE_SEATS -u PIPELINE_WORK -u KIT_WORK GIT_DIR="$W/no-such-git-dir" bash "$P/hunt-sol.sh" Lx "$REPO" 2>&1); RC=$?; OUT=${OUT//$'\r'/}
stopped 2 "no work folder" || bad="$bad work: $(show)"
new_case S10-spec; lane_change; rm -f "$L/SPEC.md"; run -- Lx "$REPO"; stopped 1 "no SPEC.md" || bad="$bad spec: $(show)"
new_case S10-tree; run -- Lx "$CASE/no-such-folder"; stopped 1 "the worktree is not a folder" || bad="$bad tree: $(show)"
new_case S10-base; lane_change; rm -f "$L/baseline.tree"; run -- Lx "$REPO"; stopped 1 "no baseline tree" || bad="$bad no baseline: $(show)"
new_case S10-junk; lane_change; echo "0123456789abcdef0123456789abcdef01234567" > "$L/baseline.tree"; run -- Lx "$REPO"; stopped 1 "no baseline tree" || bad="$bad junk baseline: $(show)"
[ -z "$bad" ] && ok "S10 the stops, each with its message, one SEAT line last, every label not-asked(error: <reason>) and no Codex call: no arguments (usage, 2), no work folder (2), no SPEC.md (1), the worktree not a folder (1), no baseline.tree or one naming no tree (no baseline tree, 1)" || ko S10 "$bad"

# ---- a relative work folder (fix round 1): the script works in hunt/, so the lane folder is made absolute before it moves there
new_case S12; lane_change
OUT=$(cd "$W" && env -u FREE_SEATS LOCALAPPDATA="$W/data" PIPELINE_WORK=S12 bash "$P/hunt-sol.sh" Lx "$REPO" 2>&1); RC=$?; OUT=${OUT//$'\r'/}
[ $RC = 0 ] && last_is_seat && grep -qxE "SEAT hunt answered=1 asked=1 :: sol=answered\([0-9]+s\) ; glm=not-asked\(postponed by the lead, 2026-11-02\) ; qwen=not-asked\(postponed by the lead, 2026-11-02\)" <<<"$(seat)" \
  && has SPEC-LINE-S12 && has STAGED-ONLY-CHANGE && [ "$(cat "$L/hunt/HUNT-sol.md" 2>/dev/null)" = "stub finding from sol" ] \
  && ok "S12 PIPELINE_WORK given relative (S12, from its parent folder): the lane folder's SPEC.md, baseline.tree and PROMPT_HUNT.md are still found from hunt/ — exit 0, Codex answers, its stdin holds the spec and the change" || ko S12 "$(show)"

# ---- the switch (R4, A4)
bad=""
new_case S11-on; lane_change; run FREE_SEATS=on -- Lx "$REPO"; stopped 2 "free models are on" || bad="$bad on: $(show)"
for v in bogus ""; do
  new_case "S11-x$v"; lane_change; run FREE_SEATS="$v" -- Lx "$REPO"
  [ $RC = 2 ] && grep -q 'neither on nor postponed' <<<"$OUT" && [ ! -f "$CASE/codex.args" ] && [ ! -e "$L/hunt" ] || bad="$bad «$v»: $(show)"
done
[ -z "$bad" ] && ok "S11 FREE_SEATS=on: exit 2, every label not-asked(error: free models are on) — the hunt is free_hunt.sh's; FREE_SEATS=bogus and FREE_SEATS set empty: exit 2 with seats.sh's message before anything is made or asked" || ko S11 "$bad"
exit $failed

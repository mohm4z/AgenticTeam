#!/bin/bash
# seats.sh — sourced after common.sh by argue-free.sh, free_argue.sh, hunt-free.sh, free_hunt.sh, hunt-sol.sh and verify-sol.sh; runs nothing on its own.
# The mechanics of a review seat, written once (who sits in which seat is CLAUDE.md «Claude decides and verifies every other
# model», the review seats; the models and their order are the two *-free.sh scripts). Every function works in the current
# folder. A label is a model's short name; its answer is <ARGUE or HUNT>-<label>.md, and what happened to it in this
# invocation is one line in <label>.seat: «<state> <seconds> <detail>» —
#   answered   the model wrote an answer;
#   silent     a request was sent and it failed or produced no answer (the detail says why);
#   not-asked  no request was sent (no key, a message over the provider's limit, a refused spec, not needed) — a provider's
#              refusal of the message for its size counts as one (direct_call.py's «too large for …», LL252).
# Only a file written by the current invocation is an answer: seat_clear comes first, and a label that is not «answered»
# leaves no answer file.
#   ARGUE_LABELS / HUNT_LABELS            each seat's labels, in the order its SEAT line prints them;
#   OPENCODE_FENCE                        the permissions every opencode call is given (LL260, below);
#   seat_clear <ARGUE or HUNT> <label>…   removes each label's answer, .seat, .err and .log of an earlier invocation;
#   seat_not_asked <reason> <label>…      records each label as not-asked, with the reason;
#   ask_direct <label> <answer file> <provider> <model> <effort or -> <prompt file> <file>…
#                                         one direct call (direct_call.py), ten minutes at most; stderr → <label>.err; an
#                                         exit 2 is not-asked with its last line, a size line («too long: …», the guard, or
#                                         «too large for …», the provider) as not-asked(over the provider's limit: <line>);
#   ask_opencode <label> <answer file> <model> <variant or -> <instruction>
#                                         one opencode call, fenced (OPENCODE_FENCE) with opencode's discovery of skill folders
#                                         off (ML113), ten minutes at most; its output →
#                                         <label>.log;
#   ask_codex <label> <answer file> <working folder> <prompt file> [sandbox] [seconds]
#                                         one codex exec (codex_bin, common.sh) of Codex Sol 6.2 at high effort, in that folder,
#                                         the prompt on stdin; its output → <label>.log; no codex.exe is not-asked(codex.exe not
#                                         found). The sandbox is read-only and the limit 600 seconds unless given — verify-sol.sh
#                                         gives workspace-write and 900 (Azure 2001), so Codex can run a test class; called with four
#                                         arguments the command line is the one it was before the two were added;
#   answer_state <label> <answer file> <exit code> <start in SECONDS> [seconds]
#                                         the state of a call that writes its answer file itself (ask_opencode, ask_codex): 124 is
#                                         silent(no answer in <seconds> s, 600 unless given), another non-zero silent(exit <n>),
#                                         exit 0 with no file or a blank one silent(exit 0, no file) or silent(an empty answer),
#                                         else answered; a silent state whose ./<label>.log ends with an explicit refusal of the
#                                         account (`direct_call.py refusal`, Azure 2001: the one list of those words) reads
#                                         silent(refused: <that line>) in place of the exit or the missing file;
#   seat_line <seat> <label>…             prints «SEAT <seat> answered=<k> asked=<m> :: <label>=<state>(<detail>) ; …»,
#                                         asked = the labels answered, silent or changed (verify-sol.sh: a verifier that was asked
#                                         and changed the worktree); a label with no .seat is not-asked(not needed);
#   seat_stop <exit code> <seat> <reason> <label>…
#                                         a script's stop on a missing input: prints the seat's line with every label
#                                         not-asked(error: <reason>) — answered=0 asked=0 — and exits with the code. It needs no
#                                         folder of the seat's and leaves no file. An error, never a skip (lane-run.js, `failed`).
#   FREE_SEATS / POSTPONED_REASON         the switch of the free models (below) and the reason a postponed label is recorded with.
ARGUE_LABELS="deepseek mimo gpt-oss minimax"
HUNT_LABELS="glm qwen"
# The free models are postponed (Mohammad, 2026-11-02, Azure 1227: «postpone all of them and use the ChatGPT Sol»), until he says to
# bring them back. FREE_SEATS=postponed: free_argue.sh asks no free arguer (Codex argues alone) and a lane's hunt is hunt-sol.sh's —
# Codex Sol 6.2 on the lane's real change — every free label recorded not-asked(postponed by Mohammad, 2026-11-02); FREE_SEATS=on:
# the two seats as they were. To bring them back, change the default below to on. The environment wins (the checks, a one-off run);
# unset means the default, and any other value — the empty string too — stops the script, exit 2, never read as either.
FREE_SEATS="${FREE_SEATS-postponed}"
POSTPONED_REASON="postponed by Mohammad, 2026-11-02"
case "$FREE_SEATS" in on|postponed) ;; *) echo "FREE_SEATS=«$FREE_SEATS» is neither on nor postponed (seats.sh)" >&2; exit 2;; esac
# LL260 (2026-10-21): every opencode call runs fenced. opencode's shell asked for a folder outside its own only on some commands,
# so a free model's «ls -la .. && ls -la ../..» ran and listed the CR work folder; the fence denies the shell outright, the web
# fetch and search, sub-agents and skills, and bounds every read and write to the seat's folder. «shell» stands beside «bash»
# for an opencode that names the tool so (1.18.30 reads «bash» and ignores an unknown key). ask_opencode passes it as
# OPENCODE_CONFIG_CONTENT, above the user's own config, for that one run; the /icode manual calls source this file for it.
OPENCODE_FENCE='{"permission":{"bash":"deny","shell":"deny","webfetch":"deny","websearch":"deny","task":"deny","skill":"deny","external_directory":"deny"}}'

seat_clear() {
  local prefix="$1" label; shift
  for label in "$@"; do rm -f "./$prefix-$label.md" "./$label.seat" "./$label.err" "./$label.log"; done
}

seat_not_asked() {
  local reason="$1" label; shift
  for label in "$@"; do echo "not-asked 0 $reason" > "./$label.seat"; done
}

ask_direct() {
  local label="$1" out="$2" provider="$3" model="$4" effort="$5" began=$SECONDS rc state detail; shift 5
  local -a effort_env=(-u DIRECT_CALL_EFFORT); [ "$effort" = - ] || effort_env=("DIRECT_CALL_EFFORT=$effort")
  env "${effort_env[@]}" timeout 600 python "$PIPE_DIR/direct_call.py" "$provider" "$model" "$@" < /dev/null > "$out" 2> "./$label.err"; rc=$?
  detail=$(tail -n 1 "./$label.err" | tr -d '\r')
  case $rc in
    0) state=answered; detail="";;
    2) state=not-asked; case "$detail" in "too long: "*|"too large for "*) detail="over the provider's limit: $detail";; esac;;
    124) state=silent; detail="no answer in 600 s";;
    *) state=silent;;
  esac
  [ $state = answered ] || { rm -f "$out"; detail="${detail:-exit $rc}"; }
  echo "$state $((SECONDS - began)) $detail" > "./$label.seat"
}

ask_opencode() {
  local label="$1" out="$2" model="$3" variant="$4" instruction="$5" began=$SECONDS rc
  local -a flags=(); [ "$variant" = - ] || flags=(--variant "$variant")
  rm -f "$out"   # an exit 0 that wrote nothing must not find an earlier answer
  # ML113 (2026-10-22): opencode makes an allow rule of every skill folder it discovers (~/.claude/skills, ~/.agents/skills) and
  # its refusal lists every rule to the model, so the account's and the skills' folder names reached it; the discovery is turned
  # off for the run. An assignment held in a variable is not a command prefix, so it is written on the line, not a constant.
  OPENCODE_DISABLE_EXTERNAL_SKILLS=1 OPENCODE_CONFIG_CONTENT="$OPENCODE_FENCE" timeout 600 opencode run -m "$model" "${flags[@]}" "$instruction" < /dev/null > "./$label.log" 2>&1; rc=$?
  answer_state "$label" "$out" $rc $began
}

# The answer file is given to Codex as a full path in Windows' form: -C moves Codex into the working folder, never this one.
ask_codex() {
  local label="$1" out="$2" folder="$3" prompt="$4" sandbox="${5:-read-only}" limit="${6:-600}" began=$SECONDS codex rc
  rm -f "$out"   # an exit 0 that wrote nothing must not find an earlier answer
  codex=$(codex_bin)
  [ -n "$codex" ] || { echo "not-asked 0 codex.exe not found" > "./$label.seat"; return; }
  timeout "$limit" "$codex" exec -C "$(winpath "$folder")" -s "$sandbox" -m gpt-6.2-sol -c 'model_reasoning_effort="high"' --skip-git-repo-check \
    -o "$(winpath "$(cd "$(dirname "$out")" && pwd)/$(basename "$out")")" - < "$prompt" > "./$label.log" 2>&1; rc=$?
  answer_state "$label" "$out" $rc $began "$limit"
}

answer_state() {
  local label="$1" out="$2" rc="$3" began="$4" limit="${5:-600}" state=silent detail="" refused
  if [ "$rc" = 124 ]; then detail="no answer in $limit s"
  elif [ "$rc" != 0 ]; then detail="exit $rc"
  elif [ ! -f "$out" ]; then detail="exit 0, no file"
  elif ! grep -q '[^[:space:]]' "$out"; then detail="an empty answer"
  else state=answered
  fi
  [ $state = answered ] || rm -f "$out"
  if [ $state = silent ] && [ -f "./$label.log" ] && refused=$(python -I "$PIPE_DIR/direct_call.py" refusal "./$label.log"); then detail="refused: $refused"; fi
  echo "$state $((SECONDS - began)) $detail" > "./$label.seat"
}

seat_line() {
  local seat="$1" answered=0 asked=0 parts="" label state seconds detail; shift
  for label in "$@"; do
    if [ -f "./$label.seat" ]; then read -r state seconds detail < "./$label.seat"; else state=not-asked; detail="not needed"; fi
    case "$state" in
      answered) answered=$((answered + 1)); asked=$((asked + 1)); detail="${seconds}s";;
      silent|changed) asked=$((asked + 1));;
    esac
    # A refusal's detail is «refused: » and the line direct_call.py already cut to 160: the cap is the reason's, not the prefix's.
    case "$detail" in
      'refused: '*) detail="refused: ${detail#refused: }"; detail="${detail:0:169}";;
      *) detail="${detail:0:160}";;
    esac
    parts="$parts${parts:+ ; }$label=$state($detail)"
  done
  echo "SEAT $seat answered=$answered asked=$asked :: $parts"
}

seat_stop() {
  local rc="$1" seat="$2" reason="$3" tmp; shift 3
  tmp=$(mktemp -d) && (cd "$tmp" && seat_not_asked "error: $reason" "$@" && seat_line "$seat" "$@")
  rm -rf "$tmp"; exit "$rc"
}

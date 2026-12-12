#!/bin/bash
# argue-free.sh <folder under the work folder, e.g. L193/free> — stage «argue», the argue seat's free models (CLAUDE.md «Claude
# decides and verifies every other model», the review seats); free_argue.sh runs it on the copy of the spec boundary_check.py
# passed (class B, «The pipeline», the boundary), on <work folder>/<folder>/SPEC.md with PROMPT_ARGUE.md (the folder's own,
# else the pipeline-manual skill's), ten minutes per model.
# The starters, asked together: DeepSeek V4.1 Flash and MiMo, both through opencode, given one instruction (argue_instruction).
# Nemotron 3 Ultra left the first seat on 2026-10-17: NVIDIA build answered it 503, 404 or empty; the lead chose DeepSeek V4.1 Flash.
# The bench, asked once and together, one model for each starter that did not answer (silent or not-asked), in this order:
# GPT-OSS 120B (Groq, a direct call at high effort, key GROQ_API_KEY, a message of at most 24,000 characters — a longer one,
# or one Groq refuses for its size, is never cut: the model is not asked), then MiniMax M3.1 Flash (opencode, its default
# effort, the starters' instruction). A bench model that does not answer is not replaced. Keys come from the environment and
# are never printed (direct_call.py).
# Nemotron 3 Super left the bench on 2026-10-21 (NVIDIA build answered 404 for this account, LL258); MiniMax M3.1 Flash took
# it, the lead's choice after a test of three free models.
# Writes, in that folder, ARGUE-<label>.md for each model that answered — labels deepseek, mimo, gpt-oss,
# minimax — with <label>.seat, <label>.err (a direct call) or <label>.log (opencode); an earlier invocation's files are
# removed first. Prints one line, its last: «SEAT argue answered=<k> asked=<m> :: <label>=<state>(<detail>) ; …» (seats.sh).
# A stop on a missing input — the argument or the work folder (exit 2), the folder, SPEC.md or the prompt (exit 1) — prints its
# message, then that line with answered=0 asked=0 and every label not-asked(error: <reason>) (seat_stop): an error, never a skip.
source "$(dirname "${BASH_SOURCE[0]}")/common.sh"
source "$PIPE_DIR/seats.sh"
# argue_instruction <answer file>: what each opencode starter is told — one sentence, so the two cannot drift apart
argue_instruction() { echo "Read ./SPEC.md then read ./PROMPT_ARGUE.md and do exactly what that prompt file says. Write your findings to $1 and output nothing else. Respond in English."; }
[ $# -eq 1 ] || { echo "usage: argue-free.sh <folder under the work folder, e.g. L193/free>" >&2; seat_stop 2 argue "usage" $ARGUE_LABELS; }
WORK_DIR=$(work_dir) || seat_stop 2 argue "no work folder" $ARGUE_LABELS
WS="$WORK_DIR/$1"
cd "$WS" || { echo "no folder $WS"; seat_stop 1 argue "no folder" $ARGUE_LABELS; }
seat_clear ARGUE $ARGUE_LABELS
[ -f ./SPEC.md ] || { echo "no SPEC.md in $WS"; seat_stop 1 argue "no SPEC.md" $ARGUE_LABELS; }
[ -f ./PROMPT_ARGUE.md ] || cp "$SKILL_DIR/PROMPT_ARGUE.md" ./PROMPT_ARGUE.md || seat_stop 1 argue "no PROMPT_ARGUE.md" $ARGUE_LABELS   # a lane's own copy is kept
ask_opencode deepseek ./ARGUE-deepseek.md opencode/deepseek-v4.1-flash-free - "$(argue_instruction ./ARGUE-deepseek.md)" &
ask_opencode mimo ./ARGUE-mimo.md opencode/mimo-v2.6-flash-free - "$(argue_instruction ./ARGUE-mimo.md)" &
wait
MISSING=0; for label in deepseek mimo; do grep -q '^answered ' "./$label.seat" || MISSING=$((MISSING + 1)); done
[ $MISSING -ge 1 ] && ask_direct gpt-oss ./ARGUE-gpt-oss.md groq openai/gpt-oss-120b high ./PROMPT_ARGUE.md ./SPEC.md &
[ $MISSING -ge 2 ] && ask_opencode minimax ./ARGUE-minimax.md opencode/minimax-m3.1-flash-free - "$(argue_instruction ./ARGUE-minimax.md)" &
wait
seat_line argue $ARGUE_LABELS

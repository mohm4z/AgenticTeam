#!/bin/bash
# hunt-free.sh <folder under the work folder, e.g. L193/hunt> — stage «hunt», the hunt seat's two starters (CLAUDE.md «Claude
# decides and verifies every other model», the review seats) on an excerpt that already passed the boundary (free_hunt.sh calls
# it after its checks; run it alone only on a FILE.ts, and a SPEC.md, checked the same way), together, ten minutes each, with
# PROMPT_HUNT.md (the folder's own, else the pipeline-manual skill's). The seat has no bench.
# GLM 5.3 Flash (opencode, its default effort) reads SPEC.md and FILE.ts; with no SPEC.md in the folder — free_hunt.sh removes a copy
# the boundary refused — it is not asked. Qwen 3.8 27B (Groq, a direct call, key GROQ_API_KEY from the environment,
# never printed) is given the prompt and the excerpt and NO spec — Groq refuses a message over 24,000 characters, and the
# hunt's message without the spec is about 5,000. It runs at its default effort, none passed.
# Writes, in that folder, HUNT-glm.md and HUNT-qwen.md — each only when its model answered — with glm.seat, glm.log,
# qwen.seat and qwen.err; an earlier invocation's files are removed first. Prints one line, its last:
# «SEAT hunt answered=<k> asked=<m> :: glm=<state>(<detail>) ; qwen=<state>(<detail>)» (seats.sh).
# A stop on a missing input — the argument or the work folder (exit 2), the folder, the prompt or FILE.ts (exit 1) — prints its
# message, then that line with answered=0 asked=0 and both models not-asked(error: <reason>) (seat_stop): an error, never a skip.
source "$(dirname "${BASH_SOURCE[0]}")/common.sh"
source "$PIPE_DIR/seats.sh"
[ $# -eq 1 ] || { echo "usage: hunt-free.sh <folder under the work folder holding FILE.ts and SPEC.md, e.g. L193/hunt>" >&2; seat_stop 2 hunt "usage" $HUNT_LABELS; }
WORK_DIR=$(work_dir) || seat_stop 2 hunt "no work folder" $HUNT_LABELS
WS="$WORK_DIR/$1"
cd "$WS" || { echo "no folder $WS"; seat_stop 1 hunt "no folder" $HUNT_LABELS; }
seat_clear HUNT $HUNT_LABELS
[ -f ./PROMPT_HUNT.md ] || cp "$SKILL_DIR/PROMPT_HUNT.md" ./PROMPT_HUNT.md || seat_stop 1 hunt "no PROMPT_HUNT.md" $HUNT_LABELS   # a lane's own copy is kept
[ -f ./FILE.ts ] || { echo "missing FILE.ts in $WS"; seat_stop 1 hunt "no FILE.ts" $HUNT_LABELS; }
if [ -f ./SPEC.md ]; then
  ask_opencode glm ./HUNT-glm.md opencode/glm-5.3-flash-free - "Read ./SPEC.md then read ./FILE.ts then read ./PROMPT_HUNT.md and do exactly what that prompt file says. Hunt the code in ./FILE.ts, not the spec. Read nothing outside this folder. Write your findings to ./HUNT-glm.md and output nothing else. Respond in English." &
else
  seat_not_asked "the boundary refused the spec" glm
fi
# Qwen 3.8 27B on Groq (the lead, 2026-10-15: Kimi K3 answered HTTP 410 «Gone» on NVIDIA build; of ten free models tried on a
# real excerpt it alone reached the planted defect, in 6 s) — the default allowed silence; Groq refuses a message over 24,000 characters.
ask_direct qwen ./HUNT-qwen.md groq qwen/qwen3.8-27b - ./PROMPT_HUNT.md ./FILE.ts &
wait
seat_line hunt $HUNT_LABELS

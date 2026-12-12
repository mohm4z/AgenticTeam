#!/bin/bash
# argue-codex-inline.sh <lane folder, e.g. L193> — stage «argue», Codex, for a sandbox that cannot open the folder's files
# (seen 2026-10-08 23:12); argue.sh starts it beside the free arguers. The same call as argue-codex.sh with SPEC.md and PROMPT_ARGUE.md (the folder's own,
# else the pipeline-manual skill's) passed inside the message, so Codex reads no file. Writes ARGUE-codex.md, codex.log and codex-prompt.txt in the folder.
# The message goes on stdin (`codex exec … -` < codex-prompt.txt), never as an argument: the measured longest argument was 40738 bytes against Windows' 32767-character command-line limit (2026-10-10); the file's end closes stdin.
source "$(dirname "${BASH_SOURCE[0]}")/common.sh"
[ $# -eq 1 ] || { echo "usage: argue-codex-inline.sh <lane folder under the work folder, e.g. L193>" >&2; exit 2; }
need_work
WS="$WORK_DIR/$1"
cd "$WS" || { echo "no folder $WS"; exit 1; }
[ -f ./SPEC.md ] || { echo "no SPEC.md in $WS"; exit 1; }
[ -f ./PROMPT_ARGUE.md ] || cp "$SKILL_DIR/PROMPT_ARGUE.md" ./PROMPT_ARGUE.md || exit 1   # a lane's own copy is kept
CODEX=$(codex_bin)
[ -n "$CODEX" ] || { echo "codex.exe not found under %LOCALAPPDATA%/OpenAI/Codex/bin/"; exit 1; }
{ printf 'Below are two documents. First the SPEC, then the REVIEW PROMPT. Do exactly what the review prompt says about the spec. Do not use any tool, do not read or write any file: everything you need is in this message; print your findings as your final message. Respond in English.\n\n===== SPEC.md =====\n'; cat ./SPEC.md; printf '\n\n===== PROMPT_ARGUE.md =====\n'; cat ./PROMPT_ARGUE.md; } > ./codex-prompt.txt
timeout 600 "$CODEX" exec -C "$(winpath "$WS")" -s read-only -m gpt-6.2-sol -c 'model_reasoning_effort="high"' --skip-git-repo-check -o ./ARGUE-codex.md - < ./codex-prompt.txt > ./codex.log 2>&1
echo "codex exit=$?"
ls -la ./ARGUE-codex.md 2>/dev/null && wc -l ./ARGUE-codex.md && head -c 600 ./ARGUE-codex.md

#!/bin/bash
# argue-codex.sh <lane folder, e.g. L193> — stage «argue», Codex alone, by hand, reading the repository itself (argue.sh, the argue's one command, starts argue-codex-inline.sh).
# Codex Sol 6.2 at high effort, read-only, ten minutes, on <work folder>/<lane folder>/SPEC.md with PROMPT_ARGUE.md (copied
# in from the pipeline-manual skill when the folder has none); its final message is saved to ARGUE-codex.md, its log to codex.log, in that folder. It may read the
# repository and the lane worktrees (a paid account, class A) — never a credential. The binary is the desktop app's bundled CLI,
# found under %LOCALAPPDATA%/OpenAI/Codex/bin/<build>/codex.exe (the build folder changes with every app update) by common.sh's codex_bin.
source "$(dirname "${BASH_SOURCE[0]}")/common.sh"
[ $# -eq 1 ] || { echo "usage: argue-codex.sh <lane folder under the work folder, e.g. L193>" >&2; exit 2; }
need_work
WS="$WORK_DIR/$1"
cd "$WS" || { echo "no folder $WS"; exit 1; }
[ -f ./SPEC.md ] || { echo "no SPEC.md in $WS"; exit 1; }
[ -f ./PROMPT_ARGUE.md ] || cp "$SKILL_DIR/PROMPT_ARGUE.md" ./PROMPT_ARGUE.md || exit 1   # a lane's own copy is kept
CODEX=$(codex_bin)
[ -n "$CODEX" ] || { echo "codex.exe not found under %LOCALAPPDATA%/OpenAI/Codex/bin/"; exit 1; }
LANES=$(lanes_dir) || exit 2
echo "codex: $CODEX"
timeout 600 "$CODEX" exec -C "$(winpath "$WS")" -s read-only -m gpt-6.2-sol -c 'model_reasoning_effort="high"' --skip-git-repo-check -o ./ARGUE-codex.md "Read ./SPEC.md then read ./PROMPT_ARGUE.md and do exactly what that prompt file says. You may read the repository files the spec names under $(winpath "$LANES") and $(winpath "$REPO_DIR"). You are in a read-only sandbox: do NOT create or write any file; print your findings as your final message. Respond in English." < /dev/null > ./codex.log 2>&1
echo "codex exit=$?"
ls -la ./ARGUE-codex.md 2>/dev/null && wc -l ./ARGUE-codex.md

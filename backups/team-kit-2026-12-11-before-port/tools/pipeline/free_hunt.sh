#!/bin/bash
# free_hunt.sh <lane folder, e.g. L198> [tree] — stage «hunt», a lane's whole free hunt inside its run (lane-run.js), run by
# Haiku: the hunt seat's two free hunters, GLM 5.3 Flash and Qwen 3.8 (CLAUDE.md «Claude decides and verifies every other model»,
# the review seats — never the coder's model).
# Input: <work folder>/<lane>/hunt/FILE.ts (at most 50 verbatim lines the verifier chose) and <work folder>/<lane>/SPEC.md.
# The boundary, mechanically: every line of the excerpt naming one of Project's names (project_names.py, the names read from
# [tree] — the lane's worktree; default this repository) is deleted whole, never rewritten; the spec copy goes through
# boundary_check.py (paths, ids, the owner's name out; a host, address, e-mail, key or long number refuses it). Then
# hunt-free.sh runs the two models in hunt/, whose answers of an earlier invocation are removed first.
# A refused spec is given to no model: its copy is removed, GLM 5.3 Flash is not asked, and Qwen 3.8 — which gets no spec — still
# hunts the stripped excerpt; the refused lines are in hunt/boundary.log. No excerpt, or an excerpt whose every line was
# deleted, skips the hunt and exits 0 («skipped»). Every invocation's output holds one SEAT line (seats.sh); a skipped one says
# answered=0 asked=0 and both models not-asked, with the reason. A stop on a missing input — the argument or the work folder
# (exit 2), hunt/ or SPEC.md (exit 1) — is not a skip: it prints its message, then the SEAT line with both models
# not-asked(error: <reason>) (seat_stop), and «skipped» is not printed.
source "$(dirname "${BASH_SOURCE[0]}")/common.sh"
source "$PIPE_DIR/seats.sh"
[ $# -eq 1 ] || [ $# -eq 2 ] || { echo "usage: free_hunt.sh <lane folder under the work folder, e.g. L198> [tree to read Project's names from]" >&2; seat_stop 2 hunt "usage" $HUNT_LABELS; }
WORK_DIR=$(work_dir) || seat_stop 2 hunt "no work folder" $HUNT_LABELS
L="$WORK_DIR/$1"; H="$L/hunt"; TREE="${2:-$REPO_DIR}"
mkdir -p "$H" && (cd "$H" && seat_clear HUNT $HUNT_LABELS) || seat_stop 1 hunt "no hunt folder" $HUNT_LABELS
# skipped <reason for the SEAT line> <what to print>: no model is asked
skipped() { (cd "$H" && seat_not_asked "$1" $HUNT_LABELS && seat_line hunt $HUNT_LABELS); echo "$2 — free hunt skipped"; exit 0; }
[ -s "$H/FILE.ts" ] || skipped "no excerpt" "no excerpt at $H/FILE.ts"
[ -f "$L/SPEC.md" ] || { echo "no SPEC.md in $L"; seat_stop 1 hunt "no SPEC.md" $HUNT_LABELS; }
# The check's own lines go to a file: a refused line may hold any word, and Qwen's call is still ahead (run_wait.sh's markers).
if python "$PIPE_DIR/boundary_check.py" "$L/SPEC.md" "$H/SPEC.md" > "$H/boundary.log" 2>&1; then cat "$H/boundary.log"
else rm -f "$H/SPEC.md"; echo "spec refused by the boundary check (its lines: $H/boundary.log) — GLM 5.3 Flash is not asked; Qwen 3.8 hunts the excerpt, which needs no spec"
fi
STRIP=1 python "$PIPE_DIR/project_names.py" "$TREE" "$H/FILE.ts"
grep -q '[^[:space:]]' "$H/FILE.ts" || skipped "every excerpt line stripped" "every excerpt line named one of Project's names"
bash "$PIPE_DIR/hunt-free.sh" "$1/hunt"

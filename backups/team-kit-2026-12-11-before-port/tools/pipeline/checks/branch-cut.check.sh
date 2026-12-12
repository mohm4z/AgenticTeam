#!/bin/bash
# The kit's check of the next branch's marker (Lane 245, EH-80): bash branch-cut.check.sh <tree>
# branch_cut.sh and common.sh of <tree> are copied into a scratch repository under $PIPELINE_WORK/checks-work/branch-cut/ — its own
# primary checkout, on the branch CRs/the change request (put there with git's plumbing) — and run with PIPELINE_WORK unset and KIT_WORK unset, so work_dir names
# <scratch primary>/../work/the change request and nothing is written under the real one. The
# cases: one ISO line, newline-ended, then the path and «exit=0»; any argument refused with exit 2; a repeat within three minutes
# leaves the line as it was, an older or unreadable marker is replaced; a work folder that cannot be made, and a temporary path
# that is a folder, end with «exit=1» and no temporary file, an earlier marker as it was; the script's three minutes are 180
# seconds, the reader's BranchCutFor the same; and the ipush-to-main-branches skill runs it after «verify». TSK-35 part 2: Boards is the
# stand-in stub-boards.sh (KIT_BOARDS) — the branch's item is asked once per run, in the primary checkout, after the marker, and a
# stand-in that fails changes neither the exit nor the marker. One line per case, PASS or FAIL; exit 1 when any fails.
: "${PIPELINE_WORK:?PIPELINE_WORK is not set: the checks keep their scratch folders under it}"
R="$(cd "$1" && pwd)"; P="$R/tools/pipeline"; mkdir -p "$PIPELINE_WORK/checks-work" && W="$(cd "$PIPELINE_WORK/checks-work" && pwd)/branch-cut"
rm -rf "$W"; mkdir -p "$W/repo/tools/pipeline" "$W/data"
K="$W/repo/tools/pipeline"; cp "$P/common.sh" "$P/branch_cut.sh" "$K/" || { echo "FAIL setup — the scripts could not be copied"; exit 1; }
failed=0
ok() { echo "PASS $1"; }; ko() { echo "FAIL $1 — $2"; failed=1; }
export GIT_AUTHOR_NAME=kit-check GIT_AUTHOR_EMAIL=kit-check GIT_COMMITTER_NAME=kit-check GIT_COMMITTER_EMAIL=kit-check
git init -q "$W/repo" || { echo "FAIL setup — git init"; exit 1; }
commit=$(git -C "$W/repo" commit-tree -m empty "$(git -C "$W/repo" mktree < /dev/null)") || { echo "FAIL setup — no commit"; exit 1; }
git -C "$W/repo" update-ref refs/heads/CRs/the change request "$commit" && git -C "$W/repo" symbolic-ref HEAD refs/heads/CRs/the change request || { echo "FAIL setup — no branch"; exit 1; }
F="$W/work/the change request"; M="$F/branch-cut.running"
# run_cut [argument …]: the scratch kit's branch_cut.sh with PIPELINE_WORK unset and KIT_WORK unset — OUT, ERR, RC
run_cut() { OUT=$(cd "$W/repo" && env -u PIPELINE_WORK -u KIT_WORK bash "$K/branch_cut.sh" "$@" 2>"$W/err.txt"); RC=$?; OUT=${OUT//$'\r'/}; ERR=$(tr -d '\r' < "$W/err.txt"); }
show() { echo "exit $RC out «$(sed "s|$W|<work>|g" <<<"$OUT" | tr '\n' '|')» err «$(sed "s|$W|<work>|g" <<<"$ERR" | tr '\n' '|' | cut -c1-200)»"; }
iso='^[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z$'
# one_line: the marker holds exactly one line, newline-ended, in the ISO form, within 60 s of now
one_line() {
  [ -f "$M" ] && [ "$(wc -l < "$M" | tr -d ' ')" = 1 ] && [ "$(tail -c 1 "$M" | od -An -c | tr -d ' ')" = '\n' ] || return 1
  local line; line=$(cat "$M"); [[ "$line" =~ $iso ]] || return 1
  local age=$(( $(date -u +%s) - $(date -u -d "$line" +%s) )); [ "$age" -ge 0 ] && [ "$age" -lt 60 ]
}
no_tmp() { [ ! -f "$M.tmp" ]; }
# ago <seconds>: that long before now, as the script writes a moment
ago() { date -u -d "@$(( $(date -u +%s) - $1 ))" +%Y-%m-%dT%H:%M:%SZ; }
# old <text> <seconds ago>: a marker holding <text>, its file written that long ago
old() { mkdir -p "$F"; printf '%s\n' "$1" > "$M"; touch -d "@$(( $(date -u +%s) - $2 ))" "$M"; }

run_cut
[ $RC = 0 ] && [ "$OUT" = "$M"$'\n'"exit=0" ] && one_line && no_tmp && [ -z "$ERR" ] \
  && ok "B1 the first run writes one newline-ended ISO line (UTC, now) to <scratch primary>/../work/the change request/branch-cut.running, prints its path and «exit=0», no temporary file left" || ko B1 "$(show) marker «$(cat "$M" 2>/dev/null)»"

old "$(ago 100)" 100; before=$(cat "$M"); stamp=$(date -u -r "$M" +%s)
run_cut
[ $RC = 0 ] && [ "$OUT" = "$M"$'\n'"exit=0" ] && [ "$(cat "$M")" = "$before" ] && [ "$(date -u -r "$M" +%s)" = "$stamp" ] && no_tmp \
  && ok "B2 (A4, B9) a second run while the marker is 100 s old writes nothing — its line and its time as they were — and prints the path and «exit=0»" || ko B2 "$(show) before «$before» now «$(cat "$M")»"

old "$(ago 600)" 600; run_cut
[ $RC = 0 ] && one_line && no_tmp && ok "B3 (B9) a marker whose line is ten minutes old is replaced with now's line" || ko B3 "$(show) marker «$(cat "$M")»"

old "not a time" 60; run_cut
[ $RC = 0 ] && [ "$(cat "$M")" = "not a time" ] && ok "B4 (B9) a marker whose line does not parse is aged by its file time: a minute old, it is left as it is" || ko B4 "$(show) marker «$(cat "$M")»"

old "not a time" 600; run_cut
[ $RC = 0 ] && one_line && no_tmp && ok "B5 (B9) and ten minutes old by its file time, it is replaced" || ko B5 "$(show) marker «$(cat "$M")»"

# Five seconds each side of the three minutes, so the second the script itself takes never moves a case across the edge.
old "$(ago 175)" 600; kept=$(cat "$M"); run_cut; at175="$RC $(cat "$M")"
old "$(ago 185)" 0; run_cut
[ "$at175" = "0 $kept" ] && [ $RC = 0 ] && one_line && ok "B6 near the edge: a line 175 s old is kept, one 185 s old replaced (its file written now: the line decides)" || ko B6 "175 s: «$at175» (kept «$kept»); 185 s: $(show) «$(cat "$M")»"

rm -f "$M"; run_cut x; first="$RC"; run_cut --help
[ "$first" = 2 ] && [ $RC = 2 ] && grep -q '^usage: branch_cut.sh' <<<"$ERR" && [ -z "$OUT" ] && [ ! -e "$M" ] \
  && ok "B7 any argument (x, --help) is refused with exit 2 and its usage on stderr, and nothing is written" || ko B7 "x: $first; --help: $(show)"

rm -rf "$F"; mkdir -p "$W/work"; : > "$F"; run_cut
[ $RC = 1 ] && [ "$(tail -n 1 <<<"$OUT")" = "exit=1" ] && [ -n "$ERR" ] && [ ! -e "$F.tmp" ] && [ -f "$F" ] && [ ! -s "$F" ] \
  && ok "B8 (A3, C5 a) a work folder whose path is a file: the reason on stderr, «exit=1» last, exit 1, no temporary file" || ko B8 "$(show)"

rm -f "$F"; old "$(ago 600)" 600; kept=$(cat "$M"); stamp=$(date -u -r "$M" +%s); mkdir -p "$M.tmp"; run_cut
[ $RC = 1 ] && [ "$(tail -n 1 <<<"$OUT")" = "exit=1" ] && grep -q 'branch-cut.running.tmp' <<<"$ERR" && [ "$(cat "$M")" = "$kept" ] && [ "$(date -u -r "$M" +%s)" = "$stamp" ] && no_tmp && [ -d "$M.tmp" ] \
  && ok "B9 (A3, C5 b) an earlier marker, due to be replaced, and branch-cut.running.tmp a folder: exit 1 with the reason, the marker's line and time as they were, no temporary file" || ko B9 "$(show) marker «$(cat "$M")»"
rmdir "$M.tmp" 2>/dev/null

grep -qxE 'CUT_SECONDS=180' "$P/branch_cut.sh" && grep -qF 'LanesBoardReader.BranchCutFor' "$P/branch_cut.sh" \
  && grep -qE 'BranchCutFor = TimeSpan\.FromMinutes\(3\)' "$R/backend/Project.Logic/DevLanes/LanesBoardReader.cs" && grep -qF 'CUT_SECONDS' "$R/backend/Project.Logic/DevLanes/LanesBoardReader.cs" \
  && ok "B10 (C6) the script's three minutes are 180 seconds and the reader's BranchCutFor three minutes, each naming the other" || ko B10 "CUT_SECONDS or BranchCutFor not as written"

# TSK-35 part 2: the branch's item, through the stand-in; calls: what it was asked, one «<folder> TAB <arguments>» line a run
STUB="bash $R/tools/pipeline/checks/stub-boards.sh"; CALLS="$W/boards-calls.txt"; REPO=$(cd "$W/repo" && pwd)
rm -f "$M" "$CALLS"; KIT_BOARDS="$STUB" BOARDS_CALLS="$CALLS" run_cut
[ $RC = 0 ] && [ "$OUT" = "$M"$'\n'"exit=0" ] && one_line && [ "$(cat "$CALLS" 2>/dev/null)" = "$REPO"$'\t'"branch" ] && [ -z "$ERR" ] \
  && ok "B12 a run asks Boards «branch» once, in the primary checkout, after the marker is written; the output is the path and «exit=0» as before" || ko B12 "$(show) asked «$(tr '\t\n' '>|' < "$CALLS" 2>/dev/null)»"

rm -f "$M" "$CALLS"; KIT_BOARDS="$STUB" BOARDS_CALLS="$CALLS" BOARDS_EXIT=1 run_cut
[ $RC = 0 ] && [ "$OUT" = "$M"$'\n'"exit=0" ] && one_line && no_tmp && grep -q 'stand-in: Azure DevOps refused it' <<<"$ERR" && grep -q '^Boards branch: exit 1; the step goes on$' <<<"$ERR" && [ "$(wc -l < "$CALLS" | tr -d ' ')" = 1 ] \
  && ok "B13 (requirement 6) with the stand-in failing, the marker is still written and the run still ends 0: the tool's reason and «Boards branch: exit 1; the step goes on» on stderr" || ko B13 "$(show)"

old "$(ago 30)" 30; kept=$(cat "$M"); : > "$CALLS"; KIT_BOARDS="$STUB" BOARDS_CALLS="$CALLS" BOARDS_EXIT=1 run_cut
[ $RC = 0 ] && [ "$(cat "$M")" = "$kept" ] && [ "$(tail -n 1 <<<"$OUT")" = "exit=0" ] && [ "$(wc -l < "$CALLS" | tr -d ' ')" = 1 ] \
  && ok "B14 a repeat within three minutes leaves the marker and still asks for the branch's item once, its failure leaving the exit 0" || ko B14 "$(show)"

rm -rf "$F"; mkdir -p "$W/work"; : > "$F"; : > "$CALLS"; KIT_BOARDS="$STUB" BOARDS_CALLS="$CALLS" BOARDS_EXIT=1 run_cut
[ $RC = 1 ] && [ "$(tail -n 1 <<<"$OUT")" = "exit=1" ] && [ "$(wc -l < "$CALLS" | tr -d ' ')" = 1 ] && grep -q '^branch_cut.sh: ' <<<"$ERR" \
  && ok "B15 (A5) a run that fails for its own reason still ends 1, the branch's item asked for all the same, its failure changing nothing" || ko B15 "$(show)"
rm -f "$F"

# a work item (lane 344, T6): Azure refusing the token stops the run with that exit, the marker already written
rm -f "$M" "$CALLS"; KIT_BOARDS="$STUB" BOARDS_CALLS="$CALLS" BOARDS_EXIT=3 run_cut
[ $RC = 3 ] && [ "$OUT" = "$M"$'\n'"exit=3" ] && one_line && no_tmp && grep -q '^Boards branch: Azure refused the token$' <<<"$ERR" && [ "$(wc -l < "$CALLS" | tr -d ' ')" = 1 ] \
  && ok "B17 with Azure refusing the token the marker is written and the run stops with exit 3, «exit=3» last" || ko B17 "$(show)"
old "$(ago 30)" 30; kept=$(cat "$M"); KIT_BOARDS="$STUB" BOARDS_EXIT=3 run_cut
[ $RC = 3 ] && [ "$(cat "$M")" = "$kept" ] && [ "$(tail -n 1 <<<"$OUT")" = "exit=3" ] \
  && ok "B18 a repeat within three minutes stops the same way, the marker as it was" || ko B18 "$(show)"
rm -rf "$F"; mkdir -p "$W/work"; : > "$F"; KIT_BOARDS="$STUB" BOARDS_EXIT=3 run_cut
[ $RC = 3 ] && [ "$(tail -n 1 <<<"$OUT")" = "exit=3" ] && grep -q '^branch_cut.sh: ' <<<"$ERR" \
  && ok "B19 a run that fails for its own reason with the token refused too ends 3, the refusal outranking" || ko B19 "$(show)"
rm -f "$F"

# the tool is handed the temp folder the script was given: an emptied TMP made dotnet build its temp folders inside the projects
rm -f "$M"; seen="$W/boards-tmp.txt"; rm -f "$seen"; TMP="$W/data/temp" KIT_BOARDS="$STUB" BOARDS_TMP="$seen" run_cut
[ $RC = 0 ] && [ "$(tr -d '' < "$seen" 2>/dev/null)" = "$W/data/temp" ]   && ok "B16 Boards gets the TMP the script was given, after the marker is written" || ko B16 "$(show) the tool saw TMP «$(cat "$seen" 2>/dev/null)»"

step=$(tr -d '\r' < "$R/.claude/skills/ipush-to-main-branches/SKILL.md" | grep -F 'branch_cut.sh')
grep -qF 'After «verify» exits 0, run `bash tools/pipeline/branch_cut.sh` and report its path; if the push or «verify» failed, do not run it.' <<<"$step" \
  && ok "B11 (B2) the ipush-to-main-branches skill's next branch runs branch_cut.sh after «verify» exits 0, and not after a failed push or verify" || ko B11 "«$(cut -c1-200 <<<"$step")»"
exit $failed

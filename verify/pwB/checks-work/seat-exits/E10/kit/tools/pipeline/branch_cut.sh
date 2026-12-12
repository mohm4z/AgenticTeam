#!/bin/bash
# branch_cut.sh — the next branch's last step (EH-80; the ipush-to-main-branches skill, «The next branch»), run once by the worker after the new
# branch's push is verified: the lanes board draws the gold stream from the main tree into the sun for three minutes from it. It
# writes one line — the moment, UTC ISO 8601 (date -u +%Y-%m-%dT%H:%M:%SZ), newline-ended — to <work folder>/branch-cut.running,
# the work folder work_dir of common.sh names: the new branch's CR-<n+1> folder, the primary checkout being on it then. The line
# goes to <work folder>/branch-cut.running.tmp first and is then renamed onto the marker, so the board never reads half a line.
# A marker already there whose start (its line, else its file time) is less than CUT_SECONDS old is left as it is — a repeated
# step never starts the three minutes again; an older or unreadable one is replaced. Prints the marker's path, then «exit=0».
# On any failure — no work folder, a line that cannot be written or renamed — the reason on stderr, «exit=1» last and exit 1,
# no temporary file left and an earlier marker as it was. Any argument: its usage on stderr, exit 2. Nobody deletes the marker:
# it simply stops counting (LanesBoardReader.BranchCutFor reads it). Env: PIPELINE_WORK (optional, as for every script).
# TSK-35 part 2: then, whatever the marker's end, the branch's item in Azure Boards — `Bayan.Boards branch` (common.sh's boards_step):
# the new branch the developer's current one, Active, his earlier branches Closed; its output on stderr, and its failure never
# changes the exit — but for Azure refusing the token (Azure 1386): «exit=3», exit 3, the marker left as it is.
# Azure 1429: the marker is written through common.sh's under_admission — under the main-branch sync's hold the step waits up to
# 15 minutes, then «exit=9», exit 9, no marker written.
source "$(dirname "${BASH_SOURCE[0]}")/common.sh"
[ $# -eq 0 ] || { echo "usage: branch_cut.sh  (no argument; env: PIPELINE_WORK, optional)" >&2; exit 2; }
# The three minutes, in seconds — the same as LanesBoardReader.BranchCutFor (backend/Bayan.Logic/DevLanes), each naming the other.
CUT_SECONDS=180
# The temporary marker's path. Never TMP: that is the exported Windows temp folder, and emptying it made dotnet build its own temp
# folders inside the projects, with broken names, and fail (the Bayan.Boards branch step of CR-146's cut, 2026-10-29).
PART=""
fail() { [ -z "$PART" ] || [ ! -f "$PART" ] || rm -f "$PART"; echo "branch_cut.sh: $1" >&2; boards_step branch; echo "exit=1"; exit 1; }
WORK=$(work_dir) || fail "no work folder to write the marker in"
MARKER="$WORK/branch-cut.running"
if [ -f "$MARKER" ] && [ -r "$MARKER" ]; then
  line=$(head -n 1 "$MARKER" 2>/dev/null | tr -d '\r')
  start=""
  [[ "$line" =~ ^[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z$ ]] && start=$(date -u -d "$line" +%s 2>/dev/null)
  [ -n "$start" ] || start=$(date -u -r "$MARKER" +%s 2>/dev/null) || start=""
  if [ -n "$start" ] && [ $(( $(date -u +%s) - start )) -lt "$CUT_SECONDS" ]; then
    echo "$MARKER"; boards_step branch; echo "exit=0"; exit 0
  fi
fi
PART="$MARKER.tmp"
[ ! -d "$PART" ] || { PART=""; fail "$MARKER.tmp is a folder; the marker was not written"; }
# Azure 1429 (A1): the cut is admitted work — the marker is published inside the admission lock, only while no main-branch sync
# holds the lanes (its admission lock is the lanes folder's, or the work folder's when there is no lanes folder); under the hold
# it waits up to 15 minutes, then «exit=9», no marker written.
write_marker() {
  date -u +%Y-%m-%dT%H:%M:%SZ > "$PART" 2>/dev/null || return 11
  mv -f "$PART" "$MARKER" 2>/dev/null || return 12
}
under_admission "$WORK" "$(lanes_dir 2>/dev/null)" 45 20 write_marker; rc=$?
case $rc in
  0) ;;
  9) echo "branch_cut.sh: the main branch sync holds the lanes; the marker was not written" >&2; boards_step branch; echo "exit=9"; exit 9;;
  11) fail "could not write $PART";;
  12) fail "could not rename $PART onto $MARKER";;
  *) fail "the admission lock could not be taken; the marker was not written";;
esac
PART=""
echo "$MARKER"; boards_step branch; echo "exit=0"

#!/bin/bash
# main_sync.sh check L<n> | wait L<n> <stage> <round> | run — Azure 1429 (Mohammad, 2026-11-05/06): a developer's branch behind
# origin/main stops every lane of the change request at the end of its current stage; one main session brings the branch up to
# origin/main over the developer's uncommitted work, then every gate, then every unmerged lane, and resolves every conflict; the
# lanes then go on by themselves, and a lane whose code was done runs verify, hunt and refute again (lane_state.py's synced line).
# The work folder (PIPELINE_WORK, else the CR's permanent folder) and the lanes folder (BAYAN_LANES, else <primary>/../lanes) are
# common.sh's; the hold is <work folder>/main-sync.hold, raised and admitted through common.sh's admission lock.
#
# check L<n>   — check-status's second command (lane-run.js), run by its Haiku job. `git fetch origin main` in the primary checkout,
#   at most MAIN_SYNC_FETCH_SECONDS (60), then the count of HEAD..origin/main; prints one line: «MAIN OK» (0), «MAIN BEHIND <n>»
#   (the hold raised — one line: the moment, the count, the lane, and a sprint or task branch's name; a hold already up keeps its line) or «MAIN UNKNOWN <reason>» (no
#   origin, a fetch that failed or ran out of time: nothing stops; the reason is appended to the lane's logs/check-status.log as one
#   warning). It removes the lane's own admission markers (logs/*.stage.running): a run that checks the status has no stage of
#   that lane running. Exit 0 in all three; never prints a URL (a credential could be inside one).
# wait L<n> <stage> <round>   — the first command of every later stage's own agent (lane-run.js). With no hold up it returns at
#   once; with one up it writes <lane folder>/held (the moment) and waits — one call at most MAIN_SYNC_CALL_SECONDS (540), then
#   «HOLD STILL UP — call: …» for the agent to call again; MAIN_SYNC_HOLD_SECONDS (10800) in all from held's moment, then
#   «HOLD TIMEOUT» (held removed). Once no hold is up it reads the lane's state again (lane_state.py read): when its next stage or
#   round is not the one given, «REPLAN <the state's JSON>» — the stage is not admitted and does nothing; otherwise the stage is
#   admitted — inside the admission lock, the hold absent, logs/<stage>-r<round>.stage.running is written (lane_state.py removes it
#   with the stage's line) — and «GO <stage> <round>». «RESUMED» comes first when a hold was seen. Exit 0; 1 when the state was
#   not read.
# run   — the main session's (CLAUDE.md «Workers», «Delivery»: Mohammad's standing word of 2026-11-05). One invocation at a time:
#   <lanes>/main-sync.lock, its owner the process id and its start; a later run takes it only once that process is proven gone —
#   proven and taken inside the admission lock — else «SYNC BUSY <owner>», exit 9; given back on every exit. The steps, each resumed from <work>/main-sync/JOURNAL.json
#   (Azure 2597: a task branch's from <work>/task-<id>/main-sync/JOURNAL.json, and only the gate GATE<id> of its folder fed; a journal
#   another branch wrote is never resumed — refused, exit 1 — and a task branch with no recorded sprint is synced to nothing, exit 1):
#   1. a fresh fetch; not behind → the hold lowered, «SYNC DONE — not behind», exit 0. The hold raised. (Azure 2626: a hold that names
#      another branch is never lowered here — «the hold stays: <branch> raised it» — that branch's own sync lowers it.)
#   2. the quiet wait (R7): no lane stage admitted (logs/*.stage.running), no script's running marker (logs/*.running — but for a
#      lane waiting in «held»), no cut, port, merge-to-my-local-branch or fresh branch cut (*.running), and no unmerged lane whose workflow.js
#      has no wait step (filled before this change and cut: it waits until it merged or its report log is newer than its last
#      line, or than its baseline.tree while it has no line yet). One
#      call waits at most MAIN_SYNC_CALL_SECONDS — «SYNC WAITING», exit 8, call again — and MAIN_SYNC_HOLD_SECONDS in all:
#      then each one still running is named, nothing removed, the hold kept, exit 4.
#   3. the journal, before the first change: the old HEAD, the target (the fetched origin/main, fixed for this sync), the new HEAD
#      (the target when HEAD is its ancestor, else one merge commit «Merge origin/<base> into <branch>» — a conflict there stops
#      before anything moves: the paths, exit 5), B (the old HEAD's tree), I (the index's tree), W (the working tree's snapshot);
#      then I' = merge(B, I, N) and W' = merge(I, W, I') per path main changed — N the new HEAD's tree — each saved before the next.
#      A conflict on a protected path stops here, nothing moved, the journal dropped: the paths, exit 7.
#   4. the primary checkout: the branch ref moved (update-ref, guarded by the old value), then the index entries to I' and the
#      files to W' — only the paths main changed, and of them only those that differ. A conflicted path keeps both sides with
#      markers (its index entry main's, or I' where the index merged clean), is listed in <work>/main-sync/conflicts.txt, exit 6
#      with the hold up; run again once it is resolved.
#   5. every gate of the work folder whose worktree is in the lanes folder, under its merge lock: merge_trees of common.sh — base
#      its base.tree, ours its snapshot, theirs the primary checkout's snapshot after step 4 — then base.tree moved to that snapshot
#      (the old one kept as base.tree.before-sync).
#   6. every lane of the work folder with a private worktree and no merge-in-gate line, under its gate's lock: base its
#      baseline.tree, ours its snapshot, theirs its gate's snapshot after step 5; baseline.tree moved to it (baseline.tree.before-sync
#      kept); a lane with a code line gets lane_state.py's synced line.
#      In 5 and 6 a conflicted path is listed the same way, exit 6; a protected one puts only that checkout back — its files and
#      index as they were before this sync, from the backup taken first — exit 7, the hold kept.
#   7. one line in <work>/main-sync/SYNC.jsonl; the journal and conflicts.txt removed; the hold lowered (as in 1); «SYNC DONE», exit 0.
#   A gate or a lane is complete only once its merge is applied, its conflicts gone and its base moved; a retry goes on from the
#   first incomplete record and never writes a backup twice. It never pushes, never commits the developer's work, and never runs
#   stash, checkout, reset, restore or add -A.
# MAIN_SYNC_POLL (5) is the seconds between looks; every MAIN_SYNC_* variable is a seam the kit's check shortens.
source "$(dirname "${BASH_SOURCE[0]}")/common.sh"
USAGE="usage: main_sync.sh check L<n> | wait L<n> <stage> <round> | run  (env: PIPELINE_WORK and BAYAN_LANES, both optional)"
POLL="${MAIN_SYNC_POLL:-5}"
CALL_SECONDS="${MAIN_SYNC_CALL_SECONDS:-540}"     # one call of wait or run: under the Bash tool's 10 minutes
HOLD_SECONDS="${MAIN_SYNC_HOLD_SECONDS:-10800}"   # 180 minutes in all
FETCH_SECONDS="${MAIN_SYNC_FETCH_SECONDS:-60}"
CUT_SECONDS=180   # branch_cut.sh's marker counts this long (its CUT_SECONDS)
now() { date -u +%Y-%m-%dT%H:%M:%SZ; }
epoch_of() { local line; line=$(head -n 1 "$1" 2>/dev/null | cut -d' ' -f1 | tr -d '\r'); date -u -d "$line" +%s 2>/dev/null || date -u -r "$1" +%s; }
lane_arg() { [[ "$1" =~ ^L([0-9]+)$ ]] || { echo "$USAGE" >&2; exit 2; }; }
# raise_hold <count> <who>: the hold's one line, through the admission lock; a hold already up keeps its first line
write_hold() { [ -f "$HOLD" ] || echo "$(now) behind=$1 by=$2$HOLD_BRANCH" > "$HOLD"; }
# lower_hold (Azure 2626): the hold removed, unless it names another branch — in a sprint's folder several task checkouts share one hold,
# and only the sync of the branch that raised it lowers it; that is said when it stays
lower_hold() {
  # the read and the removal are one step under the admission lock raise_hold takes (verify r6): another task's check never raises its
  # hold between them
  local lock raiser; lock=$(admission_lock "$LANES")
  enter_admission "$lock" || { echo "the admission lock $lock could not be taken: the hold left up"; return 1; }
  raiser=$(sed -nE '1s/.* branch=([^ ]+)$/\1/p' "$HOLD" 2>/dev/null | tr -d '\r')
  if [ -n "$raiser" ] && [ "$raiser" != "$HOME_BRANCH" ]; then leave_admission "$lock"; echo "the hold stays: $raiser raised it, and its own sync lowers it"; return 0; fi
  rm -f "$HOLD" 2>/dev/null
  # (verify r7) a hold still there after its removal is no sync done: the callers stop with exit 1
  if [ -e "$HOLD" ]; then leave_admission "$lock"; echo "the hold could not be removed: $HOLD"; return 1; fi
  leave_admission "$lock"
}
raise_hold() {
  local lock; lock=$(admission_lock "$LANES")
  enter_admission "$lock" || return 1
  write_hold "$1" "$2"; leave_admission "$lock"
}
# a fetch whose words are said with every URL hidden: a remote's address can carry a credential
scrub() { sed -E 's#[A-Za-z][A-Za-z0-9+.-]*://[^[:space:]'"'"'"]*#<the remote>#g'; }
fetch() {
  local err rc
  [ -n "$BASE_REF" ] || { FETCH_WHY="$NO_BASE"; return 1; }
  git -C "$MAIN" remote get-url origin >/dev/null 2>&1 || { FETCH_WHY="no origin"; return 1; }
  err=$(GIT_TERMINAL_PROMPT=0 timeout -k "$FETCH_KILL_SECONDS" "$FETCH_SECONDS" git -C "$MAIN" fetch -q origin "$BASE_REF" 2>&1); rc=$?
  { [ $rc = 124 ] || [ $rc = 137 ]; } && { FETCH_WHY="the fetch ran past ${FETCH_SECONDS} s"; return 1; }
  [ $rc = 0 ] || { FETCH_WHY="the fetch failed: $(head -n 1 <<<"$err" | scrub | cut -c1-200)"; return 1; }
  git -C "$MAIN" rev-parse -q --verify origin/$BASE_REF^{commit} >/dev/null || { FETCH_WHY="origin has no $BASE_REF"; return 1; }
}

[ $# -ge 1 ] || { echo "$USAGE" >&2; exit 2; }
CMD="$1"; shift
need_work
LANES=$(lanes_dir) || exit 2
# the checkout synced: the calling one when it is on a sprint or task branch (a developer's linked worktree), the primary otherwise —
# the one work_dir names the folder from (common.sh's home_checkout)
MAIN=$(home_checkout) || exit 2
# the ref its branch is kept up to date with: origin/main for a CR or sprint branch, origin/sprint/NN for a task branch. A task branch
# with no recorded sprint has none — never origin/main in its place, even when PIPELINE_WORK names the folder without it: check says
# MAIN UNKNOWN and run syncs nothing. Any other branch (a detached HEAD, a name of no kind) keeps origin/main, as before the team's way.
HOME_BRANCH=$(git -C "$MAIN" branch --show-current)
KIND=$(branch_kind "$HOME_BRANCH") || KIND=""
NO_BASE=""
if ! BASE_REF=$(base_ref_of "$HOME_BRANCH" "$MAIN"); then
  BASE_REF=main
  if [[ "$KIND" == task* ]]; then BASE_REF=""; NO_BASE="$HOME_BRANCH has no sprint recorded (git config branch.$HOME_BRANCH.bayanSprint)"; fi
fi
# a task's own sync: its journal under <work folder>/task-<id>/, and of the sprint folder's gates only its own, GATE<id> (R16) — a sprint
# folder is shared by every task of the sprint; a CR's or a sprint branch's sync keeps the folder's journal and every gate
TASK_ID=""; [[ "$KIND" == task* ]] && { TASK_ID=${KIND#task }; TASK_ID=${TASK_ID%% *}; }
HOLD=$(hold_file "$WORK_DIR")
# a sprint or task branch's hold names it (Azure 2626); a CR branch's keeps its one line as before
HOLD_BRANCH=""; [[ "$KIND" =~ ^(sprint|task) ]] && HOLD_BRANCH=" branch=$HOME_BRANCH"

# ---------------------------------------------------------------- check
if [ "$CMD" = check ]; then
  [ $# -eq 1 ] || { echo "$USAGE" >&2; exit 2; }; lane_arg "$1"
  LANE="$WORK_DIR/$1"
  rm -f "$LANE"/logs/*.stage.running 2>/dev/null
  if ! fetch; then
    if [ -d "$LANE" ]; then mkdir -p "$LANE/logs" && echo "$(now) WARNING MAIN UNKNOWN $FETCH_WHY — the lane goes on" >> "$LANE/logs/check-status.log"; fi
    echo "MAIN UNKNOWN $FETCH_WHY"; exit 0
  fi
  n=$(git -C "$MAIN" rev-list --count HEAD..origin/$BASE_REF 2>/dev/null) || { echo "MAIN UNKNOWN the count of HEAD..origin/$BASE_REF failed"; exit 0; }
  if [ "$n" = 0 ]; then echo "MAIN OK"; exit 0; fi
  raise_hold "$n" "$1" || { echo "MAIN UNKNOWN the hold could not be raised"; exit 0; }
  echo "MAIN BEHIND $n"; exit 0
fi

# ---------------------------------------------------------------- wait
if [ "$CMD" = wait ]; then
  [ $# -eq 3 ] && [[ "$3" =~ ^[0-4]$ ]] || { echo "$USAGE" >&2; exit 2; }; lane_arg "$1"
  LANE="$WORK_DIR/$1"; HELD="$LANE/held"; STAGE="$2"; ROUND="$3"; MARK="$LANE/logs/$STAGE-r$ROUND.stage.running"
  mkdir -p "$LANE/logs" || exit 1
  mark_stage() { date -u +%Y-%m-%dT%H:%M:%SZ > "$MARK"; }
  started=$(date -u +%s)
  while :; do
    if [ -f "$HOLD" ]; then
      [ -f "$HELD" ] || now > "$HELD"
      if [ $(( $(date -u +%s) - $(epoch_of "$HELD") )) -ge "$HOLD_SECONDS" ]; then rm -f "$HELD"; echo "HOLD TIMEOUT"; exit 0; fi
      if [ $(( $(date -u +%s) - started )) -ge "$CALL_SECONDS" ]; then echo "HOLD STILL UP — call: bash $0 wait $1 $STAGE $ROUND"; exit 0; fi
      sleep "$POLL"; continue
    fi
    plan=$(python -I "$PIPE_DIR/lane_state.py" "$(winpath "$LANE")" read --brief) || { echo "the lane's state was not read"; exit 1; }
    planned=$(python -I -c 'import json, sys; s = json.loads(sys.argv[1]); print(s["next"], s["round"])' "$plan") || { echo "the lane's state was not read"; exit 1; }
    if [ "$planned" != "$STAGE $ROUND" ]; then
      [ -f "$HELD" ] && { rm -f "$HELD"; echo "RESUMED"; }
      echo "REPLAN $plan"; exit 0
    fi
    under_admission "$WORK_DIR" "$LANES" 1 0 mark_stage >/dev/null; rc=$?
    [ $rc = 9 ] && continue   # the hold came back between the look and the lock
    [ $rc = 0 ] || { echo "the stage could not be admitted"; exit 1; }
    [ -f "$HELD" ] && { rm -f "$HELD"; echo "RESUMED"; }
    # Azure 2428: the stage's start, written once the marker stands and the admission lock is let go — the item's state says «now: <stage> since <time>».
    # What the tool said (a failure the step goes on past, a write queued) is shown on stderr whatever the exit; the admission stands either way.
    said=$(python -I "$PIPE_DIR/lane_state.py" "$(winpath "$LANE")" started "$STAGE" "$ROUND" 2>&1 >/dev/null); began=$?
    [ -n "$said" ] && printf '%s\n' "$said" >&2
    [ $began = 0 ] || echo "the stage's start was not written (lane_state.py started: exit $began); the admission stands" >&2
    echo "GO $STAGE $ROUND"; exit 0
  done
fi

[ "$CMD" = run ] && [ $# -eq 0 ] || { echo "$USAGE" >&2; exit 2; }

# ---------------------------------------------------------------- run
S="$WORK_DIR/main-sync"; [ -z "$TASK_ID" ] || S="$WORK_DIR/task-$TASK_ID/main-sync"
J="$S/JOURNAL.json"; CONFLICTS="$S/conflicts.txt"; SINCE="$S/quiet.since"
mkdir -p "$S" || exit 1
JW=$(winpath "$J")
# jget <key> / jset <key> <value> [json]: the journal, one flat JSON object, written whole through a temporary file
jget() { python -I -c 'import json, sys; d = json.load(open(sys.argv[1], encoding="utf-8")); v = d.get(sys.argv[2]); print("" if v is None else v if isinstance(v, str) else json.dumps(v))' "$JW" "$1"; }
jset() {
  python -I -c 'import json, os, sys
p, k, v, kind = sys.argv[1:5]
d = json.load(open(p, encoding="utf-8")) if os.path.exists(p) else {}
d[k] = json.loads(v) if kind == "json" else v
open(p + ".tmp", "w", encoding="utf-8", newline="\n").write(json.dumps(d, ensure_ascii=False, indent=1) + "\n")
os.replace(p + ".tmp", p)' "$JW" "$1" "$2" "${3:-text}"
}
SYNC_LOCK="$LANES/main-sync.lock"
gone() { holder_gone "$SYNC_LOCK.owner"; }   # the lock's owner process is proven gone (common.sh's holder_gone, 0 alone)
OWNER="pid=$$ start=$(proc_start $$) at=$(now)"
if ! take_lock "$SYNC_LOCK" "$OWNER" 1 0 >/dev/null; then
  # A stale lock is taken over inside the admission lock, its owner read again there (Lane 362, hunt r1): two retries that both
  # found the same dead owner never both remove it — the later one reads the earlier one's live owner and is busy.
  ADMISSION=$(admission_lock "$LANES")
  enter_admission "$ADMISSION" || { echo "the admission lock $ADMISSION could not be taken"; exit 1; }
  taken=1
  if gone; then rm -rf "$SYNC_LOCK.owner" "$SYNC_LOCK"; take_lock "$SYNC_LOCK" "$OWNER" 1 0 >/dev/null; taken=$?; fi
  leave_admission "$ADMISSION"
  [ $taken = 0 ] || { echo "SYNC BUSY $(cat "$SYNC_LOCK.owner" 2>/dev/null)"; exit 9; }
fi
trap 'exit 130' INT TERM

BRANCH=$(git -C "$MAIN" symbolic-ref -q --short HEAD) || { echo "the primary checkout is on no branch: nothing synced"; exit 1; }
# a journal is resumed only by the branch that wrote it: another checkout's interrupted sync is never applied through this one
if [ -f "$J" ]; then
  written_for=$(jget branch)
  if [ -n "$written_for" ] && [ "$written_for" != "$BRANCH" ]; then echo "the journal $J is the sync of $written_for, not of $BRANCH: nothing synced — finish it from that branch's checkout"; exit 1; fi
fi
if [ ! -f "$J" ]; then
  fetch || { echo "$FETCH_WHY: nothing synced"; exit 1; }
  TARGET=$(git -C "$MAIN" rev-parse origin/$BASE_REF) || exit 1
  if [ "$(git -C "$MAIN" rev-list --count HEAD.."$TARGET")" = 0 ]; then
    lower_hold || exit 1; rm -f "$SINCE"; echo "SYNC DONE — $BRANCH is not behind origin/$BASE_REF"; exit 0
  fi
  raise_hold "$(git -C "$MAIN" rev-list --count HEAD.."$TARGET")" "main_sync.sh run" || { echo "the hold could not be raised"; exit 1; }
fi

# ---- the quiet wait (R7): run after the hold is up
busy() {
  local d n m last
  for d in "$WORK_DIR"/L*/; do
    d=${d%/}; n=$(basename "$d"); [[ "$n" =~ ^L[0-9]+$ ]] || continue
    for m in "$d"/logs/*.stage.running; do [ -f "$m" ] && echo "$n: its stage $(basename "$m" .stage.running) is running"; done
    if [ ! -f "$d/held" ]; then
      for m in "$d"/logs/*.running; do [ -f "$m" ] && [[ "$m" != *.stage.running ]] && echo "$n: its script $(basename "$m" .running) is running"; done
    fi
    for m in "$d"/*.running; do [ -f "$m" ] && echo "$n: its $(basename "$m" .running) is running"; done
    # A5: a run filled before this change never reads the hold — waited for until it merged or reported. It has started once its
    # cut ended (baseline.tree) even before its private-git line is written (Lane 362, hunt r2); its cut itself is admitted work
    last="$d/STATE.jsonl"; [ -f "$last" ] || last="$d/baseline.tree"
    if [ -f "$d/workflow.js" ] && ! grep -qF 'main_sync.sh" wait' "$d/workflow.js" && [ -f "$last" ] \
       && ! grep -qF '"stage": "merge-in-gate"' "$d/STATE.jsonl" 2>/dev/null && [ -z "$(find "$d/logs" -maxdepth 1 -name 'report*' -newer "$last" 2>/dev/null)" ]; then
      echo "$n: its run was filled before the main-branch sync and reads no hold — stop that run (TaskStop) and fill it again (make_lane_flow.py); another session's is only reported"
    fi
  done
  for d in "$WORK_DIR"/GATE*/; do
    d=${d%/}; [ -d "$d" ] || continue
    for m in "$d"/*.running; do [ -f "$m" ] && echo "$(basename "$d"): its $(basename "$m" .running) is running"; done
  done
  m="$WORK_DIR/branch-cut.running"
  if [ -f "$m" ] && [ $(( $(date -u +%s) - $(epoch_of "$m") )) -lt "$CUT_SECONDS" ]; then echo "the branch cut is running"; fi
}
if [ ! -f "$SINCE" ]; then now > "$SINCE"; fi
called=$(date -u +%s); said=""
while :; do
  left=$(busy)
  [ -z "$left" ] && break
  [ -n "$said" ] || { echo "waiting for:"; sed 's/^/  /' <<<"$left"; said=1; }
  if [ $(( $(date -u +%s) - $(epoch_of "$SINCE") )) -ge "$HOLD_SECONDS" ]; then
    echo "still running after $((HOLD_SECONDS / 60)) minutes — nothing removed, the hold kept:"; sed 's/^/  /' <<<"$left"
    rm -f "$SINCE"; echo "exit=4"; exit 4
  fi
  if [ $(( $(date -u +%s) - called )) -ge "$CALL_SECONDS" ]; then echo "SYNC WAITING — run main_sync.sh run again"; echo "exit=8"; exit 8; fi
  sleep "$POLL"
done
rm -f "$SINCE"

# ---- per-path merges of the primary checkout (A4)
entry() { git -C "$MAIN" ls-tree "$1" -- "$2" | awk '{ print $1 " " $3 }'; }   # «mode blob», or nothing
blob() { [ -n "$1" ] && git -C "$MAIN" cat-file blob "$1" > "$2" || : > "$2"; }
binary() { local f; for f in "$@"; do [ -s "$f" ] && ! grep -qI . "$f" && return 0; done; return 1; }
# merge3 <base blob> <ours blob> <theirs blob>: sets OUT (a blob id, or nothing for a path that is not there) and KIND (empty when
# clean; else content, binary, deleted-by-main or deleted-here — the conflict's kind)
merge3() {
  local b="$1" o="$2" t="$3" n
  KIND=""
  if [ "$o" = "$t" ]; then OUT="$o"; return; fi
  if [ "$b" = "$o" ]; then OUT="$t"; return; fi
  if [ "$b" = "$t" ]; then OUT="$o"; return; fi
  if [ -z "$t" ]; then OUT="$o"; KIND=deleted-by-main; return; fi
  if [ -z "$o" ]; then OUT=""; KIND=deleted-here; return; fi
  blob "$b" "$S/m-b.tmp"; blob "$o" "$S/m-o.tmp"; blob "$t" "$S/m-t.tmp"
  if binary "$S/m-b.tmp" "$S/m-o.tmp" "$S/m-t.tmp"; then OUT="$o"; KIND=binary; return; fi
  merge_file "$S/m-o.tmp" "$S/m-b.tmp" "$S/m-t.tmp" "$S/m-r.tmp" 0 "$S/m-x.tmp" >/dev/null; n=$?
  [ $n -lt 128 ] || return 1
  OUT=$(git -C "$MAIN" hash-object -w --no-filters "$S/m-r.tmp") || return 1
  [ $n = 0 ] || KIND=content
}
# put_entry <path> <mode> <blob, or nothing for no entry> <index file>: one entry of a tree being built in a temporary index
put_entry() {
  if [ -z "$3" ]; then GIT_INDEX_FILE="$4" git -C "$MAIN" update-index --force-remove -- "$1"
  else GIT_INDEX_FILE="$4" git -C "$MAIN" update-index --add --cacheinfo "$2,$3,$1"; fi
}
mode_of() { cut -d' ' -f1 <<<"$1"; }; sha_of() { cut -s -d' ' -f2 <<<"$1"; }
plan_primary() {
  local B="$1" I="$2" W="$3" N="$4" st p eb ei ew en i2 w2 kind1 xi xw
  rm -f "$S/i2.idx" "$S/w2.idx" "$S/plan.txt"
  GIT_INDEX_FILE="$S/i2.idx" git -C "$MAIN" read-tree "$I" && GIT_INDEX_FILE="$S/w2.idx" git -C "$MAIN" read-tree "$W" || return 1
  : > "$S/plan.txt"
  while IFS=$'\t' read -r st p; do
    case "$p" in */node_modules/*|node_modules/*) continue;; esac
    eb=$(entry "$B" "$p"); ei=$(entry "$I" "$p"); ew=$(entry "$W" "$p"); en=$(entry "$N" "$p")
    merge3 "$(sha_of "$eb")" "$(sha_of "$ei")" "$(sha_of "$en")" || return 1
    i2="$OUT"; kind1="$KIND"
    if [ -n "$kind1" ]; then
      # the index could not merge: it takes main's entry, and the file shows both sides against the old HEAD
      i2=$(sha_of "$en"); merge3 "$(sha_of "$eb")" "$(sha_of "$ew")" "$(sha_of "$en")" || return 1; w2="$OUT"; xi="index:$kind1"; xw="${KIND:+worktree:$KIND}"
    else
      merge3 "$(sha_of "$ei")" "$(sha_of "$ew")" "$i2" || return 1; w2="$OUT"; xi=""; xw="${KIND:+worktree:$KIND}"
    fi
    put_entry "$p" "$(mode_of "${en:-${ei:-$ew}}")" "$i2" "$S/i2.idx" && put_entry "$p" "$(mode_of "${ew:-${en:-$ei}}")" "$w2" "$S/w2.idx" || return 1
    [ -z "$xi$xw" ] || printf '%s\t%s\t%s\n' "$MAIN" "$p" "${xi:-$xw}" >> "$S/plan.txt"
  done < <(tree_changes "$MAIN" "$B" "$N")
  I2=$(GIT_INDEX_FILE="$S/i2.idx" git -C "$MAIN" write-tree) && W2=$(GIT_INDEX_FILE="$S/w2.idx" git -C "$MAIN" write-tree) || return 1
  rm -f "$S/i2.idx" "$S/w2.idx" "$S"/m-*.tmp
}
apply_primary() {
  local I="$1" W="$2" I2="$3" W2="$4" B="$5" N="$6" st p e o
  while IFS=$'\t' read -r st p; do
    case "$p" in */node_modules/*|node_modules/*) continue;; esac
    e=$(entry "$I2" "$p"); o=$(entry "$I" "$p")
    if [ "$e" != "$o" ]; then
      if [ -z "$e" ]; then git -C "$MAIN" update-index --force-remove -- "$p" || return 1
      else git -C "$MAIN" update-index --add --cacheinfo "$(mode_of "$e"),$(sha_of "$e"),$p" || return 1; fi
    fi
    e=$(entry "$W2" "$p"); o=$(entry "$W" "$p")
    if [ "$e" != "$o" ]; then
      if [ -z "$e" ]; then rm -f "$MAIN/$p"
      else
        # Azure 1991: written beside the file and moved into place in one step; a failure leaves the file as it was.
        checkout_bytes "$MAIN" "$p" "$(sha_of "$e")" "$MAIN/$p" || return 1
      fi
    fi
  done < <(tree_changes "$MAIN" "$B" "$N")
  git -C "$MAIN" update-index -q --refresh >/dev/null 2>&1
  return 0
}
# marked <file>: whether a path still holds the merge's markers
marked() { grep -q '^<<<<<<< ours' "$1" 2>/dev/null; }
# pending <checkout>: the paths of conflicts.txt in that checkout that still hold markers
pending() { [ -f "$CONFLICTS" ] || return 0; while IFS=$'\t' read -r w p k; do [ "$w" = "$1" ] && marked "$w/$p" && echo "$p"; done < "$CONFLICTS"; }
add_conflicts() { cat "$1" >> "$CONFLICTS"; }
stop_conflicts() { echo "conflicts to resolve, hunk by hunk from both sides (CLAUDE.md «Delivery»), then run main_sync.sh run again (a binary or deleted path keeps this side: check it):"; sed 's/^/  /' "$CONFLICTS"; echo "exit=6"; exit 6; }
# MAIN_SYNC_STOP_AFTER=<step> ends the run right after that step, as a run killed there would (the kit's check of the journal)
stop_after() { [ "$MAIN_SYNC_STOP_AFTER" != "$1" ] || { echo "stopped after $1 (MAIN_SYNC_STOP_AFTER)"; exit 99; }; }
stop_protected() { echo "a protected path conflicts — never resolved by hand; $1 put back as it was, the hold kept for Mohammad:"; sed 's/^/  /' <<<"$2"; echo "exit=7"; exit 7; }

# ---- the journal and the primary checkout (R8, A2, A4)
[ -f "$HOLD" ] || raise_hold "?" "main_sync.sh run (again)" || { echo "the hold could not be raised"; exit 1; }
if [ ! -f "$J" ]; then
  OLD=$(git -C "$MAIN" rev-parse HEAD) || exit 1
  if git -C "$MAIN" merge-base --is-ancestor "$OLD" "$TARGET"; then NEW="$TARGET"
  else
    out=$(git -C "$MAIN" merge-tree --write-tree --name-only --no-messages "$OLD" "$TARGET"); rc=$?
    if [ $rc != 0 ]; then echo "origin/$BASE_REF does not merge into $BRANCH's committed work — nothing moved:"; tail -n +2 <<<"$out" | sed 's/^/  /'; echo "exit=5"; exit 5; fi
    NEW=$(git -C "$MAIN" commit-tree "$(head -n 1 <<<"$out")" -p "$OLD" -p "$TARGET" -m "Merge origin/$BASE_REF into $BRANCH") || exit 1
  fi
  B=$(git -C "$MAIN" rev-parse "$OLD^{tree}") || exit 1
  cp "$(git -C "$MAIN" rev-parse --path-format=absolute --git-path index)" "$S/index.copy" && I=$(GIT_INDEX_FILE="$S/index.copy" git -C "$MAIN" write-tree) \
    || { rm -f "$S/index.copy"; echo "the index holds an unmerged path: nothing synced"; exit 1; }
  rm -f "$S/index.copy"
  W=$(snapshot_tree "$MAIN" "$S/idx-w-$$") || { echo "the snapshot of the primary checkout failed"; exit 1; }
  N=$(git -C "$MAIN" rev-parse "$NEW^{tree}") || exit 1
  jset at "$(now)" && jset branch "$BRANCH" && jset old "$OLD" && jset target "$TARGET" && jset new "$NEW" && jset id "$NEW" \
    && jset B "$B" && jset I "$I" && jset W "$W" && jset N "$N" || { echo "the journal could not be written"; exit 1; }
  rm -f "$CONFLICTS"
  stop_after journal
fi
OLD=$(jget old); NEW=$(jget new); ID=$(jget id); BRANCH=$(jget branch)
if [ -z "$(jget I2)" ]; then   # the two merges, before the ref moves: each saved before the next step
  plan_primary "$(jget B)" "$(jget I)" "$(jget W)" "$(jget N)" || { echo "the merge of the primary checkout could not run: nothing moved"; rm -f "$J"; exit 1; }
  hit=""; while IFS=$'\t' read -r w p k; do protected "$p" && hit="$hit$p ($k)"$'\n'; done < "$S/plan.txt"
  if [ -n "$hit" ]; then rm -f "$J" "$S/plan.txt"; stop_protected "the primary checkout (nothing moved)" "${hit%$'\n'}"; fi
  mv -f "$S/plan.txt" "$S/plan-primary.txt" && jset W2 "$W2" && jset I2 "$I2" || exit 1
fi
if [ "$(jget primary)" != complete ]; then
  if [ "$(jget primary)" != applied ]; then
    ref=$(git -C "$MAIN" rev-parse "refs/heads/$BRANCH")
    if [ "$ref" = "$OLD" ]; then git -C "$MAIN" update-ref -m "main_sync.sh: origin/$BASE_REF into $BRANCH" "refs/heads/$BRANCH" "$NEW" "$OLD" || { echo "the branch ref could not be moved"; exit 1; }
    elif [ "$ref" != "$NEW" ]; then echo "$BRANCH moved during the sync ($ref, neither $OLD nor $NEW): read $J"; exit 1; fi
    stop_after ref
    apply_primary "$(jget I)" "$(jget W)" "$(jget I2)" "$(jget W2)" "$(jget B)" "$(jget N)" || { echo "the primary checkout could not be written: run main_sync.sh run again"; exit 1; }
    [ -s "$S/plan-primary.txt" ] && conflicted=1 || conflicted=""
    [ -f "$S/plan-primary.txt" ] && add_conflicts "$S/plan-primary.txt" && rm -f "$S/plan-primary.txt"
    jset primary applied || exit 1
    [ -z "$conflicted" ] || stop_conflicts
  fi
  [ -z "$(pending "$MAIN")" ] || stop_conflicts
  P=$(snapshot_tree "$MAIN" "$S/idx-p-$$") || { echo "the snapshot of the primary checkout failed"; exit 1; }
  jset P "$P" && jset primary complete || exit 1
  echo "the primary checkout: $BRANCH at $NEW"
fi
P=$(jget P)

# ---- gates and lanes (R9, R10, A2, A6). sync_checkout <name> <checkout> <base file> <theirs' worktree> <theirs' tree>: one
# checkout's record in the journal (ck.<name>.*) goes backup → applied → complete; a protected conflict puts it back from its backup
sync_checkout() {
  local name="$1" D="$2" basefile="$3" SRC="$4" THEIRS="$5" key="ck.$1" state ours old idx p k w line conflicted hit="" restore_failed=""
  state=$(jget "$key.state")
  [ "$state" = complete ] && return 0
  idx=$(git -C "$D" rev-parse --path-format=absolute --git-path index)
  if [ -z "$state" ]; then
    old=$(cat "$basefile") || return 1
    ours=$(snapshot_tree "$D" "$S/idx-$name-$$") || return 1
    rm -rf "$S/backup/$name"; mkdir -p "$S/backup/$name/files" || return 1
    cp "$idx" "$S/backup/$name/index" || return 1
    : > "$S/backup/$name/absent"
    while IFS=$'\t' read -r k p; do
      if [ -e "$D/$p" ]; then mkdir -p "$(dirname "$S/backup/$name/files/$p")" && cp -p "$D/$p" "$S/backup/$name/files/$p" || return 1
      else printf '%s\n' "$p" >> "$S/backup/$name/absent"; fi
    done < <(tree_changes "$SRC" "$old" "$THEIRS")
    cp "$basefile" "$basefile.before-sync" || return 1
    jset "$key.old" "$old" && jset "$key.ours" "$ours" && jset "$key.state" backup || return 1
    state=backup
    stop_after "backup:$name"
  fi
  old=$(jget "$key.old"); ours=$(jget "$key.ours")
  if [ "$state" = backup ]; then
    merge_trees "$D" "$SRC" "$old" "$ours" "$THEIRS" "$S" "ms-$name" index > "$S/merge-$name.log" || { cat "$S/merge-$name.log"; return 1; }
    : > "$S/plan-$name.txt"
    while read -r line; do
      case "$line" in CONFLICT*:\ *) printf '%s\t%s\t%s\n' "$D" "${line#*: }" "$(sed -E 's/^CONFLICT\(([^)]*)\).*/\1/' <<<"$line")" >> "$S/plan-$name.txt";; esac
    done < "$S/merge-$name.log"
    while IFS=$'\t' read -r w p k; do protected "$p" && hit="$hit$p"$'\n'; done < "$S/plan-$name.txt"
    if [ -n "$hit" ]; then
      while IFS=$'\t' read -r k p; do
        if grep -qxF -- "$p" "$S/backup/$name/absent"; then rm -f "$D/$p"
        else mkdir -p "$(dirname "$D/$p")" && put_file -p "$S/backup/$name/files/$p" "$D/$p" || { echo "write failed: $D/$p"; restore_failed=1; }; fi
      done < <(tree_changes "$SRC" "$old" "$THEIRS")
      cp "$S/backup/$name/index" "$idx"
      # a path that could not be put back stays failed, whatever the next one did: the journal keeps «backup» and the sync runs again
      [ -z "$restore_failed" ] || return 1
      jset "$key.state" "" && rm -f "$S/plan-$name.txt" "$basefile.before-sync"
      stop_protected "$name" "${hit%$'\n'}"
    fi
    [ -s "$S/plan-$name.txt" ] && conflicted=1 || conflicted=""
    add_conflicts "$S/plan-$name.txt"; rm -f "$S/plan-$name.txt"
    jset "$key.state" applied || return 1
    [ -z "$conflicted" ] || stop_conflicts
  fi
  [ -z "$(pending "$D")" ] || stop_conflicts
  echo "$THEIRS" > "$basefile" || return 1
  # Row 2017 (lane 565's hunt): a snapshot that fails stops the sync here — its tree is never recorded empty and the gate never marked complete.
  local after; after=$(snapshot_tree "$D" "$S/idx-a-$name-$$") || return 1
  jset "$key.after" "$after" && jset "$key.state" complete || return 1
  stop_after "complete:$name"
}
# ours <gate>: whether this sync feeds that gate — a task's sync its own GATE<id> alone; in a sprint's folder every gate is a task's
# (make_gate.sh, R16), so a sprint branch's sync feeds none; in a CR's folder every gate, as before
ours() {
  if [ -n "$TASK_ID" ]; then [ "$1" = "GATE$TASK_ID" ]; else ! is_sprint_folder "$WORK_DIR"; fi
}
for d in "$WORK_DIR"/GATE*/; do
  d=${d%/}; g=$(basename "$d"); [[ "$g" =~ ^GATE[0-9]+$ ]] && [ -f "$d/base.tree" ] && [ -d "$LANES/$g" ] && ours "$g" || continue
  if [ "$(jget "ck.$g.state")" != complete ]; then
    take_lock "$(merge_lock "$LANES" "$g")" "main_sync.sh run" 45 20 || { echo "the merge lock of $g was not taken after 15 minutes"; exit 9; }
    sync_checkout "$g" "$LANES/$g" "$d/base.tree" "$MAIN" "$P" || { echo "$g could not be synced: run main_sync.sh run again"; exit 1; }
    release_lock "$(merge_lock "$LANES" "$g")"
    echo "$g: synced"
  fi
done
for d in "$WORK_DIR"/L*/; do
  d=${d%/}; l=$(basename "$d"); [[ "$l" =~ ^L[0-9]+$ ]] && [ -f "$d/baseline.tree" ] && [ -d "$LANES/$l" ] || continue
  grep -qF '"stage": "merge-in-gate"' "$d/STATE.jsonl" 2>/dev/null && continue
  # a coded lane is done only once its synced line for this sync is in STATE.jsonl: a run killed between the completion record
  # and that line would otherwise leave the lane's earlier verify, hunt and refute counting (the refute of round 0, Lane 362)
  owed=""; grep -qF '"stage": "code"' "$d/STATE.jsonl" 2>/dev/null && ! grep -qF "\"sync\": \"$ID\"" "$d/STATE.jsonl" && owed=1
  if [ "$(jget "ck.$l.state")" != complete ]; then
    g=$(sed -nE "s/^const GATE_NAME = '([^']+)'.*/\1/p" "$d/workflow.js" 2>/dev/null)
    [ -z "$g" ] || ours "$g" || continue   # another task's lane, under another task's gate: that task's sync is its own
    after=$([ -n "$g" ] && jget "ck.$g.after")
    if [ -z "$after" ]; then echo "$l: its gate ${g:-(no workflow.js names one)} was not synced here — the lane is left as it is"; continue; fi
    take_lock "$(merge_lock "$LANES" "$g")" "main_sync.sh run ($l)" 45 20 || { echo "the merge lock of $g was not taken after 15 minutes"; exit 9; }
    sync_checkout "$l" "$LANES/$l" "$d/baseline.tree" "$LANES/$g" "$after" || { echo "$l could not be synced: run main_sync.sh run again"; exit 1; }
    release_lock "$(merge_lock "$LANES" "$g")"
  elif [ -z "$owed" ]; then continue
  fi
  if [ -n "$owed" ]; then
    python -I "$PIPE_DIR/lane_state.py" "$(winpath "$d")" synced "$ID" >/dev/null || { echo "$l: the synced line was not written: run main_sync.sh run again"; exit 1; }
  fi
  echo "$l: synced"
done

# ---- done (R11)
resolved=$( [ -f "$CONFLICTS" ] && awk -F'\t' '{ n = split($1, a, "/"); print a[n] ":" $2 }' "$CONFLICTS" | paste -sd, - )
python -I -c 'import json, sys
at, old, new, done, resolved = sys.argv[2:7]
line = {"at": at, "old": old, "new": new, "updated": [x for x in done.split(",") if x], "resolved": [x for x in resolved.split(",") if x]}
open(sys.argv[1], "a", encoding="utf-8", newline="\n").write(json.dumps(line, ensure_ascii=False) + "\n")' \
  "$(winpath "$S/SYNC.jsonl")" "$(now)" "$OLD" "$NEW" "$(python -I -c 'import json, sys; d = json.load(open(sys.argv[1], encoding="utf-8")); print(",".join(k[3:-6] for k, v in d.items() if k.startswith("ck.") and k.endswith(".state") and v == "complete"))' "$JW")" "$resolved" \
  || { echo "SYNC.jsonl could not be written"; exit 1; }
rm -f "$J" "$CONFLICTS" "$S"/merge-*.log; rm -rf "$S/backup"
lower_hold || { echo "exit=1"; exit 1; }
echo "SYNC DONE — $BRANCH at $NEW"
echo "exit=0"

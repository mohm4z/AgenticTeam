#!/bin/bash
# baseline_proof.sh <work folder> <lane n> <log name> [--with <path>]… -- <command> [args…] — the one way to a proof at the lane's
# baseline (Lane 752, a work item): a test's fail-first run against the code before the change, or a test filter's count before it.
# A worktree <lanes folder>/L<n>-base is made from the lane's own HEAD with the lane's baseline.patch applied, and proved equal to
# <work folder>/L<n>/baseline.tree; each --with <path> (a test or check file, or a fixture the spec names, relative to the lane
# worktree) is copied into it from the lane; the command runs in it — from its root, an npx command from frontend/project-web
# (below) — its stdout and stderr in <work folder>/L<n>/logs/<log name>, whose first line names the lane, the baseline tree, the copied files and the command and whose
# last line is «exit=<the command's exit>»; the worktree is then removed, the packages junction of an npx command first, as a link.
# The command is one of dotnet test|build, npx --no-install vitest|tsc (an npx command without --no-install is refused: npx's own
# cache never supplies a package; it runs in frontend/project-web, where the packages junction is, as lane_vitest.sh runs vitest, so its
# paths are relative to that folder — a test file src/…, the wrapper config named by --config with its absolute path, as
# lane_vitest.sh names its own — and any other command runs at the worktree's root; the log's first line ends with the folder; the
# client's own node_modules/.bin/<tool> must exist as an executable file, else exit 3 and npx is never called), bash|node
# tools/pipeline/checks/…, python -I
# tools/pipeline/checks/…, and the load harness's two runners (Lane 950): node --test with one or more tools/load/tests/<name>.test.js
# files, and exactly powershell -File tools/load/run.ps1 -SelfTest; an argument of it is never an absolute path or holds a «..»
# segment, but the lane's wrapper config of the proof (<work folder>/L<n>/baseline-proof.vitest.config.mts) as the value of --config,
# and no word of the command, the first included, holds a line break (the log's first line stays one line).
# Exits: 0 the command ran (its own exit is the log's last line and «baseline-proof: exit=<rc>» on stdout); 2 usage or a refused
# argument, nothing made; 3 no baseline, the baseline not reproduced, an unsafe destination or package path, or the client's own tool missing; 9 the proof lock not
# taken. One proof of a lane at a time: <work folder>/L<n>/baseline-proof.lock, BASELINE_PROOF_TRIES (45) tries
# BASELINE_PROOF_POLL (20) seconds apart; it is held until the worktree is gone. Never git stash, checkout or reset in the lane.
source "$(dirname "${BASH_SOURCE[0]}")/common.sh"

TRIES="${BASELINE_PROOF_TRIES:-45}"
PAUSE="${BASELINE_PROOF_POLL:-20}"
# 0 when a component of <rel> under <root> that exists is a symbolic link or a junction (a reparse point on Windows)
LINK_PROBE='import os, sys
cur = sys.argv[1]
for part in sys.argv[2].split("/"):
    cur = os.path.join(cur, part)
    try:
        attributes = getattr(os.lstat(cur), "st_file_attributes", 0)
    except OSError:
        sys.exit(1)
    if os.path.islink(cur) or attributes & 0x400:
        sys.exit(0)
sys.exit(1)'
has_link() { python -I -c "$LINK_PROBE" "$(winpath "$1")" "$2"; }

usage() { echo "baseline-proof: usage: $1" >&2; exit 2; }
absolute() { [[ "$1" == /* || "$1" == \\* || "$1" =~ ^[A-Za-z]:[/\\] ]]; }
dotdot() { local parts part; IFS=/ read -ra parts <<<"${1//\\//}"; for part in "${parts[@]}"; do [ "$part" = .. ] && return 0; done; return 1; }

args=("$@"); split=-1
for i in "${!args[@]}"; do [ "${args[$i]}" = -- ] && { split=$i; break; }; done
[ "$split" -ge 0 ] || usage "no «--» before the command"
before=("${args[@]:0:split}"); CMD=("${args[@]:split+1}")
[ "${#CMD[@]}" -ge 1 ] || usage "no command after «--»"
[ "${#before[@]}" -ge 3 ] || usage "<work folder> <lane n> <log name> come before «--»"
WORK="${before[0]%/}"; N="${before[1]}"; LOGNAME="${before[2]}"
[[ "$N" =~ ^[0-9]+$ ]] || usage "the lane number «$N» is not digits"
[[ "$LOGNAME" =~ ^[A-Za-z0-9][A-Za-z0-9._-]*\.log$ ]] || usage "the log name «$LOGNAME» is no name of the form [A-Za-z0-9][A-Za-z0-9._-]*.log"

CLIENT=frontend/project-web   # where an npx command runs: the packages junction and the client's package.json (lane_vitest.sh's folder)
LANES=$(lanes_dir) || usage "no lanes folder (set KIT_LANES)"
LWT="$LANES/L$N"; PWT="$LANES/L$N-base"; S="$WORK/L$N"
WITH=(); rest=("${before[@]:3}")
while [ "${#rest[@]}" -gt 0 ]; do
  [ "${rest[0]}" = --with ] && [ "${#rest[@]}" -ge 2 ] || usage "an argument before «--» that is no «--with <path>»: ${rest[0]}"
  p="${rest[1]}"; rest=("${rest[@]:2}")
  absolute "$p" && usage "the --with path «$p» is absolute"
  dotdot "$p" && usage "the --with path «$p» holds a «..» segment"
  # Gate 206: a backslash is a second separator on Windows, which the link check below, splitting on «/», would not walk.
  [[ "$p" == *\\* ]] && usage "the --with path «$p» holds a backslash; write it with «/»"
  [[ "/$p/" =~ /(node_modules|bin|obj)/ ]] && usage "the --with path «$p» holds a node_modules, bin or obj segment"
  [ -f "$LWT/$p" ] || usage "the --with path «$p» is no file of the lane worktree"
  has_link "$LWT" "$p" && usage "the --with path «$p» passes through a symbolic link or a junction"
  WITH+=("$p")
done

LOAD_TESTS="node --test takes one or more tools/load/tests/<name>.test.js files and nothing else"
LOAD_SELFTEST="powershell runs only as: powershell -File tools/load/run.ps1 -SelfTest"
# every word, the first included, before any pattern: the joined «bash tools/pipeline/checks/…» would take a line break in the first
for a in "${CMD[@]}"; do
  [[ "$a" == *[$'\r\n']* ]] && usage "a word of the command holds a line break: the log's first line names the command on one line"
done
case "${CMD[0]} ${CMD[1]}" in
  "dotnet test"|"dotnet build") ;;
  "npx vitest"|"npx tsc") usage "an npx command runs as npx --no-install vitest|tsc: the client's own packages, never npx's cache" ;;
  "npx --no-install") [[ "${CMD[2]}" == vitest || "${CMD[2]}" == tsc ]] || usage "the command npx --no-install ${CMD[2]} is not allowed" ;;
  "bash tools/pipeline/checks/"*|"node tools/pipeline/checks/"*) ;;
  "python -I") [[ "${CMD[2]}" == tools/pipeline/checks/* ]] || usage "the command python -I ${CMD[2]} is not allowed" ;;
  "node --test")
    # A30: each runner word is compared on its own, never through the joined pair alone («powershell x» once passed as powershell).
    [ "${CMD[0]}" = node ] && [ "${CMD[1]}" = --test ] || usage "the command «${CMD[*]}» is not allowed: $LOAD_TESTS"
    [ "${#CMD[@]}" -ge 3 ] || usage "the command «node --test» names no file: $LOAD_TESTS"
    for a in "${CMD[@]:2}"; do [[ "$a" =~ ^tools/load/tests/[A-Za-z0-9._-]+\.test\.js$ ]] || usage "the argument «$a» is not allowed: $LOAD_TESTS"; done ;;
  "powershell -File")
    [ "${CMD[0]}" = powershell ] && [ "${#CMD[@]}" -eq 4 ] && [ "${CMD[1]}" = -File ] && [ "${CMD[2]}" = tools/load/run.ps1 ] && [ "${CMD[3]}" = -SelfTest ] \
      || usage "the command «${CMD[*]}» is not allowed: $LOAD_SELFTEST" ;;
  *) usage "the command «${CMD[0]} ${CMD[1]}» is none of dotnet test|build, npx --no-install vitest|tsc, bash|node tools/pipeline/checks/…, python -I tools/pipeline/checks/…, node --test tools/load/tests/<name>.test.js…, powershell -File tools/load/run.ps1 -SelfTest" ;;
esac
CONFIG="$S/baseline-proof.vitest.config.mts"
for (( i = 1; i < ${#CMD[@]}; i++ )); do
  a="${CMD[$i]}"
  [ "${CMD[$((i - 1))]}" = --config ] && [ "$a" = "$CONFIG" ] && continue
  for v in "$a" "${a#*=}"; do
    absolute "$v" && usage "the command argument «$a» is an absolute path"
    dotdot "$v" && usage "the command argument «$a» holds a «..» segment"
  done
done

# the baseline
[ -d "$LWT" ] || { echo "baseline-proof: no baseline for lane $N: no worktree $LWT"; exit 3; }
cut_recorded "$LWT" "$S/baseline.tree" || { echo "baseline-proof: no baseline for lane $N: $S/baseline.tree is missing or names no tree"; exit 3; }
[ -f "$S/baseline.patch" ] || { echo "baseline-proof: no baseline for lane $N: $S/baseline.patch is missing"; exit 3; }
WANT=$(cat "$S/baseline.tree")

# The proof worktree is removed on every exit after it was made: the packages junction first, as a link (never followed, never
# rm -rf'd — retention.py), only when neither «frontend» nor the client's folder is itself a link; then git removes the worktree.
remove_proof() {
  local modules="$PWT/$CLIENT/node_modules"
  if [ -e "$modules" ] && ! has_link "$PWT" "$CLIENT"; then
    python -I -c "import os,sys; os.rmdir(sys.argv[1])" "$(winpath "$modules")" 2>/dev/null
  fi
  git -C "$LWT" worktree remove --force "$PWT" >/dev/null 2>&1
  [ ! -e "$PWT" ] || [ -e "$modules" ] || rm -rf "$PWT"
  git -C "$LWT" worktree prune
}
finish() { [ -z "$MADE" ] || remove_proof; release_locks; }

LOCK="$S/baseline-proof.lock"
take_lock "$LOCK" "Lane $N baseline proof, pid $$" "$TRIES" "$PAUSE" \
  || { echo "baseline-proof: the proof lock $LOCK is held by: $(cat "$LOCK.owner" 2>/dev/null)"; exit 9; }
trap finish EXIT
trap 'exit 143' INT TERM

[ ! -e "$PWT" ] || remove_proof
[ ! -e "$PWT" ] || { echo "baseline-proof: a leftover $PWT could not be removed"; exit 3; }
CUT=$(cut_lock "$LANES")
take_lock "$CUT" "Lane $N baseline proof, pid $$" "$TRIES" "$PAUSE" \
  || { echo "baseline-proof: the cut lock $CUT is held by: $(cat "$CUT.owner" 2>/dev/null)"; exit 9; }
MADE=1
made=$(detached_worktree "$LWT" "$PWT" "$(git -C "$LWT" rev-parse HEAD)" 2>&1) \
  || { release_lock "$CUT"; echo "baseline-proof: the proof worktree could not be made: $made"; exit 3; }
applied=$(apply_patch "$PWT" "$S/baseline.patch" baseline); rc=$?
release_lock "$CUT"
[ $rc = 0 ] || { echo "baseline-proof: the baseline was not reproduced: $applied"; exit 3; }
GOT=$(snapshot_tree "$PWT" "$S/baseline-proof.idx-$$" 2>/dev/null)
[ "$GOT" = "$WANT" ] || { echo "baseline-proof: the baseline was not reproduced: ${GOT:-no tree} against $WANT"; exit 3; }

# a destination that is a link, or that the baseline records as one, or a folder where a file goes, is never written through
for p in "${WITH[@]}"; do
  IFS=/ read -ra parts <<<"$p"; walked=""
  for (( i = 0; i < ${#parts[@]}; i++ )); do
    walked="${walked:+$walked/}${parts[$i]}"
    unsafe=""
    [ "$(git --literal-pathspecs -C "$LWT" ls-tree "$WANT" -- "$walked" | cut -c1-6)" = 120000 ] && unsafe=1
    has_link "$PWT" "$walked" && unsafe=1
    if [ $i -lt $((${#parts[@]} - 1)) ]; then [ ! -f "$PWT/$walked" ] || unsafe=1; else [ ! -d "$PWT/$walked" ] || unsafe=1; fi
    [ -z "$unsafe" ] || { echo "baseline-proof: unsafe copy destination: $p"; exit 3; }
  done
done
for p in "${WITH[@]}"; do
  mkdir -p "$(dirname "$PWT/$p")" && cp -- "$LWT/$p" "$PWT/$p" || { echo "baseline-proof: could not copy $p"; exit 3; }
done

LINKED=""
if [ "${CMD[0]}" = npx ]; then
  for p in "${CLIENT%%/*}" "$CLIENT"; do
    if has_link "$PWT" "$p" || [ "$(git --literal-pathspecs -C "$LWT" ls-tree "$WANT" -- "$p" | cut -c1-6)" = 120000 ]; then
      echo "baseline-proof: unsafe package path: $p"; exit 3
    fi
  done
  MAIN=$(primary_dir "$LWT") || { echo "baseline-proof: no primary checkout found to link the packages from"; exit 3; }
  link_packages "$PWT" "$MAIN" "$CONFIG" "Lane $N"
  shim="$PWT/$CLIENT/node_modules/.bin/${CMD[2]}"
  { [ -f "$shim" ] && [ -x "$shim" ]; } || { echo "baseline-proof: the client's own ${CMD[2]} is not at $shim: nothing run"; exit 3; }
  RUNS_IN="$PWT/$CLIENT"; IN="$CLIENT"
else
  RUNS_IN="$PWT"; IN=.
fi

mkdir -p "$S/logs"
LOG="$S/logs/$LOGNAME"
FIRST="baseline-proof: lane $N tree $WANT with ${#WITH[@]} file(s): ${WITH[*]:-none} command: ${CMD[*]} in $IN"
echo "$FIRST" > "$LOG"
echo "$FIRST"
(cd "$RUNS_IN" && "${CMD[@]}") >> "$LOG" 2>&1; rc=$?
# Gate 206: output that does not end its last line would carry «exit=» on it, and «exit=<rc>» must be the log's own last line.
[ -n "$(tail -c 1 "$LOG")" ] && echo >> "$LOG"
echo "exit=$rc" >> "$LOG"
echo "baseline-proof: exit=$rc"
exit 0

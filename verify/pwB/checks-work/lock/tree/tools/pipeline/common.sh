#!/bin/bash
# common.sh — sourced by every tools/pipeline/*.sh; runs nothing on its own. It gives each script the same helpers:
#   PIPE_DIR / REPO_DIR / SKILL_DIR  this folder, the repository root it sits in, and the icode skill's folder;
#   work_root                        the one root of every work file of this PC: BAYAN_WORK when it is an absolute path, otherwise
#                                    <primary checkout>/../work;
#   work_dir                         the pipeline's work folder — specs, logs, patches, each lane's state: PIPELINE_WORK when it
#                                    is set, otherwise the CR's permanent folder (see below);
#   need_work                        sets WORK_DIR to that folder, or stops (exit 2) when there is none;
#   primary_dir [dir]                the primary checkout (the main tree), found from git's common directory (see below);
#   lanes_dir [dir]                  the folder holding the lane and gate worktrees: BAYAN_LANES when set, otherwise
#                                    <primary checkout>/../lanes;
#   snapshot_tree <worktree> <tmp>   a tree id of the worktree as it is now (HEAD + every uncommitted path, bin/ and
#                                    node_modules/ left out), built in a temporary index — the worktree's own index is never touched;
#                                    one that cannot stage every path fails after 3 attempts with git's error, and its callers stop;
#   winpath <path>                   the path in the form Windows' own programs read (drive letter and forward slashes), for a path written inside a prompt;
#   codex_bin                        the path of Codex's CLI — the desktop app's bundled codex.exe, the first under
#                                    $LOCALAPPDATA/OpenAI/Codex/bin/<build>/ (the build folder moves with every app update) — or nothing;
#   take_lock <lock folder> <owner text> <tries> [seconds between tries, default 20]
#                                    the kit's lock: an atomic mkdir per try; returns 0 once taken — the owner text is in
#                                    <lock folder>.owner, and every lock a script holds is removed when it exits — and 1 when
#                                    every try failed (see below);
#   release_lock <lock folder>       gives back, before the exit, a lock this script took: 0, or 1 when it is not this script's;
#   cut_lock <lanes folder>          the name of the lock of a cut (one for the lanes folder: every worktree shares one object store);
#   merge_lock <lanes folder> <tree> the name of the lock of a merge into that tree — a gate's folder name (GATE65), or «main»
#                                    for the primary checkout; whoever writes the tree holds it, and whoever snapshots it too;
#   apply_patch <worktree> <patch> <stem>
#                                    the snapshot's patch onto a new worktree: an empty one is skipped, an absent one an error;
#   cut_worktree <lanes folder> <source worktree> <source's tree name> <new worktree> <scratch folder> <stem> <owner text>
#                                    the cut, for a lane (from a gate) and for a gate (from the primary checkout) alike: both
#                                    locks, the snapshot, the detached worktree, the patch applied, the tree id recorded (see below);
#   cut_recorded <worktree> <tree file>
#                                    whether a cut reached its end: the tree file names a tree git knows;
#   link_packages <worktree> <primary checkout> <wrapper file> <title>
#                                    the client's node_modules as a junction to the primary checkout's, and the vitest wrapper config;
#   packages_linked <checkout>       whether its client's packages are there (vitest under its node_modules) — Azure 3264;
#   packages_missing <checkout>      the one refusal line of a checkout without them;
#   merge_file <ours> <base> <theirs> <destination> <ends: 0 or checkout> <output> [<repository> <path>]
#                                    the kit's one three-way merge of a file, every side read through git;
#   checkout_bytes <repository> <path> <blob id> <destination>
#                                    the blob as the repository's checkout writes <path>, staged and published;
#   tree_changes <worktree> <base tree> <theirs tree>
#                                    every path whose content differs between the two trees, «<status>	<path>», no /bin/ path —
#                                    the one listing merge_trees and main_sync.sh go by (a path outside ASCII as it is, not quoted);
#   worktree_changes_z <worktree>   every tracked path the worktree changed against its HEAD, «<status>NUL<path>NUL», unfiltered —
#                                    the listing gate_check.sh's read_change goes by; git's exit code is the function's;
#   tree_changes_z <worktree> <tree> <tree>
#                                    every path that differs between the two trees, «<status>NUL<path>NUL», unfiltered — the listing
#                                    verify-sol.sh's later-round delta goes by (Azure 2479); git's exit code is the function's;
#   merge_trees <destination worktree> <source worktree> <base tree> <ours tree> <theirs tree> <scratch folder> <stem> <deleted: index or files>
#                                    the three-way merge of every path that differs between two trees (see below);
#   boards_tool <command> [argument…] TSK-35 part 2: Bayan.Boards in the primary checkout, for make_gate.sh and branch_cut.sh (see below);
#   boards_step <command> [argument…] boards_tool, and the script stops with «exit=3» when Azure refused the token (Azure 1386);
#   hold_file <work folder>          Azure 1429: the main-branch sync's hold, <work folder>/main-sync.hold (main_sync.sh);
#   admission_lock <folder>          the one short lock that raising the hold and admitting work go through, <folder>/admission.lock;
#   under_admission <work folder> <lanes folder or ""> <tries> <seconds between tries> <command…>
#                                    runs the command inside the admission lock once no hold is up (see below); 9 when the hold
#                                    stayed up through every try;
#   admit <work folder> <lanes folder or ""> <marker> <tries> [seconds between tries, default 20]
#                                    under_admission that writes <marker> (one line: the moment, UTC ISO 8601), removed when the
#                                    script exits, as its locks are.
PIPE_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_DIR="$(cd "$PIPE_DIR/../.." && pwd)"
SKILL_DIR="$REPO_DIR/.claude/skills/icode"

# The primary checkout. git's common directory says where it is: when that directory is named .git, its parent is the primary
# checkout (the same answer from the checkout itself and from any of its lane worktrees). Any other layout (a bare repository,
# a separate git dir) has no safe answer, so the caller needs BAYAN_LANES (lanes_dir) or stops.
primary_dir() {
  local common
  common=$(git -C "${1:-$PIPE_DIR}" rev-parse --path-format=absolute --git-common-dir 2>/dev/null) \
    || { echo "not inside a git checkout (${1:-$PIPE_DIR}); set BAYAN_LANES" >&2; return 1; }
  if [ "$(basename "$common")" != ".git" ]; then
    echo "git's common directory $common is not named .git; set BAYAN_LANES to the lanes folder" >&2; return 1
  fi
  (cd "$(dirname "$common")" && pwd)
}

# The lanes folder. BAYAN_LANES wins; otherwise the lanes sit beside the primary checkout, in ../lanes.
lanes_dir() {
  # «:-» because a caller may run under `set -u` (the delivery scripts do), where an unset BAYAN_LANES must mean «not given»
  if [ -n "${BAYAN_LANES:-}" ]; then
    [ -d "$BAYAN_LANES" ] || { echo "BAYAN_LANES=$BAYAN_LANES is not a folder" >&2; return 1; }
    (cd "$BAYAN_LANES" && pwd); return
  fi
  local main; main=$(primary_dir "$1") || return 1
  local lanes="$main/../lanes"
  [ -d "$lanes" ] || { echo "$lanes does not exist; create it or set BAYAN_LANES" >&2; return 1; }
  (cd "$lanes" && pwd)
}

# Whether $1 is an absolute path in the host's own sense (Mohammad, 2026-11-29; the same rule in token_probe.py, WorkRoot.cs and
# tools/load/lib/roots.js): on Windows — Git Bash included, uname naming MINGW, MSYS or CYGWIN — an ASCII drive letter, a colon and
# a backslash or slash; elsewhere a slash followed by a character other than a slash. Tested before any normalisation: blank,
# relative, UNC and the Git Bash spelling /f/… of a drive are not absolute.
is_absolute_path() {
  # the patterns sit in variables: written in place, [[ =~ ]] drops the backslash of [\/] and a drive spelled with a backslash is refused (Lane 954)
  local drive='^[A-Za-z]:[\/]' rooted='^/[^/]'
  case "$(uname -s 2>/dev/null)" in
    MINGW*|MSYS*|CYGWIN*) [[ "$1" =~ $drive ]] ;;
    *) [[ "$1" =~ $rooted ]] ;;
  esac
}

# The work root, one for every work file of this PC (Mohammad, 2026-11-29): BAYAN_WORK when it is an absolute path, else the
# folder `work` beside the primary checkout — <primary>/../work. Made when missing; printed absolute. A blank BAYAN_WORK is unset;
# a non-blank one that is not absolute is ignored with one sentence on stderr. With no primary checkout nothing is printed on
# stdout, one sentence on stderr says so, return 2.
work_root() {
  local given="${BAYAN_WORK:-}" main
  if [ -n "${given//[[:space:]]/}" ]; then
    if is_absolute_path "$given"; then
      mkdir -p "$given" 2>/dev/null || { echo "no work root: BAYAN_WORK=$given could not be made" >&2; return 2; }
      echo "$given"; return
    fi
    echo "BAYAN_WORK=$given is not an absolute path; it is ignored" >&2
  fi
  main=$(primary_dir 2>/dev/null) || { echo "no work root: BAYAN_WORK is not set and no primary checkout was found" >&2; return 2; }
  mkdir -p "$main/../work" 2>/dev/null && (cd "$main/../work" 2>/dev/null && pwd) || { echo "no work root: $main/../work could not be made" >&2; return 2; }
}

# The branch kinds of the team's way (Azure 2597) — the one place bash spells them; LaneFolderNames.cs holds the same shapes for C#.
# branch_kind <branch> prints «cr <n>», «sprint <NN>» or «task <id> <feature|bugfix>»; any other name prints nothing, return 1.
# A sprint's number is two or three digits (A12), zeros included, as LaneFolderNames and the pull-request helper read it.
branch_kind() {
  local b="${1:-}"
  if [[ "$b" =~ ^CRs/CR-([0-9]+)$ ]]; then echo "cr ${BASH_REMATCH[1]}"
  elif [[ "$b" == sprint/* ]] && is_sprint_number "${b#sprint/}"; then echo "sprint ${b#sprint/}"
  elif [[ "$b" =~ ^(feature|bugfix)/([1-9][0-9]{0,8})-[a-z0-9]+(-[a-z0-9]+){1,4}$ ]]; then echo "task ${BASH_REMATCH[2]} ${BASH_REMATCH[1]}"
  else return 1; fi
}

# is_sprint_number <NN>: two or three digits — the one test of a sprint's number in bash
is_sprint_number() { [[ "${1:-}" =~ ^[0-9]{2,3}$ ]]; }

# team_role prints «lead» or «developer» from BAYAN_ROLE (set once per PC); nothing, return 1, when unset or anything else.
team_role() {
  case "${BAYAN_ROLE:-}" in lead|developer) echo "$BAYAN_ROLE" ;; *) return 1 ;; esac
}

# sprint_of_branch <branch> [<repo dir>]: NN of sprint/NN, or a task branch's `git config branch.<b>.bayanSprint`; return 1 with none.
sprint_of_branch() {
  local kind sprint
  kind=$(branch_kind "${1:-}") || return 1
  case "$kind" in
    "sprint "*) echo "${kind#sprint }" ;;
    "task "*)
      sprint=$(git -C "${2:-.}" config --get "branch.$1.bayanSprint" 2>/dev/null | tr -d '\r')
      is_sprint_number "$sprint" || return 1
      echo "$sprint" ;;
    *) return 1 ;;
  esac
}

# base_ref_of <branch> [<repo dir>]: the ref a branch is kept up to date with — «main» for a CR or sprint branch, «sprint/NN» for a
# task branch (its recorded sprint); return 1 for any other branch or a task branch with no sprint.
base_ref_of() {
  local kind sprint
  kind=$(branch_kind "${1:-}") || return 1
  case "$kind" in
    cr*|sprint*) echo "main" ;;
    task*) sprint=$(sprint_of_branch "$1" "${2:-.}") || return 1; echo "sprint/$sprint" ;;
  esac
}

# home_checkout: the checkout whose branch names the work — the calling checkout when its own branch is a sprint or task branch (a
# developer's linked worktree, A13), the primary checkout otherwise (a detached lane worktree, a CR branch). work_dir, main_sync.sh and
# make_gate.sh all ask it, so the folder, the sync and the gate act on one checkout. Printed absolute; return 1 with no primary checkout.
home_checkout() {
  local own
  own=$(git branch --show-current 2>/dev/null)
  if [[ "$(branch_kind "$own" 2>/dev/null)" =~ ^(sprint|task) ]]; then git rev-parse --show-toplevel; return; fi
  primary_dir
}

# is_task_checkout_of <checkout> <id>: whether <checkout> is on the task branch of work item <id> — its name carries the id and its
# recorded work item (git config branch.<b>.bayanTask) is the same id; a sprint branch is no task, whatever its config records (Azure 2597).
is_task_checkout_of() {
  local branch task
  branch=$(git -C "$1" branch --show-current 2>/dev/null)
  task=$(git -C "$1" config --get "branch.$branch.bayanTask" 2>/dev/null | tr -d '\r')
  [[ "$(branch_kind "$branch" 2>/dev/null)" == "task $2 "* ]] && [ "$task" = "$2" ]
}

# merge_destination <gate folder>: the checkout merge-to-my-local-branch writes into — home_checkout's, the one the gate was made from
# (make_gate.sh), else the gate's primary checkout (a call from outside any checkout). In a team sprint's folder it must be the checkout
# on the gate's task branch (GATE<id>, Azure 2597): any other is refused with one sentence on stderr, return 1. Needs WORK_DIR.
merge_destination() {
  local dest id
  dest=$(home_checkout 2>/dev/null) || dest=$(primary_dir "$1") || return 2
  if is_sprint_folder "$WORK_DIR"; then
    id=$(basename "$1"); id=${id#GATE}
    is_task_checkout_of "$dest" "$id" || { echo "refused: a team gate merges into the checkout on task $id's branch — run this from that checkout" >&2; return 1; }
  fi
  echo "$dest"
}

# The work folder. PIPELINE_WORK wins when it is set — the kit's checks and a one-off run set it — and is answered as it was
# given. Otherwise the folder is permanent: <work root>/<name> (work_root), the name from a branch — CR-<n> for CRs/CR-<n>,
# sprint-NN for sprint/NN and for a task branch whose `git config branch.<b>.bayanSprint` is NN. The calling checkout's own branch
# is read first when it is a sprint or task branch (a developer's linked worktree), the primary checkout's otherwise (a detached
# lane worktree, a CR branch); a task branch with no recorded sprint is refused with no fallback. One folder per CR or sprint, the
# same for every session, still there after a session or the PC ends (a lane's folder is <work folder>/L<n>). The folder is made
# when missing. When no folder can be named — PIPELINE_WORK unset, and a branch of no such kind (a detached HEAD is none), or no
# work root — nothing is printed on stdout: one sentence on stderr says which, return 2. This function is the one place that reads
# PIPELINE_WORK; a script gets the folder from need_work (WORK_DIR).
work_dir() {
  local main branch where="a detached HEAD" kind name root
  # «:-» (Azure 3222): the delivery scripts run under `set -u`, and a developer's own run leaves PIPELINE_WORK unset
  if [ -n "${PIPELINE_WORK:-}" ]; then
    mkdir -p "$PIPELINE_WORK" || { echo "PIPELINE_WORK=$PIPELINE_WORK is not a folder and could not be made" >&2; return 2; }
    echo "$PIPELINE_WORK"; return
  fi
  main=$(home_checkout 2>/dev/null) || { echo "no work folder: PIPELINE_WORK is not set and no primary checkout was found whose branch CRs/CR-<n>, sprint/NN or a task branch could name one" >&2; return 2; }
  branch=$(git -C "$main" branch --show-current 2>/dev/null)
  [ -z "$branch" ] || where="the branch «$branch»"
  kind=$(branch_kind "$branch") || { echo "no work folder: PIPELINE_WORK is not set and the primary checkout is on $where, not on a branch CRs/CR-<n>, sprint/NN or a task branch" >&2; return 2; }
  case "$kind" in
    cr*) name="CR-${kind#cr }" ;;
    *) name=$(sprint_of_branch "$branch" "$main") || { echo "no work folder: PIPELINE_WORK is not set and the task branch «$branch» has no sprint recorded (git config branch.$branch.bayanSprint)" >&2; return 2; }
       name="sprint-$name" ;;
  esac
  root=$(work_root) || return 2
  mkdir -p "$root/$name" 2>/dev/null && (cd "$root/$name" 2>/dev/null && pwd) || { echo "no work folder: PIPELINE_WORK is not set and $root/$name could not be made" >&2; return 2; }
}
need_work() { WORK_DIR=$(work_dir) || exit 2; }
# is_sprint_folder <work folder>: whether it is a team sprint's folder, sprint-NN (a CR's folder is CR-<n>); LaneFolderNames.SprintFolder is the C# reader.
is_sprint_folder() { local name; name=$(basename "$1"); [[ "$name" =~ ^sprint-(.*)$ ]] && is_sprint_number "${BASH_REMATCH[1]}"; }

# TSK-35 part 2 (requirement 6): Bayan.Boards <command> [argument…], run in the primary checkout — BAYAN_BOARDS when it is set (the
# kit's checks set a stand-in), else `dotnet run --project $REPO_DIR/tools/Bayan.Boards`, this tree's own tool (Bug 2516: never the primary's,
# which lacks a command a gate adds until the gate is merged), the way lane_state.py's boards_command runs it — at
# most BOARDS_SECONDS (`dotnet run` builds the tool first). Everything it prints goes to stderr; a tool that fails, or no primary
# checkout to run it in, is said there in one line, and the caller goes on, with 0 — a 1 can be a build failing while another session
# merges into the main tree (lane 342's run, 2026-11-05). The one other answer (Azure 1386, Mohammad 2026-11-05): the tool's own 3, Azure
# refusing the token, returns 3, for the caller to stop on; that refusal would otherwise leave the board empty with no one told. While
# Azure does not answer, the tool queues the write in the developer's outbox itself.
BOARDS_SECONDS=300
BOARDS_TOKEN_REFUSED=3
BOARDS_NO_PRIMARY=125
# boards_run <command> [argument…]: the tool's own answer — its output on stdout, its error output on stderr, its exit code returned
# (BOARDS_NO_PRIMARY, with one sentence, when no primary checkout is found); boards_tool below says everything on stderr and goes on.
boards_run() {
  local main
  # Azure 3222: in the home checkout — a developer's task or sprint worktree reads its own branch, never the primary checkout's
  main=$(home_checkout 2>/dev/null) || { echo "Bayan.Boards $1: not run — no primary checkout found" >&2; return "$BOARDS_NO_PRIMARY"; }
  if [ -n "${BAYAN_BOARDS:-}" ]; then
    # shellcheck disable=SC2086 # the stand-in is a command line, split as a command is
    (cd "$main" && timeout "$BOARDS_SECONDS" $BAYAN_BOARDS "$@")
  else
    (cd "$main" && timeout "$BOARDS_SECONDS" dotnet run --project "$REPO_DIR/tools/Bayan.Boards" -v q -- "$@")
  fi
}
boards_tool() {
  local rc
  boards_run "$@" >&2; rc=$?
  [ "$rc" != "$BOARDS_NO_PRIMARY" ] || return 0
  if [ "$rc" = "$BOARDS_TOKEN_REFUSED" ]; then echo "Bayan.Boards $1: Azure refused the token" >&2; return "$BOARDS_TOKEN_REFUSED"; fi
  [ "$rc" = 0 ] || echo "Bayan.Boards $1: exit $rc; the step goes on" >&2
  return 0
}
boards_step() {
  boards_tool "$@" || { local rc=$?; echo "exit=$rc"; exit "$rc"; }
}

# Lane 278: the paths are read NUL-separated (-z) and added literally, so a path with a space or a letter outside ASCII — which
# the plain listing quotes — is in the tree like any other (it was dropped), and a name holding [ ] * ? is never read as a pattern;
# a rename's or copy's second record is its source path, added too, so its removal reaches the tree.
# Lane 565 (row 2017): every command of the staging pipeline is checked and git's own errors are kept; an attempt that fails —
# a path git could not stage — is made again with a fresh index after a pause, SNAPSHOT_TRIES attempts in all, and the snapshot
# then fails (exit 1, nothing on stdout) with git's error, never a tree that lacks a path the worktree holds. Every caller stops on it.
SNAPSHOT_TRIES=3
SNAPSHOT_PAUSE_SECONDS="${SNAPSHOT_PAUSE_SECONDS:-2}"
# snapshot_attempt <worktree> <index> <error file>: one attempt; sets SNAPSHOT_TREE, or SNAPSHOT_WHY (git status's and xargs's
# exit statuses, «-» where the attempt stopped before them) and returns 1
snapshot_attempt() {
  local W="$1" IDX="$2" ERR="$3" entry ps
  SNAPSHOT_TREE=""; SNAPSHOT_WHY="git status -, xargs -"
  GIT_INDEX_FILE="$IDX" git -C "$W" read-tree HEAD 2>"$ERR" || return 1
  git -C "$W" status --porcelain -z --untracked-files=all 2>>"$ERR" | while IFS= read -r -d '' entry; do
      printf '%s\0' "${entry:3}"
      case "$entry" in [RC]?\ *) IFS= read -r -d '' entry && printf '%s\0' "$entry";; esac
    done | grep -zEv '(^|/)bin/' | grep -zEv '(^|/)node_modules/' \
    | GIT_INDEX_FILE="$IDX" xargs -0 git --literal-pathspecs -C "$W" add -- 2>>"$ERR"
  ps=("${PIPESTATUS[@]}")
  SNAPSHOT_WHY="git status ${ps[0]}, xargs ${ps[4]}"
  # grep -zv returns 1 when it passed no path — not a failure; any other non-zero status of any component is
  [ "${ps[0]}" = 0 ] && [ "${ps[1]}" = 0 ] && [ "${ps[2]}" -le 1 ] && [ "${ps[3]}" -le 1 ] && [ "${ps[4]}" = 0 ] || return 1
  SNAPSHOT_TREE=$(GIT_INDEX_FILE="$IDX" git -C "$W" write-tree 2>>"$ERR") && [ -n "$SNAPSHOT_TREE" ]
}
snapshot_tree() {
  local W="$1" IDX="$2" k try err
  err="$IDX.err"
  for (( k = 1; k <= SNAPSHOT_TRIES; k++ )); do
    try="$IDX.try$k"
    if snapshot_attempt "$W" "$try" "$err"; then rm -f "$try" "$err" "$IDX"; echo "$SNAPSHOT_TREE"; return 0; fi
    echo "snapshot_tree: staging $W failed (attempt $k of $SNAPSHOT_TRIES, $SNAPSHOT_WHY)" >&2
    # the line-ending notices are git's chatter on every add, not the error
    grep -Ev "^warning: in the working copy of .*(LF will be replaced by CRLF|CRLF will be replaced by LF)" "$err" >&2
    rm -f "$try" "$err"
    [ "$k" -lt "$SNAPSHOT_TRIES" ] && sleep "$SNAPSHOT_PAUSE_SECONDS"
  done
  rm -f "$IDX"
  echo "snapshot_tree: $W could not be snapshotted after $SNAPSHOT_TRIES attempts" >&2
  return 1
}

winpath() { if command -v cygpath >/dev/null 2>&1; then cygpath -m "$1"; else echo "$1"; fi; }
codex_bin() { ls -d "$LOCALAPPDATA"/OpenAI/Codex/bin/*/codex.exe 2>/dev/null | head -1; }

# One holder at a time. mkdir either creates the folder or fails, so two scripts never both take it. The first failed try
# prints who holds it («waiting for <the owner file's text>»); every failed try is followed by the pause. A script may hold
# several locks: each one taken is listed in HELD_LOCKS, and one EXIT trap, set at the first, removes every folder still
# listed with its owner file (the owner file first, so a new holder's is never the one removed), and every running marker admit
# wrote (ADMITTED_MARKERS) before them. A caller that gets 1 never removes the lock; release_lock gives one back earlier and never
# touches a lock this script did not take.
HELD_LOCKS=()
ADMITTED_MARKERS=()
release_locks() {
  local lock marker
  for marker in "${ADMITTED_MARKERS[@]}"; do rm -f "$marker"; done; ADMITTED_MARKERS=()
  for lock in "${HELD_LOCKS[@]}"; do rm -rf "$lock.owner" "$lock"; done; HELD_LOCKS=()
}
take_lock() {
  local lock="$1" owner="$2" tries="$3" pause="${4:-20}" i
  for i in $(seq 1 "$tries"); do
    if mkdir "$lock" 2>/dev/null; then
      echo "$owner" > "$lock.owner"
      [ -n "$LOCKS_TRAP" ] || { trap release_locks EXIT; LOCKS_TRAP=set; }
      HELD_LOCKS+=("$lock")
      return 0
    fi
    [ "$i" = 1 ] && echo "waiting for $(cat "$lock.owner" 2>/dev/null)"
    sleep "$pause"
  done
  return 1
}
release_lock() {
  local lock kept=() mine=1
  for lock in "${HELD_LOCKS[@]}"; do if [ "$lock" = "$1" ]; then mine=0; else kept+=("$lock"); fi; done
  [ $mine = 0 ] || return 1
  rm -rf "$1.owner" "$1"; HELD_LOCKS=("${kept[@]}")
}

# The two locks' names, each spelled here and nowhere else.
cut_lock() { echo "$1/cut.lock"; }
merge_lock() { echo "$1/$2.port-lock"; }

# Azure 1429 (Mohammad, 2026-11-05/06): a branch behind origin/main stops every lane until one main session brings the branch, the
# gates and the lanes up to it (main_sync.sh). The hold is one file in the work folder — every session working this branch on this
# PC shares it, the one signal sessions share (CLAUDE.md «Keep the cost down») — and the admission lock is in the lanes folder (in
# the work folder for a script that has none, the branch cut). Raising the hold and admitting work both go through that lock: work
# is admitted only while no hold is up, and publishes its running marker before the lock is given back, so the sync, which waits
# for every marker once its hold is up, never starts beside work admitted before it, and work that comes after it waits.
# MAIN_SYNC_ADMITTED names the marker of a lane's stage that admitted itself (main_sync.sh wait): a script that stage runs is
# inside it and is not asked again — asked, it would wait for a hold its own stage keeps the sync waiting for. MAIN_SYNC_POLL, when
# set, replaces every pause between tries (the kit's checks). ADMISSION_WAIT_SEEN, when set, names a file enter_admission creates at
# its first refused try — the checks' witness that a run waits at the lock (row 2584); nothing of the kit sets it.
hold_file() { echo "$1/main-sync.hold"; }
admission_lock() { echo "$1/admission.lock"; }
ADMISSION_SECONDS="${ADMISSION_SECONDS:-60}"   # the lock is held for a look and one small write; the kit's checks shorten the window
# a bounded fetch that ignores its TERM is killed this long after (Azure 2703): fetch_ids and main_sync.sh's fetch
FETCH_KILL_SECONDS="${FETCH_KILL_SECONDS:-5}"
# a grace of 0 or not a whole number would leave GNU timeout sending no KILL at all: the 5 seconds stand instead
[[ "$FETCH_KILL_SECONDS" =~ ^[1-9][0-9]*$ ]] || FETCH_KILL_SECONDS=5
# stat_start: the start (field 22) of a /proc/<pid>/stat text on stdin — counted after the name's last «) », since the name, field 2, may
# hold spaces, «) » and line breaks itself (Azure 2701) — or nothing for a text not of that shape (a state letter, then numbers up to it).
# proc_start <pid>: that process's start, from /proc (Git Bash and Linux alike), or nothing.
stat_start() {
  local stat rest i
  local -a fields
  stat=$(cat) || return 1
  [[ "$stat" =~ ^[0-9]+\ \( && "$stat" == *") "* ]] || return 1
  rest=${stat##*) }
  [[ "$rest" != *$'\n'* ]] || return 1
  read -r -a fields <<<"$rest"
  [[ "${fields[0]:-}" =~ ^[A-Za-z]$ ]] || return 1
  for ((i = 1; i < 19; i++)); do [[ "${fields[i]:-}" =~ ^-?[0-9]+$ ]] || return 1; done
  [[ "${fields[19]:-}" =~ ^[0-9]+$ ]] || return 1
  echo "${fields[19]}"
}
proc_start() { { stat_start < "/proc/$1/stat"; } 2>/dev/null; }
# owner_gone <owner line>: 0 when the holder it records («pid=<id> start=<start>») is proven gone — no such process, or another process
# under its id; 1 when it still runs, or /proc cannot tell (its start blank or unreadable included); 2 when the line records no pid.
owner_gone() {
  local pid start now
  pid=$(sed -nE 's/^pid=([0-9]+)( .*)?$/\1/p' <<<"$1"); start=$(sed -nE 's/.* start=([0-9]+).*/\1/p' <<<"$1")
  [ -n "$pid" ] || return 2
  [ -d /proc/self ] || return 1
  [ -e "/proc/$pid" ] || return 0
  now=$(proc_start "$pid"); [ -n "$now" ] && [ -n "$start" ] || return 1
  [ "$now" != "$start" ]
}
# holder_gone <owner file>: owner_gone of the line the file holds. main_sync.sh's own lock asks it too.
holder_gone() { owner_gone "$({ tr -d '\r' < "$1"; } 2>/dev/null)"; }
# admission_owner_line: this process's owner line — a seam of the kit's checks
admission_owner_line() { echo "pid=$$ start=$(proc_start $$)"; }
# publish_admission <lock>: the lock made whole in one step (Azure 2698) — a staging folder of this call's own, its owner written in it, renamed
# onto the lock's name only where none is, so the lock never exists without its owner; 0 when published, 1 otherwise, nothing of the call left
publish_admission() {
  local lock="$1" stage line
  stage="$lock.$$.$RANDOM.new"
  mkdir "$stage" 2>/dev/null || return 1
  line=$(admission_owner_line) && printf '%s\n' "$line" > "$stage/owner" 2>/dev/null || { rm -rf "$stage"; return 1; }
  mv -n -T "$stage" "$lock" 2>/dev/null
  [ ! -e "$stage" ] && return 0
  rm -rf "$stage"; return 1
}
# enter_admission <lock>: the lock taken, its holder written (pid and start); return 1 when not taken. Its window over, a lock is taken over
# only when the holder it records is gone (Azure 2631: a holder still running keeps it — never two holders), by one claim (Azure 2698): the
# owner read once and judged, a mark taken-<pid>-<start> of that owner made in the lock — the one taker whose mkdir succeeds — the owner read
# again and still the same, then the new owner renamed over it. A lock that records no pid, or holds a claim mark already, is a person's to
# remove once no kit process runs. ADMISSION_AFTER_READ and ADMISSION_AFTER_MARK, when set, name a function called with the lock at those two
# points — the kit's checks' seams; nothing of the kit sets them.
enter_admission() {
  local lock="$1" i owner again line mark temp rc
  for i in $(seq 1 $((ADMISSION_SECONDS * 5))); do
    publish_admission "$lock" && return 0
    [ "$i" = 1 ] && [ -n "${ADMISSION_WAIT_SEEN:-}" ] && : > "$ADMISSION_WAIT_SEEN"
    sleep 0.2
  done
  # a lock its holder released during the last pause is free: taken as any free lock, never reported as one that could not be made
  publish_admission "$lock" && return 0
  [ -d "$lock" ] || { echo "the admission lock $lock could not be made" >&2; return 1; }
  owner=$({ tr -d '\r' < "$lock/owner"; } 2>/dev/null)
  owner_gone "$owner"; rc=$?
  [ $rc = 2 ] && { echo "the admission lock $lock records no holder: not taken — remove it by hand once no kit process runs" >&2; return 1; }
  [ $rc = 0 ] || { echo "the admission lock $lock is still held by a running process after ${ADMISSION_SECONDS} s: not taken" >&2; return 1; }
  line=$(admission_owner_line) || { echo "the admission lock $lock: this process's owner line cannot be made: not taken" >&2; return 1; }
  [ -n "${ADMISSION_AFTER_READ:-}" ] && "$ADMISSION_AFTER_READ" "$lock"
  mark="$lock/taken-$(sed -nE 's/^pid=([0-9]+)( .*)?$/\1/p' <<<"$owner")-$(sed -nE 's/.* start=([0-9]*).*/\1/p' <<<"$owner")"
  mkdir "$mark" 2>/dev/null || { echo "the admission lock $lock was taken over by another process (its claim $mark is there; a lock left so is removed by hand once no kit process runs)" >&2; return 1; }
  [ -n "${ADMISSION_AFTER_MARK:-}" ] && "$ADMISSION_AFTER_MARK" "$lock"
  # the owner read again is the one judged, and still gone — a lock released and made again in between by a live process under the same
  # line (a recycled pid whose start could not be read) is refused
  again=$({ tr -d '\r' < "$lock/owner"; } 2>/dev/null)
  { [ "$again" = "$owner" ] && owner_gone "$again"; } || { rmdir "$mark" 2>/dev/null; echo "the admission lock $lock was taken over by another process" >&2; return 1; }
  # the temporary owner is this call's own (mktemp makes it new, never an entry already there), so a refusal removes only what it made
  temp=$(mktemp -- "$lock/owner.$$.XXXXXXXXXX" 2>/dev/null) || { rmdir "$mark" 2>/dev/null; echo "the admission lock $lock: its temporary owner file could not be made: not taken" >&2; return 1; }
  { printf '%s\n' "$line" > "$temp"; } 2>/dev/null || { rm -f -- "$temp"; rmdir "$mark" 2>/dev/null; echo "the admission lock $lock: its new owner could not be written: not taken" >&2; return 1; }
  mv -fT -- "$temp" "$lock/owner" 2>/dev/null || { rm -f -- "$temp"; rmdir "$mark" 2>/dev/null; echo "the admission lock $lock: its new owner could not be published: not taken" >&2; return 1; }
  # the lock is this call's now: a sentence that cannot be written never turns the takeover into a refusal
  echo "the admission lock $lock was held for ${ADMISSION_SECONDS} s by a process that is gone: taken over" >&2 || true
  return 0
}
leave_admission() { rm -rf "$1"; }
under_admission() {
  local work="$1" lanes="$2" tries="$3" pause="${MAIN_SYNC_POLL:-$4}" lock hold i rc said=""; shift 4
  if [ -n "$MAIN_SYNC_ADMITTED" ] && [ -f "$MAIN_SYNC_ADMITTED" ]; then "$@"; return; fi
  lock=$(admission_lock "${lanes:-$work}"); hold=$(hold_file "$work")
  for i in $(seq 1 "$tries"); do
    enter_admission "$lock" || { echo "the admission lock $lock could not be taken"; return 1; }
    if [ ! -f "$hold" ]; then "$@"; rc=$?; leave_admission "$lock"; return $rc; fi
    leave_admission "$lock"
    [ -n "$said" ] || { echo "held by the main branch sync: $(head -n 1 "$hold" 2>/dev/null)"; said=1; }
    sleep "$pause"
  done
  echo "not admitted: the main branch sync's hold is still up after $tries tries"
  return 9
}
mark_admitted() {
  date -u +%Y-%m-%dT%H:%M:%SZ > "$1" || return 1
  ADMITTED_MARKERS+=("$1")
  [ -n "$LOCKS_TRAP" ] || { trap release_locks EXIT; LOCKS_TRAP=set; }
}
admit() { under_admission "$1" "$2" "$4" "${5:-20}" mark_admitted "$3"; }

# A clean source gives an empty patch, which git apply refuses («No valid patches in input»): nothing is applied then; an absent
# patch is an error, never read as an empty one.
# Every .gitattributes the patch changes is applied first, and the rest after it, so a file is written under the attributes the
# patch brings (lane 976: a new «-text» rule beside an LF file written CRLF under HEAD's rules, and the cut's tree was not the
# source's). A part with no path of its own applies nothing and succeeds.
GITATTRIBUTES_PATHS=(.gitattributes '*/.gitattributes')
apply_patch() {
  local W="$1" PATCH="$2" stem="$3" p only=() rest=()
  [ -f "$PATCH" ] || { echo "$stem patch is missing"; return 1; }
  [ -s "$PATCH" ] || return 0
  for p in "${GITATTRIBUTES_PATHS[@]}"; do only+=("--include=$p"); rest+=("--exclude=$p"); done
  git -C "$W" apply --whitespace=nowarn "${only[@]}" "$PATCH" && git -C "$W" apply --whitespace=nowarn "${rest[@]}" "$PATCH" \
    || { echo "$stem patch did not apply"; return 1; }
}

# The cut. Never called inside $( ): it sets CUT_TREE and the locks' EXIT trap in the calling shell. One cut at a time — four
# «git worktree add» started together gave «packed object … is corrupt» once (2026-10-10) — so the cut lock is held until the
# script exits, up to 15 minutes waited for it. The source's merge lock is held for the snapshot alone, the one read of the
# source's working files: a merge into the source never has a part of its paths in a cut (LL245: a lane cut during another's
# merge-in-gate held 322 of the gate's 365 paths). Returns 9 when a lock was not taken (the cut lock given back when it was
# the second) or the main-branch sync's hold stayed up for 15 minutes (admit), 1 on any other failure. <scratch>/<stem>.tree is written last: it is the record that the cut reached its end.
# A detached worktree of <source> at <revision> in <folder>, for baseline_proof.sh, whose scripts never spell «worktree add» (kit-flow X9).
detached_worktree() { git -C "$1" worktree add --detach "$2" "$3"; }
cut_worktree() {
  local LANES="$1" SRC="$2" NAME="$3" NEW="$4" S="$5" stem="$6" owner="$7" cut merge rc
  cut=$(cut_lock "$LANES"); merge=$(merge_lock "$LANES" "$NAME")
  take_lock "$cut" "$owner" 45 || { echo "cut lock not taken after 15 minutes (held by $(cat "$cut.owner" 2>/dev/null))"; return 9; }
  mkdir -p "$S"
  # Azure 1429 (A1): a cut is admitted work — its marker <scratch>/cut.running is published before the snapshot, or it waits.
  admit "$(dirname "$S")" "$LANES" "$S/cut.running" 45 || { release_lock "$cut"; return 9; }
  take_lock "$merge" "$owner" 45 || { release_lock "$cut"; echo "merge lock of $NAME not taken after 15 minutes (held by $(cat "$merge.owner" 2>/dev/null))"; return 9; }
  CUT_TREE=$(snapshot_tree "$SRC" "$S/idx-$stem-$$"); rc=$?
  release_lock "$merge"
  [ $rc = 0 ] || { echo "snapshot of $SRC failed"; return 1; }
  git -C "$SRC" worktree add --detach "$NEW" HEAD || return 1
  # --no-textconv: Git for Windows' attributes turn a .docx or a .pdf into its plain text in a diff, and the patch would carry that text as the file.
  git -C "$SRC" diff --binary --no-textconv HEAD "$CUT_TREE" > "$S/$stem.patch" || { rm -f "$S/$stem.patch"; echo "$stem patch generation failed"; return 1; }
  apply_patch "$NEW" "$S/$stem.patch" "$stem" || return 1
  echo "$CUT_TREE" > "$S/$stem.tree" || { echo "$stem tree record failed"; return 1; }
}
cut_recorded() {
  local id; id=$(cat "$2" 2>/dev/null)
  [ -n "$id" ] && [ "$(git -C "$1" cat-file -t "$id" 2>/dev/null)" = tree ]
}

# The client's packages: a junction to the primary checkout's node_modules (never npm install in a lane or a gate, except a package the spec approved, added offline from the local cache — which replaces the lane's link by its own folder), and the
# vitest wrapper config kept outside the repository, which lets Vite serve files from both trees. <title> is «Lane <n>» or
# «Gate <n>»; its first word, in lower case, is the kind the wrapper's first line names. <primary checkout> is the one that holds the
# packages — a developer's linked task checkout holds none (Azure 3264): make_gate.sh and task_branch.sh pass primary_dir's. No junction
# is made to a checkout without packages; a link left dangling by an older cut is removed as a link first.
link_packages() {
  local W="$1" MAIN="$2" FILE="$3" title="$4" kind nm="$1/frontend/bayan-web/node_modules"
  kind="${title%% *}"; kind="${kind,,}"
  if [ -L "$nm" ] && [ ! -e "$nm" ]; then cmd //c rmdir "$(cygpath -w "$nm")" >/dev/null 2>&1; fi
  if [ ! -e "$nm" ] && packages_linked "$MAIN"; then
    mkdir -p "$(dirname "$nm")"
    powershell -NoProfile -Command "New-Item -ItemType Junction -Path '$(cygpath -w "$nm")' -Target '$(cygpath -w "$MAIN/frontend/bayan-web/node_modules")' | Out-Null"
  fi
  printf '%s\n' "// $title: the $kind's vite.config.ts, allowed to serve node_modules from the primary checkout (the $kind's node_modules is a junction to it)." \
    "import base from 'file:///$(winpath "$W")/frontend/bayan-web/vite.config.ts'" "" "const b = base as { server?: object }" \
    "export default { ...b, server: { ...(b.server ?? {}), fs: { strict: false, allow: ['$(winpath "$W")', '$(winpath "$MAIN")'] } } }" > "$FILE"
  echo "node_modules junction: $(packages_linked "$W" && echo ok || echo MISSING); vitest wrapper: $FILE"
}
# packages_linked <checkout>: whether its client finds its packages — vitest under frontend/bayan-web/node_modules, through the junction
# or a folder of its own; the one test make_gate.sh, task_branch.sh and gate_check.sh ask (Azure 3264)
packages_linked() { [ -e "$1/frontend/bayan-web/node_modules/vitest" ]; }
# packages_missing <checkout holding the packages>: the refusal line when they are missing (Azure 3264)
packages_missing() { echo "node_modules not linked: $1/frontend/bayan-web/node_modules has no vitest — install the client's packages there (npm ci in frontend/bayan-web), then run this again"; }

# Azure 1991: a file the merge writes into a checkout is written beside it and moved into place in one step, so no reader sees a
# part of it. stage_file allocates the staging file exclusively, in the destination's own folder (an existing sibling is never
# opened, truncated or removed to make room; the name does not grow with the destination's); publish_file moves it onto the exact
# destination with one rename (mv -fT: a folder at the destination is never taken as a container) and removes it when that fails or
# when the destination is a read-only file (the refusal the in-place write gave);
# the destination's own mode is kept (a new file gets 644), unless -p says the staging file's mode stands. put_file [-p] <source>
# <destination> is the two joined with the copy: 1 on any failure, the staging file removed.
stage_file() { mktemp --suffix=.bayan-merge-tmp "$(dirname "$1")/.bayan-merge.XXXXXX"; }
publish_file() {
  local keep=0; if [ "$1" = -p ]; then keep=1; shift; fi
  # a read-only destination is a refusal, as the in-place write it replaces gave: a rename would replace it unasked
  if [ -e "$2" ] && [ ! -d "$2" ] && [ ! -w "$2" ]; then rm -f "$1"; return 1; fi
  if [ $keep = 0 ]; then
    if [ -f "$2" ]; then chmod --reference="$2" "$1" 2>/dev/null; else chmod 644 "$1" 2>/dev/null; fi
  fi
  mv -fT -- "$1" "$2" || { rm -f "$1"; return 1; }
}
put_file() {
  local keep=() tmp
  if [ "$1" = -p ]; then keep=(-p); shift; fi
  tmp="$(stage_file "$2")" || return 1
  cp "${keep[@]}" "$1" "$tmp" && publish_file "${keep[@]}" "$tmp" "$2" || { rm -f "$tmp"; return 1; }
}

# checkout_bytes (row 2544): the blob written as the repository's checkout writes <path> — git's own conversion (core.autocrlf, the
# path's attributes as the worktree's .gitattributes say them), never a line end guessed by the kit — staged beside the destination
# and published in one move (Azure 1991); 1 on any failure, the staging file removed and the destination as it was.
checkout_bytes() {
  local repo="$1" path="$2" blob="$3" dest="$4" tmp
  mkdir -p "$(dirname "$dest")" && tmp="$(stage_file "$dest")" || return 1
  git -C "$repo" cat-file --filters --path="$path" "$blob" > "$tmp" && publish_file "$tmp" "$dest" || { rm -f "$tmp"; return 1; }
}

# One file, three ways. git merge-file answers 0 for a clean merge, 1–127 for that many conflicts (the destination then holds
# the markers) and 128 or more when it could not run: that is no conflict — the destination is not written, the line
# «merge-file failed (<code>): <destination>» is printed and the code returned; a git not on PATH (127) or one the shell could not
# launch (its own 126 or 127, nothing written) is the same, with 128 returned. <ends> 0 writes the merged bytes as they are
# (main_sync.sh's scratch merge); «checkout» stores them as a blob of <repository> and writes it through checkout_bytes for <path>.
# A destination that could not be written (read-only, held open by another program, a full disk), a blob that could not be stored,
# or an <output> that could not be opened (nothing runs then) is no merged file either, whatever merge-file answered: «write
# failed: <destination>» is printed and 128 returned, so a caller stops as it does for a merge-file that could not run — the
# destination is then what it was.
merge_file() {
  local ours="$1" base="$2" theirs="$3" dest="$4" ends="$5" out="$6" repo="${7-}" path="${8-}" n= id
  # <output> is opened once, first, and n is set only when it opened: a redirection that failed answers 1 without running anything,
  # which must never be read as one conflict (its message silenced, git's own errors kept on fd 3). Inside it, git's file is looked
  # for on PATH and run by «command», never by a shell function or an alias named git, nor by a command_not_found_handle answering
  # for a git not found: each answers any code with any output, which would be read as git merge-file's conflict count; no git on
  # PATH is the shell's own 127, with nothing written
  { { if type -P git >/dev/null; then command git merge-file -p -L ours -L base -L theirs "$ours" "$base" "$theirs" 2>&3 3>&-; n=$?; else n=127; fi; } > "$out"; } 3>&2 2>/dev/null
  [ -n "$n" ] || { echo "write failed: $dest"; return 128; }
  # the shell answers 126 or 127 itself when git's file cannot be launched (not on PATH, not executable, gone) and writes nothing,
  # while git merge-file answers them only for that many conflicts, whose markers are then in <output>: an empty <output> is a git
  # that never ran
  if [ $n -ge 126 ] && [ $n -le 127 ] && [ ! -s "$out" ]; then echo "merge-file failed ($n): $dest"; return 128; fi
  if [ $n -ge 128 ]; then echo "merge-file failed ($n): $dest"; return $n; fi
  if [ "$ends" = checkout ]; then
    id=$(git -C "$repo" hash-object -w --no-filters --stdin < "$out") && checkout_bytes "$repo" "$path" "$id" "$dest" || { echo "write failed: $dest"; return 128; }
  else put_file "$out" "$dest" || { echo "write failed: $dest"; return 128; }
  fi
  return $n
}

# attributes_first: the lines of stdin («<status>	<path>», or a bare path), every .gitattributes first — a parent's before a nested
# one's — then the rest in their order, so a changed rule takes effect before any path it governs is written (row 2544).
attributes_first() {
  local line p d attrs=() rest=()
  while IFS= read -r line; do
    p="${line##*$'\t'}"
    case "/$p" in
      */.gitattributes) d="${p//[^\/]/}"; attrs+=("${#d}"$'\t'"$line");;
      *) rest+=("$line");;
    esac
  done
  [ ${#attrs[@]} = 0 ] || printf '%s\n' "${attrs[@]}" | sort -s -t $'\t' -k1,1n | cut -f2-
  [ ${#rest[@]} = 0 ] || printf '%s\n' "${rest[@]}"
}

# The kit's one three-way loop, run in the calling shell: every path whose content differs between <base tree> and <theirs
# tree> (read in the source; no /bin/ path) is merged into the destination's file — base and ours read through git in the
# destination (empty when the tree lacks the path), theirs in the source, each text file written as the destination's checkout
# writes it. Every .gitattributes goes first (attributes_first). A deleted path is removed (with «index», dropped from the
# destination's index first); a .gitattributes that could not be removed stops the loop. A path the source deleted or moved that the
# destination changed since the base is never removed: «CONFLICT(modify/delete): <path> (the source moved it to <new path>)»; a file the
# destination added under a folder the source removed is «CONFLICT(left in a folder the source removed): <path>» (Azure 3254). Sets MERGE_PATHS, MERGE_CONFLICTS and
# MERGE_MARKERS (the files left holding «<<<<<<< ours»). A merge-file that could not run, or a file that could not be written,
# stops the loop at once: «merge aborted; earlier paths may have changed», return 1 — the paths before it stay written, none
# after it is touched.
merge_trees() {
  local D="$1" SRC="$2" BASE="$3" OURS="$4" THEIRS="$5" S="$6" stem="$7" deleted="$8" st f n to dels=0 moves_read=""
  local -A ours_changed=() moved=()
  MERGE_PATHS=0; MERGE_CONFLICTS=0; MERGE_MARKERS=0
  # Azure 3254: what the destination itself changed since the base — a path the source deletes (or moves away) is never removed over it
  while IFS=$'\t' read -r st f; do [ "$st" = D ] || ours_changed[$f]=1; done < <(tree_changes "$D" "$BASE" "$OURS")
  while IFS=$'\t' read -r st f; do
    MERGE_PATHS=$((MERGE_PATHS + 1)); [ "$st" != D ] || dels=$((dels + 1))
    if [ "$st" = D ] && [ -n "${ours_changed[$f]:-}" ]; then
      # both sides changed it: the destination edited the file the source deleted or moved — a conflict, the edited file left where it
      # is, named with where the source moved it (git's own rename detection, read once and only here)
      [ -n "$moves_read" ] || { moves_read=1; while IFS=$'\t' read -r st n to; do moved[$n]=$to; done \
        < <(git -c core.quotePath=false -C "$SRC" diff --name-status -M --diff-filter=R "$BASE" "$THEIRS"); }
      to="${moved[$f]:-}"
      echo "  CONFLICT(modify/delete): $f${to:+ (the source moved it to $to)}"; MERGE_CONFLICTS=$((MERGE_CONFLICTS + 1)); continue
    fi
    if [ "$st" = D ]; then
      case "/$f" in
        */.gitattributes)
          rm -f "$D/$f" && [ ! -e "$D/$f" ] || { rm -f "$S/$stem"-*.tmp; echo "write failed: $D/$f"; echo "merge aborted; earlier paths may have changed"; return 1; }
          [ "$deleted" != index ] || git -C "$D" rm -q --cached --ignore-unmatch -- "$f" >/dev/null 2>&1;;
        *)
          [ "$deleted" != index ] || git -C "$D" rm -q --cached --ignore-unmatch -- "$f" >/dev/null 2>&1
          rm -f "$D/$f";;
      esac
      echo "  deleted: $f"; continue
    fi
    git -C "$D" show "$BASE:$f" > "$S/$stem-b.tmp" 2>/dev/null || : > "$S/$stem-b.tmp"
    git -C "$D" show "$OURS:$f" > "$S/$stem-o.tmp" 2>/dev/null || : > "$S/$stem-o.tmp"
    git -C "$SRC" show "$THEIRS:$f" > "$S/$stem-t.tmp"
    mkdir -p "$(dirname "$D/$f")"
    # A binary file (a font, an image — Lane 226's NotoNaskhArabic-Bold.ttf stopped merge-file) has no lines to merge: the
    # lane's bytes are taken whole when the destination still holds the base's (or already holds the lane's); both sides
    # changed is a conflict, the destination's file left as it is.
    if [ "$(git -C "$SRC" diff --numstat "$BASE" "$THEIRS" -- "$f" | cut -f1)" = - ]; then
      if cmp -s "$S/$stem-o.tmp" "$S/$stem-t.tmp"; then continue; fi
      if cmp -s "$S/$stem-o.tmp" "$S/$stem-b.tmp"; then
        put_file "$S/$stem-t.tmp" "$D/$f" || { rm -f "$S/$stem"-*.tmp; echo "write failed: $D/$f"; echo "merge aborted; earlier paths may have changed"; return 1; }
        continue
      fi
      echo "  CONFLICT(binary): $f"; MERGE_CONFLICTS=$((MERGE_CONFLICTS + 1)); continue
    fi
    merge_file "$S/$stem-o.tmp" "$S/$stem-b.tmp" "$S/$stem-t.tmp" "$D/$f" checkout "$S/$stem-out.tmp" "$D" "$f"; n=$?
    if [ $n -ge 128 ]; then rm -f "$S/$stem"-*.tmp; echo "merge aborted; earlier paths may have changed"; return 1; fi
    if [ $n != 0 ]; then echo "  CONFLICT($n): $f"; MERGE_CONFLICTS=$((MERGE_CONFLICTS + n)); fi
    if grep -q '^<<<<<<< ours' "$D/$f"; then echo "  markers: $f"; MERGE_MARKERS=$((MERGE_MARKERS + 1)); fi
  done < <(tree_changes "$SRC" "$BASE" "$THEIRS" | attributes_first)
  rm -f "$S/$stem"-*.tmp
  # Azure 3254: a file the destination added under a folder the source removed (deleted or moved away) is left behind in a folder that
  # no longer exists on the source's side: named as a conflict, never dropped and never reported as merged. The folder is the file's
  # nearest one the base already had; read only when the source deleted something.
  [ "$dels" -gt 0 ] || return 0
  local -A base_dirs=() theirs_dirs=()
  while IFS= read -r n; do base_dirs[$n]=1; done < <(git -c core.quotePath=false -C "$D" ls-tree -r -d --name-only "$BASE")
  while IFS= read -r n; do theirs_dirs[$n]=1; done < <(git -c core.quotePath=false -C "$SRC" ls-tree -r -d --name-only "$THEIRS")
  while IFS=$'\t' read -r st f; do
    [ "$st" = A ] || continue
    n="$f"; while [[ "$n" == */* ]]; do n="${n%/*}"; [ -z "${base_dirs[$n]:-}" ] || break; done
    [[ "$f" == */* ]] && [ -n "${base_dirs[$n]:-}" ] && [ -z "${theirs_dirs[$n]:-}" ] || continue
    echo "  CONFLICT(left in a folder the source removed): $f"; MERGE_CONFLICTS=$((MERGE_CONFLICTS + 1))
  done < <(tree_changes "$D" "$BASE" "$OURS")
}
tree_changes() { git -c core.quotePath=false -C "$1" diff --name-status --no-renames "$2" "$3" | grep -v '/bin/'; }
# credential <repository-relative path>: one of the repository's credential files, by name (CLAUDE.md: appsettings*.json, *.lic,
# the Postman settings)
credential() { case "${1##*/}" in appsettings*.json|*.lic) return 0;; esac; [ "$1" = tools/postman/postman.settings.json ]; }
worktree_changes_z() { git -c core.quotePath=false -C "$1" diff --name-status --no-renames -z HEAD --; }
tree_changes_z() { git -c core.quotePath=false -C "$1" diff --name-status --no-renames -z "$2" "$3"; }
# READERS_RE and client_readers <client folder> <out file> (Lane 795, row 2140): the test files that read source files from disk may
# guard a file a change did not touch, and no static rule finds every indirect read, so lane_vitest.sh and the gate's test_select.py
# both run them with a change; the one spelling of the pattern and the one grep. The list is NUL-separated client-relative paths;
# grep's exit 1 is «no match» (an empty list), above 1 a failure — a partial list is the caller's to drop for the whole run.
READERS_RE='sourceFiles[.]testing|readFile|["'"'"'`](node:)?fs(/promises)?["'"'"'`]'
client_readers() { (cd "$1" && grep -rlZE --include='*.test.ts' --include='*.test.tsx' -e "$READERS_RE" src) > "$2" 2>/dev/null; [ $? -le 1 ]; }

# the three protected paths (CLAUDE.md «Delivery»): main_sync.sh, merge_main_in.sh
PROTECTED=("backend/Bayan.Data/Migrations/*" "deploy/oracle/*.sql" "deploy/sqlserver/*.sql" "docs/DATA-DICTIONARY.md")
protected() { local p; for p in "${PROTECTED[@]}"; do case "$1" in $p) return 0;; esac; done; return 1; }

# push_created_new_ref <destination ref>: reads `git push --porcelain` from stdin; succeeds only when its line for that destination
# carries the flag «*» (a new ref). A fast-forward (« »), a forced update («+»), a rejection («!») and an up-to-date ref («=») are
# not the creation next_branch.sh needs: the name was taken between its check and its push (row 2119, argue round 2).
push_created_new_ref() {
  tr -d '\r' | awk -F'\t' -v dest="$1" '$1 == "*" && $2 == dest ":" dest { found = 1 } END { exit !found }'
}

# push_new_ref <ref>: the push of a new branch (next_branch.sh, task_branch.sh; row 2119, Azure 2597) — the checkout's <ref> to origin's
# <ref>, `--porcelain -u`, its output on stdout and git's exit returned; read it with push_created_new_ref. It sends that ref alone
# (--no-follow-tags: a push.followTags of the checkout or the user sends no tag with it) and only creates: Git's own create-only push is
# --force-with-lease=<ref>:, which «Delivery» forbids, so the push runs with a pre-push hook of its own (core.hooksPath for that one
# command) that reads origin's refs as the push itself read them and refuses when <ref> is already there — a name made elsewhere after
# the caller's name check is left as it was; made after the push read origin's refs, origin itself refuses the create (a create never
# replaces a ref). The checkout's own pre-push hook still runs, after that test. Run from the checkout's root ($ROOT, delivery_begin).
push_new_ref() {
  local ref="$1" own hooks out rc
  # the checkout's own hooks folder: core.hooksPath when set (relative to the checkout's root), else the git directory's hooks
  own=$(git config --get core.hooksPath 2>/dev/null) || own=$(git rev-parse --git-path hooks)
  case "$own" in /*|[A-Za-z]:*) ;; *) own="$ROOT/$own" ;; esac
  hooks=$(mktemp -d) || return 1
  cat > "$hooks/pre-push" <<'HOOK' || { rm -rf "$hooks"; return 1; }
#!/bin/bash
# push_new_ref's create-only test: origin's refs as this push read them are on stdin, «<local ref> <sha> <remote ref> <remote sha>»;
# the new ref already on origin (a remote sha that is not all zeros) refuses the whole push before anything is sent
input=$(cat)
while read -r _ _ remote_ref remote_sha; do
  if [ "$remote_ref" = "$PUSH_NEW_REF" ] && [ -n "${remote_sha//0/}" ]; then echo "push_new_ref: $remote_ref is on origin already" >&2; exit 1; fi
done <<<"$input"
# then the checkout's own pre-push hook, with the configuration this push was given for the test taken away
unset GIT_CONFIG_PARAMETERS GIT_CONFIG_COUNT
own="$PUSH_NEW_REF_OWN_HOOKS/pre-push"
[ -f "$own" ] && [ -x "$own" ] || exit 0
printf '%s\n' "$input" | "$own" "$@"
HOOK
  out=$(PUSH_NEW_REF="$ref" PUSH_NEW_REF_OWN_HOOKS="$own" git -c core.hooksPath="$(winpath "$hooks")" push --porcelain --no-follow-tags -u origin "$ref:$ref" 2>/dev/null); rc=$?
  rm -rf "$hooks"
  printf '%s\n' "$out"
  return "$rc"
}

# fetch_ids <branch>…: fetches each of origin's branches into refs/remotes/origin/<branch>, forced, and prints the id that fetch
# wrote for each, one per line in the order given; fails when the fetch fails or an id is missing. The ids come from the fetch's
# own report (`--porcelain --verbose` lists every ref, an unchanged one too): refs/remotes/origin/<branch> read afterwards may already
# hold another fetch's id — main_sync.sh check fetches in the same repository without the delivery lock (row 2119, A16). The fetch
# has FETCH_IDS_SECONDS (60) to answer, no prompt (Azure 2636).
fetch_ids() {
  local out b id specs=()
  for b in "$@"; do specs+=("+refs/heads/$b:refs/remotes/origin/$b"); done
  # bounded (Azure 2636): a fetch that does not answer within FETCH_IDS_SECONDS (60) is a failed fetch, never a lock held without end
  out=$(GIT_TERMINAL_PROMPT=0 timeout -k "$FETCH_KILL_SECONDS" "${FETCH_IDS_SECONDS:-60}" git fetch -q --porcelain --verbose origin "${specs[@]}" 2>/dev/null) || return 1
  for b in "$@"; do
    id=$(tr -d '\r' <<<"$out" | awk -v ref="refs/remotes/origin/$b" '$NF == ref { print $(NF - 1) }')
    [[ "$id" =~ ^[0-9a-f]{40}([0-9a-f]{24})?$ ]] || return 1
    echo "$id"
  done
}

# The start every delivery script shares (commit_cr.sh, merge_main_in.sh, next_branch.sh; row 2119): delivery_begin <script> <usage>
# <argument count given> <argument count wanted>. It prints «exit=<code>» as the script's last line on every exit, finds the
# repository's root and runs there, takes the primary checkout's lock (the one merge_to_my_local_branch.sh takes) with one try and
# no wait — «delivery busy», 1, when another holds it — refuses an unfinished Git operation, and leaves the branch in BRANCH, which
# must be a CR, sprint or task branch (2 otherwise; BRANCH_KIND says which), and a task branch alone on a developer's PC (BAYAN_ROLE). A call that changes the tree never runs beside another that does, so a second one cannot
# stage, merge or switch under the first.
delivery_begin() {
  local name="$1" usage="$2" given="$3" wanted="$4" n p
  trap 'rc=$?; release_locks; echo "exit=$rc"' EXIT; LOCKS_TRAP=set
  [ "$given" = "$wanted" ] || { echo "$usage" >&2; exit 2; }
  ROOT=$(git rev-parse --show-toplevel 2>/dev/null) || { echo "not inside a git checkout" >&2; exit 2; }
  cd "$ROOT" || exit 2
  LANES=$(lanes_dir "$ROOT") || exit 2
  take_lock "$(merge_lock "$LANES" main)" "$name" 1 0 >/dev/null || { echo "delivery busy"; exit 1; }
  for n in MERGE_HEAD CHERRY_PICK_HEAD REVERT_HEAD sequencer rebase-merge rebase-apply; do
    p=$(git rev-parse --git-path "$n"); [ ! -e "$p" ] || { echo "git operation in progress"; exit 1; }
  done
  BRANCH=$(git branch --show-current)
  [ -z "${DELIVERY_ANY_BRANCH:-}" ] || return 0   # task_branch.sh starts from any branch (a fresh clone is on main)
  BRANCH_KIND=$(branch_kind "$BRANCH") || { echo "refused: ${BRANCH:-a detached HEAD}"; exit 2; }
  BRANCH_KIND="${BRANCH_KIND%% *}"
  [ "$(team_role)" != developer ] || [ "$BRANCH_KIND" = task ] || { echo "refused: a developer's PC delivers only a task branch"; exit 2; }
}

#!/bin/bash
# Lane 565 check of snapshot_tree: bash snapshot.check.sh <tree>
# snapshot_tree of <tree>'s tools/pipeline/common.sh is run over throw-away repositories under $PIPELINE_WORK/checks-work/snapshot/. Nothing of
# <tree> or of any real checkout is written. A stand-in `git` (and `grep`, and `sleep`) first on PATH calls the real one for everything it is
# not told to fail, so each attempt's result is decided by the check and the pause costs no wall-clock time (SNAPSHOT_PAUSE_SECONDS=0; one
# case keeps the default and records the stand-in sleep's argument). The attempts are counted by the stand-in's read-tree calls.
# One line per case, PASS or FAIL; exit 1 when any fails.
: "${PIPELINE_WORK:?PIPELINE_WORK is not set: the checks keep their scratch folders under it}"
R="$(cd "$1" && pwd)"; mkdir -p "$PIPELINE_WORK/checks-work" && W="$(cd "$PIPELINE_WORK/checks-work" && pwd)/snapshot"
rm -rf "$W"; mkdir -p "$W/fake" "$W/state"
K="$R/tools/pipeline"; FD="$W/state"; failed=0
ok() { echo "PASS $1"; }; ko() { echo "FAIL $1 — $2"; failed=1; }
export GIT_AUTHOR_NAME=kit-check GIT_AUTHOR_EMAIL=kit-check GIT_COMMITTER_NAME=kit-check GIT_COMMITTER_EMAIL=kit-check
REAL_GIT="$(command -v git)"; REAL_GREP="$(command -v grep)"; export REAL_GIT REAL_GREP FD

# The stand-ins. FAKE_FAIL="<git subcommand>:<first|always>" makes that subcommand fail (every call, or the first call only) with
# «fatal: injected <subcommand> failure»; FAKE_NOTICE=1 prints a line-ending notice first; FAKE_TOUCH=<file> is changed just before the first
# add fails. Every read-tree call logs its GIT_INDEX_FILE in $FD/index.log. FAKE_GREP=exit2 makes the exclusion filter emit one path and exit 2.
cat > "$W/fake/git" <<'EOF'
#!/bin/bash
sub=""; skip=0
for a in "$@"; do
  if [ $skip = 1 ]; then skip=0; continue; fi
  case "$a" in -C) skip=1;; -*) ;; *) sub="$a"; break;; esac
done
n=$(( $(cat "$FD/count.$sub" 2>/dev/null || echo 0) + 1 )); echo "$n" > "$FD/count.$sub"
[ "$sub" = read-tree ] && echo "$GIT_INDEX_FILE" >> "$FD/index.log"
if [ "${FAKE_FAIL%%:*}" = "$sub" ] && { [ "${FAKE_FAIL##*:}" = always ] || [ "$n" = 1 ]; }; then
  [ -z "$FAKE_NOTICE" ] || echo "warning: in the working copy of 'tracked.txt', LF will be replaced by CRLF the next time Git touches it" >&2
  [ "$n" != 1 ] || [ -z "$FAKE_TOUCH" ] || echo "changed while the first add failed" >> "$FAKE_TOUCH"
  echo "fatal: injected $sub failure" >&2; exit 128
fi
exec "$REAL_GIT" "$@"
EOF
cat > "$W/fake/grep" <<'EOF'
#!/bin/bash
if [ "$FAKE_GREP" = exit2 ] && [ "$1" = -zEv ] && [[ "$2" == *node_modules* ]]; then cat > /dev/null; printf 'tracked.txt\0'; exit 2; fi
exec "$REAL_GREP" "$@"
EOF
chmod +x "$W/fake/git" "$W/fake/grep"

# snap <worktree> [VAR=value…]: snapshot_tree in a fresh shell; stdout, stderr and the exit code kept; the sleeps recorded
snap() {
  local wt="$1"; shift; rm -f "$FD"/count.* "$FD/index.log" "$FD/sleeps.log"; rm -rf "$W/idx"; mkdir "$W/idx"
  env PATH="$W/fake:$PATH" SNAPSHOT_PAUSE_SECONDS=0 "$@" bash -c '
    sleep() { echo "$1" >> "$FD/sleeps.log"; }
    source "$1/common.sh"; [ -n "$KEEP_PAUSE" ] && SNAPSHOT_PAUSE_SECONDS=2; snapshot_tree "$2" "$3"' _ "$K" "$wt" "$W/idx/i" > "$W/out.txt" 2> "$W/err.txt"
  RC=$?; OUT=$(tr -d '\r' < "$W/out.txt"); ERR=$(tr -d '\r' < "$W/err.txt")
}
reads() { cat "$FD/count.read-tree" 2>/dev/null || echo 0; }
left() { ls "$W/idx" | wc -l | tr -d ' '; }
# a repository: tracked.txt, gone.txt and a folder are at HEAD
repo() { rm -rf "$1"; git init -q "$1"; git -C "$1" config core.autocrlf false; printf 'one\ntwo\n' > "$1/tracked.txt"; printf 'bye\n' > "$1/gone.txt"
  git -C "$1" add -A && git -C "$1" commit -q -m base; }
# the worktree of case (a): a modified tracked file, a file in an untracked folder, a deleted tracked file, a path with a space and a letter outside ASCII
dirty() { printf 'one\nchanged\n' > "$1/tracked.txt"; rm "$1/gone.txt"; mkdir "$1/newdir"; printf 'inner\n' > "$1/newdir/inner.txt"; printf 'odd\n' > "$1/sp ace é.txt"; }
# complete <tree> <worktree>: every path of (a) holds git's own blob of the worktree's file, the deleted one is absent
complete() {
  local p; for p in tracked.txt newdir/inner.txt "sp ace é.txt"; do
    [ "$(git -C "$2" rev-parse "$1:$p" 2>/dev/null)" = "$(git -C "$2" hash-object "$p")" ] || return 1; done
  git -C "$2" cat-file -e "$1:gone.txt" 2>/dev/null && return 1; return 0
}
oneid() { [[ "$OUT" =~ ^[0-9a-f]{40}$ ]]; }

A="$W/a"; repo "$A"; dirty "$A"
snap "$A"
oneid && complete "$OUT" "$A" && [ $RC = 0 ] && [ -z "$ERR" ] && [ "$(left)" = 0 ] \
  && ok "(a) a modified tracked file, a file in an untracked folder, a path with a space and a letter outside ASCII are in the tree with git's blob of the worktree's file, the deleted tracked file is absent; exit 0, stderr empty, no index left" \
  || ko "(a)" "exit $RC out «$OUT» err «$ERR» left $(left)"
HEADER=$(sed -n 1,20p "$K/common.sh")
[[ "$HEADER" == *"fails after 3 attempts with git's error, and its callers stop"* ]] \
  && ok "(a) common.sh's header says a snapshot that cannot stage every path fails after 3 attempts with git's error and its callers stop" \
  || ko "(a) header" "the sentence is not in the first 20 lines of common.sh"
TREE_A="$OUT"

B="$W/b"; repo "$B"; dirty "$B"
snap "$B" FAKE_FAIL=add:first FAKE_TOUCH="$B/tracked.txt" KEEP_PAUSE=1
oneid && [ $RC = 0 ] && complete "$OUT" "$B" && [ "$(reads)" = 2 ] && [[ "$ERR" == *"attempt 1 of 3"* ]] && [[ "$ERR" != *"attempt 2 of 3"* ]] \
  && [ "$(cat "$FD/sleeps.log")" = 2 ] && [ "$(sort -u "$FD/index.log" | wc -l | tr -d ' ')" = 2 ] && [ "$(left)" = 0 ] \
  && [ "$(git -C "$B" rev-parse "$OUT:tracked.txt")" = "$(git -C "$B" hash-object tracked.txt)" ] && grep -q 'changed while' "$B/tracked.txt" \
  && ok "(b) an add that fails on the first call only: exit 0, the complete tree holding the bytes changed meanwhile, stderr names attempt 1, 2 read-trees on 2 distinct indexes, one pause of 2 seconds, no index left" \
  || ko "(b)" "exit $RC out «$OUT» reads $(reads) sleeps «$(cat "$FD/sleeps.log" 2>/dev/null | tr '\n' ' ')» left $(left) err «${ERR:0:200}»"

C="$W/c"; repo "$C"; dirty "$C"
snap "$C" FAKE_FAIL=add:always FAKE_NOTICE=1 KEEP_PAUSE=1
[ $RC = 1 ] && [ -z "$OUT" ] && [ "$(reads)" = 3 ] && [[ "$ERR" == *"fatal: injected add failure"* ]] && [[ "$ERR" != *"will be replaced"* ]] \
  && [[ "$ERR" == *"attempt 3 of 3"* ]] && [[ "$ERR" == *"xargs 123"* ]] && [[ "$ERR" == *"could not be snapshotted after 3 attempts"* ]] \
  && [ "$(cat "$FD/sleeps.log" | tr '\n' ' ')" = "2 2 " ] && [ "$(sort -u "$FD/index.log" | wc -l | tr -d ' ')" = 3 ] && [ "$(left)" = 0 ] \
  && ok "(c) an add that always fails: exit 1, stdout empty, 3 attempts with a pause of 2 seconds between them, git's error line on stderr, the line-ending notice absent, no index left" \
  || ko "(c)" "exit $RC out «$OUT» reads $(reads) left $(left) err «${ERR:0:400}»"

snap "$A" FAKE_FAIL=status:always
[ $RC = 1 ] && [ -z "$OUT" ] && [ "$(reads)" = 3 ] && [[ "$ERR" == *"fatal: injected status failure"* ]] && [[ "$ERR" == *"git status 128"* ]] && [ "$(left)" = 0 ] \
  && ok "(d) a git status that fails: exit 1, stdout empty, 3 attempts, git's error on stderr" || ko "(d)" "exit $RC out «$OUT» reads $(reads) err «${ERR:0:300}»"

snap "$A" FAKE_GREP=exit2
[ $RC = 1 ] && [ -z "$OUT" ] && [ "$(reads)" = 3 ] && [[ "$ERR" == *"after 3 attempts"* ]] && [ "$(left)" = 0 ] \
  && ok "(d2) an exclusion filter that emits one path and exits 2 on every attempt: exit 1, stdout empty, exactly 3 attempts" || ko "(d2)" "exit $RC out «$OUT» reads $(reads)"

for mode in read-tree:first write-tree:first; do
  snap "$A" FAKE_FAIL=$mode
  oneid && [ $RC = 0 ] && complete "$OUT" "$A" && [ "$(reads)" = 2 ] && [ "$(left)" = 0 ] \
    && ok "(f) ${mode%%:*} fails on the first call only: exit 0 on attempt 2 with the complete tree" || ko "(f) $mode" "exit $RC out «$OUT» reads $(reads)"
done
for mode in read-tree:always write-tree:always; do
  snap "$A" FAKE_FAIL=$mode
  [ $RC = 1 ] && [ -z "$OUT" ] && [ "$(reads)" = 3 ] && [[ "$ERR" == *"fatal: injected ${mode%%:*} failure"* ]] && [ "$(left)" = 0 ] \
    && ok "(f) ${mode%%:*} always fails: exit 1 after 3 attempts, stdout empty, the injected error on stderr, no index left" || ko "(f) $mode" "exit $RC out «$OUT» reads $(reads) err «${ERR:0:200}»"
done

E="$W/e"; rm -rf "$E"; git init -q "$E"; git -C "$E" config core.autocrlf false; printf 'base\n' > "$E/base.txt"; git -C "$E" add -A && git -C "$E" commit -q -m base
mkdir -p "$E/bin" "$E/node_modules" "$E/fresh/bin" "$E/fresh/node_modules"
for p in bin/excluded.txt node_modules/excluded.txt fresh/bin/excluded.txt fresh/node_modules/excluded.txt; do printf 'x\n' > "$E/$p"; done
printf 'keep\r\nme\n' > "$E/fresh/keep.txt"
snap "$E"
names=$(git -C "$E" ls-tree -r --name-only "$OUT" 2>/dev/null)
oneid && [ $RC = 0 ] && [ "$(git -C "$E" rev-parse "$OUT:fresh/keep.txt")" = "$(git -C "$E" hash-object fresh/keep.txt)" ] && ! grep -q 'excluded' <<<"$names" \
  && ok "(e) bin/ and node_modules/ paths, at the root and in an untracked folder, are left out; fresh/keep.txt is in" || ko "(e)" "exit $RC names «$(tr '\n' ' ' <<<"$names")»"

[ "$TREE_A" != "" ] || ko "(a) tree" "no tree"
exit $failed

#!/bin/bash
# The kit's check of the delivery scripts, run for real (Lane 750, a work item): bash delivery-steps.check.sh <tree>
# commit_cr.sh, merge_main_in.sh and next_branch.sh (and the common.sh they source) of <tree> are copied beside a scratch repository
# under $PIPELINE_WORK/checks-work/delivery-steps/ — a checkout m/ on CRs/the change request, a bare origin.git, a second clone other/ that moves
# origin's main, a lanes folder lanes/ — and run there. Nothing of <tree> or of any real checkout is written, nothing is pushed
# and nothing reaches the network: origin is a folder. A fixture hook (pre-commit, pre-push) and a stand-in `git` that refuses
# ls-remote or races a fetch are the only doubles. Cases are the spec's D1–D18 (amendments A1–A20), D19–D20 of the fix rounds, D21 of the change request's 978-path commit; one
# line each, PASS or FAIL; exit 1 when any fails.
: "${PIPELINE_WORK:?PIPELINE_WORK is not set: the checks keep their scratch folders under it}"
R="$(cd "$1" && pwd)"; mkdir -p "$PIPELINE_WORK/checks-work" && W="$(cd "$PIPELINE_WORK/checks-work" && pwd)/delivery-steps"
export GIT_AUTHOR_NAME=kit-check GIT_AUTHOR_EMAIL=kit-check GIT_COMMITTER_NAME=kit-check GIT_COMMITTER_EMAIL=kit-check
M="$W/m"; O="$W/origin.git"; X="$W/other"; LANES="$W/lanes"; K="$W/kit"; REAL_GIT="$(command -v git)"
ENVS=(KIT_LANES="$LANES" PIPELINE_WORK="$W/work")
failed=0; npass=0; nfail=0
ok() { echo "PASS $1"; npass=$((npass + 1)); }; ko() { echo "FAIL $1 — $2"; failed=1; nfail=$((nfail + 1)); }
# is <case> <condition result> <what was seen>
is() { if [ "$2" = 0 ]; then ok "$1"; else ko "$1" "$3"; fi; }
rm -rf "$W"; mkdir -p "$W/kit" "$W/lanes" "$W/work" "$W/bin"
for f in common.sh commit_cr.sh merge_main_in.sh next_branch.sh; do [ -f "$R/tools/pipeline/$f" ] && cp "$R/tools/pipeline/$f" "$K/"; done
# a stand-in git: with FAKE_LSREMOTE_FAIL set, `git ls-remote` fails the way an unreachable remote does; with FAKE_RACE_SHA set, the
# first `git fetch` is followed at once by another fetch of origin's main after origin moved it to FAKE_RACE_SHA (in the bare
# repository FAKE_RACE_GITDIR) — what main_sync.sh check, fetching in the same repository, can do between two reads of
# refs/remotes/origin/main; otherwise the real one
cat > "$W/bin/git" <<EOF
#!/bin/bash
[ -n "\$FAKE_LSREMOTE_FAIL" ] && [ "\$1" = ls-remote ] && exit 128
if [ -n "\$FAKE_RACE_SHA" ] && [ "\$1" = fetch ] && [ ! -e "\$FAKE_RACE_MARK" ]; then
  : > "\$FAKE_RACE_MARK"; "$REAL_GIT" "\$@"; rc=\$?
  "$REAL_GIT" --git-dir="\$FAKE_RACE_GITDIR" update-ref refs/heads/main "\$FAKE_RACE_SHA" && "$REAL_GIT" fetch -q origin +refs/heads/main:refs/remotes/origin/main
  exit \$rc
fi
exec "$REAL_GIT" "\$@"
EOF
chmod +x "$W/bin/git"

# run <script> <argument>…: OUT and RC of the scratch kit's script, run in the checkout
run() { local s="$1"; shift; OUT=$(cd "$M" && env "${ENVS[@]}" bash "$K/$s" "$@" 2>&1); RC=$?; OUT=${OUT//$'\r'/}; }
last_is_exit() { [ "$(tail -n 1 <<<"$OUT")" = "exit=$RC" ]; }
show() { echo "exit $RC «$(tr '\n' '|' <<<"$OUT" | sed "s|$W|<w>|g" | cut -c1-300)»"; }
g() { git -C "$M" "$@"; }
head_of() { g rev-parse HEAD; }
# merge_pending: Git's merge marker exists in the checkout (the path Git prints is relative to the checkout)
merge_pending() { [ -e "$M/$(g rev-parse --git-path MERGE_HEAD)" ]; }
# state: everything a refused call must leave as it was — HEAD, branch, status, index, the checkout's branches, origin's refs, every file's bytes
state() {
  echo "$(head_of)|$(g branch --show-current)|$(g status --porcelain=v1 -uall | tr '\n' ';')|$(g diff --cached --name-only | tr '\n' ';')|$(g for-each-ref refs/heads | tr '\n' ';')|$(git -C "$O" for-each-ref | tr '\n' ';')|$(cd "$M" && find . -path ./.git -prune -o -type f -print0 | LC_ALL=C sort -z | xargs -0 cksum | tr '\n' ';')"
}
put() { mkdir -p "$(dirname "$M/$1")"; printf '%b' "$2" > "$M/$1"; }
# on_main <path> <text>…: one more commit on origin's main, from the second clone (a path is added even when ignored)
on_main() {
  [ -d "$X" ] || git clone -q "$O" "$X"
  git -C "$X" fetch -q origin && git -C "$X" checkout -q -B main origin/main
  while [ $# -ge 2 ]; do mkdir -p "$(dirname "$X/$1")"; printf '%b' "$2" > "$X/$1"; git -C "$X" add -f -- "$1"; shift 2; done
  git -C "$X" commit -q -m "main moves" && git -C "$X" push -q origin main
}
# fresh: a new scratch repository — c1 on main, CRs/the change request at c1 on origin and checked out
fresh() {
  rm -rf "$M" "$O" "$X" "$W/hook."*; mkdir -p "$W/work"
  git init -q -b main "$M" && git -C "$M" config core.autocrlf false && git init -q --bare -b main "$O" || return 1
  printf 'ignored.txt\n' > "$M/.gitignore"
  put a.txt 'a1\na2\na3\na4\na5\n'; put keep.txt 'k1\n'; put c.txt 'c1\n'; put docs/a.md 'a\n'; put docs/b.md 'b\n'
  put docs/DATA-DICTIONARY.md 'dict1\n'; put backend/Project.Data/Migrations/café.sql 'v1\n'
  g add -A && g commit -q -m base && g remote add origin "$O" && g push -q origin main && g switch -q -c CRs/the change request && g push -q -u origin CRs/the change request
}
msgfile() { printf 'the subject\n\nthe body\n' > "$W/msg.txt"; }
list() { printf '%s\n' "$@" > "$W/paths.txt"; }
cd "$W" || exit 1
fresh || { echo "FAIL setup — the scratch repository could not be built"; echo "0 PASS, 1 FAIL"; exit 1; }
msgfile

# ---- D1: a commit of two listed paths
put docs/a.md 'a2\n'; put docs/b.md 'b2\n'; put c.txt 'c2\n'; old=$(head_of); list docs/a.md docs/b.md
run commit_cr.sh "$W/msg.txt" "$W/paths.txt"
[ $RC = 0 ] && [[ "$OUT" == *"commit $(head_of) paths 2"* ]] && [ "$(g rev-parse HEAD^)" = "$old" ] && [ "$(g show --name-only --format= HEAD | sort | tr '\n' ' ')" = "docs/a.md docs/b.md " ] \
  && [ "$(g log -1 --format=%B | sed -e :a -e '/^\n*$/{$d;N;ba' -e '}')" = "$(cat "$W/msg.txt" | sed -e :a -e '/^\n*$/{$d;N;ba' -e '}')" ] && last_is_exit; is D1 $? "$(show) head $(head_of)"
[ "$(g status --porcelain | tr '\n' ';')" = " M c.txt;" ]; is D1b $? "the unlisted change was touched: $(g status --porcelain | tr '\n' ';')"

# ---- D21: a list longer than a Windows command line takes: 1200 new
# paths of about 90 characters each, about 108 KB, with one non-ASCII path among them; all committed, the unlisted change untouched
fresh; put c.txt 'c2\n'; big=()
for i in $(seq -w 1 1200); do p="backend/Modules/Workflow/Project.Workflow.Contracts/Records/AVeryLongRecordNameThatFillsTheCommandLine$i.cs"; put "$p" "r$i\n"; big+=("$p"); done
put "docs/café-long.md" 'x\n'; big+=("docs/café-long.md"); list "${big[@]}"
run commit_cr.sh "$W/msg.txt" "$W/paths.txt"
[ $RC = 0 ] && [[ "$OUT" == *"commit $(head_of) paths 1201"* ]] && [ "$(g show --name-only --format= HEAD | sed '/^$/d' | wc -l | tr -d ' ')" = 1201 ] \
  && [ "$(g status --porcelain | tr '\n' ';')" = " M c.txt;" ] && [ ! -e "$M/.git/commit_cr.pathspec" ] && last_is_exit; is D21 $? "$(show)"

# ---- D2: on main
fresh; put docs/a.md 'a2\n'; g switch -q main; list docs/a.md; s0=$(state)
run commit_cr.sh "$W/msg.txt" "$W/paths.txt"
[ $RC = 2 ] && [[ "$OUT" == *"refused: main"* ]] && [ "$(state)" = "$s0" ] && last_is_exit; is D2 $? "$(show)"

# ---- D3: a list that would stage more than it names: «.», «-A», a pattern, a leading dash or colon, a directory, a parent path
fresh; put docs/a.md 'a2\n'; put c.txt 'c2\n'; s0=$(state); bad=0
for line in . -A --all 'docs/*' 'docs/?.md' -x ':(top)docs/a.md' docs docs/ ../x /abs; do
  list "$line"; run commit_cr.sh "$W/msg.txt" "$W/paths.txt"
  { [ $RC = 2 ] && [[ "$OUT" == *"refused path: $line"* ]] && [ "$(state)" = "$s0" ]; } || { bad=1; echo "  «$line»: $(show)"; }
done; is D3 $bad "a list line was not refused with nothing staged (above)"

# ---- D4: something staged beforehand; and a second call while a commit holds the lock (A15)
fresh; put docs/a.md 'a2\n'; put c.txt 'c2\n'; g add c.txt; list docs/a.md; s0=$(state)
run commit_cr.sh "$W/msg.txt" "$W/paths.txt"
[ $RC = 1 ] && [[ "$OUT" == *"already staged: c.txt"* ]] && [ "$(state)" = "$s0" ] && last_is_exit; is D4 $? "$(show)"
fresh; put docs/a.md 'a2\n'; put docs/b.md 'b2\n'; list docs/a.md
printf '#!/bin/bash\ntouch "%s/hook.in"\nfor i in $(seq 1 600); do [ -f "%s/hook.go" ] && exit 0; sleep 0.1; done\nexit 1\n' "$W" "$W" > "$M/.git/hooks/pre-commit"; chmod +x "$M/.git/hooks/pre-commit"
( cd "$M" && env "${ENVS[@]}" bash "$K/commit_cr.sh" "$W/msg.txt" "$W/paths.txt" > "$W/first.out" 2>&1; echo $? > "$W/first.rc" ) &
first=$!; for i in $(seq 1 200); do [ -f "$W/hook.in" ] && break; sleep 0.1; done
s0=$(state); busy=0
run commit_cr.sh "$W/msg.txt" "$W/paths.txt"; { [ $RC = 1 ] && [[ "$OUT" == *"delivery busy"* ]]; } || { busy=1; echo "  commit_cr: $(show)"; }
run merge_main_in.sh; { [ $RC = 1 ] && [[ "$OUT" == *"delivery busy"* ]]; } || { busy=1; echo "  merge_main_in: $(show)"; }
run next_branch.sh 1; { [ $RC = 1 ] && [[ "$OUT" == *"delivery busy"* ]]; } || { busy=1; echo "  next_branch: $(show)"; }
[ "$(state)" = "$s0" ] || { busy=1; echo "  the state changed under the busy calls"; }
touch "$W/hook.go"; wait "$first"
[ "$busy" = 0 ] && [ "$(cat "$W/first.rc")" = 0 ] && [ "$(g show --name-only --format= HEAD | tr '\n' ' ')" = "docs/a.md " ]; is D4b $? "busy=$busy first rc $(cat "$W/first.rc") $(head -c 200 "$W/first.out")"

# ---- D5: a listed path with no change
fresh; put docs/a.md 'a2\n'; list docs/a.md keep.txt; s0=$(state)
run commit_cr.sh "$W/msg.txt" "$W/paths.txt"
[ $RC = 1 ] && [[ "$OUT" == *"no change at keep.txt"* ]] && [ "$(state)" = "$s0" ] && last_is_exit; is D5 $? "$(show)"

# ---- D6: an empty list
fresh; put docs/a.md 'a2\n'; : > "$W/paths.txt"; s0=$(state)
run commit_cr.sh "$W/msg.txt" "$W/paths.txt"
[ $RC = 0 ] && [[ "$OUT" == *"nothing to commit"* ]] && [ "$(state)" = "$s0" ] && last_is_exit; is D6 $? "$(show)"

# ---- D7: a missing argument, or an argument given to the two that take none
fresh; s0=$(state); bad=0
run commit_cr.sh "$W/msg.txt"; [ $RC = 2 ] || { bad=1; echo "  commit_cr: $(show)"; }
run merge_main_in.sh extra; [ $RC = 2 ] || { bad=1; echo "  merge_main_in: $(show)"; }
run next_branch.sh; [ $RC = 2 ] || { bad=1; echo "  next_branch: $(show)"; }
run next_branch.sh x8; [ $RC = 2 ] || { bad=1; echo "  next_branch x8: $(show)"; }
[ "$(state)" = "$s0" ] || bad=1; is D7 $bad "a call with the wrong arguments was not refused with 2 (above)"

# ---- D8: up to date
fresh; s0=$(state); run merge_main_in.sh
[ $RC = 0 ] && [[ "$OUT" == *"already up to date"* ]] && [ "$(state)" = "$s0" ] && last_is_exit; is D8 $? "$(show)"

# ---- D9: a fast-forward, a merge commit of two parents (A14), and an ignored file in the way (A18)
fresh; on_main docs/new.md 'n\n'; run merge_main_in.sh
[ $RC = 0 ] && [[ "$OUT" == *"fast-forward $(head_of)"* ]] && [ "$(head_of)" = "$(git -C "$O" rev-parse main)" ] && last_is_exit; is D9a $? "$(show)"
fresh; put c.txt 'c2\n'; g add c.txt && g commit -q -m "own work" && g push -q origin CRs/the change request; on_main docs/new.md 'n\n'; run merge_main_in.sh
[ $RC = 0 ] && [[ "$OUT" == *"merged $(head_of)"* ]] && [ "$(g rev-list --parents -n 1 HEAD | wc -w | tr -d ' ')" = 3 ] && [ "$(g log -1 --format=%s)" = "Merge origin/main into CRs/the change request" ] && last_is_exit; is D9b $? "$(show)"
fresh; put ignored.txt 'mine\n'; on_main ignored.txt 'theirs\n' docs/new.md 'n\n'; s0=$(state); run merge_main_in.sh
[ $RC = 1 ] && [ "$(state)" = "$s0" ] && ! merge_pending && [ "$(cat "$M/ignored.txt")" = mine ] && last_is_exit; is D9c $? "$(show)"
# a fast-forward stays one under merge.ff=false: the line says «fast-forward», so HEAD must be origin's main, never a merge commit (fix round 1)
fresh; g config merge.ff false; on_main docs/new.md 'n\n'; run merge_main_in.sh
[ $RC = 0 ] && [[ "$OUT" == *"fast-forward $(head_of)"* ]] && [ "$(head_of)" = "$(git -C "$O" rev-parse main)" ] && last_is_exit; is D9d $? "$(show) head $(head_of) main $(git -C "$O" rev-parse main)"

# ---- D10: a conflict left for Claude; and an unfinished merge refused (A17)
fresh; put a.txt 'a1\nMINE\na3\na4\na5\n'; g commit -q -am mine; on_main a.txt 'a1\nTHEIRS\na3\na4\na5\n'; run merge_main_in.sh
[ $RC = 3 ] && [[ "$OUT" == *"conflicts: a.txt"* ]] && merge_pending && last_is_exit; is D10 $? "$(show)"
fresh; on_main docs/new.md 'n\n'; g fetch -q origin; g merge -q --no-commit --no-ff -s ours refs/remotes/origin/main >/dev/null 2>&1
s0=$(state); [ -z "$(g status --porcelain)" ] && merge_pending; pre=$?; run merge_main_in.sh
[ $pre = 0 ] && [ $RC = 1 ] && [[ "$OUT" == *"git operation in progress"* ]] && [ "$(state)" = "$s0" ] && merge_pending && last_is_exit; is D10b $? "pre $pre $(show)"

# ---- D11: a protected path conflicts, the names as Git quotes them or not (A11)
prot=0
for pth in docs/DATA-DICTIONARY.md backend/Project.Data/Migrations/café.sql; do
  fresh; g config core.quotePath true; put "$pth" 'mine\n'; g commit -q -am mine; on_main "$pth" 'theirs\n'; s0=$(head_of); run merge_main_in.sh
  { [ $RC = 4 ] && [[ "$OUT" == *"protected: $pth"* ]] && [ "$(head_of)" = "$s0" ] && ! merge_pending && [ -z "$(g diff --name-only --diff-filter=U)" ] && last_is_exit; } || { prot=1; echo "  $pth: $(show)"; }
done; is D11 $prot "a protected conflict was not refused and aborted (above)"

# ---- D12: the next branch (sprint/01 from a CR branch), and an ignored file in the way of main's fast-forward (A18)
fresh; on_main docs/new.md 'n\n'; run next_branch.sh 1
[ $RC = 0 ] && [[ "$OUT" == *"verify ok"* ]] && [ "$(git -C "$O" rev-parse sprint/01)" = "$(git -C "$O" rev-parse main)" ] && [ "$(g branch --show-current)" = sprint/01 ] && last_is_exit; is D12 $? "$(show)"
fresh; put ignored.txt 'mine\n'; on_main ignored.txt 'theirs\n'; s0=$(state); run next_branch.sh 1
[ $RC = 1 ] && [ "$(state)" = "$s0" ] && [ "$(cat "$M/ignored.txt")" = mine ] && [ -z "$(g branch --list sprint/01)" ] && [ -z "$(git -C "$O" branch --list sprint/01)" ] && last_is_exit; is D12b $? "$(show)"
# local main tracks a file the CR branch ignores and holds: the switch to main refuses rather than overwrite it (fix round 1)
fresh; g switch -q main; put ignored.txt 'main\n'; g add -f ignored.txt && g commit -q -m "main tracks it" && g push -q origin main; g switch -q CRs/the change request
put ignored.txt 'mine\n'; s0=$(state); run next_branch.sh 1
[ $RC = 1 ] && [[ "$OUT" == *"switch failed"* ]] && [ "$(state)" = "$s0" ] && [ "$(cat "$M/ignored.txt")" = mine ] && [ -z "$(g branch --list sprint/01)" ] && [ -z "$(git -C "$O" branch --list sprint/01)" ] && last_is_exit; is D12c $? "$(show) ignored.txt «$(cat "$M/ignored.txt")»"

# ---- D13: a CR branch is followed by sprint/01 alone (the lead, 2026-12-03), so any other number is refused; 18446744073709551624 is 2^64 + 8, which bash arithmetic wraps to 8 (hunt r2)
fresh; s0=$(state); bad=0
for n in 2 8 0 08x 18446744073709551624; do run next_branch.sh "$n"; { [ $RC = 2 ] && [ "$(state)" = "$s0" ]; } || { bad=1; echo "  $n: $(show)"; }; done
is D13 $bad "a number other than the next was not refused with 2 (above)"

# ---- D14: the name is taken; the name taken between the check and the push (A9); the push parser (A20)
fresh; on_main docs/new.md 'n\n'; git -C "$O" branch sprint/01 main; s0=$(state); run next_branch.sh 1
[ $RC = 1 ] && [[ "$OUT" == *"taken: sprint/01"* ]] && [ "$(state)" = "$s0" ] && last_is_exit; is D14 $? "$(show)"
for where in ancestor tip; do
  fresh; first=$(head_of); on_main docs/new.md 'n\n'; tipsha=$(git -C "$O" rev-parse main); [ $where = ancestor ] && seed=$first || seed=$tipsha
  printf '#!/bin/bash\ngit --git-dir="%s" update-ref refs/heads/sprint/01 %s\nexit 0\n' "$O" "$seed" > "$M/.git/hooks/pre-push"; chmod +x "$M/.git/hooks/pre-push"
  run next_branch.sh 1
  [ $RC = 1 ] && [[ "$OUT" == *"push refused"* ]] && [ "$(git -C "$O" rev-parse sprint/01)" = "$seed" ] && last_is_exit; is "D14-$where" $? "$(show)"
done
( source "$K/common.sh" 2>/dev/null; d=refs/heads/sprint/01; bad=0
  printf '*\t%s:%s\t[new branch]\n' $d $d | push_created_new_ref $d || bad=1
  for flag in ' ' '=' '!' '+' '-'; do printf '%s\t%s:%s\t0..1\n' "$flag" $d $d | push_created_new_ref $d && bad=1; done
  printf '*\trefs/heads/other:refs/heads/other\t[new branch]\n' | push_created_new_ref $d && bad=1
  exit $bad ); is D14-parser $? "the porcelain parser did not accept only the «*» line of the destination"

# ---- D15: only the listed path is committed; the other change is left, and then the other two scripts refuse a dirty tree (A3)
fresh; put a.txt 'a1\nx\na3\na4\na5\n'; put keep.txt 'k2\n'; list a.txt
run commit_cr.sh "$W/msg.txt" "$W/paths.txt"
[ $RC = 0 ] && [ "$(g show --name-only --format= HEAD | tr '\n' ' ')" = "a.txt " ] && [ "$(g status --porcelain | tr '\n' ';')" = " M keep.txt;" ] && [ -z "$(g diff --cached --name-only)" ]; is D15 $? "$(show)"
s0=$(state); bad=0
run merge_main_in.sh; { [ $RC = 1 ] && [[ "$OUT" == *"commit first"* ]] && [ "$(state)" = "$s0" ]; } || { bad=1; echo "  merge_main_in: $(show)"; }
run next_branch.sh 1; { [ $RC = 1 ] && [[ "$OUT" == *"commit first"* ]] && [ "$(state)" = "$s0" ]; } || { bad=1; echo "  next_branch: $(show)"; }
is D15b $bad "a dirty tree was not refused with «commit first» and nothing changed (above)"

# ---- D16: a literal path with brackets, never a directory or a pathspec (A1, A10)
fresh; put docs/a.md 'a2\n'; put docs/b.md 'b2\n'; s0=$(state); bad=0
for line in docs ':(top)docs/a.md'; do list "$line"; run commit_cr.sh "$W/msg.txt" "$W/paths.txt"; { [ $RC = 2 ] && [ "$(state)" = "$s0" ]; } || { bad=1; echo "  «$line»: $(show)"; }; done
is D16a $bad "a directory or a pathspec was not refused with 2 (above)"
fresh; put 'docs/a[1].md' 'x\n'; put docs/a1.md 'y\n'; list 'docs/a[1].md'; s0=$(head_of)
printf '#!/bin/bash\nexit 1\n' > "$M/.git/hooks/pre-commit"; chmod +x "$M/.git/hooks/pre-commit"
run commit_cr.sh "$W/msg.txt" "$W/paths.txt"
[ $RC = 1 ] && [[ "$OUT" == *"commit failed"* ]] && [ "$(head_of)" = "$s0" ] && [ -z "$(g diff --cached --name-only)" ] && [ -f "$M/docs/a[1].md" ] && [ -f "$M/docs/a1.md" ] && last_is_exit; is D16b $? "$(show)"
rm -f "$M/.git/hooks/pre-commit"; run commit_cr.sh "$W/msg.txt" "$W/paths.txt"
[ $RC = 0 ] && [ "$(g show --name-only --format= HEAD | tr '\n' ' ')" = "docs/a[1].md " ] && [ "$(g status --porcelain | tr '\n' ';')" = "?? docs/a1.md;" ]; is D16c $? "$(show)"

# ---- D17: local main ahead of origin's: refused, still on the CR branch
fresh; g switch -q main; put c.txt 'ahead\n'; g commit -q -am ahead; g switch -q CRs/the change request; s0=$(state); run next_branch.sh 1
[ $RC = 1 ] && [[ "$OUT" == *"main cannot fast-forward"* ]] && [ "$(state)" = "$s0" ] && [ -z "$(git -C "$O" branch --list sprint/01)" ] && last_is_exit; is D17 $? "$(show)"

# ---- D18: a fetch that fails, a name check that fails, a remote branch missing, a fetch refspec of the CR branch alone (A13, A16)
fresh; g remote set-url origin "$W/nowhere.git"; s0=$(state); bad=0
run next_branch.sh 1; { [ $RC = 1 ] && [[ "$OUT" == *"fetch failed"* ]] && [ "$(state)" = "$s0" ]; } || { bad=1; echo "  next_branch: $(show)"; }
run merge_main_in.sh; { [ $RC = 1 ] && [[ "$OUT" == *"fetch failed"* ]] && [ "$(state)" = "$s0" ]; } || { bad=1; echo "  merge_main_in: $(show)"; }
is D18a $bad "an unreachable origin was not «fetch failed» with nothing changed (above)"
fresh; s0=$(state); OUT=$(cd "$M" && env "${ENVS[@]}" PATH="$W/bin:$PATH" FAKE_LSREMOTE_FAIL=1 bash "$K/next_branch.sh" 1 2>&1); RC=$?; OUT=${OUT//$'\r'/}
[ $RC = 1 ] && [[ "$OUT" == *"remote name check failed"* ]] && [ "$(state)" = "$s0" ] && last_is_exit; is D18b $? "$(show)"
fresh; git -C "$O" update-ref -d refs/heads/CRs/the change request; s0=$(state); run merge_main_in.sh
[ $RC = 1 ] && [[ "$OUT" == *"remote branch missing"* ]] && [ "$(state)" = "$s0" ] && last_is_exit; is D18c $? "$(show)"
fresh; g config remote.origin.fetch '+refs/heads/CRs/the change request:refs/remotes/origin/CRs/the change request'; on_main docs/new.md 'n\n'; run next_branch.sh 1
[ $RC = 0 ] && [ "$(git -C "$O" rev-parse sprint/01)" = "$(git -C "$O" rev-parse main)" ] && last_is_exit; is D18d $? "$(show)"

# ---- D19: KIT_LANES unset — the usage calls it optional, so each script finds the lanes beside the checkout, ../lanes (fix round 1)
nolanes() { local s="$1"; shift; OUT=$(cd "$M" && env -u KIT_LANES PIPELINE_WORK="$W/work" bash "$K/$s" "$@" 2>&1); RC=$?; OUT=${OUT//$'\r'/}; }
fresh; bad=0
: > "$W/paths.txt"; nolanes commit_cr.sh "$W/msg.txt" "$W/paths.txt"; { [ $RC = 0 ] && [[ "$OUT" == *"nothing to commit"* ]] && last_is_exit; } || { bad=1; echo "  commit_cr: $(show)"; }
nolanes merge_main_in.sh; { [ $RC = 0 ] && [[ "$OUT" == *"already up to date"* ]] && last_is_exit; } || { bad=1; echo "  merge_main_in: $(show)"; }
on_main docs/new.md 'n\n'; nolanes next_branch.sh 1; { [ $RC = 0 ] && [[ "$OUT" == *"verify ok"* ]] && last_is_exit; } || { bad=1; echo "  next_branch: $(show)"; }
is D19 $bad "a script run with KIT_LANES unset did not do its job (above)"

# ---- D20: origin's main moves and is fetched again by another process right after the script's fetch (A16, fix round 2): the
# script merges or branches from the id its own fetch reported, never from refs/remotes/origin/main read again afterwards
raced() { local s="$1"; shift; OUT=$(cd "$M" && env "${ENVS[@]}" PATH="$W/bin:$PATH" FAKE_RACE_SHA="$later" FAKE_RACE_GITDIR="$O" FAKE_RACE_MARK="$W/hook.race" bash "$K/$s" "$@" 2>&1); RC=$?; OUT=${OUT//$'\r'/}; }
race_setup() { fresh; on_main docs/new.md 'n\n'; fetched=$(git -C "$O" rev-parse main); on_main docs/later.md 'l\n'; later=$(git -C "$O" rev-parse main); git -C "$O" update-ref refs/heads/main "$fetched"; }
race_setup; raced merge_main_in.sh
[ $RC = 0 ] && [[ "$OUT" == *"fast-forward $fetched"* ]] && [ "$(head_of)" = "$fetched" ] && [ "$(g rev-parse refs/remotes/origin/main)" = "$later" ] && last_is_exit; is D20a $? "$(show) head $(head_of) fetched $fetched later $later"
race_setup; raced next_branch.sh 1
[ $RC = 0 ] && [[ "$OUT" == *"verify ok $fetched"* ]] && [ "$(git -C "$O" rev-parse sprint/01)" = "$fetched" ] && [ "$(g rev-parse refs/remotes/origin/main)" = "$later" ] && last_is_exit; is D20b $? "$(show) the change request $(git -C "$O" rev-parse sprint/01 2>/dev/null) fetched $fetched later $later"

# ---- D21: the team's branch kinds: a developer's PC delivers only a task branch; a task branch is the lead's step for the next branch and the merge
fresh; g switch -q -c sprint/01; g push -q -u origin sprint/01; s0=$(state)
ENVS+=(KIT_ROLE=developer); run commit_cr.sh "$W/msg.txt" "$W/paths.txt"
[ $RC = 2 ] && [ "$(tail -n 2 <<<"$OUT" | head -n 1)" = "refused: a developer's PC delivers only a task branch" ] && last_is_exit && [ "$(state)" = "$s0" ]; is D21a $? "$(show)"
run next_branch.sh 2; { [ $RC = 2 ] && [[ "$OUT" == *"a developer's PC delivers only a task branch"* ]]; }; is D21b $? "$(show)"
unset 'ENVS[${#ENVS[@]}-1]'
run commit_cr.sh "$W/msg.txt" "$W/paths.txt"; [ $RC = 0 ] && [[ "$OUT" == *"nothing to commit"* ]] && last_is_exit; is D21c $? "$(show)"
run next_branch.sh 2; [ $RC = 0 ] && [[ "$OUT" == *"verify ok"* ]] && [ "$(git -C "$O" rev-parse sprint/02)" = "$(git -C "$O" rev-parse main)" ] && [ "$(g branch --show-current)" = sprint/02 ] && last_is_exit; is D21d $? "$(show)"
run next_branch.sh 4; [ $RC = 2 ] && [[ "$OUT" == *"is not sprint/02 + 1"* ]]; is D21e $? "$(show)"
fresh; g switch -q -c sprint/99; g push -q -u origin sprint/99; run next_branch.sh 100
[ $RC = 0 ] && [ "$(g branch --show-current)" = sprint/100 ]; is D21f $? "$(show)"
g switch -q -c sprint/999; run next_branch.sh 1000; [ $RC = 2 ] && [[ "$OUT" == *"sprint/999 is the last"* ]]; is D21g $? "$(show)"
fresh; g switch -q -c feature/9999-test-run; ENVS+=(KIT_ROLE=lead)
run next_branch.sh 1; { [ $RC = 2 ] && [[ "$OUT" == *"refused: the lead's step"* ]]; }; is D21h $? "$(show)"
run merge_main_in.sh; { [ $RC = 2 ] && [[ "$OUT" == *"refused: the lead's step"* ]]; }; is D21i $? "$(show)"
unset 'ENVS[${#ENVS[@]}-1]'

echo "$npass PASS, $nfail FAIL"
exit $failed

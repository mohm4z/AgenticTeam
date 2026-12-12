#!/bin/bash
# The kit's check of the pipeline's work folder (Lane 225, TSK-29; the one root, Lane 954): bash work-dir.check.sh <tree>
# common.sh of <tree> (with export_hunt_patches.sh, one script that uses the folder, and make_lane_flow.py, which fills a lane's
# run with it) is copied into a scratch repository under
# $PIPELINE_WORK/checks-work/work-dir/ — its own primary checkout, put on the branch each case needs with git's plumbing — and
# work_root and work_dir are asked there: PIPELINE_WORK when it is set, otherwise <work root>/CR-<n> from the branch CRs/CR-<n>,
# the work root being an absolute KIT_WORK or else <primary checkout>/../work, made when missing, and a refusal (exit 2, one
# sentence on stderr) when neither gives a folder. Nothing is written under the real root. The last cases read the text of
# <tree>: no script but common.sh reads PIPELINE_WORK. One line per case, PASS or FAIL; exit 1 when any fails.
: "${PIPELINE_WORK:?PIPELINE_WORK is not set: the checks keep their scratch folders under it}"
R="$(cd "$1" && pwd)"; P="$R/tools/pipeline"; mkdir -p "$PIPELINE_WORK/checks-work" && W="$(cd "$PIPELINE_WORK/checks-work" && pwd)/work-dir"
rm -rf "$W"; mkdir -p "$W/repo/tools/pipeline" "$W/lanes" "$W/given"
K="$W/repo/tools/pipeline"; cp "$P/common.sh" "$P/export_hunt_patches.sh" "$K/"; cp "$P/make_lane_flow.py" "$P/lane-run.js" "$P/lane_state.py" "$P/seats.sh" "$P/spec_check.py" "$K/" 2>/dev/null   # seats.sh: make_lane_flow.py reads its FREE_SEATS (Lane 278); spec_check.py: it checks the spec before it writes (Lane 600)
GOOD_SPEC="$(cd "$(dirname "$0")" && pwd)/fixtures/spec-check/good-min.md"   # the one valid plan the kit's checks share (Lane 600)
failed=0
ok() { echo "PASS $1"; }; ko() { echo "FAIL $1 — $2"; failed=1; }
export GIT_AUTHOR_NAME=kit-check GIT_AUTHOR_EMAIL=kit-check GIT_COMMITTER_NAME=kit-check GIT_COMMITTER_EMAIL=kit-check
git init -q "$W/repo" || { echo "FAIL setup — git init"; exit 1; }
commit=$(git -C "$W/repo" commit-tree -m empty "$(git -C "$W/repo" mktree < /dev/null)") || { echo "FAIL setup — no commit"; exit 1; }
# on <branch>: the scratch checkout's HEAD names that branch; detached: it names the commit itself
on() { git -C "$W/repo" update-ref "refs/heads/$1" "$commit" && git -C "$W/repo" symbolic-ref HEAD "refs/heads/$1"; }
detached() { git -C "$W/repo" update-ref --no-deref HEAD "$commit"; }
# ask [VAR=value …]: work_dir of the scratch kit with PIPELINE_WORK and KIT_WORK unset unless given — OUT (stdout), ERR, RC
# Run from the scratch checkout: home_checkout reads the calling folder's branch first, so a check run from a sprint or task
# checkout would otherwise answer for that checkout's branch, not the scratch one.
ask() { OUT=$(cd "$W/repo" && env -u PIPELINE_WORK -u KIT_WORK "$@" bash -c 'source "$1/common.sh"; work_dir' _ "$K" 2>"$W/err.txt"); RC=$?; OUT=${OUT//$'\r'/}; ERR=$(tr -d '\r' < "$W/err.txt"); }
show() { echo "exit $RC out «$(sed "s|$W|<work>|g" <<<"$OUT")» err «$(sed "s|$W|<work>|g" <<<"$ERR" | cut -c1-240)»"; }
refused() { [ $RC = 2 ] && [ -z "$OUT" ] && grep -q 'PIPELINE_WORK is not set' <<<"$ERR" && grep -qF -- "$1" <<<"$ERR" && [ "$(grep -c . <<<"$ERR")" = 1 ]; }

on main; ask PIPELINE_WORK="$W/given"
[ $RC = 0 ] && [ "$OUT" = "$W/given" ] && [ -z "$ERR" ] && ok "D1 PIPELINE_WORK set: work_dir answers that folder, as it was given, whatever the branch" || ko D1 "$(show)"

ask PIPELINE_WORK="$W/given/new/deeper"
[ $RC = 0 ] && [ "$OUT" = "$W/given/new/deeper" ] && [ -d "$W/given/new/deeper" ] && ok "D2 PIPELINE_WORK set to a folder that is not there yet: it is made" || ko D2 "$(show)"

# Windows' own form of a path for a native comparison; the same text elsewhere
native() { cygpath -am "$1" 2>/dev/null || echo "$1"; }
on CRs/the change request; ask
[ $RC = 0 ] && [ "$OUT" = "$W/work/the change request" ] && [ -d "$W/work/the change request" ] && [ -z "$ERR" ]   && ok "D3 PIPELINE_WORK and KIT_WORK unset, the branch CRs/the change request: <primary>/../work/the change request, made" || ko D3 "$(show)"

mkdir -p "$W/given-root"; ask KIT_WORK="$(native "$W/given-root")"
[ $RC = 0 ] && [ "$(native "$OUT")" = "$(native "$W/given-root")/the change request" ] && [ -d "$W/given-root/the change request" ] && [ -z "$ERR" ]   && ok "D4 KIT_WORK an absolute folder (in Windows' own form there): <it>/the change request, compared in that form, the checkout's own work folder left alone" || ko D4 "$(show)"

# D5: a root of its own that already holds the change request and a file — only the missing the change request is added to it
rm -rf "$W/work"; mkdir -p "$W/work/the change request"; echo kept > "$W/work/the change request/kept.txt"; ask
[ $RC = 0 ] && [ "$OUT" = "$W/work/the change request" ] && [ -z "$ERR" ] && [ "$(cd "$W/work" && find . | LC_ALL=C sort | tr '\n' ' ')" = ". ./the change request ./the change request ./the change request/kept.txt " ] && [ "$(cat "$W/work/the change request/kept.txt")" = kept ] \
  && ok "D5 a work root that already holds CR folders is answered as it is: the change request made beside the change request, the change request and its file untouched, nothing else made" || ko D5 "$(show) entries: $(cd "$W/work" 2>/dev/null && find . | LC_ALL=C sort | tr '\n' ' ')"
rm -rf "$W/work/the change request"

on CRs/the change request; ask
[ $RC = 0 ] && [ "$OUT" = "$W/work/the change request" ] && ok "D5b the number is the branch's own (CRs/the change request → the change request)" || ko D5b "$(show)"

bad=""; before=$(find "$W/work" "$W/given-root" 2>/dev/null | sort)
for b in main CRs/the change requestx CRs/CR- feature/CRs/the change request crs/cr-7; do on "$b"; ask; refused "«$b»" || bad="$bad $b: $(show);"; done
detached; ask; refused "detached HEAD" || bad="$bad detached: $(show);"
[ -z "$bad" ] && [ "$before" = "$(find "$W/work" "$W/given-root" 2>/dev/null | sort)" ]   && ok "D6 PIPELINE_WORK unset on a branch that is not CRs/CR-<n> (main, CRs/the change requestx, CRs/CR-, feature/CRs/the change request, crs/cr-7) or on a detached HEAD: exit 2, nothing on stdout, one sentence on stderr naming both — and no folder is made" || ko D6 "$bad"

# ---- the team's branches: branch_kind, the sprint folder, a task branch's recorded sprint
# each name's printed kind and its own return: [<printed>|<return>]
kinds=""
for b in CRs/the change request sprint/01 sprint/100 sprint/00 sprint/000 feature/9999-test-run bugfix/12-a-b feature/9999-Bad main sprint/1 sprint/1000; do
  got=$(bash -c 'source "$1/common.sh"; branch_kind "$2"' _ "$K" "$b" 2>/dev/null); rc=$?
  kinds="$kinds[${got//$'\r'/}|$rc]"
done
[ "$kinds" = "[cr 7|0][sprint 01|0][sprint 100|0][sprint 00|0][sprint 000|0][task 9999 feature|0][task 12 bugfix|0][|1][|1][|1][|1]" ]   && ok "D20 branch kinds: CRs/the change request → cr 7, sprint/01 → sprint 01, sprint/100 → sprint 100, sprint/00 → sprint 00 and sprint/000 → sprint 000 (A12: two or three digits), feature/9999-test-run → task 9999 feature, bugfix/12-a-b → task 12 bugfix, each return 0; feature/9999-Bad, main, sprint/1 and sprint/1000 → nothing, each return 1" || ko D20 "$kinds"
bash -c 'source "$1/common.sh"; is_sprint_folder /w/sprint-1 || is_sprint_folder /w/sprint-1000' _ "$K" >/dev/null 2>&1; outside=$?
bash -c 'source "$1/common.sh"; is_sprint_folder /w/sprint-01 && is_sprint_folder /w/sprint-100 && is_sprint_folder /w/sprint-00 && is_sprint_folder /w/sprint-000' _ "$K" >/dev/null 2>&1
[ $? = 0 ] && [ $outside = 1 ] && ok "D20b sprint folders: sprint-01, sprint-100, sprint-00 and sprint-000 are one, sprint-1 and sprint-1000 are not" || ko D20b "sprint-1 or sprint-1000 answered $outside, or a two- or three-digit folder was not one"
on sprint/03; ask KIT_WORK="$(native "$W/given-root")"
[ $RC = 0 ] && [ "$(native "$OUT")" = "$(native "$W/given-root")/sprint-03" ] && [ -d "$W/given-root/sprint-03" ] && [ -z "$ERR" ] && ok "D21 the primary checkout on sprint/03, KIT_WORK a folder of its own: <KIT_WORK>/sprint-03, made" || ko D21 "$(show)"
ask
[ $RC = 0 ] && [ "$OUT" = "$W/work/sprint-03" ] && [ -d "$W/work/sprint-03" ] && [ -z "$ERR" ] && ok "D21b the same with KIT_WORK unset: <primary>/../work/sprint-03, made" || ko D21b "$(show)"
on feature/5-x-y; ask
[ $RC = 2 ] && [ -z "$OUT" ] && grep -qF 'no sprint recorded' <<<"$ERR" && [ "$(grep -c . <<<"$ERR")" = 1 ] && ok "D22 a task branch with no recorded sprint: exit 2, nothing on stdout, one sentence naming the missing sprint" || ko D22 "$(show)"
git -C "$W/repo" config branch.feature/5-x-y.kitSprint 02; ask
[ $RC = 0 ] && [ "$OUT" = "$W/work/sprint-02" ] && ok "D22b the same branch with git config branch.<b>.kitSprint=02: <primary>/../work/sprint-02" || ko D22b "$(show)"
# D23: a linked task checkout wins over the primary's own branch
on sprint/02; git -C "$W/repo" update-ref refs/heads/feature/9999-test-run "$commit"; git -C "$W/repo" config branch.feature/9999-test-run.kitSprint 01
git -C "$W/repo" worktree add -q "$W/linked" feature/9999-test-run >/dev/null 2>&1 || { echo "FAIL setup — the linked worktree"; exit 1; }
linked() { OUT=$(cd "$W/linked" && env -u PIPELINE_WORK -u KIT_WORK bash -c 'source "$1/common.sh"; work_dir' _ "$K" 2>"$W/err.txt"); RC=$?; OUT=${OUT//$'\r'/}; ERR=$(tr -d '\r' < "$W/err.txt"); }
linked
[ $RC = 0 ] && [ "$OUT" = "$W/work/sprint-01" ] && ok "D23 linked task checkout wins: a linked feature/9999-test-run with kitSprint=01 while the primary is on sprint/02 → <work root>/sprint-01" || ko D23 "$(show)"
git -C "$W/repo" config --unset branch.feature/9999-test-run.kitSprint; linked
[ $RC = 2 ] && [ -z "$OUT" ] && grep -qF 'no sprint recorded' <<<"$ERR" && ok "D23b the config removed: exit 2, empty stdout, no fallback to the primary's sprint" || ko D23b "$(show)"
git -C "$W/repo" worktree remove --force "$W/linked" >/dev/null 2>&1

# D7: no checkout at all — the copy of common.sh sits in a folder with no .git above it
NG="$W/nogit/tools/pipeline"; mkdir -p "$NG"; cp "$P/common.sh" "$NG/"
OUT=$(cd "$W/nogit" && env -u PIPELINE_WORK -u KIT_WORK GIT_CEILING_DIRECTORIES="$W" bash -c 'source "$1/common.sh"; work_dir' _ "$NG" 2>"$W/err.txt"); RC=$?; ERR=$(tr -d '\r' < "$W/err.txt")
[ $RC = 2 ] && [ -z "$OUT" ] && grep -q 'PIPELINE_WORK is not set and no primary checkout' <<<"$ERR" && [ "$(grep -c . <<<"$ERR")" = 1 ]   && ok "D7 PIPELINE_WORK unset with no primary checkout: exit 2, nothing on stdout, one sentence" || ko D7 "$(show)"

on CRs/the change request
OUT=$(cd "$W/repo" && env -u PIPELINE_WORK -u KIT_WORK KIT_LANES="$W/lanes" bash "$K/export_hunt_patches.sh" 99 2>&1); RC=$?; OUT=${OUT//$'\r'/}
grep -qF "L99: no $W/work/the change request/L99/baseline.tree" <<<"$OUT" && ok "D8 a script of the kit takes the folder from work_dir (need_work): export_hunt_patches.sh with PIPELINE_WORK unset looks for the lane under <primary>/../work/the change request" || ko D8 "$(show)"
detached
OUT=$(cd "$W/repo" && env -u PIPELINE_WORK -u KIT_WORK KIT_LANES="$W/lanes" bash "$K/export_hunt_patches.sh" 99 2>&1); RC=$?; OUT=${OUT//$'\r'/}
[ $RC = 2 ] && grep -q 'PIPELINE_WORK is not set' <<<"$OUT" && ! grep -q 'L99' <<<"$OUT" && ok "D9 and stops there when neither source gives a folder: exit 2 with the sentence, before any lane is looked at" || ko D9 "$(show)"

# ---- make_lane_flow.py: the run is made in the same folder, and only for a lane whose spec is there
on CRs/the change request; mkdir -p "$W/lanes/GATE9" "$W/work/the change request/L7"; F="$W/work/the change request/L7/workflow.js"
flow() { OUT=$(cd "$W/repo" && env -u PIPELINE_WORK -u KIT_WORK KIT_LANES="$W/lanes" python "$K/make_lane_flow.py" "$@" 2>&1); RC=$?; OUT=${OUT//$'\r'/}; ERR=""; }
flow GATE9 7 new-order "what it does" TSK-29
[ $RC != 0 ] && grep -q 'no SPEC.md in ' <<<"$OUT" && [ ! -e "$F" ] && ok "D13 make_lane_flow.py for a lane whose folder holds no SPEC.md is refused — the spec is written, argued and corrected before the run — and no workflow.js is written" || ko D13 "$(show)"

cp "$GOOD_SPEC" "$W/work/the change request/L7/SPEC.md"; flow GATE9 7 new-order "what it's for" TSK-29
[ $RC = 0 ] && [ "$(grep -c '// SET' "$F" 2>/dev/null)" = 0 ] && grep -qxF "const WORK = '$(cygpath -m "$W/work/the change request")'" "$F" && grep -qxF "const N = 7" "$F" && grep -qxF "const GATE_NAME = 'GATE9'" "$F" \
  && grep -qxF "const LANES = '$(cygpath -m "$W/lanes")'" "$F" && grep -qF "name: 'lane-7-new-order'," "$F" && grep -qF "description: 'Lane 7: what it\\'s for'," "$F" && [ "$(ls -1 "$W/work/the change request/L7" | LC_ALL=C sort | tr '\n' ' ')" = "ROWS.md SPEC.md STATE.jsonl logs workflow.js " ] && [ "$(ls -1 "$W/work/the change request/L7/logs")" = spec-check.log ] \
  && ok "D14 with the spec there and PIPELINE_WORK unset it writes <primary>/../work/the change request/L7/workflow.js with every SET line filled — the work folder and the lanes folder in the form Windows' programs read — and beside it only ROWS.md, STATE.jsonl (the specced line, lane 955) and logs/spec-check.log (Lane 600), nothing else into the lane's folder" || ko D14 "$(show) files: $(ls "$W/work/the change request/L7" 2>/dev/null | tr '\n' ' ') SET lines left: $(grep -c '// SET' "$F" 2>/dev/null)"

# ---- the text of the tree: one reader of the variable
readers=$(grep -lE '\$\{?PIPELINE_WORK|(os.environ|getenv)[^#]*PIPELINE_WORK' "$P"/*.sh "$P"/*.py "$P"/*.js 2>/dev/null | xargs -r -n1 basename | tr '\n' ' ')
[ "$readers" = "common.sh " ] && ok "D10 no script of tools/pipeline/ but common.sh reads PIPELINE_WORK (not a .sh, not a .py, not lane-run.js — comments included)" || ko D10 "readers: $readers"

outside=$(awk '/^work_dir\(\) \{/ { on = 1 } on && /^\}/ { on = 0; next } !on && !/^[[:space:]]*#/ && /\$\{?PIPELINE_WORK/' "$P/common.sh" | grep -c .)
inside=$(awk '/^work_dir\(\) \{/ { on = 1 } on && /^\}/ { on = 0 } on && /\$\{?PIPELINE_WORK/' "$P/common.sh" | grep -c .)
[ "$outside" = 0 ] && [ "$inside" -ge 1 ] && ok "D11 in common.sh the variable is read inside work_dir alone" || ko D11 "lines reading it outside work_dir: $outside, inside: $inside"

# ---- A3, A7, A17: a KIT_WORK that is not absolute is unset; no checkout is its own sentence
case "$(uname -s)" in MINGW*|MSYS*|CYGWIN*) win=1;; *) win=0;; esac
on CRs/the change request; ask KIT_WORK="rel/root"
[ $RC = 0 ] && [ "$OUT" = "$W/work/the change request" ] && [ "$(grep -c . <<<"$ERR")" = 1 ] && grep -qF 'KIT_WORK=rel/root is not an absolute path; it is ignored' <<<"$ERR"   && ok "D17 a relative KIT_WORK is ignored: the default root and exactly that one line on stderr" || ko D17 "$(show)"
ask KIT_WORK="  "
[ $RC = 0 ] && [ "$OUT" = "$W/work/the change request" ] && [ -z "$ERR" ] && ok "D15 a whitespace-only KIT_WORK is unset: the default root, silently" || ko D15 "$(show)"
if [ $win = 1 ]; then
  ask KIT_WORK="$(cygpath -u "$W/given-root")"
  [ $RC = 0 ] && [ "$OUT" = "$W/work/the change request" ] && [ "$(grep -c . <<<"$ERR")" = 1 ] && grep -qF "KIT_WORK=$(cygpath -u "$W/given-root") is not an absolute path; it is ignored" <<<"$ERR"     && ok "D18 on Windows the Git Bash spelling of a drive (/f/…) is not absolute: the default root and exactly one warning" || ko D18 "$(show)"
  bad18=""
  for form in -am -aw; do   # F:/… and F:\…, each Windows' own spelling of a drive
    given=$(cygpath $form "$W/given-root"); ask KIT_WORK="$given"
    { [ $RC = 0 ] && [ "$(native "$OUT")" = "$(native "$W/given-root")/the change request" ] && [ -z "$ERR" ]; } || bad18="$bad18 cygpath $form: $(show);"
  done
  [ -z "$bad18" ] && ok "D18b on Windows the drive's own spellings, F:/… and F:\\…, are absolute: the override, compared in that form, and no warning" || ko D18b "$bad18"
else
  ok "D18 (Windows' own spelling of a drive: not applicable on this host)"
fi
: > "$W/err.txt"; before16=$(cd "$W" && find . | LC_ALL=C sort)
OUT=$(cd "$W/nogit" && env -u PIPELINE_WORK -u KIT_WORK GIT_CEILING_DIRECTORIES="$W" bash -c 'source "$1/common.sh"; work_root' _ "$NG" 2>"$W/err.txt"); RC=$?; ERR=$(tr -d '\r' < "$W/err.txt")
made16=$(diff <(echo "$before16") <(cd "$W" && find . | LC_ALL=C sort) | grep '^[<>]' | tr '\n' ' ')
[ $RC = 2 ] && [ -z "$OUT" ] && [ "$ERR" = "no work root: KIT_WORK is not set and no primary checkout was found" ] && [ -z "$made16" ]   && ok "D16 work_root with no checkout above common.sh: exit 2, exactly that sentence, and no entry made anywhere in the scratch folder" || ko D16 "$(show) made: $made16"

# D19: a KIT_WORK that cannot be made — its parent a file — is one sentence on stderr, exit 2, nothing on stdout (no mkdir diagnostics)
echo file > "$W/a-file"; given="$(native "$W")/a-file/root"
OUT=$(env -u PIPELINE_WORK KIT_WORK="$given" bash -c 'source "$1/common.sh"; work_root' _ "$K" 2>"$W/err.txt"); RC=$?; ERR=$(tr -d '\r' < "$W/err.txt")
[ $RC = 2 ] && [ -z "$OUT" ] && [ "$ERR" = "no work root: KIT_WORK=$given could not be made" ] && ok "D19 a KIT_WORK that cannot be made: exit 2, nothing on stdout, exactly one sentence on stderr" || ko D19 "$(show)"
mv "$W/work" "$W/work.kept"; echo file > "$W/work"; on CRs/the change request
OUT=$(env -u PIPELINE_WORK -u KIT_WORK bash -c 'source "$1/common.sh"; work_root' _ "$K" 2>"$W/err.txt"); RC=$?; ERR=$(tr -d '\r' < "$W/err.txt")
[ $RC = 2 ] && [ -z "$OUT" ] && [ "$(grep -c . <<<"$ERR")" = 1 ] && grep -qF "/../work could not be made" <<<"$ERR" && ok "D19b a default root that cannot be made (a file named work beside the checkout): exit 2, exactly one sentence" || ko D19b "$(show)"
rm -f "$W/work"; mv "$W/work.kept" "$W/work"

hits=$(grep -nE '(^|[^A-Za-z])[A-Za-z]:[\\/]|/Users/|AppData|[0-9a-f]{8}-[0-9a-f]{4}-' "$P/common.sh" "$P/lane_state.py" "$P/retention.py" "$P/argue.sh" 2>&1 | cut -c1-120)
[ -z "$hits" ] && ok "D12 common.sh and the three new scripts hold no drive letter, user folder or session id" || ko D12 "$(tr '\n' '|' <<<"$hits")"
exit $failed

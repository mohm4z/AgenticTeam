#!/bin/bash
# The kit's three-way loop (merge_trees of common.sh) on binary files — Lane 226, 2026-10-15: its merge-in-gate stopped on a font
# (`git merge-file` cannot merge one) and left the gate half merged. bash binary-merge.check.sh <tree>. A scratch repository
# holds a base commit; the lane's tree adds a font and changes two binary files, the destination changes one of them itself.
# One line per case, PASS or FAIL; exit 1 when any fails.
# W is spelled by bash (pwd), as kit-flow and main-sync spell theirs: B9 puts W/stubs on PATH, and a PIPELINE_WORK spelled «F:/…»
# would split there at its colon, so the stand-in cp was never found and B9 failed whenever PIPELINE_WORK named a drive.
R="$(cd "$1" && pwd)"; mkdir -p "${PIPELINE_WORK:?PIPELINE_WORK is not set}/checks-work" && W="$(cd "$PIPELINE_WORK/checks-work" && pwd)/binary-merge"; rm -rf "$W"; mkdir -p "$W/S"
P="$R/tools/pipeline"; failed=0
ok() { echo "PASS $1"; }; ko() { echo "FAIL $1 — $2"; failed=1; }
export GIT_AUTHOR_NAME=kit-check GIT_AUTHOR_EMAIL=kit-check GIT_COMMITTER_NAME=kit-check GIT_COMMITTER_EMAIL=kit-check
bin() { printf '%b' "$2" > "$1"; }

D="$W/dest"; L="$W/lane"
git init -q "$D" && git -C "$D" config core.autocrlf false || { echo "FAIL setup — git init"; exit 1; }
bin "$D/kept.bin" '\x00\x01\x02base'; bin "$D/both.bin" '\x00\x01\x02base'; bin "$D/same.bin" '\x00\x01\x02base'
printf 'one\ntwo\nthree\n' > "$D/text.txt"
git -C "$D" add -A && git -C "$D" commit -qm base || { echo "FAIL setup — base commit"; exit 1; }
BASE=$(git -C "$D" rev-parse HEAD^{tree})
git clone -q "$D" "$L" && git -C "$L" config core.autocrlf false
# the lane: a new font, kept.bin and both.bin and same.bin changed, a line added to the text file
bin "$L/font.ttf" '\x00\x01\x00\x00font\xff\xfe'; bin "$L/kept.bin" '\x00\x01\x02lane'; bin "$L/both.bin" '\x00\x01\x02lane'
bin "$L/same.bin" '\x00\x01\x02same'; printf 'one\ntwo\nthree\nfour\n' > "$L/text.txt"
git -C "$L" add -A && git -C "$L" commit -qm lane
THEIRS=$(git -C "$L" rev-parse HEAD^{tree})
# the destination: both.bin changed its own way, same.bin already as the lane has it, a line added on top of the text file
bin "$D/both.bin" '\x00\x01\x02gate'; bin "$D/same.bin" '\x00\x01\x02same'; printf 'zero\none\ntwo\nthree\n' > "$D/text.txt"
git -C "$D" add -A && git -C "$D" commit -qm gate
OURS=$(git -C "$D" rev-parse HEAD^{tree})
git -C "$D" fetch -q "$L" HEAD 2>/dev/null

out=$(bash -c 'source "$1/common.sh"; merge_trees "$2" "$3" "$4" "$5" "$6" "$7" bm files; echo "rc=$? paths=$MERGE_PATHS conflicts=$MERGE_CONFLICTS"' _ "$P" "$D" "$L" "$BASE" "$OURS" "$THEIRS" "$W/S" 2>&1)
last=$(tail -n 1 <<<"$out")

[[ "$last" == rc=0* ]] && ! grep -q "merge aborted" <<<"$out" && ok "B1 a lane with binary files merges to its end: no «merge aborted», the loop returns 0" || ko B1 "$(tr '\n' '|' <<<"$out" | cut -c1-400)"
cmp -s "$D/font.ttf" "$L/font.ttf" && ok "B2 a binary file the lane added is the lane's bytes in the destination" || ko B2 "font.ttf differs or is missing"
cmp -s "$D/kept.bin" "$L/kept.bin" && ok "B3 a binary file only the lane changed is taken whole, byte for byte" || ko B3 "kept.bin is $(od -An -c "$D/kept.bin" | tr -s ' ')"
[ "$(printf '%b' '\x00\x01\x02gate' | cmp -s - "$D/both.bin" && echo kept)" = kept ] && grep -q "CONFLICT(binary): both.bin" <<<"$out" && [ "$last" = "rc=0 paths=5 conflicts=1" ] \
  && ok "B4 a binary file both sides changed is one conflict, named, and the destination's own bytes are left as they were" || ko B4 "$last — $(grep CONFLICT <<<"$out" | tr '\n' '|')"
cmp -s "$D/same.bin" "$L/same.bin" && ! grep -q "same.bin" <<<"$out" && ok "B5 a binary file the destination already holds as the lane has it is left alone, no conflict" || ko B5 "$(grep same.bin <<<"$out")"
[ "$(cat "$D/text.txt" | tr '\n' ' ')" = "zero one two three four " ] && ok "B6 a text file beside them still gets the three-way merge of both sides' lines" || ko B6 "text.txt: $(tr '\n' ' ' < "$D/text.txt")"

# Gate 89's merge-to-my-local-branch, 2026-11-05: Git for Windows' own attributes say *.docx diff=astextplain, so the cut's patch held the guide's
# plain text; the gate's copy was no document, and the merge-to-my-local-branch wrote it over the real one. The same attribute and a driver of its own here.
C="$W/cut"; G="$W/lanes"; mkdir -p "$G"
git init -q "$C" && git -C "$C" config core.autocrlf false && git -C "$C" config diff.astextplain.textconv "sed s/^/text:/" || { echo "FAIL setup — the cut's repository"; exit 1; }
printf 'one\n' > "$C/kept.txt"; git -C "$C" add -A && git -C "$C" commit -qm base || { echo "FAIL setup — the cut's base commit"; exit 1; }
printf '*.docx diff=astextplain\n' > "$C/.git/info/attributes"
bin "$C/guide.docx" 'PK\x03\x04\x00\x01document\n\xff\xfe'
out=$(bash -c 'source "$1/common.sh"; cut_worktree "$2" "$3" CUT "$2/new" "$4" cut binary-merge-check; echo "rc=$?"' _ "$P" "$G" "$C" "$W/S" 2>&1)
[[ "$(tail -n 1 <<<"$out")" == rc=0 ]] && cmp -s "$C/guide.docx" "$G/new/guide.docx" && ok "B7 an uncommitted document with a text-conversion attribute reaches the cut byte for byte" || ko B7 "$(tr '\n' '|' <<<"$out" | cut -c1-300) — $(od -An -c "$G/new/guide.docx" 2>&1 | tr -s ' ' | cut -c1-120)"

# a work item (Lane 863): Gate 89's loss, end to end. An untracked binary (NUL and CRLF bytes) named like Git for Windows' *.docx
# attribute, in a scratch primary whose textconv driver prints a fixed sentinel: the gate cut by make_gate.sh holds its bytes, and the
# merge back by merge_to_my_local_branch.sh neither names nor rewrites it, while the tracked text file takes the lane's change.
sha() { sha256sum "$1" 2>/dev/null | cut -d' ' -f1; }
gate_world() {   # gate_world <folder> [no-textconv]: a scratch primary, lanes and work folders, the kit's scripts copied in
  local F="$1" M="$1/main"
  mkdir -p "$M/tools/pipeline" "$M/frontend/project-web/node_modules/vitest" "$F/lanes" "$F/work" || return 1
  cp "$P/"*.sh "$M/tools/pipeline/" || return 1
  [ "$2" != no-textconv ] || sed -i 's/ --no-textconv HEAD "\$CUT_TREE"/ HEAD "$CUT_TREE"/' "$M/tools/pipeline/common.sh"
  printf 'node_modules/\n' > "$M/.gitignore"; printf 'export default {}\n' > "$M/frontend/project-web/vite.config.ts"
  printf 'module.exports = {}\n' > "$M/frontend/project-web/node_modules/vitest/index.js"; printf 'one\ntwo\nthree\n' > "$M/text.txt"
  git init -q "$M" && git -C "$M" config core.autocrlf false && git -C "$M" config diff.astextplain.textconv "sed s/^/sentinel:/" \
    && git -C "$M" add -A && git -C "$M" commit -qm base && git -C "$M" branch -m CRs/the change request || return 1
  printf '*.docx diff=astextplain\n' > "$M/.git/info/attributes"
  bin "$M/guide.docx" 'PK\x03\x04\x00\x01\r\ndocument\r\n\x00\xff\xfe'
}
# a work item: every script runs from the scratch primary checkout, never the caller's — a caller on a sprint or task branch is its
# own home checkout (home_checkout), and the scripts would name its folders, not the scratch ones
gate_run() { (cd "$1/main" && env KIT_LANES="$1/lanes" PIPELINE_WORK="$1/work" bash "$1/main/tools/pipeline/$2" "${@:3}") 2>&1 | tr -d '\r'; }
F8="$W/b8"; rm -rf "$F8"; gate_world "$F8" || { echo "FAIL setup — the B8 world"; exit 1; }
want=$(sha "$F8/main/guide.docx")
out=$(gate_run "$F8" make_gate.sh 7); copy="$F8/lanes/GATE7/guide.docx"
printf 'one\ntwo\nthree\nfour\n' > "$F8/lanes/GATE7/text.txt"
merged=$(gate_run "$F8" merge_to_my_local_branch.sh GATE7)
[ "$(sha "$copy")" = "$want" ] && [ "$(sha "$F8/main/guide.docx")" = "$want" ] && ! grep -q guide.docx <<<"$merged" && grep -q four "$F8/main/text.txt" \
  && ok "B8 an untracked binary under a text-conversion attribute keeps its sha256 through a gate's cut and merge back, is not named by the merge, and the text file takes the lane's change" \
  || ko B8 "want $want, gate $(sha "$copy"), primary $(sha "$F8/main/guide.docx") — $(tr '\n' '|' <<<"$out$merged" | cut -c1-300)"
# the negative control: the same cut with only --no-textconv taken out of its copy of common.sh must fail the byte check
N8="$W/b8n"; rm -rf "$N8"; gate_world "$N8" no-textconv || { echo "FAIL setup — the B8 control world"; exit 1; }
out=$(gate_run "$N8" make_gate.sh 7); ncopy=$(sha "$N8/lanes/GATE7/guide.docx")
[ -n "$ncopy" ] && [ "$ncopy" != "$(sha "$N8/main/guide.docx")" ] && ok "B8 control: without --no-textconv the cut still makes the gate's copy, and it differs from the primary's bytes (the check can fail)" \
  || ko "B8 control" "the copy is $([ -n "$ncopy" ] && echo "equal to the original" || echo "missing — the cut did not make it"): $(tr '\n' '|' <<<"$out" | cut -c1-300)"

# a work item (Lane 863): every file a merge writes into a checkout is staged beside it and moved into place in one step. A stand-in
# cp (first on PATH) writes the first half of its source to its target and exits 1 (CP_MODE=half), or records its target and copies
# (CP_MODE=record): a failed write leaves the destination's old bytes, prints «write failed», returns 1 (merge_trees) or 128
# (merge_file), and leaves no staging file; a successful one leaves the lane's bytes and none either.
mkdir -p "$W/stubs"
REAL_CP="$(command -v cp)"; export REAL_CP
printf '%s\n' '#!/bin/bash' 'a=("$@"); [ "${a[0]}" = -p ] && a=("${a[@]:1}")' \
  'if [ "$CP_MODE" = half ]; then head -c $(( $(stat -c %s "${a[0]}") / 2 )) "${a[0]}" > "${a[1]}"; exit 1; fi' \
  'if [ "$CP_MODE" = record ]; then echo "${a[1]}" >> "$CP_LOG"; fi' 'exec "$REAL_CP" "$@"' > "$W/stubs/cp"; chmod +x "$W/stubs/cp"
leftovers() { find "$1" -name '*.project-merge*' -not -path '*/.git/*' | wc -l | tr -d ' '; }
B9="$W/b9"; rm -rf "$B9"; mkdir -p "$B9/S"; D9="$B9/dest"; L9="$B9/lane"
git init -q "$D9" && git -C "$D9" config core.autocrlf false && bin "$D9/k.bin" '\x00\x01base' && printf 'a\nb\n' > "$D9/t.txt" \
  && git -C "$D9" add -A && git -C "$D9" commit -qm base && git clone -q "$D9" "$L9" && git -C "$L9" config core.autocrlf false \
  && bin "$L9/k.bin" '\x00\x01lane' && printf 'a\nb\nc\n' > "$L9/t.txt" && git -C "$L9" add -A && git -C "$L9" commit -qm lane || { echo "FAIL setup — B9 repositories"; exit 1; }
BASE9=$(git -C "$D9" rev-parse 'HEAD^{tree}'); THEIRS9=$(git -C "$L9" rev-parse 'HEAD^{tree}')
b0=$(sha "$D9/k.bin"); t0=$(sha "$D9/t.txt")
bin "$D9/k.bin.project-merge-tmp" 'SENTINEL'; s0=$(sha "$D9/k.bin.project-merge-tmp")
out=$(CP_MODE=half PATH="$W/stubs:$PATH" bash -c 'source "$1/common.sh"; merge_trees "$2" "$3" "$4" "$4" "$5" "$6" b9 files; echo "rc=$?"' _ "$P" "$D9" "$L9" "$BASE9" "$THEIRS9" "$B9/S" 2>&1)
[ "$(sha "$D9/k.bin")" = "$b0" ] && grep -q "write failed: $D9/k.bin" <<<"$out" && [ "$(tail -n 1 <<<"$out")" = rc=1 ] && [ "$(sha "$D9/k.bin.project-merge-tmp")" = "$s0" ] && [ "$(leftovers "$D9")" = 1 ] \
  && ok "B9 merge_trees: a binary write that fails half-way keeps the destination's bytes, prints «write failed», returns 1, leaves no staging file and does not touch a sibling named like the old one" || ko B9 "$(tr '\n' '|' <<<"$out" | cut -c1-300) leftovers $(leftovers "$D9")"
printf 'a\nb\n' > "$B9/o.txt"; printf 'a\nb\n' > "$B9/b.txt"; printf 'a\nb\nc\n' > "$B9/t.txt"
out=$(CP_MODE=half PATH="$W/stubs:$PATH" bash -c 'source "$1/common.sh"; merge_file "$2/o.txt" "$2/b.txt" "$2/t.txt" "$3/t.txt" 0 "$2/out.txt"; echo "rc=$?"' _ "$P" "$B9" "$D9" 2>&1)
[ "$(sha "$D9/t.txt")" = "$t0" ] && grep -q "write failed: $D9/t.txt" <<<"$out" && [ "$(tail -n 1 <<<"$out")" = rc=128 ] && [ "$(leftovers "$D9")" = 1 ] \
  && ok "B9 merge_file: a text write that fails half-way keeps the destination's bytes, prints «write failed», returns 128, leaves no staging file" || ko "B9 merge_file" "$(tr '\n' '|' <<<"$out" | cut -c1-300)"
out=$(bash -c 'source "$1/common.sh"; merge_trees "$2" "$3" "$4" "$4" "$5" "$6" b9 files; echo "rc=$?"' _ "$P" "$D9" "$L9" "$BASE9" "$THEIRS9" "$B9/S" 2>&1)
[ "$(tail -n 1 <<<"$out")" = rc=0 ] && cmp -s "$D9/k.bin" "$L9/k.bin" && cmp -s "$D9/t.txt" "$L9/t.txt" && [ "$(sha "$D9/k.bin.project-merge-tmp")" = "$s0" ] && [ "$(leftovers "$D9")" = 1 ] \
  && ok "B9 a successful merge writes the lane's bytes, leaves no staging file, and the pre-existing «.project-merge-tmp» sibling keeps its sentinel" || ko "B9 success" "$(tr '\n' '|' <<<"$out" | cut -c1-300)"
git -C "$D9" config core.autocrlf true
printf 'x\ny\n' > "$B9/crlf-b.txt"; printf 'x\ny\n' > "$B9/crlf-o.txt"; printf 'x\ny\nz\n' > "$B9/crlf-t.txt"
out=$(bash -c 'source "$1/common.sh"; merge_file "$2/crlf-o.txt" "$2/crlf-b.txt" "$2/crlf-t.txt" "$3/crlf.txt" checkout "$2/out.txt" "$3" crlf.txt; echo "rc=$?"' _ "$P" "$B9" "$D9" 2>&1)
[ "$(tail -n 1 <<<"$out")" = rc=0 ] && [ "$(od -An -c "$D9/crlf.txt" | tr -d ' \n')" = 'x\r\ny\r\nz\r\n' ] && [ "$(leftovers "$D9")" = 1 ] \
  && ok "B9 merge_file with checkout: the destination holds the checkout's CRLF lines (core.autocrlf) through one move, no staging file left" || ko "B9 checkout" "$(tr '\n' '|' <<<"$out" | cut -c1-200) $(od -An -c "$D9/crlf.txt" | tr -d ' \n')"
# a work item: a git stand-in first on PATH logs every call and fails hash-object (GIT_MODE=hash, exit 42) or cat-file after a part of
# its payload (GIT_MODE=cat, exit 42); each failure of the checkout write keeps the destination byte for byte, prints exactly
# «write failed: <destination>», returns 128 and leaves no staging file
mkdir -p "$W/gitstub"; REAL_GIT="$(command -v git)"; export REAL_GIT
printf '%s\n' '#!/bin/bash' '[ -z "$GIT_LOG" ] || echo "$*" >> "$GIT_LOG"' \
  'case " $* " in *" hash-object "*) [ "$GIT_MODE" != hash ] || exit 42;; *" cat-file "*) [ "$GIT_MODE" != cat ] || { printf "x\r\n"; exit 42; };;' \
  '  *" merge-file "*) [ -z "$RO_OUT" ] || [ -e "$RO_MARK" ] || { chmod a-w "$RO_OUT"; : > "$RO_MARK"; };; esac' \
  'exec "$REAL_GIT" "$@"' > "$W/gitstub/git"; chmod +x "$W/gitstub/git"
printf 'old\n' > "$D9/t2.txt"; t2=$(sha "$D9/t2.txt")
for mode in hash cat; do
  : > "$B9/git.log"
  out=$(GIT_MODE=$mode GIT_LOG="$B9/git.log" PATH="$W/gitstub:$PATH" bash -c 'source "$1/common.sh"; merge_file "$2/crlf-o.txt" "$2/crlf-b.txt" "$2/crlf-t.txt" "$3/t2.txt" checkout "$2/out.txt" "$3" t2.txt; echo "rc=$?"' _ "$P" "$B9" "$D9" 2>&1)
  if [ $mode = hash ]; then reached=$(grep -q hash-object "$B9/git.log" && ! grep -q cat-file "$B9/git.log" && echo yes); else reached=$(grep -q cat-file "$B9/git.log" && echo yes); fi
  [ "$reached" = yes ] && [ "$out" = "write failed: $D9/t2.txt"$'\n'"rc=128" ] && [ "$(sha "$D9/t2.txt")" = "$t2" ] && [ "$(leftovers "$D9")" = 1 ] \
    && ok "B9 merge_file with checkout, $mode fails (exit 42): the failure is reached$([ $mode = hash ] && echo ' and cat-file never called'), exactly «write failed: <destination>», 128, the destination byte for byte, no staging file" \
    || ko "B9 checkout $mode" "reached ${reached:-no} — $(tr '\n' '|' <<<"$out" | cut -c1-200) — calls: $(tr '\n' '|' < "$B9/git.log" | cut -c1-200)"
done
# an <output> that is readable but cannot be opened for writing: no git runs at all, nothing is stored or published
printf 'stale' > "$B9/ro.out"; chmod a-w "$B9/ro.out"; ro0=$(sha "$B9/ro.out")
for ends in 0 checkout; do
  : > "$B9/git.log"
  out=$(GIT_LOG="$B9/git.log" PATH="$W/gitstub:$PATH" bash -c 'source "$1/common.sh"; merge_file "$2/crlf-o.txt" "$2/crlf-b.txt" "$2/crlf-t.txt" "$3/t2.txt" "$4" "$2/ro.out" "$3" t2.txt; echo "rc=$?"' _ "$P" "$B9" "$D9" $ends 2>&1)
  ( : >> "$B9/ro.out" ) 2>/dev/null && out="a read-only file takes a write here, so the case proves nothing"
  [ "$out" = "write failed: $D9/t2.txt"$'\n'"rc=128" ] && [ ! -s "$B9/git.log" ] && [ "$(sha "$B9/ro.out")" = "$ro0" ] && [ "$(sha "$D9/t2.txt")" = "$t2" ] && [ "$(leftovers "$D9")" = 1 ] \
    && ok "B9 merge_file $ends with an <output> that cannot be opened for writing: no git merge-file, hash-object or cat-file runs, exactly «write failed: <destination>», 128, both files byte for byte, no staging file" \
    || ko "B9 unwritable output $ends" "$(tr '\n' '|' <<<"$out" | cut -c1-200) — calls: $(tr '\n' '|' < "$B9/git.log" | cut -c1-200)"
done
# an <output> made read-only right after merge_file's first open of it, by the first command that runs once it is open (a «:» of a
# separate truncation, or git merge-file itself): a second open that fails is never read as a conflict count — git merge-file runs,
# and its own 0 is returned with the merged file written
printf 'old\n' > "$D9/t3.txt"; rm -f "$B9/ro2.out" "$B9/ro2.mark"; : > "$B9/git.log"
out=$(RO_OUT="$B9/ro2.out" RO_MARK="$B9/ro2.mark" GIT_LOG="$B9/git.log" PATH="$W/gitstub:$PATH" bash -c 'source "$1/common.sh"; :() { [ -e "$RO_MARK" ] || { chmod a-w "$RO_OUT"; touch "$RO_MARK"; }; }; merge_file "$2/crlf-o.txt" "$2/crlf-b.txt" "$2/crlf-t.txt" "$3/t3.txt" checkout "$RO_OUT" "$3" t3.txt; echo "rc=$?"' _ "$P" "$B9" "$D9" 2>&1)
chmod u+w "$B9/ro2.out" 2>/dev/null
[ -e "$B9/ro2.mark" ] && grep -q '^merge-file ' "$B9/git.log" && [ "$out" = rc=0 ] && [ "$(od -An -c "$D9/t3.txt" | tr -d ' \n')" = 'x\r\ny\r\nz\r\n' ] && [ "$(leftovers "$D9")" = 1 ] \
  && ok "B9 merge_file with an <output> made read-only right after its first open: the injection is reached, git merge-file runs and its 0 is returned, the destination holds the merged checkout bytes, no staging file" \
  || ko "B9 output read-only after its open" "mark $([ -e "$B9/ro2.mark" ] && echo reached || echo 'not reached') — $(tr '\n' '|' <<<"$out" | cut -c1-200) — calls: $(tr '\n' '|' < "$B9/git.log" | cut -c1-200) — t3.txt $(od -An -c "$D9/t3.txt" | tr -d ' \n')"
# a git that cannot be launched (no git on PATH): the shell answers 127 itself, which is never read as 127 conflicts — exactly
# «merge-file failed (127): <destination>» and 128, nothing published, the destination byte for byte, for 0 and checkout alike
NOGIT_PATH=""; IFS=: read -ra path_dirs <<<"$PATH"
for d in "${path_dirs[@]}"; do [ -e "$d/git" ] || [ -e "$d/git.exe" ] || NOGIT_PATH="$NOGIT_PATH${NOGIT_PATH:+:}$d"; done
printf 'old\n' > "$D9/t4.txt"; t4=$(sha "$D9/t4.txt")
for ends in 0 checkout; do
  out=$(PATH="$NOGIT_PATH" "$BASH" -c 'source "$1/common.sh"; merge_file "$2/crlf-o.txt" "$2/crlf-b.txt" "$2/crlf-t.txt" "$3/t4.txt" "$4" "$2/out.txt" "$3" t4.txt; echo "rc=$?"' _ "$P" "$B9" "$D9" $ends 2>&1)
  PATH="$NOGIT_PATH" type -P git >/dev/null && out="git is still on PATH, so the case proves nothing"
  [ "$(tail -n 2 <<<"$out")" = "merge-file failed (127): $D9/t4.txt"$'\n'"rc=128" ] && ! grep -q '^write failed' <<<"$out" && [ "$(sha "$D9/t4.txt")" = "$t4" ] && [ "$(leftovers "$D9")" = 1 ] \
    && ok "B9 merge_file $ends with no git to launch: the shell's 127 is no conflict count — exactly «merge-file failed (127): <destination>», 128, the destination byte for byte, no staging file" \
    || ko "B9 git not launched $ends" "$(tr '\n' '|' <<<"$out" | cut -c1-300) — t4.txt $(od -An -c "$D9/t4.txt" | tr -d ' \n')"
done
# the same with a command_not_found_handle, which answers in the shell's place with any code and any output — a 1 (one «conflict»
# over an empty file) and a 127 with a marker line on stdout: merge_file asks for git's own file first and never lets the handler
# answer for git; the handler's one line in its log is the probe run after merge_file, which proves the handler was in force
for handler in 'return 1' 'echo "<<<<<<< ours"; return 127'; do
  for ends in 0 checkout; do
    : > "$B9/handler.log"
    out=$(PATH="$NOGIT_PATH" HANDLER="$handler" HANDLER_LOG="$B9/handler.log" "$BASH" -c 'eval "command_not_found_handle() { echo \"\$1\" >> \"\$HANDLER_LOG\"; $HANDLER; }"; source "$1/common.sh"; merge_file "$2/crlf-o.txt" "$2/crlf-b.txt" "$2/crlf-t.txt" "$3/t4.txt" "$4" "$2/out.txt" "$3" t4.txt; rc=$?; git probe >/dev/null; echo "rc=$rc"' _ "$P" "$B9" "$D9" $ends 2>&1)
    [ "$(tail -n 2 <<<"$out")" = "merge-file failed (127): $D9/t4.txt"$'\n'"rc=128" ] && ! grep -q '^write failed' <<<"$out" && [ "$(sha "$D9/t4.txt")" = "$t4" ] && [ "$(leftovers "$D9")" = 1 ] \
      && [ "$(tr '\n' '|' < "$B9/handler.log")" = "git|" ] \
      && ok "B9 merge_file $ends with no git and a not-found handler that answers «$handler»: the handler never answers for git — exactly «merge-file failed (127): <destination>», 128, the destination byte for byte, no staging file" \
      || ko "B9 not-found handler $ends «$handler»" "$(tr '\n' '|' <<<"$out" | cut -c1-300) — handler asked: $(tr '\n' '|' < "$B9/handler.log") — t4.txt $(od -An -c "$D9/t4.txt" | tr -d ' \n')"
    printf 'old\n' > "$D9/t4.txt"
  done
done
# no git on PATH and an <output> that cannot be opened (a folder): the output is opened before git is looked for, so it is exactly
# «write failed: <destination>» and 128, never «merge-file failed (127)», the destination byte for byte, no staging file
mkdir -p "$B9/out-folder"
for ends in 0 checkout; do
  out=$(PATH="$NOGIT_PATH" "$BASH" -c 'source "$1/common.sh"; merge_file "$2/crlf-o.txt" "$2/crlf-b.txt" "$2/crlf-t.txt" "$3/t4.txt" "$4" "$2/out-folder" "$3" t4.txt; echo "rc=$?"' _ "$P" "$B9" "$D9" $ends 2>&1)
  [ "$(tail -n 2 <<<"$out")" = "write failed: $D9/t4.txt"$'\n'"rc=128" ] && ! grep -q '^merge-file failed' <<<"$out" && [ "$(sha "$D9/t4.txt")" = "$t4" ] && [ "$(leftovers "$D9")" = 1 ] \
    && ok "B9 merge_file $ends with no git and an <output> that is a folder: exactly «write failed: <destination>», 128, the destination byte for byte, no staging file" \
    || ko "B9 no git, unopenable output $ends" "$(tr '\n' '|' <<<"$out" | cut -c1-300) — t4.txt $(od -An -c "$D9/t4.txt" | tr -d ' \n')"
done
# a «git» that is not git's file, with git on PATH: a shell function that answers 1 for merge-file and writes nothing (passing every
# other call to git), and an alias to a missing command whose not-found handler answers 1. git's own file runs: its clean 0 is
# returned and the merged bytes written, never one «conflict» over an empty file; the shadow's one line in its log is the probe run
# after merge_file, which proves it was in force
for shadow in function alias; do
  for ends in 0 checkout; do
    [ $shadow = alias ] && [ $ends = checkout ] && continue  # an alias spells every «git» of common.sh, the checkout write's too
    printf 'old\n' > "$D9/t6.txt"; : > "$B9/shadow.log"
    out=$(SHADOW="$shadow" SHADOW_LOG="$B9/shadow.log" bash -c 'if [ "$SHADOW" = alias ]; then shopt -s expand_aliases; alias git=project_no_such_git; command_not_found_handle() { echo "$1" >> "$SHADOW_LOG"; return 1; }; fi
      source "$1/common.sh"
      [ "$SHADOW" = alias ] || git() { if [ "$1" = merge-file ]; then echo merge-file >> "$SHADOW_LOG"; return 1; fi; command git "$@"; }
      merge_file "$2/crlf-o.txt" "$2/crlf-b.txt" "$2/crlf-t.txt" "$3/t6.txt" "$4" "$2/out.txt" "$3" t6.txt; rc=$?
      eval "git merge-file probe" >/dev/null 2>&1; echo "rc=$rc"' _ "$P" "$B9" "$D9" $ends 2>&1)
    if [ $ends = 0 ]; then written=$(cmp -s "$D9/t6.txt" "$B9/crlf-t.txt" && echo yes); else written=$([ "$(od -An -c "$D9/t6.txt" | tr -d ' \n')" = 'x\r\ny\r\nz\r\n' ] && echo yes); fi
    [ $shadow = function ] && probe=merge-file || probe=project_no_such_git
    [ "$out" = rc=0 ] && [ "$written" = yes ] && [ "$(tr '\n' '|' < "$B9/shadow.log")" = "$probe|" ] && [ "$(leftovers "$D9")" = 1 ] \
      && ok "B9 merge_file $ends with git shadowed by a $shadow that answers 1: git's own file runs — rc=0, the merged bytes written, the shadow asked only by the probe" \
      || ko "B9 git shadowed by a $shadow $ends" "$(tr '\n' '|' <<<"$out" | cut -c1-300) — shadow asked: $(tr '\n' '|' < "$B9/shadow.log") — t6.txt $(od -An -c "$D9/t6.txt" | tr -d ' \n')"
  done
done
# merge_file with its six documented arguments (no <repository>, no <path>) in a script running «set -u», as main_sync.sh calls it
printf 'old\n' > "$D9/t5.txt"
out=$(bash -c 'set -u; source "$1/common.sh"; merge_file "$2/crlf-o.txt" "$2/crlf-b.txt" "$2/crlf-t.txt" "$3/t5.txt" 0 "$2/out.txt"; echo "rc=$?"' _ "$P" "$B9" "$D9" 2>&1)
[ "$out" = rc=0 ] && cmp -s "$D9/t5.txt" "$B9/crlf-t.txt" && [ "$(leftovers "$D9")" = 1 ] \
  && ok "B9 merge_file with six arguments under set -u: no unbound <repository> or <path>, rc=0, the merged bytes as they are" \
  || ko "B9 six arguments under set -u" "$(tr '\n' '|' <<<"$out" | cut -c1-300) — t5.txt $(od -An -c "$D9/t5.txt" | tr -d ' \n')"
chmod u+w "$B9/ro.out"; git -C "$D9" config core.autocrlf false
# two calls on one destination write to two different staging paths (exclusive allocation); a 255-character name is replaced
: > "$B9/cp.log"; printf 'new1' > "$B9/n1"; printf 'new2' > "$B9/n2"
CP_MODE=record CP_LOG="$B9/cp.log" PATH="$W/stubs:$PATH" bash -c 'source "$1/common.sh"; put_file "$2/n1" "$3/k.bin"; put_file "$2/n2" "$3/k.bin"' _ "$P" "$B9" "$D9"
[ "$(sort -u "$B9/cp.log" | wc -l | tr -d ' ')" = 2 ] && [ "$(cat "$D9/k.bin")" = new2 ] && [ "$(leftovers "$D9")" = 1 ] \
  && ok "B9 two writes to one destination use two different staging files, each moved away" || ko "B9 staging names" "$(cat "$B9/cp.log" | tr '\n' '|')"
long="$(printf 'n%.0s' $(seq 1 255))"; printf 'old' > "$B9/$long"; printf 'new' > "$B9/src-long"
bash -c 'source "$1/common.sh"; put_file "$2/src-long" "$2/$3"' _ "$P" "$B9" "$long" 2>&1
[ "$(cat "$B9/$long")" = new ] && [ "$(leftovers "$B9")" = 1 ] \
  && ok "B9 a destination with a 255-character name is replaced through put_file and no staging file is left" || ko "B9 long name" "$(cat "$B9/$long" 2>&1 | head -c 40) $(leftovers "$B9")"
# a folder at the destination is never taken as a container
mkdir -p "$B9/dir"; printf 'keep' > "$B9/dir/sentinel"; ls="$(ls -A "$B9/dir")"; h0=$(sha "$B9/dir/sentinel")
bash -c 'source "$1/common.sh"; put_file "$2/n1" "$2/dir"; echo "rc=$?"' _ "$P" "$B9" > "$B9/dir.out" 2>&1
[ "$(tail -n 1 "$B9/dir.out")" = rc=1 ] && [ "$(ls -A "$B9/dir")" = "$ls" ] && [ "$(sha "$B9/dir/sentinel")" = "$h0" ] && [ "$(leftovers "$B9")" = 1 ] \
  && ok "B9-directory-destination put_file onto an existing folder returns 1, the folder's listing and its file are unchanged, no staging file beside or inside it" || ko "B9-directory-destination" "$(tr '\n' '|' < "$B9/dir.out") $(ls -A "$B9/dir" | tr '\n' ' ')"
# an empty merge: nothing differs, nothing is written, nothing is left
out=$(bash -c 'source "$1/common.sh"; merge_trees "$2" "$3" "$4" "$4" "$4" "$5" b9e files; echo "rc=$? paths=$MERGE_PATHS"' _ "$P" "$D9" "$L9" "$BASE9" "$B9/S" 2>&1)
[ "$(tail -n 1 <<<"$out")" = "rc=0 paths=0" ] && [ "$(leftovers "$D9")" = 1 ] && ok "B8-empty a merge of identical trees writes nothing and leaves no staging file" || ko "B8-empty" "$out"

# a work item (Lane 2557): a port writes each text file as the destination's checkout would — git's own conversion of the raw merged
# blob for that path (core.autocrlf, the path's attributes), never a line end guessed from a blob or a working file.
# want <repository> <path> <content file> <out file>: the checkout's bytes of that content for that path
want() { local id; id=$(git -C "$1" hash-object -w --no-filters --stdin < "$3") && git -C "$1" cat-file --filters --path="$2" "$id" > "$4"; }
# Line ends are counted on the bytes, never with grep: Git for Windows' grep drops a CR that ends a line before it matches, so
# «grep $'\r'» never sees that CR and «grep -c $'\r$'» counts every line, LF or CRLF.
# cr_count <file>: the number of CR bytes in the file
cr_count() { tr -cd '\r' < "$1" | wc -c | tr -d ' '; }
# crlf_all <file>: at least one LF, and a CR right before every LF
crlf_all() { od -An -v -tx1 "$1" | awk '{ for (i = 1; i <= NF; i++) { if ($i == "0a") { lf++; if (p != "0d") bare++ } p = $i } } END { exit !(lf > 0 && bare == 0) }'; }
same_bytes() { cmp -s <(printf '%b' "$1") "$2"; }
mkdir -p "$W/mvstub" "$W/rmstub"; REAL_MV="$(command -v mv)"; REAL_RM="$(command -v rm)"; export REAL_MV REAL_RM
# mv stand-in: MV_TRIED records every destination tried, MV_DONE every one moved, MV_FAIL refuses the destination of that name
printf '%s\n' '#!/bin/bash' 'd="${!#}"' '[ -z "$MV_TRIED" ] || echo "$d" >> "$MV_TRIED"' \
  'if [ -n "$MV_FAIL" ] && [ "${d##*/}" = "$MV_FAIL" ]; then exit 1; fi' \
  '"$REAL_MV" "$@" && { [ -z "$MV_DONE" ] || echo "$d" >> "$MV_DONE"; }' > "$W/mvstub/mv"; chmod +x "$W/mvstub/mv"
# rm stand-in: a file named .gitattributes is never removed (RM_LOG records the attempt); anything else is the real rm's
printf '%s\n' '#!/bin/bash' 'd="${!#}"' 'if [ "${d##*/}" = .gitattributes ]; then echo "$d" >> "$RM_LOG"; exit 1; fi' 'exec "$REAL_RM" "$@"' > "$W/rmstub/rm"; chmod +x "$W/rmstub/rm"

# B10: under core.autocrlf=true with «*.sh text eol=lf» and «bin/*.dat -text»: a CRLF file the gate holds LF, a file with an inner CR
# under eol=lf, a -text file of mixed line ends and no final one (the base's
# CRLF and LF; the lane's LF and a lone CR — Git for Windows' grep sees no CR at all in a file that holds a CRLF, so only a CR in a
# file without one made the old guess from the lane's blob rewrite it, here and on any grep), a real three-way merge, a conflict, a new and an empty file;
# then merge3.sh on a patch of the CRLF file in a second destination whose working file is LF
B10="$W/b10"; D10="$B10/dest"; L10="$B10/lane"; M10="$B10/m3"; mkdir -p "$B10/S" "$B10/want"
git init -q "$D10" && git -C "$D10" config core.autocrlf true && mkdir -p "$D10/bin" || { echo "FAIL setup — B10 git init"; exit 1; }
printf '*.sh text eol=lf\nbin/*.dat -text\n' > "$D10/.gitattributes"
printf 'a\r\nb\r\nc\r\n' > "$D10/crlf.cs"; printf 'old\n' > "$D10/run.sh"; printf 'a\r\nb\nc' > "$D10/bin/mixed.dat"
printf 'l%s\n' 1 2 3 4 5 6 7 8 9 > "$D10/merge.cs"; printf 'one\ntwo\nthree\n' > "$D10/clash.cs"
git -C "$D10" add -A 2>/dev/null && git -C "$D10" commit -qm base || { echo "FAIL setup — B10 base commit"; exit 1; }
BASE10=$(git -C "$D10" rev-parse 'HEAD^{tree}')
git clone -q -c core.autocrlf=true "$D10" "$L10" && git clone -q -c core.autocrlf=true "$D10" "$M10" || { echo "FAIL setup — B10 clones"; exit 1; }
printf 'a\r\nb (lane)\r\nc\r\n' > "$L10/crlf.cs"; printf 'new\rvalue\n' > "$L10/run.sh"; printf 'a\nB\rc' > "$L10/bin/mixed.dat"
printf 'l1\nl2\nl3\nl4\nl5\nl6\nl7\nlane8\nl9\n' > "$L10/merge.cs"; printf 'one\nTWO (lane)\nthree\n' > "$L10/clash.cs"; printf 'new\n' > "$L10/new.txt"; : > "$L10/empty.txt"
git -C "$L10" add -A 2>/dev/null && git -C "$L10" commit -qm lane || { echo "FAIL setup — B10 lane commit"; exit 1; }
THEIRS10=$(git -C "$L10" rev-parse 'HEAD^{tree}')
git -C "$L10" cat-file blob "$THEIRS10:run.sh" | cmp -s - <(printf 'new\rvalue\n') || { echo "FAIL setup — B10 the lane's run.sh blob is not «new» CR «value» LF"; exit 1; }
printf 'l1\ngate2\nl3\nl4\nl5\nl6\nl7\nl8\nl9\n' > "$D10/merge.cs"; printf 'one\nTWO (gate)\nthree\n' > "$D10/clash.cs"
git -C "$D10" add -A 2>/dev/null && git -C "$D10" commit -qm gate || { echo "FAIL setup — B10 gate commit"; exit 1; }
OURS10=$(git -C "$D10" rev-parse 'HEAD^{tree}'); git -C "$D10" fetch -q "$L10" HEAD 2>/dev/null
printf 'a\nb\nc\n' > "$D10/crlf.cs"   # an earlier port left the gate's working file LF
out=$(bash -c 'source "$1/common.sh"; merge_trees "$2" "$3" "$4" "$5" "$6" "$7" b10 files; echo "rc=$? conflicts=$MERGE_CONFLICTS"' _ "$P" "$D10" "$L10" "$BASE10" "$OURS10" "$THEIRS10" "$B10/S" 2>&1)
printf 'a\nb (lane)\nc\n' > "$B10/want/crlf.cs.in"; printf 'new\rvalue\n' > "$B10/want/run.sh.in"; git -C "$L10" cat-file blob "$THEIRS10:bin/mixed.dat" > "$B10/want/mixed.dat.in"
printf 'l1\ngate2\nl3\nl4\nl5\nl6\nl7\nlane8\nl9\n' > "$B10/want/merge.cs.in"; printf 'new\n' > "$B10/want/new.txt.in"; : > "$B10/want/empty.txt.in"
printf 'one\n<<<<<<< ours\nTWO (gate)\n=======\nTWO (lane)\n>>>>>>> theirs\nthree\n' > "$B10/want/clash.cs.in"   # git merge-file's markers, labelled ours and theirs
bad10=""
for f in crlf.cs run.sh bin/mixed.dat merge.cs clash.cs new.txt empty.txt; do
  b="${f##*/}"; want "$D10" "$f" "$B10/want/$b.in" "$B10/want/$b" && cmp -s "$B10/want/$b" "$D10/$f" || bad10="$bad10 $f"
done
for f in crlf.cs merge.cs clash.cs new.txt; do crlf_all "$D10/$f" || case " $bad10 " in *" $f "*) ;; *) bad10="$bad10 $f";; esac; done
same_bytes 'new\rvalue\n' "$D10/run.sh" || case " $bad10 " in *" run.sh "*) ;; *) bad10="$bad10 run.sh";; esac
cmp -s "$B10/want/mixed.dat.in" "$D10/bin/mixed.dat" || case " $bad10 " in *" bin/mixed.dat "*) ;; *) bad10="$bad10 bin/mixed.dat";; esac
same_bytes 'l1\r\ngate2\r\nl3\r\nl4\r\nl5\r\nl6\r\nl7\r\nlane8\r\nl9\r\n' "$D10/merge.cs" || case " $bad10 " in *" merge.cs "*) ;; *) bad10="$bad10 merge.cs";; esac
{ [ -f "$D10/empty.txt" ] && [ ! -s "$D10/empty.txt" ]; } || case " $bad10 " in *" empty.txt "*) ;; *) bad10="$bad10 empty.txt";; esac
grep -q '^<<<<<<< ours' "$D10/clash.cs" && grep -qx '  CONFLICT(1): clash.cs' <<<"$out" || case " $bad10 " in *" clash.cs "*) ;; *) bad10="$bad10 clash.cs";; esac
[ "$(leftovers "$D10")" = 0 ] || bad10="$bad10 staging-file"
# merge3.sh: the second destination's working crlf.cs is LF right before it runs
git -C "$L10" diff "$BASE10" "$THEIRS10" -- crlf.cs > "$B10/S/p.patch"; OURSM10=$(git -C "$M10" write-tree)
printf 'a\nb\nc\n' > "$M10/crlf.cs"
[ "$(cr_count "$M10/crlf.cs")" = 0 ] || { echo "FAIL setup — B10 the merge3.sh destination's crlf.cs is not LF"; exit 1; }
out3=$(bash "$P/merge3.sh" "$M10" "$OURSM10" "$B10/S/p.patch" crlf.cs 2>&1)
want "$M10" crlf.cs "$B10/want/crlf.cs.in" "$B10/want/m3-crlf.cs" && cmp -s "$B10/want/m3-crlf.cs" "$M10/crlf.cs" && crlf_all "$M10/crlf.cs" && [ "$(leftovers "$M10")" = 0 ] || bad10="$bad10 merge3:crlf.cs"
[ -z "$bad10" ] \
  && ok "B10 every file the three-way path writes is git's checkout of its merged blob: crlf.cs, merge.cs (both sides) and new.txt CRLF, run.sh «new» CR «value» LF under eol=lf, bin/mixed.dat (-text) the lane's bytes, empty.txt 0 bytes, clash.cs its CRLF markers and counted CONFLICT(1); merge3.sh's crlf.cs CRLF; no staging file" \
  || ko B10 "mismatching:$bad10 — $(tr '\n' '|' <<<"$out$out3" | cut -c1-300)"

# B11: a changed .gitattributes takes effect before any other path is written (a parent's before a nested one's, whatever the order
# given), a deleted one is removed first and its removal checked, and line ends already in the raw merged blob stay as they are
B11="$W/b11"; mkdir -p "$B11/S"
A11="$B11/dest"; L11="$B11/lane"; M11="$B11/m3"
git init -q "$A11" && git -C "$A11" config core.autocrlf true && mkdir -p "$A11/sub" || { echo "FAIL setup — B11 git init"; exit 1; }
printf 'sample.txt text eol=crlf\n' > "$A11/.gitattributes"; printf '*.txt text eol=crlf\n' > "$A11/sub/.gitattributes"; printf 'one\n' > "$A11/sample.txt"
git -C "$A11" add -A 2>/dev/null && git -C "$A11" commit -qm base || { echo "FAIL setup — B11 base commit"; exit 1; }
BASE11=$(git -C "$A11" rev-parse 'HEAD^{tree}')
git clone -q -c core.autocrlf=true "$A11" "$L11" && git clone -q -c core.autocrlf=true "$A11" "$M11" || { echo "FAIL setup — B11 clones"; exit 1; }
printf 'sample.txt text eol=lf\n' > "$L11/.gitattributes"; printf '*.txt text eol=lf\n' > "$L11/sub/.gitattributes"; printf 'two\n' > "$L11/sample.txt"
git -C "$L11" add -A 2>/dev/null && git -C "$L11" commit -qm lane || { echo "FAIL setup — B11 lane commit"; exit 1; }
THEIRS11=$(git -C "$L11" rev-parse 'HEAD^{tree}'); blob11=$(git -C "$L11" rev-parse "$THEIRS11:sample.txt"); git -C "$A11" fetch -q "$L11" HEAD 2>/dev/null
order="sample.txt sub/.gitattributes .gitattributes"
: > "$B11/mt.done"
out=$(ORDER="$order" MV_DONE="$B11/mt.done" PATH="$W/mvstub:$PATH" bash -c 'source "$1/common.sh"; tree_changes() { printf "M\t%s\n" $ORDER; }; merge_trees "$2" "$3" "$4" "$4" "$5" "$6" b11 files; echo "rc=$?"' _ "$P" "$A11" "$L11" "$BASE11" "$THEIRS11" "$B11/S" 2>&1)
git -C "$L11" diff "$BASE11" "$THEIRS11" > "$B11/S/p.patch"; OURSM11=$(git -C "$M11" write-tree); : > "$B11/m3.done"
out3=$( cd "$M11" && MV_DONE="$B11/m3.done" PATH="$W/mvstub:$PATH" bash "$P/merge3.sh" "$M11" "$OURSM11" "$B11/S/p.patch" $order 2>&1)
bad11=""
for X in "$A11" "$M11"; do
  tr -d '\r' < "$X/.gitattributes" | grep -qx 'sample.txt text eol=lf' && [ "$(cr_count "$X/sample.txt")" = 0 ] \
    && cmp -s <(git -C "$X" cat-file --filters --path=sample.txt "$blob11") "$X/sample.txt" || bad11="$bad11 ${X##*/}:sample.txt"
done
[ "$(sed "s|^$A11/||" "$B11/mt.done" | tr '\n' ' ')" = ".gitattributes sub/.gitattributes sample.txt " ] || bad11="$bad11 merge_trees-order($(sed "s|^$A11/||" "$B11/mt.done" | tr '\n' ' '))"
[ "$(sed "s|^$M11/||" "$B11/m3.done" | tr '\n' ' ')" = ".gitattributes sub/.gitattributes sample.txt " ] || bad11="$bad11 merge3-order($(tr '\n' ' ' < "$B11/m3.done"))"
[ -z "$bad11" ] && ok "B11 a changed .gitattributes is published first (.gitattributes, sub/.gitattributes, then sample.txt, from the order sample.txt, sub/.gitattributes, .gitattributes) by merge_trees and merge3.sh, and sample.txt is LF under the new rule, equal to git's checkout of its blob" \
  || ko B11 "mismatching:$bad11 — $(tr '\n' '|' <<<"$out$out3" | cut -c1-300)"
# the deletion: the lane deletes the root .gitattributes («sample.txt text eol=lf») and changes sample.txt to «new» LF
del_world() {   # del_world <folder>: a destination and a lane, the lane's tree in the destination's objects; sets DB, DT
  git init -q "$1/dest" && git -C "$1/dest" config core.autocrlf true || return 1
  printf 'sample.txt text eol=lf\n' > "$1/dest/.gitattributes"; printf 'old\n' > "$1/dest/sample.txt"
  git -C "$1/dest" add -A 2>/dev/null && git -C "$1/dest" commit -qm base && git clone -q -c core.autocrlf=true "$1/dest" "$1/lane" || return 1
  git -C "$1/lane" rm -q .gitattributes && printf 'new\n' > "$1/lane/sample.txt" && git -C "$1/lane" add -A 2>/dev/null && git -C "$1/lane" commit -qm lane || return 1
  DB=$(git -C "$1/dest" rev-parse 'HEAD^{tree}'); DT=$(git -C "$1/lane" rev-parse 'HEAD^{tree}'); git -C "$1/dest" fetch -q "$1/lane" HEAD 2>/dev/null
}
mkdir -p "$B11/del/S" "$B11/delrm/S"; del_world "$B11/del" && del_world "$B11/delrm" || { echo "FAIL setup — B11 deletion worlds"; exit 1; }
X="$B11/del/dest"; out=$(bash -c 'source "$1/common.sh"; merge_trees "$2" "$3" "$4" "$4" "$5" "$6" b11d files; echo "rc=$?"' _ "$P" "$X" "$B11/del/lane" "$DB" "$DT" "$B11/del/S" 2>&1)
[ "$(tail -n 1 <<<"$out")" = rc=0 ] && [ ! -e "$X/.gitattributes" ] && same_bytes 'new\r\n' "$X/sample.txt" && [ "$(git -C "$X" ls-files .gitattributes)" = .gitattributes ] \
  && ok "B11 deletion: a deleted .gitattributes leaves the worktree first, sample.txt is «new» CR LF under core.autocrlf alone, the index still lists .gitattributes" \
  || ko "B11 deletion" "$(tr '\n' '|' <<<"$out" | cut -c1-300) — sample.txt $(od -An -c "$X/sample.txt" | tr -d ' \n')"
X="$B11/delrm/dest"; ga=$(sha "$X/.gitattributes"); sa=$(sha "$X/sample.txt"); : > "$B11/rm.log"
out=$(RM_LOG="$B11/rm.log" PATH="$W/rmstub:$PATH" bash -c 'source "$1/common.sh"; tree_changes() { printf "M\tsample.txt\nD\t.gitattributes\n"; }; merge_trees "$2" "$3" "$4" "$4" "$5" "$6" b11r files; echo "rc=$?"' _ "$P" "$X" "$B11/delrm/lane" "$DB" "$DT" "$B11/delrm/S" 2>&1)
[ -s "$B11/rm.log" ] && [ "$(sha "$X/.gitattributes")" = "$ga" ] && [ "$(sha "$X/sample.txt")" = "$sa" ] && ! grep -q 'deleted: .gitattributes' <<<"$out" \
  && grep -qx "write failed: $X/.gitattributes" <<<"$out" && grep -qx 'merge aborted; earlier paths may have changed' <<<"$out" && [ "$(tail -n 1 <<<"$out")" = rc=1 ] \
  && ok "B11 deletion refused: the failing rm is reached, both files keep their bytes, no «deleted: .gitattributes», «write failed» and «merge aborted; earlier paths may have changed», the loop returns 1" \
  || ko "B11 deletion refused" "rm reached: $([ -s "$B11/rm.log" ] && echo yes || echo no) — $(tr '\n' '|' <<<"$out" | cut -c1-300)"
# an existing blob: sample.txt committed «old» CR LF under -text, the lane commits «new» CR LF under it, then only changes the rule
X="$B11/blob"; mkdir -p "$X/S"
git init -q "$X/dest" && git -C "$X/dest" config core.autocrlf true && printf 'sample.txt -text\n' > "$X/dest/.gitattributes" && printf 'old\r\n' > "$X/dest/sample.txt" \
  && git -C "$X/dest" add -A 2>/dev/null && git -C "$X/dest" commit -qm base && git clone -q -c core.autocrlf=true "$X/dest" "$X/lane" \
  && printf 'new\r\n' > "$X/lane/sample.txt" && git -C "$X/lane" add sample.txt && git -C "$X/lane" commit -qm lane \
  && printf 'sample.txt text eol=lf\n' > "$X/lane/.gitattributes" && git -C "$X/lane" add .gitattributes && git -C "$X/lane" commit -qm rule || { echo "FAIL setup — B11 existing-blob world"; exit 1; }
XB=$(git -C "$X/dest" rev-parse 'HEAD^{tree}'); XT=$(git -C "$X/lane" rev-parse 'HEAD^{tree}'); xblob=$(git -C "$X/lane" rev-parse "$XT:sample.txt"); git -C "$X/dest" fetch -q "$X/lane" HEAD 2>/dev/null
git -C "$X/lane" cat-file blob "$xblob" | cmp -s - <(printf 'new\r\n') || { echo "FAIL setup — B11 the lane's blob is not «new» CR LF"; exit 1; }
out=$(bash -c 'source "$1/common.sh"; merge_trees "$2" "$3" "$4" "$4" "$5" "$6" b11x files; echo "rc=$?"' _ "$P" "$X/dest" "$X/lane" "$XB" "$XT" "$X/S" 2>&1)
[ "$(tail -n 1 <<<"$out")" = rc=0 ] && tr -d '\r' < "$X/dest/.gitattributes" | grep -qx 'sample.txt text eol=lf' && same_bytes 'new\r\n' "$X/dest/sample.txt" \
  && cmp -s <(git -C "$X/dest" cat-file --filters --path=sample.txt "$xblob") "$X/dest/sample.txt" \
  && ok "B11 existing blob: under the new rule sample.txt is the raw blob's «new» CR LF, equal to git's checkout of the lane's blob — never normalised" \
  || ko "B11 existing blob" "$(tr '\n' '|' <<<"$out" | cut -c1-300) — sample.txt $(od -An -c "$X/dest/sample.txt" | tr -d ' \n')"

# B12: three lane-only text edits a.txt, b.txt, c.txt and a publish refused for b.txt alone: a.txt written, the loop stops at b.txt
B12="$W/b12"; A12="$B12/dest"; L12="$B12/lane"; mkdir -p "$B12/S"
git init -q "$A12" && git -C "$A12" config core.autocrlf true && printf 'a\n' > "$A12/a.txt" && printf 'b\n' > "$A12/b.txt" && printf 'c\n' > "$A12/c.txt" \
  && git -C "$A12" add -A 2>/dev/null && git -C "$A12" commit -qm base && git clone -q -c core.autocrlf=true "$A12" "$L12" \
  && printf 'a2\n' > "$L12/a.txt" && printf 'b2\n' > "$L12/b.txt" && printf 'c2\n' > "$L12/c.txt" && git -C "$L12" add -A 2>/dev/null && git -C "$L12" commit -qm lane || { echo "FAIL setup — B12 repositories"; exit 1; }
BASE12=$(git -C "$A12" rev-parse 'HEAD^{tree}'); THEIRS12=$(git -C "$L12" rev-parse 'HEAD^{tree}'); git -C "$A12" fetch -q "$L12" HEAD 2>/dev/null
b12=$(sha "$A12/b.txt"); c12=$(sha "$A12/c.txt"); : > "$B12/tried"
out=$(MV_TRIED="$B12/tried" MV_FAIL=b.txt PATH="$W/mvstub:$PATH" bash -c 'source "$1/common.sh"; merge_trees "$2" "$3" "$4" "$4" "$5" "$6" b12 files; echo "rc=$?"' _ "$P" "$A12" "$L12" "$BASE12" "$THEIRS12" "$B12/S" 2>&1)
[ "$(sed "s|^$A12/||" "$B12/tried" | tr '\n' ' ')" = "a.txt b.txt " ] && [ "$(tail -n 1 <<<"$out")" = rc=1 ] \
  && [ "$(grep -cx "write failed: $A12/b.txt" <<<"$out")" = 1 ] && [ "$(grep -cx 'merge aborted; earlier paths may have changed' <<<"$out")" = 1 ] \
  && cmp -s <(git -C "$A12" cat-file --filters --path=a.txt "$(git -C "$L12" rev-parse "$THEIRS12:a.txt")") "$A12/a.txt" \
  && [ "$(sha "$A12/b.txt")" = "$b12" ] && [ "$(sha "$A12/c.txt")" = "$c12" ] && [ "$(leftovers "$A12")" = 0 ] \
  && ok "B12 a publish refused for b.txt: tried a.txt then b.txt only, «write failed: …/b.txt» and «merge aborted; earlier paths may have changed» once each, 1 returned; a.txt holds its checkout bytes, b.txt and c.txt their old ones, no staging file" \
  || ko B12 "tried: $(sed "s|^$A12/||" "$B12/tried" | tr '\n' ' ') — $(tr '\n' '|' <<<"$out" | cut -c1-300)"

exit $failed

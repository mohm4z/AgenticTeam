#!/bin/bash
# Lane 867 check of ipush-pr.py's materialize and unmaterialize: bash materialize.check.sh <tree>
# M1: the tree's HEAD materialized under $PIPELINE_WORK/checks-work/materialize/, one client test file run there through the
#     wrapper (the same vitest command the skill's CHECK runs), a file that exists only in the materialized tree is read by the
#     run (the run is on the worktree's files), then unmaterialize removes the worktree, the junction and the wrapper and
#     leaves the main checkout's packages in place.
# M2: no node_modules at the stand-in root: «NOT linked», no wrapper, exit 0.
# M-failure: a stand-in common.sh whose link_packages fails or leaves out the junction or the wrapper: exit 1, the reason on stderr,
#     «NOT linked», and unmaterialize leaves the source packages in place.
# M-collision: an entry already at the wrapper's path is refused untouched, before any worktree is made, and unmaterialize leaves it.
# M-skill: SKILL.md's CHECK of a materialized tree holds the status-line rule and the exact vitest command.
# One line per case, PASS or FAIL; exit 1 when any fails.
R="$(cd "$1" && pwd)"; W="${PIPELINE_WORK:?PIPELINE_WORK is not set}/checks-work/materialize"; rm -rf "$W"; mkdir -p "$W"; W="$(cd "$W" && pwd)"
HELPER="$R/.claude/skills/ipush-to-main-branches/ipush-pr.py"; SKILL="$R/.claude/skills/ipush-to-main-branches/SKILL.md"; failed=0
wp() { cygpath -m "$1"; }   # the form a native program prints a Git-Bash path in
ok() { echo "PASS $1"; }; ko() { echo "FAIL $1 — $2"; failed=1; }
GIT_QUIET=(-c user.email=a@b.c -c user.name=x)
helper() { local repo="$1"; shift; ( cd "$repo" && python -I "$HELPER" "$@" ); }
# scratch <name>: a one-commit repository with a client folder; sets REPO, TREE, HEADC
scratch() {
  REPO="$W/$1"; rm -rf "$REPO"; mkdir -p "$REPO/frontend/project-web" "$REPO/tools/pipeline"
  echo x > "$REPO/frontend/project-web/vite.config.ts"
  git -C "$REPO" init -q && git -C "$REPO" add -A && git "${GIT_QUIET[@]}" -C "$REPO" commit -qm base || return 1
  HEADC="$(git -C "$REPO" rev-parse HEAD)"; TREE="$(git -C "$REPO" rev-parse 'HEAD^{tree}')"
}
mat() { helper "$REPO" materialize "$TREE" "$HEADC" "$HEADC" "$1" 2> "$W/err" > "$W/out"; rc=$?; line="$(grep '^worktree ' "$W/out" | tr -d '[:cntrl:]')"; err="$(tr -d '[:cntrl:]' < "$W/err")"; }

# ---- M1
TREE_R="$(git -C "$R" rev-parse 'HEAD^{tree}')"; HEAD_R="$(git -C "$R" rev-parse HEAD)"; WT="$W/m1-wt"; WRAP="$WT.vitest.config.mts"; TESTF=src/shared/utils/dates.guard.test.ts
helper "$R" materialize "$TREE_R" "$HEAD_R" "$HEAD_R" "$WT" > "$W/m1.out" 2> "$W/m1.err"; rc=$?
line="$(grep '^worktree ' "$W/m1.out" | tr -d '[:cntrl:]')"
[ "$rc" = 0 ] && [ "$line" = "worktree $(wp "$WT") commit $(git -C "$WT" rev-parse HEAD) node_modules linked wrapper $(wp "$WRAP")" ] && [ -f "$WRAP" ] && [ -d "$WT/frontend/project-web/node_modules/vitest" ] \
  && ok "M1 materialize exits 0 and prints «node_modules linked wrapper <file>», the junction resolves vitest and the wrapper is written" \
  || ko "M1 materialize" "rc=$rc line=[$line] err=[$(head -c 300 "$W/m1.err")]"
vt() { ( cd "$WT/frontend/project-web" && timeout 240 npx --no-install vitest run "$TESTF" --config "$WRAP" --maxWorkers=1 > "$W/m1-vitest.log" 2>&1 ); echo $?; }
rc=$(vt)
[ "$rc" = 0 ] && grep -qE 'Test Files +1 passed' "$W/m1-vitest.log" \
  && ok "M1 vitest runs one file in the materialized worktree through the wrapper: exit 0, Test Files 1 passed" \
  || ko "M1 vitest" "rc=$rc $(grep -E 'Test Files|Error' "$W/m1-vitest.log" | head -3)"
# A8: the run reads the worktree's own files — a file written only there is imported and throws
printf 'throw new Error("L867_M1_WORKTREE_ONLY")\n' > "$WT/frontend/project-web/src/shared/utils/l867-m1-worktree-only.ts"
{ printf 'import "./l867-m1-worktree-only"\n'; cat "$WT/frontend/project-web/$TESTF"; } > "$W/m1-test.tmp" && cp "$W/m1-test.tmp" "$WT/frontend/project-web/$TESTF"
rc=$(vt)
[ "$rc" != 0 ] && grep -q 'L867_M1_WORKTREE_ONLY' "$W/m1-vitest.log" \
  && ok "M1 the same command on a worktree-only import: exit non-zero with L867_M1_WORKTREE_ONLY (the run is on the worktree's files)" \
  || ko "M1 worktree-only" "rc=$rc $(tail -n 6 "$W/m1-vitest.log" | tr -d '[:cntrl:]' | cut -c1-300)"
helper "$R" unmaterialize "$WT" > /dev/null 2>&1
[ ! -e "$WT" ] && [ ! -e "$WRAP" ] && [ -d "$R/frontend/project-web/node_modules/vitest" ] && ! git -C "$R" worktree list --porcelain | grep -qF "$WT" \
  && ok "M1 unmaterialize: the worktree, its junction and the wrapper are gone, the main checkout's node_modules still holds vitest" \
  || ko "M1 unmaterialize" "worktree=$([ -e "$WT" ] && echo there) wrapper=$([ -e "$WRAP" ] && echo there)"

# ---- M2: the stand-in root has no node_modules
scratch m2 && WT="$W/m2-wt" && mat "$WT"
[ "$rc" = 0 ] && [ "$line" = "worktree $(wp "$WT") commit $(git -C "$WT" rev-parse HEAD) node_modules NOT linked wrapper $(wp "$WT").vitest.config.mts" ] && [ ! -e "$WT.vitest.config.mts" ] \
  && ok "M2 no node_modules at the root: exit 0, «NOT linked», no wrapper file" || ko "M2" "rc=$rc line=[$line] err=[$err]"
helper "$REPO" unmaterialize "$WT" > /dev/null 2>&1

# ---- M-failure: a stand-in link_packages
# <name> <makes the junction> <makes the wrapper> <returns> <the reason on stderr>
failure() {
  local name="$1" junction="$2" wrapper="$3" ret="$4" reason="$5" body
  scratch "mf-$name" || { ko "M-failure $name" "scratch"; return; }
  mkdir -p "$REPO/frontend/project-web/node_modules" && echo pkg > "$REPO/frontend/project-web/node_modules/marker"
  body='link_packages() {'
  [ "$junction" = 1 ] && body="$body mkdir -p \"\$1/frontend/project-web/node_modules\";"
  [ "$wrapper" = 1 ] && body="$body echo wrapper > \"\$3\";"
  printf '%s return %s; }\n' "$body" "$ret" > "$REPO/tools/pipeline/common.sh"
  local wt="$W/mf-$name-wt"
  mat "$wt"
  [ "$rc" = 1 ] && [[ "$err" == *"$reason"* ]] && [ "$line" = "worktree $(wp "$wt") commit $(git -C "$wt" rev-parse HEAD) node_modules NOT linked wrapper $(wp "$wt").vitest.config.mts" ] \
    && { [ "$wrapper" = 1 ] || [ ! -e "$wt.vitest.config.mts" ]; } \
    && ok "M-failure $name: exit 1, «$reason» on stderr, «NOT linked»" || ko "M-failure $name" "rc=$rc line=[$line] err=[$err]"
  helper "$REPO" unmaterialize "$wt" > /dev/null 2>&1
  [ ! -e "$wt" ] && [ ! -e "$wt.vitest.config.mts" ] && [ -f "$REPO/frontend/project-web/node_modules/marker" ] \
    && ok "M-failure $name: unmaterialize removes the worktree and the wrapper and leaves the source packages" || ko "M-failure $name unmaterialize" "worktree=$([ -e "$wt" ] && echo there) wrapper=$([ -e "$wt.vitest.config.mts" ] && echo there)"
}
failure junction-no-wrapper-returns-1 1 0 1 "link_packages exited 1"
failure junction-no-wrapper-returns-0 1 0 0 "missing vitest wrapper"
failure both-returns-1 1 1 1 "link_packages exited 1"
failure wrapper-no-junction-returns-0 0 1 0 "missing node_modules junction"

# ---- M-collision
scratch mc; WT="$W/mc-wt"; printf 'sentinel\n' > "$WT.vitest.config.mts"; before="$(sha256sum < "$WT.vitest.config.mts")"
mat "$WT"; after="$(sha256sum < "$WT.vitest.config.mts")"
[ "$rc" = 1 ] && [[ "$err" == *"wrapper path already exists: $(wp "$WT").vitest.config.mts"* ]] && [ -z "$line" ] && [ ! -e "$WT" ] && [ "$before" = "$after" ] \
  && ok "M-collision a file at the wrapper's path: exit 1, «wrapper path already exists», no status line, no worktree, the file untouched" || ko "M-collision" "rc=$rc line=[$line] err=[$err]"
helper "$REPO" unmaterialize "$WT" > /dev/null 2>&1
[ "$before" = "$(sha256sum < "$WT.vitest.config.mts")" ] \
  && ok "M-collision unmaterialize leaves a wrapper beside a path that is no registered worktree" || ko "M-collision unmaterialize" "the file changed"

# ---- M-skill: SKILL.md's CHECK of a materialized tree
flat="$(tr -d '\r' < "$SKILL" | tr '\n' ' ' | tr -s ' ')"
miss=""
for need in 'only when `materialize` exited 0' 'the status line that starts `worktree ` followed by the exact path it was given, then ` commit <id> node_modules `' \
            '`linked wrapper ` right after those fields' '`WRAPPER` is the whole rest of that line' 'npx vitest run --config "$WRAPPER" --maxWorkers=4' \
            'A non-zero exit, `node_modules NOT linked` or no matching line fails the CHECK without calling `npx`'; do
  [[ "$flat" == *"$need"* ]] || miss="$miss [$need]"
done
[ -z "$miss" ] && ok "M-skill SKILL.md's CHECK takes WRAPPER from the status line after exit 0 and «linked», and holds the exact vitest command" || ko "M-skill" "missing:$miss"

[ $failed = 0 ]

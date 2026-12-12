#!/bin/bash
# Lane 792 check of lane_vitest.sh: bash lane-vitest.check.sh <tree>
# Runs the script for real against a scratch lane (a git repository under $PIPELINE_WORK/checks-work/lane-vitest/lanes/L1, its
# baseline tree written the way cut_lane.sh writes it) with a stub `npx` first on PATH that records the working directory and the
# arguments, NUL-delimited, and exits with $STUB_EXIT. One line per case, PASS or FAIL; exit 1 when any fails.
R="$(cd "$1" && pwd)"; W="${PIPELINE_WORK:?PIPELINE_WORK is not set}/checks-work/lane-vitest"; rm -rf "$W"; mkdir -p "$W/bin" "$W/work/L1" "$W/lanes"; W="$(cd "$W" && pwd)"  # a POSIX path: it goes into PATH
P="$R/tools/pipeline"; failed=0
ok() { echo "PASS $1"; }; ko() { echo "FAIL $1 — $2"; failed=1; }
export KIT_LANES="$W/lanes"; L="$W/lanes/L1"; C="frontend/project-web"; WK="$W/work"; CALLS="$W/calls"
CFG="$WK/l1.vitest.config.mts"; CWD="$(cd "$W" && pwd)/lanes/L1/$C"
cat > "$W/bin/npx" <<'EOF'
#!/bin/bash
{ printf 'CALL\0%s\0' "$PWD"; printf '%s\0' "$@"; printf 'END\0'; } >> "$CALLS_FILE"
exit "${STUB_EXIT:-0}"
EOF
export CALLS_FILE="$CALLS"
REALGIT="$(command -v git)"; REALGREP="$(command -v grep)"
mkdir -p "$W/gitfail" "$W/grepfail"
printf '#!/bin/bash\nfor a in "$@"; do [ "$a" = diff ] && exit 1; done\nexec "%s" "$@"\n' "$REALGIT" > "$W/gitfail/git"
printf '#!/bin/bash\nexit 2\n' > "$W/grepfail/grep"
chmod +x "$W/bin/npx" "$W/gitfail/git" "$W/grepfail/grep"

put() { mkdir -p "$(dirname "$L/$1")"; printf '%s\n' "${2:-x}" > "$L/$1"; }
snap() { GIT_INDEX_FILE="$W/idx" "$REALGIT" -C "$L" add -A >/dev/null 2>&1 && GIT_INDEX_FILE="$W/idx" "$REALGIT" -C "$L" write-tree; rm -f "$W/idx"; }
# mk: the committed lane, then its baseline tree, as cut_lane.sh writes it
mk() { local f
  rm -rf "$L"; mkdir -p "$L"; "$REALGIT" -C "$L" init -q; "$REALGIT" -C "$L" config user.email a@b.c; "$REALGIT" -C "$L" config user.name x
  for f in src/shared/utils/dates.ts src/pages/Plain.test.tsx package.json vite.config.ts tsconfig.json index.html public/x.svg; do put "$C/$f"; done
  put "$C/src/ll150.test-setup.ts"; put "$C/src/guard/g.test.ts" "readFileSync('a')"; put backend/Api/X.cs
  "$REALGIT" -C "$L" add -A >/dev/null; "$REALGIT" -C "$L" commit -qm base
  snap > "$WK/L1/baseline.tree"
}
run() { : > "$CALLS"; out=$(PATH="$W/bin:$PATH" bash "$P/lane_vitest.sh" "$WK" 1 "$@" 2>&1); rc=$?; first=$(head -n 1 <<<"$out"); last=$(tail -n 1 <<<"$out"); flat=$(tr '\0' '|' < "$CALLS"); }
calls() { tr '\0' '\n' < "$CALLS" | grep -c '^CALL$'; }
want() { # <case> <first-line fragment> <calls> [exit]
  local n="$1" frag="$2" c="$3" e="${4:-0}"
  [[ "$first" == *"$frag"* ]] && [ "$(calls)" = "$c" ] && [ "$rc" = "$e" ] && [ "$last" = "exit=$e" ] && ok "$n" || ko "$n" "first=[$first] calls=$(calls) rc=$rc last=[$last]"
}

# snapshot: the gate's own uncommitted paths are in the baseline tree, not the lane's change
mk; put "$C/src/shared/utils/dates.ts" gate; put "$C/package.json" gate; put "$C/new-gate.ts" gate; snap > "$WK/L1/baseline.tree"
run; want "snapshot — a lane cut from a gate with uncommitted client and package paths: none" "mode=none reason=no-client-file files=0" 0

mk; put backend/Api/X.cs changed; put docs/a.md new; run
want "none — only backend and docs changed: no vitest started, exit 0" "mode=none reason=no-client-file files=0" 0

mk; put "$C/src/shared/utils/dates.ts" changed; run
[ "$flat" = "CALL|$CWD|--no-install|vitest|related|src/shared/utils/dates.ts|src/guard/g.test.ts|--run|--config|$CFG|--maxWorkers=4|END|" ] \
  && [[ "$first" == "lane-vitest: mode=related reason=client-files files=2" ]] && [ "$rc" = 0 ] && [ "$last" = exit=0 ] \
  && ok "related — one source file: its path (prefix stripped) plus the disk reader, the lane's frontend/project-web, the wrapper config, --maxWorkers=4" \
  || ko related "first=[$first] flat=[$flat]"
ok_exec=$flat

mk; put "$C/src/pages/New.test.tsx" t; run
[[ "$flat" == *"|src/pages/New.test.tsx|"* ]] && [[ "$first" == *mode=related* ]] && ok "untracked — a new test file is in the related list" || ko untracked "first=[$first] flat=[$flat]"

mk; put "$C/public/x.svg" changed; run
[[ "$first" == "lane-vitest: mode=related reason=client-files files=2" ]] && [[ "$flat" == *"|public/x.svg|"* ]] && [ "$(grep -o 'public/x.svg' <<<"$flat" | wc -l)" = 1 ] \
  && ok "public — public/x.svg is related, passed once" || ko public "first=[$first] flat=[$flat]"
mk; put "$C/index.html" changed; run
[[ "$first" == *mode=related* ]] && [[ "$flat" == *"|index.html|"* ]] && ok "public — index.html is related, passed once" || ko public-index "first=[$first] flat=[$flat]"

for f in vite.config.ts package.json package-lock.json tsconfig.json tsconfig.app.json vite.node.config.ts src/ll150.test-setup.ts; do
  mk; put "$C/$f" changed; run
  [[ "$first" == *"mode=whole reason=config-or-package-file"* ]] && [ "$flat" = "CALL|$CWD|--no-install|vitest|run|--config|$CFG|--maxWorkers=4|END|" ] \
    && ok "whole — $f runs the whole suite" || ko "whole $f" "first=[$first] flat=[$flat]"
done

mk; rm "$L/$C/src/shared/utils/dates.ts"; run
[[ "$first" == *"mode=whole reason=deleted-file"* ]] && [ "$(calls)" = 1 ] && [[ "$flat" == *"|run|"* ]] && ok "deleted — a deleted client file runs the whole suite" || ko deleted "first=[$first] flat=[$flat]"

mk; mv "$L/$C/src/shared/utils/dates.ts" "$L/$C/src/shared/utils/dates2.ts"; run
[[ "$first" == *"mode=whole reason=deleted-file"* ]] && [ "$(calls)" = 1 ] && ok "renamed-client — a client file renamed to a client path: whole, one invocation" || ko renamed-client "first=[$first] calls=$(calls)"
mk; mv "$L/$C/src/shared/utils/dates.ts" "$L/backend/Api/Dates.cs"; run
[[ "$first" == *"mode=whole reason=deleted-file"* ]] && [ "$(calls)" = 1 ] && ok "renamed-client — a client file renamed to a backend path: whole, one invocation" || ko renamed-backend "first=[$first] calls=$(calls)"

# readers: every way a test reads source from disk, each reaching the stub once; a plain test does not
mk; put "$C/src/rd/a.test.ts" "import x from 'fs'"; put "$C/src/rd/b.test.tsx" 'import y from "node:fs"'; put "$C/src/rd/c.test.ts" 'const z = require("fs/promises")'
put "$C/src/rd/d.test.ts" "await import('node:fs/promises')"; put "$C/src/rd/e.test.ts" 'import w from `fs`'; put "$C/src/rd/f.test.ts" 'readFile ('
put "$C/src/rd/g.test.ts" 'readFileSync('; put "$C/src/rd/h.test.ts" "import { s } from './sourceFiles.testing'"; put "$C/src/rd/none.test.ts" "import { a } from './prefs'"
"$REALGIT" -C "$L" add -A >/dev/null 2>&1; "$REALGIT" -C "$L" commit -qm rd; snap > "$WK/L1/baseline.tree"; put "$C/src/shared/utils/dates.ts" changed; run
got=$(tr '\0' '\n' < "$CALLS" | grep '^src/' | sort | tr '\n' ' ')
exp="src/guard/g.test.ts src/rd/a.test.ts src/rd/b.test.tsx src/rd/c.test.ts src/rd/d.test.ts src/rd/e.test.ts src/rd/f.test.ts src/rd/g.test.ts src/rd/h.test.ts src/shared/utils/dates.ts "
[ "$got" = "$exp" ] && ok "readers — eight ways of reading from disk and the changed file each reach the stub once; a plain test is left out" || ko readers "got=[$got]"

mk; put "$C/src/shared/utils/dates.ts" changed
: > "$CALLS"; out=$(PATH="$W/grepfail:$W/bin:$PATH" bash "$P/lane_vitest.sh" "$WK" 1 2>&1); rc=$?; first=$(head -n 1 <<<"$out"); flat=$(tr '\0' '|' < "$CALLS")
[[ "$first" == *"mode=whole reason=reader-discovery-failed"* ]] && [ "$(calls)" = 1 ] && [[ "$flat" == *"|run|"* ]] && ok "reader-discovery-failure — a failing search runs the whole suite" || ko reader-discovery-failure "first=[$first] flat=[$flat]"
mk; "$REALGIT" -C "$L" rm -q -f "$C/src/guard/g.test.ts"; snap > "$WK/L1/baseline.tree"
put "$C/src/shared/utils/dates.ts" again; run
[[ "$first" == "lane-vitest: mode=related reason=client-files files=1" ]] && ok "reader-discovery-failure — a search with no match stays related" || ko reader-none "first=[$first]"

# invalid-baseline
mk; rm "$WK/L1/baseline.tree"; run; [[ "$first" == *"mode=whole reason=invalid-baseline"* ]] && ok "invalid-baseline — missing" || ko ib-missing "first=[$first]"
mk; : > "$WK/L1/baseline.tree"; run; [[ "$first" == *"mode=whole reason=invalid-baseline"* ]] && ok "invalid-baseline — empty" || ko ib-empty "first=[$first]"
mk; echo "not-an-id" > "$WK/L1/baseline.tree"; run; [[ "$first" == *"mode=whole reason=invalid-baseline"* ]] && ok "invalid-baseline — malformed" || ko ib-malformed "first=[$first]"
mk; echo "0123456789012345678901234567890123456789" > "$WK/L1/baseline.tree"; run; [[ "$first" == *"mode=whole reason=invalid-baseline"* ]] && ok "invalid-baseline — absent object" || ko ib-absent "first=[$first]"
mk; "$REALGIT" -C "$L" rev-parse HEAD > "$WK/L1/baseline.tree"; run; [[ "$first" == *"mode=whole reason=invalid-baseline"* ]] && ok "invalid-baseline — a commit id" || ko ib-commit "first=[$first]"
mk; "$REALGIT" -C "$L" rev-parse "HEAD:$C/package.json" > "$WK/L1/baseline.tree"; run; [[ "$first" == *"mode=whole reason=invalid-baseline"* ]] && [ "$(calls)" = 1 ] && ok "invalid-baseline — a blob id" || ko ib-blob "first=[$first]"

# discovery-failure
mk; put "$C/src/shared/utils/dates.ts" changed
: > "$CALLS"; out=$(PATH="$W/gitfail:$W/bin:$PATH" bash "$P/lane_vitest.sh" "$WK" 1 2>&1); first=$(head -n 1 <<<"$out")
[[ "$first" == *"mode=whole reason=change-discovery-failed"* ]] && [ "$(calls)" = 1 ] && ok "discovery-failure — a failing git diff runs the whole suite" || ko discovery-failure "first=[$first]"

# path-names: a space and Arabic letters, tracked and untracked, each one argument
mk; put "$C/src/with space.ts" a; put "$C/src/بيان.ts" a; "$REALGIT" -C "$L" add -A >/dev/null; "$REALGIT" -C "$L" commit -qm more; snap > "$WK/L1/baseline.tree"
put "$C/src/with space.ts" b; put "$C/src/بيان.ts" b; put "$C/src/new file.ts" c; put "$C/src/جديد.ts" c; run
got=$(tr '\0' '\n' < "$CALLS" | grep -E '^src/(with space|بيان|new file|جديد)\.ts$' | sort | tr '\n' ',')
[ "$got" = "src/with space.ts,src/new file.ts,src/بيان.ts,src/جديد.ts," ] || [ "$(tr '\0' '\n' < "$CALLS" | grep -cE '^src/(with space|بيان|new file|جديد)\.ts$')" = 4 ] \
  && ok "path-names — tracked and untracked paths with a space and with Arabic letters each reach the stub once as one argument" || ko path-names "got=[$got]"

# option-like-paths
mk; put "$C/--help" a; "$REALGIT" -C "$L" add -A >/dev/null; "$REALGIT" -C "$L" commit -qm opt; snap > "$WK/L1/baseline.tree"
put "$C/--help" b; put "$C/--config=other.mts" c; run
[ "$(tr '\0' '\n' < "$CALLS" | grep -c '^\./--help$')" = 1 ] && [ "$(tr '\0' '\n' < "$CALLS" | grep -c '^\./--config=other.mts$')" = 1 ] \
  && [ "$(tr '\0' '\n' < "$CALLS" | grep -c '^--config$')" = 1 ] && [[ "$flat" == *"|--config|$CFG|"* ]] \
  && ok "option-like-paths — a tracked --help and an untracked --config=other.mts reach the stub once as ./…, one --config with the wrapper" || ko option-like-paths "flat=[$flat]"

# execution: the stub's exit code is the script's
mk; put "$C/src/shared/utils/dates.ts" changed; STUB_EXIT=7 run
[ "$rc" = 7 ] && [ "$last" = exit=7 ] && [ "$(calls)" = 1 ] && ok "execution — related: the stub's exit 7 is the script's, last line exit=7" || ko execution-related "rc=$rc last=[$last]"
mk; put "$C/package.json" changed; STUB_EXIT=7 run
[ "$rc" = 7 ] && [ "$last" = exit=7 ] && [ "$flat" = "CALL|$CWD|--no-install|vitest|run|--config|$CFG|--maxWorkers=4|END|" ] && ok "execution — whole: the exact command, exit 7 passed on" || ko execution-whole "rc=$rc flat=[$flat]"

# dry-run: none, related, whole — no stub call, exit 0
mk; put backend/Api/X.cs changed; run --dry-run; [ "$(calls)" = 0 ] && [ "$rc" = 0 ] && [ "$last" = exit=0 ] && [[ "$first" == *mode=none* ]] && ok "dry-run — none" || ko dry-none "first=[$first]"
mk; put "$C/src/shared/utils/dates.ts" changed; run --dry-run; [ "$(calls)" = 0 ] && [ "$rc" = 0 ] && [ "$last" = exit=0 ] && [[ "$first" == *mode=related* ]] && [[ "$out" == *src/shared/utils/dates.ts* ]] && ok "dry-run — related lists the paths and runs nothing" || ko dry-related "out=[$out]"
mk; put "$C/package.json" changed; run --dry-run; [ "$(calls)" = 0 ] && [ "$rc" = 0 ] && [ "$last" = exit=0 ] && [[ "$first" == *mode=whole* ]] && ok "dry-run — whole" || ko dry-whole "first=[$first]"
mk; put backend/Api/X.cs changed; STUB_EXIT=7 run; [ "$(calls)" = 0 ] && [ "$rc" = 0 ] && [ "$last" = exit=0 ] && ok "none without dry run — no stub call, exit 0" || ko none-run "rc=$rc"

[ "$failed" = 0 ]

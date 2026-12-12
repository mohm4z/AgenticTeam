#!/bin/bash
# Lane 202 check of the kit's lock helper and its users: bash lock.check.sh <tree>
# L1–L3 and L9–L12 run the lock helpers of common.sh in scratch folders (a held lock is a folder made by hand — no second
# process; L2 waits 1 s inside take_lock, L12 replaces the pause by a function that records it, so nothing waits out a limit);
# L4–L8 read the scripts' text; L13–L13c the admission lock's holder and its takeover; L13d–L13i its one-step making,
# its unreadable starts and its claim of a gone owner. The whole flow, run for real, is kit-flow.check.sh. One line per case, PASS or FAIL; exit 1
# when any fails.
R="$(cd "$1" && pwd)"; W="${PIPELINE_WORK:?PIPELINE_WORK is not set}/checks-work/lock"; rm -rf "$W"; mkdir -p "$W"
P="$R/tools/pipeline"; failed=0
ok() { echo "PASS $1"; }; ko() { echo "FAIL $1 — $2"; failed=1; }
line_of() { grep -n -m1 -- "$1" "$2" | cut -d: -f1; }
left() { ls "$W" | tr '\n' ' '; }

out=$(bash -c 'source "$1/common.sh"; take_lock "$2/free.lock" "Lane 9 check" 2 1; echo "rc=$? folder=$([ -d "$2/free.lock" ] && echo yes || echo no) owner=$(cat "$2/free.lock.owner" 2>/dev/null)"' _ "$P" "$W" 2>&1)
[ "$(tail -n 1 <<<"$out")" = "rc=0 folder=yes owner=Lane 9 check" ] && ok "L1 take_lock on a free folder returns 0 and writes the owner file" || ko L1 "$(tr '\n' '|' <<<"$out" | cut -c1-300)"

[ "$(tail -n 1 <<<"$out")" = "rc=0 folder=yes owner=Lane 9 check" ] && [ ! -e "$W/free.lock" ] && [ ! -e "$W/free.lock.owner" ] && ok "L3 when the holding shell exits, the folder and the owner file are gone" || ko L3 "left: $(ls "$W" | tr '\n' ' ')"

mkdir "$W/held.lock"; echo "Lane 1" > "$W/held.lock.owner"
out=$(bash -c 'source "$1/common.sh"; take_lock "$2/held.lock" "Lane 2" 1 1; echo "rc=$?"' _ "$P" "$W" 2>&1)
[ "$(tr '\n' '|' <<<"$out")" = "waiting for Lane 1|rc=1|" ] && [ -d "$W/held.lock" ] && [ "$(cat "$W/held.lock.owner")" = "Lane 1" ] \
  && ok "L2 a second take_lock (1 try, 1 s) returns 1, prints «waiting for Lane 1» and leaves the holder's lock alone" || ko L2 "$(tr '\n' '|' <<<"$out" | cut -c1-300) left: $(ls "$W" | tr '\n' ' ')"

# L4: the order inside cut_worktree, and both callers reaching it after their «already …» exit
body=$(awk '/^cut_worktree\(\) \{/ { on = 1 } on { print NR ": " $0 } on && /^\}/ { exit }' "$P/common.sh")
nums() { grep -E -- "$1" <<<"$body" | cut -d: -f1 | tr '\n' ' '; }
read -r t1 t2 extra <<<"$(nums '^[0-9]+: +take_lock ')"; snap=$(nums 'snapshot_tree ' | cut -d' ' -f1); rel=$(nums '^[0-9]+: +release_lock ' | cut -d' ' -f1); add=$(nums 'worktree add' | cut -d' ' -f1)
tries=$(grep -E '^[0-9]+: +take_lock ' <<<"$body" | grep -cE ' 45( |$)')
cl=$(line_of 'already cut:' "$P/cut_lane.sh"); cw=$(line_of '^cut_worktree ' "$P/cut_lane.sh"); gl=$(line_of 'already made:' "$P/make_gate.sh"); gw=$(line_of '^cut_worktree ' "$P/make_gate.sh")
[ -n "$t1" ] && [ -n "$t2" ] && [ -z "$extra" ] && [ -n "$snap" ] && [ -n "$rel" ] && [ -n "$add" ] && [ "$t1" -lt "$t2" ] && [ "$t2" -lt "$snap" ] && [ "$snap" -lt "$rel" ] && [ "$rel" -lt "$add" ] && [ "$tries" = 2 ] \
  && [ -n "$cw" ] && [ "$cl" -lt "$cw" ] && [ -n "$gw" ] && [ "$gl" -lt "$gw" ] \
  && ok "L4 cut_worktree takes its two locks (45 tries each: lines $t1, $t2), snapshots (line $snap), releases the merge lock (line $rel) and only then adds the worktree (line $add); cut_lane.sh and make_gate.sh call it after their «already …» exit" \
  || ko L4 "in common.sh's cut_worktree — take_lock: ${t1:-none} ${t2:-none} ${extra}, snapshot_tree: ${snap:-none}, release_lock: ${rel:-none}, worktree add: ${add:-none}, waits of 45 tries: $tries; cut_lane.sh calls it at line ${cw:-none}, make_gate.sh at line ${gw:-none}"

grep -q '^\[ \$# -eq 2 \] || \[ \$# -eq 3 \]' "$P/port_locked.sh" && grep -qE 'BASE="?\$\{?3' "$P/port_locked.sh" && grep -q 'port_lane.sh" "\$1" "\$2" "\$BASE"' "$P/port_locked.sh" \
  && ok "L5 port_locked.sh takes a third argument as the base and passes it to port_lane.sh" || ko L5 "$(grep -n 'BASE=\|\$# -eq' "$P/port_locked.sh" | cut -c1-160 | tr '\n' '|')"

loop=$(line_of '^merge_trees ' "$P/port_lane.sh"); merged=$(line_of '^echo "\$THEIRS" > "\$S/merged.tree"' "$P/port_lane.sh")
[ -n "$loop" ] && [ -n "$merged" ] && [ "$merged" -gt "$loop" ] && ok "L6 port_lane.sh writes its «theirs» tree to merged.tree after its call of merge_trees (line $merged)" || ko L6 "merge_trees called at line ${loop:-none}, merged.tree written at line ${merged:-none}"

grep -q '^take_lock "\$LOCK" "Lane \$2" 180 ' "$P/port_locked.sh" && ! grep -q 'mkdir "\$LOCK"' "$P/port_locked.sh" && grep -q 'lock not taken after 60 minutes' "$P/port_locked.sh" && grep -q 'echo "exit=9"; exit 9' "$P/port_locked.sh" \
  && ok "L7 port_locked.sh takes its lock through take_lock (180 tries), its own loop gone, the «not taken» line and exit=9 kept" || ko L7 "$(grep -n 'LOCK' "$P/port_locked.sh" | cut -c1-140 | tr '\n' '|')"

m=$(grep -l 'mkdir "\$[A-Za-z]*" 2>/dev/null' "$P"/*.sh | wc -l)
[ "$m" = 1 ] && grep -l 'mkdir "\$[A-Za-z]*" 2>/dev/null' "$P"/*.sh | grep -q 'common.sh$' && ok "L8 the atomic mkdir of a lock is written once, in common.sh" || ko L8 "$m script(s) hold a lock's mkdir: $(grep -l 'mkdir "\$[A-Za-z]*" 2>/dev/null' "$P"/*.sh | xargs -n1 basename | tr '\n' ' ')"

rm -rf "$W"/*
out=$(bash -c 'source "$1/common.sh"; take_lock "$2/a.lock" "A" 1 1; take_lock "$2/b.lock" "B" 1 1; echo "inside=$(ls "$2" | tr "\n" " ")"' _ "$P" "$W" 2>&1)
[ "$(tail -n 1 <<<"$out")" = "inside=a.lock a.lock.owner b.lock b.lock.owner " ] && [ -z "$(left)" ] && ok "L9 a shell that took two locks holds both, and when it exits both folders and both owner files are gone" || ko L9 "$(tail -n 1 <<<"$out"); left after the exit: $(left)"

rm -rf "$W"/*
out=$(bash -c 'source "$1/common.sh"; take_lock "$2/a.lock" "A" 1 1; take_lock "$2/b.lock" "B" 1 1; release_lock "$2/a.lock"; echo "rc=$? inside=$(ls "$2" | tr "\n" " ")"' _ "$P" "$W" 2>&1)
[ "$(tail -n 1 <<<"$out")" = "rc=0 inside=b.lock b.lock.owner " ] && [ -z "$(left)" ] && ok "L10 release_lock removes the lock it names (folder and owner file) and returns 0; the other stays held until the shell exits" || ko L10 "$(tr '\n' '|' <<<"$out" | cut -c1-200); left after the exit: $(left)"

rm -rf "$W"/*
mkdir "$W/held.lock"; echo "Lane 1" > "$W/held.lock.owner"
out=$(bash -c 'source "$1/common.sh"; release_lock "$2/held.lock"; echo "rc=$?"' _ "$P" "$W" 2>&1)
[ "$(tail -n 1 <<<"$out")" = "rc=1" ] && [ -d "$W/held.lock" ] && [ "$(cat "$W/held.lock.owner" 2>/dev/null)" = "Lane 1" ] && ok "L11 release_lock of a lock another holder took returns 1 and leaves the folder and its owner file alone" || ko L11 "$(tr '\n' '|' <<<"$out" | cut -c1-200); left: $(left)"

# L12: the cut's second lock held by another — the pauses are recorded, not waited (45 of 20 s are the 15 minutes)
rm -rf "$W"/*
mkdir -p "$W/lanes/GATE7.port-lock" "$W/work"; echo "Lane 1" > "$W/lanes/GATE7.port-lock.owner"
out=$(bash -c 'source "$1/common.sh"; D="$2"; sleep() { echo "$1" >> "$D/pauses"; }
  cut_worktree "$D/lanes" "$D/lanes/GATE7" GATE7 "$D/lanes/L9" "$D/work/L9" baseline "Lane 9 cut"; echo "rc=$? inside=$(ls "$D/lanes" | tr "\n" " ")"' _ "$P" "$W" 2>&1)
[ "$(tr '\n' '|' <<<"$out")" = "waiting for Lane 1|merge lock of GATE7 not taken after 15 minutes (held by Lane 1)|rc=9 inside=GATE7.port-lock GATE7.port-lock.owner |" ] && [ "$(sort "$W/pauses" 2>/dev/null | uniq -c | tr -s ' ')" = " 45 20" ] \
  && [ "$(cat "$W/lanes/GATE7.port-lock.owner")" = "Lane 1" ] && [ "$(ls "$W/lanes" | tr '\n' ' ')" = "GATE7.port-lock GATE7.port-lock.owner " ] \
  && ok "L12 cut_worktree whose merge lock another holds tries it 45 times, 20 s apart, says who holds it and returns 9 — having given its cut lock back before it returns; the holder's lock is left alone and no worktree is made" \
  || ko L12 "$(tr '\n' '|' <<<"$out" | cut -c1-300); pauses: $(sort "$W/pauses" 2>/dev/null | uniq -c | tr -s ' ' | tr '\n' ','); lanes: $(ls "$W/lanes" | tr '\n' ' ')"
# a work item (Lane 863): two run_checks.sh under one PIPELINE_WORK take turns. A scratch tree holds run_checks.sh, common.sh and a
# stand-in «run-wait» check (it logs its start, signals and waits for a release file when it is told to); the work folder is a
# scratch one, so the real run that holds this check's own lock is not the one asked. CHECKS_LOCK_HELD is taken out of the
# environment unless a case sets it.
rm -rf "$W"/*; T="$W/tree"; PW="$W/pw"; LG="$W/logs"; mkdir -p "$T/tools/pipeline/checks" "$PW" "$LG"
cp "$P/common.sh" "$T/tools/pipeline/" && cp "$P/checks/run_checks.sh" "$T/tools/pipeline/checks/" || { echo "FAIL setup — the scratch tree"; exit 1; }
printf '%s\n' '#!/bin/bash' 'echo "ran $$" >> "$STAND_LOG"' \
  'if [ -n "$STAND_SIGNAL" ]; then : > "$STAND_SIGNAL"; while [ ! -e "$STAND_RELEASE" ]; do sleep 1; done; fi' 'echo "PASS stand-in"' > "$T/tools/pipeline/checks/run-wait.check.sh"
checks() { env -u CHECKS_LOCK_HELD PIPELINE_WORK="$PW" STAND_LOG="$W/stand.log" "$@" bash "$T/tools/pipeline/checks/run_checks.sh" "$T" "$LG" "${label:-lk}" run-wait; }
checks_log() { ls "$LG" | wc -l | tr -d ' '; }
mkdir "$PW/checks-work.lock"; echo "run_checks other pid 1" > "$PW/checks-work.lock.owner"
out=$(checks CHECKS_LOCK_TRIES=1 CHECKS_LOCK_PAUSE=0 2>&1); rc1=$?
[ $rc1 = 9 ] && grep -q "kit checks of another run hold the work folder: run_checks other pid 1" <<<"$out" && [ "$(checks_log)" = 0 ] && [ ! -e "$W/stand.log" ] \
  && ok "L-checks-lock a second run (one try) while the lock is held exits 9, prints the owner, writes no check log and runs no check" || ko "L-checks-lock held" "rc=$rc1 $(tr '\n' '|' <<<"$out" | cut -c1-300) logs $(checks_log)"
out=$(checks CHECKS_LOCK_TRIES=1 CHECKS_LOCK_PAUSE=0 CHECKS_LOCK_HELD=1 2>&1); rc2=$?
[ $rc2 = 9 ] && grep -q "run_checks other pid 1" <<<"$out" && [ "$(checks_log)" = 0 ] \
  && ok "L-checks-lock CHECKS_LOCK_HELD=1 is no proof of holding: with a lock held by another the run still exits 9" || ko "L-checks-lock flag" "rc=$rc2 $(tr '\n' '|' <<<"$out" | cut -c1-200)"
out=$(checks CHECKS_LOCK_TRIES=1 CHECKS_LOCK_PAUSE=0 "CHECKS_LOCK_HELD=run_checks other pid 1" 2>&1); rc3=$?
[ $rc3 = 0 ] && [ -d "$PW/checks-work.lock" ] && [ "$(cat "$PW/checks-work.lock.owner")" = "run_checks other pid 1" ] && [ "$(grep -c '^ran' "$W/stand.log")" = 1 ] \
  && ok "L-checks-lock a nested run carrying the holder's exact owner text proceeds at once and leaves the holder's lock held" || ko "L-checks-lock nested" "rc=$rc3 $(tr '\n' '|' <<<"$out" | cut -c1-200)"
rm -rf "$PW/checks-work.lock" "$PW/checks-work.lock.owner" "$LG"/* "$W/stand.log"
out=$(checks CHECKS_LOCK_TRIES=1 CHECKS_LOCK_PAUSE=0 2>&1); rc4=$?
[ $rc4 = 0 ] && [ "$(grep -c '^ran' "$W/stand.log")" = 1 ] && [ -e "$LG/check-run-wait-lk.log" ] && [ ! -e "$PW/checks-work.lock" ] && [ ! -e "$PW/checks-work.lock.owner" ] \
  && ok "L-checks-lock the lock released, the same command runs the check once, exits 0 and gives its own lock back" || ko "L-checks-lock released" "rc=$rc4 $(tr '\n' '|' <<<"$out" | cut -c1-200)"
# a work folder not made yet: the run makes it and takes its lock there, never waiting out a lock folder it cannot create
rm -rf "$LG"/* "$W/stand.log" "$W/fresh"
out=$(checks CHECKS_LOCK_TRIES=1 CHECKS_LOCK_PAUSE=0 PIPELINE_WORK="$W/fresh/pw" 2>&1); rc5=$?
[ $rc5 = 0 ] && [ "$(grep -c '^ran' "$W/stand.log" 2>/dev/null)" = 1 ] && [ -d "$W/fresh/pw" ] && [ ! -e "$W/fresh/pw/checks-work.lock" ] && ! grep -q "kit checks of another run" <<<"$out" \
  && ok "L-checks-lock-new-work a work folder that does not exist yet is made: the run takes its lock there, runs the check once, exits 0 and gives the lock back" \
  || ko "L-checks-lock-new-work" "rc=$rc5 $(tr '\n' '|' <<<"$out" | cut -c1-200)"
# two real runners: B (a label of its own, so a log B opened early would show), started after A's signal, opens no log and runs
# nothing before A is released, and runs once after it
rm -rf "$LG"/* "$W/stand.log" "$W/signal" "$W/release"
checks STAND_SIGNAL="$W/signal" STAND_RELEASE="$W/release" > "$W/a.out" 2>&1 & PA=$!
for i in $(seq 1 60); do [ -e "$W/signal" ] && break; sleep 1; done
label=lkb checks CHECKS_LOCK_TRIES=120 CHECKS_LOCK_PAUSE=1 > "$W/b.out" 2>&1 & PB=$!
sleep 4
[ -e "$W/signal" ] && kill -0 $PB 2>/dev/null && [ "$(grep -c '^ran' "$W/stand.log")" = 1 ] && [ "$(checks_log)" = 1 ] && [ ! -e "$LG/check-run-wait-lkb.log" ] && waited=1 || waited=0
: > "$W/release"; wait $PA; ra=$?; wait $PB; rb=$?
[ $waited = 1 ] && [ $ra = 0 ] && [ $rb = 0 ] && [ "$(grep -c '^ran' "$W/stand.log")" = 2 ] && [ "$(checks_log)" = 2 ] && [ -e "$LG/check-run-wait-lkb.log" ] \
  && ok "L-checks-lock two runners under one work folder: the second, started after the first's check began, opened no log, ran nothing and was still waiting until the first ended, then ran its check once (both exit 0)" \
  || ko "L-checks-lock two runners" "waited=$waited A=$ra B=$rb ran=$(grep -c '^ran' "$W/stand.log") logs=$(ls "$LG" | tr '\n' ' ') $(tr '\n' '|' < "$W/b.out" | cut -c1-200)"

# L13–L13c: the admission lock records its holder — «pid=<id> start=<its start>» in <lock>/owner — and its window over, it is
# taken over only when that holder is proven gone. ADMISSION_SECONDS=1 shortens the window; a lock made by hand stands for the holder.
start_of() { cut -d' ' -f22 "/proc/$1/stat" 2>/dev/null; }
out=$(ADMISSION_SECONDS=1 bash -c 'source "$1/common.sh"; enter_admission "$2/adm-free.lock"; echo "rc=$? owner=$(cat "$2/adm-free.lock/owner" 2>/dev/null) self=$$"' _ "$P" "$W" 2>&1)
self=$(sed -nE 's/.* self=([0-9]+)$/\1/p' <<<"$out")
[[ "$(tail -n 1 <<<"$out")" =~ ^rc=0\ owner=pid=${self}\ start=[0-9]+\ self=${self}$ ]] \
  && ok "L13 a free admission lock is taken and its owner written: pid and start of the taking process" || ko L13 "$(tr '\n' '|' <<<"$out" | cut -c1-300)"
live="pid=$$ start=$(start_of $$)"; mkdir "$W/adm-live.lock"; echo "$live" > "$W/adm-live.lock/owner"
out=$(ADMISSION_SECONDS=1 bash -c 'source "$1/common.sh"; enter_admission "$2/adm-live.lock"; echo "rc=$?"' _ "$P" "$W" 2>&1)
[ "$(tail -n 1 <<<"$out")" = "rc=1" ] && [ "$(cat "$W/adm-live.lock/owner" 2>/dev/null)" = "$live" ] \
  && ok "L13b its window over, a lock whose holder still runs is not taken over: exit 1, the holder's lock and owner left alone" \
  || ko L13b "$(tr '\n' '|' <<<"$out" | cut -c1-300) owner «$(cat "$W/adm-live.lock/owner" 2>/dev/null)»"
bash -c 'exit 0' & gone_pid=$!; wait "$gone_pid"
mkdir "$W/adm-dead.lock"; echo "pid=$gone_pid start=1" > "$W/adm-dead.lock/owner"
out=$(ADMISSION_SECONDS=1 bash -c 'source "$1/common.sh"; enter_admission "$2/adm-dead.lock"; echo "rc=$? owner=$(cat "$2/adm-dead.lock/owner" 2>/dev/null) self=$$"' _ "$P" "$W" 2>&1)
self=$(sed -nE 's/.* self=([0-9]+)$/\1/p' <<<"$out")
[[ "$(tail -n 1 <<<"$out")" =~ ^rc=0\ owner=pid=${self}\ start=[0-9]+\ self=${self}$ ]] \
  && ok "L13c its window over, a lock whose holder is gone is taken over and its owner is the new holder" || ko L13c "$(tr '\n' '|' <<<"$out" | cut -c1-300)"

# L13d–L13i: the lock is made whole in one step, never moved aside, and taken over by one claim of its gone owner.
# adm <lock> [code run after common.sh is sourced]: enter_admission after a one-second window; «rc=<code> self=<the taker's pid>» last
adm() { ADMISSION_SECONDS=1 bash -c 'source "$1/common.sh"; eval "$3"; enter_admission "$2"; echo "rc=$? self=$$"' _ "$P" "$1" "${2:-}" 2>&1; }
rc_of() { sed -nE 's/^rc=([0-9]+) self=.*/\1/p' <<<"$1" | tail -n 1; }
self_of() { sed -nE 's/^rc=[0-9]+ self=([0-9]+)$/\1/p' <<<"$1" | tail -n 1; }
marks() { ls -d "$1"/taken-* 2>/dev/null | wc -l | tr -d ' '; }
staged() { ls -d "$1".*.new 2>/dev/null | grep -v "$2" | wc -l | tr -d ' '; }
dead() { bash -c 'exit 0' & local p=$!; wait "$p"; echo "$p"; }
# L13d (a) a leftover staging folder of another call is never read; the lock holds its owner the moment it exists
mkdir -p "$W/adm-d.lock.1.2.new"; echo sentinel > "$W/adm-d.lock.1.2.new/owner"
out=$(adm "$W/adm-d.lock"); self=$(self_of "$out")
[ "$(rc_of "$out")" = 0 ] && [[ "$(cat "$W/adm-d.lock/owner" 2>/dev/null)" =~ ^pid=${self}\ start=[0-9]+$ ]] && [ "$(cat "$W/adm-d.lock.1.2.new/owner")" = sentinel ] \
  && [ "$(staged "$W/adm-d.lock" adm-d.lock.1.2.new)" = 0 ] \
  && ok "L13d (a) a free lock is published whole — its owner the taker's line — and another call's leftover staging folder is left as it was" || ko "L13d (a)" "$(tr '\n' '|' <<<"$out" | cut -c1-300)"
# (b) an empty lock folder (a holder before it wrote its owner, or a killed one) is never replaced nor taken over
mkdir "$W/adm-e.lock"
out=$(adm "$W/adm-e.lock")
[ "$(rc_of "$out")" = 1 ] && [ -z "$(ls -A "$W/adm-e.lock")" ] && [ "$(staged "$W/adm-e.lock" none)" = 0 ] \
  && ok "L13d (b) an empty lock folder is kept as it is and the call's own staging folder is gone: exit 1" || ko "L13d (b)" "$(tr '\n' '|' <<<"$out" | cut -c1-300) left: $(ls -A "$W/adm-e.lock" | tr '\n' ' ')"
# (c) an owner line that cannot be made publishes nothing and leaves no staging folder
out=$(adm "$W/adm-c.lock" 'admission_owner_line() { printf "pid=1"; return 1; }')
[ "$(rc_of "$out")" = 1 ] && [ ! -e "$W/adm-c.lock" ] && [ "$(staged "$W/adm-c.lock" none)" = 0 ] \
  && ok "L13d (c) an owner line that cannot be made: no lock published, no staging folder left, exit 1" || ko "L13d (c)" "$(tr '\n' '|' <<<"$out" | cut -c1-300) left: $(ls -d "$W"/adm-c.lock* 2>/dev/null | tr '\n' ' ')"
# L13e (2701) the start is read after the name's last «) », and a running holder whose start cannot be read is never taken over
fields() { printf 'S'; for f in $(seq 4 20); do printf ' %s' "$f"; done; printf ' 777 424242 23 24\n'; }
starts=""; for name in 'worker' 'worker name' 'worker) name'; do
  starts="$starts$(printf '12 (%s) %s\n' "$name" "$(fields)" | bash -c 'source "$1/common.sh"; stat_start' _ "$P" 2>/dev/null) "
done
[ "$starts" = "424242 424242 424242 " ] && ok "L13e the start of a stat line is field 22 after the name, whether the name holds a space or «) »" || ko "L13e names" "starts «$starts»"
# a name holding a line break reads one start, the real one; a text cut short, or not of the stat shape, reads none
broken="$(printf '12 (a) 42\nz) %s\n' "$(fields)" | bash -c 'source "$1/common.sh"; stat_start' _ "$P" 2>/dev/null | tr '\n' ' ')"
short="$(printf '12 (worker) 424242\n' | bash -c 'source "$1/common.sh"; stat_start' _ "$P" 2>/dev/null)"
[ "$broken" = "424242 " ] && [ -z "$short" ] && ok "L13e a name holding a line break gives the one real start; a stat text cut short gives none" \
  || ko "L13e shapes" "broken «$broken» short «$short»"
mkdir "$W/adm-blank.lock"; echo "pid=$$ start=" > "$W/adm-blank.lock/owner"
out=$(adm "$W/adm-blank.lock")
mkdir "$W/adm-unread.lock"; echo "pid=$$ start=123" > "$W/adm-unread.lock/owner"
out2=$(adm "$W/adm-unread.lock" 'proc_start() { :; }')
[ "$(rc_of "$out")" = 1 ] && [ "$(cat "$W/adm-blank.lock/owner")" = "pid=$$ start=" ] && [ "$(rc_of "$out2")" = 1 ] && [ "$(cat "$W/adm-unread.lock/owner")" = "pid=$$ start=123" ] \
  && ok "L13e a running holder recorded with a blank start, or whose start cannot be read, keeps its lock: exit 1, its owner unchanged" \
  || ko "L13e running" "blank «$(tr '\n' '|' <<<"$out" | cut -c1-200)» unread «$(tr '\n' '|' <<<"$out2" | cut -c1-200)»"
# L13f a lock that records no pid — no owner file, or an empty one — is never taken over, and no mark is made
mkdir "$W/adm-none.lock" "$W/adm-zero.lock"; : > "$W/adm-zero.lock/owner"
out=$(adm "$W/adm-none.lock"); out2=$(adm "$W/adm-zero.lock")
[ "$(rc_of "$out")" = 1 ] && [ ! -e "$W/adm-none.lock/owner" ] && [ "$(marks "$W/adm-none.lock")" = 0 ] \
  && [ "$(rc_of "$out2")" = 1 ] && [ -f "$W/adm-zero.lock/owner" ] && [ ! -s "$W/adm-zero.lock/owner" ] && [ "$(marks "$W/adm-zero.lock")" = 0 ] \
  && ok "L13f a lock with no owner file, and one with an empty owner, are kept as they are: exit 1, no mark" \
  || ko L13f "none «$(tr '\n' '|' <<<"$out" | cut -c1-200)» zero «$(tr '\n' '|' <<<"$out2" | cut -c1-200)»"
# a gone holder recorded with its pid alone (no start) is a holder all the same: taken over, its claim mark named with an empty start
gone=$(dead); mkdir "$W/adm-pidonly.lock"; echo "pid=$gone" > "$W/adm-pidonly.lock/owner"
out=$(adm "$W/adm-pidonly.lock"); self=$(self_of "$out")
[ "$(rc_of "$out")" = 0 ] && [[ "$(cat "$W/adm-pidonly.lock/owner")" =~ ^pid=${self}\ start=[0-9]+$ ]] && [ -d "$W/adm-pidonly.lock/taken-$gone-" ] \
  && ok "L13f a gone holder recorded as «pid=<id>» alone is taken over: exit 0, the owner the taker's" || ko "L13f pid alone" "«$(tr '\n' '|' <<<"$out" | cut -c1-200)»"
# L13g two takers of one gone holder's lock at once: exactly one holds it, and its claim stays
gone=$(dead); mkdir "$W/adm-two.lock"; echo "pid=$gone start=1" > "$W/adm-two.lock/owner"
adm "$W/adm-two.lock" > "$W/two-a.out" & pa=$!; adm "$W/adm-two.lock" > "$W/two-b.out" & pb=$!
wait $pa; wait $pb
ra=$(rc_of "$(cat "$W/two-a.out")"); rb=$(rc_of "$(cat "$W/two-b.out")")
winner=$([ "$ra" = 0 ] && self_of "$(cat "$W/two-a.out")" || self_of "$(cat "$W/two-b.out")")
[ "$(printf '%s\n' "$ra" "$rb" | sort | tr '\n' ' ')" = "0 1 " ] && [[ "$(cat "$W/adm-two.lock/owner")" =~ ^pid=${winner}\ start=[0-9]+$ ]] && [ -d "$W/adm-two.lock/taken-$gone-1" ] \
  && ok "L13g two takers of one gone holder's lock: one exit 0 and one exit 1, the owner the winner's, its claim mark kept" \
  || ko L13g "a=$ra b=$rb owner «$(cat "$W/adm-two.lock/owner" 2>/dev/null)» marks: $(ls "$W/adm-two.lock" | tr '\n' ' ')"
# then a takeover whose own owner line cannot be made: the gone owner stays byte for byte, nothing of the taker is left; a retry takes it
gone=$(dead); mkdir "$W/adm-half.lock"; echo "pid=$gone start=1" > "$W/adm-half.lock/owner"; echo keep > "$W/adm-half.lock/keep"
before=$(od -c "$W/adm-half.lock/owner")
out=$(adm "$W/adm-half.lock" 'admission_owner_line() { printf "pid=1"; return 1; }')
left_now=$(ls -A "$W/adm-half.lock" | tr '\n' ' '); after=$(od -c "$W/adm-half.lock/owner" 2>/dev/null)
out2=$(adm "$W/adm-half.lock"); self=$(self_of "$out2")
[ "$(rc_of "$out")" = 1 ] && [ "$left_now" = "keep owner " ] && [ "$after" = "$before" ] \
  && [ "$(rc_of "$out2")" = 0 ] && [[ "$(cat "$W/adm-half.lock/owner")" =~ ^pid=${self}\ start=[0-9]+$ ]] && [ "$(cat "$W/adm-half.lock/keep")" = keep ] \
  && ok "L13g a takeover whose owner line cannot be made: exit 1, the gone owner and the other entry as they were, no temporary owner, no mark; a retry takes it over" \
  || ko "L13g half" "first «$(tr '\n' '|' <<<"$out" | cut -c1-200)» left «$left_now» retry «$(tr '\n' '|' <<<"$out2" | cut -c1-200)»"
# L13h a gone holder's lock whose owner is replaced by a live one (a) after the taker read and judged it, (b) after its claim mark
live="pid=$$ start=$(start_of $$)"
for seam in ADMISSION_AFTER_READ ADMISSION_AFTER_MARK; do
  gone=$(dead); L="$W/adm-$seam.lock"; mkdir "$L"; echo "pid=$gone start=1" > "$L/owner"; echo keep > "$L/keep"
  out=$(adm "$L" "replace() { echo \"$live\" > \"\$1/owner\"; }; $seam=replace")
  [ "$(rc_of "$out")" = 1 ] && grep -q "was taken over by another process" <<<"$out" && [ "$(cat "$L/owner")" = "$live" ] && [ "$(cat "$L/keep")" = keep ] && [ "$(marks "$L")" = 0 ] \
    && [ "$(ls -A "$L" | tr '\n' ' ')" = "keep owner " ] \
    && ok "L13h the owner replaced by a live holder's ($seam): exit 1, «was taken over by another process», the live owner and the other entry kept, no mark of the taker left, the lock never moved" \
    || ko "L13h ($seam)" "«$(tr '\n' '|' <<<"$out" | cut -c1-200)» owner «$(cat "$L/owner" 2>/dev/null)» left: $(ls -A "$L" 2>/dev/null | tr '\n' ' ')"
done
# L13h (recycled) the same owner line read again after the mark, but its process now alive (a recycled pid whose start could not be read):
# the re-read owner is judged again and the taker refuses, its mark removed, the owner untouched
gone=$(dead); L="$W/adm-recycled.lock"; mkdir "$L"; echo "pid=$gone start=1" > "$L/owner"
out=$(adm "$L" 'alive_now() { owner_gone() { return 1; }; }; ADMISSION_AFTER_MARK=alive_now')
[ "$(rc_of "$out")" = 1 ] && grep -q "was taken over by another process" <<<"$out" && [ "$(cat "$L/owner")" = "pid=$gone start=1" ] && [ "$(marks "$L")" = 0 ] \
  && ok "L13h the owner read again is the same line but its process alive again: exit 1, «was taken over by another process», the owner untouched, no mark left" \
  || ko "L13h (recycled)" "«$(tr '\n' '|' <<<"$out" | cut -c1-200)» owner «$(cat "$L/owner" 2>/dev/null)» marks $(marks "$L")"
# L13i a winner killed after its claim mark: the next taker finds the mark and takes nothing; the lock is a person's to remove
gone=$(dead); mkdir -p "$W/adm-killed.lock/taken-$gone-1"; echo "pid=$gone start=1" > "$W/adm-killed.lock/owner"
out=$(adm "$W/adm-killed.lock")
[ "$(rc_of "$out")" = 1 ] && grep -q "was taken over by another process" <<<"$out" && [ "$(cat "$W/adm-killed.lock/owner")" = "pid=$gone start=1" ] && [ -d "$W/adm-killed.lock/taken-$gone-1" ] \
  && ok "L13i a lock that already holds its gone owner's claim mark: exit 1, the mark, the owner and the lock unchanged" || ko L13i "«$(tr '\n' '|' <<<"$out" | cut -c1-300)»"
exit $failed

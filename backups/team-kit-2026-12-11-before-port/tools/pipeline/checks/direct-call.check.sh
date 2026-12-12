#!/bin/bash
# Lane 202 check of tools/pipeline/direct_call.py: bash direct-call.check.sh <tree>
# D1–D7 run the script itself against a local port that refuses (env.check.sh), D7 with the mocked transport; M1–M6 (direct-call-mock.check.py) run its main()
# with a mocked transport — no listener, no network. One line per case, PASS or FAIL; exit 1 when any fails.
R="$(cd "$1" && pwd)"; source "$(dirname "$0")/env.check.sh"
D="$R/tools/pipeline/direct_call.py"; W="${PIPELINE_WORK:?PIPELINE_WORK is not set}/checks-work/direct-call"; rm -rf "$W"; mkdir -p "$W"
failed=0; ALL=""
ok() { echo "PASS $1"; }; ko() { echo "FAIL $1 — $2"; failed=1; }
# call [VAR=value …] -- <arguments of direct_call.py>: runs it, keeps the exit code, stdout and stderr
call() {
  local -a pre=(); while [ "$1" != -- ]; do pre+=("$1"); shift; done; shift
  OUT=$(env "${pre[@]}" "$REAL_PYTHON" "$D" "$@" 2> "$W/err.txt"); RC=$?
  ERR=$(tr -d '\r' < "$W/err.txt"); ALL="$ALL"$'\n'"$OUT"$'\n'"$ERR"
}
printf 'prompt' > "$W/p.md"; printf 'file' > "$W/f.md"
# The composed message is: prompt + "\n\n=== <name> ===\n" + file + "\n\nRespond in English. Output only your findings." (step 1g)
"$REAL_PYTHON" -I -c "
import sys
w = sys.argv[1]
tail = '\n\nRespond in English. Output only your findings.'
for n in (24000, 24001):
    head = 'prompt' + '\n\n=== big%d.md ===\n' % n
    open('%s/big%d.md' % (w, n), 'w', encoding='utf-8', newline='').write('x' * (n - len(head) - len(tail)))
" "$W"

call -- groq some/model "$W/p.md" "$W/f.md"
[ $RC = 1 ] && [ -z "$OUT" ] && [ "$(grep -c . <<<"$ERR")" = 1 ] && grep -q 'failed after' <<<"$ERR" && ok "D1 a refused port: exit 1, one stderr line «failed after», empty stdout" || ko D1 "exit $RC, stdout «$OUT», stderr «$ERR»"

call -- openrouter some/model "$W/p.md" "$W/f.md"
[ $RC = 2 ] && [ -z "$OUT" ] && grep -qi 'usage' <<<"$ERR" && ok "D2 provider openrouter is unknown: exit 2, the usage text, nothing sent" || ko D2 "exit $RC, stderr «$(head -2 <<<"$ERR")»"

call -- groq openai/gpt-oss-120b "$W/p.md" "$W/big24001.md"; rc1=$RC; e1="$ERR"
call -- groq openai/gpt-oss-120b "$W/p.md" "$W/big24000.md"; rc2=$RC; e2="$ERR"
[ $rc1 = 2 ] && grep -qi 'too long' <<<"$e1" && grep -q '24001' <<<"$e1" && grep -q '24000' <<<"$e1" && [ $rc2 = 1 ] && grep -q 'failed after' <<<"$e2" \
  && ok "D3 groq: 24,001 characters → exit 2, too long, not asked; exactly 24,000 → sent (and refused by the port, exit 1)" || ko D3 "24001: exit $rc1 «$e1»; 24000: exit $rc2 «$e2»"

call -u GROQ_API_KEY -- groq some/model "$W/p.md" "$W/f.md"
[ $RC = 2 ] && [ "$ERR" = "NO KEY: GROQ_API_KEY is not set — groq is not asked" ] && ok "D4 the override set and the key unset in the process: exit 2, NO KEY (the user's variables are not read)" || ko D4 "exit $RC, stderr «$ERR»"

call GROQ_API_URL=http://example.invalid/v1 -- groq some/model "$W/p.md" "$W/f.md"
[ $RC = 2 ] && [ "$ERR" = "REFUSED: GROQ_API_URL is not a local address" ] && ok "D5 an override naming another host: exit 2, REFUSED" || ko D5 "exit $RC, stderr «$ERR»"

if [ -f "$D" ] && ! grep -q 'dummy' <<<"$ALL"; then ok "D6 no line of any output holds the key's value"; else ko D6 "$([ -f "$D" ] && grep -m1 'dummy' <<<"$ALL" || echo 'the script does not exist')"; fi

# D7 NVIDIA build left the kit on 2026-10-21: provider nvidia is an unknown provider — run over the mocked transport,
# which records every request it is asked for
seven=$("$REAL_PYTHON" -I -c "
import sys; sys.dont_write_bytecode = True; sys.path.insert(0, sys.argv[1])
from mock_transport import run
code, out, err, requests, sleeps = run(sys.argv[2], [], provider='nvidia')
print(code, len(requests), len(out)); print(err.strip())
" "$HERE" "$D" 2>&1 | tr -d '\r')
[ "$(head -1 <<<"$seven")" = "2 0 0" ] && [ "$(sed -n 2p <<<"$seven")" = "usage: python direct_call.py <groq> <model> <prompt file> <file> [more files]" ] && [ "$(grep -c . <<<"$seven")" = 2 ] \
  && ok "D7 provider nvidia (left the kit, LL258): exit 2, the unknown provider's usage line, no request sent" || ko D7 "$(tr '\n' '|' <<<"$seven")"

"$REAL_PYTHON" -I "$HERE/direct-call-mock.check.py" "$D" || failed=1
exit $failed

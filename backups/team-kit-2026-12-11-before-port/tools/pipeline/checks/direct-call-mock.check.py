# Lane 202's check of tools/pipeline/direct_call.py with a mocked transport: python -I direct-call-mock.check.py <path to direct_call.py>
# main() runs in this process with urllib's urlopen and time.sleep replaced (mock_transport.py) — no listener, no network, no real wait.
# M1 a 429 that names billing is terminal (amendment H8, Codex's case) · M2 any other 429 waits what its body asks and is asked
# again (Lane 206: the body's 12 s, where Lane 202 waited a fixed 30 s) · M3 thinking text alone is an empty answer (H9) ·
# M4 a provider's error text is masked (H10) · M5 «balance» is terminal too · M6 what the request carries.
# One line per case, PASS or FAIL; exit 1 when any fails. The cases of a 429's reading are rate-refusal.check.py's.
import json, os, re, sys

sys.stdout.reconfigure(encoding="utf-8")
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mock_transport import ADDRESS, KEY, Stream, lines, refusal, run as run_main

path = sys.argv[1]
failed = 0


def report(name, ok, detail=""):
    global failed
    failed += not ok
    print(f"{'PASS' if ok else 'FAIL'} {name}" + ("" if ok else f" — {detail}"))


if not os.path.isfile(path):
    for name in ("M1", "M2", "M3", "M4", "M5", "M6"):
        report(name, False, "the script does not exist")
    sys.exit(1)

run = lambda replies, **how: run_main(path, replies, **how)

code, out, err, requests, sleeps = run([refusal(429, '{"error":{"message":"You exceeded your current quota","code":"insufficient_quota"}}')])
report("M1 a 429 naming insufficient_quota: exit 1, exactly one request, no wait, empty stdout, one stderr line",
       code == 1 and len(requests) == 1 and sleeps == [] and out == "" and len(lines(err)) == 1 and "HTTP 429" in err,
       f"exit {code}, {len(requests)} request(s), sleeps {sleeps}, stdout {out!r}, stderr {err!r}")

code, out, err, requests, sleeps = run([refusal(429, '{"error":{"message":"Rate limit reached, try again in 12s"}}'), Stream({"content": "one "}, {"content": "finding"})])
report("M2 any other 429: one wait of the 12 s its body asks, asked again, the answer under its header line",
       code == 0 and len(requests) == 2 and sleeps == [12] and re.fullmatch(r"\(answered by some/model on groq, \d+ characters sent, \d+s\)\none finding\n", out) is not None and err == "",
       f"exit {code}, {len(requests)} request(s), sleeps {sleeps}, stdout {out!r}, stderr {err!r}")

code, out, err, requests, sleeps = run([Stream({"reasoning_content": "thinking about it"}, {"reasoning": "more thinking"}, {"content": ""})])
report("M3 thinking text and no content: an empty answer, exit 1, nothing on stdout",
       code == 1 and out == "" and "an empty answer" in err and "thinking" not in err and len(requests) == 1,
       f"exit {code}, stdout {out!r}, stderr {err!r}")

uuid, account = "11111111-2222-3333-4444-555555555555", "abcdefghijklmnopqrstuvwxyz0123456789ABCDEFG"
code, out, err, requests, sleeps = run([refusal(404, json.dumps({"detail": f"Function '{uuid}': Not found for account '{account}' with {KEY} " + "padding " * 60}))])
text = err.split(" — HTTP 404 ", 1)[1].rstrip("\r\n") if " — HTTP 404 " in err else ""   # the provider's own words, after the status
report("M4 a provider's error text: the key, a UUID and a long identifier are masked, the text is at most 160 characters",
       code == 1 and "<id>" in err and "<key>" in err and uuid not in err and account not in err and KEY not in err and 0 < len(text) <= 160 and len(lines(err)) == 1,
       f"exit {code}, text of {len(text)} characters, stderr {err!r}")

code, out, err, requests, sleeps = run([refusal(429, "Insufficient Balance or no resource package. Please recharge")])
report("M5 a 429 naming balance (any case): terminal, one request, no wait",
       code == 1 and len(requests) == 1 and sleeps == [] and out == "",
       f"exit {code}, {len(requests)} request(s), sleeps {sleeps}")

code, out, err, requests, sleeps = run([Stream({"content": "ok"})], effort="high")
body = json.loads(requests[0].data) if requests else {}
code2, out2, err2, requests2, sleeps2 = run([Stream({"content": "ok"})])
body2 = json.loads(requests2[0].data) if requests2 else {}
message = (body.get("messages") or [{}])[0].get("content", "")
report("M6 the request: the key in the header only, the effort only when set, the message, temperature 0.2, 16000 tokens, streamed",
       code == 0 and code2 == 0 and requests[0].get_header("Authorization") == f"Bearer {KEY}" and KEY not in requests[0].data.decode() and KEY not in requests[0].full_url
       and body.get("reasoning_effort") == "high" and "reasoning_effort" not in body2 and body.get("model") == "some/model"
       and message == "the prompt\n\n=== f.md ===\nthe file\n\nRespond in English. Output only your findings."
       and body.get("temperature") == 0.2 and body.get("max_tokens") == 16000 and body.get("stream") is True
       and requests[0].full_url == ADDRESS and set(body) == {"model", "messages", "temperature", "max_tokens", "stream", "reasoning_effort"},
       f"exit {code}/{code2}, body keys {sorted(body)}, effort {body.get('reasoning_effort')!r}/{body2.get('reasoning_effort')!r}, message {message!r}, stderr {err!r}{err2!r}")

sys.exit(1 if failed else 0)

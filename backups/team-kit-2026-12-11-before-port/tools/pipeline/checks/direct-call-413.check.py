# The kit's check of a refusal for size: python -I direct-call-413.check.py <tools/pipeline folder>
# Groq refused GPT-OSS 120B with HTTP 413 «Request too large … tokens per minute (TPM): Limit 8000» for a message under the kit's
# 24,000-character guard. S1–S4 run direct_call.py's main() with the mocked transport (mock_transport.py) — no listener, no
# network, no real wait: a 413 whose body says «Request too large» or «tokens per minute» exits 2 with one stderr line
# «too large for groq[: Limit <n>][, Requested <n>]» and neither sentinel of the body (the organisation, the key) anywhere.
# S5 and S6 hold every other refusal to the baseline kit's exit, stdout and stderr, recorded from it before the change
# (2026-10-17) — the seconds of «failed after <n>s» read as <n>, the only part that is the clock's. S7–S9 run seats.sh's
# ask_direct offline, in a scratch kit whose direct_call.py is a stand-in: a refusal for size and the 24,000-character guard are
# not-asked(over the provider's limit: <its line>), and every other exit 2 keeps its own line. One line per case, PASS or FAIL;
# exit 1 when any fails.
import json, os, re, shutil, subprocess, sys, tempfile

sys.stdout.reconfigure(encoding="utf-8")
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mock_transport import refusal, run as run_main

pipe = sys.argv[1]
path = os.path.join(pipe, "direct_call.py")
SENTINELS = ("org_TEST_ONLY", "KEY_TEST_ONLY")
failed = 0


def report(name, ok, detail=""):
    global failed
    failed += not ok
    print(f"{'PASS' if ok else 'FAIL'} {name}" + ("" if ok else f" — {detail}"))


def groq_body(message, kind="tokens"):
    """Groq's refusal as it answers one: the message under error, with its type and code."""
    return json.dumps({"error": {"message": message, "type": kind, "code": "rate_limit_exceeded"}})


def run(code, body):
    try:
        return run_main(path, [refusal(code, body)])
    except Exception as e:   # a script that cannot even be loaded fails every case, with the reason
        return None, "", f"{type(e).__name__}: {e}", [], []


def clean(text):
    return not any(s in text for s in SENTINELS)


BODY_A = groq_body("Request too large for model openai/gpt-oss-120b on tokens per minute (TPM): Limit 8000, Requested 9000; organization org_TEST_ONLY; key KEY_TEST_ONLY")
SIZE_CASES = (
    ("S1 a Groq 413 «Request too large … tokens per minute (TPM): Limit 8000, Requested 9000»", BODY_A, "too large for groq: Limit 8000, Requested 9000"),
    ("S2 a Groq 413 «Request too large» naming no number", groq_body("Request too large; organization org_TEST_ONLY; key KEY_TEST_ONLY"), "too large for groq"),
    ("S3 a Groq 413 «Request too large» naming only Requested 9000", groq_body("Request too large; Requested 9000; organization org_TEST_ONLY; key KEY_TEST_ONLY"), "too large for groq: Requested 9000"),
    ("S4 a Groq 413 «tokens per minute (TPM): Limit 8000» alone", groq_body("tokens per minute (TPM): Limit 8000; organization org_TEST_ONLY; key KEY_TEST_ONLY"), "too large for groq: Limit 8000"),
)
for name, body, line in SIZE_CASES:
    code, out, err, requests, sleeps = run(413, body)
    report(f"{name}: exit 2, stdout empty, stderr exactly «{line}», no sentinel, one request, no wait",
           code == 2 and out == "" and err == line + "\n" and clean(out + err) and len(requests) == 1 and sleeps == [],
           f"exit {code}, stdout {out!r}, stderr {err!r}, {len(requests)} request(s), sleeps {sleeps}")

# What the baseline kit printed for each stub (exit, stdout, stderr, requests, sleeps), recorded before the change.
CUT = '{"error": {"message": "Request too large for model openai/gpt-oss-120b on tokens per minute (TPM): Limit 8000, Requested 9000; organization org_TEST_ONLY; key K'
BASELINE = {
    413: (1, "", 'groq some/model failed after <n>s — HTTP 413 {"error": {"message": "Unrelated fixture error", "type": "<id>"}}\n', 1, []),
    400: (1, "", f"groq some/model failed after <n>s — HTTP 400 {CUT}\n", 1, []),
    401: (1, "", f"groq some/model failed after <n>s — HTTP 401 {CUT}\n", 1, []),
    429: (1, "", "groq some/model failed after <n>s — RuntimeError: the check allows no further request\n", 2, [30]),
    500: (1, "", f"groq some/model failed after <n>s — HTTP 500 {CUT}\n", 1, []),
    503: (1, "", f"groq some/model failed after <n>s — HTTP 503 {CUT}\n", 1, []),
}
seconds = lambda text: re.sub(r"failed after \d+s", "failed after <n>s", text)


def as_baseline(code, body):
    got_code, out, err, requests, sleeps = run(code, body)
    return (got_code, seconds(out), seconds(err), len(requests), sleeps)


got = as_baseline(413, json.dumps({"error": {"message": "Unrelated fixture error", "type": "invalid_request_error"}}))
report("S5 a 413 whose body names neither «Request too large» nor «tokens per minute»: the baseline's exit, stdout and stderr", got == BASELINE[413], f"got {got!r}")

bad = [f"{c}: {got!r}" for c, got in ((c, as_baseline(c, BODY_A)) for c in (400, 401, 429, 500, 503)) if got != BASELINE[c]]
report("S6 400, 401, 429, 500 and 503 with S1's body: each the baseline's exit, stdout and stderr", not bad, "; ".join(bad))

# ---- seats.sh's ask_direct, offline: a scratch kit whose direct_call.py prints STUB_LINE on stderr and exits STUB_EXIT
bash = shutil.which("bash")
STAND_IN = 'import os, sys\nsys.stderr.reconfigure(encoding="utf-8")\nsys.stderr.write(os.environ["STUB_LINE"] + "\\n")\nsys.exit(int(os.environ["STUB_EXIT"]))\n'


def seat_of(exit_code, line):
    """ask_direct for gpt-oss against the stand-in, then the seat's line; returns (the SEAT line, the answer file is left)."""
    with tempfile.TemporaryDirectory() as d:
        kit, case = os.path.join(d, "tools", "pipeline"), os.path.join(d, "case")
        os.makedirs(kit); os.makedirs(case)
        for name in ("common.sh", "seats.sh"): shutil.copy(os.path.join(pipe, name), kit)
        open(os.path.join(kit, "direct_call.py"), "w", encoding="utf-8").write(STAND_IN)
        for name in ("PROMPT_ARGUE.md", "SPEC.md"): open(os.path.join(case, name), "w", encoding="utf-8").write("text")
        script = 'source "$1/common.sh" && source "$1/seats.sh" && cd "$2" && ask_direct gpt-oss ./ARGUE-gpt-oss.md groq openai/gpt-oss-120b high ./PROMPT_ARGUE.md ./SPEC.md; seat_line argue gpt-oss'
        done = subprocess.run([bash, "-c", script, "_", kit.replace("\\", "/"), case.replace("\\", "/")], capture_output=True, text=True, encoding="utf-8",
                              env={**os.environ, "STUB_LINE": line, "STUB_EXIT": str(exit_code)})
        return done.stdout.replace("\r", "").strip(), os.path.exists(os.path.join(case, "ARGUE-gpt-oss.md"))


SEAT_CASES = (
    ("S7 a refusal for size (exit 2, «too large for groq: Limit 8000, Requested 9000»)", 2, "too large for groq: Limit 8000, Requested 9000",
     "SEAT argue answered=0 asked=0 :: gpt-oss=not-asked(over the provider's limit: too large for groq: Limit 8000, Requested 9000)"),
    ("S8 the 24,000-character guard (exit 2, «too long: 30000 characters, limit 24000»)", 2, "too long: 30000 characters, limit 24000",
     "SEAT argue answered=0 asked=0 :: gpt-oss=not-asked(over the provider's limit: too long: 30000 characters, limit 24000)"),
    ("S9 any other exit 2 keeps its own line (NO KEY)", 2, "NO KEY: GROQ_API_KEY is not set — groq is not asked",
     "SEAT argue answered=0 asked=0 :: gpt-oss=not-asked(NO KEY: GROQ_API_KEY is not set — groq is not asked)"),
)
for name, exit_code, line, want in SEAT_CASES:
    if not bash:
        report(name, False, "no bash on PATH"); continue
    seat, left = seat_of(exit_code, line)
    report(f"{name}: the seat records «{want.split(' :: ', 1)[1]}», no answer file", seat == want and not left, f"seat «{seat}», answer file left: {left}")

sys.exit(1 if failed else 0)

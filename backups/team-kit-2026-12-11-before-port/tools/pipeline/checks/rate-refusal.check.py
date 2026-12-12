# The kit's check of how tools/pipeline/direct_call.py reads a 429: python -I rate-refusal.check.py <path to direct_call.py>
# main() runs with the mocked transport (mock_transport.py) — no listener, no network, no real wait. The body of R1, R11 and R13
# is fixtures/groq-429-rate.json: Groq's ordinary rate refusal as read on 2026-10-10, the organisation's id masked.
# R1–R16, R19 through main(); R17 calls refusal_of itself; R18 reads every case's output; R-CLI1–R-CLI10 run the script's
# `refusal <file>` mode as a command on scratch files — how verify-sol.sh's SEAT line learns Codex refused for its account. One line per
# case, PASS or FAIL; exit 1 when any fails.
import json, os, subprocess, sys, tempfile

sys.stdout.reconfigure(encoding="utf-8")
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from mock_transport import KEY, Stream, lines, load, refusal, run as run_main

path = sys.argv[1]
failed = 0
outputs = []   # every case's stdout and stderr, for R18


def report(name, ok, detail=""):
    global failed
    failed += not ok
    print(f"{'PASS' if ok else 'FAIL'} {name}" + ("" if ok else f" — {detail}"))


def run(replies):
    try:
        got = run_main(path, replies)
    except Exception as e:   # a script that cannot even be loaded fails every case, with the reason
        got = (None, "", f"{type(e).__name__}: {e}", [], [])
    outputs.append((got[1], got[2]))
    return got


def said(got):
    code, out, err, requests, sleeps = got
    return f"exit {code}, {len(requests)} request(s), waits {sleeps}, stdout {out[:60]!r}, stderr {err[:260]!r}"


def retried(got, waits, requests):
    """Asked again after exactly these waits, and answered."""
    return got[0] == 0 and len(got[3]) == requests and got[4] == waits and got[1].endswith("\nan answer\n") and got[2] == ""


def terminal(got):
    """Ended at once: one request, no wait, nothing on stdout, one line on stderr."""
    return got[0] == 1 and len(got[3]) == 1 and got[4] == [] and got[1] == "" and len(lines(got[2])) == 1 and "HTTP " in got[2]


answer = lambda: Stream({"content": "an "}, {"content": "answer"})
body = lambda **error: json.dumps({"error": error})
GROQ = open(os.path.join(HERE, "fixtures", "groq-429-rate.json"), encoding="utf-8").read().rstrip("\n")

got = run([refusal(429, GROQ), answer()])
report("R1 Groq's rate refusal as read live (the word «billing» only inside its link): one wait of 17 s, asked again, answered", retried(got, [17], 2), said(got))

got = run([refusal(429, body(message="You exceeded your current quota, please check your plan.", type="insufficient_quota", code="insufficient_quota"))])
report("R2 code and type insufficient_quota: terminal — exit 1, one request, no wait, empty stdout, one stderr line", terminal(got), said(got))

got = run([refusal(429, body(message="Rate limit reached. Check your billing plan for higher limits.", type="requests", code="rate_limit_exceeded")), answer()])
report("R3 code rate_limit_exceeded with the word «billing» in the message, outside any link: the code wins — one wait of 30 s, asked again", retried(got, [30], 2), said(got))

got = run([refusal(429, body(message="You have reached your limit.", type="tokens", code="billing_hard_limit_reached"))])
report("R4 type tokens beside code billing_hard_limit_reached: payment is read first — terminal, one request", terminal(got), said(got))

got = run([refusal(429, "Too many requests. Please try again in 5s. More at https://provider.invalid/settings/billing or www.provider.invalid/credit today."), answer()])
report("R5 plain text, its only billing words inside two links, «try again in 5s»: one wait of 5 s, asked again", retried(got, [5], 2), said(got))

got = run([refusal(429, "Insufficient Balance or no resource package. Please recharge")])
report("R6 plain text naming the balance: terminal, one request", terminal(got), said(got))

got = run([refusal(429, body(message="Rate limit reached. Please try again in 1m26.4s.", type="tokens", code="rate_limit_exceeded")), answer()])
report("R7 «try again in 1m26.4s»: one wait of 87 s", retried(got, [87], 2), said(got))

got = run([refusal(429, body(message="Rate limit reached. Please try again in 716ms.", type="requests", code="rate_limit_exceeded")), answer()])
report("R8 «try again in 716ms»: one wait of 1 s (never under one)", retried(got, [1], 2), said(got))

NO_PHRASE = body(message="Rate limit reached for requests.", type="requests", code="rate_limit_exceeded")
got = run([refusal(429, NO_PHRASE, {"Retry-After": "17"}), answer()])
report("R9 no phrase in the body, a Retry-After header of 17: one wait of 17 s", retried(got, [17], 2), said(got))

got = run([refusal(429, NO_PHRASE), answer()])
report("R10 no phrase and no header: one wait of 30 s, the fallback", retried(got, [30], 2), said(got))

got = run([refusal(429, GROQ, {"Retry-After": "40"}), answer()])
report("R11 Groq's body (16.8375s) with a Retry-After header of 40: the body's phrase comes first — one wait of 17 s", retried(got, [17], 2), said(got))

asks = lambda seconds: body(message=f"Rate limit reached. Please try again in {seconds}s.", type="tokens", code="rate_limit_exceeded")
got, got599 = run([refusal(429, asks(600))]), run([refusal(429, asks(599)), answer()])
report("R12 a wait that would end at the 600 s cap: ended at once, one request, the line says «asks 600s»; 599 s is waited and answered",
       terminal(got) and "asks 600s" in got[2] and "cap left" in got[2] and retried(got599, [599], 2), said(got) + " | 599: " + said(got599))

got = run([refusal(429, GROQ), refusal(429, GROQ), answer()])
report("R13 Groq's rate refusal twice, then an answer: three requests, waits of 17 s and 17 s", retried(got, [17, 17], 3), said(got))

got = run([refusal(429, asks(1)) for _ in range(20)])
report("R14 twenty rate refusals of 1 s: exit 1 after exactly 20 requests and 19 waits, the line says «after 20 requests»",
       got[0] == 1 and len(got[3]) == 20 and got[4] == [1] * 19 and got[1] == "" and len(lines(got[2])) == 1 and "after 20 requests" in got[2], said(got))

got = run([refusal(500, body(message="Internal error", type="requests", code="rate_limit_exceeded"))])
report("R15 a 500 whose body says rate_limit_exceeded: not a 429 — terminal, one request", terminal(got) and "HTTP 500" in got[2], said(got))

got = run([refusal(429, ""), answer()])
report("R16 a 429 with an empty body: one wait of 30 s, asked again", retried(got, [30], 2), said(got))


class OnlyGet:
    """A headers object that has .get and nothing else."""
    def get(self, name, default=None): return default


try:
    refusal_of = load(path).refusal_of
    pairs = [refusal_of(GROQ, headers) for headers in (None, {}, {"Retry-After": "40"}, OnlyGet())]
    payment = refusal_of(body(message="x", code="insufficient_quota"), None)
    detail = f"{pairs}, payment {payment}"
    ok = pairs == [("rate", 17)] * 4 and payment == ("payment", None)
except Exception as e:
    ok, detail = False, f"{type(e).__name__}: {e}"
report("R17 refusal_of itself, headers None, a dict, a dict with the header and an object with only .get: («rate», 17) each time; a payment code gives («payment», None)", ok, detail)

got = run([refusal(402, body(message="Payment required", type="requests", code="rate_limit_exceeded"))])
report("R19 a 402 whose body carries a rate code: the status is payment's — terminal, one request", terminal(got) and "HTTP 402" in got[2], said(got))

def refusal_cli(*file_lines):
    """`python -I direct_call.py refusal <file>` on a scratch file of these lines: (exit code, stdout, stderr)."""
    with tempfile.TemporaryDirectory() as folder:
        scratch = os.path.join(folder, "codex.log")
        with open(scratch, "w", encoding="utf-8", newline="\n") as handle: handle.write("".join(line + "\n" for line in file_lines))
        return cli_run(scratch)


def cli_run(scratch):
    done = subprocess.run([sys.executable, "-I", path, "refusal", scratch], capture_output=True, text=True, encoding="utf-8")
    return done.returncode, done.stdout.rstrip("\n"), done.stderr


def cli_refused(file_lines, expected):
    """True when the mode printed exactly `expected` (exit 0), or, for None, nothing (exit 1)."""
    code, out, err = refusal_cli(*file_lines)
    return (code == 0 and out == expected) if expected is not None else (code == 1 and out == ""), f"exit {code}, stdout {out[:80]!r}, stderr {err[:80]!r}"


QUOTA = "ERROR: You exceeded your current quota, please check your plan and billing details"
ok, detail = cli_refused(["starting", QUOTA], QUOTA)
report("R-CLI1 the log's last line is an account refusal: exit 0 and that line", ok, detail)

ok, detail = cli_refused([f"line {n}" for n in range(5)], None)
report("R-CLI2 a 5-line log with no refusal word: exit 1, nothing printed", ok, detail)

ok, detail = cli_refused(["see https://example.invalid/insufficient_quota"], None)
report("R-CLI3 the refusal words only inside a link: exit 1, nothing printed", ok, detail)

long_line = "ERROR: insufficient balance " + "x" * 380
code, out, err = refusal_cli(long_line)
report("R-CLI4 a refusal line of 408 characters: exit 0, 160 characters, starting with the line's words",
       code == 0 and len(out) == 160 and out.startswith("ERROR: insufficient balance"), f"exit {code}, {len(out)} characters")

code, out, err = cli_run(os.path.join(tempfile.gettempdir(), "no-such-folder-2001", "codex.log"))
report("R-CLI5 a path that does not exist: exit 2, one line on stderr, nothing on stdout", code == 2 and err.count("\n") == 1 and out == "", f"exit {code}, stderr {err[:120]!r}")

cases = [(["ERROR: account quota exhausted"], "ERROR: account quota exhausted"), (["ERROR: load balancer unavailable"], None),
         (["ERROR: rate limit exceeded, retry in 30 seconds"], None)]
bad = [(c, cli_refused(*c)[1]) for c in cases if not cli_refused(*c)[0]]
report("R-CLI6 «quota exhausted» is a refusal; a load balancer and a rate limit are not", not bad, f"{bad}")

cases = [(["ERROR: connection reset (credit balance is positive)"], None), (["ERROR: connection reset (billing limit not reached)"], None),
         (["ERROR: billing hard limit reached"], "ERROR: billing hard limit reached"), (["ERROR: exceeded your billing limit"], "ERROR: exceeded your billing limit")]
bad = [(c, cli_refused(*c)[1]) for c in cases if not cli_refused(*c)[0]]
report("R-CLI7 a positive credit balance and a billing limit not reached are no refusal; a billing limit reached or exceeded is", not bad, f"{bad}")

cases = [(["ERROR: requests per minute quota exceeded"], None), (["ERROR: you exceeded your current quota of 100 tokens per minute"], None),
         (["ERROR: insufficient_quota (retry in 30 seconds)"], "ERROR: insufficient_quota (retry in 30 seconds)")]
bad = [(c, cli_refused(*c)[1]) for c in cases if not cli_refused(*c)[0]]
report("R-CLI8 a generic quota phrase on a rate limit's line is no refusal; insufficient_quota is, whatever else the line says", not bad, f"{bad}")

filler = lambda *hits: [hits_by_line.get(n, f"filler {n}") for n in range(1, 26) for hits_by_line in [dict(hits)]]
six = "ERROR: insufficient balance at line 6"
cases = [(filler((5, "ERROR: insufficient balance at line 5"), (6, six)), six), (filler((5, "ERROR: insufficient balance at line 5")), None),
         (filler((6, six), (24, "ERROR: insufficient balance at line 24")), "ERROR: insufficient balance at line 24")]
bad = [(i, cli_refused(*c)[1]) for i, c in enumerate(cases) if not cli_refused(*c)[0]]
report("R-CLI9 of a 25-line log only the last 20 lines are read, and the last matching line wins", not bad, f"{bad}")

# A log's line ends at its newline only: a vertical tab or a line separator inside a record neither splits it nor reaches the output
cases = [(["ERROR: requests per minute\x0bquota exceeded"], None),
         (["ERROR: insufficient balance"] + [f"filler {n} more" for n in range(2, 21)], "ERROR: insufficient balance"),
         (["ERROR: insufficient balance on the account"], "ERROR: insufficient balance on the account")]
bad = [(i, cli_refused(*c)[1]) for i, c in enumerate(cases) if not cli_refused(*c)[0]]
report("R-CLI10 a line is what ends at a newline: a rate hint after a vertical tab still counts, a 20-line log with line separators inside its lines keeps its first line in the window, and a separator inside the refusal is printed as a space", not bad, f"{bad}")

# A carriage return is no newline either: the file is read untranslated, and Windows' own «\r\n» still ends one line
cases = [(["ERROR: requests per minute\rquota exceeded"], None),
         (["ERROR: insufficient balance"] + [f"filler {n}\rmore" for n in range(2, 21)], "ERROR: insufficient balance"),
         (["ERROR: insufficient\rbalance"], "ERROR: insufficient balance"), (["ERROR: insufficient balance\r"], "ERROR: insufficient balance")]
bad = [(i, cli_refused(*c)[1]) for i, c in enumerate(cases) if not cli_refused(*c)[0]]
report("R-CLI11 a carriage return inside a record splits nothing: a rate hint after it still counts, a 20-line log with one in each line keeps its first line in the window, one inside the refusal is printed as a space, and a «\\r\\n» line is read without it", not bad, f"{bad}")

leaks = [o for o in outputs if KEY in o[0] or KEY in o[1]]
many = [o[1] for o in outputs if len(lines(o[1])) > 1]
report("R18 no output of any case holds the key's value, and every stderr text is at most one line", not leaks and not many and len(outputs) >= 18,
       f"{len(leaks)} output(s) hold the key, {len(many)} stderr text(s) of several lines: {many[:1]!r}")

sys.exit(1 if failed else 0)

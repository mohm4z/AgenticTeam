"""direct_call.py <provider> <model> <prompt file> <file> [more files] > ANSWER.md — stages «argue» and «hunt»: one direct call to
a free model that holds a review seat (CLAUDE.md «Claude decides and verifies every other model», the review seats). Run by
seats.sh (ask_direct) for argue-free.sh and hunt-free.sh; by hand only on files that passed the boundary the same way.

Provider: groq (Groq's free plan, key GROQ_API_KEY, a message of at most 24,000 characters). The model reads no files: the
prompt file and each file under «=== <name> ===» go in one message, and only what the boundary allows goes in them. The key
is read from the process, else from the user's own variables (a session opened before the key was set), and goes only into
the request header: never printed, never logged, and an echo of it in a provider's error text is replaced, as is every long
identifier there.

Environment: DIRECT_CALL_EFFORT (sent as reasoning_effort when set), DIRECT_CALL_IDLE_SECONDS (the longest silence allowed on
the stream, 180); GROQ_API_URL — an address override for the kit's checks: local hosts only, and while it is set the key
is read from the process alone.

Exit 0: answered — the line «(answered by <model> on <provider>, <n> characters sent, <s>s)», then the answer; only the
answer's content counts, thinking text alone is an empty answer and is never written. Exit 1: asked and failed — one line on
stderr (an HTTP status, a time-out, an empty answer). Exit 2: not asked — nothing was sent (usage, an unknown provider, a
refused override, no key, a message over the provider's limit: it is never cut). A 413 whose body says «Request too large» or
«tokens per minute» is the provider's own refusal for size (LL252: Groq's free plan counts 8,000 tokens a minute, under the
24,000-character guard): exit 2 too — refused unread, so not asked — its one stderr line «too large for <provider>», then «: Limit <n>» and «, Requested <n>»
when the body names them — those numbers only, never the body's other words.

A 429 is read from the provider's own code first — the body's `code` or `type` — and only when neither names a kind from its
words, every link removed first (LL222: Groq's ordinary rate refusal carries the word «billing» inside its upgrade link). A
refusal that names payment is never asked twice. A rate refusal waits what the provider asks — the body's «try again in …»,
else the Retry-After header, else 30 s — and is asked again, inside the 600 s cap: a wait that would end at or past the cap
ends the call at once, and so does the 20th refusal.
"""
import json, math, os, re, sys, time, urllib.error, urllib.parse, urllib.request

PROVIDERS = {   # name: (address, the key's variable, the address override's variable, the longest message it takes)
    "groq": ("https://api.groq.com/openai/v1/chat/completions", "GROQ_API_KEY", "GROQ_API_URL", 24_000),
}
CAP_SECONDS = 600
RATE_WAIT_SECONDS = 30   # the wait of a rate refusal that names none
MAX_REQUESTS = 20   # a rate refusal is asked again at most this often, however short the wait the provider names
LOCAL_HOSTS = ("127.0.0.1", "localhost")
PAYMENT_CODE = re.compile(r"insufficient_quota|billing.*")   # a provider's own code or type that names payment, whole and lower-cased
RATE_CODES = ("rate_limit_exceeded", "tokens", "requests")   # a provider's own code or type that names rate
BILLING = re.compile(r"payment|balance|billing|credit|insufficient_quota", re.IGNORECASE)   # a 429 with no code whose words name one is not a rate refusal
LINK = re.compile(r"(?:https?://|www\.)\S*", re.IGNORECASE)   # never read for those words: an upgrade link names billing in every refusal
# Codex's own log (the `refusal` mode, Azure 2001): an explicit refusal of the account, never a bare word — «balance» alone is also a load balancer.
GENERIC_QUOTA_WORDS = r"\bquota (?:exhausted|exceeded)\b|\bexceeded your (?:current )?quota\b"   # a rate limit says these too
GENERIC_QUOTA = re.compile(GENERIC_QUOTA_WORDS, re.IGNORECASE)
ACCOUNT_REFUSAL = re.compile(r"\binsufficient_quota\b|\binsufficient (?:balance|credits?|funds)\b|\bpayment required\b|\bout of credits?\b"
                             r"|\bbilling (?:hard )?limit (?:reached|exceeded)\b|\b(?:reached|exceeded) (?:your |the )?billing (?:hard )?limit\b|"
                             + GENERIC_QUOTA_WORDS, re.IGNORECASE)
RATE_HINT = re.compile(r"\b(?:rate_limit_exceeded|rate limit|(?:requests|tokens) per (?:second|minute|hour)|retry in \d+ seconds?)\b", re.IGNORECASE)
REFUSAL_LINES = 20   # the end of Codex's log that is read
REFUSAL_WIDTH = 160
NUMBER = r"\d+(?:\.\d+)?"
UNIT_SECONDS = {"ms": 0.001, "s": 1, "m": 60, "h": 3600}   # «ms» first: a pattern built from the names takes the first that fits
WAIT_PART = re.compile(rf"({NUMBER})({'|'.join(UNIT_SECONDS)})", re.IGNORECASE)   # one part of a wait: 16.8375s, 716ms; 1m26.4s is two
WAIT_ASKED = re.compile(rf"try again in\s+((?:{WAIT_PART.pattern})+)", re.IGNORECASE)
LONG_ID = re.compile(r"[A-Za-z0-9_-]{20,}")   # a UUID, an account or function id, a token
TOO_LARGE = ("Request too large", "tokens per minute")   # a 413 whose body holds either, as written, is a refusal for size
SIZE_NUMBERS = (("Limit", re.compile(r"\bLimit (\d+)")), ("Requested", re.compile(r"\bRequested (\d+)")))


def key_of(name, process_only):
    """The key from the process, else from the user's own variables (a session opened before the key was set)."""
    value = os.environ.get(name)
    if value or process_only or os.name != "nt": return value
    import winreg
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, "Environment") as k: return winreg.QueryValueEx(k, name)[0]
    except OSError: return None


def provider_text(text, key):
    """A provider's own words for the failure line: the key and every long identifier replaced, at most 160 characters."""
    return LONG_ID.sub("<id>", text.replace(key, "<key>"))[:160]


def too_large(provider, detail):
    """The line of a 413 that refuses the message for its size, or None: «too large for <provider>», then «: Limit <n>» and
    «, Requested <n>» for each number the body names, copied as written — nothing else of the body is printed."""
    if not any(words in detail for words in TOO_LARGE): return None
    numbers = [f"{name} {found.group(1)}" for name, pattern in SIZE_NUMBERS if (found := pattern.search(detail))]
    return f"too large for {provider}" + (": " + ", ".join(numbers) if numbers else "")


def refusal_of(detail, headers):
    """What a 429 is, from its body's text and its headers (None, a dict, anything with .get): («payment», None) or («rate», the
    whole seconds to wait). The provider's own code decides first — the body's `code` or `type`, payment before rate; a body
    with neither is read by the words of its message, every link removed. The wait is the message's «try again in …», else the
    Retry-After header when it is a number of seconds, else RATE_WAIT_SECONDS: rounded up, never under one second."""
    try: body = json.loads(detail)
    except ValueError: body = None
    error = body if isinstance(body, dict) else {}
    if isinstance(error.get("error"), dict): error = error["error"]
    codes = [str(error.get(name) or "").lower() for name in ("code", "type")]
    message = error["message"] if isinstance(error.get("message"), str) else detail
    if any(PAYMENT_CODE.fullmatch(code) for code in codes): return "payment", None
    if not any(code in RATE_CODES for code in codes) and BILLING.search(LINK.sub(" ", message)): return "payment", None
    asked = WAIT_ASKED.search(message)
    header = str(headers.get("Retry-After") or "").strip() if headers is not None else ""
    if asked: seconds = sum(float(number) * UNIT_SECONDS[unit.lower()] for number, unit in WAIT_PART.findall(asked.group(1)))
    elif re.fullmatch(NUMBER, header): seconds = float(header)
    else: seconds = RATE_WAIT_SECONDS
    return "rate", max(1, math.ceil(seconds))


def refusal_line(path: str) -> str | None:
    """The last of the file's last REFUSAL_LINES lines that is an explicit refusal of the account (links removed, as refusal_of does),
    stripped and cut to REFUSAL_WIDTH characters, or None. A rate limit's own words keep a generic quota phrase from counting.
    A line ends at a newline only: str.splitlines, and open()'s own newline translation of a carriage return, would also split one
    record at a vertical tab, a line separator or a «\\r», parting a rate hint from its quota words and shifting the window; the file
    is read untranslated, and such a character inside a line is read, and printed, as a space (a «\\r\\n» line's «\\r» as nothing)."""
    with open(path, encoding="utf-8", errors="replace", newline="") as handle: lines = handle.read().removesuffix("\n").split("\n")[-REFUSAL_LINES:]
    for line in reversed(lines):
        text = LINK.sub(" ", " ".join(line.splitlines())).strip()
        found = [m.group(0) for m in ACCOUNT_REFUSAL.finditer(text)]
        if any(not GENERIC_QUOTA.fullmatch(word) for word in found) or (found and not RATE_HINT.search(text)): return text[:REFUSAL_WIDTH]
    return None


def refusal_mode(path: str) -> int:
    """`refusal <file>`: print the refusal line, exit 0; none, exit 1; the file cannot be read, one line on stderr, exit 2."""
    try: line = refusal_line(path)
    except OSError as error:
        print(f"cannot read {os.path.basename(path)}: {error.strerror}", file=sys.stderr); return 2
    if line is None: return 1
    print(line); return 0


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8"); sys.stderr.reconfigure(encoding="utf-8")
    if len(sys.argv) == 3 and sys.argv[1] == "refusal": return refusal_mode(sys.argv[2])
    if len(sys.argv) < 5 or sys.argv[1] not in PROVIDERS:
        print(f"usage: python direct_call.py <{' | '.join(PROVIDERS)}> <model> <prompt file> <file> [more files]", file=sys.stderr); return 2
    provider, model, prompt_file, files = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4:]
    url, key_name, url_name, limit = PROVIDERS[provider]
    override = os.environ.get(url_name)
    if override:
        if urllib.parse.urlsplit(override).hostname not in LOCAL_HOSTS:
            print(f"REFUSED: {url_name} is not a local address", file=sys.stderr); return 2
        url = override
    key = key_of(key_name, process_only=bool(override))
    if not key:
        print(f"NO KEY: {key_name} is not set — {provider} is not asked", file=sys.stderr); return 2
    read = lambda p: open(p, encoding="utf-8").read()
    message = read(prompt_file) + "".join(f"\n\n=== {os.path.basename(p)} ===\n{read(p)}" for p in files) + "\n\nRespond in English. Output only your findings."
    if len(message) > limit:
        print(f"too long: {len(message)} characters, limit {limit}", file=sys.stderr); return 2
    body = json.dumps({"model": model, "messages": [{"role": "user", "content": message}], "temperature": 0.2, "max_tokens": 16000, "stream": True,
                       **({"reasoning_effort": os.environ["DIRECT_CALL_EFFORT"]} if os.environ.get("DIRECT_CALL_EFFORT") else {})}).encode()
    began, last, requests = time.time(), "", 0
    while time.time() - began < CAP_SECONDS:
        requests += 1
        req = urllib.request.Request(url, data=body, method="POST", headers={"Content-Type": "application/json", "Accept": "application/json",
                                                                              "Authorization": f"Bearer {key}", "User-Agent": "bayan-pipeline/1"})
        try:
            # Streamed: a gateway that drops a silent connection after five minutes sees one that speaks.
            said = []
            with urllib.request.urlopen(req, timeout=int(os.environ.get("DIRECT_CALL_IDLE_SECONDS", "180"))) as r:   # the longest silence allowed
                for raw in r:
                    line = raw.decode("utf-8", "replace").strip()
                    if not line.startswith("data:") or line == "data: [DONE]": continue
                    try: delta = (json.loads(line[5:]).get("choices") or [{}])[0].get("delta") or {}
                    except ValueError: continue
                    said.append(delta.get("content") or "")
                    if time.time() - began > CAP_SECONDS: break
        except urllib.error.HTTPError as e:
            try: detail = e.read().decode("utf-8", "replace")
            except Exception: detail = ""
            size = too_large(provider, detail) if e.code == 413 else None
            if size: print(size, file=sys.stderr); return 2   # refused before any work: not asked, like the guard above
            said = provider_text(detail, key)
            last = f"HTTP {e.code} {said}"
            if e.code != 429: break
            kind, wait = refusal_of(detail, e.headers)
            if kind == "payment": break   # only a refusal for rate is asked again
            left = CAP_SECONDS - (time.time() - began)
            if wait >= left: last = f"HTTP 429 the provider asks {wait}s, {left:.0f}s of the {CAP_SECONDS}s cap left — {said}"; break
            if requests >= MAX_REQUESTS: last = f"HTTP 429 still refused after {MAX_REQUESTS} requests — {said}"; break
            time.sleep(wait); continue
        except Exception as e:
            last = provider_text(f"{type(e).__name__}: {e}", key); break
        text = "".join(said).strip()
        if not text: last = "an empty answer"; break
        print(f"(answered by {model} on {provider}, {len(message)} characters sent, {time.time() - began:.0f}s)\n{text}")
        return 0
    print(f"{provider} {model} failed after {time.time() - began:.0f}s — {last or 'the cap ran out'}", file=sys.stderr)
    return 1


if __name__ == "__main__":
    sys.exit(main())

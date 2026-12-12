# mock_transport.py — imported by direct-call-mock.check.py and rate-refusal.check.py; runs nothing on its own.
# The mocked transport of the kit's checks of tools/pipeline/direct_call.py: main() runs in the check's own process with urllib's
# urlopen and time.sleep replaced — no listener, no network, no real wait, and the key is a literal that is no key.
import importlib.util, io, json, os, sys, tempfile, time, urllib.error, urllib.request

KEY = "dummy-key-value"
ADDRESS = "http://127.0.0.1:9/"
os.environ.update({"GROQ_API_KEY": KEY, "GROQ_API_URL": ADDRESS})


class Stream:
    """A streamed answer: the lines of a server-sent-events body."""
    def __init__(self, *deltas):
        self.lines = [("data: " + json.dumps({"choices": [{"delta": d}]}) + "\n").encode() for d in deltas] + [b"data: [DONE]\n"]
    def __enter__(self): return self
    def __exit__(self, *a): return False
    def __iter__(self): return iter(self.lines)


def refusal(code, body, headers=None):
    """A provider's refusal: the status, the body's text and, when given, its headers."""
    return urllib.error.HTTPError(ADDRESS, code, "refused", headers or {}, io.BytesIO(body.encode()))


def load(path):
    """direct_call.py as a module, loaded afresh; no __pycache__ is left beside it."""
    sys.dont_write_bytecode = True
    spec = importlib.util.spec_from_file_location("direct_call", path)
    module = importlib.util.module_from_spec(spec); spec.loader.exec_module(module)
    return module


def run(path, replies, provider="groq", effort=None):
    """Runs main() once; returns (exit code, stdout, stderr, the requests it sent, the sleeps it asked for)."""
    module = load(path)
    requests, sleeps = [], []

    def urlopen(req, timeout=None):
        requests.append(req)
        if len(requests) > len(replies): raise RuntimeError("the check allows no further request")
        reply = replies[len(requests) - 1]
        if isinstance(reply, Exception): raise reply
        return reply

    real = (urllib.request.urlopen, time.sleep, sys.stdout, sys.stderr, sys.argv, os.environ.get("DIRECT_CALL_EFFORT"))
    out, err = io.TextIOWrapper(io.BytesIO(), encoding="utf-8"), io.TextIOWrapper(io.BytesIO(), encoding="utf-8")
    with tempfile.TemporaryDirectory() as d:
        for name, text in (("p.md", "the prompt"), ("f.md", "the file")):
            open(os.path.join(d, name), "w", encoding="utf-8").write(text)
        os.environ.pop("DIRECT_CALL_EFFORT", None)
        if effort: os.environ["DIRECT_CALL_EFFORT"] = effort
        urllib.request.urlopen, time.sleep = urlopen, sleeps.append
        sys.stdout, sys.stderr, sys.argv = out, err, [path, provider, "some/model", os.path.join(d, "p.md"), os.path.join(d, "f.md")]
        try:
            code = module.main()
        except SystemExit as e:
            code = e.code
        finally:
            out.flush(); err.flush()
            urllib.request.urlopen, time.sleep, sys.stdout, sys.stderr, sys.argv = real[:5]
            os.environ.pop("DIRECT_CALL_EFFORT", None)
            if real[5]: os.environ["DIRECT_CALL_EFFORT"] = real[5]
    text = lambda stream: stream.buffer.getvalue().decode("utf-8").replace("\r\n", "\n")   # Windows writes a line end as two bytes
    return code, text(out), text(err), requests, sleeps


def lines(text):
    return [l for l in text.splitlines() if l.strip()]

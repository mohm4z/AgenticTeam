"""The session binding: what the launcher bound a session to, kept outside the worktree where no agent can write it.

The launcher writes it; the hooks only read it, apart from two append-only records in its state folder: the revocation marker
(sticky: once a claim is lost, nothing in that session writes again) and the log of tool calls and agents that ran.
"""
import json
import os
import time

ENV_VAR = "FACTORY_BINDING"


def load(path=None):
    """The binding dict, or None for an unbound session. A binding that exists but cannot be read raises."""
    path = path or os.environ.get(ENV_VAR)
    if not path:
        return None
    with open(path, encoding="utf-8") as f:
        b = json.load(f)
    for key in ("item", "generation", "pc", "profile", "class", "worktree", "paths", "state_dir", "boards"):
        if key not in b:
            raise ValueError("binding misses %s" % key)
    b["_path"] = path
    return b


def save(binding, path):
    data = {k: v for k, v in binding.items() if not k.startswith("_")}
    os.makedirs(os.path.dirname(path), exist_ok=True)
    os.makedirs(data["state_dir"], exist_ok=True)
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=1)
    os.replace(tmp, path)


def revoked(binding):
    p = os.path.join(binding["state_dir"], "REVOKED")
    if os.path.exists(p):
        with open(p, encoding="utf-8") as f:
            return f.read().strip() or "revoked"
    return None


def revoke(binding, reason):
    os.makedirs(binding["state_dir"], exist_ok=True)
    p = os.path.join(binding["state_dir"], "REVOKED")
    if not os.path.exists(p):
        with open(p, "w", encoding="utf-8") as f:
            f.write("%s %s\n" % (time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), reason))


def record(binding, kind, entry):
    if not binding:
        return
    os.makedirs(binding["state_dir"], exist_ok=True)
    entry = dict(entry, at=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), kind=kind)
    with open(os.path.join(binding["state_dir"], "session-log.jsonl"), "a", encoding="utf-8") as f:
        f.write(json.dumps(entry) + "\n")

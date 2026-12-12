"""Pushes a lead-PC clone to its sandbox repo (Mohammad's yes, 2026-12-10: a standing yes for pushes and PR actions inside the
sandbox project only). T2 pushed orders with it; T3 the factory.

  python push_repo.py check <repo>   — the secrets scan and the blocked-word scan over the files to commit, and whether the
                                       sandbox has the repo; writes nothing
  python push_repo.py push <repo>    — the same scans, creates the repo when missing, pushes main, and reads the remote ref back

<repo> is a key of REPOS. The token comes from .secrets/pilot.env through t0/azdo.py (pinned to the sandbox project) and reaches
git only through the environment (GIT_CONFIG_* keys): never on a command line, in the remote URL, in .git/config or in a log. The
PC's own credential helper is switched off for the call, so a token stored there for another project is never used.
"""
import base64
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PILOT = os.path.dirname(HERE)
REPOS = {"orders": os.path.join(PILOT, "pcs", "lead", "orders"), "factory": os.path.join(PILOT, "factory")}
BRANCH = "main"
GUARD_DIR = r"F:/ZatProj/ClaudeCode/Bayan/Bayan/tools/prompt-guard"   # its matcher only; the word list is never printed
REPO_DIR = REPO_NAME = None
sys.path.insert(0, os.path.join(PILOT, "t0"))
sys.path.insert(0, os.path.join(PILOT, "factory", "plugins", "factory-core", "lib"))

import azdo  # noqa: E402
from factory import secrets_scan  # noqa: E402


def git(*args, env=None):
    p = subprocess.run(["git", *args], cwd=REPO_DIR, capture_output=True, text=True, encoding="utf-8", errors="replace", env=env)
    return p.returncode, (p.stdout + p.stderr).strip()


def files_to_commit():
    code, out = git("ls-files", "--cached", "--others", "--exclude-standard", "-z")
    if code != 0:
        raise SystemExit("git ls-files failed")
    return [f for f in out.split("\0") if f]


def scan(files):
    """A secret, or a blocked word (the prompt guard's own matcher, so nothing of Bayan's reaches Azure): file and kind or
    line numbers, never the matched text."""
    sys.path.insert(0, GUARD_DIR)
    import prompt_guard
    words = prompt_guard.load_word_list()
    hits = []
    for rel in files:
        with open(os.path.join(REPO_DIR, rel), encoding="utf-8", errors="replace") as f:
            text = f.read()
        found = secrets_scan.find_secret(text)
        if found:
            hits.append(f"{rel}: {found}")
        lines = [i for i, line in enumerate(text.splitlines(), 1) if prompt_guard.words_in(line, words)]
        if lines:
            hits.append(f"{rel}: a blocked word on lines {lines[:10]}")
    return hits


def find_repo():
    status, body = azdo.call("GET", "git/repositories")
    if status != 200:
        raise SystemExit(f"listing the sandbox repos failed: HTTP {status} {body.get('message', '') if body else ''}")
    return next((r for r in body["value"] if r["name"] == REPO_NAME), None)


def git_env():
    """The environment for one git call: the sandbox token as an extra header sent to the sandbox organisation's address alone,
    the PC's credential helper off."""
    header = "Authorization: Basic " + base64.b64encode((":" + azdo.ENV["AZDO_PAT"]).encode()).decode()
    env = dict(os.environ)
    env.update({
        "GIT_CONFIG_COUNT": "2",
        "GIT_CONFIG_KEY_0": "credential.helper", "GIT_CONFIG_VALUE_0": "",
        "GIT_CONFIG_KEY_1": f"http.https://dev.azure.com/{azdo.ORG}/.extraHeader", "GIT_CONFIG_VALUE_1": header,
        "GIT_TERMINAL_PROMPT": "0",
        "GCM_INTERACTIVE": "never",
    })
    return env


def main(mode):
    files = files_to_commit()
    hits = scan(files)
    print(f"files: {len(files)}; secrets or blocked words found: {len(hits)}")
    for hit in hits:
        print("  " + hit)
    repo = find_repo()
    print(f"sandbox repo {REPO_NAME!r}: {'present, id ' + repo['id'] if repo else 'missing'}")
    if mode == "check" or hits:
        return 1 if hits else 0

    if repo is None:
        status, body = azdo.call("POST", "git/repositories", body={"name": REPO_NAME})
        if status not in (200, 201):
            print(f"creating the repo failed: HTTP {status} {body.get('message', '') if body else ''}")
            return 1
        repo = body
        print(f"created {REPO_NAME!r}, id {repo['id']}")

    code, head = git("rev-parse", "HEAD")
    if code != 0:
        print("no local commit to push")
        return 1
    url = f"https://dev.azure.com/{azdo.ORG}/{azdo.PROJECT}/_git/{REPO_NAME}"
    code, out = git("push", url, f"HEAD:refs/heads/{BRANCH}", env=git_env())
    print(f"git push exit={code}")
    print("\n".join(line for line in out.splitlines() if "Authorization" not in line))
    if code != 0:
        return code

    status, body = azdo.call("GET", f"git/repositories/{repo['id']}/refs?filter=heads/{BRANCH}")
    remote = next((r["objectId"] for r in (body or {}).get("value", []) if r["name"] == f"refs/heads/{BRANCH}"), None)
    print(f"local  {head}\nremote {remote}")
    print("remote equals local" if remote == head else "REMOTE DIFFERS")
    return 0 if remote == head else 1


if __name__ == "__main__":
    if len(sys.argv) != 3 or sys.argv[1] not in ("check", "push") or sys.argv[2] not in REPOS:
        raise SystemExit(__doc__)
    REPO_NAME, REPO_DIR = sys.argv[2], REPOS[sys.argv[2]]
    sys.exit(main(sys.argv[1]))

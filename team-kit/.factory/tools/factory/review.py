"""The second-family reviewer's two calls: the argue of the lane spec before code, and the hunt of the written change.

Each call prints exactly one closing SEAT line, even on an error, so a call that never ran is never read as a skip:
  SEAT <stage> <reviewer>=<answered|silent|not-asked|refused> asked=<0|1> answered=<0|1>
and records the same in the task's journal. The argue runs the lane spec check first: a failing spec asks no model.
Codex is called as `.claude/skills/argue-plan/codex.md` says: the prompt on stdin, model and effort pinned, read-only, the
findings from its final message (`-o`), a time limit. A refusal (balance, quota, rate) is read from the log's last 20 lines;
the reviewer is then not asked again in this run. The hunt sends the diff against the task's launch commit, with every
secret file left out. Codex writes no code and no file of the repository. hunt_pr is the same hunt over a pull request on the
lead's PC (factory review-pr), with the task's and the story's acceptance in place of the spec and no journal.
"""
import glob
import os
import re
import subprocess

from . import journal
from .policy import SECRET_GLOBS
from . import paths as P

REFUSAL = re.compile(r"(?i)\b(insufficient|balance|quota|billing|rate.?limit|usage limit|exceeded your|too many requests|429)\b")
KIT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))   # the product's root, holding .claude/
PROMPTS = {"argue": os.path.join(KIT, ".claude", "skills", "argue-plan", "PROMPT_ARGUE.md"),
           "hunt": os.path.join(KIT, ".claude", "skills", "code-hunt", "PROMPT_HUNT.md")}
ANSWERS = {"argue": "ARGUE-codex.md", "hunt": "HUNT-codex.md"}


def codex_binary(explicit=None):
    if explicit:
        return explicit if os.path.isfile(explicit) else None
    root = os.environ.get("LOCALAPPDATA", "")
    found = sorted(glob.glob(os.path.join(root, "OpenAI", "Codex", "bin", "*", "codex.exe")))
    return found[-1] if found else None


def seat_line(stage, reviewer, status, asked):
    return "SEAT %s %s=%s asked=%d answered=%d" % (stage, reviewer, status, asked, 1 if status == "answered" else 0)


def refused_in(log_text):
    return any(REFUSAL.search(l) for l in log_text.splitlines()[-20:])


def _diff(worktree, base):
    names = subprocess.run(["git", "-C", worktree, "diff", "--name-only", base, "--"], capture_output=True, text=True,
                           encoding="utf-8", errors="replace").stdout.split()
    keep = [n for n in names if not (P.matches(n, SECRET_GLOBS) or P.matches("x/" + n, SECRET_GLOBS))]
    if not keep:
        return "", len(names) - len(keep)
    out = subprocess.run(["git", "-C", worktree, "diff", base, "--"] + keep, capture_output=True, text=True,
                         encoding="utf-8", errors="replace").stdout
    return out, len(names) - len(keep)


def run(stage, binding, journal_path, folder, config, lane_check=None, codex=None, runner=subprocess.run):
    """stage is argue or hunt. Returns (exit code, the SEAT line). config is factory.json's "reviewer" block:
    {"model": <id>, "effort": <effort>, "argue_timeout": 600, "hunt_timeout": 900}."""
    reviewer = "codex"
    os.makedirs(folder, exist_ok=True)
    log = os.path.join(folder, "%s-codex.log" % stage)

    def close(status, asked, code, why=""):
        line = seat_line(stage, reviewer, status, asked)
        with open(log, "a", encoding="utf-8") as f:
            f.write((why + "\n" if why else "") + line + "\n")
        journal.seat(journal_path, stage, reviewer, status, asked, answer=answer if status == "answered" else None)
        return code, line

    answer = os.path.join(folder, ANSWERS[stage])
    wt = binding["worktree"]
    spec = os.path.join(wt, *binding.get("spec", "specs/F/tasks/%d/SPEC.md" % binding["item"]).split("/"))
    with open(log, "w", encoding="utf-8") as f:
        f.write("%s of item %s\n" % (stage, binding["item"]))
    if stage == "argue":
        failures = lane_check(spec, wt) if lane_check else None
        if failures is None or failures:
            why = "the lane spec does not pass: no model asked" if failures else "the lane spec could not be read: no model asked"
            with open(log, "a", encoding="utf-8") as f:
                f.write("".join("FAIL %s\n" % x for x in failures or []) + "exit=1\n")
            return close("not-asked", 0, 1, why)
    if any(s["stage"] == stage and s["reviewer"] == reviewer and s["status"] == "refused"
           for s in journal.state(journal_path)["seats"]):
        return close("not-asked", 0, 1, "the reviewer refused earlier in this run (balance or quota): not asked again")
    binary, why = _ready(config, codex)
    if not binary:
        return close("not-asked", 0, 1, why)
    if not os.path.isfile(spec):
        return close("not-asked", 0, 1, "no spec at %s" % spec)
    with open(spec, encoding="utf-8") as f:
        spec_text = f.read()
    if stage == "argue":
        with open(PROMPTS[stage], encoding="utf-8") as f:
            prompt = f.read()
        message = ("Below are two documents. First the SPEC, then the REVIEW PROMPT. Do exactly what the review prompt says about "
                   "the spec. Do not write any file: your findings go in your final message.\n\n=== SPEC ===\n%s\n\n"
                   "=== REVIEW PROMPT ===\n%s\n\nRespond in English.\n" % (spec_text, prompt))
    else:
        message = _hunt_message(wt, binding["base_sha"], spec_text)
        if message is None:
            return close("not-asked", 0, 1, "no change to hunt against %s" % binding["base_sha"][:12])
    return close(*_ask(stage, binary, message, wt, folder, config, runner))


def _ready(config, codex):
    """(the codex binary, None), or (None, why the reviewer cannot be asked)."""
    if not (config or {}).get("model") or not config.get("effort"):
        return None, "factory.json names no reviewer model and effort (\"reviewer\": {\"model\", \"effort\"})"
    binary = codex_binary(codex)
    if not binary:
        return None, "codex.exe not found under %LOCALAPPDATA%/OpenAI/Codex/bin/"
    return binary, None


def _hunt_message(worktree, base, spec_text):
    """The hunt's one message: the prompt, the spec, the diff against base with every secret file left out; None when no
    change is left to hunt."""
    with open(PROMPTS["hunt"], encoding="utf-8") as f:
        prompt = f.read()
    diff, left_out = _diff(worktree, base)
    if not diff.strip():
        return None
    return ("Below are three documents: the HUNT PROMPT, the SPEC the code was written from, and the DIFF of the change "
            "(%d secret file(s) left out). Do exactly what the hunt prompt says. Do not write any file: your findings go "
            "in your final message.\n\n=== HUNT PROMPT ===\n%s\n\n=== SPEC ===\n%s\n\n=== DIFF ===\n%s\n\n"
            "Respond in English.\n" % (left_out, prompt, spec_text, diff))


def hunt_pr(worktree, base, spec_text, folder, config, codex=None, runner=subprocess.run):
    """The hunt of a pull request on the lead's PC (factory review-pr): the same message and the same call as a task's hunt,
    with the task's and the story's acceptance standing in for the spec. Nothing goes to a journal: the review's packet
    records the SEAT line. Returns (status, the SEAT line)."""
    os.makedirs(folder, exist_ok=True)
    log = os.path.join(folder, "hunt-codex.log")
    with open(log, "w", encoding="utf-8") as f:
        f.write("hunt of a pull request against %s\n" % base[:12])
    binary, why = _ready(config, codex)
    if binary:
        message = _hunt_message(worktree, base, spec_text)
        if message is None:
            status, asked, why = "not-asked", 0, "no change to hunt against %s" % base[:12]
        else:
            status, asked, _, why = _ask("hunt", binary, message, worktree, folder, config, runner)
    else:
        status, asked = "not-asked", 0
    line = seat_line("hunt", "codex", status, asked)
    with open(log, "a", encoding="utf-8") as f:
        f.write((why + "\n" if why else "") + line + "\n")
    return status, line


def _ask(stage, binary, message, wt, folder, config, runner):
    """One Codex call: (status, asked, exit code, why). The answer is ANSWERS[stage] in folder; the log is <stage>-codex.log."""
    log = os.path.join(folder, "%s-codex.log" % stage)
    answer = os.path.join(folder, ANSWERS[stage])
    prompt_file = os.path.join(folder, "%s-codex-prompt.txt" % stage)
    with open(prompt_file, "w", encoding="utf-8") as f:
        f.write(message)
    timeout = int(config.get("%s_timeout" % stage) or (600 if stage == "argue" else 900))
    cmd = [binary, "exec", "-C", wt, "-s", "read-only", "-m", config["model"], "-c",
           'model_reasoning_effort="%s"' % config["effort"], "--skip-git-repo-check", "-o", answer, "-"]
    if os.path.exists(answer):
        os.remove(answer)
    try:
        with open(prompt_file, "rb") as stdin, open(log, "ab") as out:
            r = runner(cmd, stdin=stdin, stdout=out, stderr=subprocess.STDOUT, timeout=timeout)
        code = r.returncode
    except subprocess.TimeoutExpired:
        return "silent", 1, 1, "no answer in %d s" % timeout
    with open(log, encoding="utf-8", errors="replace") as f:
        text = f.read()
    got = os.path.isfile(answer) and os.path.getsize(answer) > 0
    if not got and refused_in(text):
        return "refused", 1, 1, "the reviewer refused (balance, quota or rate): not asked again in this run"
    if not got:
        return "silent", 1, 1, "codex exit=%s and no answer file" % code
    with open(answer, encoding="utf-8", errors="replace") as f:
        if "read-only sandbox" in f.read() and os.path.getsize(answer) < 400:
            return "silent", 1, 1, "the answer is only the read-only sandbox's refusal: findings were asked in a file"
    return "answered", 1, 0, ""

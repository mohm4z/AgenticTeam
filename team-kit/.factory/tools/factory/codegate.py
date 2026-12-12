"""The code gate: a coder writes no source before the task's lane spec passes and its plan is approved.

  approve(...)  the lead records the plan's approval on the work item, bound to the spec's digest (`factory approve-plan`)
  open_gate(...) the session's check (`factory code-gate`): the spec passes lane_spec against the task's worktree, and the item is a
                 Bug or its recorded approval names this spec's digest; it writes code-gate.json in the session's state folder
  refusal(...)  what the guard asks before a coder's write: None when the gate is open for the spec as it is now

The gate file lives in the binding's state folder, outside the worktree, where no agent writes; a spec changed after its gate
closes it again until the check runs anew. Bugs are exempt from the approval (CLAUDE.md «No enhancement without the lead's
approval»), never from the spec check.
"""
import datetime
import hashlib
import json
import os

from . import boards as B

FIELD_PLAN = "Custom.FactoryPlan"
GATE_FILE = "code-gate.json"


class Refused(Exception):
    pass


def spec_rel(feature, item):
    return "specs/%s/tasks/%d/SPEC.md" % (feature, int(item))


def digest(path):
    with open(path, "rb") as f:
        return "sha256:" + hashlib.sha256(f.read()).hexdigest()


def approve(boards, item_id, spec_path, by):
    """The lead's record: «sha256:<digest> <date> <by>» in the item's plan field, revision-checked."""
    if not by or any(c.isspace() for c in by):
        raise Refused("name the approver as one word (--by)")
    if not os.path.isfile(spec_path):
        raise Refused("no spec at %s" % spec_path)
    item = boards.get(item_id)
    value = "%s %s %s" % (digest(spec_path), datetime.date.today().isoformat(), by)
    boards.update(item_id, {FIELD_PLAN: value}, item["rev"])
    return {"item": int(item_id), "plan": value}


def open_gate(boards, binding, lane_check):
    """lane_check(path, root) -> failures or None (unreadable). Writes the gate file and its spec-check log; raises Refused."""
    wt, state = binding["worktree"], binding["state_dir"]
    spec = os.path.join(wt, *spec_rel(binding.get("feature", "F"), binding["item"]).split("/"))
    log = os.path.join(state, "spec-check.log")
    if not os.path.isfile(spec):
        _log(log, ["no spec at " + spec], 2)
        raise Refused("no lane spec at %s: write it from .claude/skills/spec-feature/SPEC_TEMPLATE.md first" % spec_rel(
            binding.get("feature", "F"), binding["item"]))
    failures = lane_check(spec, wt)
    if failures is None:
        _log(log, ["the spec or the worktree could not be read"], 2)
        raise Refused("the spec or the worktree could not be read")
    _log(log, failures, 1 if failures else 0)
    if failures:
        raise Refused("the lane spec fails %d check(s), the first: %s (log: %s)" % (len(failures), failures[0], log))
    d = digest(spec)
    item = boards.get(binding["item"])
    fields = item["fields"]
    if fields.get("System.WorkItemType") == "Bug":
        approval = "bug"
    else:
        recorded = str(fields.get(FIELD_PLAN) or "").split()
        if not recorded:
            raise Refused("item %s has no approved plan: the lead runs factory approve-plan once the plan is reviewed" % binding["item"])
        if recorded[0] != d:
            raise Refused("the lead approved another version of the spec (%s…, this one is %s…): ask for approval again"
                          % (recorded[0][:19], d[:19]))
        approval = " ".join(recorded)
    gate = {"item": int(binding["item"]), "generation": binding["generation"], "spec": spec_rel(binding.get("feature", "F"),
            binding["item"]), "spec_digest": d, "approval": approval}
    os.makedirs(state, exist_ok=True)
    tmp = os.path.join(state, GATE_FILE + ".tmp")
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(gate, f, indent=1)
    os.replace(tmp, os.path.join(state, GATE_FILE))
    return gate


def refusal(binding):
    """None when the binding needs no gate or its gate stands for the spec on disk now; else the reason."""
    if not binding or not binding.get("code_gate"):
        return None
    path = os.path.join(binding.get("state_dir") or "", GATE_FILE)
    try:
        with open(path, encoding="utf-8") as f:
            gate = json.load(f)
    except (OSError, ValueError):
        return "no code before the lane spec passes and its plan is approved: run `factory code-gate`"
    if gate.get("item") != binding.get("item") or gate.get("generation") != binding.get("generation"):
        return "the code gate belongs to another claim: run `factory code-gate` again"
    spec = os.path.join(binding["worktree"], *str(gate.get("spec", "")).split("/"))
    try:
        now = digest(spec)
    except OSError:
        return "the lane spec is gone: run `factory code-gate` again"
    if now != gate.get("spec_digest"):
        return "the lane spec changed after its gate: run `factory code-gate` again (and ask the lead again for a plan's change)"
    return None


def _log(path, lines, code):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write("".join("FAIL %s\n" % l for l in lines) + "exit=%d\n" % code)

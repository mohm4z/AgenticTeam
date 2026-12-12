"""Claim, release and reassign: revision-checked updates on Boards, so Boards is the lock; and the guard's confirmation.

Every claim, release and reassign increments the item's claim generation (a repeat claim by the same PC included), so any
session bound to an older generation stops at its next write. These are a person's commands: the guard refuses them in an
agent session.
"""
import json
import os

from . import boards as B

CLAIMABLE_STATES = {"New", "Ready", "Active", "To Do", "Approved", "Committed"}


class ClaimRefused(Exception):
    pass


def _state(item):
    f = item["fields"]
    return {"pc": f.get(B.FIELD_CLAIM_PC) or "", "gen": int(f.get(B.FIELD_CLAIM_GEN) or 0),
            "state": f.get("System.State", ""), "rev": item["rev"]}


def claim(boards, item_id, pc, record_dir=None, take_over=False):
    """Claims the item for pc. Another PC's live claim is refused unless take_over (the lead's reassign path)."""
    item = boards.get(item_id)
    st = _state(item)
    if st["state"] not in CLAIMABLE_STATES:
        raise ClaimRefused("item %s is %s: not claimable" % (item_id, st["state"]))
    if st["pc"] and st["pc"] != pc and not take_over:
        raise ClaimRefused("item %s is claimed by %s" % (item_id, st["pc"]))
    gen = st["gen"] + 1
    new = boards.update(item_id, {B.FIELD_CLAIM_PC: pc, B.FIELD_CLAIM_GEN: gen, "System.State": "Active"}, st["rev"])
    rec = {"item": int(item_id), "pc": pc, "generation": gen, "rev": new["rev"]}
    if record_dir:
        _write_record(record_dir, rec)
    return rec


def release(boards, item_id, pc, record_dir=None):
    item = boards.get(item_id)
    st = _state(item)
    if st["pc"] != pc:
        raise ClaimRefused("item %s is not claimed by %s" % (item_id, pc))
    new = boards.update(item_id, {B.FIELD_CLAIM_PC: "", B.FIELD_CLAIM_GEN: st["gen"] + 1}, st["rev"])
    if record_dir:
        p = os.path.join(record_dir, "%s.json" % int(item_id))
        if os.path.exists(p):
            os.remove(p)
    return {"item": int(item_id), "generation": st["gen"] + 1, "rev": new["rev"]}


def reassign(boards, item_id, to_pc, record_dir=None):
    """The lead moves a claim to another PC; the old PC's session stops at its next write."""
    return claim(boards, item_id, to_pc, record_dir=record_dir, take_over=True)


def confirm(boards, binding):
    """None when the session's claim still stands; otherwise why it does not. Never cached; a timeout counts as lost."""
    try:
        st = _state(boards.get(binding["item"]))
    except B.Unreadable as e:
        return "the item could not be read (%s)" % e
    if st["pc"] != binding["pc"]:
        return "item %s is now claimed by %s" % (binding["item"], st["pc"] or "nobody")
    if st["gen"] != int(binding["generation"]):
        return "item %s's claim generation is %d, the session holds %d" % (binding["item"], st["gen"], binding["generation"])
    return None


def _write_record(record_dir, rec):
    os.makedirs(record_dir, exist_ok=True)
    with open(os.path.join(record_dir, "%s.json" % rec["item"]), "w", encoding="utf-8") as f:
        json.dump(rec, f)

# The two rules files of v3.9 (round 12), the guard catalogue, the holder table and the path rules: v3.8's, with counted changes.
import os, sys, re
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "v14")); sys.path.insert(1, os.path.join(os.path.dirname(HERE), "v12"))
import texts38 as t38
from texts37 import count, holders as _holders, held as _held, PATHRULES

def _rep(text, pairs, name):
    for o, n in pairs:
        c = text.count(o)
        if c != 1: raise SystemExit(f"texts39 {name}: expected 1, found {c}: {o[:90]!r}")
        text = text.replace(o, n)
    return text

MANAGED = _rep(t38.MANAGED, [
 ("pr-prep checks the index, the protected validation the committed diff,",
  "pr-prep checks the index and writes the base-sync merge commit's message with the item id, the protected validation the committed diff,"),
 ("An unresolved material hunt finding is a blocking PR thread until a test or the lead settles it.",
  "An unresolved material hunt finding is journaled before the push and posted as a blocking PR thread once the PR opens; the merge gate needs current-revision evidence or the lead's disposition for each."),
 ("a machine artifact keeps its own versioned schema and is cited by its digest.",
  "a machine artifact keeps its own versioned schema and is cited by its digest, except verify.json, whose digest and the claim generation go only into the launcher's publication record."),
], "MANAGED")

PROJECT = _rep(t38.PROJECT, [
 ("is reached only through its owner module's contract — DependencyGraphTests.",
  "is reached only through its owner module's contract — DependencyGraphTests; a wrapper that exposes ordinary types outside that contract — review."),
 ("- DAT-4 Environment values live in configuration — ForbiddenCallsTests;",
  "- DAT-4 Environment values live in configuration: a host, URL or connection-string literal in code — ForbiddenCallsTests; any other environment value (a timeout, a region) — review;"),
 ("which the launcher and CI run directly — the protected runner.",
  "which the launcher and CI run directly, and matches its approved form by hash, never executed to check it — the protected runner."),
], "PROJECT")

_G = {g[0]: list(g) for g in t38.GUARDS}
_G["ApiContractTests"][3] = "An endpoint that returns an entity, and one that accepts an invalid request or commits a side effect for it: the guard names both"
_G["UnboundedWaitTests"][2:] = ["Every wait in a test has a deadline; no fixed sleep and no wall-clock read in a test",
  "A wait with no deadline, a fixed sleep and a wall-clock read in a test: the guard names each"]
_G["RulesFilesAgreeTests"][2:] = ["Every declared rule-to-holder pair appears in this file, its detail file and the holder table, and every guard-held pair in this catalogue",
  "One of two guards mapped to the same id removed from the catalogue: the test names the pair"]
GUARDS = [tuple(_G[g[0]]) for g in t38.GUARDS]
MANIFEST = ("The protected runner's manifest check is a separately required status, outside the guard inventory it compares: it checks the guards "
            "the runner executed, and their outcomes, against the approved manifest, which carries each guard's applicability predicate; the runner "
            "derives not applicable from the diff itself, never from the PR, so a skipped, removed or wrongly omitted guard fails, the agreement test "
            "included. A removal from the manifest needs the lead's review. Fixtures: an ordinary React PR passes with the migration guards not "
            "applicable; a migration PR whose generator check is omitted is blocked; omitting either the comparator or a required test blocks the PR.")

def holders(t=PROJECT): return _holders(t)
def held(t=PROJECT): return _held(t)

if __name__ == "__main__":
    H = holders()
    print("managed", count(MANAGED), "project", count(PROJECT), "ids", held(), "guards", len(GUARDS), "path rules", len(PATHRULES))
    gnames = {g[0] for g in GUARDS}
    print("holders not guards:", sorted({h for _, _, hs in H for h in hs if not any(x.strip() in gnames for x in h.split(","))}))
    for i, _, hs in H:
        if i in ("DES-8", "DAT-4", "RUN-6"): print(i, "|", " + ".join(hs))

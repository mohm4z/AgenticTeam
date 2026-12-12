# The two rules files of v3.8 (round 11), the guard catalogue, the holder table and the path rules: v3.7's, with counted changes.
import os, sys, re
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "v12"))
import texts37 as t37
from texts37 import count, holders as _holders, held as _held, PATHRULES

def _rep(text, pairs, name):
    for o, n in pairs:
        c = text.count(o)
        if c != 1: raise SystemExit(f"texts38 {name}: expected 1, found {c}: {o[:90]!r}")
        text = text.replace(o, n)
    return text

MANAGED = _rep(t37.MANAGED, [
 ("one active item per developer, a second only by a lead exception recorded in the claim.",
  "one active item per developer, checked at claim and in the stale-claim report, a second only by a lead exception recorded on the item."),
 ("Stage only your item's paths in your own index; pr-prep and the protected validation check the staged paths;",
  "Stage only your item's paths in your own index; pr-prep checks the index, the protected validation the committed diff, each commit's item id and the PR title and link;"),
 ("counted in the launcher's journal; a third goes to the lead.",
  "counted in the launcher's journal across resumes; the launcher refuses a third and routes it to the lead."),
 ("A confirmed finding inside the item's scope", "An unresolved material hunt finding is a blocking PR thread until a test or the lead settles it. A confirmed finding inside the item's scope"),
], "MANAGED")

PROJECT = _rep(t37.PROJECT, [
 ("additive by default — ContractCollectionTests; a retirement",
  "additive by default — ContractCollectionTests; the changed seam against every supported consumer — the contract gate; a retirement"),
 ("- DAT-4 Environment values live in configuration; outside <the development environments> a missing required one stops the start — StartupRefusalTests.",
  "- DAT-4 Environment values live in configuration — ForbiddenCallsTests; outside <the development environments> a missing required one stops the start — StartupRefusalTests."),
 ("every outside call ends in an explicit failure state, its failure path tested — review;",
  "every outside call that fails or exhausts its retries ends in an explicit terminal failure state, that path tested — review;"),
 ("- RUN-6 Verify with ./verify, which dispatches to the factory's pinned release, the same one CI runs — the protected runner.",
  "- RUN-6 ./verify prints and runs the factory's pinned entry point, which the launcher and CI run directly — the protected runner."),
], "PROJECT")

_G = {g[0]: list(g) for g in t37.GUARDS}
_G["DependencyGraphTests"][2:] = ["Allowed references, no cycles; a technology client's types used only inside its owner module",
  "A project reference against the direction, and a module that uses a technology client's types through a transitive reference: the guard names both"]
_G["ForbiddenCallsTests"][1:] = ["DES-7, DAT-4", "The clock, date formatting and other forbidden direct calls; no host, URL or connection-string literal in code",
  "The system clock read in logic, and a connection string written in code: the guard names both"]
_G["ContractCollectionTests"][2] = "The contract diff is additive unless a valid RetirementCheck receipt covers that exact removal; an example per case and a test script for each integration"
_G["ErrorCatalogTests"][2:] = ["Code format, contiguous codes, every business error constructed only from the catalogue, only code and message on the wire",
  "An error constructed outside the catalogue, and a response that carries a stack-trace field: the guard names both"]
_G["ApiContractTests"][2:] = ["The envelope, banned wire fields, the correlation id, documented exits, DTOs only, a permission on every endpoint, an invalid request rejected before the handler has any effect, the conflict status",
  "An endpoint that returns an entity, and one whose invalid request reaches the handler: the guard names both"]
_G["PagingTests"][2:] = ["A stable order, a ceiling, every page reachable with no row skipped or repeated, no unbounded IN list",
  "A list query with no order, and one whose second page repeats a row: the guard names both"]
_G["SeedIdempotencyTests"][2:] = ["The first start's rows equal the canonical seed; a second start writes nothing",
  "A seed that inserts on every run, and one that loads a wrong reference row: the guard fails on both"]
_G["JobDuplicateDeliveryTests"][3] = "A job with no duplicate-delivery test, and a job whose duplicate delivery commits its effect twice: the guard fails on both"
_G["AccessibilityRender"][3] = "A table that overflows at the matrix's narrowest viewport: the render fails at that viewport"
# the manifest check is the protected runner's own control, a separately required status, not a guard in the inventory it compares
GUARDS = [tuple(_G[g[0]]) for g in t37.GUARDS if g[0] != "GuardManifestCheck"]
MANIFEST = ("The protected runner's manifest check is a separately required status, outside the guard inventory it compares: it checks the guards "
            "the runner executed, and their outcomes, against the approved manifest, so a skipped or removed guard fails, the agreement test "
            "included; a removal from the manifest needs the lead's review, and a fixture shows that omitting either the comparator or a "
            "required test blocks the PR.")

def holders(t=PROJECT): return _holders(t)
def held(t=PROJECT): return _held(t)

if __name__ == "__main__":
    H = holders()
    print("managed", count(MANAGED), "project", count(PROJECT), "ids", held(), "guards", len(GUARDS), "path rules", len(PATHRULES))
    gnames = {g[0] for g in GUARDS}
    print("holders not guards:", sorted({h for _, _, hs in H for h in hs if h not in gnames}))
    cat = {}
    for g in GUARDS:
        for x in g[1].split(","): cat.setdefault(x.strip(), []).append(g[0])
    for i, _, hs in H:
        for h in hs:
            for n in [x.strip() for x in h.split(",")]:
                if n in gnames and n not in cat.get(i, []): print("holder does not list the id:", i, n)
    for i, gs in cat.items():
        if re.match(r"[A-Z]{3}-\d+$", i):
            for g in gs:
                if not any(g in [x.strip() for x in h.split(",")] for _, _, hs in H if _ == i for h in hs): pass
    ids = {i for i, _, _ in H}
    print("catalogue ids not in template:", sorted(i for i in cat if re.match(r"[A-Z]{3}-\d+$", i) and i not in ids))
    for i, _, hs in H: print(i, "|", " + ".join(hs))

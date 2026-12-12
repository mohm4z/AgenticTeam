# The two rules files of v3.10 (round 13), the guard catalogue, the holder table and the path rules: v3.9's, with counted changes.
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
_P = os.path.dirname(HERE)
for d in ("v16", "v14", "v12"): sys.path.append(os.path.join(_P, d))
import texts39 as t39
from texts37 import count, holders as _holders, held as _held, PATHRULES

def _rep(text, pairs, name):
    for o, n in pairs:
        c = text.count(o)
        if c != 1: raise SystemExit(f"texts310 {name}: expected 1, found {c}: {o[:90]!r}")
        text = text.replace(o, n)
    return text

MANAGED = _rep(t39.MANAGED, [
 ("the lead the split items and the merges into shared branches, the deputy a PR the lead wrote.",
  "the lead the split items and the merges into shared branches, the deputy a PR the lead wrote; every completion, the lead's and the deputy's, goes through the protected completer."),
 ("Before the PR the verify command passes on the exact tree, and the frozen evidence report is the PR description.",
  "Before the PR the protected runner passes on the exact tree; the frozen evidence report, or on a design PR the design attestation (the reviewed baseline and the argue verdict), is bound in the launcher's publication record, which the gates trust, and the PR description is its display copy."),
 ("An unresolved material hunt finding is journaled before the push and posted as a blocking PR thread once the PR opens; the merge gate needs current-revision evidence or the lead's disposition for each.",
  "An unresolved material hunt finding is journaled before the push, the hunt list's digest bound in the publication record, and posted by the developer as a blocking PR thread under its finding id once the PR opens; the protected merge gate needs current-revision evidence or the lead's disposition for each."),
 ("a defect is reproduced before it is fixed.",
  "a defect is reproduced before it is fixed: its evidence shows the case failing on the pre-fix revision and passing on the final tree, or a recorded exception."),
 ("hand-edit a generated or protected file, or write outside your worktree; the hooks, the Git permissions and the protected verifier deny each.",
  "hand-edit a generated or protected file, or write outside your worktree; the hooks, the Git permissions and the protected verifier deny each, and protected validation regenerates and compares every file in the generated-file inventory (the migrations, the OpenAPI client), the rest a review check."),
], "MANAGED")

PROJECT = t39.PROJECT

_G = {g[0]: list(g) for g in t39.GUARDS}
_G["MigrationGeneratorCheck"][2:] = [
  "The migration regenerated from the base with the head's model equals the committed one, and a change to the owning model, its mapping or its configuration with no migration is pending (the protected pipeline)",
  "A hand-edited line in a committed migration, and a model-only change with no migration file: the check fails for both"]
GUARDS = [tuple(_G[g[0]]) for g in t39.GUARDS]
MANIFEST = ("The protected runner's manifest check is a separately required status, outside the guard inventory it compares: it checks the guards "
            "the runner executed, and their outcomes, against the approved manifest, which carries each guard's applicability predicate (the "
            "migration guards apply when a migration, the owning model, its mapping or its configuration changes, with or without a migration "
            "file in the diff); the runner derives not applicable from the diff itself, never from the PR, so a skipped, removed or wrongly "
            "omitted guard fails, the agreement test included. A removal from the manifest needs the lead's review. Fixtures: an ordinary React "
            "PR passes with the migration guards not applicable; a migration PR whose generator check is omitted is blocked; a model-only "
            "change with no migration file is blocked by the generator check; omitting either the comparator or a required test blocks the PR.")

def holders(t=PROJECT): return _holders(t)
def held(t=PROJECT): return _held(t)

if __name__ == "__main__":
    print("managed", count(MANAGED), "project", count(PROJECT), "ids", held(), "guards", len(GUARDS), "path rules", len(PATHRULES))
    print("changed managed lines:", sum(1 for a, b in zip(t39.MANAGED.split("\n"), MANAGED.split("\n")) if a != b))

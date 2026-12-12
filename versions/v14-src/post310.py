# v3.10 static changes of the plan (Codex round 13): runs after post39b.py on PLAN_OUT.
import io, os, sys, html
HERE = os.path.dirname(os.path.abspath(__file__))
for d in ("v16", "v14", "v12"): sys.path.append(os.path.join(os.path.dirname(HERE), d))
sys.path.insert(0, HERE)
import texts39 as old
from texts310 import MANAGED, PROJECT, GUARDS, MANIFEST, count, held
P = os.environ["PLAN_OUT"]
t = io.open(P, encoding="utf-8").read(); n0 = len(t)
E = html.escape
applied = 0

def rep(o, n, k=1):
    global t, applied
    for a, b in ((o, n), (o.replace("'", "&#x27;"), n.replace("'", "&#x27;"))):
        if t.count(a) == k:
            t = t.replace(a, b); applied += 1; return
    sys.exit(f"found {t.count(o)}/{t.count(o.replace(chr(39), '&#x27;'))}, expected {k}: {o[:100]!r}")

# ---- R11 #5 and R9 #1: the hunt list in the record; the record authoritative, the description a display copy ----
rep("and the claim generation and verify.json's digest go only into the launcher's publication record, frozen at the push outside the agent's writable checkout and posted after the PR opens, never into the report;",
    "and the claim generation, verify.json's digest and the hunt list's digest go only into the launcher's publication record, frozen at the push outside the agent's writable checkout and posted after the PR opens, never into the report; the gates trust that record, and the PR description is its display copy;")

# ---- section 6: design evidence, the pinned publication, the protected completer ----
rep("(a docs branch's record is the design attestation)",
    "(a docs branch's record is its design evidence: the reviewed baseline's and the argue verdict's digests frozen at the push, then the schema and compatibility receipt protected validation adds before the design status succeeds)")
rep("which the launcher freezes at the push and posts after the PR opens as a required PR status under its own service identity, bound to the PR, its iteration, the item, the source SHA and the target, is missing or mismatched, or verify.json is not attached to the validation run,",
    "which the launcher freezes at the push and its status-only publisher posts after the PR opens as a required PR status under a pinned context and a pinned service identity, bound to the PR, its iteration, the item, the source SHA and the target, is missing or mismatched, or the frozen verify.json is not bound to that iteration's validation run by the protected publisher, which holds upload rights and nothing else (the check stays pending until both verify; PR 52, the integration PR, names no claimed item, so its record is the full-suite receipt alone),")
rep("Immediately before completion it re-reads the current PR description, the claim and the evidence, even when both SHAs are unchanged (a fixture edits only the description of a green PR),",
    "Completion goes only through the protected completer, for the lead and the deputy alike: immediately before it completes, it re-reads the immutable publication record, the claim and the evidence for the checked snapshot, even when both SHAs are unchanged, and only then sets the required completion status, so the PR description stays a display copy the gate never trusts (fixtures: a description-only edit of a green PR, a direct completion in the browser and an edit during completion all fail),")
rep("The deputy completes, under their own identity, every PR the lead authored and any PR while the lead is absent, and rechecks every gate;",
    "The deputy completes, under their own identity and through the protected completer like the lead, every PR the lead authored and any PR while the lead is absent, and rechecks every gate;")

# ---- section 7: quota on the selected stage; the small class on implementation paths ----
rep("a risk glob always wins over a small one.",
    "a risk glob always wins over a small one, and the risk and control-file globs are matched against the protected full diff, while the small test sets the item's own lane evidence apart.")
rep("<b>3 · Quota</b>: when Codex refuses for quota or billing, the last column applies;",
    "<b>3 · Quota</b>: when Codex refuses for quota or billing, quota applies to the stages decisions 1 and 2 selected, as the last column says: a required spec argue waits whatever the class, and only an ordinary item's hunt may be deferred;")
rep("Every changed path matches the project's label files (resolved from <code>**/i18n/*.json</code>) or <code>**/*.md</code>, excluding <code>contracts/**</code>, <code>docs/adr/**</code>, <code>docs/rules/**</code>, <code>specs/**</code>, <code>CHANGELOG.md</code> and <code>RELEASE*.md</code>, and no risk glob matches",
    "Every implementation path matches the project's label files (resolved from <code>**/i18n/*.json</code>) or <code>**/*.md</code>, excluding <code>AGENTS.md</code>, <code>CLAUDE.md</code>, <code>.claude/**</code>, <code>contracts/**</code>, <code>docs/adr/**</code>, <code>docs/rules/**</code>, <code>CHANGELOG.md</code>, <code>RELEASE*.md</code> and the release surfaces; the item's own lane evidence (<code>specs/&lt;feature&gt;/tasks/&lt;item-id&gt;/</code>) is set apart; and no risk or control-file glob matches the protected full diff")
rep("Unaffected: no Codex stage", "A required spec argue waits; otherwise no Codex stage")
rep("The lead may defer the hunt on the item, with the reason; a deferred hunt is recorded, never counted as done</td>",
    "A required spec argue waits; the lead may defer the hunt on the item, with the reason; a deferred hunt is recorded, never counted as done</td>")
rep("and the deferral is recorded.</p>",
    "and the deferral is recorded; a quota refusal on a materially changed small spec, and on a materially changed ordinary spec, waits for the argue; a label diff with its own lane evidence is small, and an edit to <code>AGENTS.md</code>, <code>CLAUDE.md</code> or <code>.claude/**</code> is never small.</p>")

# ---- section 11: the Learn MCP only in the research profile ----
rep("<td>deep-research (a separate session with no repository), the coder, solution-architect</td>",
    "<td>deep-research only (a separate session with no repository); the coder and the SA reach it through a sanitized, person-approved brief</td>")

# ---- section 12: a guard only where the holder table names one, run where it applies ----
rep("Every project rule a machine can check gets a guard (",
    "Every project rule has the holder the holder table names, and a guard where that holder is one, run where its applicability predicate holds (")

# ---- section 10: the rules files, the manifest, the changed guard, the review holders ----
rep(E(old.MANAGED), E(MANAGED))
rep(E(old.MANIFEST), E(MANIFEST))
def grow(g): return f"<tr><td><code>{E(g[0])}</code></td><td>{E(g[1])}</td><td>{E(g[2])}</td><td>{E(g[3])}</td></tr>"
for go, gn in zip(old.GUARDS, GUARDS):
    if go != gn: rep(grow(go), grow(gn))
rep("the holder table and this catalogue are generated from one mapping, and the folder is a protected path.",
    "the holder table and this catalogue are generated from one mapping, and the folder is a protected path. A review holder is a named check in a brief: DES-8's wrapper in pr-reviewer and trust-boundary-review, DAT-4's environment values written in code in pr-reviewer.")

# ---- section 15: the Azure rehearsal gates the pilot ----
rep("It must pass four go/no-go checks", "It must pass five go/no-go checks")
rep("Any new dependency is checked against the approved registry.</li>\n      </ol>",
    "Any new dependency is checked against the approved registry.</li>\n        <li><b>Azure rehearsal:</b> before go, the real publication and completion path is rehearsed on Azure DevOps: a publication to the wrong iteration or run, a description-only edit on a green PR and a direct completion attempt by an authorized merger are each refused, and a correct publication and completion pass.</li>\n      </ol>")

io.open(P, "w", encoding="utf-8", newline="\n").write(t)
left = {k: t.count(k) + t.count(k.replace("'", "&#x27;")) for k in ["argue when tagged", "Unaffected: no Codex stage", "CR-0412 and its manifest",
        "a machine can check gets a guard", "the coder, solution-architect", "the guard id and its owner", "re-reads the current PR description",
        "four go/no-go checks", "the run's manifest the change record", "a small item has no Codex stage"]}
print("post310:", n0, "->", len(t), "applied", applied, "managed", count(MANAGED), "project", count(PROJECT), held(PROJECT), "guards", len(GUARDS), left)

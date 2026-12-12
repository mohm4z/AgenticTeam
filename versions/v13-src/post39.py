# v3.9 static changes of the plan (Codex round 12): runs after post38.py on PLAN_OUT.
import io, os, sys, html
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(1, os.path.join(os.path.dirname(HERE), "v14")); sys.path.insert(2, os.path.join(os.path.dirname(HERE), "v12"))
import texts38 as old
from texts39 import MANAGED, PROJECT, GUARDS, MANIFEST, count, held, holders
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

# ---- R9 #1: the static paragraph still put the claim generation beside the evidence ----
rep("and the launcher, outside the agent's writable checkout, adds the bound Claim generation as its own field at the push;",
    "and the claim generation and verify.json's digest go only into the launcher's publication record, frozen at the push outside the agent's writable checkout and posted after the PR opens, never into the report;")

# ---- section 6: the record's timing and binding, the docs branch, GRC, the manifests ----
rep("or when the publication record, which the launcher posts at the push as a PR status under its own service identity, bound to the item, the source SHA and the target, is missing or mismatched,",
    "or when the publication record, which the launcher freezes at the push and posts after the PR opens as a required PR status under its own service identity, bound to the PR, its iteration, the item, the source SHA and the target, is missing or mismatched, or verify.json is not attached to the validation run,")
rep("Before completion it re-reads the current PR description's digest, even when the source SHA is unchanged,",
    "Immediately before completion it re-reads the current PR description, the claim and the evidence, even when both SHAs are unchanged (a fixture edits only the description of a green PR),")
rep("for any source branch that names a claimed item, <code>hotfix/*</code> included,",
    "for any source branch that names a claimed item, <code>docs/*</code> and <code>hotfix/*</code> included (a docs branch's record is the design attestation),")
rep("compliance evidence; exceptions with an owner and an expiry</td>",
    "compliance evidence; exceptions with an owner and an expiry; the digest-bound record of unresolved findings (owner, missing evidence, the officer's disposition), a material one without a disposition blocking</td>")
rep("the authorized artifact: the run's manifest the change record names (source SHA, digest, bundle, flags, configuration); the run writes the deployment receipt",
    "the authorized artifact: its immutable build manifest (source commit and tree, digest, bundle, items, full-suite receipt) and the deployment envelope written after the change record's authorization (flags, configuration, target, window); deploy-gate compares each field with its own source, and the run writes the deployment receipt with both ids")
rep("promoted SIT → QA → UAT → pre-production → GRC → production, never rebuilt;",
    "promoted SIT → QA → UAT → pre-production → GRC → production, never rebuilt; deploy-gate's one protected manifest check reads the candidate's immutable build manifest before its first deployment and at every promotion, and its rollback mode passes a known-good build manifest under the recorded rollback authorization;")

# ---- section 7: the decision table in three decisions ----
a = t.find('  <h3>The review decision table</h3>\n'); b = t.find('</tbody></table></div>\n', a)
assert a > 0 and b > a
CLS = [
 ("Baseline", "<code>docs/adr/**</code>, <code>contracts/**</code> and <code>specs/&lt;feature&gt;/SPEC.md</code> on the design branch", "The Codex argue, two rounds at most", "None", "The lead, with the argue's verdict", "Waits for Codex"),
 ("Risk", "<code>contracts/**</code> (contract), <code>**/Migrations/**</code> or <code>**/Seeding/**</code> (migration), <code>**/Security/**</code> or <code>**/Auth/**</code> (auth), or a tag the SA or the lead sets on the item (concurrency, data-loss)",
  "The Codex critic argues the lane spec", "The Codex critic, required", "The Codex critic takes the lead's independent slot", "Waits for Codex"),
 ("Small", "Every changed path matches the project's label files (resolved from <code>**/i18n/*.json</code>) or <code>**/*.md</code>, excluding <code>contracts/**</code>, <code>docs/adr/**</code>, <code>docs/rules/**</code>, <code>specs/**</code>, <code>CHANGELOG.md</code> and <code>RELEASE*.md</code>, and no risk glob matches",
  "The developer alone, unless decision 2 applies", "None", "The standard pr-reviewer", "Unaffected: no Codex stage"),
 ("Ordinary", "Anything else", "The developer alone, unless decision 2 applies", "The Codex critic", "The standard pr-reviewer; in the lead's office the blind one",
  "The lead may defer the hunt on the item, with the reason; a deferred hunt is recorded, never counted as done"),
]
rows = "".join(f"<tr><td><b>{a1}</b></td><td>{b1}</td><td>{c1}</td><td>{d1}</td><td>{e1}</td><td>{f1}</td></tr>" for a1, b1, c1, d1, e1, f1 in CLS)
DT = ('  <h3>The review decision table</h3>\n'
      '  <p style="margin:0 0 8px">The launcher takes three decisions in order. <b>1 · The change class</b>: the first matching row below, by '
      'the exact globs the project resolves; a risk glob always wins over a small one. <b>2 · Spec materiality</b>: for a small or ordinary item, '
      'the Codex critic argues the lane spec when spec-check finds it changed materially since the baseline (an acceptance criterion, a contract, a '
      'state or a business rule). <b>3 · Quota</b>: when Codex refuses for quota or billing, the last column applies; a same-family fallback is '
      'recorded as one, never as a cross-family pass. The table and its globs ship in the factory release with its fixtures, so a change to them '
      'is a factory PR. The launcher never credits a required verdict whose recorded model id is missing or outside the stage\'s policy.</p>\n'
      f'  <div class="tablewrap"><table><thead><tr><th>Class</th><th>Globs</th><th>Spec review</th><th>Hunt</th><th>Review slot</th><th>If Codex refuses</th></tr></thead><tbody>{rows}</tbody></table></div>\n'
      '  <p style="margin:0 0 8px">Fixtures: a label-only diff is small; a label and a migration are risk; a change under <code>docs/adr/</code> or '
      '<code>docs/rules/</code> is never small; a small item whose spec changed materially is argued; a quota refusal on a risk item waits; a quota '
      'refusal on an ordinary item lets the lead defer the hunt, and the deferral is recorded.</p>\n')
t = t[:a] + DT + t[b + len('</tbody></table></div>\n'):]; applied += 1

# ---- section 9: the research check on the * row ----
rep("and any research call (the Learn MCP, web search or fetch) whose actual arguments carry a listed project identifier; tests show the same identifier refused in a Learn query and accepted in an authorised Azure DevOps read and in a local prompt.",
    "; the research identifier check sits on the <code>*</code> row, since a web search or a fetch is not an MCP call.")
rep("every mutating Azure DevOps MCP method, ;", "and every mutating Azure DevOps MCP method;")
rep("Catch-all: runs on every call and denies an unknown agent and any tool",
    "Catch-all: runs on every call and denies an unknown agent, a research call matched by tool and method (the Learn MCP, WebSearch, WebFetch) whose actual arguments carry a listed project identifier (tests: the same identifier refused in a Learn query, a web search and a fetch, and accepted in an authorised Azure DevOps read and in a local prompt; the writer's session has no research tools at all), and any tool")

# ---- section 10: the rules files, the catalogue, the holders ----
rep(E(old.MANAGED), E(MANAGED))
rep(E(old.PROJECT), E(PROJECT))
rep("They run in every PR validation among the tests test-select picks.", "They run in every PR validation among the tests test-select picks, where their applicability predicate holds.")
rep(E(old.MANIFEST), E(MANIFEST))
gnames = {g[0] for g in GUARDS}
def is_guard(h): return any(x.strip() in gnames for x in h.split(","))
def grow(g): return f"<tr><td><code>{E(g[0])}</code></td><td>{E(g[1])}</td><td>{E(g[2])}</td><td>{E(g[3])}</td></tr>"
for go, gn in zip(old.GUARDS, GUARDS):
    if go != gn: rep(grow(go), grow(gn))
def hrows(H): return "".join(f"<tr><td><code>{E(i)}</code></td><td>{E(r)}</td><td>{'; '.join(('<code>' + E(h) + '</code>') if is_guard(h) else E(h) for h in hs)}</td></tr>" for i, r, hs in H)
rep(hrows(old.holders(old.PROJECT)), hrows(holders(PROJECT)))
rep("<code>RulesFilesAgreeTests</code> checks that every id is in the rules file, its detail file and this table, and that every guard-held id is in the catalogue above.",
    "<code>RulesFilesAgreeTests</code> checks every declared rule-to-holder pair: each is in the rules file, its detail file and this table, and each guard-held pair is in the catalogue above; a fixture removes one of two guards mapped to the same id.")

# ---- section 11: one worktree predicate on both paths ----
rep("removes one only when it is unclaimed, its evidence is archived, and its change is merged or a disposition is recorded that accounts for its local commits, dirty and untracked changes and recovery checkpoints; age alone never qualifies.",
    "removes one only when it is unclaimed, its evidence is archived, and either its landing accounts for every local commit, dirty and untracked change and recovery checkpoint or a recorded salvage or discard disposition does; a merge alone or age alone never qualifies.")

# ---- section 12: the writer's legs, stated as they are ----
rep('Every role must lack at least one of the three legs (Willison; Meta\'s "Rule of Two").',
    'Every role must lack at least one of the three legs (Willison; Meta\'s "Rule of Two"). The writer session is the one recorded exception: it keeps a narrowed outbound leg (fixed package hosts and the project\'s own test environments, with no research tool and no free-form web request), and its row claims no more than that.')
rep("<td>Tickets, docs, web</td><td>Only allow-listed hosts for sandboxed commands; Playwright and Microsoft Learn MCP, which run outside the sandbox, reach only localhost, the test environments and learn.microsoft.com through the MCP host's own allow-list; no Azure writes</td><td><b>Outbound restricted</b>, not removed (an allow-listed host is still outbound)</td>",
    "<td>Tickets, docs (no web: research is a separate session)</td><td>Only allow-listed package hosts for sandboxed commands; Playwright MCP reaches only localhost and the test environments through the MCP host's own allow-list; no Learn MCP, web search or fetch; no Azure writes</td><td><b>Outbound narrowed</b>, not removed: the recorded exception; research goes to the clean research session through a sanitized, person-approved brief</td>")

io.open(P, "w", encoding="utf-8", newline="\n").write(t)
left = {w: t.count(w) for w in ["adds the bound Claim generation", "posts at the push as a PR status", "re-reads the current PR description's digest",
        "the run&#x27;s manifest the change record", "Tickets, docs, web", "its change is merged or a disposition", "every guard-held id is in the catalogue",
        "Learn query and accepted", "release manifest", "data tag"]}
print("post39:", n0, "->", len(t), "applied", applied, "managed", count(MANAGED), "project", count(PROJECT), held(PROJECT), "guards", len(GUARDS), left)

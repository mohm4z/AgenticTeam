# v3.8 static changes of the plan (Codex round 11): runs after post37.py on PLAN_OUT.
import io, os, sys, html
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(1, os.path.join(os.path.dirname(HERE), "v12"))
import texts37 as old
from texts38 import MANAGED, PROJECT, GUARDS, PATHRULES, MANIFEST, count, held, holders
P = os.environ["PLAN_OUT"]
t = io.open(P, encoding="utf-8").read(); n0 = len(t)
E = html.escape
ml, mr = count(MANAGED); pl, pr = count(PROJECT); pids, pheld = held(PROJECT)
applied = 0

def rep(o, n, k=1):
    global t, applied
    for a, b in ((o, n), (o.replace("'", "&#x27;"), n.replace("'", "&#x27;"))):
        if t.count(a) == k:
            t = t.replace(a, b); applied += 1; return
    sys.exit(f"found {t.count(o)}/{t.count(o.replace(chr(39), '&#x27;'))}, expected {k}: {o[:100]!r}")

# ---- section 6: the claim, the protected validation ----
rep("and no other active item for the developer.",
    "and no other active item for the developer unless the lead's exception is recorded on the item. The cap is checked at claim and again by the stale-claim report: two concurrent claims from two PCs can both pass until the report catches them.")
rep("A PR that changes its own <code>verify</code> cannot skip the protected checks: CI runs the factory's pinned copy.",
    "A PR that changes its own <code>./verify</code> changes nothing the checks run: the launcher and CI run the factory's pinned entry point directly.")
rep("for a <code>feature/*</code>, <code>bugfix/*</code>, <code>fix/*</code> or <code>forward-port/*</code> source,",
    "for any source branch that names a claimed item, <code>hotfix/*</code> included,")
rep("or when the publication record's Claim generation, which the launcher writes at the push beside the frozen report's and verify.json's digests, is not the item's current one, read from the item, or a digest does not match.",
    "or when the publication record, which the launcher posts at the push as a PR status under its own service identity, bound to the item, the source SHA and the target, is missing or mismatched, its Claim generation is not the item's current one, read from the item, or a digest does not match. Before completion it re-reads the current PR description's digest, even when the source SHA is unchanged, and it checks the committed diff against the item's paths, the item id in each introduced commit, and the PR title and work-item link.")

# ---- section 7: where ARGUE.md lives; the decision table ----
rep("(<code>docs/adr/</code> for the Feature baseline, which the SA's write hook allows; <code>specs/&lt;feature&gt;/</code> for a lane spec)",
    "(<code>docs/adr/</code> and <code>specs/&lt;feature&gt;/</code> for the Feature baseline, which the SA's write hook allows; <code>specs/&lt;feature&gt;/tasks/&lt;item-id&gt;/</code> for a lane spec)")
ROWS = [
 ("1", "The Feature baseline: <code>docs/adr/</code>, <code>contracts/</code>, <code>specs/&lt;feature&gt;/SPEC.md</code>", "The Codex argue, two rounds at most", "None", "The lead, with the argue's verdict"),
 ("2", "A risk tag: a path under <code>contracts/**</code> (contract), <code>**/Migrations/**</code> or <code>**/Seeding/**</code> (migration), <code>**/Security/**</code> or <code>**/Auth/**</code> (auth), or a tag the SA or the lead sets on the item (concurrency, data-loss)",
  "The Codex critic argues the lane spec", "The Codex critic, required", "The Codex critic takes the lead's independent slot"),
 ("3", "Small: every path matches the small patterns (the label file, and Markdown documents outside <code>contracts/</code>, <code>docs/adr/</code>, <code>docs/rules/</code> and the release files) and no risk pattern matches",
  "The developer alone", "None", "The standard pr-reviewer"),
 ("4", "Anything else", "The developer alone, unless the spec changed materially since the baseline", "The Codex critic; only the lead may defer it, on the item, with the reason",
  "The standard pr-reviewer; in the lead's office the blind one"),
 ("5", "Codex refuses for quota or billing", "Rows 1 and 2 wait for Codex", "Row 4's hunt waits unless the lead defers it; a deferred hunt is never counted as done",
  "A same-family fallback is recorded as one, never as a cross-family pass"),
]
drows = "".join(f"<tr><td>{a}</td><td>{b}</td><td>{c}</td><td>{d}</td><td>{e}</td></tr>" for a, b, c, d, e in ROWS)
DT = ('  <h3>The review decision table</h3>\n'
      '  <p style="margin:0 0 8px">The launcher reads it in order and the first matching row decides; a risk pattern always wins over a small one. '
      'It ships in the factory release with its fixtures, so a change to it is a factory PR. The fixtures: a label-only diff routes to row 3; a label '
      'and a migration route to row 2; a change under <code>docs/adr/</code> or <code>docs/rules/</code> is never small; a quota refusal on a migration '
      'task waits. The launcher never credits a required verdict whose recorded model id is missing or outside the stage\'s policy.</p>\n'
      f'  <div class="tablewrap"><table><thead><tr><th>Order</th><th>When</th><th>Spec review</th><th>Hunt</th><th>Review slot</th></tr></thead><tbody>{drows}</tbody></table></div>\n')
rep("a push after it resets the approval and reopens the review.</p>\n    </div>\n  </div>\n",
    "a push after it resets the approval and reopens the review.</p>\n    </div>\n  </div>\n" + DT)

# ---- section 9: the hooks ----
rep("project identifiers are checked on the outbound MCP and web calls, not here,",
    "project identifiers are checked on the research calls (the Learn MCP, web search and fetch), not here,")
rep("each supported client and runtime is qualified with a file replaced between the scan and the insertion, a timeout and a scanner failure, and insertion stays on only where the client consumes the scanned snapshot itself;",
    "each supported client and runtime pair is qualified in Phase 0 with a file replaced between the scan and the insertion, a timeout and a scanner failure; automatic insertion is off until the pair passes all three, and otherwise the person attaches the scanned snapshot by its path, the explicit route;")
rep("and any outbound MCP or web call whose actual arguments carry a listed project identifier (the research egress check).",
    "and any research call (the Learn MCP, web search or fetch) whose actual arguments carry a listed project identifier; tests show the same identifier refused in a Learn query and accepted in an authorised Azure DevOps read and in a local prompt.")
rep("with what actually ran recorded; all matching hooks",
    "with what actually ran recorded; the launcher resolves the same policy for a direct start and never credits a required verdict whose recorded model id is missing or outside it; all matching hooks")

# ---- section 10: the counts, the rules files, the catalogue, the holders, the path rules ----
rep("the organisation file is 43 lines and the project file 41.", f"the organisation file is {ml} lines and the project file {pl}.")
rep(E(old.MANAGED), E(MANAGED))
rep(E(old.PROJECT), E(PROJECT))
rep("- Verify with: `./verify`, the one entry\n  point; CI runs the factory's pinned copy", "- Verify with: `./verify`; it runs the\n  factory's pinned entry point, as CI does")

gnames = {g[0] for g in GUARDS}
def is_guard(h): return any(x.strip() in gnames for x in h.split(","))
H = holders(PROJECT)
by_guard = sum(1 for _, _, hs in H if any(is_guard(h) for h in hs))
a = t.find('  <h3>The guard catalogue the project template ships</h3>\n')
p_h = t.find(f'  <h3>The {len(PATHRULES)} path rules (docs/rules/paths.md)</h3>\n', a)
b = t.find('</tbody></table></div>\n', p_h)
assert a > 0 and p_h > a and b > p_h
old_block = t[a:b + len('</tbody></table></div>\n')]
grows = "".join(f"<tr><td><code>{E(g)}</code></td><td>{E(i)}</td><td>{E(c)}</td><td>{E(f)}</td></tr>" for g, i, c, f in GUARDS)
hrows = "".join(f"<tr><td><code>{E(i)}</code></td><td>{E(r)}</td><td>{'; '.join(('<code>' + E(h) + '</code>') if is_guard(h) else E(h) for h in hs)}</td></tr>" for i, r, hs in H)
prows = "".join(f"<tr><td><code>{E(n)}</code></td><td><code>{E(g)}</code></td><td>{E(o)}</td><td>{E(i)}</td><td><code>{E(y)}</code></td><td><code>{E(x)}</code></td></tr>" for n, g, o, i, y, x in PATHRULES)
new_block = ('  <h3>The guard catalogue the project template ships</h3>\n'
  f'  <p style="margin:0 0 8px">{len(GUARDS)} guard tests for .NET and React, taken from a working project\'s own guard tests and adapted per project. '
  'Each holds the rule ids the template names and ships with a failing fixture that states what the guard observes. The rules file, its detail files, '
  'the holder table and this catalogue are generated from one mapping, and the folder is a protected path. They run in every PR validation among the '
  f'tests test-select picks. {E(MANIFEST)}</p>\n'
  f'  <div class="tablewrap"><table><thead><tr><th>Guard</th><th>Rule ids</th><th>Checks</th><th>Failing fixture: what the guard observes</th></tr></thead><tbody>{grows}</tbody></table></div>\n'
  '  <h3>Every rule id and its holder (docs/rules/holders.md)</h3>\n'
  f'  <p style="margin:0 0 8px">{pids} rules; {by_guard} are held at least in part by a guard test, and the rest by the baseline gate, the contract gate, '
  'the protected runner, the network policy or review, each named. <code>RulesFilesAgreeTests</code> checks that every id is in the rules file, its detail '
  'file and this table, and that every guard-held id is in the catalogue above.</p>\n'
  f'  <div class="tablewrap"><table><thead><tr><th>Id</th><th>Rule</th><th>Holder</th></tr></thead><tbody>{hrows}</tbody></table></div>\n'
  f'  <h3>The {len(PATHRULES)} path rules (docs/rules/paths.md)</h3>\n'
  '  <p style="margin:0 0 8px">Each file under <code>.claude/rules/</code> loads only when a matching path is read or edited. Its owner reviews a change to it, '
  'and a positive and a negative path prove the pattern; the critic\'s packet carries the ids of the rules its diff matches.</p>\n'
  f'  <div class="tablewrap"><table><thead><tr><th>Rule</th><th>Paths</th><th>Owner</th><th>Rule ids</th><th>Matches</th><th>Does not match</th></tr></thead><tbody>{prows}</tbody></table></div>\n')
assert t.count(old_block) == 1
t = t.replace(old_block, new_block); applied += 1

# ---- section 11: the trees, worktree retention ----
rep(f"templates/guard-tests/ the {len(old.GUARDS)} guards, each with its rule", f"templates/guard-tests/ the {len(GUARDS)} guards, each with its rule")
rep("specs/&lt;feature&gt;/        SPEC.md PLAN.md TASKS.md ARGUE.md\n",
    "specs/&lt;feature&gt;/        SPEC.md PLAN.md TASKS.md ARGUE.md\n  tasks/&lt;item-id&gt;/      SCOUT.md SPEC.md ARGUE.md (a lane)\n")
rep("Worktrees: the launcher, or the operator it names, deletes one only when it is clean and unclaimed and its evidence is archived; age and a merged branch alone never qualify.",
    "Worktrees: the launcher, or the operator it names, removes one only when it is unclaimed, its evidence is archived, and its change is merged or a disposition is recorded that accounts for its local commits, dirty and untracked changes and recovery checkpoints; age alone never qualifies.")

# ---- section 12: the guard's owner and the manifest check ----
rep("the split creates its writer task, and it shows as pending until its first protected pass.",
    "a task of the split owns it, its acceptance including the guard's first protected pass, and it shows as pending until that pass.")
rep("From then on it runs in every PR validation among the tests test-select picks, and the protected runner checks the guards it executed against the approved manifest.",
    "From then on it runs in every PR validation among the tests test-select picks; the protected runner's manifest check, a separately required status outside the guard inventory, compares the guards it executed with the approved manifest.")

# ---- section 15: the snapshot gate, the launcher-issued PASS, the hunt comparison ----
rep("        <li><b>Port before writing:</b>",
    "        <li><b>Mention snapshots:</b> the replaced-file, timeout and scanner-failure cases recorded for each supported client and runtime pair; automatic insertion stays off until a pair passes all three.</li>\n        <li><b>Port before writing:</b>")
rep("no PR without a PASS record keyed by the tree id;", "no PR without a PASS the launcher's runner issued, bound to the tree, the base and the factory release;")
rep("measured per account. A second reader, the lead or a developer from another lane, rechecks one in five refuted findings, and the same items' ordinary review is the comparison.",
    "measured per account. The second reader, named at kickoff and never the original refuter, rechecks one in five refuted findings; an ordinary-review verdict on the same pre-hunt revision is locked before the hunt's results are shown; the sampled refutations are judged independently and both routes are scored.")

io.open(P, "w", encoding="utf-8", newline="\n").write(t)
left = {w: t.count(w) for w in ["<code>feature/*</code>, <code>bugfix/*</code>", "on the outbound MCP and web calls", "insertion stays on only where",
        "the project file 41", "deletes one only when it is clean", "the split creates its writer task", "PASS record keyed by the tree id",
        "the 24 guards", "GuardManifestCheck</code></td>"]}
print("post38:", n0, "->", len(t), "applied", applied, "project", (pl, pids, pheld), "guards", len(GUARDS), "held by a guard", by_guard, left)

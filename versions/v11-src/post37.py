# v3.7 static changes of the plan (Codex round 10): runs after the v3.7 chain's post36.py on PLAN_OUT.
import io, os, sys, html
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(1, os.path.join(os.path.dirname(HERE), "v10"))
import texts36 as old
from texts37 import MANAGED, PROJECT, GUARDS, PATHRULES, count, held, holders
P = os.environ["PLAN_OUT"]
t = io.open(P, encoding="utf-8").read(); n0 = len(t)
E = html.escape
ml, mr = count(MANAGED); pl, pr = count(PROJECT); pids, pheld = held(PROJECT)
opl, _ = count(old.PROJECT); opids, _ = old.held(old.PROJECT)
applied = 0

def rep(o, n, k=1):
    global t, applied
    for a, b in ((o, n), (o.replace("'", "&#x27;"), n.replace("'", "&#x27;"))):
        if t.count(a) == k:
            t = t.replace(a, b); applied += 1; return
    sys.exit(f"found {t.count(o)}/{t.count(o.replace(chr(39), '&#x27;'))}, expected {k}: {o[:100]!r}")

# ---- section 2, step 14's static check: the publication record ----
rep("or when the evidence report's Claim generation, which the launcher adds at the push, is not the item's current one, read from the item.",
    "or when the publication record's Claim generation, which the launcher writes at the push beside the frozen report's and verify.json's digests, is not the item's current one, read from the item, or a digest does not match.")

# ---- section 3, principle 6: one SPEC.md per lane ----
rep("<code>SPEC.md</code>, <code>PLAN.md</code> and <code>TASKS.md</code> are versioned per Feature.",
    "<code>SPEC.md</code>, <code>PLAN.md</code> and <code>TASKS.md</code> are versioned per Feature under <code>specs/&lt;feature&gt;/</code>, and each lane writes its own <code>SPEC.md</code> under <code>specs/&lt;feature&gt;/tasks/&lt;item-id&gt;/</code>.")

# ---- section 9: the hooks ----
rep("Rejects a prompt that probably contains a secret (key, token, connection string), a personal record or a listed project identifier, before it leaves the PC and without logging it.",
    "Rejects a prompt that probably contains a secret (key, token, connection string) or a personal record, before it leaves the PC and without logging it; project identifiers are checked on the outbound MCP and web calls, not here, so a local project prompt may name the project.")
rep("that the scanned bytes are the bytes the client inserts is tested on the pinned client, or automatic insertion is turned off;",
    "each supported client and runtime is qualified with a file replaced between the scan and the insertion, a timeout and a scanner failure, and insertion stays on only where the client consumes the scanned snapshot itself;")
rep("Denies any MCP method not named on the calling agent's explicit tools list, and every mutating Azure DevOps MCP method.",
    "Denies any MCP method not named on the calling agent's explicit tools list, every mutating Azure DevOps MCP method, and any outbound MCP or web call whose actual arguments carry a listed project identifier (the research egress check).")
rep("<td>Checks the hand-off shape: RESULT · SCOPE · REUSE · CLEANUP · TESTS · MODELS · UNVERIFIED · RISKS.</td>",
    "<td>Checks a hand-off to people against the evidence-report shape (RESULT · SCOPE · REUSE · CLEANUP · TESTS · MODELS · UNVERIFIED · RISKS) and a machine artifact, chosen by its <code>artifact_type</code> field, against that type's versioned schema; advisory, so the PR evidence is validated again at publication, against the publication record.</td>")

# ---- section 10: the rules files, the holder table, the guards, the path rules ----
rep(f"written from the factory template ({opl} lines, {opids} rules, below)", f"written from the factory template ({pl} lines, {pids} rules, below)")
rep("a positive and a negative match fixture in <code>docs/rules/paths.md</code>;", "a positive and a negative match fixture in <code>docs/rules/paths.md</code>, printed below;")
rep(f"The project rules: the AGENTS.md template ({opl} lines, {opids} rules, each with its holder)", f"The project rules: the AGENTS.md template ({pl} lines, {pids} rules, each with its holder)")
rep(E(old.MANAGED), E(MANAGED))
rep(E(old.PROJECT), E(PROJECT))

gnames = {g[0] for g in GUARDS}
def is_guard(h): return any(x.strip() in gnames for x in h.split(","))
H = holders(PROJECT)
by_guard = sum(1 for _, _, hs in H if any(is_guard(h) for h in hs))
a = t.find('  <h3>The guard catalogue the project template ships</h3>\n'); b = t.find('</tbody></table></div>\n', a)
assert a > 0 and b > a
old_gt = t[a:b + len('</tbody></table></div>\n')]
grows = "".join(f"<tr><td><code>{E(g)}</code></td><td>{E(i)}</td><td>{E(c)}</td><td>{E(f)}</td></tr>" for g, i, c, f in GUARDS)
hrows = "".join(f"<tr><td><code>{E(i)}</code></td><td>{E(r)}</td><td>{'; '.join(('<code>' + E(h) + '</code>') if is_guard(h) else E(h) for h in hs)}</td></tr>" for i, r, hs in H)
prows = "".join(f"<tr><td><code>{E(n)}</code></td><td><code>{E(g)}</code></td><td>{E(o)}</td><td>{E(i)}</td><td><code>{E(y)}</code></td><td><code>{E(x)}</code></td></tr>" for n, g, o, i, y, x in PATHRULES)
new_gt = ('  <h3>The guard catalogue the project template ships</h3>\n'
  f'  <p style="margin:0 0 8px">{len(GUARDS)} templates for .NET and React, taken from a working project\'s own guard tests and adapted per project. '
  'Each holds the rule ids the template names and ships with a failing fixture that states what the guard observes. The rules file, its detail files, '
  'the holder table and this catalogue are generated from one mapping, and the folder is a protected path. The protected runner compares the guards it '
  'executed, and their outcomes, with the approved manifest, so a skipped or removed guard fails, the agreement test included; a removal from the '
  'manifest needs the lead\'s review. They run in every PR validation among the tests test-select picks.</p>\n'
  f'  <div class="tablewrap"><table><thead><tr><th>Guard</th><th>Rule ids</th><th>Checks</th><th>Failing fixture: what the guard observes</th></tr></thead><tbody>{grows}</tbody></table></div>\n'
  '  <h3>Every rule id and its holder (docs/rules/holders.md)</h3>\n'
  f'  <p style="margin:0 0 8px">{pids} rules; {by_guard} are held at least in part by a guard test, and the rest by the baseline gate, the protected runner, '
  'the network policy or review, each named. <code>RulesFilesAgreeTests</code> checks that every id is in the rules file, its detail file and this table, '
  'and that every guard-held id is in the catalogue above.</p>\n'
  f'  <div class="tablewrap"><table><thead><tr><th>Id</th><th>Rule</th><th>Holder</th></tr></thead><tbody>{hrows}</tbody></table></div>\n'
  f'  <h3>The {len(PATHRULES)} path rules (docs/rules/paths.md)</h3>\n'
  '  <p style="margin:0 0 8px">Each file under <code>.claude/rules/</code> loads only when a matching path is read or edited. Its owner reviews a change to it, '
  'and a positive and a negative path prove the pattern; the critic\'s packet carries the ids of the rules its diff matches.</p>\n'
  f'  <div class="tablewrap"><table><thead><tr><th>Rule</th><th>Paths</th><th>Owner</th><th>Rule ids</th><th>Matches</th><th>Does not match</th></tr></thead><tbody>{prows}</tbody></table></div>\n')
assert t.count(old_gt) == 1
t = t.replace(old_gt, new_gt); applied += 1

# ---- section 11: the factory repo tree ----
rep(f"templates/guard-tests/ the {len(old.GUARDS)} guards, each with its rule", f"templates/guard-tests/ the {len(GUARDS)} guards, each with its rule")
rep("    factory-lead/        the lead's triage and merge briefs\n", "    factory-lead/        triage, merge briefs, release cut\n")
rep("    factory-qa/          test plan, cases, e2e, UAT\n", "    factory-qa/          test plan, cases, e2e, regression\n")
rep("    factory-release/     release cut, smoke, rollback\n",
    "    factory-release/     deploy and migration gates, smoke,\n                         rollback, the go/no-go brief\n")

# ---- section 12: the guard list starts at the design ----
rep("Every project rule a machine can check is a guard test from the design on (the dependency direction, one data-access home per table, the error catalogue, the response envelope, forbidden direct calls, the rules file agreeing with its detail files), run in every PR validation among the tests test-select picks.",
    "Every project rule a machine can check gets a guard (the dependency direction, one data-access home per table, the error catalogue, the response envelope, forbidden direct calls, the rules file agreeing with its detail files): the SA names each new one in the design PR's sign-off with its invariant, failing example and owner, the split creates its writer task, and it shows as pending until its first protected pass. From then on it runs in every PR validation among the tests test-select picks, and the protected runner checks the guards it executed against the approved manifest.")

# ---- section 15: every pack in the rollout; the hunt pilot's second reader ----
rep("        <li><code>factory-azdo</code>: splitter, lead-assistant, the scheduled digest</li>\n",
    "        <li><code>factory-azdo</code>: splitter, lead-assistant, the scheduled digest</li>\n"
    "        <li><code>factory-spec</code> + <code>factory-lead</code>: the lane specs, triage, the merge briefs and the release cut</li>\n"
    "        <li><code>factory-qa</code>, <code>factory-release</code>, <code>factory-grc</code>: the tests, the release gates and the evidence</li>\n"
    "        <li><code>factory-research</code>: under its clean research profile</li>\n")
rep("A skill gets an eval when it is released or changed, not the whole pack at once.",
    "Each skill is defined in one pack, which enters in its phase, and other roles call it from there. A skill gets an eval when it is released or changed, not the whole pack at once.")
rep("reviewer minutes and seat usage, measured per account.</li>",
    "reviewer minutes and seat usage, measured per account. A second reader, the lead or a developer from another lane, rechecks one in five refuted findings, and the same items' ordinary review is the comparison.</li>")

io.open(P, "w", encoding="utf-8", newline="\n").write(t)
left = {w: t.count(w) for w in ["listed project identifier, before", "Checks the hand-off shape", "is tested on the pinned client",
        "Claim generation, which the launcher adds", f"({opl} lines, {opids} rules, below)", "release cut, smoke, rollback",
        "is a guard test from the design on", f"the {len(old.GUARDS)} guards"]}
print("post37:", n0, "->", len(t), "applied", applied, "project", (pl, pids, pheld), "guards", len(GUARDS), "held by a guard", by_guard,
      "path rules", len(PATHRULES), left)

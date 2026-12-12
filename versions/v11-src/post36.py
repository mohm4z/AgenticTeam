# v3.6 static changes of the plan (Codex round 9), the v3.7 chain's copy: runs after post35.py on PLAN_OUT.
import io, os, sys, html
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "v10")); sys.path.insert(1, os.path.join(os.path.dirname(HERE), "v8"))
import texts35 as old
from texts36 import MANAGED, PROJECT, GUARDS, count, held
P = os.environ["PLAN_OUT"]
t = io.open(P, encoding="utf-8").read(); n0 = len(t)
E = html.escape
ml, mr = count(MANAGED); pl, pr = count(PROJECT); pids, pheld = held(PROJECT)
oml, omr = count(old.MANAGED); opl, opr = count(old.PROJECT)

def rep(o, n, k=1):
    global t
    c = t.count(o)
    if c != k: sys.exit(f"found {c}, expected {k}: {o[:100]!r}")
    t = t.replace(o, n)

# ---- section 10: the lede ----
rep(f"the organisation file is {oml} lines and the project file {opl}.", f"the organisation file is {ml} lines and the project file {pl}.")

# ---- the ladder gains who enforces each rung, and when ----
LAD_ROWS = [
 ("k-enforce", "1 · Guard test", "Anything the code or the tree can be checked for; it fails the PR and needs no reader", "The protected PR validation, at the PR: after the edit, so it cannot stop a disclosure", "One type per file, the error catalogue, one repository per table"),
 ("k-enforce", "2 · Hook", "What a session may do; it blocks before the act and fails closed", "The client, before each tool call", "No force-push, no staging outside the item's paths, the effective model checked"),
 ("k-enforce", "3 · Factory CLI step", "Order and state; the state machine refuses the wrong step", "The launcher and Boards, at each transition", "Claim, the approved plan, verify on the tree id, test-select"),
 ("k-advisory", "4 · Skill", "A procedure one role needs at one moment, loaded on demand", "The agent, when the skill loads: advisory", "The scout, the hunt, verify-report, a schema change"),
 ("k-writer", "5 · Path rule", "What matters only inside some folders, loaded when a matching file is read or edited", "The client, when a matching file is read: advisory", "Migrations, repositories, client pages"),
 ("k-writer", "6 · Project file", "The project's design every session needs; each rule has an id and its holder", "Every session, at start: advisory; its ids are held by the rungs above", "Dependency direction, the response envelope"),
 ("k-writer", "7 · Organisation file", "How everyone works, in every project", "Every session, at start: advisory", "UNVERIFIED, one item one PR, the author never reviews itself"),
]
a = t.find('<h3>Where a rule lives: the ladder</h3>'); b = t.find('</table>', a)
assert a > 0 and b > a
old_lad = t[a:b]
new_lad = ('<h3>Where a rule lives: the ladder</h3>\n'
  '  <p style="margin:0 0 8px">A rule goes on the highest rung that can hold it; a sentence in a rules file is the last resort, not the first. '
  'What must be prevented rather than detected (a disclosure, Azure authority, an unauthorized publish) is held below the ladder, by ACLs, '
  'isolation and the protected pipeline checks of section 6.</p>\n  <div class="tablewrap">\n  <table>\n'
  '    <thead><tr><th>Rung</th><th>Holds</th><th>Enforced by, and when</th><th>Example</th></tr></thead>\n    <tbody>\n'
  + "".join(f'      <tr><td><span class="pill {k}">{E(r)}</span></td><td>{E(h)}</td><td>{E(w)}</td><td>{E(x)}</td></tr>\n' for k, r, h, w, x in LAD_ROWS)
  + '    </tbody>\n  ')
assert t.count(old_lad) == 1
t = t.replace(old_lad, new_lad)

# ---- the layer table ----
rep(f"The organisation rules file ({oml} lines, {omr} rules, below)", f"The organisation rules file ({ml} lines, {mr} rules, below)")
rep("Codex's global <code>AGENTS.md</code> in its home folder. A developer cannot exclude it. It is guidance: what a machine can check in it is enforced by the hooks and the managed settings.",
    "Codex's global <code>AGENTS.md</code> under a <code>CODEX_HOME</code> the launcher pins. A developer cannot exclude Claude's copy; it is provisioned inside each WSL distro or container and checked after every rebuild. Codex reads the first non-empty global file under its effective home, so the critic gets its own read-only profile (the common core without the writer rules: fix, register, clean up) and the launcher checks the effective instruction chain at each launch. It is guidance: what a machine can check in it is enforced by the hooks, the managed settings and the launcher.")
rep(f"written from the factory template ({opl} lines, {opr} rules, below): the project's design, contract, data, runtime and screen rules, each line naming the guard test that holds it,",
    f"written from the factory template ({pl} lines, {pids} rules, below): the project's design, contract, data, runtime and screen rules, each with a stable id and its holder (a guard test, the launcher, the network policy or review),")
rep("<code>integrations</code> (contracts and their mocks) and <code>seed</code>; a service may add its own</td>",
    "<code>integrations</code> (contracts and their mocks) and <code>seed</code>; a service may add its own. Each has real globs, an owner and a positive and a negative match fixture in <code>docs/rules/paths.md</code>; Codex has no path selection of its own, so the critic's packet carries the ids of the rules its diff matches</td>")

# ---- the two cards ----
rep(f"The organisation rules: the managed file ({oml} lines, {omr} rules)", f"The organisation rules: the managed file ({ml} lines, {mr} rules)")
rep(f"The project rules: the AGENTS.md template ({opl} lines, {opr} rules)", f"The project rules: the AGENTS.md template ({pl} lines, {pids} rules, each with its holder)")
rep(E(old.MANAGED), E(MANAGED))
rep(E(old.PROJECT), E(PROJECT))

# ---- the root CLAUDE.md skeleton ----
rep("- Verify locally with: `./verify.ps1 -Changed`\n  (CI runs the protected gate, not this file)",
    "- Verify with: `./verify`, the one entry\n  point; CI runs the factory's pinned copy")
rep("- Report shape: RESULT · SCOPE · REUSE ·\n  CLEANUP · TESTS · MODELS · UNVERIFIED ·\n  RISKS</pre>",
    "- Hand-offs to people: the evidence-report\n  schema; machine artifacts keep their own</pre>")

# ---- the guard catalogue: ids and failing fixtures ----
a = t.find('  <h3>The guard tests the project template ships</h3>\n'); b = t.find('</tbody></table></div>\n', a)
assert a > 0 and b > a
old_gt = t[a:b + len('</tbody></table></div>\n')]
rows = "".join(f"<tr><td><code>{E(g)}</code></td><td>{E(i)}</td><td>{E(c)}</td><td>{E(f)}</td></tr>" for g, i, c, f in GUARDS)
new_gt = ('  <h3>The guard catalogue the project template ships</h3>\n'
  f'  <p style="margin:0 0 8px">{len(GUARDS)} templates for .NET and React, taken from a working project\'s own guard tests and adapted per project. '
  'Each holds the rule ids the template names and ships with a failing fixture that proves it can fail; the rules file, its detail files and this catalogue '
  'are generated from one mapping, the folder is a protected path, and removing or skipping a required guard fails <code>RulesFilesAgreeTests</code>. '
  'They run in every PR validation among the tests test-select picks.</p>\n'
  f'  <div class="tablewrap"><table><thead><tr><th>Guard</th><th>Rule ids</th><th>Checks</th><th>Failing fixture</th></tr></thead><tbody>{rows}</tbody></table></div>\n')
assert t.count(old_gt) == 1
t = t.replace(old_gt, new_gt)

# ---- section 11: the factory repo and each project repo ----
rep("    factory-research/    deep-research, MS Learn MCP",
    "    factory-research/    deep-research, MS Learn MCP\n"
    "    factory-lead/        the lead's triage and merge briefs\n"
    "    factory-qa/          test plan, cases, e2e, UAT\n"
    "    factory-release/     release cut, smoke, rollback\n"
    "    factory-grc/         SBOM, scans, exceptions, evidence")
rep("  cli/                   factory claim|release|reassign|publish,\n                         spec-check, test-select, digest",
    "  cli/                   factory claim|release|reassign|publish|\n                         pr-prep (human, credentialed);\n                         verify, spec-check, test-select (none);\n                         digest (the scheduled job)")
rep("                         .claude/settings.json, rules, verify.ps1\n  templates/guard-tests/ the 19 guard tests, .NET and React",
    f"                         .claude/settings.json, rules, verify\n  templates/guard-tests/ the {len(GUARDS)} guards, each with its rule\n                         ids and failing fixture")
rep(".claude/rules/*.md      path-scoped rules", ".claude/rules/*.md      path rules; globs, owners and match\n                        fixtures in docs/rules/paths.md")
rep("specs/&lt;feature&gt;/        spec.md plan.md tasks.md ARGUE.md", "specs/&lt;feature&gt;/        SPEC.md PLAN.md TASKS.md ARGUE.md")
rep("verify.ps1              local convenience; CI calls the\n                        protected gate entry point",
    "verify                  the one entry point, credential-free;\n                        CI runs the factory's pinned copy")
rep("<li>The launcher refuses to start a writer session when a pin is missing or does not match.</li>",
    "<li>The launcher refuses to start a writer session when a pin is missing or does not match.</li>\n"
    "        <li>Worktrees: the launcher, or the operator it names, deletes one only when it is clean and unclaimed and its evidence is archived; age and a merged branch alone never qualify.</li>")

# ---- section 6: one spelling of the spec files ----
rep("<code>spec.md</code>, <code>plan.md</code> and <code>tasks.md</code> are versioned per", "<code>SPEC.md</code>, <code>PLAN.md</code> and <code>TASKS.md</code> are versioned per")
rep("A PR that changes its own <code>verify.ps1</code> cannot skip the protected checks.", "A PR that changes its own <code>verify</code> cannot skip the protected checks: CI runs the factory's pinned copy.")

# ---- section 9: the hooks ----
rep("Rejects a prompt, or an @-mentioned file or folder in it, that probably contains a secret (key, token, connection string) or a personal record, before it leaves the PC and without logging it;",
    "Rejects a prompt that probably contains a secret (key, token, connection string), a personal record or a listed project identifier, before it leaves the PC and without logging it. Each @-mention is resolved and a bounded snapshot scanned; an unreadable, linked, oversized or folder mention is refused with its path, never its content; that the scanned bytes are the bytes the client inserts is tested on the pinned client, or automatic insertion is turned off;")
rep("the <code>factory</code> CLI, <code>az repos pr</code> commands",
    "the <code>factory</code> CLI's credentialed commands (claim, release, reassign, publish, pr-prep), <code>az repos pr</code> commands")
rep("and an Agent call that names no model is refused; all matching hooks run together",
    "and an Agent call is checked by its effective model (the definition's pin or the call's override) against the stage's policy, with what actually ran recorded; all matching hooks run together")
rep("The deny rules live in one data file per agent class with their own tests,",
    "The deny rules are keyed by the trusted role and invocation profile within each agent class (the BA's MCP reads are not the spec-writer's), with an allowed and a denied case per role in their own tests,")
# v3.7: the developer cards' factory CLI line is the model's (patch37), not edited here

# ---- section 13: the hunt and its three outcomes ----
rep("the hunter of every task but a small one, after the coder (the pr-reviewer refutes each finding)",
    "the hunter of every task the launcher does not classify small, after the coder (the pr-reviewer answers each finding confirmed, refuted with evidence or unresolved; an unresolved one goes to a test or to the lead)")

# ---- section 15: the port order, provenance, the CLI ----
rep("· publish (commit exactly the listed paths, merge the base in, no PR without a PASS record keyed by the tree id) ·",
    "· publish (the lead's idempotent Boards items) and pr-prep (commit exactly the listed paths, merge the base in, no PR without a PASS record keyed by the tree id; the human opens the PR) ·")
rep("Each lands with its own tests in the factory repo.</li>",
    "Each lands with its own tests in the factory repo and records its source revision, reuse permission, dependencies, imported tests and local changes; the stub tests stay, and installed-client tests on each runtime and a multi-PC exercise (the author, the deputy, a competing claimant, an interrupted publisher) pass before an operation is enabled.</li>")
rep("<code>claim</code>, <code>release</code>, <code>reassign</code> (the lead's) and <code>publish</code>, keyed by Feature ID + task key, with reconcile-before-create.</li>",
    "<code>claim</code>, <code>release</code>, <code>reassign</code> (the lead's), <code>publish</code> (the lead's Boards items) and <code>pr-prep</code> (Git, under the developer's credential), keyed by Feature ID + task key, with reconcile-before-create; <code>verify</code>, <code>spec-check</code> and <code>test-select</code> need no credential.</li>")
rep("<li><b>Port before writing:</b>",
    "<li><b>The hunt's exit criteria:</b> it becomes routine only when the pilot shows it beats the current review on useful defects, false dismissals, reviewer minutes and seat usage, measured per account.</li>\n        <li><b>Port before writing:</b>")

io.open(P, "w", encoding="utf-8", newline="\n").write(t)
left = {w: t.count(w) for w in ["verify.ps1", "spec.md", "19 guard", "cannot exclude it", "names no model is refused", "one data file per agent class", "but a small one", "or dropped"]}
print("post36:", n0, "->", len(t), "managed", (ml, mr), "project", (pl, pids, pheld), "guards", len(GUARDS), left)

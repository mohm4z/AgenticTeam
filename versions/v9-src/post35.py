# v3.5 static changes of the plan: the rules files (section 10), the factory repo (11), the porting order (15), one report shape.
import io, os, sys, html
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from texts35 import MANAGED, PROJECT, count
P = os.environ["PLAN_OUT"]
t = io.open(P, encoding="utf-8").read(); n0 = len(t)
E = html.escape
ml, mr = count(MANAGED); pl, pr = count(PROJECT)

def rep(o, n):
    global t
    c = t.count(o)
    if c != 1: sys.exit(f"found {c}: {o[:90]!r}")
    t = t.replace(o, n)

# ---- section 10: the lede and the ladder ----
LADDER = '''<h3>Where a rule lives: the ladder</h3>
  <p style="margin:0 0 8px">A rule goes on the highest rung that can hold it; a sentence in a rules file is the last resort, not the first.</p>
  <div class="tablewrap">
  <table>
    <thead><tr><th>Rung</th><th>Holds</th><th>Example</th></tr></thead>
    <tbody>
      <tr><td><span class="pill k-enforce">1 · Guard test</span></td><td>Anything the code or the tree can be checked for; it fails the PR and needs no reader</td><td>One type per file, the error catalogue, one repository per table</td></tr>
      <tr><td><span class="pill k-enforce">2 · Hook</span></td><td>What a session may do; it blocks before the act and fails closed</td><td>No force-push, no <code>git add -A</code>, an Agent call names its model</td></tr>
      <tr><td><span class="pill k-enforce">3 · Factory CLI step</span></td><td>Order and state; the state machine refuses the wrong step</td><td>Claim, the approved plan, verify on the tree id, test-select</td></tr>
      <tr><td><span class="pill k-advisory">4 · Skill</span></td><td>A procedure one role needs at one moment, loaded on demand</td><td>The scout, the hunt, verify-report, a schema change</td></tr>
      <tr><td><span class="pill k-writer">5 · Path rule</span></td><td>What matters only inside some folders, loaded when a matching file is read or edited</td><td>Migrations, repositories, client pages</td></tr>
      <tr><td><span class="pill k-writer">6 · Project file</span></td><td>The project's design every session needs; each line names its guard test</td><td>Dependency direction, the response envelope</td></tr>
      <tr><td><span class="pill k-writer">7 · Organisation file</span></td><td>How everyone works, in every project</td><td>UNVERIFIED, one item one PR, the author never reviews itself</td></tr>
    </tbody>
  </table>
  </div>
  <h3>The rule files</h3>
  <div class="tablewrap">'''
rep('<p class="lede">Each rule lives in one place, at the lowest layer that can enforce it. The root file fits on one screen.</p>\n  <div class="tablewrap">',
    f'<p class="lede">Each rule lives in one place, on the most mechanical rung that can hold it. The two files every session loads stay short, far under Anthropic\'s guidance of 200 lines per file: the organisation file is {ml} lines and the project file {pl}. A working project\'s own rules showed the cost of the other way: 99 KB loaded at every start, with 259 KB of detail behind it.</p>\n  {LADDER}')

# ---- the layer table ----
rep('<td>Lead, by a reviewed factory release</td></tr>\n      <tr><td><span class="pill k-writer">3 · Repo root</span></td><td><code>AGENTS.md</code> is the shared contract for Claude and Codex. It names the canonical verify command and links the scoped rules, so both clients find them.',
    '<td>Lead, by a reviewed factory release</td></tr>\n'
    f'      <tr><td><span class="pill k-enforce">3 · Managed instructions</span></td><td>The organisation rules file ({ml} lines, {mr} rules, below), generated from one source in the factory repo and deployed by IT: Claude\'s managed <code>CLAUDE.md</code> (<code>/etc/claude-code/CLAUDE.md</code> inside WSL2 or the dev container) and Codex\'s global <code>AGENTS.md</code> in its home folder. A developer cannot exclude it. It is guidance: what a machine can check in it is enforced by the hooks and the managed settings.</td><td>Lead, by a reviewed factory release</td></tr>\n'
    f'      <tr><td><span class="pill k-writer">4 · Repo root</span></td><td><code>AGENTS.md</code> is the shared contract for Claude and Codex, written from the factory template ({pl} lines, {pr} rules, below): the project\'s design, contract, data, runtime and screen rules, each line naming the guard test that holds it, the canonical verify command and the path rules, so both clients find them.')
rep('<tr><td><span class="pill k-writer">4 · Path rules</span></td><td><code>.claude/rules/*.md</code> scoped by path: one per service (data ownership), <code>frontend/</code> (React conventions), <code>contracts/</code> (compatibility), <code>migrations/</code></td>',
    '<tr><td><span class="pill k-writer">5 · Path rules</span></td><td>Seven files under <code>.claude/rules/</code>, each with a <code>paths:</code> list, loaded only when a matching file is read or edited: <code>migrations</code>, <code>repositories</code> (one per table, data ownership), <code>endpoints</code>, <code>client-pages</code>, <code>tests</code>, <code>integrations</code> (contracts and their mocks) and <code>seed</code>; a service may add its own</td>')
rep('<tr><td><span class="pill k-advisory">5 · Skills</span></td><td>Procedures needed only on demand: how to write a spec, review a diff, run a safe migration</td>',
    '<tr><td><span class="pill k-advisory">6 · Skills</span></td><td>Procedures needed only on demand: how to write a spec, review a diff, run a safe migration, including the twelve cut from a working project\'s 788-line pipeline manual (section 8)</td>')
rep('<span class="pill k-advisory">6 · Constitution</span>', '<span class="pill k-advisory">7 · Constitution</span>')

# ---- the team rules card becomes the two files ----
a = t.find('    <div class="card">\n      <h3 style="margin-top:0">The team rules (in AGENTS.md)</h3>')
b = t.find('</ol>\n    </div>', a)
assert a > 0 and b > a, (a, b)
old_card = t[a:b + len('</ol>\n    </div>')]
ci = old_card.find('<li>Contract first:'); cj = old_card.find('</li>', ci)
assert ci > 0
contract_full = old_card[ci + len('<li>'):cj]
assert t.count(old_card) == 1
PRE = 'style="white-space:pre-wrap;font-size:12.5px"'
new_cards = (
  '    <div class="card">\n'
  f'      <h3 style="margin-top:0">The organisation rules: the managed file ({ml} lines, {mr} rules)</h3>\n'
  f'<pre {PRE}>{E(MANAGED)}</pre>\n'
  '    </div>\n'
  '    <div class="card">\n'
  f'      <h3 style="margin-top:0">The project rules: the AGENTS.md template ({pl} lines, {pr} rules)</h3>\n'
  f'<pre {PRE}>{E(PROJECT)}</pre>\n'
  f'      <p style="margin:6px 0 0;font-size:13.5px;color:var(--muted)">The contract-first rule in full, as <code>docs/rules/contract.md</code> carries it: {contract_full}</p>\n'
  '    </div>\n'
  '  </div>\n'
  '  <div class="grid g2" style="margin-top:12px">')
t = t.replace(old_card, new_cards)
rep('<h3 style="margin-top:0">Root CLAUDE.md skeleton</h3>\n<pre>', '<h3 style="margin-top:0">Root CLAUDE.md skeleton</h3>\n<pre style="white-space:pre-wrap">')

# ---- the root CLAUDE.md skeleton: one report shape ----
rep("- Hand-off shape: RESULT · EVIDENCE ·\n  OPEN ISSUES · NEXT · UNVERIFIED</pre>",
    "- Organisation rules: the managed file;\n  project rules: @AGENTS.md above.\n- Report shape: RESULT · SCOPE · REUSE ·\n  CLEANUP · TESTS · MODELS · UNVERIFIED ·\n  RISKS</pre>")
rep("Checks the handoff shape: RESULT · EVIDENCE · OPEN ISSUES · NEXT · UNVERIFIED.",
    "Checks the hand-off shape: RESULT · SCOPE · REUSE · CLEANUP · TESTS · MODELS · UNVERIFIED · RISKS.")

# ---- section 10: the guard-test templates, before the section ends ----
GT = [("Project dependency graph", "Allowed references, no cycles"), ("Layout and kind folders", "One type per file, namespace = folder"),
      ("Data-access ownership", "No query on a table outside its repository"), ("Schema convention", "Descriptions, ID first, naming, the migration fresh against the entities"),
      ("Error catalogue", "Code format, contiguous codes, no raw exception"), ("API contract", "The envelope, banned wire fields, the correlation id, documented exits"),
      ("Seed idempotency", "A second start writes nothing"), ("Hard-coded codes", "A literal equal to a catalogue code is a defect"),
      ("Service graph", "Every DI switch built and validated"), ("Forbidden direct calls", "The clock, date formatting, a page-level fetch"),
      ("Paging and batches", "A stable order, no unbounded IN list"), ("Audit", "Written in the same commit, append-only"),
      ("Unbounded waits", "Every wait in a test has a deadline"), ("Client tree and hooks", "Layout, one hook and one key per resource, no API call in a page"),
      ("Start-up refusal", "Mocks or an empty allowed-origins list refuse to start outside development"), ("The rules files agree", "AGENTS.md and its detail files agree; every rule cites its test"),
      ("Permission codes", "Client constants generated from the server's catalogue"), ("Contract collection", "An example per case and a test script for each integration"),
      ("Accessibility render", "No horizontal overflow across the support matrix, axe clean")]
rows = "".join(f"<tr><td>{E(a)}</td><td>{E(b)}</td></tr>" for a, b in GT)
GT_HTML = ('  <h3>The guard tests the project template ships</h3>\n'
           f'  <p style="margin:0 0 8px">{len(GT)} templates for .NET and React, taken from a working project\'s own guard tests and adapted per project; each project rule above names the one that holds it, and they run in every PR validation among the tests test-select picks.</p>\n'
           f'  <div class="tablewrap"><table><thead><tr><th>Template</th><th>Checks</th></tr></thead><tbody>{rows}</tbody></table></div>\n')
s10 = t.find('<!-- 10 -->'); s11 = t.find('<!-- 11 -->')
end = t.rfind('</section>', s10, s11)
assert s10 > 0 and s10 < end < s11
t = t[:end] + GT_HTML + t[end:]

# ---- section 11: the factory repo ----
rep("  codex/                 generated AGENTS.md + skills",
    "  managed/               the organisation rules: CLAUDE.md\n                         for Claude, AGENTS.md for Codex\n  codex/                 generated AGENTS.md + skills")
rep("  cli/                   factory claim|release|reassign|publish",
    "  cli/                   factory claim|release|reassign|publish,\n                         spec-check, test-select, digest")
rep("                         .claude/settings.json, rules, verify.ps1",
    "                         .claude/settings.json, rules, verify.ps1\n  templates/guard-tests/ the 19 guard tests, .NET and React")
rep("  tests/                 smoke: hooks block, deny rules hold,",
    "  tests/                 the CLI and hook tests against stubs;\n                         smoke: hooks block, deny rules hold,")

# ---- section 15: what Phase 0 ports first ----
rep("<li><b>One pinned core release:</b> the factory repo, its marketplace, <code>factory-core</code> (the pilot hooks, verify, evidence report) and the release manifest.</li>",
    "<li><b>One pinned core release:</b> the factory repo, its marketplace, <code>factory-core</code> (the pilot hooks, verify, evidence report), the organisation rules file, the project template with its guard tests, and the release manifest.</li>")
rep("<li><b>The factory CLI, human-typed:</b>",
    "<li><b>Port before writing:</b> the first ten pieces come from a working project's tested tools, in this order: the PreToolUse guard, its command splitter whole · claim · publish (commit exactly the listed paths, merge the base in, no PR without a PASS record keyed by the tree id) · the UserPromptSubmit guard and its tests · the token probe and the checkout finder · verify with the fail-first baseline proof · test-select · the boundary check · the verify verdict schema and its validator · the design-document skills with the spec linter. Each lands with its own tests in the factory repo.</li>\n        <li><b>The factory CLI, human-typed:</b>")

io.open(P, "w", encoding="utf-8", newline="\n").write(t)
left = {w: t.count(w) for w in ["EVIDENCE · OPEN ISSUES", "The team rules (in AGENTS.md)", "3 · Repo root", "4 · Path rules", "5 · Skills", "6 · Constitution"]}
print("post35:", n0, "->", len(t), "managed", (ml, mr), "project", (pl, pr), "guard tests", len(GT), left)

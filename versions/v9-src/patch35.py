# v3.5: the icode split and the ported skills in the packs, one report shape, the rules files as packs.
# Usage: python patch35.py <src dir>   (all-or-nothing per file)
import sys, io
SRC = sys.argv[1]

def apply(fn, reps):
    p = SRC + "/" + fn
    t = io.open(p, encoding="utf-8").read()
    for i, r in enumerate(reps, 1):
        old, new = r[0], r[1]
        n = r[2] if len(r) > 2 else 1
        c = t.count(old)
        if c != n:
            raise SystemExit(f"{fn} #{i}: expected {n}, found {c}: {old[:90]!r}")
        t = t.replace(old, new)
    io.open(p, "w", encoding="utf-8", newline="").write(t)
    print(f"{fn}: {len(reps)} replacements")

SHAPE = "RESULT · SCOPE · REUSE · CLEANUP · TESTS · MODELS · UNVERIFIED · RISKS"

data_reps = [
 # one report shape everywhere
 ('"evidence-report — RESULT · SCOPE · REUSE · CLEANUP · TESTS · UNVERIFIED · RISKS, the one hand-off shape"',
  '"evidence-report — ' + SHAPE + ', the one hand-off shape: TESTS with commands, exit codes, counts before and after and the tree id; MODELS the model of each stage"'),
 ('"evidence-report: RESULT · SCOPE · REUSE · CLEANUP · TESTS · UNVERIFIED · RISKS."', '"evidence-report: ' + SHAPE + '."'),
 ('["SubagentStop","checks the hand-off shape: RESULT · EVIDENCE · OPEN ISSUES · NEXT · UNVERIFIED"]',
  '["SubagentStop","checks the hand-off shape: ' + SHAPE + '"]'),
 # factory-core: the icode split
 ('"clarify — marks and collects every [NEEDS CLARIFICATION] until a human answers it"',
  '"clarify — marks and collects every [NEEDS CLARIFICATION] until a human answers it",'
  '"worker-brief — a brief that stands alone (the path, the branch, the exact command, what not to touch, what to report in numbers), then the report checked against the disk",'
  '"resume — reads the launcher\'s state lines and restarts at the first stage without one, never from a cache",'
  '"model-check — checks a model\'s effort flag and that it answers before a stage relies on it",'
  '"troubleshoot — the symptom, cause and fix table of stages that will not run",'
  '"systematic-debugging — the root cause before any fix",'
  '"retention-cleanup — deletes merged worktrees older than a set age"'),
 # factory-architecture: the design documents
 ('"rules-as-tests — every project rule a machine can check',
  '"hld · lld — the high- and low-level design documents, every name in them checked against the code","rules-as-tests — every project rule a machine can check'),
 # factory-dotnet: three ported .NET skills
 ('"query-plan-check · seed-reference-data · data-ownership · migration-gate (data-engineer hat)"',
  '"query-plan-check · seed-reference-data · data-ownership · migration-gate (data-engineer hat)","dotnet-refactor · ef-query-review · dotnet-perf-scan — behaviour-preserving refactoring, EF Core query review and the performance anti-pattern scan"'),
 # factory-review: gate checks and the false-positive check
 ('"trust-boundary-review — every input at a boundary"]',
  '"trust-boundary-review — every input at a boundary","gate-checks — where else the same defect lives, undefined CSS classes, machine-specific values (drive letters, user paths, hosts), placement in the right layer and the vulnerable-package scan","fp-check — a suspected security finding proved true or false with evidence before it is filed"]'),
 # factory-qa: the local app driven with Playwright
 ('"defect-report — ', '"webapp-testing — drives the locally running app with Playwright, screenshots and the browser log","defect-report — '),
 # factory-azdo: the register commands
 ('{p:"factory-azdo",who:"Scrum Master · Lead · the scheduled digest (a factory CLI job, no model)",s:[',
  '{p:"factory-azdo",who:"Scrum Master · Lead · the scheduled digest (a factory CLI job, no model)",s:["register-commands — the factory CLI\'s claim, release, reassign, publish and note, and what each one refuses",'),
 # factory-research: the explainer graphic, optional
 ('"source-check — ', '"explainer-graphic — optional: one picture of a mechanism by a real-world analogy","source-check — '),
 # the agents that use them
 ('"plan-feature","rules-as-tests"]', '"plan-feature","rules-as-tests","hld","lld"]'),
 ('"vuln-triage","dast-triage","compliance-evidence"]', '"vuln-triage","dast-triage","compliance-evidence","fp-check"]'),
 ('"test-evidence-check","refute-findings"]', '"test-evidence-check","refute-findings","gate-checks"]'),
]

# the two rules packs: the project repo's, and the managed file's
data_tail = [
 ('{p:"project repo (not the factory)",who:"the team",s:[',
  '{p:"managed instructions (not a plugin)",who:"every session on every PC; IT deploys it from the factory repo",s:["the organisation rules — 41 lines in six parts (truth, scope, safety, delivery, discipline, reports), deployed as Claude\'s managed CLAUDE.md and as Codex\'s global AGENTS.md; a developer cannot exclude it; enforcement stays in the hooks and the managed settings"]},'
  '{p:"project repo (not the factory)",who:"the team",s:['),
 ('"path rules — one per service, frontend, contracts, migrations","CLAUDE.md / AGENTS.md — the rules every session reads"]',
  '"path rules — seven files in .claude/rules, each loaded only when its files are read or edited: migrations, repositories, endpoints, client pages, tests, integrations, seed",'
  '"AGENTS.md — the project rules from the factory template, 39 lines in six parts (design, contract, data, runtime, screens, running), each line naming the guard test that holds it; CLAUDE.md imports it",'
  '"guard tests — the factory\'s 19 templates (dependency graph, layout, data-access ownership, schema convention, error catalogue, API contract, seed idempotency, hard-coded codes, service graph, forbidden direct calls, paging, audit, unbounded waits, client tree and hooks, start-up refusal, the rules files agree, permission codes, contract collection, the accessibility render), adapted to the project"]'),
]

shell_reps = [('live 3D offices · v3.4', 'live 3D offices · v3.5')]

apply("data.js", data_reps + data_tail)
apply("shell.html", shell_reps)

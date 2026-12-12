# v3.6 (Codex round 9): exact, counted replacements on the model. Usage: python patch36.py <src dir>
import sys, io, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from texts36 import MANAGED, PROJECT, GUARDS, count, held
SRC = sys.argv[1]
ml, mr = count(MANAGED); pl, pr = count(PROJECT); pids, pheld = held(PROJECT)

def apply(fn, reps):
    p = SRC + "/" + fn
    t = io.open(p, encoding="utf-8").read()
    for i, r in enumerate(reps, 1):
        old, new = r[0], r[1]
        n = r[2] if len(r) > 2 else 1
        c = t.count(old)
        if c != n:
            raise SystemExit(f"{fn} #{i}: expected {n}, found {c}: {old[:100]!r}")
        t = t.replace(old, new)
    io.open(p, "w", encoding="utf-8", newline="").write(t)
    print(f"{fn}: {len(reps)} replacements")

SHAPE = "RESULT · SCOPE · REUSE · CLEANUP · TESTS · MODELS · UNVERIFIED · RISKS"
G = ", ".join(g[0] for g in GUARDS)

data = [
 # 1 · the verifier's verdict is bound to the final report, and a fix reruns the checks
 ("answers in a fixed JSON schema: blocking, minor or note; a stale log is a note, never a fix round.",
  "answers in a fixed JSON schema bound to the report's digest, the tree, the base and the run ids it cites: blocking, minor or note. A stale log is a note only when current evidence proves the same claim; otherwise the check reruns on the final tree, and after any fix the affected checks rerun on the final tree before the verdict is bound. Its verdict is the developer's attestation, kept apart from the protected CI run and the lead's review."),
 ("verify.json (each claim matched or not)", "verify.json (each claim matched or not, bound to the report's digest, the tree, the base and the run ids)"),
 ("answering blocking, minor or note in a fixed JSON schema", "answering blocking, minor or note in a fixed JSON schema bound to the final report's digest, the tree, the base and the run ids"),
 ('"code-hunt: 2 findings; refute-findings: 1 confirmed (no test for the new index), fixed with its test, 1 dropped (the column is already nullable)."',
  '"code-hunt: 2 findings; refute-findings: 1 confirmed (no test for the new index), fixed with its test and the affected checks rerun on the final tree; 1 refuted with evidence (the column is already nullable: the migration line is cited); none unresolved."'),
 ('"verify-report: every claim of the report matched on the disk; 1 note (a stale log line), never a fix round."',
  '"verify-report: every claim of the final report matched on the disk, and verify.json carries the report\'s digest, the tree, the base and the run ids; 1 note (a stale log line whose claim the rerun on the final tree proves), never a fix round."'),
 ("verify green; every surviving hunt finding fixed or answered; the report matched on the disk; the evidence report written.",
  "verify green on the final tree; every hunt finding confirmed and fixed, refuted with evidence, or unresolved and handed on; verify.json bound to the final report's digest; the evidence report written."),
 # 2 · three outcomes for a hunt finding; the lead's review blind and fresh
 ("It is also the refuter: it tries to refute each hunt finding against the real code, and a finding it cannot confirm is dropped.",
  "It is also the refuter: it answers each hunt finding confirmed, refuted with evidence, or unresolved, against the reviewed revision; an unresolved material finding goes to the qa-verifier as a test or to the lead, never dropped. In the lead's office it starts blind, in a fresh invocation, and its verdict is recorded apart from the developer's."),
 ("each hunt finding confirmed or dropped with its reason", "each hunt finding confirmed, refuted with evidence or unresolved, with its reason"),
 ("refute-findings — the pr-reviewer tries to refute each hunt finding against the real code; one it cannot confirm is dropped",
  "refute-findings — the pr-reviewer answers each code-hunt finding confirmed, refuted with evidence, or unresolved; an unresolved material one goes to a test or to the lead, never dropped"),
 # 3 · small is the launcher's classification of the real diff; capacity for the required reviews first
 ("on every task but a small one (a label, a wording, a document), it reads", "on every task the launcher does not classify small, it reads"),
 ("code-hunt — after the coder, on every task but a small one, the critic hunts defects in the task's real files, never with the coder's model family",
  "code-hunt — after the coder, on every task the launcher does not classify small, the critic hunts defects in the task's real files, never with the coder's model family; small means the diff touches only paths on the small list (labels, wording, documents outside contracts, release and rules), and any risk path overrides it"),
 ("and the hunter of every task but a small one, after the coder", "and the hunter of every task the launcher does not classify small, after the coder"),
 ('"The Feature baseline and any risk-tagged item wait for Codex; only an untagged PR proceeds with the standard review."',
  '"Capacity goes first to the required cross-family reviews: the Feature baseline and any risk-tagged item wait for Codex. A non-small item\'s hunt waits too, unless the lead defers it on the item with the reason; a deferred hunt is recorded, never counted as done.","The pilot records, per account, the usage of each hunt and argue and the findings that proved useful, so the caps come from measurement."'),
 # 4 · impact rules, the full suite when unsure, and on the exact integration, release and hotfix trees
 ("its tests come from the factory CLI's test-select (the changed projects and those that depend on them, the guard tests always, everything when a path maps to nothing), and the whole suite runs once on the sprint's integration PR",
  "its tests come from the factory CLI's test-select (the changed projects, those that depend on them and the consumers its impact rules name: configuration-selected implementations, generated clients and shared fixtures; the guard tests always; everything when a path maps to nothing or the impact is uncertain), and a protected full-suite run on the exact tree, reused only for an identical tree, gates the sprint's integration PR and every release or hotfix promotion"),
 ("the tests test-select chooses with the project's guard tests always among them,", "the tests test-select chooses with the project's guard tests always among them and the full suite when the impact is uncertain,"),
 ("the main build would deploy to Test and the walkthrough's affected checks rerun before the RC is cut",
  "the main build would deploy to Test, the protected full suite would rerun on the merged tree and the walkthrough's affected checks rerun before the RC is cut"),
 ("rc.2 reruns the required SIT checks and goes back to QA.", "rc.2 reruns the required SIT checks and the protected full suite on its exact tree, and goes back to QA."),
 ("the regression selection in QA,", "the regression selection and the protected full suite on v1.8.1's tree in QA,"),
 # 5 · a journal, not first-missing-line
 ("resume — reads the launcher's state lines and restarts at the first stage without one, never from a cache",
  "resume — reads the launcher's journal (a start line and a verified-completion line per stage, bound to the claim generation, the input hashes and the output ids), reconciles an interrupted side effect against its remote id, revalidates completed outputs and reruns every stage from the first mismatch; never from a cache"),
 ("the launcher writes one state line per stage, so a stopped session resumes at the first stage without one and never from a cache;",
  "the launcher keeps a journal it alone writes, a start line and a verified-completion line per stage bound to the claim generation, the input hashes and the output ids, so a stopped session reconciles any interrupted side effect against its remote id and resumes from the first stage whose inputs or outputs no longer match, never from a cache;"),
 # 11 · publish is Boards, pr-prep is Git; one credential-free verify; 17 · the digest job
 ("claim, release, publish: revision-checked PATCHes on Boards under the human's credential, so Boards is the lock;",
  "claim, release, publish: revision-checked PATCHes on Boards under the human's credential, so Boards is the lock (publish is the lead's idempotent creation of the split items); pr-prep, a separate human command under the developer's Git credential, commits exactly the item's paths, merges the base in and refuses without a PASS record keyed by the tree id, and the human opens the PR;"),
 ("test-select picks the affected tests from the project graph;",
  "test-select picks the affected tests from the project graph and its impact rules; verify is the one credential-free entry point, spec-check and test-select inside it, the same locally and in CI, where the factory's pinned copy runs, never the PR's own;"),
 ("digest writes the scheduled daily digest and the sprint metrics with no model;",
  "digest writes the scheduled daily digest and the sprint metrics with no model, under its own service identity that reads only its named Boards, pipeline and telemetry sources and writes only its report page; it joins events by item id in the sprint's window, reports missing data as missing, never as zero, replaces its own earlier run instead of adding a second, and leaves the reading and the retro actions to the Scrum Master;"),
 # 6 · the domain check is a read-only launch, for a story or a design
 ("In a fresh read-only pass it checks every term, rule and example against the domain pack and the glossary and lists each mismatch with its source.",
  "Its domain check is a separate launch of this definition under a read-only profile (Read only: no Edit, no MCP), given the pinned story or design and the glossary: it lists each mismatch with its source and returns it to the BA or the SA, and a test proves that pass cannot edit what it judges."),
 ("domain-check · glossary-lookup — every term against the domain pack",
  "domain-check · glossary-lookup — every term of a pinned story or design against the domain pack and the glossary, in a read-only launch; mismatches go back to the BA or the SA"),
 ('who:"Solution Architect + solution-architect + security-reviewer"', 'who:"Solution Architect + solution-architect + security-reviewer + business-analyst (domain-check of the design, read-only)"'),
 ('act:["sa","saa","secD"]', 'act:["sa","saa","secD","bana"]'),
 ('e:[["boards","sa"],["saa","sa"],["secD","sa"]]', 'e:[["boards","sa"],["saa","sa"],["secD","sa"],["bana","sa"]]'),
 ('"architecture-decision","service-boundary-check","contract-first","consumer-matrix","perf-workload","nfr-checklist","threat-model-lite"]',
  '"architecture-decision","service-boundary-check","contract-first","consumer-matrix","perf-workload","nfr-checklist","threat-model-lite","domain-check"]'),
 ('"architecture-decision: cancel as a state transition on the order service, not a new service."',
  '"architecture-decision: cancel as a state transition on the order service, not a new service.","domain-check of the design: the read-only launch reads the pinned ADR draft and the contract against the glossary; \'cancel\' and \'refund\' match, and one mismatch (\'void\') goes back to the SA."'),
 # 7 · a guard promised at design has an owner, a writer task and a protected run
 ("Every project rule a machine can check becomes a guard test with the design, never later. The SA edits, publishes and owns it.",
  "At design sign-off it records each new invariant a machine can check, with a failing example, its guard id and the guard's owner; a claimed writer task implements the guard, linked to the design, and the guard counts as enforced only after a protected run exercises it. The SA edits, publishes and owns the design."),
 ("ADR draft, contract diff, consumer matrix, workload and budget, NFR checklist, C4 diagram",
  "ADR draft, contract diff, consumer matrix, workload and budget, NFR checklist, C4 diagram, the guard list (invariant, failing example, guard id, owner)"),
 ("rules-as-tests — every project rule a machine can check is a guard test from day one (",
  "rules-as-tests — every project rule a machine can check gets a stable id, a guard test and a failing fixture, recorded at design sign-off and implemented by a claimed writer task ("),
 ("seed idempotency), and a test fails when the rules file and its detail files disagree",
  "seed idempotency); a test fails when a rule id is missing from the rules file, its detail file or the guard catalogue, or a required guard is removed or skipped"),
 # 8 · research under a clean profile
 ('who:"anyone, in a separate session opened in an empty folder with no repository"',
  'who:"anyone, under a clean research profile: an empty folder, no project mounts, no history or memory, no corporate connectors; the question, approved by a person, names technologies only, and the prompt guard checks the outbound query against the project\'s identifier list"'),
 ("deep-research — a separate session, no repository context", "deep-research — under the clean research profile, on a question a person approved"),
 # 9 · the prompt guard scans what is inserted
 ("rejects a pasted secret, token or personal record in the prompt and in every @-mentioned file or folder before it leaves the PC;",
  "rejects a pasted secret, token, personal record or listed project identifier in the prompt before it leaves the PC; each @-mention is resolved and a bounded snapshot scanned, an unreadable, linked, oversized or folder mention is refused with its path, never its content, and that the scanned bytes are the bytes the client inserts is tested on the pinned client, or automatic insertion is turned off;"),
 # 10 · rules keyed by role and profile; the effective model checked
 ("its rules in one data file per agent class with their own tests", "its rules keyed by the trusted role and invocation profile within each agent class (the BA's MCP reads are not the spec-writer's), with an allowed and a denied case per role in their own tests"),
 ("an Agent call that names no model is refused", "an Agent call is checked by its effective model (the definition's pin or the call's override) against the stage's policy, and what actually ran is recorded"),
 # 12 · the managed file: where it really cannot be excluded, and the critic's own profile
 ("deployed as Claude's managed CLAUDE.md and as Codex's global AGENTS.md; a developer cannot exclude it; enforcement stays in the hooks and the managed settings",
  "deployed as Claude's managed CLAUDE.md inside each WSL distro or container, checked after every rebuild, and as Codex's global AGENTS.md under a CODEX_HOME the launcher pins; the critic gets a read-only profile, the common core without the writer rules, and the launcher checks the effective instruction chain; enforcement stays in the hooks, the managed settings and the launcher"),
 ("the organisation rules — 41 lines in six parts", f"the organisation rules — {ml} lines in six parts"),
 # 13 · every project rule an id and its holder; 20 guards with fixtures
 ("39 lines in six parts (design, contract, data, runtime, screens, running), each line naming the guard test that holds it",
  f"{pl} lines in six parts (design, contract, data, runtime, screens, running), {pids} rules each with a stable id and its holder: a guard test, the launcher, the network policy or review"),
 ("guard tests — the factory's 19 templates (dependency graph, layout, data-access ownership, schema convention, error catalogue, API contract, seed idempotency, hard-coded codes, service graph, forbidden direct calls, paging, audit, unbounded waits, client tree and hooks, start-up refusal, the rules files agree, permission codes, contract collection, the accessibility render), adapted to the project",
  f"guard tests — the factory's {len(GUARDS)} templates ({G}), each with its rule ids and a failing fixture, adapted to the project; removing or skipping a required one fails RulesFilesAgreeTests"),
 ("each loaded only when its files are read or edited: migrations, repositories, endpoints, client pages, tests, integrations, seed",
  "each loaded only when its files are read or edited: migrations, repositories, endpoints, client pages, tests, integrations, seed; each with real globs, an owner and a positive and a negative match fixture, and the critic's packet carries the ids of the rules its diff matches"),
 # 14 · the eight headings for people; machine artifacts keep their schemas
 ("evidence-report — " + SHAPE + ", the one hand-off shape:", "evidence-report — " + SHAPE + ", the one shape of a hand-off to people:"),
 ("MODELS the model of each stage\"", "MODELS the model of each stage; a machine artifact (items.json, verify.json, the critic's findings) keeps its own versioned schema and is cited by its digest, and the PR evidence is validated again at publication\""),
 ('["SubagentStop","checks the hand-off shape: ' + SHAPE + '"]',
  '["SubagentStop","checks a hand-off to people against the evidence-report shape (' + SHAPE + ') and a machine artifact against its own versioned schema; advisory, so the PR evidence is validated again at publication"]'),
 # 15 · the three .NET skills on the hats
 ('"dotnet-slice","api-endpoint","dotnet-testing","resilience-policies","analyzers-clean"]', '"dotnet-slice","api-endpoint","dotnet-testing","resilience-policies","analyzers-clean","dotnet-refactor","dotnet-perf-scan"]'),
 ('"data-engineer":["safe-migration","query-plan-check","seed-reference-data","data-ownership","migration-gate"]', '"data-engineer":["safe-migration","query-plan-check","seed-reference-data","data-ownership","migration-gate","ef-query-review"]'),
 # 16 · the replay matches its text
 ('model:"Haiku (digest), Sonnet (test cases)."', 'model:"No model for the digest (the factory CLI\'s scheduled job); Sonnet for the test cases, in the QA engineer\'s own session."'),
 ('who:"Developer 3 → PR → Team Lead → Test → the walkthrough again"', 'who:"Developer 3 → critic (the hunt) → pr-reviewer (refutes) → PR → Team Lead → Test → the walkthrough again"'),
 ('act:["d3","repos","ci","lead","test","tq","ba"]', 'act:["d3","d3crit","d3rev","repos","ci","lead","test","tq","ba"]'),
 ('e:[["tq","d3"],["d3","repos"],["repos","ci"],["lead","repos"],["ci","test"],["test","ba"]]',
  'e:[["tq","d3"],["d3","d3crit"],["d3crit","d3rev"],["d3rev","d3"],["d3","repos"],["repos","ci"],["lead","repos"],["ci","test"],["test","ba"]]'),
 ('skills:["spec-feature","verify","acceptance-proof"]', 'skills:["spec-feature","verify","code-hunt","refute-findings","acceptance-proof"]'),
 ('"The same gates, shorter: the hunt runs in Dev 3\'s session as for every task;', '"The same gates, shorter: the hunt runs in Dev 3\'s session as for every non-small task (2 findings: 1 confirmed and fixed, 1 refuted with evidence);'),
 ('who:"QA Engineer → Business users + Business Owner + business-analyst (uat-script)"', 'who:"QA Engineer + qa-verifier (e2e-run, regression-select) → Business users + Business Owner + business-analyst (uat-script)"'),
 ('act:["qa","qae","uat","u1","u2","biz","bana","ba"]', 'act:["qa","qae","qv","uat","u1","u2","biz","bana","ba"]'),
 ('e:[["qa","qae"],["qae","uat"],', 'e:[["qa","qae"],["qae","qv"],["qv","qae"],["qae","uat"],'),
 ('who:"Scrum Master / PM (change authority) + Team Lead + GRC officer + Business Owner"', 'who:"Scrum Master / PM (change authority) + Team Lead + GRC officer + Business Owner; lead-assistant drafts the go/no-go brief through the lead"'),
 ('e:[["lead","pm"],["grco","pm"],["biz","pm"],["la","pm"],["pm","boards"]]', 'e:[["la","lead"],["lead","pm"],["grco","pm"],["biz","pm"],["pm","boards"]]'),
 ("drafted by the agent, published to Azure Test Plans by the engineer", "drafted in the engineer's own session with the factory-qa skills, published to Azure Test Plans by the engineer"),
 # gaps · distinct purposes, deferrals, worktree retention, the hunt's exit criteria
 ("webapp-testing — drives the locally running app with Playwright, screenshots and the browser log",
  "webapp-testing — the developer's quick look while coding: drives the locally running app with Playwright, screenshots and the browser log, recording nothing; e2e-run is the qa-verifier's recorded suite run"),
 ("fp-check — a suspected security finding proved true or false with evidence before it is filed",
  "fp-check — the security-reviewer's verdict on a scanner or security finding before it is filed: true or false positive, with evidence; refute-findings is the pr-reviewer's answer to a code-hunt finding"),
 ("explainer-graphic — optional: one picture of a mechanism by a real-world analogy", "explainer-graphic — deferred: off until a pilot deliverable needs one picture of a mechanism"),
 ("hld · lld — the high- and low-level design documents, every name in them checked against the code",
  "hld · lld — on demand, when a Feature's design needs the document, never routine: the high- and low-level design documents, every name in them checked against the code"),
 ("retention-cleanup — deletes merged worktrees older than a set age",
  "retention-cleanup — the launcher, or the operator it names, deletes a worktree only when it is clean and unclaimed and its evidence is archived; age and a merged branch alone never qualify"),
 ("In the pilot the skills run as manual briefs from the factory repo; the installed packs come with Phase 2.",
  "In the pilot the skills run as manual briefs from the factory repo; the installed packs come with Phase 2. The hunt becomes routine only when the pilot shows it beats the current review on useful defects, false dismissals, reviewer minutes and seat usage, measured per account."),
]

if __name__ == "__main__":
    apply("data.js", data)
    apply("shell.html", [("live 3D offices · v3.5", "live 3D offices · v3.6")])

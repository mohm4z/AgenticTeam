# v3.4: 17 agents -> 10 (seven thin agents become skills), and six of Bayan's built practices.
# Usage: python patch34.py <src dir>   (applies to data.js, app.js, shell.html in place; all-or-nothing per file)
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
            raise SystemExit(f"{fn} #{i}: expected {n} occurrence(s), found {c}: {old[:90]!r}")
        t = t.replace(old, new)
    io.open(p, "w", encoding="utf-8", newline="").write(t)
    print(f"{fn}: {len(reps)} replacements")

D = []
# ---------- AGENTS: remove the seven ----------
for name in ["domain-checker", "scrum-master", "researcher", "test-case-writer", "uat-assistant", "release-assistant", "vuln-triager"]:
    D.append(None)  # placeholder, handled below by line removal
D = []

data_reps = [
 # business-analyst absorbs domain-checker and uat-assistant
 ('and marks every open point [NEEDS CLARIFICATION].",in:"The request text, then the outcome brief, domain pack, glossary, the Figma frames by version",out:"outcome-brief.md on the Feature; stories with Given/When/Then acceptance, process map, open questions",skills:["outcome-brief","value-sizing","story-writer","acceptance-gherkin","ui-states-as-acceptance","invest-check","process-map","clarify"],tools:"Read; Edit under docs/specs; Azure DevOps MCP (read); Figma MCP (read)",never:"Answers a business question itself; it asks."}',
  'and marks every open point [NEEDS CLARIFICATION]. In a fresh read-only pass it checks every term, rule and example against the domain pack and the glossary and lists each mismatch with its source. For UAT it drafts the scripts in the business\'s words with the data set to use, and turns each user\'s recorded feedback into a Bug or change request draft for the BA to rank with the business owner.",in:"The request text, then the outcome brief, domain pack, glossary, the Figma frames by version; for UAT the users\' evidence",out:"outcome-brief.md on the Feature; stories with Given/When/Then acceptance, process map, open questions; the domain-check list; UAT scripts and feedback drafts",skills:["outcome-brief","value-sizing","story-writer","acceptance-gherkin","ui-states-as-acceptance","invest-check","process-map","clarify","domain-check","glossary-lookup","uat-script","uat-feedback-to-items"],tools:"Read; Edit under docs/specs; Azure DevOps MCP (read); Figma MCP (read)",never:"Answers a business question itself (it asks), signs off UAT or files an item itself."}'),
 # solution-architect: rules as tests
 ('skills:["architecture-decision","service-boundary-check","contract-first","consumer-matrix","perf-workload","nfr-checklist","c4-diagram","plan-feature"]',
  'skills:["architecture-decision","service-boundary-check","contract-first","consumer-matrix","perf-workload","nfr-checklist","c4-diagram","plan-feature","rules-as-tests"]'),
 ('fills the NFR checklist and draws the C4 diagram. The SA edits, publishes and owns it.',
  'fills the NFR checklist and draws the C4 diagram. Every project rule a machine can check becomes a guard test with the design, never later. The SA edits, publishes and owns it.'),
 # critic: the hunt
 ('A same-family fallback is recorded as such and is not a cross-family pass.",in:"The artifact under argue at one revision, the tests, the spec",out:"ARGUE.md: findings, severity, fix, the revision; the author\'s rulings",skills:["argue-plan","argue-diff"]',
  'A same-family fallback is recorded as such and is not a cross-family pass. The hunt: after the coder, on every task but a small one (a label, a wording, a document), it reads the task\'s real files at one revision and returns defects with their evidence; every finding goes to the refuter before it stands.",in:"The artifact under argue at one revision, the tests, the spec; for the hunt the task\'s files at one revision",out:"ARGUE.md: findings, severity, fix, the revision; the author\'s rulings; HUNT.md: defects with their evidence",skills:["argue-plan","argue-diff","code-hunt"]'),
 # security-reviewer absorbs vuln-triager
 ('does:"At design time: the threat model (STRIDE, light) and the trust boundaries, for the architect. At GRC time: reads the scanners\' findings and drafts the fix order for the officer.",in:"The design or the scan results",out:"Threat model, trust-boundary findings, fix list",skills:["threat-model-lite","trust-boundary-review","dependency-check","secrets-scan"],tools:"Read; the scanners\' reports",never:"Suppresses a finding; it explains one."}',
  'does:"At design time: the threat model (STRIDE, light) and the trust boundaries, for the architect. At GRC time: reads the scanners\' output (dependencies, containers, secrets, DAST) for one artifact digest, removes the duplicates, rates each finding for this deployment and drafts the fix order with deadlines; the officer records it.",in:"The design, or the scanners\' reports and the SBOM for one digest",out:"Threat model, trust-boundary findings; vuln-triage.md: findings, severity, owner, deadline, exceptions to propose",skills:["threat-model-lite","trust-boundary-review","dependency-check","secrets-scan","vuln-triage","dast-triage","compliance-evidence"],tools:"Read; the scanners\' reports",never:"Suppresses a finding (it explains one), closes a finding or grants an exception."}'),
 # lead-assistant absorbs release-assistant
 ('the merge order from the dependencies and the conflict brief.",in:"Boards, the open PRs, the pipeline runs",out:"Merge brief with the SHA pair, merge order, conflict brief",skills:["triage-ready","merge-readiness","merge-order","conflict-brief"],tools:"Azure DevOps MCP (Boards, Repos, Pipelines, read)",never:"Completes a PR, votes, or approves a stage."}',
  'the merge order from the dependencies and the conflict brief. It also owns the release drafts: the release notes from the closed items, the rollback plan and the go/no-go brief with the recorded regression, performance and rehearsal numbers.",in:"Boards, the open PRs, the pipeline runs, the sprint\'s closed items, the pre-production results",out:"Merge brief with the SHA pair, merge order, conflict brief; release notes, rollback plan, go/no-go brief",skills:["triage-ready","merge-readiness","merge-order","conflict-brief","release-notes-draft","rollback-plan","go-no-go-brief","smoke-check"],tools:"Azure DevOps MCP (Boards, Repos, Pipelines, read); Read",never:"Completes a PR, votes, approves a stage or edits the change record."}'),
 # pr-reviewer: the refuter
 ('in the lead\'s office it prepares the lead\'s review. It returns findings; the human posts them and votes.",in:"The diff at one revision, the spec, the evidence report",out:"Findings with severity, bound to the revision",skills:["diff-review","scope-check","test-evidence-check"]',
  'in the lead\'s office it prepares the lead\'s review. It is also the refuter: it tries to refute each hunt finding against the real code, and a finding it cannot confirm is dropped. It returns findings; the human posts them and votes.",in:"The diff at one revision, the spec, the evidence report, the hunt\'s findings",out:"Findings with severity, bound to the revision; each hunt finding confirmed or dropped with its reason",skills:["diff-review","scope-check","test-evidence-check","refute-findings"]'),
 # qa-verifier: the report against the disk
 ('and writes the proof with run ids and counts, never adjectives.",in:"Acceptance criteria, the suite, the running code or environment, the regression selection",out:"acceptance-proof.md or the run report, with run ids, counts and the RC",skills:["acceptance-proof","e2e-run","regression-select"]',
  'and writes the proof with run ids and counts, never adjectives. Before the PR it first checks each claim of the coder\'s evidence report (files, tests, counts, deletions) against the disk and answers in a fixed JSON schema: blocking, minor or note; a stale log is a note, never a fix round.",in:"Acceptance criteria, the suite, the running code or environment, the regression selection, the coder\'s evidence report",out:"verify.json (each claim matched or not), acceptance-proof.md or the run report, with run ids, counts and the RC",skills:["verify-report","acceptance-proof","e2e-run","regression-select"]'),
 # spec-writer: the scout and the spec check
 ('"spec-writer":{k:"advisory",auth:"D",model:"Sonnet; Opus when the task is risk-tagged",does:"Writes the lane spec in the developer\'s session:',
  '"spec-writer":{k:"advisory",auth:"D",model:"Sonnet for the scout always; the spec Sonnet, Opus when the task is risk-tagged",does:"Starts with a scout pass: SCOUT.md quotes the item and its story with their date, the code excerpts proved against the files, the touch list and a baseline table, so the search is done once. Then writes the lane spec in the developer\'s session:'),
 ('lists every [NEEDS CLARIFICATION].",in:"The task, the design, the acceptance, the constitution",out:"SPEC.md and the task list",skills:["spec-feature","clarify","tasks-from-plan","constitution"]',
  'lists every [NEEDS CLARIFICATION]; the factory CLI\'s spec-check passes SPEC.md before any argue.",in:"The task, the design, the acceptance, the constitution",out:"SCOUT.md, SPEC.md and the task list",skills:["scout","spec-feature","spec-check","clarify","tasks-from-plan","constitution"]'),
 # coder: contract-first is the SA's; the coder runs the consumer contract tests
 ('"playwright-e2e","safe-migration","contract-first","outbox-inbox"]', '"playwright-e2e","safe-migration","consumer-contract-test","outbox-inbox"]'),
 ('"integration-engineer":["contract-first","consumer-contract-test",', '"integration-engineer":["consumer-contract-test",'),
 # ---------- INST: the seven instances ----------
 (',dchk:{a:"domain-checker",room:"o-ba",owner:"ba"}', ''),
 ('sm:{a:"scrum-master",room:"o-pm",owner:"pm"},res:{a:"researcher",room:"o-pm",owner:"pm"},', ''),
 ('tcw:{a:"test-case-writer",room:"qa",owner:"qae"},', ''),
 ('uata:{a:"uat-assistant",room:"uat",owner:"ba"},', ''),
 ('rela:{a:"release-assistant",room:"pre",owner:"lead"},', ''),
 ('vt:{a:"vuln-triager",room:"grc",owner:"grco"},', ''),
 # ---------- ROOMS and PEOPLE ----------
 ('with the business-analyst and domain-checker agents, and attaches', 'with the business-analyst agent, whose read-only domain-check pass checks every term against the glossary, and attaches'),
 ('The scrum-master agent writes the daily digest and computes the sprint and DORA metrics from telemetry.', 'A scheduled factory CLI job, with no model, writes the daily digest and computes the sprint and DORA metrics from telemetry.'),
 ('and reads the results with the vuln-triager agent.', 'and reads the results with the security-reviewer agent.'),
 ('Works in Claude Code with the business-analyst, domain-checker and uat-assistant agents', 'Works in Claude Code with the business-analyst agent'),
 ('drafts the UAT scripts with uat-assistant.', 'drafts the UAT scripts with the business-analyst.'),
 ('agents:["bana","dchk","uata"]', 'agents:["bana"]'),
 ('agents:["split","la","prvL","critL","rela"]', 'agents:["split","la","prvL","critL"]'),
 ('Reads the scrum-master digest every morning', 'Reads the scheduled digest every morning'),
 ('agents:["sm","res"]', 'agents:[]'),
 ('Works with the test-case-writer and qa-verifier agents', 'Drafts the test cases with the factory-qa skills in their own session and works with the qa-verifier agent'),
 ('agents:["tcw","qv"]', 'agents:["qv"]'),
 ('Runs the UAT scripts the BA drafted with uat-assistant', 'Runs the UAT scripts the BA drafted with the business-analyst', 2),
 ('the uat-assistant turns a mismatch into a Bug or a change request for the BA to rank with the business owner.', 'the BA turns a mismatch, with the business-analyst, into a Bug or a change request draft and ranks it with the business owner.'),
 ('agents:["uata"]', 'agents:[]', 2),
 ('reads the results with the vuln-triager and security-reviewer agents', 'reads the results with the security-reviewer agent'),
 ('agents:["vt","secR"]', 'agents:["secR"]'),
 # ---------- SKILLS packs ----------
 ('"verify — runs the one verify command of the repository and reports the counts"',
  '"verify — runs the one verify command and reports the counts; its tests come from the factory CLI\'s test-select (the changed projects and those that depend on them, the guard tests always, everything when a path maps to nothing), and the whole suite runs once on the sprint\'s integration PR"'),
 ('{p:"factory-business",who:"BA · UAT"', '{p:"factory-business",who:"BA (the business-analyst agent) · UAT users"'),
 ('"argue-plan · argue-diff — routes the artifact to the other model family, at one revision"]',
  '"argue-plan · argue-diff — routes the artifact to the other model family, at one revision","rules-as-tests — every project rule a machine can check is a guard test from day one (dependency direction, one repository per table, the error catalogue, the response envelope, forbidden direct calls, seed idempotency), and a test fails when the rules file and its detail files disagree"]'),
 ('{p:"factory-spec",who:"developers",s:["spec-feature — the lane spec: what changes, where, the tests, what is untouched",',
  '{p:"factory-spec",who:"developers",s:["scout — a Sonnet pass first writes SCOUT.md: the item and its story quoted with their date, code excerpts proved against the files, the touch list and a baseline table","spec-feature — the lane spec: what changes, where, the tests, what is untouched","spec-check — the factory CLI lints SPEC.md\'s fixed sections (numbered, measurable requirements, the coverage table, done-when with its proof) before any argue",'),
 ('"contract-first — the contract before the code","consumer-contract-test', '"consumer-contract-test'),
 ('{p:"factory-review",who:"pr-reviewer · qa-verifier · security-reviewer",s:["diff-review — the diff against the spec, at one revision","scope-check — nothing outside the item","test-evidence-check — the tests prove the acceptance","acceptance-proof — each Given/When/Then run, with counts","trust-boundary-review — every input at a boundary","dependency-check · secrets-scan — the two scans in every PR"]}',
  '{p:"factory-review",who:"pr-reviewer · qa-verifier · security-reviewer · critic",s:["diff-review — the diff against the spec, at one revision","scope-check — nothing outside the item","test-evidence-check — the tests prove the acceptance","code-hunt — after the coder, on every task but a small one, the critic hunts defects in the task\'s real files, never with the coder\'s model family","refute-findings — the pr-reviewer tries to refute each hunt finding against the real code; one it cannot confirm is dropped","verify-report — the qa-verifier checks each claim of the coder\'s evidence report against the disk, answering blocking, minor or note in a fixed JSON schema","acceptance-proof — each Given/When/Then run, with counts","trust-boundary-review — every input at a boundary"]}'),
 ('"release-cut — release/X.Y from the vetted SHA, the RC tag, the forward-port rule","go-no-go-brief · rollback-plan — the release decision and its undo"]}',
  '"release-cut — release/X.Y from the vetted SHA, the RC tag, the forward-port rule"]}'),
 ('{p:"factory-qa",who:"QA engineer"', '{p:"factory-qa",who:"QA engineer (in their own session)"'),
 ('{p:"factory-release",who:"Team Lead · the platform delegate · release-assistant"', '{p:"factory-release",who:"Team Lead · the platform delegate · lead-assistant"'),
 ('{p:"factory-grc",who:"GRC officer"', '{p:"factory-grc",who:"GRC officer · security-reviewer"'),
 ('{p:"factory-azdo",who:"Scrum Master · Lead"', '{p:"factory-azdo",who:"Scrum Master · Lead · the scheduled digest (a factory CLI job, no model)"'),
 ('{p:"factory-research",who:"researcher"', '{p:"factory-research",who:"anyone, in a separate session opened in an empty folder with no repository"'),
 # ---------- TOOLS ----------
 ('"the other model family: the critic of the Feature baseline every time and of a risk-tagged spec or diff, in the one independent review slot;',
  '"the other model family: the critic of the Feature baseline every time and of a risk-tagged spec or diff, in the one independent review slot, and the hunter of every task but a small one, after the coder;'),
 ('["Pipelines","PR validation (build, tests, analyzers,', '["Pipelines","PR validation (build, the tests test-select chooses with the project\'s guard tests always among them, analyzers,'),
 ('["The factory CLI","claim, release, publish: revision-checked PATCHes on Boards under the human\'s credential, so Boards is the lock"]',
  '["The factory CLI","claim, release, publish: revision-checked PATCHes on Boards under the human\'s credential, so Boards is the lock; spec-check lints SPEC.md; test-select picks the affected tests from the project graph; digest writes the scheduled daily digest and the sprint metrics with no model; the launcher writes one state line per stage, so a stopped session resumes at the first stage without one and never from a cache; the factory repo tests every script and hook against stubs, with no network, in its own PR validation"]'),
 # ---------- HOOKS ----------
 ('["UserPromptSubmit","rejects a pasted secret, token or personal record in the prompt (files and MCP are covered by PreToolUse)"]',
  '["UserPromptSubmit","rejects a pasted secret, token or personal record in the prompt and in every @-mentioned file or folder before it leaves the PC; standard library only, fails closed, with its own test suite (ported from a tested project guard); MCP is covered by PreToolUse"]'),
 ('"fails closed (onFailure: block): a write outside', '"fails closed (onFailure: block), its rules in one data file per agent class with their own tests (ported from a tested project guard, its command splitter whole); an Agent call that names no model is refused; a write outside'),
 # ---------- STEPS ----------
 ('who:"BA + business-analyst + domain-checker",act:["ba","bana","dchk","boards"],e:[["bana","ba"],["dchk","ba"],["ba","boards"]]',
  'who:"BA + business-analyst (its domain-check pass)",act:["ba","bana","boards"],e:[["bana","ba"],["ba","boards"]]'),
 ('domain-checker checks every term against the glossary;', 'the business-analyst\'s fresh read-only domain-check pass checks every term against the glossary;'),
 ('act:["lead","pm","qae","tcw","boards","repos"],e:[["pm","lead"],["lead","boards"],["lead","repos"],["tcw","qae"]]',
  'act:["lead","pm","qae","boards","repos"],e:[["pm","lead"],["lead","boards"],["lead","repos"]]'),
 ('drafts the test plan and the test cases from the acceptance with test-case-writer,', 'drafts the test plan and the test cases from the acceptance with the factory-qa skills in their own session,'),
 ('who:"QA Engineer + test-case-writer + qa-verifier",act:["qa","qae","tcw","qv","boards"],e:[["tcw","qae"],["qv","qae"],["qae","boards"]]',
  'who:"QA Engineer + qa-verifier",act:["qa","qae","qv","boards"],e:[["qv","qae"],["qae","boards"]]'),
 ('who:"QA Engineer → Business users + Business Owner + uat-assistant",act:["qa","qae","uat","u1","u2","biz","uata","ba"],e:[["qa","qae"],["qae","uat"],["uata","ba"]',
  'who:"QA Engineer → Business users + Business Owner + business-analyst (uat-script)",act:["qa","qae","uat","u1","u2","biz","bana","ba"],e:[["qa","qae"],["qae","uat"],["bana","ba"]'),
 ('uat-assistant drafted the scripts from the acceptance;', 'the business-analyst drafted the scripts from the acceptance;'),
 ('who:"Team Lead + QA Engineer + Developer 5 + release-assistant",act:["pre","lead","qae","d5","rela","qv"],e:[["uat","pre"],["rela","lead"]',
  'who:"Team Lead + QA Engineer + Developer 5 + lead-assistant",act:["pre","lead","qae","d5","la","qv"],e:[["uat","pre"],["la","lead"]'),
 ('release-assistant drafts the release notes, the rollback plan and the go/no-go brief', 'lead-assistant drafts the release notes, the rollback plan and the go/no-go brief'),
 ('who:"GRC officer + vuln-triager + security-reviewer → Developer 3', 'who:"GRC officer + security-reviewer → Developer 3'),
 ('act:["grc","grco","vt","secR",', 'act:["grc","grco","secR",'),
 ('["vt","grco"],["secR","grco"]', '["secR","grco"]'),
 ('act:["pm","lead","grco","biz","rela","boards"],e:[["lead","pm"],["grco","pm"],["biz","pm"],["rela","pm"]',
  'act:["pm","lead","grco","biz","la","boards"],e:[["lead","pm"],["grco","pm"],["biz","pm"],["la","pm"]'),
 ('release-assistant redoes the go/no-go brief', 'lead-assistant redoes the go/no-go brief'),
 ('who:"Scrum Master + scrum-master agent → the factory repo by PR",act:["pm","sm","lead","fac"],e:[["sm","pm"],["pm","lead"],["pm","fac"]]',
  'who:"Scrum Master + the scheduled digest → the factory repo by PR",act:["pm","lead","fac"],e:[["pm","lead"],["pm","fac"]]'),
 ('gate:"The retro\'s actions are items with owners.",out:"Factory release 1.3",model:"Haiku.",',
  'gate:"The retro\'s actions are items with owners.",out:"Factory release 1.3",model:"No model for the digest and the metrics (a scheduled factory CLI job); the Scrum Master\'s own session for the retro.",'),
 # step 11: the scout and the spec check
 ('what:"spec-writer writes SPEC.md from the task, the design and the acceptance:',
  'what:"A Sonnet scout first writes SCOUT.md: 1212 and its story quoted with their date, the entity and its configuration quoted from the files, the touch list (the migration folder, the seed, the tests) and a baseline table. spec-writer then writes SPEC.md from the scout\'s facts, the task, the design and the acceptance:'),
 ('The task is tagged data, so the Codex critic argues the spec; Dev 3 rules.",',
  'The factory CLI\'s spec-check passes SPEC.md. The task is tagged data, so the Codex critic argues the spec; Dev 3 rules.",'),
 ('how:["spec-feature names what is reused and what is searched for first.",',
  'how:["scout: the search is done once; the spec and the coder do not repeat it.","spec-feature names what is reused and what is searched for first.","spec-check: numbered, measurable requirements, the coverage table and done-when with its proof; a missing section stops the argue.",'),
 ('skills:["spec-feature","clarify","argue-plan"],gate:"SPEC.md final, every finding ruled.",out:"SPEC.md, ARGUE.md",model:"Sonnet (spec), Codex (critic)."',
  'skills:["scout","spec-feature","spec-check","clarify","argue-plan"],gate:"SPEC.md final, every finding ruled.",out:"SCOUT.md, SPEC.md, ARGUE.md",model:"Sonnet (scout and spec), Codex (critic)."'),
 # step 13: the hunt, the refuter, the report against the disk, test-select
 ('{t:"Sync, verify and self-review",who:"Developer 3 + pr-reviewer + qa-verifier",act:["d3","d3rev","d3ver"],e:[["d3rev","d3"],["d3ver","d3"]]',
  '{t:"Sync, verify and self-review",who:"Developer 3 + critic (the hunt) + pr-reviewer + qa-verifier",act:["d3","d3crit","d3rev","d3ver"],e:[["d3crit","d3rev"],["d3rev","d3"],["d3ver","d3"]]'),
 ("verify runs the repository's one command. pr-reviewer reads the diff against the spec (scope, tests, rules); qa-verifier, the one test runner, runs each acceptance criterion and writes the proof with counts.",
  "verify runs the repository's one command on the tests test-select chooses, the guard tests always among them. pr-reviewer reads the diff against the spec (scope, tests, rules); the critic (Codex, never the coder's family) hunts the task's real files, and pr-reviewer tries to refute each hunt finding against the code, dropping one it cannot confirm; qa-verifier, the one test runner, first checks each claim of the coder's evidence report against the disk, then runs each acceptance criterion and writes the proof with counts."),
 ('"diff-review and scope-check: nothing outside 1212.",',
  '"diff-review and scope-check: nothing outside 1212.","code-hunt: 2 findings; refute-findings: 1 confirmed (no test for the new index), fixed with its test, 1 dropped (the column is already nullable).","verify-report: every claim of the report matched on the disk; 1 note (a stale log line), never a fix round.",'),
 ('skills:["verify","diff-review","scope-check","acceptance-proof","evidence-report"],hooks:["Stop"],gate:"verify green; every finding answered; the evidence report written.",out:"The evidence report",model:"Sonnet."',
  'skills:["verify","code-hunt","refute-findings","verify-report","diff-review","scope-check","acceptance-proof","evidence-report"],hooks:["Stop"],gate:"verify green; every surviving hunt finding fixed or answered; the report matched on the disk; the evidence report written.",out:"HUNT.md, verify.json, the evidence report",model:"Sonnet; Codex (hunt)."'),
 # step 21: the hunt runs in the session; the critic's review slot stays risk-tagged
 ('The same gates, shorter: the critic runs only when the diff carries a confirmed risk tag.',
  'The same gates, shorter: the hunt runs in Dev 3\'s session as for every task; the critic takes the lead\'s review slot only when the diff carries a confirmed risk tag.'),
]

app_reps = [
 ('agentShelf("o-ba",["bana","dchk"],0,-3.3);', 'agentShelf("o-ba",["bana"],0,-3.3);'),
 ('workstation("pm");agentShelf("o-pm",["sm","res"],-1.8,-3.3);', 'workstation("pm");'),
 ('agentShelf("qa",["tcw","qv"],4.6,1.2,Math.PI/2)', 'agentShelf("qa",["qv"],4.6,1.2,Math.PI/2)'),
 ('/* UAT: a round table, two business users, the uat-assistant */', '/* UAT: a round table, two business users */'),
 ('agentPad("uat",["uata"],-.5,-2.9,.65);', ''),
 (';agentPad("pre",["rela"],-1.5,-2.2,.65)}', '}'),
 ('agentPad("grc",["vt","secR"],-2.2,-2.6,.6)', 'agentPad("grc",["secR"],-2.2,-2.6,.6)'),
]

shell_reps = [('live 3D offices · v3.3', 'live 3D offices · v3.4')]

# the seven AGENTS lines are removed by name, each the whole line
import re
p = SRC + "/data.js"
t = io.open(p, encoding="utf-8").read()
for name in ["domain-checker", "scrum-master", "researcher", "test-case-writer", "uat-assistant", "release-assistant", "vuln-triager"]:
    pat = re.compile(r'\n \"' + re.escape(name) + r'\":\{k:[^\n]*')
    m = pat.findall(t)
    if len(m) != 1:
        raise SystemExit(f"AGENTS line for {name}: found {len(m)}")
    t = pat.sub("", t)
io.open(p, "w", encoding="utf-8", newline="").write(t)
print("AGENTS: 7 lines removed")

apply("data.js", data_reps)
apply("app.js", app_reps)
apply("shell.html", shell_reps)

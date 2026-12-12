# Round 9 — Claude's rulings on Codex's review of v3.5 (2026-12-09)

**Inputs.**
- Codex's text: `codex/codex-argue7.md`. Its log: `codex/codex-argue7.log`. Its brief: `codex/prompt-argue7.txt`.
- Run: `codex exec`, read-only sandbox, `gpt-6.2-astra` at xhigh effort, exit 0.
- Packet: a scratch copy of `src/` and the plan (v3.5), with `prev/` (v3.3) and round 8's answer. The one sentence naming the project and its owner was deleted from every copy. The review report and the research notes were not sent.

**Verdict from Codex.** Not ready: 18 new findings (13 High, 5 Medium), 11 rules-file rows, 3 rows reopened from round 8, 3 gaps.

**Ruling.** All 18 findings are accepted: 15 as Codex wrote them and 3 with a smaller fix. All 11 rules rows are accepted. All three reopened rows and all three gaps are accepted. None is rejected. Each accepted claim below was checked against the packet first.

## Findings

| # | Sev | Ruling | Checked against the files | Fix to apply |
|---|---|---|---|---|
| 1 | High | Accept | Step 13: verify-report runs, a fix follows, then the PR report; `verify.json` names no report digest. | Bind `verify.json` to the report's digest, the tree, the base and the run ids. After any fix, rerun the affected checks on the final tree. A stale log is a note only when current evidence proves the claim. |
| 2 | High | Accept, smaller | The pr-reviewer reviews the diff and refutes the hunt; a finding it cannot confirm is dropped. | Three outcomes: confirmed, refuted with evidence, unresolved. An unresolved material finding goes to the qa-verifier as a test, or to the lead. The lead's own pr-reviewer pass is already a fresh invocation; record its verdict apart. |
| 3 | High | Accept | "Small" is examples only; the quota WHATIF lets an untagged PR pass with the standard review. | The launcher classifies the real diff by a path list, and risk paths override the exemption. Capacity for the required cross-family reviews is reserved first. Only the lead may defer a hunt at quota, and the deferral is recorded. |
| 4 | High | Accept | test-select falls back to everything only for an unmapped path. | Explicit impact rules for configuration-selected implementations, generated clients and shared fixtures. The full suite runs when impact is uncertain. A protected full-suite result is required on the integration tree, reused only for an identical tree. The same applies to release and hotfix PRs. |
| 5 | High | Accept | Resume restarts at the first stage without a state line. | A launcher-owned journal with start and verified-completion lines, bound to the claim generation, the input hashes and the output ids. On restart, reconcile any interrupted side effect against its remote id and invalidate dependent stages from the first mismatch. |
| 6 | High | Accept | The v3.3 domain-checker had `Read only`; the business-analyst now has Edit under `docs/specs` and MCP. | The launcher starts domain-check with a read-only invocation profile of the same definition, given a pinned story or design and the glossary. Its mismatches go to the BA or the SA. A test proves the check pass cannot edit what it judges. |
| 7 | High | Accept | The SA's outputs are ADRs and draft contracts; PR 37 holds documents and contracts only. | At design sign-off the SA records each invariant, a failing example, the guard id and its owner. A claimed writer task implements the guard, linked to the design. Enforcement is declared only after a protected run exercises the guard. |
| 8 | High | Accept | factory-research relies on an empty folder. | A clean profile: no project mounts, no history or memory, no corporate connectors. The question is approved by a person and names technologies only. The outbound query is checked against the project's identifier list, with a test that uses a harmless internal name. |
| 9 | High | Accept, smaller | The UserPromptSubmit hook sees the submitted text, not necessarily the bytes the client inserts. | The hook resolves each @-path and scans a bounded snapshot. It refuses an unreadable, linked, oversized or folder mention with its path. Whether the scanned bytes match the inserted ones is tested on the pinned client; if it cannot be shown, automatic insertion is turned off. |
| 10 | High | Accept | The deny rules are one file per class; the check is that a model is *named*. | Key the rules to role and invocation profile within the class. Validate the *effective* model against the stage's policy, and record what actually ran. |
| 11 | High | Accept | §9 denies the factory CLI; the project template says `factory verify`; the skeleton says `./verify.ps1 -Changed`; §11 writes `spec.md`. v3.5's port list also gave `publish` the Git preparation. | One credential-free entry point, `./verify` in the repo, for local runs and CI, running spec-check and test-select inside. `publish` stays the lead's Boards publication; Git preparation becomes a separate human command, `factory pr-prep`. `SPEC.md` everywhere. |
| 12 | High | Accept | "A developer cannot exclude it" is true for Claude's managed file only. | A common core plus a read-only critic profile for Codex. The launcher pins the critic's `CODEX_HOME` and checks the effective instruction chain. `/etc/claude-code/CLAUDE.md` is provisioned inside each WSL distro or container and checked after a rebuild. |
| 13 | High | Accept | 14 of the 24 template bullets name a guard; the glossary guard is not in the catalogue; the start-up row does not match its rule. | Each enforceable clause gets a stable id, a guard and a failing fixture; the rest are marked "review" or "launcher". Add the glossary guard (20 templates). Fix the start-up row. "The rules files agree" checks that every rule id exists in both, not that the prose means the same. |
| 14 | Medium | Accept | The eight headings would apply to `items.json`, `verify.json` and the critic's findings too. | The eight headings are for human-facing handoffs. Each machine artifact keeps its own versioned schema; the handoff cites it by id or digest. |
| 15 | Medium | Accept | The §11 tree lists 10 packs and omits factory-lead, factory-qa, factory-release and factory-grc; the .NET skills are missing from the hat. The record's "one or two skills each" is wrong: scrum-master 4, test-case-writer 3, release-assistant 4, vuln-triager 5. | Generate the tree, counts and hat chips from the model. Correct the v3.4 record row and the "twelve from the manual" count: four of the twelve manual parts were in the model before v3.5 (the scout with spec-check, the argue, the hunt, verify-report) and eight came in v3.5; hld, lld, systematic-debugging, webapp-testing, fp-check and the three .NET skills came from other tested skills. |
| 16 | Medium | Accept | Step 9 says "Haiku (digest)"; step 21 shows no hunter or refuter; step 27 charges the verifier but `act` lacks it; step 30 says "No model cost" while lead-assistant redoes the brief; the QA card says "drafted by the agent". | Correct `who`, `act`, `e`, `skills` and `model` on steps 9, 21, 27 and 30, and fix the QA card. |
| 17 | Medium | Accept | The digest job has no identity, output destination or missing-data rule. | A service identity that reads its named sources and writes only its report. Missing data is reported as missing, never as zero. Reruns are de-duplicated. |
| 18 | Medium | Accept | The port list records no provenance. | For each port: the source revision, reuse permission, dependencies, imported tests and local changes. Installed-client tests on each runtime, and a multi-PC exercise before an operation is enabled. |

## The rules files (11 rows)

All accepted:
- **The ladder** gains a column for who enforces each rung and when: ACLs, isolation and protected pipeline checks.
- **Work in progress.** One active item per developer becomes the default, and the business decision-maker is named.
- **Exclusion rule.** "Exclude the non-goals" replaces "inside its non-goals".
- **Staging rule.** The `git add -A` ban is narrowed to the developer's own index; the verifier's temporary-index hash is excepted.
- **PRs.** One reviewed PR per target landing, with the human publisher named for each operation.
- **Review.** The same-family self-check is set apart from the independent cross-family verdict and from the quota fallback.
- **Report shape.** One schema reference replaces the headings repeated in three places.
- **Fixes.** An in-scope fix is set apart from new work, with a numeric fix-round cap of two and the lead as escalation.
- **Mixed project clauses** are split into tested invariants and reviewed decisions.
- **Project choices.** ID layout, the conflict status, production egress and browser support become explicit choices per project.
- **Path rules** get real globs, owners and match fixtures, and their rule ids go into Codex's review packets.

## Reopened from round 8

These are covered by the findings above:
- **A2** by #6.
- **A5** by #1.
- **A20** by #13 and #15.

## Still missing

All accepted:
1. **Pilot exit criteria for hunts** (§15): useful defects, false dismissals, reviewer minutes and seat usage, compared with the current review.
2. **Distinct purposes:**
   - webapp-testing versus e2e-run;
   - fp-check versus refute-findings.
   - Defer explainer-graphic and routine HLD/LLD until a pilot deliverable needs them.
3. **Worktree retention** (§11): the launcher or a named person owns cleanup. A worktree is deleted only when clean, unclaimed and its evidence is kept.

## Not verified

- Codex's two documentation links (the Codex usage limits page and the AGENTS.md precedence page) were not opened.
- Its statement on how Codex selects its global file is taken from its own text.
- Every ruling above was applied as v3.6 on 2026-12-09; the set is in `versions/v10-src/`. Codex has not reviewed v3.6.

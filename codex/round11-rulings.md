# Round 11 — Claude's rulings on Codex's review of v3.7 (2026-12-09)

**Inputs**
- Codex's text: `codex/codex-argue9.md`. Its log: `codex/codex-argue9.log`. Its brief: `codex/prompt-argue9.txt`.
- The run: `codex exec`, read-only sandbox, `gpt-6.2-sol` at xhigh effort, exit 0. Rounds 9 and 10 ran on `gpt-6.2-astra`; the client's default model changed, the command did not.
- The packet: a scratch copy of v3.7 (`src/`, the plan), with `prev/` (v3.6), round 10's answer and its rulings. The one sentence naming the project and its owner was deleted from every copy. A scan for project and owner names found none.

**Verdict from Codex:** not ready. It reported:
- 15 round-10 rows not closed;
- 8 new findings (5 High, 2 Medium, 1 Low);
- 8 rules-file rows;
- 1 gap.

Round 10 had 13 rows not closed, 8 new findings (6 High), 8 rules rows and 1 gap.

**Ruling:** all accepted, four with a smaller fix (round-10 rows #7 and #15, new finding 7, rules row 1). None rejected. Every claim about the text was checked against `src/data.js` and the plan first, and each held. Six of them are places v3.7 left as they were:
- `HOOKS.PostToolUse` still says the launcher adds the claim generation to the report at the push.
- `rules-as-tests` still makes the agreement test catch a skipped guard.
- §6 still requires "no other active item" with no exception.
- §11 still deletes a clean, unclaimed worktree with no merge or disposition.
- Steps 11 and 15 use a risk tag, `data`, that §7 does not list.
- §10's opening still gives the project file as 41 lines.

## Round 10 not closed (15)

| Item | Ruling | Fix to apply |
|---|---|---|
| R9 #1 evidence | Accept | The digest of `verify.json` and the claim generation go only into the publication record, never into the hand-off it attests (`evidence-report`, `HOOKS.PostToolUse`, §9). The protected gate re-reads the current PR description's digest before completion, even when the source SHA is unchanged (§6, step 14). |
| R9 #3, #10 routing and models | Accept | Print the decision table in §7: the ordered risk-path and small-path patterns and the routing rows, with fixtures. Steps 11 and 15 say the task is tagged `migration`. Step 11 shows the model it used, Opus for the spec. The launcher refuses to credit a required verdict whose recorded model id is missing or outside the stage's policy. |
| R9 #4 full suite | Accept | A protected full-suite receipt for PR 52's merge tree before its completion, and for each RC before its first promotion. The run id and tree ride in the release manifest and are checked at every later promotion, production included (steps 22, 23, 29, 31, 33). |
| R9 #5 publish | Accept | `publish` reconciles both sets of keys: additions, amendments and the retirement of children dropped from the split are explicit. The approved payload, the remote id and the resulting revision are journaled before a resume. |
| R9 #7 design guards | Accept, smaller | No new item in the replay. The existing task 1210 owns the guard: its acceptance includes the guard's first protected pass, and the Feature closes only after it. Step 8 says so instead of "a writer task for each pending guard". |
| R9 #8 research egress | Accept | The identifier check matches the research destinations and methods only (the Learn MCP, web search and fetch). Tests: the same identifier is refused in a Learn query and accepted in an authorised Azure DevOps read and in a local prompt. |
| R9 #9 mention snapshots | Accept | Phase 0 records the three cases for each supported client and runtime. Automatic insertion is off until a pair passes all three. §9 describes the explicit scanned-snapshot route. |
| R9 #11 pinned verify | Accept | The launcher and CI run the pinned release's entry point directly; the repository's `./verify` only prints and runs that command for a person. `pr-prep` requires a PASS that the launcher's runner issued, bound to the tree, the base and the factory release. |
| R9 #13 holder coverage | Accept | `rules-as-tests` follows the holder table: an id missing from the rules file, its detail file or the holder table fails, and a guard-held id missing from the catalogue fails. Skip detection stays with the protected runner. |
| R9 #15 skill callers | Accept, smaller | Correct the lists, with no generator: `factory-qa` names the qa-verifier as the caller of `e2e-run` and `regression-select`, and the React hat carries `webapp-testing`. |
| R9 #17 digest joins | Accept | The protected release job writes the included items and merges into the release manifest. The incident records the failed deployment receipt and the restoring receipt (step 33). The digest counts production deployment ids before joining to items. |
| R10 #3 retirement | Accept | `ContractCollectionTests` passes a removal that a valid `RetirementCheck` receipt covers exactly. `CON-1` gets back v3.6's holder: the changed seam against every supported consumer, the contract gate. |
| R10 #5 spec paths | Accept | The §11 tree shows `specs/<feature>/SPEC.md` and `specs/<feature>/tasks/<item-id>/` with `SCOUT.md`, `SPEC.md` and `ARGUE.md`. §7 puts a lane's `ARGUE.md` there. PR 37's allowed paths and the SA's edit profile include `specs/<feature>/`, whose `SPEC.md` is PR 37's output. |
| R10 #6 unresolved scans | Accept | Unresolved findings, with their owners and the evidence still needed, go into the digest-bound GRC record. A material unresolved one needs the officer's disposition before attestation (step 29, §6). |
| R10 #8 worktrees | Accept | One predicate in the model and §11: no claim, archived evidence, and a merge or recorded disposition that accounts for local commits, dirty and untracked changes and recovery checkpoints. |

## New findings (8)

| # | Sev | Ruling | Fix to apply |
|---|---|---|---|
| 1 | High | Accept | The launcher posts the publication record to the PR as a status under its own service identity, which the agent's identity cannot write. The record is bound to the item, the source SHA, the target and the generation. The protected runner reads it from there and refuses one that is missing or does not match. |
| 2 | High | Accept | An equal-tree reuse is keyed on the tree and the protected suite's identity: the factory release, the suite definition and the guard manifest's digest. Any mismatch reruns. |
| 3 | High | Accept | `GuardManifestCheck` leaves the guard inventory: it is the runner's own control, a separately required status. The catalogue has 23 guard tests. A fixture shows that omitting the comparator or a required test blocks the PR. |
| 4 | High | Accept | The claim-generation and evidence checks apply to every PR whose source branch names a claimed item, whatever its prefix, `hotfix/*` included. A stale-generation fixture covers PR 61's path. |
| 5 | High | Accept | An unresolved material hunt finding becomes a blocking PR thread. The merge turn waits until a test resolves it or the lead records a disposition against the reviewed revision. |
| 6 | Medium | Accept | Step 21 adds the lead-side pr-reviewer, `prvL`, whose blind verdict is recorded before it sees the dispositions. |
| 7 | Medium | Accept, smaller | Step 5 notes that the domain check runs read-only. The BA card says that its authority is the definition's ceiling. No change to `app.js`. |
| 8 | Low | Accept | §10's opening takes its counts from the printed template. |

## The rules files (8)

All eight are accepted, the first with a smaller fix:
1. **One active item.** §6's claim allows the lead's recorded exception. The cap is checked at claim and again by the stale-claim report. Two concurrent claims from two PCs can both pass, and the report catches it; it is not serialised.
2. **Staging and ids.** `pr-prep` checks the local index. The protected gate checks the committed diff, the item id in each introduced commit, and the PR title and link. The temporary-index exception stays.
3. **Fix rounds.** The launcher's journal keeps the repair count across a resume and refuses a third coder-and-verifier round, routing it to the lead (step 13).
4. **DES-8 and SCR-1.**
   - `DependencyGraphTests` checks use of the technology client's types outside the owner module, not only package references. Its fixture: a call through a transitive reference.
   - The render fixture uses the matrix's narrowest viewport.
5. **CON-2 and CON-4.**
   - `ErrorCatalogTests` finds any business error constructed outside the catalogue.
   - `ApiContractTests` sends an invalid request to each endpoint and checks that it is rejected before the handler has any effect.
6. **CON-5 and DAT-3.**
   - `PagingTests` walks the pages, and no row is skipped or repeated.
   - `SeedIdempotencyTests` compares the first start's rows with the canonical seed.
7. **DAT-4.** The holder is split: `StartupRefusalTests` covers the missing setting, and `ForbiddenCallsTests` finds a host, URL or connection-string literal in code.
8. **RUN-2 and RUN-3.**
   - The duplicate-delivery fixture includes a job that commits its effect twice and turns the gate red.
   - `RUN-3` reads: every outside call that fails or exhausts its retries ends in an explicit terminal failure state, and that path is tested.

## Still missing (1)

1. **The hunt comparison (§15, `PILOT`).**
   - The second reader is named at kickoff and is never the original refuter.
   - An ordinary-review verdict on the same pre-hunt revision is locked before the hunt's results are shown.
   - The sampled refutations are judged independently, and both routes are scored.

## Not verified

- Applied as v3.8 on 2026-12-09 (`versions/v12-src`): 46 model replacements and 2 step-scoped inserts, 23 plan edits after v3.7's chain, the rules files 43/30 and 43/26 (every id with a holder), 23 guard tests with the manifest check as the runner's own required status, the report's two blocks and a v3.8 row. Checked: 34 steps, 0 bad refs; the map 36 agents and 36 beacons, 0 WebGL errors; the plan 17 sections, tags balanced, 0 console errors at 1366 and 412, no page overflow at 412 (fresh pages, top and #rules, v3.7 and v3.8 alike).
- The render script's own line at 412 printed a page width of 1366; two fresh-page measurements printed 412 with no element widening the page, so the script's figure is read as a measuring artefact, not fixed.
- The map's visible-label count before entering the floor read 59, 15 and 20 on three runs: it is counted before the camera settles and is not a regression signal.
- The design critiques, as opposed to the text claims, were accepted on their reasoning; no tool exercised them.

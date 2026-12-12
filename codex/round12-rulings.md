# Round 12 — Claude's rulings on Codex's review of v3.8 (2026-12-09)

**Inputs**
- Codex's text: `codex/codex-argue10.md`. Its log: `codex/codex-argue10.log`. Its brief: `codex/prompt-argue10.txt`.
- The run: `codex exec`, read-only sandbox, `gpt-6.2-sol` at xhigh effort, exit 0.
- The packet: a scratch copy of v3.8 (`src/`, the plan), with `prev/` (v3.7), round 11's answer and its rulings. The one sentence naming the project and its owner was deleted from every copy. A scan for project and owner names found none, in the packet and in the brief.

**Verdict from Codex:** not ready. It reported:
- 14 round-11 rows not closed;
- 7 new findings (6 High, 1 Medium);
- 7 rules-file rows;
- no gap.

Round 11 had 15 rows not closed, 8 new findings (5 High), 8 rules rows and 1 gap.

**Ruling:** all accepted, two with a smaller fix (round-11 new finding 1, rules row 7). None rejected. Every claim about the text was checked against `src/data.js` and the plan first, and each held.

Two of them are misses in how v3.8 was applied, not in the rulings:
- The edit adding `prvL` matched step 13's `act` list, not step 21's, so the map lights the lead's blind reviewer during the developer's self-review. The replacement was counted (one match), but nothing checked which step it landed in.
- A static paragraph of the plan still says the launcher "adds the bound Claim generation as its own field at the push"; v3.8 changed the model's text and §9 but not that paragraph.

For v3.9, every edit to a step's `act`, `e` or text is checked against the step's title after the patch, and each old phrase is searched in the finished plan, not only in the model.

## Round 11 not closed (14)

| Item | Ruling | Fix to apply |
|---|---|---|
| R9 #1 final evidence | Accept | The plan's static paragraph says the claim generation and `verify.json`'s digest go only into the publication record. The organisation file's citation rule names that exemption. The protected completion path re-reads the PR description, the claim and the evidence immediately before it completes (step 16's merge turn shows it). A fixture edits only the description of a green PR, with both SHAs unchanged, and completion is refused. |
| R11 #1 publication timing | Accept, smaller | At the push the launcher freezes and journals the record. After the PR exists (step 14), the launcher's status-only publisher posts it bound to the PR and its iteration, and attaches `verify.json` to the PR validation run as a protected pipeline artifact, with no separate evidence store. The required status names its context and issuer, and the PR stays pending until both the record and the file verify. Step 13 and `qa-verifier` say "frozen at the push, posted after the PR opens". |
| R9 #3, #10 routing | Accept | The §7 table splits into three decisions: the change class (risk, small or ordinary, by exact project-resolved globs with exclusions), spec materiality, and the quota rule. Fixtures add a materially changed small spec (the argue runs) and a quota refusal on a risk route (waits) and on an ordinary route (deferrable by the lead). |
| R9 #4 the manifest through promotion | Accept | One protected, fail-closed manifest check in `deploy-gate`, before the first deployment of a candidate and at every promotion. It resolves the trusted run id, the PASS, the candidate tree and the suite identity. The replay shows it for rc.1 (before SIT), rc.2, rc.3 and the hotfix. PR 52's pre-completion receipt on its proposed merge tree stays a separate requirement. |
| R9 #7 the guard's receipt | Accept | 1210's published acceptance names the guard id. Step 19's merge turn for PR 44 records the guard's first protected PASS on the reviewed tree. 1210's close (step 21) and the Feature's close (step 32) require that receipt. |
| R9 #8 research egress | Accept | The research predicate sits on the wildcard hook with explicit tool and method matches: the Learn MCP, web search and fetch. Fixtures refuse a listed identifier in each of the three, and accept it in an authorised Azure DevOps read and a local prompt. |
| R9 #11 pinned verify | Accept | Step 13 runs the protected runner's direct invocation, which issues the PASS. `./verify` is the person's convenience command and never a source of an admissible PASS. |
| R9 #17 digest joins | Accept | The protected release job writes the item-and-merge list for every candidate. Each production deployment receipt carries its manifest id. The incident records the detection time, the dated restoration signal and both receipt ids. The digest joins by those ids after counting deployments. |
| R10 #5 the Feature spec | Accept | Step 5's hook and claimed paths allow `specs/<feature>/SPEC.md`. Step 5 produces it, step 6's packet includes it, and step 7's output names it. |
| R10 #6 unresolved scans | Accept | §6 and the GRC gate make the digest-bound record (the unresolved findings, owners, missing evidence and disposition) a prerequisite to the attestation, the hotfix included. A material unresolved finding without the officer's disposition blocks. |
| R10 #8 worktrees | Accept | The local-work check applies on both paths: a worktree is removed only when it is unclaimed, its evidence is archived, and either its landing accounts for every local commit, dirty and untracked change and checkpoint, or a recorded salvage or discard does. |
| R11 #5 hunt threads | Accept | The refuter journals each unresolved material finding before the push. After the PR opens, the developer posts it, or reconciles it by finding id, as a blocking thread. The merge gate compares the journal with the PR's threads and requires, for each entry, evidence on the current revision or the lead's disposition. |
| R11 #6 the blind reviewer | Accept | Move `prvL` and its edge from step 13 to step 21, beside the blind-verdict note. |
| R11 rules row 1 the cap | Accept | `stale-claim-report` groups every active claim by assignee, reads the lead's recorded exceptions and flags an unexcepted duplicate apart from a stale claim. A fixture makes two fresh claims. |

## New findings (7)

| # | Sev | Ruling | Fix to apply |
|---|---|---|---|
| 1 | High | Accept | Two records, not one "manifest". The immutable **build manifest** carries the source commit SHA and the Git tree as separate fields, the digest, the SBOM, the items and merges and the full-suite receipt. After authorization, an immutable **deployment envelope** references that manifest and fixes the target, flags, configuration, window and change record. Each field is compared with its own source of truth. Step 29 stops calling `d410c9e` a tree. |
| 2 | High | Accept | A protected rollback mode under the recorded rollback authorization, bound to the exact known-good manifest, its qualification and the schema kept, passes the production check without a new candidate. It is rehearsed with the new gate in pre-production before the first release (step 28). |
| 3 | High | Accept | The design PR gets a claim-bound publication path: a typed design attestation (the argue verdict's digest, the baseline files' digests, and the schema and compatibility proof) posted by the launcher like any record. No branch prefix is exempt. |
| 4 | High | Accept | The approved manifest carries each guard's applicability predicate. The protected runner derives `not applicable` from the diff itself, never from the PR. Fixtures: an ordinary React PR, and a migration PR whose generator check is omitted (blocked). |
| 5 | Medium | Accept | PR 58 records its row-4 hunt or the lead's explicit deferral. The hotfix routes the same way. A quota deferral applies to row 4 only, everywhere, `WHATIF` included. |
| 6 | High | Accept | `publish` stops on a dropped key whose child has a live claim, an open PR or landed work, for the lead to reconcile. Landed history is kept with a superseding disposition, never retired as unused. A retirement with that disposition counts as closed for the Feature. A fixture covers a timeout during retirement. |
| 7 | High | Accept | External research leaves the repo-mounted writer: the writer has no Learn MCP, web search or fetch. It asks the clean research profile through a sanitized, person-approved brief (§9, §11, §12, `AGENTS.coder`). |

## The rules files (7)

All seven are accepted, the last with a smaller fix:
1. **DES-8.** A review holder joins the guard: a technology wrapper that exposes ordinary types outside the owner contract.
2. **CON-4.** The fixture shows an invalid request accepted, or a side effect committed, not merely reaching the handler.
3. **DAT-4.** Literal detection stays with `ForbiddenCallsTests`. Other environment values (timeouts, region choice) get a review holder.
4. **RUN-6.** The protected validation compares `./verify` with its approved form by hash, without executing candidate code.
5. **Holder pairs.** `rules-as-tests` and `RulesFilesAgreeTests` compare the declared rule-to-holder pairs, not only the ids. A fixture removes one of two guards mapped to the same id. The skill's text drops "every rule a machine can check gets a guard" and follows the holder table.
6. **Sync commits.** `pr-prep` writes the base-sync merge commit's message with the item id, so the gate's per-commit check needs no exception.
7. **Deterministic tests.** Smaller: no new guard. `UnboundedWaitTests` also fails on a fixed sleep and on a wall-clock read in a test, with a fixture for each.

## Still missing

None.

## Not verified

- Applied as v3.9 on 2026-12-09 (`versions/v13-src`): 22 model replacements and 39 step-bound edits, each bounded to the step it names, then a landing check (17 phrases, each in its intended step, `prvL` in step 21 only: 0 misses); 23 plan edits after v3.8's chain; the rules files 43/30 and 43/26; 23 guard tests; the report's two blocks and a v3.9 row. Step 15's monitor line still said "data tag" and was corrected in passing.
- Checked: 34 steps, 0 bad refs; the map 36 agents and 36 beacons, 0 WebGL errors; the plan 17 sections, tags balanced, 0 console errors at 1366 and 412, page width 412 at 412.
- "Release manifest" stays in seven places of the plan on purpose: four name the factory's own release manifest, a different record, and three are the v3.8 history rows.
- The design critiques, as opposed to the text claims, were accepted on their reasoning; no tool exercised them.

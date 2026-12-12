# Round 10 — Claude's rulings on Codex's review of v3.6 (2026-12-09)

**Inputs**
- Codex's text: `codex/codex-argue8.md`. Its log: `codex/codex-argue8.log`. Its brief: `codex/prompt-argue8.txt`.
- The run: `codex exec`, read-only sandbox, `gpt-6.2-astra` at xhigh effort, exit 0.
- The packet: a scratch copy of v3.6 (`src/`, the plan), with `prev/` (v3.5), round 9's answer and its rulings. The one sentence naming the project and its owner was deleted from every copy. A scan for project and owner names found none.

**Verdict from Codex:** not ready. It reported:
- 13 round-9 items not closed;
- 8 new findings (6 High, 2 Medium);
- 8 rules-file rows;
- 1 gap.

Round 9 had 18 findings, 11 rows, 3 reopened items and 3 gaps.

**Ruling:** all accepted, one (#7) with a smaller fix. None rejected. Every claim about the text was checked against `src/data.js` and the plan first. Five of them are cases where v3.6 claimed more than it delivered:
- Step 13's `what` still says the refuter drops a finding.
- The `model` fields of steps 21 and 30 were not changed, although §16 says they were.
- Step 11 says "Sonnet (scout and spec)", against the spec-writer's Opus on a risk tag.
- §9's SubagentStop row still gives only the eight headings.
- The developer cards still list `publish` and no `pr-prep`.

## Round 9 not closed (13)

| Item | Ruling | Fix to apply |
|---|---|---|
| #1, A5 evidence | Accept | Freeze the report after the final runs. `verify.json` attests its digest. A separate publication record holds both digests and the push-time claim generation, and is validated against the actual PR description, again after an edit. |
| #2 hunt | Accept | Correct step 13's `what`. The lead's pr-reviewer gets its own packet with no hunt findings and no prior verdicts, and its verdict is recorded before it sees the dispositions. |
| #3 small and quota | Accept | Publish the ordered small-path and risk-path patterns with fixtures. Step 6, the quota scenario and the launcher use one decision table for spec reviews, hunts and deferrals. |
| #4 full suite | Accept | The protected full-suite result is a required check on the integration PR and on every release promotion, with its run id and tree. The equal-tree shortcut must find an existing protected pass. Steps 22, 29 and 33 name it. |
| #5 resume and publish | Accept | `publish` reconciles each existing child against the intended payload and its recorded revision. An equal child is reused. On a difference it stops for a reviewed amendment. |
| #7 design invariants | Accept | The guard list goes into PR 37's sign-off, and step 8 creates its implementation tasks. A guard shows as pending until its first protected pass. Correct §12's sentence. |
| #8 research egress | Accept | Check the actual Learn query at the MCP call (PreToolUse on that MCP), not at the prompt. Scope the identifier rule to outbound channels, so a local project prompt may name the project. |
| #9 mention snapshots | Accept | Qualify each client and runtime with a file replaced between the scan and the insertion, plus timeout and scanner-failure cases. Insertion stays on only where the client consumes the scanned snapshot. |
| #10 effective model | Accept | The launcher resolves the stage's model policy for every invocation, including direct starts, and records the model id returned. Step 11 separates the scout (Sonnet) from the spec (Sonnet, Opus on a risk tag). |
| #11 verify and pr-prep | Accept | Local `./verify` dispatches to the same pinned factory release as CI. Correct step 14. The developer cards get `pr-prep`; `publish` stays on the lead's card. |
| #13 rule coverage | Accept | One holder table covers every rule id, including the ones held by review and the network policy. `RulesFilesAgreeTests` checks guard membership only for guard-held rules. The verify and glossary lines get ids (RUN-6, SCR-2). |
| #14 report schemas | Accept | §9's SubagentStop row follows `HOOKS.SubagentStop` and names the artifact-type field used at publication. |
| #15 packs | Accept | Each skill has one defining pack, its callers and a phase. The §11 tree and §15 rollout follow them, with the four missing packs added to the rollout. `release-cut` is placed in one pack only. |
| #16 replay | Accept | Step 21's model: Sonnet and Codex (the hunt). Step 30's: Sonnet for the lead-assistant's brief. |
| #17 digest joins | Accept | Deployments are selected in the window and followed through their release manifest to the included items and earlier merges. Incidents link to deployment receipts and restoration events. Deployments are counted by deployment id. |

## New findings (8)

| # | Sev | Ruling | Fix to apply |
|---|---|---|---|
| 1 | High | Accept | The protected runner compares the guard ids it executed, and their outcomes, with an approved manifest. A removal from the manifest needs the lead's review. Add a fixture that skips the agreement test itself. |
| 2 | High | Accept | Each fixture states its failing observation: a table that overflows at a named viewport; an application that starts with a required setting absent; a catalogue literal duplicated outside its declaration. |
| 3 | High | Accept | Retirement of a contract field gets its own protected check against the consumer matrix and the retirement approval. Contract-first ordering is the baseline gate's. |
| 4 | High | Accept | Restore what v3.5 required: a job is idempotent, with duplicate delivery tested against committed effects, and an outside call has an explicit terminal failure state. The new retry condition stays. |
| 5 | High | Accept | The Feature baseline lives at `specs/<feature>/SPEC.md`; each lane at `specs/<feature>/tasks/<item-id>/SPEC.md`. `spec-check` is given the claimed lane's path. |
| 6 | High | Accept | `fp-check` gains an "unresolved" outcome, with the evidence needed and an owner. A material unresolved result stays open for the GRC officer. |
| 7 | Medium | Accept, smaller | The BA's tools text names both profiles, the drafting one and the read-only domain-check one, so the inspector shows both. There is no per-step profile machinery in the map. |
| 8 | Medium | Accept | A worktree is removed only after its change is merged, or after a recorded salvage or discard decision. A needed local commit or checkpoint is preserved first. |

## The rules files (8)

All eight are accepted:
- **One active item.** A second active item needs a lead exception recorded in `claim`, and the cards say so.
- **Staging and ids.** `pr-prep` and the protected validation check the staged paths, the item id in each commit and the PR title. The verifier's temporary index stays the exception.
- **Cross-family review.** The rule names the stages that need another model family: the baseline argue, the hunt, and the lead slot on a risk-tagged diff. The rest may be same-family.
- **Small fixes.** The small-fix exception is in-scope only. The fix-round count is kept in the launcher's journal, so a restarted session still stops before round 3.
- **Clauses no guard covers.** DES-4, CON-2, CON-3 and CON-4 get a check for each advertised clause, or an explicit review holder.
- **DAT-2 and DAT-4.** DAT-2 is held by the generator check. DAT-4 states its environment scope, and the v3.5 rule "environment values live in configuration" comes back.
- **Negative fixtures.** DES-8 gets a fixture that goes around the owner contract. RUN-5 gets a forced rollback of a business write.
- **Path rules.** The seven path rules are printed in §10 with their patterns, owners, rule ids and a positive and a negative path each.

## Still missing (1)

1. **The hunt pilot (§15).** The pilot needs:
   - a named second reader who rechecks a sample of refuted findings;
   - the same items reviewed the ordinary way for comparison.

## Not verified

- Every fix above was applied as v3.7 (2026-12-09); the v3.6 set is kept in `versions/v10-src/`, the v3.7 set and its scripts in `versions/v11-src/`.
- The design critiques, as opposed to the text claims, were accepted on their reasoning; no tool exercised them.

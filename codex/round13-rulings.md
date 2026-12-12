# Round 13 — Claude's rulings on Codex's review of v3.9 (2026-12-09)

**Inputs**
- Codex's text: `codex/codex-argue11.md`. Its log: `codex/codex-argue11.log`. Its brief: `codex/prompt-argue11.txt`.
- The run: `codex exec`, read-only sandbox, `gpt-6.2-sol` at xhigh effort, exit 0.
- The packet: a scratch copy of v3.9 (`src/`, the plan), with `prev/` (v3.8), round 12's answer and its rulings. The one sentence naming the project and its owner was deleted from every copy. A scan for project and owner names found none, in the packet and in the brief.

**Verdict from Codex:** not ready. It reported:
- 14 round-12 rows not closed;
- 4 new findings (3 High, 1 Medium);
- 4 rules-file rows;
- 1 gap.

The trend over the last three rounds:

| Round | Rows not closed | New findings | Rules rows | Gaps |
|---|---|---|---|---|
| 11 (v3.7) | 15 | 8 (5 High) | 8 | 1 |
| 12 (v3.8) | 14 | 7 (6 High) | 7 | 0 |
| 13 (v3.9) | 14 | 4 (3 High) | 4 | 1 |

New findings fall. Rows not closed stay near 14, because each fix adds a mechanism whose next level of detail Codex then asks for.

**Ruling:** all accepted, one with Codex's own smaller option (R9 #1: the immutable record is authoritative and the description is a display copy). None rejected. The text claims were checked against `src/data.js` and the plan, and the ones checked held:
- step 18's "argue when tagged";
- step 30's "CR-0412 and its manifest";
- `ENVS.prod` still naming one manifest;
- §11's tools matrix still granting the Learn MCP to the coder and the architect;
- the §7 small row's quota cell contradicting decision 2.

Two are misses in how v3.9 was applied, not in the rulings:
- Step 14 makes the status-only publisher post the hunt threads; the ruling gave that to the developer.
- The §7 table says a small item is unaffected by a quota refusal, while decision 2 can give it a Codex argue.

## Round 12 not closed (14)

| Item | Ruling | Fix to apply |
|---|---|---|
| R9 #1 completion | Accept, Codex's smaller option | The immutable publication record is authoritative, and the PR description is a display copy the gate never trusts. Completion goes only through the protected completer, for the lead and the deputy alike: a required status that only the completer sets at completion time blocks a direct completion in the browser. Fixtures: a direct completion attempt on a green PR, and an edit during completion. |
| R11 #1 publication | Accept, the smaller fix kept | The bytes are frozen at the push. A protected publisher, with upload rights and nothing else, binds `verify.json` to the exact PR iteration and its validation run. The status-only publisher posts the record under a pinned context and identity. The check stays pending until both verify. PR 52, the integration PR, names no claimed item, so its record is the full-suite receipt alone. |
| R9 #3, #10 routing | Accept | Quota applies to the stage the first two decisions select. A required spec argue waits whatever the class, and only an ordinary item's hunt can be deferred. The §7 quota column, step 6, `WHATIF` and step 18's summary say so. Fixtures add a quota refusal on a materially changed small spec and on an ordinary one. |
| R9 #4 every promotion | Accept | Step 29 records the manifest check before QA #137 and pre-production #139. The GRC attestation names #139's checked deployment. The UAT equivalence record stays distinct from a deployment. |
| R9 #7 the guard's id | Accept | The guard gets a stable id, `GRD-CANCEL-NO-SHIP`, in PR 37 and AB#1210. PR 44's merge turn shows its protected run id, the reviewed tree and the PASS. Both closures check that receipt. |
| R9 #17 one receipt schema | Accept | Normal, emergency and rollback deployments write one receipt shape, with the build manifest id and the envelope id. DR-0413 and the rollback receipt show both, and the digest join is exercised for each. |
| R11 #5 hunt threads | Accept | The developer posts and reconciles the threads by finding id. The frozen, revision-scoped hunt list's digest goes into the publication record, and the protected gate retrieves it. Fixtures: a missing thread, and a resolved thread with neither current evidence nor a scoped disposition. |
| New #1 manifest and envelope | Accept | A protected release job publishes the envelope after authorization, with the exact build manifest id (step 30 says so, replacing "CR-0412 and its manifest"). The manifest's schema names the authority for each field: the protected tag and build, the artifact and SBOM digests, the recorded merge turns and the suite receipt. All four candidates use it. |
| New #2 rollback | Accept | v1.7.2's manifest, flag and configuration revisions are qualified and retained, with their compatibility with schema 0042. Pre-production records a successful application rollback through the new gate. After the health window, a rollback needs the PM's new authorization and its own rollback envelope (`WHATIF`, step 32). |
| New #3 design attestation | Accept | A design evidence schema: the reviewed baseline and the verdict are frozen at the push, and protected PR validation adds the schema and compatibility receipt before the design status succeeds. The claim, path, SHA and iteration checks stay common. §6, step 14 and the organisation rules name the design branch's evidence. |
| New #4 applicability | Accept | §12 and `factory-core` use the applicability rule. `MigrationGeneratorCheck` applies when the owning model, its mapping or its configuration changes, even with no migration file in the diff. Fixture: a model-only change with no migration is blocked. |
| New #5 port hunts | Accept | Every port is routed on its own diff. It needs its own ordinary hunt or a recorded deferral, unless a carry rule proves the same code and context and binds the findings and refutations to the port (PRs 59, 60, 62, 63; §7). |
| New #6 dropped children | Accept | Feature closure recognises the approved superseding disposition and keeps the landed record. Fixture: a retirement succeeds remotely, its response is lost, and the resume reconciles that same child without duplicating or erasing it. |
| New #7 research isolation | Accept | The §11 matrix, the role profiles and the managed allowlists agree. The architect's external research also goes through the clean profile, so the Learn MCP is granted only to the research profile. |

## New findings (4)

| # | Sev | Ruling | Fix to apply |
|---|---|---|---|
| 1 | High | Accept | Risk and control-file matching use the protected full diff. Small classification separates the item's own lane evidence (its `specs/<feature>/tasks/<item-id>/` files) from implementation paths. `AGENTS.md`, `CLAUDE.md`, `.claude/**` and the release surfaces are never small. Fixtures for both cases. |
| 2 | High | Accept | `ROOMS.prod`, `ENVS.prod` and §6 come from the same record definitions and show the build manifest, the deployment envelope and the receipt links separately. |
| 3 | High | Accept | The run records what became live at cutover, separately from the smoke and health qualification. Rollback and the hotfix base resolve the observed live deployment. Fixture: a smoke that fails after cutover. |
| 4 | Medium | Accept | Steps 29 and 33 light the developer's critic and refuter, with their hand-off edges. |

## The rules files (4)

All four are accepted:
1. **DES-8, DAT-4.** The review briefs ask for them by name: the boundary review traces any wrapper that exposes ordinary types, and the configuration review looks for hard-coded environment values in code.
2. **Holder pairs.** `rules-as-tests` checks every pair in the rules file, its detail file and the holder table, and only guard-held pairs in the catalogue (§§8, 10, 12 and the skill). "Every machine-checkable rule gets a guard" is dropped wherever it remains.
3. **Fail-first proof.** A defect's evidence needs a failing run of its case on the pre-fix revision and a passing run on the final tree, or a recorded exception (`verify-report`, the evidence schema).
4. **Generated files.** An inventory names what is regenerated and compared in protected validation (the migrations, the OpenAPI client) and what stays a review check.

## Still missing (1)

1. **An Azure rehearsal gates the pilot (§15).** Before go, an Azure rehearsal exercises the real publication and completion path:
   - publication to the wrong iteration or run;
   - a description-only edit on a green PR;
   - a direct completion attempt by an authorised merger.

## Not verified

- Applied as v3.10 on 2026-12-09 (`versions/v14-src`):
  - the model: 18 replacements and 38 step-bound edits; the landing check found each of 23 new phrases in exactly its intended steps, and the critic and refuter lit in steps 29 and 33 (27 checks, 0 misses);
  - the plan: 19 edits after v3.9's chain;
  - the rules files: 43/30 and 43/26, 23 guard tests, 5 organisation lines reworded with no count changed;
  - the report: its organisation block and a v3.10 row.
- One chain change: the production row now comes from the model, so v3.9's plan script runs as `post39b.py` without its replacement of that row.
- Checked:
  - 34 steps, 0 bad refs;
  - the map: 36 agents and 36 beacons, 0 WebGL errors, no difference from v3.9's render;
  - the plan: 17 sections, tags balanced, 0 console errors at 1366 and 412, page width 412 at 412;
  - none of the ten replaced phrases is left (among them "argue when tagged", "CR-0412 and its manifest", "a small item has no Codex stage" and "four go/no-go checks").
- The design claims are still accepted on their reasoning; only the Azure rehearsal now named in §15 can prove the completion and publication behaviour.
- The design critiques, as opposed to the text claims, were accepted on their reasoning; no tool exercised them.
- Several fixes describe Azure DevOps behaviour (status policies, completion routes, artifact binding) that only a rehearsal against a real organisation can prove. That is the gap above.

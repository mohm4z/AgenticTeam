# Factory kit audit, 2026-12-10

Read-only audit of `F:\ZatProj\ClaudeCode\AgenticTeam\pilot\factory` against `reports\Bayan practices for the factory.md` (called "the review"), `pilot\TRIAL-PLAN.md` and `pilot\log\T0..T4.md`. Paths below are relative to `pilot\factory\` unless stated. Nothing was run except the kit's unit tests once (143 tests, OK, 21.2 s) and read-only Python that counted and printed files.

## 0. Counts

| What | Count | Source |
|---|---|---|
| Agents | 10 (+ 4 guard profiles with no agent file: `domain-check`, `research`, `Explore`, `unbound`) | `plugins/factory-core/agents/*.md`; `lib/factory/policy.py:52-71` |
| Plugins | 14 (13 + `factory-cycle` added in T4') | `.claude-plugin/marketplace.json` |
| Skills (SKILL.md files) | 77; built with real steps 4 substantive + 15 thin (one to three lines, most wrap one CLI command) = 19; 58 are the generated placeholder (identical three-bullet "How") | counted by script: a file lacking the sentence "Work only inside the session's binding" is real |
| Skills listed NOT built | 41 | `NOT-BUILT.md:3` ("Built: 73; not built: 41"; the 4 cycle skills came after) |
| Hooks | 6 events; 2 declared fail-closed (PreToolUse, UserPromptSubmit) | `plugins/factory-core/hooks/factory-hooks.json:1-22` |
| CLI commands | 25 = 17 person-only + 2 protected-pipeline-only + 6 agent-allowed | `lib/factory/__main__.py:4,26-67`; `policy.py:40` |
| Unit tests measured | **143, OK** (`python -m unittest discover -s .` in `tests/`) | 10 files; T4.md:20 says "126 -> 143" so the log matches |
| Guard catalogue | 23 rows, manifest 24 entries, 7 path rules, 26 rule ids | `project-template/guards/CATALOGUE.md:8-29`, `guards/manifest.json`, `.claude/rules/*.md`, `AGENTS.md` |

## 1. Inventory

### 1.1 Agents (all `plugins/factory-core/agents/<name>.md`; name = guard profile, checked by `tests/test_generated.py::test_agents_are_the_guards_profiles`)

Every profile also has a generic allowed+denied case in `tests/test_policy.py::test_each_profile_has_an_allowed_and_a_denied_case`.

| Agent | Model (front matter) | Tools (front matter) | Guard profile: class, may write, Bash, MCP (`policy.py`) | Specific test |
|---|---|---|---|---|
| business-analyst | sonnet | Read Glob Grep Edit Write | D; `docs/specs/**`; no Bash; ado read, figma read (:57) | none beyond the generic |
| coder | sonnet | Read Glob Grep Edit Write MultiEdit Bash Agent TodoWrite | W; the item's paths; build + read-only + mutating programs + git; playwright, ado read (:53-55) | `test_coder_writes_inside_its_paths_and_needs_its_claim`, `test_coder_write_outside_paths_refused`, `test_push_refused_however_wrapped`, `test_inline_code_refused` |
| critic | opus (body says Codex when Claude wrote the work) | Read Glob Grep | R; writes nothing; no Bash (:63) | generic only |
| lead-assistant | sonnet | Read Glob Grep | D; writes nothing; no Bash; ado read (:62) | generic only |
| pr-reviewer | sonnet | Read Glob Grep | R; reads only; ado read (:64) | `test_pr_reviewer_reads_only` |
| qa-verifier | sonnet | Read Glob Grep Bash Write | T; `.verify/{run}/**`; build + read + git read; playwright (:66-67) | generic only |
| security-reviewer | sonnet | Read Glob Grep | R; no Bash, no MCP (:65) | generic only |
| solution-architect | sonnet | Read Glob Grep Edit Write | D; `docs/adr/**`, `specs/{feature}/**`, `contracts/**` only on its own `docs/<item>-` branch (:59-60) | `test_the_contract_is_written_only_on_the_items_own_docs_branch`, `test_a_design_launch_works_on_the_items_docs_branch` |
| spec-writer | sonnet | Read Glob Grep Edit Write | D; `specs/{feature}/tasks/{item}/**`; no Bash (:56) | `test_spec_writer_subagent_held_to_its_folder` |
| work-item-splitter | haiku | Read Glob Grep Write | D; `specs/{feature}/split/**`; ado read (:61) | generic only |

Inconsistencies between an agent's text and its profile (a finding, not a test failure):
- `spec-writer.md` says "the factory CLI's spec-check passes SPEC.md" but the profile has no Bash (`policy.py:56`), so the agent cannot run it.
- `critic.md` says "codex exec -s read-only" but the profile has no Bash (`policy.py:63`), and nothing in `lib/` launches Codex (grep: "codex" appears only in agent/skill text and `tools/build_from_model.py:122`). The Codex critic therefore cannot run inside the guard.
- `coder.md` promises `docker`, "Migrations/ mounted read-only" and "the launcher runs the pinned generator"; `policy.py:41-43` denies `docker`, `README.md:30-31` says isolation is hooks only, and no generator step exists in `launcher.py`. The coder's skill list names unbuilt skills (`dotnet-slice`, `ui-states`, `outbox-inbox`: `NOT-BUILT.md:24,32,35`).
- `policy.py:317-318` denies any model containing "fable" with the text "no Fable anywhere": a Bayan-specific rule carried into the generic guard.

### 1.2 Plugins and skills

| Plugin | Skills (SKILL.md) | Status |
|---|---|---|
| factory-core | clarify, evidence-report, git-worktree, verify | evidence-report, git-worktree, verify: thin real (:21-24 lines); clarify: placeholder |
| factory-cycle | dev-task (42 lines), lead-intake (34), lead-merge (29), lead-split (46) | the only substantive skills; real numbered steps wired to `factory request/publish/start/open/verify/finish/merge` |
| factory-spec | scout, spec-check, spec-feature | spec-check thin real (wraps `factory spec-check`); scout and spec-feature placeholders |
| factory-review | acceptance-proof, scope-check, test-evidence-check, verify-report (thin real); code-hunt, diff-review, refute-findings (placeholder) | hunt/refute are placeholders |
| factory-lead | ado-item-draft, slice-work (thin real); conflict-brief, dependency-map, estimate-draft, merge-order, merge-readiness, release-cut (placeholder) | |
| factory-qa | e2e-run, regression-select (thin real); defect-report, exploratory-charter, test-cases-from-acceptance, test-data-versioning, test-plan (placeholder) | defect-report is a placeholder |
| factory-release | deploy-gate, migration-gate (thin real, wrap CLI); go-no-go-brief, release-notes-draft, rollback-plan, smoke-check (placeholder) | |
| factory-dotnet | safe-migration (thin real); api-endpoint, dotnet-testing, query-plan-check, seed-reference-data (placeholder) | |
| factory-business (10), factory-architecture (9), factory-grc (6), factory-azdo (4), factory-react (3), factory-integration (1) | all placeholder | |

A placeholder is the generated body: front matter, "Who", "Used at step N", and three identical bullets ("Work only inside the session's binding...", "Mark every open point [NEEDS CLARIFICATION]...", "A hand-off uses the evidence shape") (e.g. `plugins/factory-dotnet/skills/api-endpoint/SKILL.md`, `plugins/factory-review/skills/code-hunt/SKILL.md`). Skills are tested only structurally: `tests/test_generated.py::test_every_skill_has_valid_front_matter` and `test_marketplace_points_at_plugins_with_manifests`; no test exercises a skill's behaviour. The four cycle skills were exercised by the T4 played run (logs only, not a test).

### 1.3 Hooks (`hooks/factory-hooks.json`, `hooks/run.py`, `lib/factory/hooks.py`)

| Event | Enforces | Fail mode | Test |
|---|---|---|---|
| PreToolUse (matcher `*`, 20 s) | the profile decision (`policy.decide`), the claim re-read before every allowed write (`hooks.py:49-53`), revoked sessions, agent model, MCP list, protected/secret paths | declared `onFailure: block` (json:9, checked by `launcher.py:44-57`); in code any exception returns exit 2 (`hooks.py:154-163`) | `tests/test_hooks.py`: `test_denied_write_answers_deny`, `test_allowed_write_is_silent_and_logged`, `test_unreadable_binding_fails_closed`, `test_garbage_input_fails_closed_with_exit_2`, `test_repeat_claim_elsewhere_stops_the_session_at_its_next_write`, `test_settings_declare_fail_closed_and_timeouts`; `tests/test_policy.py` (27 tests) |
| UserPromptSubmit (15 s) | secret/personal-record scan of the prompt and its @-mentions (`secrets_scan.py:11-24`) | fail closed (same) | `test_prompt_with_token_blocked_without_echo`, `test_clean_prompt_passes`; `tests/test_secrets_and_claims.py::test_kinds_found`, `test_mentions` |
| SessionStart | tells the session its binding or that it is read-only (`hooks.py:70-85`) | never blocks | `test_session_start_states_the_binding`, `test_unbound_session_start_says_read_only` |
| PostToolUse (Edit/Write/MultiEdit/NotebookEdit/Bash) | writes the TOUCHED marker (`hooks.py:88-98`) | never blocks | indirect only, through the Stop tests |
| Stop (60 s) | a writer that touched files must have `.verify/evidence.json` on the current tree or say UNVERIFIED; asked once (`hooks.py:101-131`) | never blocks beyond one ask | `test_stop_asks_once_for_evidence_after_a_write`, `test_stop_accepts_matching_evidence_or_unverified`, `test_stop_without_writes_ends_freely` |
| SubagentStop | advisory check of the hand-off sections or artifact schema (`hooks.py:134-146`) | advisory | `test_subagent_handoff_missing_sections_is_flagged`, `test_subagent_artifact_checked_against_its_schema` |

The hooks are passed per session through `--settings` by `factory open` (`lib/factory/cycle.py:131-140`); the file is deliberately not named `hooks.json` (README.md:11). A Claude session started any other way (plain `claude` in a clone) has no hooks.

### 1.4 CLI commands (`lib/factory/__main__.py`)

| Command | Who | Test |
|---|---|---|
| claim, release, reassign | person (policy refuses them in an agent session) | `test_claim_then_a_second_pc_is_refused` (test_cli_entry); `test_two_racing_claims_exactly_one_wins`, `test_release_only_by_holder`, `test_another_pcs_claim_refused_reassign_moves_it` |
| publish | person | `test_first_publish_creates_second_changes_nothing`, `test_changed_payload_stops_and_writes_nothing`, `test_moved_revision_stops`, `test_key_leaving_the_split_retires_idle_and_stops_on_claimed`, `test_invalid_split_refused`, `test_publish_dry_run_writes_nothing` |
| request | person (lead) | `tests/test_cycle.py` (4 tests: filed as received, spec only after spec-check, secret refused, Boards rewriting is not a change) |
| start | person | `test_a_task_waits_for_a_data_dependency_to_land_but_a_contract_dependency_does_not_wait` |
| open | person | `test_open_runs_the_bound_session_in_the_worktree_with_the_binding` |
| finish | person | `test_finish_is_refused_without_the_developers_report`, `test_finish_stops_on_a_failed_verify_before_any_push` |
| merge | person (lead) | `test_merge_votes_runs_the_completer_and_marks_the_prs_items_landed`, `test_a_merge_the_completer_refused_marks_nothing` |
| launch, watch, push | person | `tests/test_launcher.py` (9 tests) |
| stop | person | no direct test (only `watch` stopping a session is tested: `test_watch_stops_the_session_when_the_claim_moves`) |
| open-pr, complete | person | `tests/test_gatekeeper.py` covers the functions (23 tests); the CLI wiring is not tested |
| pr-prep | person | `test_missing_sections_and_long_text_refused_before_push` |
| deploy-gate | person | `test_deploy_gate_order_receipts_and_rollback` |
| gate-publish, gate-complete | protected pipeline only | `test_the_gates_refuse_to_run_outside_their_protected_pipeline` (test_cli_entry), `test_only_the_named_protected_pipeline_on_main` |
| verify, evidence | agent-allowed | `test_run_writes_evidence_bound_to_the_tree`, `test_counts_from_each_runner`, `test_a_narrowed_client_run_keeps_the_clients_always_on_tests`, `test_a_fresh_worktree_installs_the_clients_packages_before_its_tests`, `test_tests_section_regenerated_from_evidence` |
| test-select | agent-allowed | `test_api_change_selects_its_tests_dependents_and_guards`, `test_client_feature_change_selects_only_that_feature`, `test_shared_client_change_selects_all_client_tests`, `test_impact_rule_and_uncertain_files`, `test_unmapped_code_file_is_full_and_docs_are_free` |
| scope-check | agent-allowed | `test_scope` |
| spec-check | agent-allowed | `test_spec_check_exit_codes`, `test_good_spec_passes`, `test_bad_spec_lists_every_problem` |
| migration-gate | agent-allowed | `test_migration_gate`, `test_guard_manifest_fixtures` |

Other pieces with tests: command splitter (`lib/factory/splitter.py`, 295 lines; 11 tests in `test_splitter.py`), claims (`claims.py:12-75`), evidence schemas (`evidence.py:10`, `test_schema`, `test_missing_sections`), generated files (`test_generated.py`: rules files and guards, LF line endings).

## 2. Adoption check against "Bayan practices for the factory.md"

Legend: A adopted, P partly, N not adopted.

| # | Recommendation (review line) | Verdict | Evidence or what is missing |
|---|---|---|---|
| 1 | Managed CLAUDE.md, 43 lines, 30 rules (3.1, l.33-81) | P | Text adopted word for word: `managed/CLAUDE.md:1-43`. Delivery is not: no code or doc installs it as Claude's managed file or Codex's global AGENTS.md (grep of `lib/` and `docs/dev-cycle.md`: no hit); README.md:29-30 says managed settings are not used on this PC. A developer's session does not load it unless the team deploys it by hand. |
| 2 | Project CLAUDE.md template, ids and holders (3.2, l.83-131) | A | `project-template/AGENTS.md` (43 lines, 26 ids DES/CON/DAT/RUN/SCR), `project-template/CLAUDE.md:1` = `@AGENTS.md`. Placeholders `<...>` remain to fill per project. `docs/rules/holders.md` and `paths.md` are not in the template (only in the pilot orders repo, T2.md:13). |
| 3 | Seven path rules with `paths:` (3.3) | A | `project-template/.claude/rules/*.md` (7 files, each with a `paths:` front matter). Not exercised by a session in any test. |
| 4 | Rule held by a guard test, catalogue of 23, failing fixture each (3.2, 6) | P | Catalogue `guards/CATALOGUE.md:8-29` (23 rows), manifest with `applies_when` (`guards/manifest.json`, 24), `test_guard_manifest_fixtures`. The guard test code itself is not in the kit; the 21 .NET guard classes live in the pilot orders repo (T2.md:11) outside `factory/`. The review's "19 templates" are therefore not reusable from the kit. |
| 5 | Ladder: rule at the highest rung (2) | P | Hooks, CLI, skills, path rules exist; sixteen rules stay text only (see rows 14, 26, 27 below). |
| 6 | `session_guard` as PreToolUse, command splitter taken whole (5, first of ten) | A | `splitter.py`, `policy.py`, `hooks.py:40-59`; 11 + 27 + 18 tests. Wrappers, `$()`, heredocs, redirects, `bash -c`, `eval` handled (`test_splitter.py`). |
| 7 | Rules in one data file per agent class | P | One dict `PROFILES` in code (`policy.py:52-71`), not a data file; tested per profile. |
| 8 | An Agent call names a model, else refused (7, v3.4) | P | `policy.py:316` falls back to the agent's front-matter model, then to "inherit"; only a `stage_models` list in the binding can refuse (:319-321); no test for "names no model refused" (`test_agents_checked_by_effective_model` covers the effective model). |
| 9 | "No worker writes code", enforced by the hook | A | Only the `coder` profile has class W (`policy.py:53`); every other profile writes only its folder or nothing; `test_pr_reviewer_reads_only`, `test_spec_writer_subagent_held_to_its_folder`. |
| 10 | `prompt_guard` + tests, word list as an org policy file (3, 5) | P | `secrets_scan.py:11-24` scans for secrets and personal records (private key, Azure token, IBAN, card, national id); no word list or policy file for banned words (grep "blocked-words": 0). Tests: `test_kinds_found`, `test_prompt_with_token_blocked_without_echo`. |
| 11 | Local marketplace with `autoUpdate: false` (5) | N | `.claude-plugin/marketplace.json` has no `autoUpdate` key (grep: 0 hits). dev-cycle.md:90 tells the lead to update by hand. |
| 12 | claim (`task_branch.sh` + claim command) (first ten, 2) | A | `claims.py:25-38` (Boards revision check = the lock, generation counter), `cycle.start` (`cycle.py:120-128`), worktree and branch by `launcher.launch`; race test with exactly one winner. |
| 13 | publish: `task_pr.sh`, `commit_cr.sh`, `merge_main_in.sh` (3) | P | PR opening is `finish` -> `launcher.push` -> `gatekeeper.open_pr` (`cycle.py:143-153`) with pr-prep (`prprep.py`, 4000-char limit). No merge-in-main step; the base is fixed at start (`--base origin/main`). A build that expires when the target moves is an Azure policy (T3.md:12), not factory code. |
| 14 | `token_probe`, `git_pointer` (5) | N | No equivalent (grep: 0 hits). The Boards client is pinned to one project (TRIAL-PLAN.md:145) but nothing checks a token before work starts. |
| 15 | verify with the fail-first proof (`baseline_proof.sh`) (6) | P | `verify.py:1-95` runs the selected tests and binds `evidence.json` to the tree hash; no step runs the tests on the pre-change revision. Only `spec_check.py:55-56` requires a defect spec to name a fail-first test. |
| 16 | `test_select` (7) | A | `selection.py` (107 lines) + 5 tests, with impact rules and "uncertain -> full". |
| 17 | `boundary_check` (8) | N | None. It is not needed while no free model is used, but Codex is a named outside reviewer and nothing checks what is sent to it. |
| 18 | verify schema and validator (9) | A | `evidence.py:10` (schemas by `artifact_type` + `schema_version`), `schema_errors`, SubagentStop hook, `test_schema`. |
| 19 | `hld`/`lld` and `spec_check` with a schema (10) | P | `spec_check.py` + fixtures `spec_good.md`/`spec_bad.md` + 3 tests: adopted. `hld`, `lld` not built (`NOT-BUILT.md:17-18`). |
| 20 | Skill spec-from-scout (scout, spec-check) (4) | P | `spec-check` skill thin real; `scout` is a placeholder (`factory-spec/skills/scout/SKILL.md`); the `spec-writer` agent describes the scout but has no Bash for spec-check (see 1.1). |
| 21 | spec-argue: one Codex critic, four-finding cap, NOT EXPANDED list (4) | N | `argue-plan`/`argue-diff` are placeholders; no code launches Codex; critic profile has no Bash. Cycle in dev-cycle.md:167 states "Codex reviews" are not part of it. |
| 22 | run-and-resume: one state line per stage, restart not from cache (4) | N | `resume` not built (`NOT-BUILT.md:8`); no stage journal in `lib/`. |
| 23 | code-hunt with refuter (4, 7) | N | `code-hunt`, `refute-findings` placeholders; `evidence.py:10` declares a `hunt-journal` schema, but no code requires or reads a hunt (grep "hunt" in `lib/`: that one line). managed/CLAUDE.md:36 states the rule as text. |
| 24 | verify-report: blocking/minor/note and the JSON verdict (4) | P | `verify-report` skill thin real (`factory-review/skills/verify-report/SKILL.md:20`), SubagentStop checks sections. No JSON verdict schema for the verifier found. |
| 25 | gate-checks (where-else, undefined CSS classes, machine values, vulnerability scan), `vuln_check.sh` (4, 5) | N | `gate-checks` not built (`NOT-BUILT.md:40`); `dependency-check` is a placeholder; no scan script. |
| 26 | worker-brief, model-effort-roster, pipeline-troubleshooting (4) | N / P | Not built (`NOT-BUILT.md:7,9,10`). Only a refusal table in `docs/dev-cycle.md:152-163`. |
| 27 | retention-cleanup of old worktrees (4) | N | `NOT-BUILT.md:12`. |
| 28 | register-commands -> claim/release/publish (4) | P | The commands exist and are tested; the skill that explains them is not built (`NOT-BUILT.md:43`); `dev-task` and `lead-split` cover the main ones. |
| 29 | Skills to take: verification-before-completion, systematic-debugging, the three .NET skills, fp-check, webapp-testing, deep-research, skill-creator (5) | N (one echo) | `systematic-debugging` (:11), `dotnet-perf-scan`/`ef-query-review`/`dotnet-refactor` (:28-30), `fp-check` (:41), `webapp-testing` (:31), `deep-research` (:47) all NOT-BUILT; skill-creator absent. The Stop hook (`hooks.py:101-131`) gives a partial form of verification-before-completion. |
| 30 | `bayan-schema-change` -> factory-dotnet schema change; `bayan-react-rtl` -> factory-react screen; `ipush` -> `factory publish` (5) | P | `safe-migration` + `migration-gate` real and tested; `react-slice` placeholder; `ipush` equivalent is `finish`/`push`. |
| 31 | `SKILLS-PROVENANCE.md` (5) | N | Absent (grep: 0). |
| 32 | `bayan-cmd` Haiku command runner (Bash+Read) (5) | N | No such agent; the only Haiku agent is `work-item-splitter` (a drafter). |
| 33 | Rules copy for sub-agents kept in step with CLAUDE.md by a test (5) | N | No per-agent rules copy found; `test_generated.py::test_rules_files_and_guards` checks only the rules files and guards. |
| 34 | Register CLI in Python instead of .NET `Bayan.Boards` (5) | A | `boards.py` (166 lines), `azdo.py`, `claims.py`, `publish.py`; standard-library Python; `bin/factory(.cmd)`. |
| 35 | Eight working rules: (1) register is the lock and state | A | `claims.py:1-4,34`; `cycle.unlanded` (`cycle.py:105-117`) refuses a task whose dependency has not landed. |
| 36 | (2) the author never reviews itself, another family argues the spec | P | Text only (`managed/CLAUDE.md:27`); `gatekeeper.py:147` requires the PR author to be the item's Assigned To. One identity in the sandbox so self-approval is not checked by Azure (T3.md:56-59, UNVERIFIED). No cross-family routing in code. |
| 37 | (3) a finding is a lead until reproduced | P | Text (`managed/CLAUDE.md:6`); no mechanism. |
| 38 | (4) UNVERIFIED never dropped | A | `managed/CLAUDE.md:4`; Stop hook accepts "UNVERIFIED" (`hooks.py:108`); reports carry the section (`evidence.py`). |
| 39 | (5) requirements numbered and measurable | A | `spec_check.py` (AC-n, scenarios tagged `@AC-n`, paths, non-goals); `lead-intake` skill. |
| 40 | (6) no enhancement without the lead's approval | P | Text only (`managed/CLAUDE.md:13`); no Boards state or CLI check. |
| 41 | (7) CHECK on the exact tree, the PR is the one gate | A | `verify.py:95` tree hash; `launcher.push` refuses stale evidence (`test_push_freezes_the_record_and_refuses_stale_evidence`); `gatekeeper.py` publisher/completer (23 tests); T3.md:20 read-back 63 PASS. |
| 42 | (8) every finding gets an item | N | No rule line of its own, no skill, no command; only a clause inside `managed/CLAUDE.md:36` ("one outside the scope gets a work item at once"). |
| 43 | Two fix rounds cap, counted in the journal across resumes | N | Only text (`managed/CLAUDE.md:37`). No counter anywhere in `lib/` (grep "fix round|repair": text hit only). |
| 44 | Five-PC table: Boards is the shared state, no session messaging | A | Everything shared goes through Boards fields and Azure (`boards.py`, `claims.py`). |
| 45 | `main-sync.hold` -> a check against `origin/sprint/NN` at start and before the PR | N | No sprint logic in `lib/` (grep "sprint": 0 in code); `start --base` defaults `origin/main` (`__main__.py:39`). |
| 46 | "Mohammad approves" -> the lead approves through a Boards state the CLI reads | P | `merge` casts a vote (`cycle.py:169`) and runs the completer; no Boards "approved" state; the factory does not check that the caller is the lead (relies on Azure permissions; one identity in the trial). |
| 47 | Standing words in memory files not allowed | N | Not enforced (no hook or check on `~/.claude` memory). |
| 48 | A Codex login per PC; a quota refusal falls back one step and is reported | N | No Codex code, no fallback or quota handling (grep "quota|fallback": 0 in `lib/`). |
| 49 | v3.4-3.10: protected publisher/completer, publication record, deploy-gate manifest and rollback | A | `gatekeeper.py`, `pipelines/{publisher,completer}.yml`, `pipelines/templates/protected.yml`, `gates.py:95-130`; T3.md:14-20,25-33 (finding F-T3-1: residual risk remains). |
| 50 | v3.4-3.10: rules-as-tests skill, hunt after coder, design PR attestation, full suite on the integration PR, release flow | N / P | `rules-as-tests` not built (`NOT-BUILT.md:19`); design profile exists (`launcher.py:37`) but the analysts' path was set aside (T4.md:3-6); T5-T9 (release, hotfix, retro) did not run (TRIAL-PLAN.md:79-83 vs T4.md). |
| 51 | Learn MCP only in the research profile | A | Profile `research` (`policy.py:68`), `test_research_tools_only_in_research_profile`. |

Summary: of 51 rows, 15 adopted, 17 partly, 19 not adopted (rows 26 and 50 are mixed and counted by their first verdict). What was taken is the mechanical core (guard, splitter, claim, publish, select, spec-check, schemas, protected gates). What was not taken is nearly all of the review's "second model" and "skills" material.

## 3. Readiness for a lead and about five developers starting a sprint tomorrow

### 3.1 What works end to end today

T4.md:22-35 shows a hand-written request -> spec (spec-check PASS) -> split into DB, API and UI tasks (publish, republish reused all three) -> dependency gate refusing early starts -> three PRs merged (261, 262, 263) through publisher and completer, main CI green after each, about 5 minutes per task (T4.md:35). Backing it: 143 unit tests; Azure read-back 63 PASS (T3.md:20); the lead and the three developers were played by Claude with one identity (T4.md:6).

### 3.2 Missing or untested, by the points asked

| Area | State | Evidence |
|---|---|---|
| A live Claude CLI under the hooks | never run. `tools/live_smoke.py` exists and has never run (CLI was signed out, T1.md:29-32); dev-cycle.md:169-170 admits it. The fail-closed claim depends on `"onFailure": "block"` (json:9; `launcher.py:51`) which I could not confirm as a Claude Code hook feature; the dependable path is exit code 2 from `hooks.main` (`hooks.py:154-163`). A crash before `main` (python missing, import error in `run.py:7`) exits non-2, which stands outside the tests. | UNVERIFIED either way until a live run. |
| Bug flow (tester -> fix) | not built. `factory request` files a "User Story" by default (`__main__.py:35`; `--type Bug` possible); `lead-intake` is written for stories; `spec-check --kind defect` exists but `lead-intake` never uses it; `defect-report` (QA) is a placeholder; no step proves the failing test on the pre-fix tree (see row 15); `launcher.py:103` only picks a `bugfix` branch for a Bug item. No test for Bug. | |
| Feature larger than one request | partly: `lead-split` cuts DB/API/UI with `none/data/code/contract/order` dependencies, `start` waits on landed siblings (`cycle.py:97-117`). One request = one parent; no multi-feature/Epic level, no re-plan when a task fails, no design/architect step in the cycle (analysts and architects set aside, T4.md:3-6; dev-cycle.md:167). | |
| Sprint planning, stand-up | none. `sprint-digest`, `estimate-draft`, `dora-metrics`, `retro-metrics` are placeholders; no command lists who holds what, stale claims (`NOT-BUILT.md:44`), or sets the iteration beyond `request --iteration`. | |
| Lead's review with a second model | only prose: `lead-merge` SKILL:19 "Optional second opinion: Codex"; critic has no Bash and nothing launches Codex; `pr-reviewer` is a read-only Sonnet with no command to run it on a PR. No hunt, no risk-tag routing, no quota fallback. | |
| Conflicts between two developers | prevention by the lead's split ("paths that do not overlap") only; `publish.py` has no overlap check (grep: none); no merge-in-base before `finish`; `merge-order`, `conflict-brief` are placeholders; the guard refuses writes outside the task's paths, which prevents a silent collision but sends the developer back to the lead. | |
| Task failing verify repeatedly | `finish` refuses on a failed verify before any push (`cycle.py:148-150`; test). No counter, cap or escalation; the 2-round cap is text (`managed/CLAUDE.md:37`). | |
| Hand-over between developers | `reassign` moves the claim and stops the old session at its next write (`claims.py:54-56`; `test_another_pcs_claim_refused_reassign_moves_it`). The worktree and commits live on the first developer's PC and are pushed only at `finish`, so unfinished work cannot move; no hand-over note skill. | |
| Cost control | none in the kit: no usage report, budget, effort flag or model routing beyond each agent's front-matter model; cost rules are text (`managed/CLAUDE.md:43`). The three Codex runs of the plan were never used (TRIAL-PLAN.md:85-94 vs T4). | |
| Identity | the claim holder is the self-chosen `--pc` string (`__main__.py:31`), not the Azure user; "one active item per developer" (`managed/CLAUDE.md:11`) is not checked in `claims.claim` (`claims.py:25-38`); `reassign`, `merge`, `publish`, `request` are not restricted to the lead by the factory. With six real identities these separations are untested (open point O3, T3.md:56-59). | |
| Setup of a real Azure project | the process fields (claim PC and generation, landed), 32 status policies, the pool's required-template check, pipeline authorisations and environments were applied by `pilot\t3\configure.py` and `check_config.py` (T3.md:3-20), which are not in `factory/`. A team cannot reproduce the sandbox from the kit alone. `pipelines/` holds only the four YAML files. |
| Platform | Windows + Git Bash, Python on PATH, .NET 10, Node 24 (dev-cycle.md:16-24); the verify config (`factory.json`) and the guard tests are per project and come from the orders sample. |
| Skill depth | 58 of 77 skills are placeholders and 41 more are not built; a developer using `coder`, `dotnet`, `react` skills gets the generic three bullets. |
| Hook coverage | hooks bind only sessions started by `factory open`; lead sessions (intake, split, merge) run as ordinary Claude with the plugin installed and no guard (dev-cycle.md:82-91). |
| Isolation | hooks only (O1, README.md:30-31); a coder may run `python`/`node`/`dotnet` (`policy.py:33,53`), and so can run arbitrary code that the splitter cannot judge; T3.md:25-33 records the residual risk that PR test code runs inside the job holding the gate token. |

## 4. Test count measured

`cd pilot/factory/tests && python -m unittest discover -s .` -> "Ran 143 tests in 21.165s ... OK". By file: test_cli_entry 5, test_cli_tools 23, test_cycle 11, test_gatekeeper 23, test_generated 5, test_hooks 18, test_launcher 9, test_policy 27, test_secrets_and_claims 11, test_splitter 11 (sum 143).

## 5. The ten most important gaps for a team starting tomorrow (priority order)

1. No live Claude CLI session has ever run under the hooks (`tools/live_smoke.py` unrun, T1.md:29-32, dev-cycle.md:169-170), and fail-closed leans on an `onFailure: block` field that I could not confirm; run the smoke test before anything else.
2. Hooks bind only sessions started by `factory open`; the managed `CLAUDE.md` is never installed (no deployer) so rules reach a developer only through the project `AGENTS.md`.
3. No bug flow: no defect intake, `defect-report` placeholder, no failing-first proof on the pre-fix tree, no Bug test.
4. Second-model review does not exist in code: Codex/critic cannot run under its own profile (no Bash), no hunt, no refuter, no risk routing, no quota fallback; only an optional sentence in `lead-merge`.
5. No cap or escalation on repeated verify failures; the two-round rule is text only.
6. Identity is a typed PC name: one-active-item not enforced, lead-only commands (`reassign`, `merge`, `publish`) not restricted by the factory, and every separation was tested with one identity.
7. The Azure project setup (process fields, 32 policies, template check, pipelines) lives in `pilot\t3\` scripts, not in the kit, so a real team cannot stand it up from `factory/`.
8. 58 of 77 skills are generic placeholders and 41 are unbuilt (including hld/lld, hunt, rules-as-tests, systematic-debugging, worker-brief); agents promise abilities their profiles deny (`spec-writer` spec-check, `coder` docker, `critic` codex).
9. No overlap check between tasks, no merge-in-base before `finish`, no hand-over of unpushed work: the cost of two developers touching close code falls on the lead by hand.
10. No sprint planning, stand-up, stale-claim report or cost control (budgets, usage, effort); T5-T9 (sprint, release, hotfix, retro) never ran.

# Bayan's other skills, agents, hooks and tools — take or leave (review of 2026-12-09)

Read: frontmatter and headers of every skill except icode, the three sub-agents, settings.json hooks, every script header under tools/pipeline/, tools/prompt-guard (mechanism and tests, not the word list), tools/Bayan.Boards commands, .mcp.json, the guard tests. Nothing was run; bayan-lsp seen by name only.

## Skills (SKILLS-PROVENANCE.md: 24 loaded; Bayan wrote icode, ipush, ipush-to-main-branches, bayan-schema-change, bayan-react-rtl, hld, lld; the rest are third-party copies)
| Skill | Verdict | Lands in | Change / reason |
|---|---|---|---|
| verification-before-completion | ADAPT | factory-core verify | drop Bayan's amendment block; keep the iron law; add the evidence-report template |
| systematic-debugging | TAKE | factory-core | generic |
| csharp-refactoring, optimizing-ef-core-queries, analyzing-dotnet-performance | TAKE | factory-dotnet (perf also in factory-review) | generic |
| fp-check | TAKE | factory-review (security-reviewer) | generic |
| webapp-testing | TAKE | factory-qa | generic |
| ui-ux-pro-max | ADAPT | factory-react | large: load on demand; check its licence |
| skill-creator | TAKE | the plugin maintainer's tools | generic |
| deep-research | TAKE | factory-research | generic |
| docx, pdf, pptx, xlsx | ADAPT | an optional pack | keep the core small: every loaded description costs tokens at each start |
| hld, lld | ADAPT | factory-architecture (lld also factory-spec) | remove Bayan's folder and rules; parameterise the output path; keep "every name checked against the code" |
| bayan-schema-change | ADAPT | factory-dotnet schema-change | engine, migration command and "generated files never hand-edited" from config |
| bayan-react-rtl | ADAPT | factory-react screen | keep one hook per resource, one endpoint file, no raw fetch in pages; RTL an option |
| ipush | ADAPT | factory CLI publish | portable; does nothing but push and verify the remote tip |
| ipush-to-main-branches | LEAVE | — | Bayan's four-branch release; take commit_cr.sh and merge_main_in.sh instead |
| explainer-graphic | LEAVE | — | Bayan's answer style |
| built-in-browser, chrome-browser | LEAVE | — | supplied by the harness |
| SKILLS-PROVENANCE.md | TAKE | factory-core | source, licence and token cost per skill |

## Sub-agents
| Agent | Verdict | Lands in | Change |
|---|---|---|---|
| bayan-lane-worker (728-line hand copy of the rules, omitClaudeMd) | ADAPT | coder, critic | keep the shape "a rules copy checked by a test"; generate the copy from the project's CLAUDE.md at pack build |
| bayan-cmd (Haiku, Bash and Read only) | TAKE | a factory-core runner helper | rename; keep the tool restriction and the credential rule |
| bayan-lane-job | LEAVE | — | lane-runner specific |

## Settings, hooks, MCP
| Item | Verdict | Change |
|---|---|---|
| PreToolUse → session_guard.py (onFailure: block) | ADAPT | ${CLAUDE_PLUGIN_ROOT}; portable python call |
| UserPromptSubmit → prompt_guard.py (onFailure: block) | ADAPT | the word list becomes an organisation policy file |
| deny list (publish/suggest tools) | ADAPT | policy-driven |
| local marketplace pattern (autoUpdate false) | TAKE | the factory marketplace bootstrap |
| settings.local.json | LEAVE | per developer |
| .mcp.json microsoft-learn | TAKE | optional, off by default |

## tools/pipeline
Most of it is the single-PC lane pipeline; the factory has a worktree per item and a claim, so most is LEAVE.
| Script | Verdict | Lands in | Change / reason |
|---|---|---|---|
| session_guard.py + session_guard.json | ADAPT | PreToolUse | see below |
| git_pointer.py | TAKE | hook library | finds the primary checkout from .git without git |
| token_probe.py | ADAPT | claim precheck | per-developer token; four answers; a probe failure never blocks |
| task_branch.sh | ADAPT | factory claim + launcher | cross-platform; the item must be yours, open and in a sprint; no-force push; remote tip verified |
| task_pr.sh | ADAPT | factory publish | no PR without a PASS evidence file keyed by tree id |
| commit_cr.sh | TAKE | factory publish | commit exactly the listed paths, never -A, restore the index on failure |
| merge_main_in.sh | TAKE | factory publish | refuse if the remote is ahead, then merge the base |
| common.sh | ADAPT | CLI internals | the lock, push-new-ref and tree-id snapshot ideas |
| test_select.py | TAKE | verify step (dotnet, react) | remove Bayan folder names; the project-graph logic is generic |
| spec_check.py | ADAPT | factory-spec | the required sections become a schema |
| boundary_check.py, bayan_names.py | TAKE / ADAPT | before any outside model | drop the owner-name rule; the symbol list from config |
| vuln_check.sh | ADAPT | factory-release, GRC | sends the package list only; a policy flag instead of Local-only |
| lane_vitest.sh | ADAPT | factory-react verify | |
| baseline_proof.sh | TAKE | factory-core verify | the fail-first proof against a baseline worktree |
| suite_times.py | ADAPT | factory-dotnet, optional | |
| verify-sol.sh, verify_answer.py, verify-verdict.schema.json | ADAPT | critic / verify | keep the schema and the answer validator |
| argue*.sh, hunt-sol.sh | ADAPT (Codex part) | critic | Codex read-only; free-model variants LEAVE |
| seats.sh, direct_call.py, free_*.sh | LEAVE | — | free-model plumbing |
| lane-run.js, lane_state.py | ADAPT (idea) | launcher | staged order, one state line per stage |
| make_lane_flow, make_gate, cut_lane, port_*, merge3, merge_to_my_local_branch, main_resolved, verify_port, fix_usings, retention, run_wait, branch_cut, next_branch, main_sync | LEAVE | — | lanes, gates and the local hold; gate_check.sh's order is worth copying as the verify checklist |
| checks/ (59 files) | ADAPT | the factory CLI's own tests | keep the idea: scripts tested against stubs, no network |

## Other tools and guard tests
| Item | Verdict | Lands in |
|---|---|---|
| prompt_guard.py + test_prompt_guard.py | ADAPT / TAKE | UserPromptSubmit and its tests |
| Bayan.Boards (activate, add, branch, claim, close, column, flush, gate, lane, note, open, setup, show, split-stories, stories, task, update) | ADAPT | factory CLI: task/claim/activate/close/note/show/stories map to claim, release, publish and the splitter; lane, gate, flush, column are Bayan-only; a Python or Node CLI is lighter than a .NET tool on every PC |
| UnboundedWaitGuardTests | TAKE | factory-dotnet |
| SystemClockGuardTests, IdBatchesGuardTests, AuditSameCommitGuardTests, AllowedOriginsGuardTests, TopologyGuardTests | ADAPT | factory-dotnet templates |
| GregorianDates, ReleaseGuard, PortGuard, SignInGuardSettings guards | LEAVE | business-specific (BackgroundJobsReference kept as the module-dependency example) |
| client guards clientTree, domainBoundaries, resourceHooks (+ pagedKeys, foundation, dates, testRunner) | ADAPT | factory-react, paths parameterised |

## First ten to port
1. session_guard → PreToolUse. 2. task_branch.sh + Bayan.Boards task → factory claim. 3. task_pr.sh + commit_cr.sh + merge_main_in.sh → factory publish. 4. prompt_guard + its test → UserPromptSubmit. 5. token_probe + git_pointer. 6. verification-before-completion + baseline_proof.sh → verify with the fail-first proof. 7. test_select.py. 8. boundary_check.py. 9. verify-verdict schema + verify_answer.py. 10. hld / lld / spec_check.py with a schema.

## session_guard.json rules that are generic
- An Agent call must name a model.
- With a refused token, only listed read-only commands run.
- Everyone: no force-push, no --no-verify, no git add -A/--all/., no reset --hard, no git clean, never stop a process by name.
- Ask before cache-clearing restores (a policy list).
- Workers: no add, commit, stash, checkout, reset, rebase or merge; no writes outside the claimed worktree.
- No new top-level entry in the repository (a per-project allow-list).
- Secret files never read or printed (a policy regex).
- A developer pushes only their own task branch, explicit forms only, no cd/-C trick.
- Egress deny for publish tools (a policy).
- The command splitter (&&, ||, ;, |, heredocs, cd/env/timeout prefixes, bash -c) — take whole; it is the hardest part to rewrite.
Leave: the routing rules that send builds, tests and pushes to Haiku/Sonnet (single-main-session model), the kit fallbacks, the lane coder's name regex.

New hooks Bayan lacks: PostToolUse "no file outside the worktree" plus the evidence log; Stop and SubagentStop refusing "done" without an evidence-report file.

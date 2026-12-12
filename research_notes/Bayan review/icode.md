# Bayan's icode skill — take, leave, split (review of 2026-12-09)

Source: .claude/skills/icode/SKILL.md (788 lines) and its companions (PROMPT_SCOUT.md, PROMPT_ARGUE.md, PROMPT_HUNT.md, PROMPT_VERIFY.md, SPEC_TEMPLATE.md).

## Map
| Lines | Section | Holds |
|---|---|---|
| 1-27 | Frontmatter, intro, stage table | "rules in CLAUDE.md, commands here"; pointers |
| 31-37 | Who runs which tool — the cost | measured reading cost (100 KB ≈ 30K tokens) |
| 39-66 | Effort — verified first | how to check a model's effort vocabulary; per-model flags |
| 68-112 | Set these first | absolute-path guards, spec_check.py, the scout call (96-112) |
| 114-141 | The register | Boards CLI commands; task_branch/task_pr (133-141) |
| 143-254 | A lane | argue (149-155), postponed free models (157-178), correction (180-182), start and workflow.js (184-208), resume (210-227), relayed-message recovery (229-254) |
| 256-295 | Stage 2 — Argue | Codex + free-model argue, size limit, measured payoffs |
| 297-302 | Stage 3 — Code | pointers |
| 304-375 | Stage 4 — Hunt | boundary check (318-330), redaction, hunt-sol.sh (346-358), free hunters |
| 377-394 | Stage 5 — Workers | call shape; command-runner choice |
| 396-476 | Stage 6 — Gate | build/test/scope (408-418), where-else (420-427), undefined CSS class (429-442), nothing machine-specific (444-458), tier placement (460-465), vulnerability check (467-476) |
| 478-491 | Retention | retention.py |
| 493-568 | Lessons of failed runs | 19 lessons |
| 573-597 | If a stage will not run | 23-row symptom/cause/fix table |
| 599-669 | Explainer graphics | method |
| 671-683 | Codex — how it is called | path, exec flags, sandbox modes |
| 685-699 | Model roster | |
| 703-788 | Parts 2-5 | pointers and the 2026-09 merge history |

## Split into factory skills
| Skill | Pack | Fed by | Description | ~Lines |
|---|---|---|---|---|
| spec-from-scout | factory-spec | 68-112, SPEC_TEMPLATE, PROMPT_SCOUT | run the scout, write a template-conformant spec, run the spec checker | 120 + 2 templates |
| spec-argue | factory-spec / critic | 143-182, 256-295, PROMPT_ARGUE | argue a spec with Codex read-only, rule on each finding | 80 |
| run-and-resume | factory-core (mostly the CLI) | 184-254 | start, resume, recover a run: state lines, a restart that never reuses the cache | 70 |
| code-hunt | factory-review / critic | 304-375 (logic), PROMPT_HUNT | hunt defects in the real files; real input first | 70 |
| verify-report | factory-review / qa-verifier | PROMPT_VERIFY, 396-418, lessons 8-9 | verify a coder's report against the disk: blocking/minor/note, JSON verdict | 40 |
| gate-checks | factory-review | 420-476 | where-else, undefined classes, machine-specific values, tier placement, vulnerability scan | 60 |
| worker-brief | factory-core | 377-394, failure-table rows 1,5,9,16,20-26 | write a stand-alone brief and verify the report | 40 |
| model-effort-roster | factory-core | 39-66, 685-699, lessons 3-5 | verify a model's effort flag and liveness before relying on it | 40 |
| pipeline-troubleshooting | factory-core | 573-597, lessons 6, 13-19 | symptom → fix | 40 |
| explainer-graphic | factory-research | 599-669 | analogy-based explainer method | 70 |
| register-commands | factory-azdo | 114-141 | rewritten for the factory CLI (claim/release) | 30 |
| retention-cleanup | factory-core | 478-491 | delete merged worktrees older than a set age | 15 |

## Take / adapt / leave
- LEAVE: 1-27 (Bayan meta), 157-178 except the Sonnet last resort, 268-284 except the Codex exec line, 297-302, 342-375 except hunt-sol.sh as the model for a Codex hunt, 570-571, 685-699 except the roster's structure, 703-788 (history and pointers; lift one line: a rule nobody follows devalues the rules beside it).
- TAKE: 96-112 (the scout), 210-227 (resume from state, never from cache), 420-427, 444-458 (regex without Bayan's hit list), 478-491, 599-669; lessons 1, 2, 8, 9, 10, 12, 14, 15, 17, 18; troubleshooting rows 573-578, 580, 583-584, 591-592, 596-597; the skill-authoring warning at 320-324.
- ADAPT: 31-37, 39-66, 68-94 (keep the absolute-path guard 87-89), 114-141 (factory CLI), 143-155, 180-182 (the lead's approval), 184-208 (state file, approved flag, small mode), 229-254 (a relayed message makes a job answer instead of running), 256-267 and 286-295 (single Codex critic, measured payoff, time cap), 304-340 (boundary check only if an outside model is used), 377-418, 429-442, 460-476, 579, 671-683.

## Templates
| File | Verdict | Change |
|---|---|---|
| SPEC_TEMPLATE.md (124 lines) | TAKE — the central factory template | keep STORY, CLARIFICATIONS, GOAL, FILES, CONTEXT, REQUIREMENTS, COVERAGE, DONE WHEN with proof, gate checks, RULES with AMENDMENTS; add the work-item id and its acceptance; ship spec_check.py as its lint |
| PROMPT_SCOUT.md | ADAPT | the factory CLI instead of Bayan.Boards; keep the seven subheadings, baseline, touch list, "files read: k" |
| PROMPT_ARGUE.md | TAKE | four-finding cap, NOT EXPANDED list, SOUND line |
| PROMPT_HUNT.md | TAKE | CLEAN line and UNVERIFIED handling |
| PROMPT_VERIFY.md | ADAPT | qa-verifier's brief; the JSON schema and severity rubric kept |

## Five things the factory lacks
1. The spec as a machine-checked contract (SPEC_TEMPLATE; 91-94; PROMPT_ARGUE 17-24): measurable requirements, an edge-case table, an Arrange/Act/Assert coverage table, with a spec linter.
2. The scout before the spec (96-112; PROMPT_SCOUT): code excerpts proved against the files, a touch list, a baseline table — the search happens once.
3. The verifier's blocking/minor/note rubric (PROMPT_VERIFY 22-33): a stale log is a note, never a fix round.
4. Resumable run state (184-254): a state line per stage, restart never from cache, approved and small flags, recovery when a job answered a relayed message.
5. Lessons about verification failures (518-529, 549-557, 584, 597): long prompts in files; run every command before trusting it; workers write findings to files; the script's own exit line is the proof; a read-only sandbox swallowed findings; a refusal becomes UNVERIFIED, not a retry loop.

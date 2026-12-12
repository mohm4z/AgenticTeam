# Bayan's working rules — take or leave (review of 2026-12-09)

Source: Bayan's CLAUDE.md «How work is done here», docs/rules/how-work-is-done.md, read-before-the-pipeline.md, pipeline-and-workers.md (headings and the pipeline/workers parts). Layers: M managed CLAUDE.md, P project template, R path rules, S skill, H hook, C factory CLI or pipeline step, L leave.

## Rule table

| Rule (source) | Generic sentence | Layer | Why / for L, what the factory does instead |
|---|---|---|---|
| Conflict order | Safety, security and data integrity win, then the owner's recorded decision, then what tests and schema enforce, then the written rules, then cost. | M | Org-wide and short. |
| Risk-acceptance records | Any accepted risk is recorded with decision, date, reason, compensating control and review date. | P (rule), L (Bayan's records) | The factory ships a docs/decisions/ template with those five fields. |
| UNVERIFIED — check — why — stand-in | A check that did not run is reported only as UNVERIFIED with the check, the reason and the stand-in, never dropped. | M + H | A Stop hook rejects a final report with a skipped-check word and no UNVERIFIED line. |
| Worker classes A/B | Workers that may see source (A) and workers that see only redacted excerpts (B). | M (one line), C (boundary check) | Bayan's free-model path is postponed; the factory keeps A plus "Codex gets no credential files"; the boundary check becomes a CLI step if an outside model is ever used. |
| Report shape | Every agent report uses one shape; the PR description is that report. | P (template), C (validator) | PR template and a linter in the PR step. |
| Ask when unclear | A request that can be read two ways is asked about before the spec, one question at a time. | M | Marker and dated Q→A line in the spec template. |
| Conflict disclosure | With every request, say whether it conflicts with another page, scenario, contract or rule; "none found" only after looking. | M, S | spec-writer and critic skills. |
| Question format | Short, one thing each, recommended option first. | M (language by org config), L (Arabic wording) | |
| No enhancement without approval | An enhancement is registered and waits for the lead's approval; a defect is what a user or log shows today. | M, H | The CLI refuses a branch for an Enhancement not in the approved state. |
| Approval follows a plain explanation | What changes, what a user sees, why, cost, conflicts; a bare id list approves only defects. | P, S | The plan note on the work item. |
| Spec decision beyond the item | A behaviour the item does not say is an enhancement: stop and ask. | S (spec-writer) | |
| Plan review before the coder (Bugs skip) | The lead reviews the plan, posted as a note, before the coder starts. | C | The CLI refuses start-coder until an approved plan note exists. |
| Team roles | The lead owns approvals, the sprint branch and states; developers own their task branch. | P | A role table in the project template. |
| Change exactly what was asked | No unasked edits to personal tool settings. | M | |
| Register is Azure Boards alone | The work item is the only register. | M | |
| States and columns | New, Active, Closed; closing needs verification evidence and the final spec as a note. | C | State writes only through the CLI. |
| Kinds, severities, priorities | Bug, Enhancement, Task, Story; a finding is a Bug with severity and tag. | P | Arabic story fields are L. |
| Id is Azure's number | Branches, runs and PR titles use the work-item id. | C | |
| Sprint calendar | Work only in the current sprint, one assignee. | L | Dates are Bayan's; the factory reads the Iteration. |
| Every finding gets a row | A confirmed finding is registered at once; a rejected one gets none, with the reason. | M, S | Review skills end with `factory finding add`. |
| Small finding fixed where found | No user sees it, no contract/schema/auth/exposure impact: fixed in the same change, listed in SCOPE. | P | "Small" defined by a path list (R). |
| Never-a-row list | Chores, rules, wishes, delivery mechanics get no item. | P | |
| Lane item and its events | Every unit of work has its item at creation; the item holds the timeline and the claim. | C | Bayan's lane bookkeeping becomes `factory claim/event/flush`. |
| Story first | Read the item's story and criteria first, quote them with the date; correct the item if they disagree. | S (scout/BA), M | |
| Later-scope not built | Closed with the story named. | P | |
| Story state needs the lead | Only the lead changes a story's state. | C | Azure permissions. |
| Claude verifies every other model | Every worker report is checked against the disk; a finding is a lead until confirmed. | M, S | |
| Spec argued before code | A non-trivial spec is argued by another model family; each rejection recorded with its reason. | S, C | critic with Codex. |
| The coder never hunts its own work | The reviewer is never the writer. | M, C | |
| Fix rounds ≤ 2 | What still stands goes to the lead. | C | |
| Refute step | Each hunt finding is tested against the real code before it stands. | S | |
| Seats, bench, free models | Who argues and who hunts. | L | The ten agents replace it. |
| Parallel lanes, one gate, merge-in-gate | | L, replaced by the PR | Each item has its branch and worktree; its PR is its gate. |
| Lane status table | | C | A Boards query. |
| Small fixes skip argue and hunt | A label or wording change skips them; nothing skips CHECK. | P | |
| main-sync hold | A branch behind its base stops work until synced. | H, C | A pre-PR check against origin/sprint/NN, never a local file. |
| 22-step pipeline order | Register, story, ask, spec, argue, correct, approve, code, verify, hunt, fix, gate, PR. | C | The CLI state machine. |
| Spec shape | Numbered, measurable requirements; adjectives are defects. | P (template), S | |
| Gate review | Real input first, then the whole diff; findings confirmed by reproduction. | S (pr-reviewer) | |
| Gate checklist 1–11 | Build, tests, scope, quality, render, output rules, grep, vulnerability scan. | C (+R/L for stack items) | The CLI runs a project-declared check list. |
| CHECK definition | Tests pass on the exact tree; the record keys on the tree id. | C | The PR step refuses without a passing record for the tree id. |
| Worker table | Only the coder writes; everyone else reads. | M (one line), L (model names) | Models in each agent's frontmatter. |
| No worker writes code | | H | PreToolUse denies Edit/Write for the other nine agents. |
| Brief stands alone | Path, branch, command, what not to touch, what to report. | S | |
| Escalation on failure or silence | Up one model step, and say so. | C | |
| Commit/push only on the owner's word | A developer's word covers only their own task branch. | H | Branch-name and assignee hook. |
| Delivery | Task PR into the sprint branch, squash by the lead, no force-push, generated files regenerated. | H, C, L | Bayan's four-target scheme is L. |
| Cost | Effort matched to the task; batch jobs; filtered output. | M (3 lines) | |
| Coordinator session, local hold, per-sprint session | | L | Boards is the shared state. |
| Answer shape | Verdict first, one small table, what was not verified. | M | Arabic/digit rules are L. |
| Explainer graphic, Remote Control, Figma, Miro | | L | Bayan's style and personal tooling. |

## One PC, one approver, one coordinator → five PCs

| Bayan assumption | For 5 PCs |
|---|---|
| One coordinator session sees every lane | Boards is the shared state (assignee, column, notes, branch); each PC's session reads Boards and never messages another PC. |
| main-sync.hold is a local file | A CLI check against origin/sprint/NN at start and before the PR. |
| Lane numbers from a PC counter | The work-item id (already done). |
| Claim with revision check | Keep: it is the lock. |
| One gate worktree per 10 tasks | One PR per task; the PR is the gate; the author's CHECK record (tree id) plus the lead's review. |
| "Mohammad approves" | Role-based: the lead approves through a Boards state or tag the CLI reads. |
| Notes in a PC-local folder | Posted on the work item; local copies are scratch. |
| Standing words held in memory files | Not allowed; standing permission is a reviewed project hook or settings file. |
| A role env var | The role comes from the Azure identity. |
| One Codex account | A per-PC Codex login; a quota refusal falls back one step and the report says which model argued. |
| Up to 10 lanes on one PC | 2 or 3 per PC; parallelism comes from the team. |

## Eight strongest working rules
1. The register is the lock and the state.
2. The author never reviews itself; another model family argues the spec before code.
3. A model's finding is a lead until reproduced.
4. UNVERIFIED is the only word for a check that did not run, never dropped.
5. Numbered, measurable requirements; the coder decides nothing.
6. No enhancement without the lead's approval, after a plain explanation.
7. CHECK on the exact tree before the PR; the PR is the one gate.
8. Every finding gets an item; a small invisible one is fixed in place.
Runners-up: the two-round fix cap; no worker writes code.

Not verified by the reader: pipeline-and-workers.md read through its headings and the parts summarised in read-before-the-pipeline.md; RULES-RATIONALE.md not opened.

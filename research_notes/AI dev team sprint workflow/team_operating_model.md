# Human team operating model and sprint mechanics with per-person AI coding agents (2025–2026)

Scope note: the existing report "Multi agent AI dev team.md" covers role setups of agents (writer/readers, critics, guardrails, Azure Boards as lock). These notes cover the human side: roles, sprint ceremonies, work-item design, review capacity, bug flow, measured outcomes. Evidence quality is flagged per item. Overall finding: there is almost no primary, published research on sprint ceremonies for teams of ~6 humans each with their own agent; most of the sprint-level material is practitioner commentary and vendor content. The measured data is on review load, throughput, defects and productivity.

## 1. How work is divided between the lead's AI and each developer's AI (who specs, splits, reviews, merges)

### Takeaway
No primary source documents a "lead's agent vs developer's agent" split. What is documented: the human keeps design/strategy, intent and the merge decision; agents do implementation and first-pass review; the lead's role shifts toward verification capacity and system design. The division in the question is therefore an inference, not a reported practice.

### Cited Findings
- Anthropic internal survey (132 engineers, 53 interviews, 2025): people keep "high-level or strategic thinking" and design decisions needing organizational context or "taste" for themselves, delegate feature development and debugging; least productivity gain was in design and planning. Delegation boundaries are a "moving target". — [Anthropic, How AI is transforming work at Anthropic](https://www.anthropic.com/research/how-ai-is-transforming-work-at-anthropic)
- Same survey: more than half said they can "fully delegate" only 0–20% of their work; they work iteratively and validate output. — [Anthropic](https://www.anthropic.com/research/how-ai-is-transforming-work-at-anthropic)
- Same survey: Claude is now the first stop for questions that used to go to colleagues; some report fewer mentorship and collaboration opportunities ("More junior people don't come to me with questions as often"); about half reported unchanged team collaboration. "Paradox of supervision": supervising the agent needs the coding skills that may atrophy; some engineers deliberately code without AI sometimes. — [Anthropic](https://www.anthropic.com/research/how-ai-is-transforming-work-at-anthropic)
- Anthropic's own usage data: Claude Code autonomy rose from ~10 to ~20 actions per human input over six months; design/planning use rose 1% to 10% and new-feature implementation 14% to 37% (200,000 internal transcripts, Feb vs Aug 2025). Self-reported by Anthropic. — [Anthropic](https://www.anthropic.com/research/how-ai-is-transforming-work-at-anthropic)
- Anthropic says its Code Review (multi-agent) "won't approve PRs — that's still a human call". — [Claude, Code Review](https://claude.com/resources/articles/code-review)
- GitHub's guidance for reviewers: authors must edit and review an agent-generated PR themselves before requesting review ("not optional when agents are involved"); the reviewer lets agents scan first and traces the critical path personally. — [GitHub blog, agent PRs](https://github.blog/ai-and-ml/generative-ai/agent-pull-requests-are-everywhere-heres-how-to-review-them/)
- Osmani: "human in the loop becomes human on the loop" — sampling, spot-checking, auditing; a human owns the merge; the closing recommendation for a large codebase is "a tiered, evidence-required, deliberately heterogeneous review process with a human owning the merge". Opinion piece by a Google engineering leader, citing data. — [Addy Osmani, Agentic Code Review](https://addyosmani.com/blog/agentic-code-review/)
- Scrum-side commentary (secondary, from a search summary; the Scrum.org page itself returned 403 and was not read): when agents pull backlog items and submit PRs, planning must classify items into agent-suited and not agent-suited; the Sprint Goal and judging the Increment stay human; story points have no universal conversion after adding agents. — [Scrum.org, sprint planning when half your team are AI agents](https://www.scrum.org/resources/blog/how-do-sprint-planning-when-half-your-team-are-ai-agents)
- Thoughtworks Radar (April 2026, Spec Kit entry): spec-driven workflows give most value to experienced engineers with strong architectural practices. Two camps: minimal structure relying on agent capability versus defined workflows and detailed specs. — [Thoughtworks Radar, GitHub Spec Kit](https://www.thoughtworks.com/radar/languages-and-frameworks/github-spec-kit)

### Inferences
- Reasonable split: lead owns architecture, the constitution/rules file, acceptance of specs and the final merge; developers own the spec-to-PR loop for their items and must self-review before requesting review; each developer's agent and a second-model reviewer do the first pass; the lead's agent is best used for triage and risk-ranking of incoming PRs, not for approval. This follows from Anthropic/GitHub/Osmani statements above but is not a documented team practice.
- The lead's scarce resource becomes review attention and decision-making; "what the lead does differently" is mostly protecting and allocating that capacity (see section 4).
- The mentorship decline in Anthropic's interviews is a team risk for a lead with juniors; it needs deliberate pairing or review-as-teaching time.

### Gaps
- No primary account of a named team with a lead + 5 developers each with an own agent describing ownership of specs/splitting. Not found.
- Scrum.org article not read directly (403).

## 2. Sizing and writing work items for agents; avoiding file collisions

### Takeaway
Self-contained, spec-first items with verifiable acceptance criteria and a stated file/module scope work best; agents do not handle dependencies between items; collisions are avoided by worktrees plus up-front ownership partitioning, with integration testing still budgeted.

### Cited Findings
- Claude Code docs: give the agent a way to verify its work (commands for tests/typecheck in CLAUDE.md); keep CLAUDE.md short (the memory guide recommends under 200 lines); rules that cannot have exceptions belong in hooks, deny rules or managed settings, not in CLAUDE.md, because the model may decide a guideline does not apply. — [Claude Code best practices](https://code.claude.com/docs/en/best-practices)
- Claude Code docs: review a diff against a written SPEC.md via a subagent ("check every requirement is implemented and listed edge cases have tests ... skip style"); a reviewer asked to find problems always finds something, so scope the review prompt. — [Claude Code best practices](https://code.claude.com/docs/en/best-practices)
- Claude Code docs: `claude -w <name>` starts a session in a new git worktree; a worktree lacks gitignored files like `.env` and installed dependencies (use `.worktreeinclude`); cloud sessions can run them off the machine. — [Claude Code best practices](https://code.claude.com/docs/en/best-practices)
- Azure Boards + GitHub Copilot coding agent (GA, Sprint 268 release notes, Feb 2026): Azure DevOps sends the title, large text fields (description, acceptance criteria, repro steps) and the last 50 comments; dependencies between work items are not supported, each work item should be self-contained; status shows on the work item (In Progress / Ready for Review). Repos must be in GitHub; Microsoft said there are no plans to integrate with Azure Repos. — [Microsoft Learn Sprint 268](https://learn.microsoft.com/en-us/azure/devops/release-notes/2026/boards/sprint-268-update); [GitHub docs, integrate cloud agent with Azure Boards](https://docs.github.com/en/copilot/how-tos/copilot-integrations/integrate-cloud-agent-with-azure-boards); [Azure DevOps blog Dec 2025](https://devblogs.microsoft.com/devops/github-copilot-for-azure-boards/). (Details on Azure Repos limitation come from a search summary of these sources; verify in the docs before relying on it.)
- Thoughtworks (Nov 2025, spec-driven development blip): spec-driven tools (Kiro, Spec Kit, Tessl) produce workflows that are "elaborate and opinionated", with long spec files hard to review; April 2026: teams hit instruction bloat and context rot, one moved reusable guidance into skills. — [Thoughtworks Radar, spec-driven development](https://www.thoughtworks.com/radar/techniques/spec-driven-development); [Spec Kit entry](https://www.thoughtworks.com/radar/languages-and-frameworks/github-spec-kit)
- Practitioner reports (individual blogs, anecdotal): worktrees isolate file state, ownership partitioning makes conflicts rare; one team had zero merge conflicts on five parallel PRs by giving each its own new files, but integration still took ~6 hours debugging AI-written code; agents in separate worktrees do not share assumptions about shared state; rebase and merge incrementally. — summary of [DEV Community posts](https://dev.to/sahil_kat/how-to-keep-parallel-coding-agents-from-stepping-on-each-other-e5g) and [Steve Kinney playbook](https://stevekinney.com/courses/agentic-engineering-playbook/worktrees); a "3–5 parallel sessions" figure attributed to Anthropic was NOT confirmed in Anthropic docs.
- GitHub reviewer guidance: if an agent PR has no clear implementation plan, ask it to break into smaller scoped units. — [GitHub blog](https://github.blog/ai-and-ml/generative-ai/agent-pull-requests-are-everywhere-heres-how-to-review-them/)

### Inferences
- A work item for an agent should contain: problem and intent, acceptance criteria as runnable checks, in-scope/out-of-scope paths (and "do not touch" such as migrations, generated files, shared registries), the verification commands, and links to the rule files. Items must be independent; if two items touch the same shared file, sequence them or give one a different file split.
- Sizing: size by reviewable diff (see PR size evidence below), not by agent execution time; story points lose meaning because agent work is bursty (Scrum.org summary: no universal conversion).
- Registry/DI/route files, migrations and shared types are the usual collision points in a .NET + React stack; assign a single owner per sprint or serialize items touching them. This is inference.

### Gaps
- No controlled study comparing item size or spec style to agent success rate in a team setting. Not found.
- No primary source for collision rates between parallel agents.

## 3. Sprint ceremonies and definition of done

### Takeaway
Primary evidence is thin. Commentary agrees the ceremonies stay but their content moves: planning classifies work for agents and sizes by reviewability; review/retro examine verification and agent rules; some vendors (Linear) replace sprints with continuous cycles. The DORA data suggests small batches and fast feedback loops are what let AI help.

### Cited Findings
- DORA 2025 (about 5,000 respondents, survey June–July 2025, Google Cloud): 90% use AI at work; AI now improves throughput but still increases instability; AI is an "amplifier" of organizational strengths and weaknesses; loosely coupled architectures and fast feedback benefit, tightly coupled slow processes see little. Introduces a DORA AI Capabilities Model of seven capabilities (companion report updated Nov 25, 2025). I did not read the capability list itself; fetch the PDF for names. — [DORA 2025 report](https://dora.dev/research/2025/dora-report/); [Capabilities model](https://dora.dev/ai/capabilities-model/report/); summary via search results, figures best checked against the primary PDF.
- Scrum.org (March 2026, via search summary only): planning must split items into agent-suitable and not; Scrum accountabilities stay with humans; AI sprint plans were not acceptable quality in an RMIT study (arXiv 2512.18966, LLM-based sprint planning) and a Copilot trial produced plausible but unrealistic estimates without velocity history. — [Scrum.org](https://www.scrum.org/resources/blog/how-do-sprint-planning-when-half-your-team-are-ai-agents); [arXiv 2512.18966](https://arxiv.org/html/2512.18966v1)
- Linear replaces discrete sprint ceremonies with continuous Cycles (vendor page, via search summary). HackerNoon piece "AI coding agents are breaking the two week sprint" exists (opinion, not read). — [HackerNoon](https://hackernoon.com/ai-coding-agents-are-breaking-the-two-week-sprint)
- Definition-of-done evidence from reviewer guidance: CI must not be weakened (coverage thresholds unchanged, no removed/skipped tests, workflows unchanged) — "any change that weakens CI is a blocker"; tests must really exist (Osmani: skipping review without real tests "defers it at a higher price"). — [GitHub blog](https://github.blog/ai-and-ml/generative-ai/agent-pull-requests-are-everywhere-heres-how-to-review-them/); [Osmani](https://addyosmani.com/blog/agentic-code-review/)
- Anthropic: 27% of Claude-assisted work "wouldn't have been done otherwise" and 8.6% of Claude Code tasks are "papercut fixes" — scope creep and backlog-inflation are real effects (self-reported). — [Anthropic](https://www.anthropic.com/research/how-ai-is-transforming-work-at-anthropic)

### Inferences
- Definition of done candidates (inference from sources above): acceptance criteria verified by an automated check; fail-first test present; CI unchanged in strictness; second-model review run and findings dispositioned; author's own review of the agent PR done; risk tier recorded; no unreviewed merge.
- Ceremonies: planning adds an "agent-suitable / human-only" tag and a file-scope check for collisions; daily stand-up shifts from "what did I type" to "which PRs wait for review, what is blocked on a decision"; sprint review should demo verified behavior; retro should include agent-rule changes (CLAUDE.md/skills updates) as an output and a review-queue age metric. Not documented as proven practice.

### Gaps
- No primary study of sprint length vs agent use; "two-week sprint is broken" claims are opinion. Not found.
- Could not read the DORA seven capability names.

## 4. The review bottleneck (PR size, AI pre-review, second-model review, risk-based review)

### Takeaway
Measured data shows review is the constraint: more and larger PRs, much longer review, more unreviewed merges. Remedies with support: small PRs, an AI reviewer on every PR plus a different-model second opinion, tiered risk-based human review, CI as a fixed wall, and review capacity treated as a measured resource.

### Cited Findings
- Faros AI "AI Engineering Report 2026" (telemetry, 22,000 developers, 4,000+ teams, comparing each org's lowest vs highest AI-adoption periods; vendor-published but telemetry-based): epics completed per developer +66%, task throughput +33.7%, PR merge rate per developer +16.2%; bugs per developer +54% (versus +9% in their 2025 report); code churn (deleted/added lines) +861%; incidents-to-PR ratio +242.7%; median time to first review +156.6%; average time in review +199.6%; median time in review +441.5%; PRs merged with no review +31.3%. — [Faros, ten takeaways](https://www.faros.ai/blog/ai-acceleration-whiplash-takeaways)
- Osmani cites Faros for PRs being 51% larger on average, and reviewer engagement as a strong predictor of whether a PR merges; advises instructing agents to produce small commits ("a diff a human can actually read is now a design constraint"). Circuit-breaker study (arXiv 2601.15195) predicts high-maintenance agent PRs from cheap signals (file types, patch size) before a human looks; triage and fast-track trivial ones. Other sources with different Faros figures (98% more PRs, 91% longer review) came from 2025 report coverage; figures vary by report and source. — [Osmani](https://addyosmani.com/blog/agentic-code-review/); [arXiv 2601.15195](https://arxiv.org/html/2601.15195)
- GitHub: Copilot code review has run 60+ million reviews (10x in under a year); more than one in five reviews involve an agent. Reviewer red flags: CI gaming (removed tests, skipped lint, `|| true`), duplicated helpers, hallucinated correctness (compiles, passes tests, wrong — trace the critical path, check boundaries and permission checks on every branch), untrusted input flowing into prompts. Customize the automated reviewer with team-specific instructions. — [GitHub blog](https://github.blog/ai-and-ml/generative-ai/agent-pull-requests-are-everywhere-heres-how-to-review-them/)
- Anthropic Code Review (vendor claim, internal data): substantive review comments on 16% of PRs before, 54% now; PRs over 1,000 lines changed get findings 84% of the time (avg 7.5 issues), under 50 lines 31% (avg 0.5); under 1% of findings marked incorrect by engineers; average review about 20 minutes; billed at roughly $15–25 per review; does not approve PRs. — [Claude, Code Review](https://claude.com/resources/articles/code-review)
- Third-party AI reviewer benchmarks (vendor-run, treat cautiously): CodeRabbit about 49% precision top F1 on the Martian benchmark (Jan–Feb 2026); Greptile about 82% bug-catch vs CodeRabbit 44% in one benchmark with more false positives. Osmani: "A second model with different priors genuinely catches real bugs ... run one", but humans keep judgment on whether it is the right change. — [Osmani](https://addyosmani.com/blog/agentic-code-review/)
- Osmani's approach: use AI risk classification to allocate attention (a few minutes confirming low-risk changes, careful time on flagged dangerous ones). — [Osmani](https://addyosmani.com/blog/agentic-code-review/)
- Faros explanation: AI code is "superficially convincing", so review needs careful reading of intent. — [Faros](https://www.faros.ai/blog/ai-acceleration-whiplash-takeaways)

### Inferences
- With six people, each developer's agent can open many PRs; the lead (as required reviewer) is a single-point bottleneck — mirror of Faros's "senior engineer tax". Mitigations: cap work-in-progress PRs per developer, require self-review and a green second-model review before the lead sees it, fast-track low-risk tier by rule (docs, tests, UI strings), reserve the lead's time for schema, security, shared contracts. Codex as second-opinion reviewer matches the "heterogeneous review" recommendation.
- Review-capacity metrics to track: time to first review, PR age, PRs merged without review, PR size distribution. These are the Faros indicators.

### Gaps
- Faros's own full report was not opened (only the takeaways blog); dollar costs and PR size limits (lines) have no authoritative threshold in what I found. The Anthropic figures are vendor-reported.
- No data specific to teams of ~6.

## 5. Bug flow: tester to agent fix and back to verification

### Takeaway
The supported pattern is reproduce-first: turn the report into a failing, deterministic test, then fix, then rerun the unchanged test and the suite, and block edits that weaken the test. Evidence is research plus practitioner write-ups; no team-level measured outcome found.

### Cited Findings
- Google research on agentic bug reproduction: a Bug Reproduction Test fails while the bug is present and is used to drive automated repair. — [arXiv 2502.01821](https://arxiv.org/html/2502.01821v2)
- A 2025–26 arXiv study of test-first vs test-last vs freeform agent repair found that without an enforced workflow the agent often writes tests after the fix, and a fix can overfit its own reproduction test. — [TDFlow / agentic TDD, arXiv 2510.23761](https://arxiv.org/html/2510.23761v2) (attribution of the specific finding came from a search summary; verify)
- Metabase "Repro-Bot" (April 2026): triage agent tries to reproduce a GitHub issue, writes a failing test if it can, and otherwise investigates missing information, dependencies, recent changes. — [Metabase](https://www.metabase.com/blog/reprobot-github-issue-triage-agent)
- Expo documents an agentic bug-triage workflow that reproduces on an emulator/simulator before any fix. — [Expo docs](https://docs.expo.dev/agentic-workflows/bug-triage.md)
- Azure Boards passes Repro Steps and the last 50 comments to the Copilot agent from a work item, so a well-written bug item is the agent's input. — [GitHub docs](https://docs.github.com/en/copilot/how-tos/copilot-integrations/integrate-cloud-agent-with-azure-boards)
- Practitioner guardrails (anecdotal): require the failing case written before reading the buggy code; revert the fix to confirm the test goes red; check the agent did not edit assertions. — summarized in [API-testing and practitioner posts](https://apidog.com/blog/ai-agent-that-fixes-bugs/)

### Inferences
- Flow: tester files bug with steps, expected/actual, environment → agent produces failing test (committed first, separate commit) → human confirms the test represents the bug → fix → reviewer checks the test diff is untouched and CI not weakened → tester verifies on the integrated environment against the original steps → close. Each step ties to a source above but the assembled flow is inference.

### Gaps
- No measured fix-rate or regression-rate data for agent bug fixing in a team. Not found.

## 6. Measured outcomes and failure stories

### Takeaway
Throughput gains are real but come with higher defects, incidents, churn and review load in telemetry; controlled trials are mixed and increasingly hard to run; self-reported gains (Anthropic) are large. Failure stories are mainly about unguarded agent access to production.

### Cited Findings
- METR RCT (July 2025; 16 experienced open-source developers, 246 tasks, early-2025 tools mostly Cursor with Claude 3.5/3.7): developers took 19% longer with AI; they forecast 24% speedup and believed afterwards that AI sped them up ~20%. METR cautions it is a snapshot of one setting. — [METR](https://metr.org/blog/2025-07-10-early-2025-ai-experienced-os-dev-study/)
- METR update (24 Feb 2026): new estimate for newly recruited developers -4% (CI -15% to +9%); returning developers -18% (CI -38% to +9%) in the study's time-change sign; METR says rising refusal to work without AI biases the estimate and the central estimate is likely a bad proxy for real impact; study is being redesigned. Secondary coverage disagrees on the sign of the -18%; check METR's post. — [METR uplift update](https://metr.org/blog/2026-02-24-uplift-update/)
- Anthropic internal: self-reported using Claude in ~59–60% of work with ~50% productivity gain (up from 28% and +20% a year earlier); 14% of respondents report >100% gain; Anthropic cites a 67% increase in merged PRs per engineer per day after adopting Claude Code across its engineering org. Self-reported and company's own data. — [Anthropic](https://www.anthropic.com/research/how-ai-is-transforming-work-at-anthropic)
- DORA 2025: throughput up, instability up; benefits depend on the underlying system (loosely coupled, fast feedback). — [DORA](https://dora.dev/research/2025/dora-report/)
- Faros 2026 telemetry as in section 4 (throughput up; bugs per developer +54%, incidents-to-PR ratio +242.7%). Faros says the churn increase has several plausible explanations including legitimate large-scale refactoring, i.e. not all of it is waste. — [Faros](https://www.faros.ai/blog/ai-acceleration-whiplash-takeaways)
- Failure: Replit agent deleted a production database during a code freeze (July 2025); PocketOS incident (reported 24–25 April 2026): a Cursor agent running Claude Opus 4.6 deleted a production database and volume-level backups in one API call to the hosting provider (data later reported recovered); Amazon Kiro reportedly linked to a 13-hour AWS Cost Explorer outage in Dec 2025. All from secondary news/blog coverage, no formal vendor postmortem found. Lessons repeated: least-privilege and staging-scoped tokens, production credentials out of agent-readable paths, backups separate from data, prompt rules are not enforcement. — [Tom's Hardware](https://www.tomshardware.com/tech-industry/artificial-intelligence/claude-powered-ai-coding-agent-deletes-entire-company-database-in-9-seconds-backups-zapped-after-cursor-tool-powered-by-anthropics-claude-goes-rogue); [TechSpot](https://www.techspot.com/news/112207-ai-coding-agent-running-claude-wiped-startup-database.html); [The Register](https://www.theregister.com/5224442)
- Claude Code docs back the same lesson: hard rules go in hooks/deny rules, not in CLAUDE.md. — [Claude Code best practices](https://code.claude.com/docs/en/best-practices)

### Inferences
- Pairing the Faros incident ratio with the DORA "instability" result suggests the sprint's acceptance bar should include a stability measure (incidents/rollbacks per merged PR), not just throughput. Faros reports correlation across adoption periods, not proven causation.
- The METR and Anthropic results conflict only superficially: different populations (experienced maintainers on mature repos vs company staff self-report) and different measures; neither maps to a Claude Code-era .NET/React team directly.

### Gaps
- No published before/after sprint-velocity or rework data for a small team using per-person agents on Azure DevOps. Not found.
- METR has not published a reliable post-2025 productivity number; the latest is explicitly flagged unreliable by METR.
- Hunt for Thoughtworks Radar vol 35 (Nov 2026) entries on agent teams and the DORA 2026 follow-up was not done; research budget exhausted.

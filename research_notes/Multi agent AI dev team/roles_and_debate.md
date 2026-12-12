# Multi-agent AI dev team: roles, handoffs and debate/critic patterns (2024-2026)

Researched 2026-12-08. Some claims come from web-search summaries of a source rather than a full read of it; these are marked "(search summary)". Company-reported numbers are marked as such.

## Role-based frameworks: which roles exist, what artefacts pass between them, and what evidence there is

### Takeaway
Frameworks converge on an agile-team roster (analyst/PM, architect, scrum master/planner, dev, QA/reviewer) that hands off through written documents (PRD, design, story files). Evidence that role-play pipelines beat a single strong agent is weak and mostly self-reported. The best-supported value is in structured artefacts and independent verification, not in the number of personas.

### Cited Findings
- MetaGPT encodes Standard Operating Procedures into prompts and splits work among roles such as Product Manager, Architect and Engineer. It reported 85.9% on HumanEval and 87.7% on MBPP (Pass@1), and executable feedback added about 4.2 and 5.4 points. The figures come from the authors' ICLR slides; the abstract was not read in full (search summary) — [MetaGPT arXiv](https://arxiv.org/pdf/2308.00352), [ICLR slides](https://iclr.cc/media/iclr-2024/Slides/18491.pdf)
- MetaGPT's agents are reported to communicate through structured documents and diagrams rather than free dialogue. This came from a secondary summary and was not confirmed against the paper — [AIWG MetaGPT reference](https://unpkg.com/aiwg@2026.2.11/docs/references/REF-013-metagpt-multi-agent-framework.md)
- ChatDev's own paper says the multi-agent paradigm is slower and uses more tokens than a single agent but yields more code files and a larger codebase. This is a self-report (search summary) — [ChatDev](https://arxiv.org/pdf/2307.07924)
- BMAD-METHOD (agile AI-driven development) has Analyst, PM, Architect, Scrum Master, Developer and QA agents (named personas such as Mary, John, Winston, Bob, Amelia, Quinn). Planning agents write PRD and architecture documents. The Scrum Master turns them into story files, and Dev and QA work from those story files. Agent counts differ by version (12 vs 21+). One knowledge-base file states "Dev agents code, planning agents plan" (search summary; the official repo was not read directly) — [BMAD docs mirror](https://www.mintlify.com/bmad-code-org/BMAD-METHOD/reference/agents/overview), [BMAD repo](https://github.com/bmad-code-org/BMAD-METHOD)
- wshobson/agents is a Claude Code plugin marketplace. Plugins bundle agents, commands and skills, and installing one loads only that plugin's pieces. The comprehensive-review plugin bundles architect-review, code-reviewer and security-auditor, and agent-teams offers dimension-specific reviewers (security, performance, architecture, testing, accessibility). Counts vary by snapshot (72 plugins vs 84 plugins/192 agents). This is from mirrors/forks, not the official page — [context7 listing](https://context7.com/wshobson/agents), [plugin hub](https://www.claudepluginhub.com/plugins/degouville-comprehensive-review-plugins-comprehensive-review)
- Microsoft Agent Framework's orchestration layer reached 1.0 in Python and .NET (July 2026), with five patterns: sequential, concurrent, group chat (moderated collaboration), handoff (routed specialist teams) and magentic (a manager builds and revises a plan and assigns specialists). It supports human-in-the-loop approval — [Microsoft Learn orchestrations](https://learn.microsoft.com/agent-framework/workflows/orchestrations), [devblog 1.0](https://devblogs.microsoft.com/agent-framework/agent-frameworks-orchestration-patterns-reach-1-0)
- An empirical comparison on SWE-bench Lite found that planning and reflection stages dominate cost in multi-agent workflows, whereas single-agent systems spend it on execution and editing. SWE-Dev reports that multi-agent systems can win on complex tasks, but simple strategies such as Self-Refine often give a better performance/cost balance than workflow-heavy systems like ChatDev (search summary) — [Agent frameworks evaluation](https://arxiv.org/html/2511.00872v1), [SWE-Dev](https://arxiv.org/pdf/2505.16975)
- A 2025 study says systematic single- vs multi-agent comparisons are limited, and rigid toolchains in ChatDev and MetaGPT made fair comparison hard (search summary) — [Benchmarking end-to-end SW dev agents](https://arxiv.org/html/2511.04064v1)
- Berkeley's MAST study annotated traces from 7 frameworks (MetaGPT, ChatDev, HyperAgent, OpenManus, AppWorld, Magentic, AG2). It found 14 failure modes in three groups: system design, inter-agent misalignment and task verification. The authors argue failures often come from system design, not just model limits. ChatDev scored 33.33% correct on their ProgramDev benchmark, and gains over single-agent frameworks were often minimal (search summary) — [MAST paper](https://arxiv.org/html/2503.13657v3), [Berkeley project page](https://sky.cs.berkeley.edu/project/mast/)
- CrewAI, LangGraph and AutoGen/Semantic Kernel were not examined directly in this pass. Microsoft Agent Framework is covered above.

### Inferences
- A roster for .NET microservices + React can take the BMAD/MetaGPT artefact chain (brief -> PRD/stories -> architecture -> story file -> code -> QA), but each role earns its place by producing a checkable document, not by a persona.
- Role-play dev agents add little if a single coding agent has the same spec. Specialised reviewers (security, architecture) are the best-supported specialisation.
- Handoff by named files (story file, design doc) is the common thread across BMAD, MetaGPT, Spec Kit and Kiro.

### Gaps
- No independent head-to-head of MetaGPT, ChatDev and a strong single agent on SWE-bench was found.
- CrewAI and LangGraph role definitions and evidence were not covered.
- VoltAgent awesome-claude-code-subagents was not examined.
- The BMAD and wshobson primary repos were not read directly.

## Anthropic's guidance (workflows vs agents, multi-agent research system, Claude Code practices)

### Takeaway
Anthropic advises starting simple and adding agents only when value justifies cost. Multi-agent orchestrator-workers gave large gains on breadth-first research but costs about 15x the tokens of a chat, and it is called a poor fit for tightly coupled work such as most coding. For coding, the recommended levers are an executable check, a spec file, and a fresh-context reviewer.

### Cited Findings
- Frameworks add abstraction that can obscure prompts and make debugging harder. Anthropic suggests starting with direct API calls, and understanding the code of any framework used — [Building effective agents](https://www.anthropic.com/research/building-effective-agents)
- Routing classifies an input and directs it to a specialised follow-up. It fits distinct categories that can be classified accurately — [Building effective agents](https://www.anthropic.com/research/building-effective-agents)
- Orchestrator-workers: a central LLM dynamically breaks down tasks, delegates and synthesises. It suits cases where subtasks cannot be predicted, for example coding where the number of files to change depends on the task — [Building effective agents](https://www.anthropic.com/research/building-effective-agents)
- Evaluator-optimizer: one LLM generates and another gives feedback in a loop. It is effective with clear evaluation criteria and when iterative refinement has measurable value. The two fit signs are that responses improve when a human articulates feedback and that the LLM can give such feedback — [Building effective agents](https://www.anthropic.com/research/building-effective-agents)
- Parallelization "voting" example: reviewing code for vulnerabilities with several different prompts, flagging if any finds a problem — [Building effective agents](https://www.anthropic.com/research/building-effective-agents)
- Multi-agent research system: lead Claude Opus 4 with Sonnet 4 subagents outperformed single-agent Opus 4 by 90.2% on Anthropic's internal research eval, strongest on breadth-first queries — [Multi-agent research system](https://www.anthropic.com/research/multi-agent-research-system)
- Token usage alone explained 80% of variance on BrowseComp. Agents use about 4x the tokens of chat and multi-agent about 15x. Domains where all agents must share context or have many dependencies "are not a good fit", and most coding tasks have fewer parallelizable parts than research — [Multi-agent research system](https://www.anthropic.com/research/multi-agent-research-system)
- Early failure modes: spawning 50 subagents for simple queries, endless searching, distracting each other. Prompt engineering was the main lever — [Multi-agent research system](https://www.anthropic.com/research/multi-agent-research-system)
- Handoff tip: subagents write outputs to a filesystem or external store and pass lightweight references back, to avoid a "game of telephone" and token overhead — [Multi-agent research system](https://www.anthropic.com/research/multi-agent-research-system)
- Claude Code best practices: give Claude a pass/fail check to run, since otherwise "looks done" is all it has. Interview then write SPEC.md, then build in a fresh session. A review can be run against the spec by a subagent. Say "skip style", because a reviewer asked to find problems will always find something — [Claude Code best practices](https://code.claude.com/docs/en/best-practices)
- The same page says subagents cost tokens and are the same model by default. Delegating the same task does not improve the answer, but a fresh reviewer helps because it has not seen the author's reasoning — [Claude Code best practices](https://code.claude.com/docs/en/best-practices)
- Hooks give deterministic enforcement (for example block edits to migrations); prompt/agent hooks are not deterministic — [Claude Code best practices](https://code.claude.com/docs/en/best-practices)

### Inferences
- The 90.2% gain was on research, and Anthropic's own text excludes tightly coupled coding. A dev team should use multi-agent mainly for parallel independent slices, independent review and breadth tasks (discovery, test generation).
- A writer/reviewer split works through the fresh context, not because the reviewer is smarter.

### Gaps
- The best-practices page is now a docs page, and its wording on an explicit "explore-plan-code-commit" sequence was not located verbatim in this pass.

## When multi-agent is worse than single-agent, and how to reconcile

### Takeaway
Cognition (June 2025) argued against parallel multi-agent writing because of lost context and conflicting implicit decisions. Its April 2026 follow-up reports multi-agent working when writes stay single-threaded and extra agents only contribute review/intelligence, ideally with clean context. The two views reconcile as: one writer, many readers.

### Cited Findings
- Cognition's principles: share context including full agent traces, and note that actions carry implicit decisions so conflicting decisions give bad results. Its Flappy Bird example shows subagents producing inconsistent visual styles — [Don't Build Multi-Agents](https://cognition.com/blog/dont-build-multi-agents)
- Cognition recommended a single-threaded linear agent, with a compression model for long histories, and noted Claude Code's subtask agents mostly answer questions and do not write code in parallel — [Don't Build Multi-Agents](https://cognition.com/blog/dont-build-multi-agents)
- April 2026 follow-up (company-reported): Devin Review catches on average 2 bugs per PR, about 58% severe. Coding and review agents iterate against each other. Review works best when the agents share no prior context, and writes stay single-threaded (search summary, ZenML summary) — [Multi-Agents: What's Actually Working](https://cognition.com/blog/multi-agents-working), [ZenML summary](https://www.zenml.io/llmops-database/multi-agent-systems-in-production-code-generation-and-review-at-scale)
- Multiple coding agents on one project can introduce conflicting dependencies or bugs (news report, unresolved) — [The New Stack](https://thenewstack.io/cognition-devin-bots-management/)
- MAST: failure rates are high in popular systems and gains over single agents were often minimal — [MAST](https://arxiv.org/html/2503.13657v3)
- Self-review is weak. LLMs generally cannot fix their own reasoning errors without external feedback and can degrade — [Huang et al.](https://arxiv.org/pdf/2310.01798)

### Inferences
- Design rule: parallelize only independent work (separate services, tests, research); keep one writer per change; give reviewers clean context; pass full spec/trace to anything that writes.
- A cost estimate should assume roughly 4x for an agent and up to 15x for multi-agent versus chat, and justify it by task value.

### Gaps
- No independent (non-vendor) measurement of multi-agent vs single-agent on production coding tasks was found. The cognition.ai follow-up was read only through summaries.

## Debate and critic patterns

### Takeaway
Debate helps modestly and inconsistently: it beats single-shot prompting but often not self-consistency or chain-of-thought at equal compute, unless agents are heterogeneous. Reviewing with external feedback (tests, a different model, a fresh context) is more reliable than self-critique. Judges show self-preference bias, so use a different model or blind the authorship.

### Cited Findings
- Du et al. (ICML 2024): multiple agents propose answers, then revise after seeing the others' answers over several rounds. It beat single-model baselines such as zero-shot CoT and reflection on six reasoning, factuality and QA tasks, and both multiple agents and multiple rounds mattered. Debate reduced uncertain false facts (search summary) — [Du et al.](https://arxiv.org/abs/2305.14325)
- Smit et al. (ICML 2024): current MAD systems do not reliably beat simpler strategies such as self-consistency and ensembling. Results are sensitive to hyperparameters, and tuning agreement helped Multi-Persona (search summary) — [Smit et al.](https://proceedings.mlr.press/v235/smit24a.html)
- "Stop Overvaluing MAD" (position paper, 5 MAD methods, 9 benchmarks, 4 models): MAD often does not beat CoT or self-consistency even with more compute. It proposes model heterogeneity as the fix — [Zhang et al.](https://arxiv.org/abs/2502.08788). A 2026 paper reported that architectural heterogeneity did not reduce convergence on accuracy-oriented tasks — [arXiv 2604.26561](https://arxiv.org/pdf/2604.26561)
- Cross-model review: one single-organisation preprint (Zenodo, June 2026; 154 verified defects) found no single model above about 64% recall on code, 56.5% of defects found by exactly one model, and recall rising from 33.6% to 57.1% when a second model from a different provider was added — [Zenodo](https://zenodo.org/records/20519585). In contrast, "When Does a Second Model Help?" found cross-model review F1 32.1-32.3% vs 28.6% for same-model, not significantly different, and same-model did better on code-heavy projects while cross-model was better for documentation/consistency — [arXiv 2610.01471](https://arxiv.org/pdf/2610.01471)
- Judge bias: self-preference is linked to self-recognition (Panickssery et al.) or familiarity/low perplexity (Wataoka et al.), and the causes are contested. One paper argues that evaluator uncertainty accounts for about 89.6% of measured self-preference. Self/other labels alone shift judgments — [arXiv 2601.22548](https://arxiv.org/pdf/2601.22548), [authorship obfuscation](https://arxiv.org/html/2512.05379v1), [labels bias](https://arxiv.org/pdf/2608.18091)
- Practitioner posts describe Claude and Codex catching bugs the other missed; one reports about 60% of real issues caught by both and 30% by one. These are anecdotal — [DEV post](https://dev.to/brianmello/i-let-claude-and-codex-argue-about-my-code-for-a-week-heres-what-they-caught-gg0)

### Inferences
- Use debate/critique where there is an external anchor (spec, tests, compiler, diff) and a different model or fresh context, not as free-form same-model argument. Keep rounds small (the sources reviewed give no strong evidence for more than 2 rounds). Settle disagreement by objective check (test, build, spec clause) or a human/lead decision rather than majority vote of identical agents.
- Cross-model review is most plausible for security-sensitive and blind-spot hunting, with the evidence mixed.

### Gaps
- No source found giving an optimal round count; Du et al. round counts and per-round accuracy were not retrieved.
- Red-team adversarial review as a formal pattern was not separately sourced.
- Settlement procedures (judge vs vote) were not separately measured here.

## Spec-driven development: Spec Kit, Kiro, Tessl

### Takeaway
SDD makes the spec the contract between a business/spec agent and the coders. Spec Kit and Kiro both use three-phase flows with human approval gates. Thoughtworks calls the workflows elaborate and notes context bloat, with the most value for experienced engineers.

### Cited Findings
- GitHub Spec Kit: `specify init`, then `/specify` (what and why, not tech), `/plan` (technical direction), `/tasks` (small, independently testable tasks), then the agent implements. It works with Copilot, Claude Code and Gemini CLI. A "constitution" is the project rulebook — [GitHub blog](https://github.blog/ai-and-ml/generative-ai/spec-driven-development-with-ai-get-started-with-a-new-open-source-toolkit/), [Thoughtworks Spec Kit](https://www.thoughtworks.com/radar/languages-and-frameworks/github-spec-kit)
- Kiro specs produce requirements.md (user stories and acceptance criteria; bugfix.md for bugs), design.md (architecture, sequence diagrams, error handling, test strategy) and tasks.md. Workflows can be Requirements-First or Design-First, Quick Spec skips approval gates, and independent tasks run in parallel in dependency waves. Page updated 15 Nov 2026 — [Kiro specs](https://kiro.dev/docs/specs/)
- Kiro use of EARS notation in requirements.md was not confirmed on the page fetched.
- Thoughtworks Radar (Nov 2025): SDD is emerging, with Kiro, Spec Kit and Tessl named, and Tessl treating the spec as the maintained artefact. Workflows are "elaborate and opinionated". April 2026 Spec Kit entry: teams use it mostly in brownfield, the constitution keeps agents in bounds, and problems included instruction bloat and context rot. Experienced engineers get the most value (search summary) — [Thoughtworks SDD](https://www.thoughtworks.com/radar/techniques/spec-driven-development), [Thoughtworks Spec Kit](https://www.thoughtworks.com/radar/languages-and-frameworks/github-spec-kit)
- Claude Code docs recommend writing SPEC.md then building in a fresh session, and later reviewing against that spec — [Claude Code best practices](https://code.claude.com/docs/en/best-practices)

### Inferences
- Handoff chain: domain/BA agent -> spec (what/why, acceptance criteria) -> architect plan -> task list -> coder (fresh context per task) -> spec-anchored reviewer. The constitution maps to a CLAUDE.md-style rule file.
- Keep the constitution short to avoid the bloat Thoughtworks observed.

### Gaps
- Tessl was not examined beyond the Radar mention.
- No quantitative evidence that SDD improves defect rates was found.

## Business-side agents: PO, BA, scrum master, domain expert

### Takeaway
LLMs write user stories roughly as well as humans in surface quality but are weaker on acceptance criteria and completeness. They are useful as checkers when given explicit criteria (INVEST, Definition of Ready). Human domain validation remains necessary.

### Cited Findings
- "Can LLMs Generate User Stories" (arXiv 2507.15157): LLM-written stories were generally comparable to human ones but met acceptance criteria less often, and LLMs (Claude 3 Opus especially) could reliably assess semantic quality with a clear codebook (search summary) — [arXiv 2507.15157](https://arxiv.org/abs/2507.15157)
- DeepQuali checks stories against INVEST or Definition of Ready with an LLM, tested with two German SMEs (search summary) — [arXiv 2602.08887](https://arxiv.org/pdf/2602.08887)
- IT consulting study: GPT-4 and Llama stories were syntactically better than analysts', but analysts' stories had the lowest rejection rate against acceptance criteria — [arXiv 2507.19113](https://arxiv.org/pdf/2507.19113)
- An earlier ChatGPT vs human INVEST comparison found strong fluency and readability but weaker completeness and actionable detail (search summary) — [arXiv 2507.15157](https://arxiv.org/html/2507.15157v1)
- BMAD gives the scrum-master agent the job of turning PRD and architecture into story files that Dev and QA consume — [BMAD docs mirror](https://www.mintlify.com/bmad-code-org/BMAD-METHOD/reference/agents/overview)
- Claude Code best practices suggest having Claude interview the human until a spec can be written — [Claude Code best practices](https://code.claude.com/docs/en/best-practices)

### Inferences
- A BA/PO agent is best as an interviewer, drafter and INVEST/DoR checker, with a human owning domain truth and prioritisation. Acceptance criteria (Gherkin) need human or test-backed validation.

### Gaps
- No source found on the reliability of story-point estimation by agents, or of Gherkin generation specifically.
- No evidence on scrum-master agents beyond BMAD's design.
- Domain-expert agents (grounded in business documents) were not researched.

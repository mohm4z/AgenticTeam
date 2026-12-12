# Guardrails, security, cost control and .NET/React tooling for agentic coding teams (as of Dec 2026)

Method note: ~15 tool calls. Several figures come from search-result summaries rather than a full read of the primary page; those are flagged "(summary)". Vendor-sourced stats are flagged.

## 1. Threats (prompt injection, lethal trifecta, exfiltration, supply chain, MCP)

### Takeaway
The core structural risk is an agent that combines private data, untrusted content and an outbound channel; vendors cannot fully filter it, so teams must remove a leg by design. Concrete exploits (GitHub MCP via a public issue) and a measured package-hallucination rate show the threats are real, not theoretical.

### Cited Findings
- Willison's "lethal trifecta" (16 Jun 2025): access to private data + exposure to untrusted content + ability to communicate externally; "LLMs follow instructions in content"; he says we still do not know how to 100% reliably prevent the attack and that vendor "guardrail" products are not a solution — [Simon Willison](https://simonwillison.net/2025/Jun/16/the-lethal-trifecta/)
- Willison's own example: an MCP that reads public issues (attacker-writable), reads private repos and can open PRs combines all three — [Simon Willison](https://simonwillison.net/2025/Jun/16/the-lethal-trifecta/)
- Invariant Labs (May 2025): a malicious issue in a public repo hijacked an agent using the GitHub MCP server; the agent pulled private repo data into context and leaked it in a PR on the public repo. Invariant calls it an architecture-level issue, not a server code bug; mitigations suggested: one repo per session, tokens scoped to only needed repos, treat public repo content as untrusted — [Invariant Labs](https://invariantlabs.ai/blog/mcp-github-vulnerability); summary via [Simon Willison](https://simonwillison.net/2025/may/26/github-mcp-exploited/) (search summary; original not opened)
- Meta "Agents Rule of Two": in one session an agent should have at most two of [A] untrusted inputs, [B] sensitive systems/private data, [C] ability to change state or communicate externally; if all three are needed, split into separate sessions with human confirmation — [Meta](https://ai.meta.com/blog/practical-ai-agent-security/) (via summary). Willison criticises it: A+C is not safe, because untrusted input plus write access can still do damage — [Simon Willison](https://simonwillison.net/2025/Nov/2/new-prompt-injection-papers/)
- OWASP Top 10 for LLM Applications 2025: LLM01 Prompt Injection (direct and indirect, e.g. summarising a poisoned web page), LLM06 Excessive Agency (excess functionality, permissions or autonomy; mitigation: minimum tools/permissions), LLM10 Unbounded Consumption — [CSO Online](https://www.csoonline.com/article/3698533/owasp-lists-10-most-critical-large-language-model-vulnerabilities.html), [HackerOne](https://www.hackerone.com/ai/owasp-top-10-llms-2025). A 2026 revision reportedly moves Excessive Agency from 6th to 3rd; sources differ, verify numbering on OWASP — [Check Point](https://blog.checkpoint.com/ai-security/reading-the-signals-in-the-owasp-llm-top-10-2026/) (summary)
- OWASP Top 10 for Agentic Applications 2026 (first published Dec 2025): ASI01 Agent Goal Hijack (manipulated inputs redirect goals/multi-step behaviour; distinct from ASI06 memory poisoning and ASI10 rogue agents); mitigations: least privilege on tools, human approval for high-impact or goal-changing actions, red-team goal override — [OWASP ASI01](https://genai.owasp.org/agentic-applications-2026/asi01-agent-goal-hijack/), [OWASP list](https://genai.owasp.org/top-10-for-agentic-applications-2026/)
- Package hallucination: 16 LLMs, 576,000 Python/JS samples; commercial models ~5.2% hallucinated packages, open-source ~21.7%; 58% of hallucinated names recurred across prompts (so they are exploitable "slopsquatting" targets) — [The Register](https://www.theregister.com/2025/04/12/ai_code_suggestions_sabotage_supply_chain/), [Socket](https://socket.dev/blog/slopsquatting-how-ai-hallucinations-are-fueling-a-new-class-of-supply-chain-attacks)
- 2026 preprint on five frontier models: 4.62%–6.10% hallucination; 53 names produced by all five and still unregistered on PyPI/npm; not peer-reviewed; no evidence of malicious registration of those names; regex extraction + registry check can misclassify — [Socket](https://socket.dev/blog/slopsquatting-targets-across-frontier-llms)
- Claude Code's own security docs list prompt-injection safeguards: permission system, manual mode read-only by default, WebFetch summarised by a separate model call, workspace trust dialog and approval of `.mcp.json` servers; "you're responsible for reviewing proposed code and commands" — [Claude Code security](https://code.claude.com/docs/en/security.md)
- AI code security: Veracode 2025 — across 80 tasks and 100+ LLMs, models chose an insecure option in 45% of cases; Java >70%, Python/C#/JS 38–45%; XSS defence failed 86%, log injection 88%; no improvement with newer models. Vendor study, snippet-completion tasks, not whole-system measurement — [Veracode](https://www.veracode.com/press-release/ai-generated-code-poses-major-security-risks-in-nearly-half-of-all-development-tasks-veracode-research-reveals/)

### Inferences
- For a team with an issue tracker (Azure Boards) and PR flow, any agent that reads work-item/PR text (attacker-influenceable via comments or imported content), holds repo/PAT access and can push or call the network has the trifecta; remove one leg per role (e.g. reviewer agents: read-only, no network; implementer agents: sandboxed, no secrets).
- Slopsquatting is cheap to gate mechanically: any new dependency must exist, be old/popular enough, and be human-approved (lockfile diff check).

### Gaps
- Did not retrieve full text of the other nine OWASP Agentic entries or the final 2026 LLM Top 10 numbering.
- No measured incident rates for Azure DevOps-specific agent attacks found.

## 2. Countermeasures (sandbox, permissions, hooks, secrets, PATs, approvals, audit)

### Takeaway
Layer OS-level sandboxing (filesystem + network both), deny rules, PreToolUse hooks that fail closed, push-time secret scanning, narrowly scoped tokens, and OpenTelemetry audit logs. No single layer is sufficient given prompt injection cannot be fully filtered.

### Cited Findings
- Claude Code sandbox: OS-level (Seatbelt on macOS, bubblewrap on Linux) and covers subprocesses; default writes limited to working directory; network via proxy with domain approval; Anthropic says both filesystem and network isolation are required (network alone does not stop system backdooring; filesystem alone does not stop exfiltration); if the sandbox cannot start it runs unsandboxed unless `sandbox.failIfUnavailable` is set; built-in file tools, MCP servers and hooks still run on the host — [Claude Code sandboxing](https://code.claude.com/docs/en/sandboxing), [Anthropic engineering](https://anthropic.com/engineering/claude-code-sandboxing) (via summary; WSL1 unsupported, Linux/WSL2 need bubblewrap + socat)
- `@anthropic-ai/sandbox-runtime` wraps an entire process in the same isolation; docs compare with containers/VMs — [Claude Code sandboxing](https://code.claude.com/docs/en/sandboxing)
- Hooks: a `PreToolUse` hook registered in `.claude/settings.json` with a matcher (e.g. `Edit|Write`) runs a script before the tool; exit code 2 blocks and feeds stderr back to the model — [Hooks guide](https://code.claude.com/docs/en/hooks-guide.md). Some events cannot be blocked (exit 2 on `SessionStart` only shows stderr) — same page.
- Permission deny/ask rules still apply on top of auto-mode classifier — [Claude Code security](https://code.claude.com/docs/en/security.md)
- Azure DevOps: GitHub Secret Protection (secret scanning + push protection, which rejects a push containing an identified secret) and GitHub Code Security (dependency + code scanning) are now standalone products; push protection can be enabled per org/project/repo; may miss legacy tokens; a June 2025 blog listed $19 and $30 per active committer per month (possibly outdated) — [Microsoft Learn](https://learn.microsoft.com/azure/devops/repos/security/configure-github-advanced-security-features), [Microsoft DevBlogs](https://devblogs.microsoft.com/devops/github-secret-protection-and-github-code-security-for-azure-devops/) (summary)
- Audit/monitoring: Claude Code exports OpenTelemetry metrics and events (`CLAUDE_CODE_ENABLE_TELEMETRY=1`, OTLP exporters; managed-settings example provided); prompt/response/tool-detail logging is off by default (`OTEL_LOG_USER_PROMPTS`, `OTEL_LOG_ASSISTANT_RESPONSES`, `OTEL_LOG_TOOL_DETAILS` opt-in); includes `claude_code.code_edit_tool.decision` for permission decisions — [Monitoring usage](https://code.claude.com/docs/en/monitoring-usage.md)

### Inferences
- Because MCP servers and hooks run outside the built-in Bash sandbox, per-role MCP allowlists and token scoping matter as much as the sandbox.
- Hooks should fail closed and be tested; a hook that errors may not block depending on event semantics.
- Devcontainers/VMs as an outer layer are an inference from the docs' container/VM comparison, not a cited recommendation.

### Gaps
- Did not verify Azure DevOps PAT scope names/minimal scope sets from Microsoft docs, nor a gitleaks source (search not run).
- No cited evidence of how often permission prompts are rubber-stamped (approval fatigue).

## 3. Verification (tests-first, mutation, static analysis, architecture tests, contract tests, Playwright, review-only gaps)

### Takeaway
Coverage and agent-written assertions are weak evidence; mutation testing and mechanical gates (analyzers, architecture tests) check what agents actually did. Evidence for "review-only gates miss defects" is thin and mostly practitioner anecdote.

### Cited Findings
- Practitioner report: AI-generated service layer with 93.1% line coverage had a 58.62% Stryker mutation score (116 effective mutants); anecdotal single case — [DEV Community](https://dev.to/jghiringhelli/the-ai-reported-931-coverage-it-was-34-290k). A PHP/Pest case: 27 of 95 mutants survived despite full coverage — [DEV Community](https://dev.to/newellpaul/coverage-lied-mutation-testing-told-the-truth-4f8g)
- Thoughtworks Radar frames mutation testing as a safeguard against "perpetually green" tests — [Thoughtworks](https://www.thoughtworks.com/en-cl/radar/techniques/mutation-testing)
- Stryker.NET is installed as the `dotnet-stryker` tool, MIT-licensed — [DEV Community](https://dev.to/christian_altwibbing_985/mutation-testing-in-net-10-h1e) (secondary); docs at [stryker-mutator.io](https://stryker-mutator.io/docs/stryker-net/introduction/)
- A claim that AI code has 15–25% higher mutant survival appears only in anecdotal posts; no study found — see search result above (treat as unsupported).
- DORA 2025: AI adoption now positively correlates with delivery throughput but still with instability; AI is an amplifier of existing strengths/dysfunctions; gains need loosely coupled architecture and fast feedback loops — [DORA/Google](https://blog.google/technology/developers/dora-report-2025/), [dora.dev](https://dora.dev/dora-report-2025/) (summary)
- Veracode finding above (45% insecure choices) supports mandatory SAST in the gate — [Veracode](https://www.veracode.com/press-release/ai-generated-code-poses-major-security-risks-in-nearly-half-of-all-development-tasks-veracode-research-reveals/)

### Inferences
- A gate of "another model reviews the diff" shares failure modes with the author; independent mechanical checks (mutation score on changed code, analyzers, architecture tests, contract tests) are the non-model evidence. This is reasoning, not a measured result.
- Run Stryker only on changed files/projects to keep cost bounded.

### Gaps
- No controlled study found comparing review-only vs test/mutation gates for agent code.
- No sourced detail found on NetArchTest/ArchUnitNET, CodeQL, Semgrep, SonarQube, pact/contract-test tools or TDD-with-agents studies (not searched).

## 4. .NET specifics for agents

### Takeaway
Make the compiler and analyzers the enforcement layer: agents get fast, deterministic, machine-readable failures.

### Cited Findings
- Microsoft docs: the default analysis mode enables only a few rules as warnings; `<AnalysisMode>` and `AnalysisLevel` raise it; `EnforceCodeStyleInBuild=true` plus `.editorconfig` severities makes IDE style rules run on command-line build; `-warnaserror` makes analyzer warnings errors, and `CodeAnalysisTreatWarningsAsErrors=false` can exempt CAxxxx rules — [Microsoft Learn: code analysis overview](https://learn.microsoft.com/en-us/dotnet/fundamentals/code-analysis/overview)

### Inferences
- Recommended agent loop: `dotnet build -warnaserror` + `dotnet format --verify-no-changes` + tests, run by a hook or role gate (the specific tool combination is my inference from the doc above).

### Gaps
- Not researched with sources: .NET Aspire, OpenAPI generation, EF Core migration safety, Microsoft Learn MCP, Testcontainers.

## 5. React specifics

### Takeaway
Playwright MCP gives agents browser control via accessibility snapshots rather than screenshots, useful for token cost and for an a11y-oriented check.

### Cited Findings
- Playwright MCP drives pages through structured accessibility snapshots, "bypassing the need for screenshots or visually-tuned models" — [microsoft/playwright-mcp](https://github.com/microsoft/playwright-mcp)

### Inferences
- Pair with TypeScript strict, ESLint, Vitest, axe checks in Playwright tests as the deterministic gate; Playwright MCP is for exploration, committed Playwright tests are the evidence.

### Gaps
- No sources gathered for Storybook, axe or ESLint/TS strict specifics.

## 6. Cost control

### Takeaway
Typical Claude Code spend is ~$13/developer/active day; multi-agent setups multiply tokens (~7x for agent teams), so route models, isolate context and measure with OTel.

### Cited Findings
- Anthropic: enterprise average ~$13 per developer per active day, $150–250 per developer per month, <$30/day for 90% of users; start with a pilot to baseline — [Costs docs](https://code.claude.com/docs/en/costs.md). Older docs cited ~$6/day (conflict, now superseded) — search summary of [docs.anthropic.com](https://docs.anthropic.com/en/docs/claude-code/costs)
- Agent teams use approximately 7x more tokens than standard sessions when teammates run in plan mode; keep team tasks small and self-contained — [Costs docs](https://code.claude.com/docs/en/costs.md)
- Model routing: Sonnet handles most coding tasks, reserve Opus for complex architecture/multi-step reasoning; subagents inherit the session model, so set `model: haiku` for simple subagent tasks — [Costs docs](https://code.claude.com/docs/en/costs.md)
- Context: prompt caching and auto-compaction are automatic; clear between unrelated tasks; `/compact` with focus instructions or a "Compact instructions" section in CLAUDE.md; `/usage` attributes usage to skills, subagents, plugins and MCP servers; MCP tool definitions are deferred by default — [Costs docs](https://code.claude.com/docs/en/costs.md)
- Thinking cannot be turned off on Opus 5.5, Sonnet 5.5, Haiku 5.5 and Fable models; lower effort with `/effort` — [Costs docs](https://code.claude.com/docs/en/costs.md)
- Spend limits: API workspaces support spend limits; Enterprise has an Analytics API — [Costs docs](https://code.claude.com/docs/en/costs.md) (summary)
- OTel metrics `claude_code.cost.usage` (USD), `claude_code.token.usage` (by type, user, model, skill/plugin/agent name), `claude_code.commit.count`, `claude_code.pull_request.count`, `claude_code.lines_of_code.count` — [Monitoring usage](https://code.claude.com/docs/en/monitoring-usage.md)
- Single anecdote: ~$13.20 to $7.40/dev-day after enabling prompt caching — third-party, unverified — [search summary](https://code.claude.com/docs/en/costs)

### Inferences
- Budget per task = (agents × context × turns); cap parallel agents and give each a narrow brief since each pays its own startup context.
- Codex tier pricing vs Claude tiers was not researched.

### Gaps
- Codex pricing/tiers; measured costs of specific multi-agent setups beyond Anthropic's 7x figure; prompt caching discount ratios (not retrieved).

## 7. Measured outcomes

### Takeaway
Evidence on productivity is mixed and dated: METR's 2025 RCT showed a slowdown with a perception gap; METR says its 2026 follow-up is unreliable; DORA 2025 sees throughput gains with stability costs.

### Cited Findings
- METR RCT (Jul 2025): 16 experienced open-source developers, 246 real issues; AI-allowed tasks took 19% longer; developers expected a 24% speedup and afterwards still believed ~20%; tools were Cursor Pro with Claude 3.5/3.7 Sonnet; METR cautions it is a point-in-time measurement of time only — [METR](https://metr.org/blog/2025-07-10-early-2025-ai-experienced-os-dev-study/), [arXiv](https://arxiv.org/pdf/2507.09089), [IBM](https://www.ibm.com/think/news/does-ai-make-coding-faster-metr-study)
- METR Feb 2026 update: larger new experiment (from Aug 2025); developers likely more sped up now, but the central estimate is a bad proxy because of selection effects (developers declining to work without AI); design being changed — [METR](https://metr.org/blog/2026-02-24-uplift-update/) (summary). Posts citing -18%/-4% figures could not be confirmed (treat as unverified).
- DORA 2025: ~90% of respondents use AI (+14% on prior year); ~5,000 respondents; throughput now positively associated; instability still; DORA AI Capabilities Model of seven capabilities; ~30% report little/no trust in AI code — [Google blog](https://blog.google/technology/developers/dora-report-2025/), [research.google](https://research.google/pubs/dora-2025-state-of-ai-assisted-software-development-report/) (summary; PDF not opened)
- Veracode 2025 (45%) — see section 1.

### Inferences
- Self-reported speedups are unreliable; track team-level DORA metrics (lead time, change failure rate, rework) alongside OTel cost, rather than trusting perceived gains.

### Gaps
- No peer-reviewed study of multi-agent role-based teams' defect rates found; no 2026 full-text DORA verification.

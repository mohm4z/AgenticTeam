# Claude Code team setup with Codex as cross-model reviewer (state read 2026-12-10)

Scope note: an earlier note exists (`research_notes/Multi agent AI dev team/claude_code_mechanics.md`, read 2026-12-08). It already covers subagent frontmatter, skill frontmatter and locations, the hook event list, and the Codex config/AGENTS.md/sandbox tables. This file adds what it did not read in full: Anthropic's skill authoring page, the hooks guide and reference details (fail-closed, Stop caps, Windows), plugin/marketplace distribution and managed policy, CLAUDE.md/AGENTS.md layering, headless/`--bare`, worktrees, costs, `codex exec`/`codex review`, and the cross-model evidence. Doc pages were read live on 2026-12-10; Codex docs now live under learn.chatgpt.com (developers.openai.com redirects there).

## 1. Skills (SKILL.md): authoring guidance, triggering, testing, mistakes

### Takeaway
Anthropic's authoring page says: a third-person description that states what the skill does and when to use it, a SKILL.md body under 500 lines, one-level-deep references, bundled scripts that are run rather than read, and at least three evaluations written before the documentation, tested on Haiku, Sonnet and Opus. Claude Code adds a combined description cap of 1,536 characters (per the earlier note) against the API/standard cap of 1,024.

### Cited Findings
- `name`: max 64 characters, lowercase letters, digits and hyphens only, no XML tags, reserved words `anthropic` and `claude` not allowed. `description`: non-empty, max 1,024 characters, no XML tags — [Skill best practices](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices)
- Descriptions must be written in third person because they are injected into the system prompt; inconsistent point of view "can cause discovery problems". Good: "Processes Excel files and generates reports". Avoid "I can help you…" and "You can use this to…". Include key terms and both what the skill does and the triggers/contexts for when to use it — [best practices](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices)
- Keep the SKILL.md body under 500 lines; split into separate files as it approaches the limit; SKILL.md acts as a table of contents pointing to `FORMS.md`, `reference.md`, `examples.md`, `scripts/` which load only when needed — [best practices](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices)
- Core-quality checklist: file references one level deep, no time-sensitive information (put legacy material in an "old patterns" section), consistent terminology, concrete examples, clear workflow steps — [best practices](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices)
- Scripts: "solve, don't defer" (handle errors in the script instead of failing and leaving Claude to cope), no undocumented "voodoo constants", state clearly whether Claude should run the script or read it, run scripts for reliability and to save tokens, and use forward slashes in paths even on Windows — [best practices](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices)
- Anti-patterns named on the page: Windows-style paths, offering too many options (give a default plus an escape hatch), time-sensitive instructions — [best practices](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices)
- Evaluation-driven development: (1) run Claude on representative tasks without the skill and record failures, (2) build three scenarios for those gaps, (3) measure the baseline, (4) write minimal instructions, (5) iterate against the baseline. The page states there is "not currently a built-in way to run these evaluations" and you build your own. Checklist: at least three evaluations, tested with Haiku, Sonnet and Opus, real usage scenarios — [best practices](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices)
- Model sensitivity: Haiku asks "enough guidance?", Sonnet "clear and efficient?", Opus "avoids over-explaining?" — [best practices](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices)
- Recommended authoring loop: one Claude instance ("Claude A") helps design the skill and another ("Claude B") uses it on real tasks; observe B's behavior and refine — [best practices](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices)
- Claude Code specifics (frontmatter fields, `disable-model-invocation`, `context: fork`, 1,536-char listing cap, `/skill-doctor`, re-attachment after compaction at 5,000 tokens each) are in the earlier note, from [CC skills](https://code.claude.com/docs/en/skills); not re-verified today.
- In `claude -p` runs, user-invoked skills work by starting the prompt with `/skill-name`; skills from MCP servers are not supported — [Headless](https://code.claude.com/docs/en/headless)

### Inferences
- For a team, a skill's failure to trigger is a description problem first: write the trigger phrases a developer would actually type, in third person, and test with the three models the team actually runs.
- A skill that must always happen (verification, scope) is better enforced by a hook than by a description; skills are advisory.

### Gaps
- No Anthropic-measured trigger-rate figures found; the best-practices page gives no numeric trigger-accuracy target.
- The `plugin eval` and `/skill-doctor` features appear in the agent catalogue of this environment but their docs were not read.

## 2. Subagents: planner / coder / reviewer patterns

### Takeaway
Detailed frontmatter, nesting and memory rules are in the earlier note. New today: the costs page endorses delegating verbose work to subagents on a smaller model, and agent teams cost about 7x more tokens.

### Cited Findings
- Delegate high-volume operations (tests, docs fetching, log processing) to subagents so verbose output stays in the subagent context and only a summary returns; subagent requests still draw on usage, so choose a smaller model (`model: haiku`) or run every subagent on one model — [Costs](https://code.claude.com/docs/en/costs)
- Agent teams use roughly 7x more tokens than standard sessions when teammates run in plan mode, because each keeps its own context window — [Costs](https://code.claude.com/docs/en/costs)
- A `SubagentStop` hook receives `agent_id`, `agent_type`, `agent_transcript_path`, `last_assistant_message`, `stop_hook_active`; returning `decision: "block"` with a `reason` keeps the subagent running — [Hooks reference](https://code.claude.com/docs/en/hooks)
- Subagent frontmatter fields (tools, disallowedTools, model, effort, isolation: worktree, memory, hooks, maxTurns, nesting up to three layers) — see earlier note, from [sub-agents](https://code.claude.com/docs/en/sub-agents); not re-read today.

### Inferences
- A read-only reviewer subagent (tools limited to Read/Grep/Glob/Bash for git diff) on a different model than the coder is cheap to set up; its hook-based fail-closed scope is better than prompt text.
- The previously noted nesting change means older advice "subagents cannot spawn subagents" is stale.

### Gaps
- No quantified comparison of planner/coder/reviewer role splits versus a single agent found in Anthropic sources.

## 3. Hooks: enforcement, verification gates, pitfalls

### Takeaway
Hooks are the only deterministic enforcement. Fail-closed requires `exit 2` (or JSON deny) plus `"onFailure": "block"` (v2.1.295+); otherwise a crashing or missing hook script lets the action through. Stop hooks that block are capped at eight consecutive blocks unless raised.

### Cited Findings
- Exit 2 blocks with stderr message; exit 0 plus JSON gives structured control; choose one approach per hook. A PreToolUse exit 0 does not approve the call — it continues to the normal permission flow — [Hooks guide](https://code.claude.com/docs/en/hooks-guide)
- PreToolUse JSON must be nested: `{"hookSpecificOutput":{"hookEventName":"PreToolUse","permissionDecision":"deny","permissionDecisionReason":"…"}}`. Values: `deny`, `ask`, `allow` (and `defer` appears in ordering). Top-level `permissionDecision` is silently ignored; `claude --debug` logs `Hook JSON output had unrecognized keys` — [Hooks guide](https://code.claude.com/docs/en/hooks-guide)
- With `"allow"`, deny and ask rules, including enterprise managed deny lists, still apply — [Hooks guide](https://code.claude.com/docs/en/hooks-guide)
- Multiple PreToolUse hooks run in parallel; the most restrictive decision wins in the order deny, defer, ask, allow; a deny does not stop other hooks' side effects — [Hooks guide](https://code.claude.com/docs/en/hooks-guide)
- Fail-closed: on most events a failing or timed-out hook still lets the action proceed ("a policy hook with a wrong path or a crashing script then lets everything through"). Set `"onFailure": "block"` on `command`, `http` or `mcp_tool` hooks (v2.1.295+; `mcp_tool` v2.1.328+). Exit code 1 without valid JSON is non-blocking; to enforce policy use exit 2 — [Hooks reference](https://code.claude.com/docs/en/hooks)
- Example of the safe form: `"type":"command","command":"node","args":["${CLAUDE_PROJECT_DIR}/.claude/hooks/check-command.js"],"onFailure":"block"`; `args` selects exec form (no shell quoting) — [Hooks reference](https://code.claude.com/docs/en/hooks), [Hooks guide](https://code.claude.com/docs/en/hooks-guide)
- Windows: `shell` defaults to `"bash"` (Git Bash) or to `"powershell"` on Windows when Git Bash is not installed. Without Git Bash, a failed or timed-out PreToolUse/PermissionRequest/PreSkillShellCommand hook blocks the action with "only exit code 0 or 2 counts as this hook's verdict"; any other exit code counts as a failure even if it prints non-denying JSON — [Hooks reference](https://code.claude.com/docs/en/hooks)
- Shell profile output pitfall: Git Bash or `BASH_ENV` that sources `~/.bashrc` can print text before the JSON; output not starting with `{` is read as plain text and the decision is ignored with no error. Guard echoes with an interactive-shell test — [Hooks guide](https://code.claude.com/docs/en/hooks-guide)
- Stop hook cap: Claude Code overrides a Stop hook after it blocks eight times in a row with no tool call in between; check `stop_hook_active` and exit 0 when true; raise with `CLAUDE_CODE_STOP_HOOK_BLOCK_CAP` — [Hooks guide](https://code.claude.com/docs/en/hooks-guide)
- Prompt and agent hooks: `"ok": false` on Stop/SubagentStop feeds the `reason` back so Claude keeps working unless `"impossible": true`; on PreToolUse it denies and by default ends the turn (set `continueOnBlock: true` to return the reason to Claude). Agent hooks (multi-turn, up to 50 turns) are experimental. Default timeouts: command/http/mcp_tool 600 s, prompt 30 s, agent 60 s; UserPromptSubmit 30 s; SessionEnd 1.5 s — [Hooks guide](https://code.claude.com/docs/en/hooks-guide), [Hooks reference](https://code.claude.com/docs/en/hooks)
- The `if` field filters by permission-rule syntax (`Bash(git *)`); each subcommand of a compound command and commands in `$()` are checked. For Edit/Write, use two handlers (`Edit(*.ts)`, `Write(*.ts)`) — [Hooks guide](https://code.claude.com/docs/en/hooks-guide)
- `type: "http"` hooks POST the event JSON to an endpoint, enabling a shared team audit service; non-2xx or failed request is non-blocking unless `onFailure: "block"` — [Hooks guide](https://code.claude.com/docs/en/hooks-guide)
- UserPromptSubmit, UserPromptExpansion, SessionStart and PostModelSwitch hooks: exit-0 stdout is added to Claude's context as plain text — [Hooks guide](https://code.claude.com/docs/en/hooks-guide)
- The hook input has `last_assistant_message` on Stop/SubagentStop; the transcript file is written asynchronously and may lag, so do not read the final text from it — [Hooks reference](https://code.claude.com/docs/en/hooks)
- Bare mode skips hooks, including ones passed via `--settings` or a flag-loaded plugin — [Headless](https://code.claude.com/docs/en/headless)
- Anthropic ships a reference implementation: `examples/hooks/bash_command_validator_example.py` in anthropics/claude-code — [Hooks guide](https://code.claude.com/docs/en/hooks-guide)

### Inferences
- A scope-enforcing PreToolUse hook for a team should: parse `tool_input`, deny with exit 2 or JSON, set `onFailure: "block"`, use exec form (`command` + `args`) to avoid quoting problems on Windows, and be pushed through managed settings so developers cannot remove it.
- A "verify before finishing" Stop hook needs a `stop_hook_active` guard and a convergence plan under the eight-block cap.
- A hook matching `Bash` can be bypassed by effects through other tools (an Edit/Write tool call, an MCP tool); enforce scope on every write-capable tool or use `permissions.deny` plus sandbox in addition. This is an inference, not a documented statement.

### Gaps
- I did not read the "Security considerations" section of the hooks reference; no documented list of bypass routes was captured.
- Hook performance overhead (per-call latency) measurements: none found.

## 4. Plugins, marketplaces, managed settings, CLAUDE.md / AGENTS.md layering

### Takeaway
The team-standard path is a private git marketplace (`.claude-plugin/marketplace.json`) registered and force-enabled from managed settings via `extraKnownMarketplaces` and `enabledPlugins`, with `strictKnownMarketplaces` as an allowlist and `autoUpdate` set by policy. Versions change only when the `version` string changes (or per commit if omitted).

### Cited Findings
- A marketplace is a directory or repository with `.claude-plugin/marketplace.json`; it can be private and list many plugins. Teammates run `claude plugin marketplace add <owner>/<repo>`; `claude plugin validate` checks it — [Create a marketplace](https://code.claude.com/docs/en/plugins/create-marketplace)
- Plugin source types: relative path, `github` (`{"source":"github","repo":"org/plugin"}`), `git-subdir` (`url`, `path`), plus others — [Create a marketplace](https://code.claude.com/docs/en/plugins/create-marketplace)
- Keep the marketplace entry name equal to the plugin manifest name, otherwise installs by manifest name fail with "not found in marketplace". Official marketplace names such as `claude-plugins-official` are reserved — [Create a marketplace](https://code.claude.com/docs/en/plugins/create-marketplace)
- Local-directory marketplaces pick up edits at the next session or `/reload-plugins` without a version change; hosted installs use a cache — [Create a marketplace](https://code.claude.com/docs/en/plugins/create-marketplace)
- Versioning: bump `version` on each release — users stay on the cached copy until the string changes, and pushing commits without a bump delivers nothing; or omit `version` so users track commits. Do not set it in both `plugin.json` and the marketplace entry (plugin.json wins silently) — [Host and maintain](https://code.claude.com/docs/en/plugins/host-marketplace)
- Do not rename a plugin: `name` is used in `enabledPlugins` and `/plugin install`; use `displayName` for the label — [Host and maintain](https://code.claude.com/docs/en/plugins/host-marketplace)
- Private marketplaces: each user needs git read access with stored credentials; background auto-update uses the user's configured git credential helpers and never prompts; auto-update is off for a marketplace until a user or admin turns it on — [Host and maintain](https://code.claude.com/docs/en/plugins/host-marketplace), [Org plugins](https://code.claude.com/docs/en/plugins/org)
- Managed settings example (registers and force-enables): `extraKnownMarketplaces: { "your-marketplace": { "source": {"source":"github","repo":"your-org/your-marketplace"}, "autoUpdate": true } }`, `enabledPlugins: {"code-formatter@your-marketplace": true}`. Installed at the next session start; a user disabling it at their scope does not stop it loading; `false` in managed `enabledPlugins` blocks a plugin at every scope — [Org plugins](https://code.claude.com/docs/en/plugins/org)
- Allowlist example: `strictKnownMarketplaces` with `{ "source":"github","repo":"anthropics/claude-plugins-official" }`, `{ "source":"github","repo":"your-org/*" }`, `{ "source":"skills-dir" }`, plus `"disableSideloadFlags": true` to reject `--plugin-dir`; adding another source fails with "is blocked by enterprise policy". Aliases `allowedMarketplaces`/`additionalMarketplaces` need v2.1.232+; `blockedMarketplaces` is checked before the allowlist — [Org plugins](https://code.claude.com/docs/en/plugins/org)
- Update policy: managed `autoUpdate` true/false prevents the user's toggle; `DISABLE_AUTOUPDATER=1` in managed `env` turns off updates fleet-wide (and Claude Code's own); add `FORCE_AUTOUPDATE_PLUGINS=1` to keep plugin updates; per-group release channels are mentioned — [Org plugins](https://code.claude.com/docs/en/plugins/org)
- Settings precedence: managed (nothing overrides), command line `--settings`, project local, shared project, user. Managed delivery: server-managed settings from the admin console, MDM/OS policy, or `managed-settings.json` in a system directory. `permissions.allow` merges across scopes unless `allowManagedPermissionRulesOnly` is set — [Settings](https://code.claude.com/docs/en/settings)
- Settings files are strict JSON (a comment or trailing comma is an error); `$schema` is `https://json.schemastore.org/claude-code-settings.json`. In `-p` runs broken files are skipped with a stderr list; `claude doctor` shows what was dropped. Example deny: `"Read(./.env)"`, `"Read(./.env.*)"` — [Settings](https://code.claude.com/docs/en/settings)
- CLAUDE.md layering: managed policy file (`C:\Program Files\ClaudeCode\CLAUDE.md` on Windows, `/etc/claude-code/CLAUDE.md` Linux/WSL, `/Library/Application Support/ClaudeCode/CLAUDE.md` macOS) cannot be excluded by `claudeMdExcludes`; it is guidance only, rules must be enforced via managed settings such as `permissions.deny`. User `~/.claude/CLAUDE.md`; project `./CLAUDE.md` or `./.claude/CLAUDE.md` — [Memory](https://code.claude.com/docs/en/memory)
- Size guidance: target under 200 lines per CLAUDE.md; longer files cost context and reduce adherence; `@path` imports organize but do not save context; files over 4 MiB are skipped — [Memory](https://code.claude.com/docs/en/memory)
- `.claude/rules/*.md` are discovered recursively; `paths` frontmatter (globs) is the only field read; a path-scoped rule loads when Claude reads a matching file — [Memory](https://code.claude.com/docs/en/memory)
- AGENTS.md: since v2.1.277 Claude Code reads `AGENTS.md` directly only when no `CLAUDE.md`/`CLAUDE.local.md` exists in or above the working directory; with both, only CLAUDE.md is read; a `CLAUDE.md` containing `@AGENTS.md` includes it once. AGENTS.md read via the setting does not fire InstructionsLoaded hooks — [Memory](https://code.claude.com/docs/en/memory)

### Inferences
- With Codex as second reviewer, one shared `AGENTS.md` imported from `CLAUDE.md` with `@AGENTS.md` keeps both tools on the same conventions without drift; the Codex AGENTS.md size cap (32 KiB default, earlier note) is the tighter limit.
- Plugin versioning for a sprint team: choose bump-per-release for controlled rollout, or omit `version` for continuous tracking; do not mix.

### Gaps
- Managed `permissions` option names beyond `allowManagedPermissionRulesOnly` (for example `allowManagedHooksOnly`, `disableBypassPermissionsMode`) did not appear in the chunks searched; not confirmed.
- The `settings-example` team/organization files were not read.

## 5. Headless / CI, worktrees, cost and usage controls

### Takeaway
`claude -p` with `--bare` is the recommended scripted mode (loads no hooks, auto memory or CLAUDE.md, and will become the default for `-p`); pin it deliberately because it disables hook-based guardrails. Average enterprise cost is about $13 per developer per active day.

### Cited Findings
- Output formats `text`, `json`, `stream-json`; `--json-schema` returns `structured_output` (check the field exists before use); `format` keywords are annotations only — [Headless](https://code.claude.com/docs/en/headless)
- `--bare`: starts without hooks, auto memory and CLAUDE.md; hooks passed through `--settings` or a flag-loaded plugin still do not run; context is loaded explicitly with `--append-system-prompt(-file)`, `--settings`, `--mcp-config`, `--agents`, `--plugin-dir`/`--plugin-url`. Before v2.1.286 its limits held only partly. It "will become the default for `-p` in a future release" — [Headless](https://code.claude.com/docs/en/headless)
- Permissions in `-p`: `--allowedTools "Bash(git diff *),Read"` uses permission-rule syntax; the space before `*` matters (`Bash(git diff*)` also matches `git diff-index`). From v2.1.302, `claude -p` starts in Manual mode when nothing sets a permission mode, so a call needing approval is denied unless a PermissionRequest hook or `--permission-prompt-tool` answers; `--permission-mode auto|dontAsk|acceptEdits` sets a baseline — [Headless](https://code.claude.com/docs/en/headless)
- `claude -p --worktree` proceeds without the trust dialog — [Worktrees](https://code.claude.com/docs/en/worktrees)
- Worktrees: `claude --worktree <name>` (or `-w`) creates `.claude/worktrees/<name>/` on branch `worktree-<name>`, branched from the default branch, tracked files only; add `.claude/worktrees/` to `.gitignore`; `.worktreeinclude` (gitignore syntax) copies matching gitignored files such as `.env`; resume with `claude --worktree <name> --resume <session-id>`; `WorktreeCreate`/`WorktreeRemove` hooks replace git logic; subagent worktrees are swept after `cleanupPeriodDays` and locked while in use — [Worktrees](https://code.claude.com/docs/en/worktrees)
- Path-scoped rules load for a sibling worktree only if Claude Code starts in that worktree — [Memory](https://code.claude.com/docs/en/memory)
- Cost: enterprise average around $13 per developer per active day, $150–250 per developer per month, below $30 per active day for 90% of users — [Costs](https://code.claude.com/docs/en/costs)
- Controls: Teams/Enterprise spend limits in admin settings; Console API orgs use workspace spend limits; Bedrock/Vertex/Foundry use the cloud's budgets; OpenTelemetry export works everywhere; a self-hosted Claude apps gateway gives per-user spend limits — [Costs](https://code.claude.com/docs/en/costs)
- Per-user rate-limit recommendations: 1–5 users 200k–300k TPM; 5–20 users 100k–150k; 20–50 users 50k–75k; 50–100 users 25k–35k; 100–500 users 15k–20k; 500+ users 10k–15k — [Costs](https://code.claude.com/docs/en/costs)
- Models and effort: start with Opus for complex work, Sonnet for lighter well-scoped tasks, `model: haiku` for simple subagent tasks; lower effort with `/effort`; thinking cannot be turned off on Opus 5.5, Sonnet 5.5, Haiku 5.5 or the Fable models — [Costs](https://code.claude.com/docs/en/costs)

### Inferences
- A CI review job that needs the team's guardrail hooks must not use `--bare`; one that does not should pass `--bare` explicitly and `--allowedTools` narrowly.

### Gaps
- Azure Pipelines specifics: no official Anthropic doc found (consistent with the earlier note); `--max-turns` / `--max-budget-usd` queries returned no confirming chunk, treat as unconfirmed.
- GitHub Actions `claude-code-action` details were not captured.

## 6. Codex CLI as second reviewer, and evidence for cross-model review

### Takeaway
`codex exec` is read-only by default and `codex review` takes exactly one target (`--uncommitted`, `--base`, `--commit`, or a custom prompt). Evidence that a different model finds more defects is real but mixed: one vendor benchmark and one preprint support cross-model review; a controlled study shows the gain is asymmetric and that a same-model fresh-session review is not significantly worse.

### Cited Findings
- `codex exec` runs in a read-only sandbox by default; allow edits with `--sandbox workspace-write`; `--full-auto` is no longer supported; `danger-full-access` only in an isolated runner — [Codex non-interactive mode](https://learn.chatgpt.com/docs/non-interactive-mode.md)
- `--json` makes stdout JSONL (events `thread.started`, `turn.completed` with usage, `item.*`); `-o/--output-last-message <path>` writes the final message to a file; a prompt is required with `--output-schema`, `--output-last-message` or `--ephemeral`; `codex exec -` reads the prompt from stdin; `codex exec resume --last "…"` continues a session — [Codex non-interactive mode](https://learn.chatgpt.com/docs/non-interactive-mode.md), [Codex command reference](https://learn.chatgpt.com/docs/developer-commands.md?surface=cli)
- `codex review` runs non-interactively; `--uncommitted`, `--base`, `--commit` and a custom PROMPT conflict with one another; `--title` only with `--commit` — [Codex command reference](https://learn.chatgpt.com/docs/developer-commands.md?surface=cli)
- A third-party CI script uses `codex exec --sandbox read-only review --base "origin/${BASE_REF}" --ephemeral --output-last-message` and notes that the current CLI rejects `review --base` combined with a prompt — described in a web-search result of [vik codex-pr-review.sh](https://docs.rs/crate/vik/0.1.1/source/.github/scripts/codex-pr-review.sh); the script itself was not opened (secondary).
- Credentials: do not set `CODEX_API_KEY`/`OPENAI_API_KEY` as a job-level variable in workflows that run repository-controlled code; set it only for the Codex invocation; `CODEX_API_KEY` works with `exec` and `review`; the Codex GitHub Action is recommended for Actions; a ChatGPT-managed `~/.codex/auth.json` is not for public repositories — [Codex non-interactive mode](https://learn.chatgpt.com/docs/non-interactive-mode.md)
- `codex exec --worktree` creates a managed worktree; not combinable with `resume`, `review`, `--ephemeral` — [Codex command reference](https://learn.chatgpt.com/docs/developer-commands.md?surface=cli)
- AGENTS.md precedence, sandbox, approval, hooks and skills tables for Codex: earlier note, from Codex config docs; not re-read.
- Greptile (vendor blog, 500 PRs authored by Claude Code and 500 by Codex, ground truth from ~1,500 bug comments, each model's `/review` run 3 times, LLM-as-judge matching): the chart shows P0/P1 recall values between about 50% and 62% (labels not unambiguously mappable from the extracted text); the stated conclusion is that both models find more high-severity bugs in the other model's code than in their own, and GPT searches depth-first while Opus goes breadth-first — [Greptile "model inversion"](https://www.greptile.com/blog/model-inversion)
- Preprint (Xu et al., arXiv 2607.21656, 22 Jul 2026, 116 LiveCodeBench problems, reviewer cannot run code): Claude Opus 4.7 reviewing Codex GPT-5.5 drafts raised pass rate 71.6% to 89.7%; Codex self-review reached 84.5%; Codex GPT-5.5 reviewing Claude drafts dropped 91.4% to 82.8%; Claude self-review left 91.4% unchanged. Conclusion: the useful pairing is asymmetric; the review gain is bounded by the reviewer's relative capability — [arXiv 2607.21656](https://arxiv.org/html/2607.21656v1)
- Controlled study (Song, arXiv 2610.01471 v2, Oct 2026, 30 artifacts, 150 planted errors, 900 review sessions, three reviewer models from two developers): top-tier cross-model review not significantly different in F1 from a same-model review in a fresh session; the two find partly different errors (Jaccard 41.2%); at two review calls, one same-model plus one cross-model review reached 56.7% coverage versus 42.7% for two same-model reviews; same-model better on code (F1 40.7% vs 37.2%), cross-model better on documents (42.1% vs 24.5%); lightweight cross-model reviewers gave no advantage — [arXiv 2610.01471](https://arxiv.org/html/2610.01471v2)
- A search summary cites a June 2026 Zenodo case study with 56.5% of confirmed code defects found by exactly one model and no model above about 64% recall — reported by the search tool only; I did not open the PDF — [Zenodo LLM Code Reviews](https://zenodo.org/records/20519585/files/LLM_Code_Reviews.pdf) (unverified)

### Inferences
- Pairing a Claude-written change with a Codex review, and keeping one same-model fresh-session review, matches the most defensible reading of the data: models have partly different blind spots, so the union of reviews beats a repeat of one reviewer, but a weaker reviewer can lower results.
- Codex's `read-only` default and `--ephemeral` make it safe as a reviewer that cannot modify the tree; combine with `--output-last-message` to capture findings for the lead.

### Gaps
- The Greptile page's recall figure labels could not be mapped unambiguously to values from the extracted text; only the qualitative conclusion is relied on.
- The preprints are non-peer-reviewed, single-author or single-team, on LiveCodeBench tasks or planted errors, not real PR defects; no independent replication found. The Greptile numbers are vendor-produced.
- No evidence found on cross-model "debate" (multi-round argument) specifically, only single-pass review.
- Exact flags tables for `codex exec`/`codex review` were rendered as interactive components and not captured; only prose mentions are cited.

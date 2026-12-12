# Claude Code extension mechanics for team role agents (state read 2026-12-08)

All facts were read from the live docs on 2026-12-08. Version gates ("v2.1.x+") are quoted as the docs state them. Where a source is not an Anthropic or OpenAI doc, it is marked. Base for Claude docs: https://code.claude.com/docs/en/ (abbreviated CC/ below). Codex docs now redirect to https://learn.chatgpt.com/docs/ (abbreviated CX/).

## 1. Subagents (CC/sub-agents)

Source: https://code.claude.com/docs/en/sub-agents

**Locations and priority** (same name: higher wins):
1. Managed settings (org-wide)
2. `--agents` CLI flag (JSON, session only)
3. `.claude/agents/` (project)
4. `~/.claude/agents/` (user)
5. Plugin `agents/` directory (lowest)

**File format**: Markdown with YAML frontmatter. The body is the system prompt. Only `name` and `description` are required. Unknown fields are silently ignored. Field names are camelCase and must match exactly.

**Frontmatter fields**:

| Field | Notes |
|---|---|
| `name`, `description` | Required. Description drives automatic delegation. "use proactively" in it encourages delegation. |
| `tools` | Allowlist. Supports `mcp__server__*`. `Agent(worker, researcher)` restricts spawnable types, but only for an agent run as main thread via `claude --agent`. |
| `disallowedTools` | Applied first, then `tools` is resolved against what is left. |
| `model` | `sonnet`, `opus`, `haiku`, `fable`, a full model ID (e.g. `claude-opus-5-5`), or `inherit`. If omitted, the subagent model order applies. |
| `permissionMode` | `default`, `acceptEdits`, `auto`, `dontAsk`, `bypassPermissions`, `plan`, or `manual` (alias of default). Ignored for plugin subagents. If the parent is in bypassPermissions, acceptEdits or auto, the parent's mode wins. |
| `maxTurns` | At the limit, output is returned marked partial and can be resumed (v2.1.246+). |
| `skills` | Preloads the full skill content into the subagent at startup. Not inherited from the parent otherwise. |
| `mcpServers` | Names or inline definitions. Ignored for plugin subagents. |
| `hooks` | Scoped to the subagent's lifetime. A `Stop` hook is converted to `SubagentStop`. Ignored for plugin subagents. |
| `memory` | `user`, `project` or `local`. See memory below. |
| `effort` | Effort level for the subagent. |
| `background` | Run in the background. |
| `isolation` | `worktree` gives an isolated git worktree. |
| `initialPrompt` | First prompt when used as a session agent. |
| `omitClaudeMd` | Skip CLAUDE.md files. |
| `autoCompactWindow` | >=100000 tokens (v2.1.296+). |
| `color` | UI colour. Ignored in `--agents` JSON. |
| `experimental.cacheTtl` | `1h` (v2.1.248+). |

**Persistent memory scopes**:
- `user`: `~/.claude/agent-memory/<name>/`
- `project`: `.claude/agent-memory/<name>/` (shareable via git)
- `local`: `.claude/agent-memory-local/<name>/`
- The first 200 lines or 25 KB of that directory's `MEMORY.md` is injected.
- Read, Write and Edit tools are auto-added.
- It does nothing if auto memory is disabled.

**Invocation**:
- Automatic delegation by description.
- Natural-language naming.
- `@"name (agent)"` or `@agent-<name>` mention.
- Session-wide via `claude --agent <name>` or the `agent` setting.
- Plugin agents are namespaced `plugin:agent`.

**Isolation**:
- A subagent gets its own context window.
- The result comes back to the parent as a summary.
- Explore and Plan skip CLAUDE.md and the git status snapshot.
- Subagents get CLAUDE.md unless `omitClaudeMd` is set.
- Built-ins: Explore, Plan, general-purpose.
- `/tasks` shows each subagent's model and effort.

**Nesting (changed from the old "subagents cannot spawn subagents")**:
- By default a subagent CAN spawn subagents, up to three layers below the main conversation.
- At the depth limit, `Agent` is withheld from every subagent except a fork.
- A nested subagent's model defaults to its parent's.
- Listing `Agent` in a subagent's `tools` enables nesting. Any type list in parentheses is ignored there.
- The old rule "subagents cannot spawn subagents" is now outdated. Treat older blog posts that state it as stale.

**Limits**:
- Combined subagent descriptions over 15,000 tokens give a startup warning.
- Background subagents run with a smaller built-in tool set and surface permission prompts in the main session.
- `claude plugin validate <dir>` checks that agent frontmatter parses.
- The Task tool was renamed Agent in v2.1.63. `Task(...)` still works as an alias.

## 2. Skills (CC/skills)

Source: https://code.claude.com/docs/en/skills. Open standard: https://agentskills.io/

**Locations** (precedence: enterprise > personal > project):
- Enterprise: inside the managed settings directory, `.claude/skills/`.
- Personal: `~/.claude/skills/<name>/SKILL.md`.
- Project: `.claude/skills/<name>/SKILL.md`.
- Plugin: `skills/`, namespaced `/plugin:skill`.
- Added directories via `--add-dir` are namespaced `/dirname:skill` (v2.1.309+).
- Legacy `.claude/commands/x.md` still works and gives `/x`, but skills are recommended.
- Commands and skills have merged. A command file accepts the same frontmatter except `name` and `paths`.
- `~/.claude/skills/synced/` is reserved.
- A skill dir can be a symlink.

**Frontmatter** (all optional, `description` recommended):

| Field | Notes |
|---|---|
| `name` | Must be a clean string (no control, RTL or `<>` characters). |
| `description` | Combined with `when_to_use`, truncated at **1,536 chars** in the listing. Configurable via `skillListingMaxDescChars`. |
| `when_to_use` | Appended to description. The only underscore field. |
| `argument-hint` | Autocomplete hint. |
| `disable-model-invocation` | `true` makes it manual-only, and it is not preloaded into subagents. |
| `user-invocable` | `false` hides it from the `/` menu. |
| `allowed-tools` | Pre-approves tools while the skill is active. Space-separated, comma-separated or a YAML list. |
| `model`, `effort` | Per-turn overrides. With `context: fork`, they apply to the subagent. |
| `context: fork` + `agent: <type>` | Runs the skill in an isolated subagent. It has no conversation history. `agent` can be Explore, Plan, general-purpose or a custom agent. |
| `hooks` | Skill-scoped hooks. |
| `paths` | Globs for conditional activation. |
| `shell` | Shell setting for injected commands. |

**Standard-only fields** (needed for claude.ai upload and the Skills API): `name`, `description`, `license`, `compatibility`, `metadata`, `allowed-tools`. Other fields make packaging fail with a hard error.

**Progressive disclosure**:
- The listing always contains every skill name.
- Descriptions are budgeted at about 1% of the context window. Least-used skills lose their descriptions first.
- The body of `SKILL.md` loads on invocation. Keep it under 500 lines.
- Supporting files (`reference.md`, `scripts/`) load on demand. Scripts are executed, not read.
- After compaction, the latest invocation of each skill is re-attached: first 5,000 tokens each, 25,000 tokens combined.
- `/doctor` and `/skill-doctor` show the listing cost.

**Differences**:
- Skill: instructions loaded into the same context, auto or manual.
- Subagent: separate context and tools.
- Skill with `context: fork`: a subagent that takes the skill as its task.

**Anthropic guidance** (https://www.anthropic.com/research/equipping-agents-for-the-real-world-with-agent-skills):
- Three levels: metadata (name and description in the system prompt at startup), the `SKILL.md` body, then linked files.
- Split large `SKILL.md` files into separate files.
- Skills can bundle deterministic scripts.
- Iterate by watching real runs. The name and description matter most.
- Install skills only from trusted sources and audit bundled code.
- The authoring best practices page is https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices (linked from the CC skills page; not read in full).

## 3. Hooks (CC/hooks)

Source: https://code.claude.com/docs/en/hooks. Guide: https://code.claude.com/docs/en/hooks-guide

**Config locations** (all use the same schema):
- `~/.claude/settings.json`
- `.claude/settings.json`
- `.claude/settings.local.json`
- Managed policy
- Plugin `hooks/hooks.json`
- Skill frontmatter (removed on /clear or leaving the conversation)
- Subagent frontmatter (only while that subagent runs)

**Events seen in the docs** (the list is long and still growing):
- Session: `SessionStart`, `Setup`, `SessionEnd`, `InstructionsLoaded`, `ConfigChange`, `CwdChanged`, `DirectoryAdded`, `FileChanged`
- Per turn: `UserPromptSubmit`, `UserPromptExpansion`, `Stop`, `StopFailure`
- Tool: `PreToolUse`, `PermissionRequest`, `PermissionDenied`, `PostToolUse`, `PostToolUseFailure`, `PostToolBatch`
- Misc: `Notification`, `MessageDisplay`, `PreModelSwitch`, `PostModelSwitch`, `PreSkillShellCommand`
- Subagent and team: `SubagentStart`, `SubagentStop`, `TaskCreated`, `TaskCompleted`, `TeammateIdle`
- Compaction: `PreCompact`, `PostCompact`
- Worktree: `WorktreeCreate` (replaces default git behavior)
- MCP: `Elicitation`, `ElicitationResult`

**Handler types**:
- `command`: stdin JSON, runs a shell command.
- `http`: POST. Has `headers`, `allowedEnvVars`, `onFailure`, and org allowlists `allowedHttpHookUrls` and `httpHookAllowedEnvVars`.
- `mcp_tool`: skipped for `SessionStart` and `Setup`, because MCP is not up yet.
- `prompt`: single-turn LLM. Returns `{"ok":bool,"reason":...}`. Default timeout 30 s.
- `agent`: multi-turn verifier with tools. **Experimental.** Default 60 s.
- Prompt and agent hooks are supported on only some events. `PermissionRequest` supports prompt but not agent.

**Timeouts**:
- Default 600 s for command, http and mcp_tool.
- `UserPromptSubmit` defaults to 30 s.
- `SessionEnd` has a 1.5 s overall budget. It is raised by per-hook `timeout` up to 60 s, or by `CLAUDE_CODE_SESSIONEND_HOOKS_TIMEOUT_MS`.
- A timed-out PreToolUse hook does NOT block. Use `onFailure: "block"` (v2.1.295+) for a fail-closed gate.

**Matchers**:
- `*`, empty or omitted matches all.
- Letters, digits, `_`, `-`, `,` and `|` only: an exact name or list. Example: `Edit|Write`.
- Any other character: a JavaScript regex, unanchored.
- MCP tools are `mcp__<server>__<tool>`.
- `SubagentStart` and `SubagentStop` match the agent type.
- `Notification` matches the notification type.
- `PreCompact` and `PostCompact` match `manual` or `auto`.
- `ConfigChange` matches the settings source (`user_settings`, `project_settings`, `local_settings`, `policy_settings`, `skills`).
- A `Bash` matcher also covers Monitor commands.

**Exit codes**:
- 0: success. stdout is parsed as JSON for control.
- 2: block, and stderr is fed back.
- Other: a non-blocking error.
- Choose one approach per hook: exit codes alone, or exit 0 plus JSON.

**Exit 2 behavior per event**:
- Blocks: `PreToolUse`, `UserPromptSubmit`, `UserPromptExpansion`, `PreSkillShellCommand`, `Stop` (forces continue), `SubagentStop`, `TeammateIdle`, `TaskCreated`, `TaskCompleted`, `ConfigChange` (except policy), `PostToolBatch`.
- Cannot block (stderr shown only): `PostToolUse`, `PostToolUseFailure`, `Notification`, `SubagentStart`, `SessionStart`, `SessionEnd`, `Setup`, `PermissionDenied`, `StopFailure`.

**JSON decisions**:
- `PreToolUse`: `hookSpecificOutput.permissionDecision` is `allow`, `deny`, `ask` or `defer`. Also `permissionDecisionReason`, `updatedInput` and `additionalContext`. The old top-level `decision` and `reason` are deprecated for this event. Precedence among hooks: deny > defer > ask > allow.
- `PermissionRequest`: decision `behavior` is allow or deny, with `updatedInput`, `updatedPermissions`, `message`, `interrupt`.
- `PostToolUse`: `updatedToolOutput`.
- `Stop` and `SubagentStop`: `decision:"block"` with `reason`, or `hookSpecificOutput.additionalContext`.
- `UserPromptSubmit`: can only inject `additionalContext`, not rewrite the prompt.
- `SubagentStart`: can inject `additionalContext` into the subagent but cannot block.

**Admin locks**:
- `strictPluginOnlyCustomization` (true, or an array naming which of skills, agents, hooks and MCP servers) blocks user and project hooks.
- `allowManagedHooksOnly`.

**Team uses** (docs and best-practices examples):
- Format on edit: `PostToolUse` with matcher `Edit|Write` running prettier.
- Block protected paths such as `migrations/`: `PreToolUse` with exit 2.
- Run tests or checks before stopping: a `Stop` hook with `additionalContext` or a block.
- CC/best-practices: "If something has to happen every time, make it a hook, a deny rule, or a managed setting. CLAUDE.md is for guidelines." (https://code.claude.com/docs/en/best-practices)
- Use `command`, `http` or `mcp_tool` hooks for real enforcement, because prompt and agent hooks are non-deterministic.
- The "block push to main" and "block secrets" patterns are not shown verbatim in the pages read. They are standard `PreToolUse` Bash-matcher exit-2 hooks. They can also be done with `permissions.deny` such as `Bash(git push *)`.

## 4. Plugins and marketplaces

Sources:
- https://code.claude.com/docs/en/plugins/manifest-reference
- https://code.claude.com/docs/en/plugins/marketplace-reference
- https://code.claude.com/docs/en/plugins/create-marketplace
- https://code.claude.com/docs/en/plugins/host-marketplace
- https://code.claude.com/docs/en/plugins/org

**Plugin layout**:
- Manifest `.claude-plugin/plugin.json`. It is optional, and only `name` is required if present.
- Everything else sits at the plugin root (not inside `.claude-plugin/`):
  - `skills/<name>/SKILL.md`
  - `commands/` (legacy; prefer skills)
  - `agents/*.md`
  - `hooks/hooks.json`
  - `.mcp.json`
  - `.lsp.json`
  - `output-styles/`
  - `workflows/`
  - `themes/`
  - `monitors/monitors.json`
- Manifest keys include `version` (not checked as semver; setting it pins), `dependencies` (names or `{name, marketplace, version}`), `userConfig`, `channels`, and component path overrides.
- Variables: `${CLAUDE_PLUGIN_ROOT}`, `${CLAUDE_PLUGIN_DATA}` (persists across updates), `${CLAUDE_PROJECT_DIR}`, `${user_config.KEY}`.
- Plugin subagents ignore `hooks`, `mcpServers` and `permissionMode` frontmatter.

**marketplace.json** (`.claude-plugin/marketplace.json`):
- Required: `name`, `owner`, `plugins[]`.
- Entry fields: `name`, `source`, `description`, `version`, `strict`, `displayName`, `defaultEnabled`, `engines`, `renames`, plus the component fields.
- The entry name is the install id `plugin@marketplace`.
- A user cannot register two marketplaces with the same name.
- Plugin `source` types:
  - Relative path (no `..`).
  - `github` (`repo`, `ref`, `sha`).
  - `url` (`ref`, `sha`).
  - `git-subdir` (`url`, `path`, `ref`, `sha`).
  - `archive`.
  - `npm`.
  - `command`.
- Marketplace source types: `github`, `git`, `url`, `file`, `directory`, `settings`. An `npm` marketplace source is "not yet implemented".
- Marketplace repos can be private. Git credentials follow the user's git setup. No token field exists in marketplace.json.
- No audience field exists: everyone who adds the marketplace sees the whole catalog. Host separate marketplaces per audience.
- No deprecation state exists (use `renames` and removal).

**Pinning and versions**:
- `ref` (branch or tag) and `sha` (commit) on a plugin source pin the code.
- Users add a marketplace at a ref with `owner/repo#stable`.
- Users get new code only when the computed version changes.
  - If `version` is set, bump it on each release. Pushing commits without bumping it leaves users on the cached copy.
  - If `version` is omitted, the commit SHA is the version.
  - Do not set `version` in both plugin.json and the entry. plugin.json wins silently.
- Release channels are two marketplaces with different refs.
- Dependency ranges resolve against `<plugin>--v<version>` git tags.
- Fleet auto-update: set `autoUpdate` on a managed `extraKnownMarketplaces` entry. `DISABLE_AUTOUPDATER` in the managed `env` turns it off. `FORCE_AUTOUPDATE_PLUGINS=1` keeps plugin updates when Claude's own updates are off.

**Team enforcement via settings**:
- Repo `.claude/settings.json`:
  ```json
  {"extraKnownMarketplaces":{"team-mp":{"source":{"source":"github","repo":"org/mp"}}},
   "enabledPlugins":{"tool@team-mp":true}}
  ```
- `extraKnownMarketplaces` is applied only in a trusted folder. The user accepts the workspace trust dialog.
- In `-p` runs it applies only if trust was already accepted interactively, or `hasTrustDialogAccepted` is set in `~/.claude.json`.
- `enabledPlugins` applies at session start.
- Managed settings (org): the same two keys force-install on every machine. Users cannot disable them, because managed settings outrank every scope. `enabledPlugins: {"x@mp": false}` blocks a plugin everywhere.
- `strictKnownMarketplaces` is an allowlist (`[]` blocks all, including the official marketplace). `blockedMarketplaces` is a blocklist, checked first. They match the marketplace source, not individual entries.
- `disableSideloadFlags` stops local-directory and URL loading.
- `syncClaudeAiPlugins: false` stops claude.ai plugins syncing.
- `strictPluginOnlyCustomization` limits skills, agents, hooks and MCP servers to plugins and managed sources.

**Validation and testing**:
- `claude plugin validate <path>`.
- `/reload-plugins`.
- `claude plugin eval` (delegation tests) per https://code.claude.com/docs/en/plugin-evals.

## 5. MCP (CC/mcp)

Source: https://code.claude.com/docs/en/mcp

**Scopes**:
- Local: default, private, stored in `~/.claude.json` under the project path.
- Project: `.mcp.json` at the repo root, shared via git. Interactive sessions ask approval. `-p` and SDK runs load project servers WITHOUT a prompt.
- User: `~/.claude.json`, all projects.
- Managed: `managed-mcp.json` or the `managedMcpServers` key. Allow and deny via `allowedMcpServers` and `allowManagedMcpServersOnly`.

**Settings that matter**:
- `enableAllProjectMcpServers` and `enabledMcpjsonServers` committed to a project file are ignored in an untrusted folder.
- Tool search defers tool definitions. Only names and server instructions load at start. There is no fixed per-server tool cap.
- Server instructions and upfront tool descriptions are cut at 4,096 chars. Tool-search descriptions are cut at 16,384 chars (`CLAUDE_CODE_MAX_MCP_DESCRIPTION_LENGTH`, v2.1.280+).
- Text results over 50,000 chars are saved to a file. A tool can raise this with `_meta["anthropic/maxResultSizeChars"]` up to 500,000. `MAX_MCP_OUTPUT_TOKENS` sets the token limit.
- Permission and hook names use `mcp__server__tool`. Subagents scope servers via `mcpServers`.

## 6. CLAUDE.md, rules, AGENTS.md (CC/memory)

Source: https://code.claude.com/docs/en/memory

**Instruction files**:
- Managed: `/Library/Application Support/ClaudeCode/CLAUDE.md` (macOS), `/etc/claude-code/CLAUDE.md` (Linux and WSL), `C:\Program Files\ClaudeCode\CLAUDE.md` (Windows).
- User: `~/.claude/CLAUDE.md`.
- Project: `./CLAUDE.md` or `./.claude/CLAUDE.md`.
- Personal per-project: `CLAUDE.local.md` (gitignore it).
- Files in ancestor directories load at launch. Subdirectory files load on demand.
- Project-root CLAUDE.md is re-read after `/compact`.

**Imports and exclusions**:
- `@path` imports: relative to the importing file, recursive to a maximum depth of 4 hops. Spaces need a backslash. Code spans and fences are skipped. Imports do not reduce context cost.
- `claudeMdExcludes` globs work at any settings layer, except managed CLAUDE.md.
- Files over 4 MiB are skipped.

**Size guidance**: "target under 200 lines per CLAUDE.md file. Longer files consume more context and reduce adherence." Move partial-scope instructions into path-scoped rules.

**Rules**:
- `.claude/rules/*.md`, discovered recursively. Also `~/.claude/rules/` for user level.
- The only frontmatter field is `paths` (a glob list or comma string). Rules without `paths` load at launch like CLAUDE.md. Rules with `paths` load on demand when matching files are used.
- Symlinks are supported. A target outside the working directory needs an external-import approval.

**Best-practices notes** (https://code.claude.com/docs/en/best-practices): prune CLAUDE.md. If a line is ignored, either the file is too long or the rule belongs in a hook.

**AGENTS.md interop**:
- Claude Code (v2.1.277+) reads AGENTS.md directly ONLY when no CLAUDE.md or CLAUDE.local.md exists in or above the working directory. Otherwise only CLAUDE.md files are read.
- `~/.claude/CLAUDE.md`, managed CLAUDE.md and `.claude/rules/` do not count for that check.
- The safe bridge is a CLAUDE.md containing `@AGENTS.md`.
- A "Project instructions" setting changes this default.
- `InstructionsLoaded` hooks do not fire for an AGENTS.md read directly.

**Auto memory**: Claude writes `~/.claude/projects/<project>/memory/MEMORY.md` plus topic files. The first 200 lines or 25 KB load at session start. It is machine-local and shared across worktrees of one repo. `autoMemoryEnabled` and `autoMemoryDirectory` control it.

## 7. Settings, permissions, sandbox

**Settings scopes and precedence** (https://code.claude.com/docs/en/settings, high to low):
- Managed
- `--settings`
- `.claude/settings.local.json`
- `.claude/settings.json`
- `~/.claude/settings.json`

Arrays such as permissions merge across levels. Settings files are strict JSON. The schema is https://json.schemastore.org/claude-code-settings.json. `permissions.defaultMode` values `auto` and `bypassPermissions` do not take effect from project or local files.

**Managed delivery** (https://code.claude.com/docs/en/managed-settings):
- File `managed-settings.json` plus `managed-settings.d/*.json` (merged alphabetically).
- File paths: `/Library/Application Support/ClaudeCode/` (macOS), `/etc/claude-code/` (Linux and WSL), `C:\Program Files\ClaudeCode\` (Windows; the legacy ProgramData path is not read).
- Other mechanisms: MDM (plist or registry), server-managed settings in the claude.ai admin console (Owner role), and a `policyHelper` executable.
- By default only the first source that delivers a key applies (server, then MDM, then file). `managedSourcesBehavior: "merge"` changes that.
- Managed-only lock keys: `allowManagedPermissionRulesOnly`, `allowManagedHooksOnly`, `allowManagedMcpServersOnly`, `strictKnownMarketplaces`, `blockedMarketplaces`, `strictPluginOnlyCustomization`, `sandbox.network.allowManagedDomainsOnly`, `sandbox.filesystem.allowManagedReadPathsOnly`, `disableBypassPermissionsMode`.
- Verify with `/status`, which shows the `Setting sources` line.
- Example policy repo: https://github.com/anthropics/claude-code/tree/main/examples

**Permissions** (https://code.claude.com/docs/en/permissions):
- Modes: `default` (labelled Manual), `acceptEdits`, `plan`, `auto` (a background classifier checks actions), `dontAsk`, `bypassPermissions`.
- Rule format: `Tool` or `Tool(specifier)`.
- Evaluation order: **deny, then ask, then allow**. The first match wins. An allow cannot carve an exception out of a deny. A deny at any scope beats allows at others.
- A bare tool name in deny (for example `Bash`) removes the tool from context.
- Deny and ask accept tool-name globs, for example `mcp__*`. Allow accepts globs only after a literal `mcp__<server>__` prefix.
- Allow rules and `additionalDirectories` in project settings wait for workspace trust. Deny and ask apply immediately.
- A `PreToolUse` hook allow cannot override a deny rule.

**Sandbox** (https://code.claude.com/docs/en/sandboxing):
- OS-level: Seatbelt on macOS, bubblewrap on Linux and WSL2.
- Two modes: regular, and auto-allow (`sandbox.autoAllowBashIfSandboxed`).
- Writes default to the working directory, temp and added directories.
- Reads default to most of the machine, including `~/.ssh`. Use `filesystem.denyRead`.
- Network goes through a proxy with `allowedDomains` (empty by default).
- Keys: `sandbox.enabled`, `failIfUnavailable`, `filesystem.allowWrite/denyWrite/denyRead/allowRead`, `network.allowedDomains/deniedDomains`, `excludedCommands`.
- Standalone runtime: https://github.com/anthropics/sandbox-runtime
- In unprivileged containers, bubblewrap needs `enableWeakerNestedSandbox`.

## 8. Headless, SDK, CI, multi-agent

**`claude -p`** (https://code.claude.com/docs/en/headless, https://code.claude.com/docs/en/cli-reference):
- Output formats: `--output-format text|json|stream-json` (stream-json needs `--verbose`; `--include-partial-messages` for token streaming).
- `--json-schema` gives a `structured_output` field. `format` keywords are not enforced.
- `--allowedTools`, `--permission-mode`, `--append-system-prompt[-file]`, `--agents '<json>'`, `--agent`, `--max-budget-usd` (print mode only; subagent spend counts), `--resume`.
- From v2.1.302, `claude -p` starts in Manual mode if nothing sets a mode, so unapproved calls are denied unless a PermissionRequest hook or `--permission-prompt-tool` approves.
- `--bare` skips auto-discovery of hooks, skills, subagents, MCP, memory and CLAUDE.md. It needs `ANTHROPIC_API_KEY`. It is recommended for scripted calls and "will become the default for -p in a future release".
- Without `--bare`, `-p` runs the project's hooks and `.mcp.json` servers in an untrusted folder, with no prompt.
- `--restricted` (v2.1.248+) is for evaluation harnesses.
- I did not find a flag documented as `--max-turns` in the pages searched. Third-party guides mention it; verify with `claude --help`.

**Agent SDK**: a CLI plus Python and TypeScript packages (https://code.claude.com/docs/en/agent-sdk/overview). It has the same tools, loop and context management as Claude Code. SDK callback hooks are in https://code.claude.com/docs/en/agent-sdk/hooks. An SDK callback hook that times out blocks the tool.

**GitHub Actions** (https://code.claude.com/docs/en/github-actions):
- `anthropics/claude-code-action@v1`. v1 replaced beta: `direct_prompt` became `prompt`, `max_turns` and `model` moved into `claude_args`.
- Inputs: `prompt`, `claude_args`, `anthropic_api_key`, `claude_code_oauth_token`, `github_token`, `plugin_marketplaces`, `plugins`.
- The prompt can be a skill invocation (`/plugin:skill`). Repo skills need `actions/checkout` first.
- Cloud providers: `use_bedrock`, `use_vertex`, `use_foundry`, with OIDC federation.
- Store secrets as GitHub Secrets. Grant minimal workflow permissions.

**Azure Pipelines**: no official Anthropic page found in this search (GitLab CI/CD has an official page, https://code.claude.com/docs/en/gitlab-ci-cd). Approach, by inference from the docs: a pipeline step that installs the CLI, then runs `claude --bare -p ... --allowedTools ... --output-format json`, with `ANTHROPIC_API_KEY` from a secret variable. Third-party only: https://medium.com/medialesson/how-i-use-claude-code-with-azure-devops-ec2901a2d546 (unverified).

**Multi-agent in Claude Code**:
- Subagents (above), with nesting up to three layers.
- Agent teams (https://code.claude.com/docs/en/agent-teams): **experimental**, disabled by default, enabled with env `CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS=1`.
  - A lead plus teammates, with a shared task list (pending, in progress, completed, with dependencies and blocked state) and messaging between teammates.
  - Display modes: in-process or split panes.
  - Limits: no nested teams. Teammates cannot spawn teammates. Spawning needs an interactive session (`-p` and the SDK never spawn teammates). In-process teammates cannot run background subagents. Known limits around session resume, task coordination and shutdown.
  - While enabled, a subagent that Claude names launches as a teammate.
  - Hooks: `TeammateIdle`, `TaskCreated`, `TaskCompleted`.
  - Docs guidance: "Use subagents when you need quick, focused workers that report back. Use agent teams when teammates need to share findings, challenge each other, and coordinate on their own."
- Separate sessions with cross-session messaging (https://code.claude.com/docs/en/agents, https://code.claude.com/docs/en/cross-session-messaging; not read in full).
- Worktrees: `--worktree` and `isolation: worktree`.
- Anthropic's multi-agent research post (https://www.anthropic.com/research/multi-agent-research-system):
  - Orchestrator-worker pattern.
  - Agents use about 4x the tokens of chat. Multi-agent uses about 15x.
  - "most coding tasks involve fewer truly parallelizable tasks than research", and agents are "not yet great at coordinating and delegating to other agents in real time".
  - Scale effort to complexity: 1 agent for simple work, 2-4 subagents for comparisons, more than 10 for complex research.
  - Parallel subagents and tools cut research time by up to 90%.
  - Early failure modes included spawning 50 subagents for simple queries.

## 9. OpenAI Codex equivalents (for a mixed team)

Sources: https://learn.chatgpt.com/docs/ (redirect target of developers.openai.com/codex).

| Concept | Claude Code | Codex |
|---|---|---|
| Instructions | CLAUDE.md, `.claude/rules/` | `AGENTS.md`. Global `~/.codex/AGENTS.md`. `AGENTS.override.md` wins per directory. Searched root to cwd. Fallback names via `project_doc_fallback_filenames`. Size cap `project_doc_max_bytes` (32 KiB default). Empty files skipped. `CODEX_HOME` relocates the home. (CX/agent-configuration/agents-md) |
| Config | `settings.json` (JSON) | `~/.codex/config.toml` plus project `.codex/config.toml`. Untrusted projects skip project-scoped `.codex/` layers (config, hooks, rules) via `projects.<path>.trust_level`. Admin policy in `requirements.toml`. (CX/config-file/config-reference) |
| Sandbox | permissions, sandbox, modes | `sandbox_mode = read-only \| workspace-write \| danger-full-access`. `sandbox_workspace_write.writable_roots`, `.network_access`. `approval_policy = on-request \| never \| {granular={...}}` (`untrusted` unsupported, `on-failure` deprecated). Non-interactive runs use `codex exec` with `never`. |
| Skills | `.claude/skills/` | Same SKILL.md open standard (`name` and `description` required). Scanned in `.agents/skills` from cwd up to the repo root, plus user, admin and system locations. Optional `agents/openai.yaml` (`policy.allow_implicit_invocation`, dependencies). Same-named skills are not merged. Context budget via `skills.max_context_tokens` (max 10,000). Invoked with `$skill`. Distribute via plugins. (CX/build-skills) |
| Subagents | `.claude/agents/*.md` | `.codex/agents/*.toml` with `name`, `description`, `developer_instructions` (required), plus `model`, `model_reasoning_effort`, `skills.config`. Spawned only when you ask. `[agents]` table: `max_concurrent_threads_per_session` (legacy `max_threads`), `agents.enabled`, `default_subagent_model`. A custom agent beats a built-in of the same name. `features.multi_agent` is stable and on by default. (CX/agent-configuration/subagents) |
| Hooks | settings hooks | `[hooks]` in config.toml or `hooks.json`. Events: `PreModelRequest`, `PostModelRequest`, `PreToolUse`, `PermissionRequest`, `PostToolUse`, `PreCompact`, `PostCompact`, `SessionStart`, `SessionEnd`, `SubagentStart`, `SubagentStop`, `UserPromptSubmit`, `Stop`, `Interrupt`. Only command and MCP-tool handlers run. Prompt and agent handlers are parsed but skipped. `features.hooks` flag (`codex_hooks` is a deprecated alias). Managed hooks are admin-enforced. |
| Plugins | plugins and marketplaces | Plugins bundle skills, MCP connections and assets. |

## 10. Version, deprecation and risk flags

- Agent teams: experimental. Agent hooks: experimental.
- `PreToolUse` top-level `decision` and `reason`: deprecated in favor of `hookSpecificOutput.permissionDecision`.
- Task tool renamed Agent in v2.1.63. Old `Task(...)` still works.
- Skills and commands merged. New work should use skills.
- "Subagents cannot spawn subagents" is NO LONGER true by default (three-layer nesting). Agent-team teammates cannot spawn teammates.
- AGENTS.md is read natively by Claude Code only when no CLAUDE.md exists, since v2.1.277.
- `--bare` is slated to become the default for `-p`. This would change CI behavior silently, so pin it explicitly in scripts.
- Codex `untrusted` approval policy unsupported, `on-failure` deprecated. `features.codex_hooks` is a deprecated alias.
- Model names in docs include `claude-opus-5-5` and alias `fable`. Model availability is not evaluated here.

## 11. UNVERIFIED

- Azure Pipelines YAML with Claude Code: no official source found.
- A `--max-turns` flag: not confirmed in the CC/cli-reference chunks searched.
- Exact exit-2 behavior of `PreCompact` and `PostCompact`: not captured. A top-level `decision: block` is documented for `PreCompact`.
- Anthropic's skills best-practices page and `hooks-guide` were referenced but not fully read.
- Codex hooks guide and skills-in-plugins details were read only via the config reference and skills page.

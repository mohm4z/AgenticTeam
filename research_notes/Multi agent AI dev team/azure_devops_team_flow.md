# Azure DevOps mechanics for 3-4 developers with local AI coding agents plus a reviewing lead

## 1. Azure DevOps MCP server (remote and local) and CLI alternative

### Takeaway
Microsoft recommends the hosted remote MCP server (`https://mcp.dev.azure.com/{organization}`, Entra OAuth, toolset and read-only headers); the local npm stdio server is supported but new development goes to remote. Both expose work items, repos/PRs, pipelines, wiki, test plans, iterations/capacity. The remote server cannot be authenticated by some clients (Claude Desktop, Codex), and Claude Code/Cursor need a custom Entra app registration, which pushes a per-PC agent setup toward the local server or `az` CLI.

### Cited Findings
- README says to use the Remote MCP Server instead of the local one; "the remote server will eventually replace the local server", local remains supported, new development focuses on remote; remote was in preview when the README was written. — [azure-devops-mcp README](https://raw.githubusercontent.com/microsoft/azure-devops-mcp/main/README.md)
- Remote server: Azure DevOps-hosted, streamable HTTP, Microsoft Entra ID (OAuth); needs an org backed by an Entra tenant (standalone MSA orgs unsupported). Local: Node.js 20+, stdio, auth by Azure DevOps PAT or Entra ID. — [Remote MCP docs](https://learn.microsoft.com/en-us/azure/devops/mcp-server/remote-mcp-server?view=azure-devops)
- Use the local server when the client can't authenticate to remote via Entra (currently Claude Desktop and Codex); Cursor and Claude Code need a custom Entra app registration. — [Remote MCP docs](https://learn.microsoft.com/en-us/azure/devops/mcp-server/remote-mcp-server?view=azure-devops)
- Remote toolset filtering via header `X-MCP-Toolsets` (values: all, repos, advsec, wit, pipelines, wiki, work, testplan, elm); `X-MCP-Readonly: true` restricts to read-only; `X-MCP-Tools` enables individual tools (not combinable with Toolsets); `X-MCP-Insiders` for early features. — [Remote MCP docs](https://learn.microsoft.com/en-us/azure/devops/mcp-server/remote-mcp-server?view=azure-devops)
- Remote auth uses delegated OAuth scopes; tool-filter headers do not grant permissions; legacy scope `Ado.Mcp.Tools` grants all tools and overrides granular scopes; scopes never exceed the signed-in user's own Azure DevOps permissions. — [Remote MCP docs](https://learn.microsoft.com/en-us/azure/devops/mcp-server/remote-mcp-server?view=azure-devops)
- Local server domains (`-d`): core, work, work-items, search, test-plans, repositories, wiki, pipelines, advanced-security; always include `core`; omitting `-d` loads all. Config `npx -y @azure-devops/mcp {organization} -d core work work-items`; `--authentication azcli` and env `ado_mcp_project` / `ado_mcp_team` set defaults. — [README](https://raw.githubusercontent.com/microsoft/azure-devops-mcp/main/README.md)
- Local tools (from TOOLSET.md names): `wit_work_item` (get, get_batch, list_comments, my, list_revisions, list_for_iteration…), `wit_work_item_write` (create, update with `test /rev` concurrency, update_batch, add_child), `wit_work_item_comment_write`, `wit_work_item_link_write`, `wit_query`, `wit_backlog`, `repo_pull_request`, `repo_pull_request_write`, `repo_pull_request_thread(_write)`, `repo_branch`, `repo_create_branch`, `repo_file`, `pipelines_run/build/build_log/definition`, `wiki`, `testplan*`, `work` (iterations, team capacity), `search_code/wiki/workitem`, `advsec_*`. — [TOOLSET.md](https://raw.githubusercontent.com/microsoft/azure-devops-mcp/main/docs/TOOLSET.md)
- Server design: a thin layer over REST APIs; the agent does reasoning. — [README](https://raw.githubusercontent.com/microsoft/azure-devops-mcp/main/README.md)
- Azure DevOps CLI (`az repos policy ...`, `az repos pr create --auto-complete --squash --work-items --draft --reviewers`) is an alternative; CLI policy commands not supported on Azure DevOps Server. — [Branch policies](https://learn.microsoft.com/en-us/azure/devops/repos/git/branch-policies?view=azure-devops); [Pull requests](https://learn.microsoft.com/en-us/azure/devops/repos/git/pull-requests?view=azure-devops)

### Inferences
- Per-PC agent: local MCP with `-d` limited to the needed domains (work-items, repositories) is the lowest-friction option; for hardening, the remote server with `X-MCP-Readonly` suits review-only agents.
- The `az` CLI plus REST are scriptable fallbacks where MCP auth is awkward.

### Gaps
- No local-server read-only flag found in the README (read-only appears documented only for remote). Not verified in FAQ/TOOLSET.
- Local PAT-scope guidance was not retrieved.

## 2. Splitting work: hierarchy, AI decomposition, independence

### Takeaway
Azure Boards integrates with the GitHub Copilot cloud agent (GA, 2026), but only for GitHub repos and requires self-contained items; the general lesson for any agent is write each item as a standalone, well-specified unit.

### Cited Findings
- GitHub Copilot integration for Azure Boards is GA (Sprint 268 release notes): from a work item pick repo and branch, create a draft PR linked to the item; Copilot status shown on Kanban cards. — [Sprint 268](https://learn.microsoft.com/en-us/azure/devops/release-notes/2026/boards/sprint-268-update); [DevBlogs](https://devblogs.microsoft.com/devops/github-copilot-for-azure-boards/)
- Copilot receives only title, large text fields, comments and work item link; does not handle dependencies between items, so keep each self-contained; overly verbose descriptions reduce effectiveness; operation takes 5-15 minutes. — [MS Learn](https://learn.microsoft.com/en-us/azure/devops/boards/github/work-item-integration-github-copilot)
- Requires repos on GitHub, not Azure Repos; Microsoft states no plan to integrate with Azure Repos (from search summary). — [GitHub docs](https://docs.github.com/en/copilot/how-tos/copilot-integrations/integrate-cloud-agent-with-azure-boards)
- Feb 2026: custom agent selector added to the PR creation dialog. — [DevBlogs](https://devblogs.microsoft.com/devops/azure-boards-integration-with-github-copilot-includes-custom-agent-support/)
- Azure Boards docs mention AI assistance via the Azure DevOps MCP server for tasks such as WIP limits. — [WIP limits](https://learn.microsoft.com/en-us/azure/devops/boards/boards/wip-limits?view=azure-devops)

### Inferences
- Because the Copilot path does not apply to Azure Repos, a team on Azure Repos must run its own agents (Claude Code/Codex) and use Boards as passive tracker through MCP.
- Independence for parallel agents = vertical slices plus a published contract (section 6); dependencies should be expressed as work item links and honoured in assignment order by a human.

### Gaps
- No source retrieved for Definition of Ready/Done guidance (the MS Learn URL tried returned 404), nor for AI-assisted decomposition inside Boards beyond Copilot coding.
- Epic/Feature/Story/Task hierarchy specifics not fetched here (standard Azure Boards behavior; not cited).

## 3. Claiming work so two PCs never take the same item

### Takeaway
The REST API supports a JSON Patch `test` on `/rev`, giving compare-and-swap semantics, and the Azure DevOps MCP `wit_work_item_write update` advertises support for it. WIP limits on columns are soft only.

### Cited Findings
- Work item update API example: `[{"op":"test","path":"/rev","value":5}, {...}]` returns 200 with rev incremented; the `test` op makes the patch conditional on the revision. Parameters include `bypassRules`, `validateOnly`. — [REST update work item](https://learn.microsoft.com/en-us/rest/api/azure/devops/wit/work-items/update?view=azure-devops-rest-7.1)
- MCP `wit_work_item_write update`: "Patch fields and relations; supports `test /rev` concurrency". — [TOOLSET.md](https://raw.githubusercontent.com/microsoft/azure-devops-mcp/main/docs/TOOLSET.md)
- WIP limits are soft constraints: limits can be exceeded, the board only highlights the column. — [WIP limits](https://learn.microsoft.com/en-us/azure/devops/boards/boards/wip-limits?view=azure-devops)

### Inferences
- Claim protocol: read item (note rev), single PATCH with `test /rev`, set `System.AssignedTo` and state (Active); a loser gets a failure and picks another item. Tags/columns alone are not atomic.
- Because WIP limits don't block, a "one active item per developer" rule must be enforced by the claim script, not the board.

### Gaps
- Exact error code/status returned when the `test` fails was not seen in the fetched text (likely 4xx/412-style; unverified).

## 4. Branching, linking, policies, merge queue

### Takeaway
Azure Repos offers all needed gates (min reviewers, required reviewers, linked work items, comment resolution, build validation, squash-only), plus auto-complete. I found no documentation of a merge queue.

### Cited Findings
- Microsoft's branching guidance: feature branches for all work, merged by PR, keep main high quality; suggested names `users/username/description`, `bugfix/description`, `feature/feature-name`, `hotfix/description`; folders can be enforced by a policy. — [Git branching guidance](https://learn.microsoft.com/en-us/azure/devops/repos/git/git-branching-guidance?view=azure-devops); [Branch policies](https://learn.microsoft.com/en-us/azure/devops/repos/git/branch-policies?view=azure-devops)
- Trunk-based development allows direct commits (very small teams) or PRs provided branches are short-lived and from one dev workstation; larger changes use feature flags / branch by abstraction. — [trunkbaseddevelopment.com](https://trunkbaseddevelopment.com/)
- Branch policies: minimum number of reviewers (options: allow requestors to approve own changes; prohibit most recent pusher from approving; allow completion despite wait/reject votes; require approval on every iteration/reset votes on new pushes); automatically included reviewers by path, Optional or Required; check for linked work items (On = required, Optional = warn); check for comment resolution (Required/Optional); limit merge types (basic merge, squash, rebase variants; squash gives one commit/linear history); build validation (Automatic or Manual trigger, build expiry setting); status checks. — [Branch policies](https://learn.microsoft.com/en-us/azure/devops/repos/git/branch-policies?view=azure-devops)
- Auto-complete: "Set auto-complete" completes the PR once all policies pass; policies are re-evaluated on pushes and votes. — [Branch policies FAQ](https://learn.microsoft.com/en-us/azure/devops/repos/git/branch-policies?view=azure-devops)
- Build validation runs on the merge commit of source and target regardless of `[skip ci]`. — [Azure Repos pipelines](https://learn.microsoft.com/en-us/azure/devops/pipelines/repos/azure-repos-git?view=azure-devops)
- `AB#{ID}` in a commit message, PR description or issue links to Azure Boards work items (GitHub flow); AB# in a PR title or comment does not create a link. This page covers GitHub-to-Boards linking; for Azure Repos, PR work-item linking is via `--work-items` / the linked work items policy. — [Link GitHub to Boards](https://learn.microsoft.com/en-us/azure/devops/boards/github/link-to-from-github?view=azure-devops)
- Policy configuration needs Project Administrator or repo "Edit policies" permission. — [Branch policies](https://learn.microsoft.com/en-us/azure/devops/repos/git/branch-policies?view=azure-devops)
- Claude Code supports parallel sessions in isolated git worktrees (`claude --worktree feature-auth`), each a separate checkout on its own branch. — [Claude Code common workflows](https://code.claude.com/docs/en/common-workflows)

### Inferences
- For a lead as sole required reviewer: min reviewers 1, "prohibit most recent pusher", required reviewer group = lead, linked work items required, comment resolution required, squash only, build validation on, reset votes on new push.
- Task branches named `feature/<id>-<slug>` / `bugfix/<id>-<slug>`, short-lived, fit trunk-based-with-PRs for 3-4 people.
- Without a merge queue, build validation expiry ("build expires when target changes") is the available guard against semantic races between agents' PRs (it was documented in the policy page: it sets status to failed when the branch moves; best for low-traffic branches, disruptive on busy ones).

### Gaps
- No evidence of a native merge queue in Azure Repos in the pages checked; not verified against release notes. Third-party alternatives not researched.
- GitFlow-vs-trunk for AI teams: no authoritative source found; the position above is inference only.

## 5. AI PR review in Azure DevOps and pipeline security

### Takeaway
No official Anthropic Azure Pipelines integration was found; community tasks/extensions exist and the pattern is `claude -p` in a pipeline step posting PR threads via REST. Treat PR text as untrusted input.

### Cited Findings
- `claude -p "prompt" --allowedTools "Read,Edit,Bash"` runs Claude Code non-interactively. — [Claude Code headless](https://code.claude.com/docs/en/headless)
- Community options: pipeline task using Copilot or Claude Code that posts review comments to the PR ([ado-copilot-code-review](https://worker-github.zxx930427.workers.dev/little-fort/ado-copilot-code-review)); an Azure Function approach ([Optimizely blog, 2026](https://world.optimizely.com/blogs/kennyg/dates/2026/5/reviewpr-an-azure-function-that-reviews-your-azure-devops-pull-requests-with-claude/)); a Marketplace extension ([ad-ai-pr-reviewer](https://subzone.github.io/ad-ai-pr-reviewer/)). Maintainer and quality unverified.
- Build validation policy triggers a pipeline on each PR; statuses can be posted by external services via status-check policy. — [Branch policies](https://learn.microsoft.com/en-us/azure/devops/repos/git/branch-policies?view=azure-devops)
- Claude Code documents prompt injection and the permission system as safeguards. — [Claude Code security](https://code.claude.com/docs/en/security)
- For GitHub-hosted repos, secrets are not exposed by default to PR validations from forks. — [Pipelines GitHub](https://learn.microsoft.com/en-us/azure/devops/pipelines/repos/github?view=azure-devops)
- Pipeline shell-task argument validation exists to block command injection. — [Pipeline inputs](https://learn.microsoft.com/en-us/azure/devops/pipelines/security/inputs?view=azure-devops)

### Inferences
- Reviewer job: read-only tools, no write token beyond PR comment scope, secret API key only in a protected variable group, run on target-branch pipeline definition rather than PR-supplied YAML where possible; sanitise PR description/comments as data.

### Gaps
- Azure Repos-specific secret exposure for same-repo PR builds (a developer can edit the pipeline YAML) was not confirmed from docs; the secrets page fetched had no relevant text.
- No official guidance found on prompt-injection hardening specific to Azure DevOps PR agents.

## 6. API contract coordination between services

### Takeaway
Pact provides consumer-driven contract tests; Azure Artifacts can host a shared contracts package. Little Azure-specific guidance was retrieved.

### Cited Findings
- Pact is a code-first tool for contract testing HTTP and message integrations, asserting messages conform to a shared contract between consumer and provider, avoiding expensive brittle integration tests. — [Pact docs](https://docs.pact.io/)
- Azure Artifacts feeds support NuGet, npm, Python, Maven, Cargo, Universal Packages; 2 GiB free per organization. — [Azure Artifacts](https://learn.microsoft.com/en-us/azure/devops/artifacts/start-using-azure-artifacts?view=azure-devops)

### Inferences
- A contracts package (OpenAPI spec / generated clients) versioned in Artifacts, changed only through a lead-reviewed PR, plus provider verification in build validation, gives a gate between agents.

### Gaps
- OpenAPI-first and API versioning practices: no source fetched. Pact Broker / can-i-deploy not researched.

## 7. Git worktrees for parallel agents on one PC

### Takeaway
Claude Code natively supports worktree-isolated parallel sessions.

### Cited Findings
- `claude --worktree <name>` starts an isolated parallel session; each worktree is a separate checkout on its own branch; repository needs at least one commit; cleanup and `.worktreeinclude` documented. — [Claude Code common workflows](https://code.claude.com/docs/en/common-workflows)

### Inferences
- One worktree per claimed work item maps cleanly onto the one-branch-per-item convention.

### Gaps
- Git's own worktree documentation and limits (shared object store, same branch checkout restriction) not fetched.

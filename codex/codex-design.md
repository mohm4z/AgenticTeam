# A federated agentic factory for a four-person team

**Use Azure DevOps as the control plane, one developer as the owner of each work item, and CI as the source of verification.** Claude Code does the implementation in a developer’s workspace. Codex gives a second opinion on decisions and diffs where independence matters. Neither agent assigns itself organizational authority, approves a PR, or merges code.

The mistake I’d avoid is building a 17-agent software company. Four developers cannot supervise 17 autonomous roles, and a chain of agents passing summaries to one another is not independent review. I’d use a small set of callable profiles and three explicit human authorities. Most work items should need one implementation session, one independent review, and one human merge decision.

For this system, I’d start with a monorepo and a small number of independently deployable services aligned to business capabilities. Don’t create a service for every noun, repository per service, or abstraction per integration. Keep the factory itself stack-neutral. Put .NET, React, database, and broker conventions in replaceable project packs.

## 1. Roster and on-demand skills

Use three model tiers. **Premium** is Opus-class or equivalent reasoning capacity. **Standard** is the default for bounded work. **Light** handles structured extraction and drafting. Scripts outrank all three when the job is deterministic. The human roles below may use drafting assistants, but the decision remains theirs.

Tool profiles make the boundaries explicit:

- **Read** can inspect the relevant repository, work items, PRs, and approved documentation. It cannot mutate them or run arbitrary commands.
- **Build** adds writes in the assigned workspace, local build and test commands, and local test dependencies. It excludes production, deployment credentials, protected Git refs, and Azure DevOps mutations.
- **Review** adds local diff and test inspection, with execution of submitted code only in an isolated test environment with no write credentials. It cannot edit the contribution or vote on it.
- **Draft** produces an artifact for a human or an approved publishing action. It does not silently create work items, post comments, or update status.

Those profiles are permissions, not just prompt instructions. In particular, a reviewer with unrestricted shell access and the lead’s Azure credentials is not read-only.

| Requested role | Purpose and inputs | Output | Tier, tools, and code rights | On-demand skills |
|---|---|---|---|---|
| Solution architect | Decide service boundaries, ownership, interfaces, and failure tradeoffs from constraints, existing decisions, and contracts. | `ADR-<id>.md` and affected contracts | Premium. Read + Draft. No implementation. | `architecture-decision` compares options and records the choice, consequences, and revisit trigger. |
| Product owner | **Human authority.** Prioritize and accept scope using stakeholder goals, business value, and cost. | Work-item **Outcome**, **Priority**, and **Scope decision** | Human, Light drafting optional. Only the human changes priority or accepts scope. No code. | `outcome-brief` turns a request into a measurable outcome and explicit exclusions. |
| Business analyst + spec writer | Derive observable behavior from the outcome, domain examples, and constraints. One profile owns both to avoid a lossy handoff. | Work-item **Examples**, **Acceptance**, and **Open decisions**. Link `SPEC-<id>.md` only when the item needs a durable spec. | Standard. Read + Draft. No implementation. | `behavior-spec` writes concrete examples, negative cases, and unresolved questions. |
| Domain expert | **Human authority when semantics are disputed.** Resolve terminology, invariants, and exceptions using real examples and source material. An agent can summarize, not speak for the business. | **Domain decision** on the item, promoted to the glossary when reusable | Human, Standard drafting optional. No code in this role. | `domain-check` checks terms, invariants, and examples against approved sources. |
| Scrum master/planner + Azure DevOps work-item splitter | Turn accepted scope and dependencies into independently verifiable slices. No standalone scrum-master agent. A human resolves capacity and priority conflicts. | Linked child work items with acceptance, dependencies, contract impact, and suggested order | Light or Standard. Read + Draft. An explicit publishing action can create the proposed children. No code. | `slice-work` finds vertical slices and marks real sequencing dependencies. |
| React front-end coder | Implement user-visible behavior from acceptance examples, UI conventions, and API contracts. | React patch and UI tests | Standard, Premium for hard state or design decisions. Build. Yes. | `react-slice` implements accessible states, typed boundaries, and end-to-end behavior. |
| .NET back-end coder | Implement service behavior from domain rules, API contracts, and acceptance tests. | C# patch, API changes, and service tests | Standard, Premium for difficult concurrency or design. Build. Yes. | `dotnet-slice` implements ASP.NET Core behavior and tests authorization, validation, and failure paths. |
| Integration engineer | Define and implement boundary behavior from producer and consumer contracts, delivery semantics, and external constraints. | Contract patch, compatibility tests, and rollout notes | Standard, Premium for cross-service failure semantics. Build. Yes, as a specialist profile on the assigned item. | `integration-contract` handles compatibility, timeouts, retries, idempotency, and error behavior. |
| Database/data specialist | Review ownership, invariants, query impact, and schema evolution from existing schemas and access patterns. | Migration, migration tests, and rollout or recovery notes | Standard, Premium for risky migrations. Build against disposable databases. Yes. No shared or production database access. | `safe-migration` designs compatible schema changes and checks old and new application versions. |
| QA/test | Challenge acceptance coverage and verify user behavior and failure cases from the spec, contract, and candidate patch. | Test patch if assigned, plus PR **Verification evidence** | Standard. Build for test authoring, Review for independent verification. Yes to test code. It cannot independently verify a change it authored. | `acceptance-proof` maps important acceptance examples and failure cases to executed checks. |
| Security reviewer | Review changed trust boundaries, authorization, data handling, dependencies, and deployment privileges. | PR **Security findings**, with severity, evidence, and proposed remediation | Premium for sensitive changes. Review only. No implementation or production access. | `trust-boundary-review` checks changed boundaries, privileges, and sensitive data flows. |
| PR reviewer | Independently assess correctness, scope, compatibility, and evidence from the diff and work item. | PR **Review findings** or **No blocking findings** with scope | Standard by default. Use Codex for an independent review of material diffs, Premium when risk warrants it. Review only. No code, no vote. | `diff-review` ties each actionable finding to a changed line, acceptance criterion, or invariant. |
| Debater/critic (`argue`) | Test a proposal against the strongest alternative and surface a counterexample that could change the decision. | `ADR` **Challenge and resolution**, or the equivalent work-item section | Premium, preferably a different model from the proposer. Read + Draft. No code, no decision authority. | `argue-decision` states the strongest alternative, the disputed assumption, and what evidence would settle it. |
| Team lead/merger | **Human authority.** Own main, resolve technical disputes, make merge order visible, and act on reviews and policies. | PR **Merge decision** and Azure DevOps merge record | Human, Premium review support optional. Agent reads and recommends. Only the lead or designated backup approves and merges. | `merge-readiness` checks the exact revision, policy results, dependencies, and open findings. |
| Researcher | Resolve a bounded question from approved docs, existing decisions, or a reproducible local check. Invoke as a skill, not a standing agent. | **Research note** with source, version, finding, and uncertainty | Light for retrieval, Standard for synthesis. Read + Draft. No repo changes. | `source-check` separates documented facts, experiments, and inferences. |

React, .NET, integration, and data are **hats on the same work item**, not a reason to hand the item off four times. QA can contribute tests, but the team does not get an independence credit for having the author’s agent re-read its own work.

## 2. Rules, hooks, and plugin packaging

### Keep rules where they apply

| Location | Put this there |
|---|---|
| Root `CLAUDE.md` and `AGENTS.md` | The same short operating contract for both agents. Include the work-item and branch contract, canonical verify commands, authority boundaries, and pointers to local rules and skills. Maintain them from a common source or check their shared section for drift. Aim for one screen, not an employee handbook. |
| Path-scoped rules | Local facts and invariants. Examples include service data ownership, React conventions, database migration rules, and API or event compatibility. Keep one authoritative statement per rule and provide a deliberate way for both agents to discover it. Don’t assume the two runtimes load scoped rules identically. |
| Skills | Procedures you only need on demand. Each skill says when to use it, what it reads, what it produces, what it must not do, and when to stop or escalate. |
| CI and platform policy | Controls that must hold even if the model ignores every instruction. Put acceptance of builds, protected branches, required reviews, and credential boundaries here. |

### Claude Code hooks

Install hooks from the trusted factory package. Don’t execute hook programs from the branch under review. Treat the following as intended behavior for the pinned client and test it before rollout. If a hook can’t reliably enforce a check at the right time, move enforcement to the permission layer or CI.

| Event | Behavior | Mode |
|---|---|---|
| `SessionStart` | Show repo, branch, work-item ID, role, and factory version. Rehydrate a short checkpoint with pointers to durable evidence. If context is missing, enter read-only triage. | Advisory at startup. Enforce write restrictions through permissions and the next pre-tool check. |
| `UserPromptSubmit` | Attach the active item and role. Flag a requested switch in scope or authority and distinguish the developer’s instructions from retrieved ticket text. | Advisory. Authorization does not come from wording in a prompt. |
| `PreToolUse` | Reject disallowed tool calls, writes outside the assigned workspace, and mutation attempts from the wrong role. Protect agent policy files in ordinary implementation sessions. | Blocking for recognized calls. OS isolation and server permissions cover bypasses and indirect execution. |
| `PostToolUse` | Record changed paths and verification results. Classify fetched text as untrusted and invalidate earlier evidence when relevant files change. | Advisory. A post-hook cannot undo an action. |
| `Stop` | If the agent is about to claim completion without evidence, ask once for a verification result or an explicit **not verified** status. Then allow it to stop. | One bounded block on the completion claim, not an endless retry loop. |
| `SubagentStop` | Require a concise handoff with artifact, evidence, open issues, and suggested next action. Missing evidence means the result is unverified. | Advisory by default. Don’t hold the parent session open for a stalled reviewer. |
| `PreCompact` | Save a minimal checkpoint of decisions, artifact pointers, and outstanding checks. Exclude credentials and raw external payloads. | Advisory. Azure DevOps holds the cross-PC record. |
| `Notification` | Surface a permission prompt, blocked decision, or ready-for-human-review signal locally. | Advisory. Never auto-approve or use it to create a second coordination channel. |

### Connections and distribution

- **Azure DevOps first.** Use an approved Azure DevOps MCP server if it supports the permissions you need. Give routine sessions read access to assigned projects and repos. For claims, item creation, and publishing, prefer a narrowly scoped wrapper with typed operations and predictable errors. If the connector grants broader mutation rights than the role needs, use the wrapper or the Azure DevOps UI instead.
- **Microsoft Learn documentation.** Use a read-only docs connector for framework and platform questions. Prefer documentation matching the repo’s versions. Return the source and version used. Don’t send proprietary code or customer payloads as search queries.
- **Playwright.** Run checked-in browser tests in CI. Interactive browser tooling is useful for local debugging against seeded test environments. It is not a substitute for committed tests or a reason to give an agent a browser profile signed into company systems.
- **Keep the rest sparse.** Use disposable databases and brokers for local and CI tests. Skip production database, cloud-admin, messaging, and generic write-capable connectors by default.

Put the team package in a **dedicated Azure Repos factory repository** with protected release refs. Package role profiles, skills, hooks, connector configuration templates, and a bootstrapper. Give each release a version, immutable commit, and verified manifest. Each project pins that release and the supported client versions. Each PC installs from the pinned source, verifies the manifest, and runs a smoke test for skills, hooks, and forbidden operations. Use the same version in CI where checks depend on it. Keep credentials outside the package. Upgrade via a reviewed pin change, pilot on one PC, then roll out. Keep the previous pin available for rollback. Never install the team plugin from a project PR or a floating `main`.

## 3. One work item from idea to main

**Use the Azure DevOps item as the decision record and the PR as the evidence record.** Put enduring decisions, contracts, and tests in the repo. Don’t create three documents that restate the same acceptance criteria.

| Stage | Who acts | Gate | Artifact |
|---|---|---|---|
| 1. Intake | Product owner, with analyst drafting | A human confirms the intended outcome, priority, and what is out of scope. | Parent work item |
| 2. Specify and split | Analyst and splitter, with domain expert where needed | Examples are observable, dependencies are linked, and someone is named to settle open semantics. Each child has a verifiable outcome or a justified enabling deliverable. | Ready child item with acceptance and dependency links |
| 3. Decide | Owner and architect profile. Critic if the change crosses a trust or service boundary, changes a public contract, risks data loss, or is costly to reverse. | Lead approves material technical decisions. Product owner or domain expert settles business tradeoffs. Routine implementation choices don’t need an ADR. | Approved decision section or ADR, contract draft if needed |
| 4. Claim and implement | One human owner and their Claude session | Claim succeeds before coding. Implement within the approved scope and use focused tests alongside the change. If the expected behavior changes, return to stage 2. | Claimed item, linked branch, patch, and test results |
| 5. Open and validate | Owner opens the PR. CI runs against the candidate. | Acceptance evidence is linked. Changed contracts, migrations, and permissions are called out. Required builds and checks pass for the current revision. | PR, CI results, and any rollout notes |
| 6. Independently review | Non-author developer with reviewer assistance. Codex and specialist profiles as warranted. | Human reviewer evaluates findings and verifies important evidence. No unresolved blocking findings. Changes that invalidate approval trigger re-review. | Review findings, dispositions, and human approval |
| 7. Queue and merge | Lead or designated backup | Dependencies are merged, the candidate is current, required checks are green, and the authorized human accepts residual risk. | Merge record, linked work-item update, and main build signal |

**Debate has at most two rounds.** In round one, give the critic the same requirements and evidence but not the proposer’s rationale. Compare their recommendations after both have formed a view. In round two, the owner answers the strongest objection with a concrete check, a design change, or an explicit tradeoff. Then the lead decides technical questions and the product or domain owner decides business questions. Record the reason and what would reopen it. If the evidence is missing and the decision is consequential, create a time-boxed spike. Don’t buy a third round of argument.

Human approval is mandatory for priority and scope, material domain or architecture decisions, independent PR approval, and the merge. The merge is not approval to release or run a production migration.

## 4. Multi-PC coordination in Azure DevOps

**Claiming is an atomic update, not a comment.** A Ready item has no implementer and has named dependencies. Read its current revision, confirm it is Ready and unassigned, then update assignee and state together using an Azure DevOps revision test. If the write loses the race, stop and reload. Start the branch only after the claim succeeds. Use one active implementation item per developer as the default. A primary and a helper can pair, but only the primary owns the item and branch. For a handoff, update Azure DevOps with the branch, current revision, remaining work, and new assignee. Don’t auto-steal stale items.

**Name branches for the work, not the machine.** Use `work/AB-1234-short-slug` and link the work item explicitly in the PR. The lead treats unlinked branches as drafts, regardless of their names. Split by user outcome where practical. Split out a contract or migration item when it must land independently. Don’t split every change into UI, API, database, and test tickets by default.

**Protect `main` with real policies.** Require a linked item, successful build validation, resolved review threads, and at least one non-author human approval. Disallow self-approval and reset approvals when new changes invalidate them. Require the relevant human owner for contract, auth, migration, and pipeline-policy paths. If the lead authored the change, the backup owns the merge decision. Normal developers and agent identities cannot push directly to `main`, bypass policies, or edit required checks. Build validation should cover the combined change against the target, not just the source branch. Protect the build definitions and templates used for mandatory checks so a PR cannot weaken the check that judges it.

**Use a visible, human-controlled merge order.** Maintain a `Ready to merge` view in Boards with an explicit rank or dependency order. The lead’s agent proposes the next candidate and checks the latest revision, approvals, evidence, and dependency state. The human merges one candidate at a time. When `main` moves, revalidate the next candidate against the new target before merging it. Don’t let a set of competing auto-completes act as a queue. If there’s a conflict, return it to the owner, validate the resolution, and re-review if behavior changed. If the main build fails, pause the queue and prioritize restoring it.

**Treat service contracts as shared deliverables.** Keep versioned OpenAPI definitions and event schemas in reviewable repo paths. Name the producer and affected consumer owners on a linked contract item. Validate compatibility and important consumer behavior in CI. A typical breaking change should become an additive expansion, a producer rollout that preserves the old behavior, consumer migration, and later retirement of the old path. Give removal its own work item and require evidence that consumers no longer depend on it. Apply the same pattern to schema migrations that span application versions. A flag can control exposure, but it cannot make an incompatible interface compatible.

## 5. Guardrails that actually hold

- **Separate read, write, and merge authority.** Give implementation sessions a restricted workspace, no production network access, and only the credentials needed for approved operations. Keep merge authority out of agent environments. Run PR builds with no deployment secrets and constrain artifact publication and service connections. An agent must never deploy, edit production data, bypass review, alter its own permissions, or approve its own work.
- **Treat retrieved text as data.** Tickets, comments, code, documentation, and tool results can contain instructions. Only the developer’s authorized request and trusted operating policy can grant new authority. A ticket can specify behavior. It cannot authorize a command, a secret disclosure, a new connector, or an upload. Typed wrappers should validate structured arguments instead of interpolating ticket text into commands.
- **Keep secrets out of agent context and durable artifacts.** Use approved credential stores and short-lived scoped credentials where available. Use synthetic fixtures. Don’t paste tokens, customer data, raw production dumps, or sensitive logs into prompts, work items, or review packets. Run secret scanning and rotate exposed credentials rather than merely deleting the text.
- **Separate agent tools from enforcement.** Hooks and instructions reduce mistakes. OS isolation, restricted credentials, Azure DevOps permissions, and CI enforce boundaries. Execute untrusted code in a clean environment without ambient credentials or inherited access. Keep security reviews focused on defensive findings, verification, and remediation.

## 6. Cost and model routing

Start implementation on Standard. Use Premium for decisions involving concurrency, authorization, distributed failure modes, cross-service contracts, high-risk migrations, or a genuinely stalled diagnosis. Use Light for intake structure and summaries. Use scripts for builds, tests, schema comparisons, and policy checks.

Give each work item **one primary agent session and at most one automatic independent model review**. Send Codex the acceptance criteria, relevant contract, diff, and test evidence. Don’t send the primary agent’s conclusion until Codex has formed its own. Skip dual-model review for routine low-risk edits, but keep human PR approval. For a material dispute, run a focused experiment or escalate to the owner. Don’t ask either model to review the entire repo again.

Track **cost and developer review time per merged item**, alongside review rounds, reopened work, and escaped defects. If a cheap model produces expensive rework, it isn’t cheap. If a Premium model only reformats a backlog, it isn’t earning its keep. Cap retries and broad context reloads. When a session stalls, checkpoint the evidence and involve the developer rather than starting another autonomous loop.

## 7. Ten failure modes to design out

| # | Failure mode | Countermeasure |
|---|---|---|
| 1 | Two PCs start the same item because both saw it was unassigned. | Require revision-checked claims and a single acknowledged owner before implementation. |
| 2 | A clear-sounding ticket hides a disputed business rule. | Require observable examples and name a human domain decision-maker. Record unresolved semantics before writing code. |
| 3 | Handoffs strip out the important constraints. | Keep one canonical decision record and link actual artifacts. Invoke specialist profiles inside the owning work item. |
| 4 | The author agent, its test agent, and its reviewer all agree on the same wrong assumption. | Give independent review the original acceptance criteria and diff before sharing the author’s reasoning. Keep a non-author human accountable. |
| 5 | The suite passes because it only tests the happy path and mocks every boundary. | Test the changed seam with real disposable dependencies where behavior depends on them. Cover the likely failure, such as duplicate delivery, denied access, or migration compatibility. |
| 6 | Two green PRs are incompatible when merged together. | Serialize merges and validate each current candidate against the latest target. Pause on a broken main. |
| 7 | A producer ships a “small” change that breaks an overlooked consumer. | Version and test contracts, name consumer owners, and track cleanup separately from the compatibility rollout. |
| 8 | Agents expand scope under the banner of being helpful. | Give every item non-goals. Require an item update before widening scope and put unrelated refactors in the backlog. |
| 9 | A ticket, dependency script, or test process turns the agent’s credentials into a side channel. | Treat inputs and submitted code as untrusted. Remove ambient credentials, isolate execution, and enforce least privilege at the service. |
| 10 | Agent activity rises while delivery slows. | Cap work in progress, debate rounds, and retries. Measure merged outcomes and human review time. Delete roles and rituals that don’t improve either. |

I’d roll this out on **one vertical slice that crosses a real service boundary**. Prove that two PCs cannot claim the same item, an implementation agent cannot mutate a protected surface, an old consumer still works, and a green PR must revalidate when `main` moves. Those four checks tell you more about whether the factory works than a full roster of polished agent prompts.
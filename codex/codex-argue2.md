Keep every named expert on demand. Keep one writer per work item, one independent review when warranted, and humans in charge of product decisions, domain rules, and merges. The biggest change I’d make is to P5. A skill tells an agent how to publish. It cannot be the authority that lets the agent publish.

### P1 — Amend. Keep the names, but separate the role from its authority

Keep architect, BA, PO, scrum master, React, .NET, integration, security, PR reviewer, debater, spec writer, domain expert, lead/merger, work-item splitter, and researcher in the role catalog. Data and QA can be additional hats without adding more running agents.

- **Writer hats** such as React, .NET, integration, data, and spec writer load into the developer’s main session. Switching hats does not change who owns the branch or writes the patch.
- **Independent review hats** such as architect, security, PR reviewer, critic, QA, and domain check get clean context and no source-write capability. One review invocation can wear several hats. QA may run approved verification commands in an isolated environment without permission to change the proposed patch.
- **Advisory hats** such as BA, PO, scrum digest, splitter, researcher, and lead/merger return drafts or recommendations. The splitter proposes child items but does not create them. The merger hat can prepare a merge brief but cannot complete a PR.

Keep Read, Build, Review, and Draft as permission profiles. Calling a different role must not expand a session’s permissions. Clean context helps independence, but it is not a security boundary. Subagent nesting and agent teams stay off the operating path.

### P2 — Accept, with one source of truth for each kind of information

Keep a repo constitution and versioned `spec.md`, `plan.md`, and `tasks.md` per Feature. Approve the Feature baseline before implementation. The repo owns the agreed behavior, design, and task breakdown. Azure Boards owns assignment, state, and delivery evidence.

Give each task a stable key. Its child work item carries acceptance criteria, the task key and approved spec revision, dependencies, and risk tags. It does not need a separate spec. Publishing the split must be safe to retry without creating duplicate children. When scope changes, update the Feature documents and explicitly reconcile affected open items. Don’t build a two-way sync.

### P3 — Amend. Default to Codex when Claude wrote the proposal

Use independent critique at Feature plan approval and on the PR diff for items tagged contract, auth, migration, or concurrency. If Codex wrote the proposal or patch, use Claude for the independent pass. Model diversity is a useful default, not evidence that the review is better.

Give the critic the relevant acceptance criteria, constraints, and exact plan revision or diff. Withhold the proposer’s defense and any earlier review verdict. Cap it at an initial pass and one targeted follow-up. A materially changed plan or diff invalidates the old review. The lead decides technical disposition, while the PO and domain expert retain authority over scope and domain rules.

### P4 — Amend. Pin a factory release, not five independently moving plugins

Use the Azure Repos `factory` repo as the marketplace and shared release source. Keep `core`, `dotnet`, `react`, `azure-devops`, and `review` as useful packaging boundaries, but release them as one tested set. Pin the factory commit and generate the matching Codex pack from it. Use the explicit `CLAUDE.md` → `@AGENTS.md` bridge for shared repo instructions.

Managed settings should enforce approved marketplace sources and plugin enablement. Don’t assume that force-enablement also proves the exact SHA loaded, or that Claude’s settings govern Codex. Verify the resolved release on a clean developer PC for both clients, including private-repo bootstrap and rollback. Keep permission controls outside repo files that a work-item branch can edit.

### P5 — Reject as written. Keep the local MCP, remove broad agent write access

I would not give an agent-facing MCP process a PAT with Work Items and Code write scopes and rely on a hook to make writes “skill-only.” Domain filters select tool groups, not access rights. A hook on MCP calls also cannot govern a shell or another client using the same credential.

Use local stdio MCP with read-scoped credentials where needed. For the pilot, run claim and Boards publish through human-invoked commands with narrowly scoped credentials separate from the agent session. The claim command reads the item, checks that it’s claimable, and applies the assignment and state change in one PATCH with a `/rev` test. A conflict ends that claim attempt. It does not trigger an unconditional retry. Use the same narrow command path for an `az` fallback, not unrestricted CLI access. Hooks remain useful defense in depth and should fail closed where they enforce a restriction.

Developers use their own Git and PR identities for `work/AB-<id>-slug`. Authorize completion through Azure Repos identities and protected-branch controls, not through possession of the lead’s PC. Give the designated merger no routine policy bypass, and document how a backup can take over without shared credentials. Test the effective permissions for an ordinary developer, the reviewer identity, and the merger.

### P6 — Amend. Automate the existing review slot, not a second review

Leave the AI comment pipeline out of the pilot. If it later saves reviewer time, let it fulfill the one independent PR-review slot. A `claude -p` job fits when Codex was the writer. Don’t silently add a same-family reviewer on top of the Codex pass.

Run the reviewer from a protected pipeline definition. Feed it the pinned diff and necessary context as untrusted data. Don’t execute PR code or load its hooks, plugins, or MCP configuration. Separate inference from publishing so the model never receives the Azure posting credential. The publisher can comment but cannot vote or complete. Findings are advisory. Deterministic CI and the required human vote remain the gates.

### P7 — Accept. Pilot the failure paths, not just the happy path

Pick one vertical slice that crosses a .NET service contract and reaches React. It should exercise Feature planning, a risk-tagged PR, and merge revalidation. Use these four go/no-go checks before expanding the role catalog or automating review.

1. **Ownership.** Two PCs try to claim the same item. Exactly one wins, the loser stops, and retrying publication does not duplicate child items.
2. **Authority.** Review and draft sessions cannot modify source or Azure state. Ordinary developers and the AI publisher cannot complete a protected-branch PR.
3. **Integration.** Advance the target branch after a PR turns green. The merger catches the stale result and validates the exact proposed merge against the new target before completing it.
4. **Value and quality.** Record elapsed time, developer and reviewer time, and useful versus noisy AI findings against a comparable recent slice. Verify new dependencies against the approved registry, and test a broken contract or a targeted mutation to show that the tests catch a real regression. Treat one slice as a feasibility check, not proof of faster delivery.

### Settled operating model

Azure DevOps stays the only coordination plane. A human approves the versioned Feature baseline. The splitter drafts work and a human publishes it. A developer atomically claims one item, opens `work/AB-<id>-slug`, and uses named hats in one writing session. Independent critique is available at the Feature plan and reserved for risk-tagged diffs at the PR stage. The authorized merger serializes completion and revalidates each PR against the current target. The pinned factory release gives every PC the same role catalog without creating a standing team of agents.

### Still wrong or missing

1. **Abandoned-claim recovery.** Define who can release or reassign a stale claim and how they check for active work. Soft WIP limits don’t resolve ownership.
2. **Cross-repo release order.** A serial merge process within one repo doesn’t make a provider, consumer, and migration deploy together. Put compatibility windows, deployment order, and rollback ownership in the Feature plan.
3. **Risk-tag ownership.** Have the author propose tags and the human reviewer correct them. If the author alone controls the trigger, the changes most in need of review can miss it.
4. **Merge handoff and backup.** Record who has the merge turn, what source and target revisions were validated, and who can take over when the lead is unavailable. Don’t rely on one person’s memory or a green badge.
5. **Evidence for expanding.** Decide before the pilot what would justify another role or the comment pipeline. A role should cover a recurring gap, and automation should reduce review work without weakening a gate.
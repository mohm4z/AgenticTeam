# The practical trial of the agentic factory — plan (2026-12-09)

The factory exists today only as a model, a 3D map and a written plan (v3.10): 10 agents, 107 skills, 10 tools and 6 hooks as
descriptions, with no skill file, hook or script on disk. This trial builds the pieces the cycle needs as real files and runs the
plan's 34 steps for real on Azure DevOps, so that what thirteen paper reviews could not prove is either shown working or found
broken. Claude runs the trial end to end; Mohammad gives the yeses listed in §9.

## 1. Decisions taken (Mohammad, 2026-12-09)

| Decision | Choice |
|---|---|
| Where | A sandbox project in the same Azure DevOps organisation: `ZaAllWork/TestTeamWork` (created by Mohammad, 2026-12-09), touching nothing of Bayan |
| Isolation of agent sessions (O1) | Mohammad's own Windows account, with the hooks only; the OS layer of the authority check is reported UNVERIFIED |
| Pipeline agent (O2) | Self-hosted on this PC; downloading Microsoft's agent package approved |
| A second account (O3) | None: one identity for every human role; the identity separations are reported UNVERIFIED |
| What the team builds | A new small app: a .NET 10 orders API and a React storefront, with the plan's own feature, "Cancel an order" (cancel before shipping, refuse after) |
| Size | The whole cycle: all 34 steps, from the business request to production, the rollback checkpoint, the hotfix and the retro |
| Codex | At most 6 runs (allocation in §7); any other cross-family stage takes the plan's quota path |

## 2. What done means

1. Every one of the 34 steps has run on the sandbox with its real artifacts (Boards items, branches, PRs, pipeline runs,
   deployments, receipts), or is listed as not run with its reason.
2. The five go/no-go checks of §15 (ownership, authority, integration, value, the Azure rehearsal) each pass a positive and a
   negative case.
3. A trial report: what worked, what broke, every deviation from the plan, the numbers (elapsed time, tokens, Codex runs, useful
   versus noisy findings), and the corrections to the plan as a list for v3.11.

## 3. Real, played, simulated

| Part | How it runs in the trial |
|---|---|
| Agents, skills, hooks, the factory CLI, the launcher, the guards | Real files, built in T1, each with its own tests and negative fixtures |
| Azure DevOps: Boards, Repos, PRs, policies, Pipelines, environments | Real, in the sandbox project |
| The people: business owner, BA, SA, lead, deputy, five developers, QA, UAT users, PM, GRC officer | Played by Claude; every human decision is logged with the role that took it, marked "played" |
| Environments Test, SIT, QA, UAT, pre-production, production | Real deployments by real pipelines, to separate folders and ports on a self-hosted agent on this PC (ports 5401–5406, apart from Bayan's), each with its own SQLite database |
| Users and load (UAT, the health window, the incident) | Scripts that send real calls and record what they get |
| Scanners (secrets, dependencies, DAST) | Run only where the tool is already on the PC or approved in T0; otherwise recorded as UNVERIFIED with what stands in |

## 4. Identities, and what they cannot prove

- **Human actions** use Mohammad's own token for the sandbox. Every "person" in the trial is therefore the same Azure identity, so
  the plan's identity separations (author ≠ completer, the deputy, a developer's claim on another PC) cannot be proven by Azure
  itself; the factory's own checks still run and are tested, and each such case is reported as UNVERIFIED unless a second real
  account joins the sandbox (open point O3).
- **The protected identities** (the status publisher, the protected publisher, the completer, deploy-gate) are pipelines running
  under the sandbox's build service identity, which the agents' sessions never hold. This part is real.
- **Agent sessions** run under a launcher that binds each session to its claimed item, with a writable checkout for that item
  only (open point O1 chooses how they are isolated on this PC).

## 5. Layout

```
F:\ZatProj\ClaudeCode\AgenticTeam\pilot\
  TRIAL-PLAN.md          this plan
  log\                   the trial log: one line per step, decision and check, with the role that took it
  factory\               the factory repo: plugin, marketplace, agents, skills, hooks, the factory CLI, rules files, pipelines
  pcs\lead  pcs\sa  pcs\dev1 … pcs\dev5   one clone per "PC", each with its own launcher state
  agent\                 the self-hosted Azure Pipelines agent and the environments' folders
F:\ZatProj\ClaudeCode\AgenticTeam\pilot\.secrets\   the sandbox token, read into a tool's environment, never printed or committed
```

In the sandbox project: the repos `factory` and `orders`; Boards with the iterations Sprint 07 and Sprint 08 and a process with
the claim field and states; branch policies on `main`, `sprint/*`, `release/*`, `patch/*`; the pipelines (PR validation, the
publisher, the completer, the build with its manifest, deploy-gate with its rollback mode, migration-gate); six environments.

## 6. Phases

Each phase ends with a short report (RESULT, the checks run with their numbers, UNVERIFIED lines) before the next starts.

| Phase | Work | Exit check |
|---|---|---|
| **T0 · Preparation** | Mohammad creates the sandbox project and a token (§9); the open points O1–O3 answered; the agent and any tool installed only on his yes | The token reads the sandbox; every factory tool is pinned to the sandbox project and refuses any other (a token reaches the whole organisation, so the pin is the factory's, tested with a refused call to another project); the agent is online; nothing of Bayan touched |
| **T1 · The factory** | Build the pieces the 34 steps call, ported where §15 says from a working project's tested tools: the PreToolUse guard and its command splitter, claim/release/reassign, publish (idempotent, reconcile-before-create), pr-prep, verify and the evidence report, spec-check, test-select, the launcher, the 10 agent files, the skills the steps invoke (about 40 of the 107; the rest stay descriptions and are listed), the 6 hooks, both rules files, the guard catalogue and manifest | Each piece's own tests pass, its negative fixtures fail as stated; a list of the skills not built |
| **T2 · The app skeleton** | The plan's "colleague track": the orders API (.NET 10, EF Core on SQLite), the storefront (React), the consumer contract tests for the storefront and the warehouse feed, the project's guard tests | Builds and tests green on the agent; the guards pass on the skeleton and fail on their fixtures |
| **T3 · Azure configuration** | Repos, branch policies, completion permissions, build expiration, auto-complete off, the claim field and states, iterations, environments and their approvals, the pipelines | A configuration check run against the sandbox: every policy and permission the plan names, read back |
| **T4 · Steps 1–9: intake and design** | The request, the story with its Gherkin, the SA's design and guard list (GRD-CANCEL-NO-SHIP), Codex run 1 argues it, the baseline PR on the docs branch, the split published to Boards, sprint planning | The design PR merged with its design evidence; the tasks in Boards with acceptance, paths and dependency kind |
| **T4′ · The lead-only development cycle (2026-12-10, replaces T4–T5's development part)** | Mohammad's pivot: a hand-written request, unreviewed, taken by the lead: intake, spec, split, then DB → API → UI tasks through verify, PR and the gates to merge; the analysts, design PR, Codex and deployments wait | Done: request 3278, tasks 3279–3281 merged as PRs 261–263 and landed; the run and its seven findings in `log/T4.md` |
| **T5 · Steps 10–21: Sprint 07** | Claims, lane specs, the code, verify, the publication record, PRs, reviews, merges, Test deployments, the walkthrough, the bugfix loop; Codex runs 2–4 | Every PR completed only through the completer; the hunt journal reconciled; the guard's first protected PASS on the API PR |
| **T6 · Steps 22–29: release** | The integration PR into main, the freeze to `release/1.8`, rc tags and build manifests, SIT, QA, UAT, pre-production with the performance run and the rollback rehearsal, the prerelease fix, GRC | deploy-gate's manifest check recorded before every deployment; the GRC record digest-bound |
| **T7 · Steps 30–32: production** | The change record, the envelope by the protected release job, the production run with its receipt at cutover, the health window by a script | The receipt and its qualification written; the rollback decision recorded; the Feature closed |
| **T8 · Step 33: the hotfix** | A defect injected in production, the rollback checkpoint, the hotfix PR, its ports with their hunts (or recorded deferrals), the emergency change record | The hotfix live from the observed live deployment; every port routed on its own diff |
| **T9 · Step 34 and the report** | The retro from the trial's own telemetry; Codex run 6 reviews the evidence; the trial report and the v3.11 list | The report in §2's shape, with every UNVERIFIED line |

## 7. Codex: six runs

| Run | Step | What it reviews |
|---|---|---|
| 1 | 6 | The design argue (the Feature baseline, required) |
| 2 | 11 | The lane spec of the risk item (the database expand) |
| 3 | 13 | The hunt on the migration PR (risk, required) |
| 4 | 15 | The review slot on the auth-tagged API PR (risk, required) |
| 5 | 29 or 33 | One hunt kept for the release line, chosen when it comes |
| 6 | 34 | A review of the trial's evidence and the v3.11 list |

Every other ordinary hunt takes the plan's quota path (the lead defers it on the item, with the reason), which the trial thereby
exercises. A refusal naming payment, billing, credit, balance or quota is terminal for the day.

## 8. The go/no-go checks and where they run

| Check | Positive case | Negative case | Where |
|---|---|---|---|
| Ownership | One of two racing claims wins | A repeat claim from a second "PC" stops the first session at its next write | T5, steps 10 and 18 |
| Authority | The writer stays in its item's paths | A write outside the paths, a missing hook, a timed-out hook, an unknown tool, an MCP method off the list: each refused | T1 fixtures, again in T5 |
| Integration | main moves after a PR turns green and the merger revalidates | A deliberately broken seam is rejected | T5–T6, steps 19 and 22 |
| Value | Time, effort and findings recorded | No earlier slice exists: labelled a feasibility baseline | T9 |
| Azure rehearsal | A correct publication and completion pass | A publication to the wrong iteration or run, a description-only edit on a green PR, a direct completion attempt: each refused | T3, before T5 starts |

## 9. What needs Mohammad's yes

Before T0:
1. **Create the sandbox project** in the organisation (a person's action in the browser), and **a token** for it with the scopes
   T0 confirms against Microsoft's documentation (code with policies, work items, build and pipelines, environments, project and
   team, and process customisation for the claim field), saved by him into the `.secrets` folder.
2. **Downloads**: the Azure Pipelines agent (Microsoft's package), and whatever O1 chooses.

During the trial, asked each time in one line:
3. The first push to each sandbox repo, and whether pushes and PR actions inside the sandbox project may then go on without asking
   again (a standing yes for the sandbox only; never Bayan's repos).
4. Any setting in the sandbox that weakens a check (for example letting the one identity approve its own PRs), each named with
   what it hides.
5. Codex beyond the six runs.

Never in the trial: anything in Bayan's repos, Boards or pipelines; a Bayan name, table, label or rule in anything sent to Azure or
Codex; Docker on this PC; a credential on a command line, in a log or in a file inside a repo.

## 10. Open points — answered at the start of T0 (2026-12-09)

- **O1 · Isolation**: Mohammad's own account with the hooks only. The hooks, the launcher's checks and the factory CLI's refusals
  are tested; the OS layer (a session that bypasses its hooks cannot write elsewhere) is UNVERIFIED.
- **O2 · The pipeline agent**: on this PC, its package downloaded from Microsoft; the environments are folders and ports 5401–5406
  here. Registering it as a Windows service needs an elevated prompt, which Mohammad runs (one command, given in T0).
- **O3 · One identity**: author ≠ completer, the deputy and a claim from another PC are checked by the factory and reported
  UNVERIFIED as Azure identity separations. The sandbox will need its policy to let one identity approve its own PRs (§9 item 4),
  asked when T3 sets it.

## 11. The token (from Microsoft's REST reference, 2026-12-09)

An organisation-scoped token for `ZaAllWork`, custom-defined, with: **Code** — Full (repositories, pushes, PRs, threads, statuses,
policy configurations); **Work Items** — Read & write (items, queries, iterations, team iterations, the inherited process, its field
and states); **Build** — Read & execute (create and run pipelines); **Environment** — Read & manage (environments, and with it
agent pools); **Agent Pools** — Read & manage (registering the agent); **Pipeline Resources** — Use & manage (approvals and checks);
**Variable Groups** — Read, create & manage; **Project and Team** — Read. Creating the inherited process also needs Mohammad's
organisation rights (Project Collection Administrator); a token never lifts them. A token cannot be limited to one project, so
every factory tool pins `TestTeamWork` and refuses any other project, tested in T0. Lifetime: the shortest that covers the trial.

## 12. Risks

- **Size**: the whole cycle is long and token-heavy; the trial reports after each phase, and a phase that overruns is stopped and
  reported, never silently cut.
- **Azure's own limits** (hosted parallelism, process customisation rights) may force a deviation; each is recorded with its
  reason.
- **One identity** (§4) leaves the identity separations unproven unless O3 is answered yes.
- **The plan may be wrong**: that is the point. A step that cannot run as written is a finding for v3.11, not a failure of the trial.

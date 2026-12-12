# AI Engineering Master Rules

| Field | Value |
|---|---|
| Document ID | AEMR |
| Version | 1.1 |
| Status | Draft, for product-owner approval |
| Owner | the lead |
| Reviewers | Orchestrator AI (Fable 5.1 review, 2026-10-08) |
| Supersedes | 1.0 (2026-10-08, before review) |
| Revision history | 1.0 first consolidation of the sources · 1.1 corrected after review, see Appendix C |

## 0. How to use this document

### 0.1 Purpose and scope

This is the engineering contract for any new application built by or with an orchestrator AI. Give it to the AI before asking it to plan, review, or change code. It defines:

- how the AI understands, plans, delegates, implements, reviews, and verifies work (§4);
- the quality standard: design, security, usability, performance, accessibility, and testing (§3, §6–§8, §10–§12, §18–§25);
- the responsibilities of each tier for the default stack profile: a React + TypeScript + Vite client, a .NET 10 server, Oracle or SQL Server, SignalR, WebRTC, Elasticsearch, Hangfire, and an optional message broker such as RabbitMQ (§13–§17, §20);
- the rules that keep one concept, one source of truth, one data-access path, and one authoritative business decision (§7–§9).

Sections 0–12 and 18–28 apply to every stack. Sections 13–17 are the profile for the default stack; a project on another stack maps each profile section to its own technology in the companion file (CF-02) and keeps the rule behind each line.

This is a reusable baseline, not a replacement for project-specific requirements. A project may add stricter rules. A project relaxes a rule only as §1.2 allows.

### 0.2 Conventions

- **MUST / NEVER** lines are requirements. A line with a number is testable as written; a line without one names the companion-file entry that supplies the number.
- **`[T1]`** tags a rule that implements a tier-1 obligation (law, safety, privacy, security, data integrity). §1.2 governs how a `[T1]` rule may be relaxed.
- **Default** means: applies unless the companion file (§0.3) records another value. A default is a starting point the product owner approves or overrides; it is never a value the AI invents per task.
- **Product owner** (the owner) is the one person who approves scope, enhancements, exceptions, and delivery. **Orchestrator** is the AI that holds the final decision (§4). **Worker** is any delegated model, agent, or script.
- **Non-trivial change**: any change that touches an API contract, a schema or migration, concurrency or retries, authorization or data exposure, a shared component or helper, more than one tier, or more than three files. Everything else is trivial (a label, a wording, a one-line fix) and skips the review and hunt stages but never the gate.
- **`UNVERIFIED`** is the one word for a check that did not run. It is written as `UNVERIFIED — <check> — <why> — <substitute evidence>`. A measurement that could not be taken (a render, a contrast, a latency) is reported the same way; no other word (unmeasured, untested, skipped) replaces it.
- Finding severities are the four words **critical**, **high**, **medium**, **low**: critical = a person is misled or a deployment fails; high = the owner asked for it or an outside reviewer rated it high; medium and low by impact. The companion file may add id prefixes.
- Spelling in this document is American English; the project's own documents may differ.

### 0.3 The companion file

Every project keeps one companion file (for a repository, its root instruction file or a document it names). Project-specific values live there and nowhere else; this document never carries a product name, a hostname, a credential, a board id, a branch number, or a model roster. Each entry below has an id; a rule in this document that needs a project value names the entry.

| Id | Entry | Required content | Default when absent |
|---|---|---|---|
| CF-01 | Product | product name, product owner, ids of the BRD, FRS, NFR, HLD, and LLD (§5) | none: required |
| CF-02 | Stack profile | one technology per slot: client, server, database provider(s), search/log store, background jobs, real-time transport, media, broker; `none` where unused | the default profile of §0.1 |
| CF-03 | Environments | the named environments; the one environment that may simulate, show API documentation and job dashboards, and skip HTTPS | `Local` (may simulate) plus `Development`, `Testing`, `Qa`, `Uat`, `PreProd`, `Production` |
| CF-04 | Support matrix | viewport matrix; browser/OS/assistive-technology matrix with versions and test dates | §2.2 |
| CF-05 | NFR register | at least one row per quality category with the eight fields of §3.1 | §3.2, each row in status `proposed` |
| CF-06 | Workers | every model id the orchestrator may call, its class (§4.2), and time caps if they differ | every unlisted model is class B; caps of §4.5 |
| CF-07 | `[T1]` risk acceptances | one record per relaxed `[T1]` rule with the six fields of §1.2 | none |
| CF-08 | Workflow | every workflow-governed process with its definition id, or `WORKFLOW: none — <date> — <owner>` (§9.1) | none: required |
| CF-09 | Access model | RBAC or ABAC; the scope dimensions (tenant, site, port, department) | RBAC with one scope dimension |
| CF-10 | API contract | error-code format and categories, correlation header name, page ceiling | §11 |
| CF-11 | Bounds | rate limits, upload limits, real-time message size and frequency, concurrency limits, integration timeouts and retries | §12.1 and §14; where no default is listed, the value is a required setting and startup fails without it |
| CF-12 | Sessions | idle timeout, absolute lifetime, token lifetime, revocation latency | §12.3 |
| CF-13 | Cache classes | class name → lifetime; the cross-instance invalidation transport | §21.1 |
| CF-14 | Register | location of the task/finding register, id scheme, severity prefixes | one table `Id · Parent · Priority · Task · Status · Notes`; severities of §0.2 |
| CF-15 | Delivery | branch pattern, protected branches and pull-request targets, protected paths, the exact gate commands | §4.7 |
| CF-16 | Deployment | instance count (single or multi), data residency, which of SIEM/IAM/PAM/MFA the organization provides, internet boundary (none, outbound through proxy, open) | multi-instance assumed; residency per contract; no internet at runtime |
| CF-17 | Integrations | the integration catalogue, the internal mock server, the contract-example collection | none: required |
| CF-18 | Retention | technical log, audit log, security log, and backup retention | §22 |

A required entry that is missing blocks planning: the orchestrator asks for it before Stage 1 (§4.3).

## 1. Authority and decision order

### 1.1 Order

When requirements conflict, resolve them in this order:

1. law, safety, privacy, security, and data-integrity obligations;
2. explicit product-owner decisions;
3. repository and deployment constraints;
4. this document;
5. implementation preference and cost.

`[T1]` Never trade security, correctness, or data integrity for performance or convenience. Never invent a product decision to avoid asking a question: state the ambiguity, the conflicting rules, the recommended choice first, and the consequence of each choice, then ask the owner. With every request, say whether it conflicts with the system, another screen, another business scenario, or the technical side (schema, API contract, integrations, history, tests), naming what would break; say "none found" only after looking.

The server is authoritative for trust. The client is responsible for a fast, usable presentation. A client may predict or preview a result, but the server recomputes and validates every authoritative decision (§13.2).

### 1.2 Relaxing a rule

- A tier-4 or tier-5 rule of this document is relaxed when the owner's approval, the reason, the date, and the scope are recorded in the companion file.
- A `[T1]` rule is relaxed only by a **risk-acceptance record** in CF-07 with all six fields filled: (1) rule id, (2) risk owner, a named person, (3) compensating control, (4) environments covered, (5) review date at most 12 months ahead, (6) approval date from the security, privacy, or legal authority the organization requires. A record with any field empty, or past its review date, is not an acceptance: the AI follows the `[T1]` rule, lists the conflict under `RISKS` in its report, and finishes the rest of the work.
- `[T1]` An applicable law, regulation, contract, or safety obligation is never waived by an owner decision or a risk-acceptance record; the record can only cover an internal control.
- A tier-2 decision therefore never overrides tier 1 by instruction alone; it overrides an internal `[T1]` control only through a complete record.

## 2. Product baseline

### 2.1 Default product objectives

Use these when the project has not defined a stricter equivalent:

- work correctly at every entry of the viewport matrix (§2.2) without horizontal scrolling;
- support light and dark themes, localization, right-to-left layout where required, keyboard use, and accessible controls;
- minimize manual data entry by using approved cameras, readers, scanners, media devices, and external integrations, while preserving a secure manual fallback;
- provide real authentication, authorization, scoped permissions, and auditable account management; permissions and business options are data-driven where administrators must change them without redeploying code;
- make workflows configurable, persist their state and history, and show where work started, where it is now, and what can happen next (§9);
- provide reports and dashboards from authorized, aggregated data, each with a declared freshness and a performance budget (§3.2);
- provide offline capability only for explicitly classified operations, with durable synchronization and conflict handling (§21.2);
- provide an investigation trail for API calls, user actions, state changes, integration failures, and background work (§22);
- expose mutable operational settings through an authorized settings experience, with clear scope, search, effective value, and audit history (§8);
- isolate integrations, persistence, business logic, delivery, and shared UI so each can evolve without duplicating the same work (§6);
- keep runtime dependencies, assets, and integrations inside the approved network boundary (CF-16); an unapproved CDN, cloud mock, web font, telemetry endpoint, or public API is a hidden dependency and a defect.

### 2.2 Support matrices (default, CF-04)

**Viewport matrix.** Every screen is tested at each entry, in both themes, in RTL and LTR when the product is localized:

| Entry | CSS px (w × h) | Device class |
|---|---|---|
| V1 | 360 × 640 | phone, portrait |
| V2 | 412 × 915 | phone, large |
| V3 | 768 × 1024 | tablet, portrait |
| V4 | 1024 × 768 | tablet, landscape |
| V5 | 1366 × 768 | laptop |
| V6 | 1920 × 1080 | desktop |

Pass conditions per entry: `document.documentElement.scrollWidth <= window.innerWidth` after the first painted frame and after every transition has ended; content reflows at a 320 CSS px width and at 200 % zoom without two-dimensional scrolling (WCAG 1.4.10, 1.4.4); every interactive target is at least 24 × 24 CSS px (WCAG 2.5.8); text contrast ≥ 4.5:1 and non-text contrast ≥ 3:1 (WCAG 1.4.3, 1.4.11), measured against the nearest ancestor that sets the background; the focused element is visible and not obscured (WCAG 2.4.7, 2.4.11). "Any width" or "all sizes" in a requirement means these six entries.

**Browser and assistive-technology matrix.** Current and previous major versions of Chrome and Edge on Windows, Safari on macOS and iOS, Firefox ESR, Chrome on Android; screen readers NVDA with Chrome on Windows and VoiceOver with Safari on iOS; keyboard-only and touch on every entry. "Future browsers" means the next major version only, tested within 90 days of its release. Each matrix entry carries its last test date.

## 3. Non-functional quality contract

### 3.1 The NFR record

Non-functional requirements are acceptance criteria, not adjectives. Every requirement has eight fields: unique id, owner, priority, target (a number with a unit), workload (the load, data volume, and dependency state under which the target holds), measurement method, evidence location, and failure action. "High performance", "high availability", "scalable", "robust", and "secure" are category names, not requirements; a row that carries one without the eight fields is incomplete and blocks the gate.

### 3.2 Quality categories and proposed defaults (CF-05)

The project register holds at least one row per category. Each row below is a proposed default in status `proposed` until the owner approves its workload, exclusions, and evidence method; an approved row changes status to `approved` and may change its numbers.

| Id | Category | Metric | Proposed target | Workload | Evidence |
|---|---|---|---|---|---|
| NFR-PERF-01 | Performance | P95 / P99 latency of an interactive read (list or detail, ≤ 100 rows) | ≤ 1.0 s / ≤ 2.0 s | at `Rpeak` (§20.1), warm cache | load-test report |
| NFR-PERF-02 | Performance | P95 latency of a transactional write | ≤ 2.0 s | at `Rpeak` | load-test report |
| NFR-PERF-03 | Performance | 5xx responses per day | ≤ 0.1 % of requests | at `Rpeak` | APM / log query |
| NFR-PERF-04 | Performance | dashboard answer and declared freshness | P95 ≤ 3.0 s; freshness ≤ the `Derived` cache lifetime (§21.1) | at `Rpeak` | load-test report |
| NFR-CAP-01 | Capacity | sustained throughput for the stated burst | ≥ 1.30 × `Rpeak` within the latency and error budgets | burst duration of CF-05 | load-test report |
| NFR-AVL-01 | Availability | monthly uptime of the production entry point | ≥ 99.9 %, excluding announced maintenance ≤ 4 h per month | calendar month | monitoring |
| NFR-DR-01 | Recovery | RTO / RPO per critical capability | ≤ 4 h / ≤ 1 h | declared disaster | restore drill ≤ 180 days old |
| NFR-REL-01 | Reliability | background jobs failed after final retry / lost | ≤ 0.1 % per day / 0 | daily volume | job dashboard |
| NFR-SEC-01 | Security | open vulnerabilities in production | 0 critical; high fixed ≤ 30 days, critical ≤ 14 days | each scan | scan and patch report |
| NFR-SEC-02 | Security | penetration test | every 6 months, 0 open high findings at release | release | test report |
| NFR-ACC-01 | Accessibility | WCAG 2.2 AA (or the version CF-04 names) on the support matrix | 0 open A/AA failures | each matrix entry | audit report |
| NFR-COMP-01 | Compatibility | support-matrix entries passing | 100 % | each release | test run |
| NFR-OBS-01 | Observability | requests carrying the correlation header | 100 % | sample of ≥ 1 000 requests | log query |
| NFR-AUD-01 | Audit | authoritative state changes with an audit record | 100 %, retained ≥ 12 months, immutable | each release | test + retention policy |
| NFR-MNT-01 | Maintainability | build, full test suite, type check green; duplicate-concept findings | 100 % per merge; 0 | each merge | gate report |
| NFR-REL-02 | Release | changes through the controlled release process with rollback and evidence | 100 % | each release | delivery record |

### 3.3 Performance and capacity

Define performance per user journey and endpoint using P50/P95/P99 latency, throughput, error rate, concurrency, payload size, data volume, and dependency conditions. A target such as "sub-second to two seconds" is valid only after naming the percentile, the operation, the workload at which the percentile is measured, the payload, the warm or cold state, and the acceptable error rate.

Define availability as a measured service-level objective over a stated window, and RTO and RPO per critical capability, never one number for the whole system. Example values in a source document (99.9 % monthly, three seconds, four hours) are proposals (§3.2), not facts, until the owner approves them.

Capacity arithmetic and the complete-path rule are in §20.1; a capacity requirement is stated once, there.

### 3.4 Accessibility: POUR is mandatory

Conform to WCAG 2.2 AA by default, or the version and level the contract names if stricter or different (CF-04), and any applicable national design standard. Accessibility is tested, not claimed from a checklist.

- **Perceivable:** information and controls have text alternatives, captions or transcripts where needed, contrast as §2.2 measures it, scalable and reflowable presentation, non-color cues, and equivalent sight, sound, and touch paths.
- **Operable:** every function works with keyboard and the assistive input of the matrix; focus is visible and logical; targets meet §2.2; timing, motion, navigation, forms, and error recovery do not trap or exclude users.
- **Understandable:** language, labels, instructions, status messages, navigation, validation, and changes are predictable, readable, localized, and clear about how to recover from a mistake.
- **Robust:** semantic HTML, correct names, roles, and states, valid accessible relationships, progressive enhancement, and tested compatibility with every entry of the browser and assistive-technology matrix.

Run automated checks plus manual keyboard, screen-reader, zoom and reflow, contrast, reduced-motion, touch, and error-recovery tests for every matrix entry. A component is not accessible because it has an `aria-label`; its complete interaction must remain perceivable, operable, understandable, and robust.

### 3.5 UI and channel quality

- One coherent responsive interface across the support matrix and every approved channel.
- Localization and right-to-left layout never change physical or spatial coordinates, data formats, or keyboard order.
- UI configuration and low-code features are constrained by typed schemas, permission checks, versioning, validation, and rollback; arbitrary client-authored code never becomes production logic.
- Dashboards are personalized by authorized role and context, not by duplicating business rules in each screen.
- Sessions follow §12.3.
- Error messages are secure and understandable; technical detail stays in the log (§11.2).

## 4. Orchestrator AI working agreement

### 4.1 Duties

The orchestrator owns the final decision. Workers provide evidence, drafts, code, or criticism; their output is never accepted automatically. The orchestrator MUST:

- read the companion file, the repository instructions, and the relevant existing code before planning;
- search for an existing concept before adding a class, query, endpoint, component, hook, converter, validator, style, error, setting, or constant (§7);
- keep the request's scope explicit and reject unapproved enhancements (§4.4);
- inspect every worker result, diff, test result, and claimed measurement;
- run the final verification itself or label the result `UNVERIFIED`;
- enforce the worker classes and the identifier check (§4.2) before any source, prompt, or artifact leaves the machine;
- never claim a result is complete merely because files were created.

Every delegated task has a self-contained brief: repository path, branch, exact task, allowed files, forbidden files, commands, worker class, identifier-check result, write permission, expected evidence, and reporting format (numbers, not adjectives). A worker's "done" is a lead until its exit status and output are checked: after a push, the remote tip equals the local commit; after a start, the port answers and the health endpoint returns success; after a database operation, a row count.

### 4.2 Worker classes and the source boundary

CF-06 lists every model the orchestrator may call, by model id and class:

- **Class A, authorized:** an owner-paid, owner-run, or contract-verified service whose terms prohibit prompt retention for training. It may receive project source whole for an approved task. `[T1]` It never receives a credential, a configuration file carrying secrets, an authentication or key file, or a personal value; a review runs in a read-only sandbox.
- **Class B, every other model:** free tier, trial, terms unknown, or not listed. It receives only a specification the orchestrator wrote, or a redacted excerpt of at most 50 lines that passes the identifier check.

**Identifier check**, run by the orchestrator on its own machine before the artifact leaves it; the worker never decides whether an artifact is safe:

1. `IDS` = the distinct names matching `\b(class|interface|enum|record|struct|type)\s+[A-Z][A-Za-z0-9_]{3,}\b` in project source, plus every table name in `CREATE TABLE` statements of the deployment scripts; sorted, first 300, written to a local file.
2. `MATCHES` = the number of `IDS` entries that occur in the artifact as whole tokens.
3. The artifact passes only when `MATCHES = 0`. The brief records the command, `|IDS|`, `MATCHES`, the worker class, and the source scope.

Redaction deletes whole blocks; it never renames an identifier, a header, or punctuation. A finding that lands on a redacted span is discarded and re-checked against the real file. A class B artifact sent with `MATCHES > 0` is a gate failure even when the worker's findings were useful.

A skill file never holds a dollar sign followed by a digit, or the word ARGUMENTS after a dollar sign: the skill loader replaces them with the words of the invocation before the reader sees the text (a capture-group replacement in a boundary command was served as a literal word and made the check pass a file full of project names).

### 4.3 Stages

#### Stage 0 — classify and inspect

Classify the request as a defect, feature, refactor, investigation, documentation change, or operational action, and as trivial or non-trivial (§0.2). Record the desired outcome, affected systems, and risk. Read the authoritative requirements source (specification, decision log, approved design, requirements board) and the companion file; a required CF entry that is missing is asked for now. Inspect the repository, current status, call paths, conventions, tests, and configuration before proposing a change. Ask every ambiguity now, grouped, choices laid out, recommended choice first.

#### Stage 1 — write a measurable plan

For a non-trivial change, write a plan:

```text
GOAL          one sentence
SCOPE         what is included and excluded
FILES         exact files or modules expected to change; every other file is hands-off
REQUIREMENTS  numbered, observable conditions, each with a number or a named test point
DESIGN        authority split, data flow, failure behavior, dependencies, what is reused and what is new
TESTS         tests to add or run; the first new test is shown failing before the change
DONE WHEN     the exact verification evidence
RISKS         rollback, compatibility, security, performance; conflicts with other screens or scenarios
```

Replace "fast", "proper", "visible", "flexible", "clearly", and "any size" with a metric, a limit, or a finite set of tested conditions (§2.2). A rule that spans an infinite state space names its sample points. A ratio or budget states its denominator as an exact measured number. A requirement that cannot be tested is incomplete.

#### Stage 2 — adversarial review before code

For a non-trivial change, a reviewer of a different model than the author (§4.6) reviews the plan before implementation and looks for:

- contradictory requirements;
- missing authorization, validation, or failure states;
- requirements that are impossible or infinite to prove;
- unbounded performance or data assumptions;
- a requirement that can be satisfied in name but not in effect;
- arithmetic that clips, overflows, races, or exceeds a stated limit.

Each finding names the requirement, explains when it fails, and provides the exact replacement requirement. The review does not report what is already correct. The orchestrator patches the plan with what survives its own judgment and records each rejected finding with its reason.

#### Stage 3 — implement in small vertical slices

Implement the smallest complete slice: contract, server rule, data access, UI state, tests, and observability as one coherent change. Keep independent slices in separate work areas. Do not begin a second implementation of the same concept while the first is under review. The coder's report lists every new query, class, method, converter, helper, component, hook, style rule, label key, setting, error, and endpoint, with what was searched first and why nothing existing fit, and everything the change left unused and deleted (§24).

#### Stage 4 — hunt defects in the written code

The first hunt is the real input through the real path: a real-shaped payload, image, row set, file, browser interaction, or external response, with the result read field by field. A unit test or a model review misses a parser that returns a plausible but wrong value; the static presence of a route, flag, CSS rule, or method is not proof that the feature works.

Then the orchestrator reads the whole diff line by line. A delegated hunt by a second model (§4.6) is owed when the change touches one of the four high-risk areas, and otherwise skipped with the reason stated in one clause:

- API contracts;
- database schema and migrations;
- concurrency and retries;
- authorization and data exposure.

Every hunt also checks actual rendering at the matrix entries the change affects, slow or failed dependencies, logs, and operational recovery. A finding is accepted only after it is reproduced or measured against the requirement.

#### Stage 5 — gate and report

Run the complete applicable verification set on the exact tree that will be delivered: build, type check, lint, unit tests, integration and contract tests, end-to-end tests, migration checks on every supported provider, security checks, performance checks when a budget is affected, and a browser or runtime check. Also:

- `git status --porcelain` shows nothing outside the allowed files;
- an environment-value scan of source (hostnames, IP addresses, drive letters, `localhost`, credentials) returns only guarded defaults, each classified (§8.4);
- every class name a component asks for is defined in a stylesheet; every new concept in the coder's list has no existing equivalent (§7);
- the old shape of anything replaced exists nowhere but the shared file;
- the merged diff deletes what it left unused (§24).

Report the commands, exit codes, test counts before and after, the tree id, and every `UNVERIFIED` item. A gate result is reused only for an identical tree id.

### 4.4 Requirements, approval, and the work register

- Record every requested feature, defect, scenario, and long-running task in the register (CF-14) as not done before work starts; it becomes done only when verification evidence closes it, and the note says how. There is no third status. A delivery action (commit, push, merge, branch, start or stop) or a database or infrastructure operation is never a row.
- Record every confirmed finding from a review, test, gate, or investigation with severity, evidence, affected requirement, and disposition, the moment it is confirmed, whether or not it will be fixed now. A report, a lane note, or a code comment never replaces the row. A finding rejected after checking gets no row, and the answer says why.
- Separate defects from enhancements. A defect restores approved behavior; an enhancement adds or changes behavior, UI, settings, data, or architecture, including a clean-up, a refactor, or a speed-up. An enhancement is suggested with a plain explanation of what changes, what a user sees differently, why, the cost, and what it conflicts with; its plan, review, and code start only after the owner approves it. A decision taken while writing a plan that goes beyond the row is itself an enhancement: stop and ask.
- Before a lane starts coding, show the owner its intended additions, removals, visible effects, risks, and verification. A later decision that expands the agreed scope is a new enhancement.
- When the requirements source conflicts with the code or another source, record the conflict and resolve it with the owner before implementation.
- Keep business scenarios as executable test scenarios: actors, setup, steps, expected outcome, data changes, notifications, and live verification.

### 4.5 Delegation, parallel lanes, time caps, and cost

- Independent work runs in parallel lanes only when file ownership, database scope, and side effects do not overlap; work that touches the same source or shared schema runs in one ordered lane. Default: at most 5 lanes at once, each in its own worktree.
- Every lane has a stable number kept for its life, a self-contained brief, a status word (Spec, In progress, Waiting, Done, Closed, Not started, On hold), scope, evidence, and the rows it carries. A lane status report is one table, one row per lane, every open register row present. One gate reviews a merged batch; default: at most 5 finished lanes per gate.
- **Time caps:** a reviewer or hunter that has not written its reply file within 10 minutes, and any other worker silent for 5 minutes, is stopped; the step is done locally or marked `UNVERIFIED`, and the closing answer says so in one clause. The orchestrator never polls a worker; it waits for the completion signal or the cap. A capped worker is not re-run on the same input.
- A worker may report, search, run an approved command, or implement an approved slice according to its role; it does not make product decisions. A worker that is not the coder never creates, edits, or deletes a source file, and the orchestrator checks `git status` after it.
- Use the cheapest tool that is sufficient, but never skip a verification step this document names to save time, tokens, or money.
- `[T1]` Irreversible actions (commit, push, merge, deploy, destructive migration, data deletion, database reset) require the owner's explicit authorization for that action in that message. Never force-push; never update a protected branch directly.

### 4.6 Review contracts

**Specification review (Stage 2).** Report at most four real findings, hardest first. Each finding is one line: the quoted requirement, the defect, and when it fails; followed by exact replacement or additional requirement text, with numbers, named matrices, finite test cases, and explicit pass/fail evidence.

**Code hunt (Stage 4).** Inspect the implementation, never restate the specification. Report at most five confirmed findings, hardest first. Each finding names file and line, what breaks, and the violated requirement; followed by exact replacement code or `NO FIX — <one line why>`.

Both: do not report what is already correct, do not invent a requirement, and do not treat a model's opinion as a measurement.

**Terminal reply, time, rounds, independence, confirmation:**

- A zero-finding specification review replies exactly `SOUND — no exploitable gaps found.`; a zero-finding code hunt replies exactly `CLEAN — no defects found.` Any other zero-finding reply (empty output, no file, an apology, a refusal, a restatement) is `REVIEW FAILED — <reason>` and never a clean result.
- The time caps of §4.5 apply; a stopped reviewer is `REVIEW FAILED — silent after 10 min`.
- Specification review: at most 3 rounds, stopping at the first round with zero confirmed findings. Code hunt: at most 2 rounds. A round that reaches its cap is never the last round. Findings past the cap are listed as one-line titles under `NOT EXPANDED`, and each still gets a register row.
- No model id both reviews a specification and hunts the code built from it. At least one reviewer in each stage is a model other than the artifact's author. The report names the model id per stage. When no such model is available, the stage is recorded `SELF-REVIEWED` and counts as `UNVERIFIED` at the gate.
- A finding is confirmed only when the orchestrator reproduces it against the quoted text or measures it in the running system; the quote or the measurement sits beside the finding.

### 4.7 Safe delivery workflow

When the project uses protected branches and pull requests (CF-15):

1. inspect status, current branch, worktrees, remotes, and unfinished merges before changing anything; stop on an unfinished merge, rebase, or cherry-pick;
2. commit only approved application code, migrations, deployment scripts, documentation, tests, and register changes; `[T1]` never credentials, exports, scratch files, generated evidence, or local launch files; a stray file is left out and reported, never deleted; the message names the register rows it closes;
3. merge the primary target into the work branch and resolve conflicts hunk by hunk from both sides, never one side wholesale and never a resolution that drops a test; a conflict in a protected path (migrations, schema scripts, data dictionary) aborts the merge and stops the sequence;
4. run the complete gate (§4.3 Stage 5) against the exact tree that will be pushed and record its tree id;
5. push normally with upstream tracking, verify the remote tip equals the local tip, and `[T1]` never force-push;
6. for each further target, a helper branch (`<work branch>-<target>`) holds that target's conflict resolution; a helper is merged into nothing but its target and is never the source for another target; its tree passes the same gate before it is pushed;
7. create or update the pull request per target with the rows closed, the checks with their numbers and tree id, and what is not true yet; then stop and wait for the owner to approve and complete it. Never merge, vote, or start the next branch automatically.

## 5. Solution architecture package and traceability

For a system of meaningful size, architecture is a set of living, versioned documents, not a diagram created once:

1. **Business Requirements (BRD):** problem, objectives, stakeholders, processes, scope, exclusions, benefits, business rules, success criteria.
2. **Functional Requirements (FRS):** what the system does, with unique ids, actors, permissions, inputs, outputs, notifications, state changes, and acceptance tests.
3. **Non-Functional Requirements (NFR):** the register of §3, covering availability, latency, throughput, scalability, security, privacy, residency, reliability, backup and recovery, monitoring, audit, maintainability, accessibility, compatibility, and evidence.
4. **High-Level Design (HLD):** current and target architecture, users and channels, components, gateways, integrations, identity, data stores, trust boundaries, deployment, network zones, high availability, disaster recovery, risks, decisions, cost and sizing.
5. **Low-Level Design (LLD):** component responsibilities, dependencies, versions, configuration, API fields, statuses, timeouts, rate limits, idempotency, database objects, indexes, constraints, identity flows, network rules, deployment sequence, rollback, logs, alerts, backups, security controls.
6. **Supporting documents:** ADRs, threat model, security architecture, data architecture, integration design, deployment design, disaster-recovery and business-continuity plan, requirements traceability matrix, bill of materials, operational runbook, migration and cutover plan, support model.

Every architecture artifact has a document id, version, status, owner, reviewers, approvers, revision history, and links to the requirements and evidence it satisfies (this document carries its own at the top). The HLD explains the approved shape and trade-offs; the LLD is implementable without another major architecture decision. Sizing and cost assumptions (users, transactions, storage, compute, licenses, support, growth) are recorded with the owner who revalidates them.

Use diagrams that match the decision: context, logical and application components, integration and data flows, deployment, network and trust zones, security, high availability, disaster recovery. A diagram is evidence only when its labels agree with the written contracts and the deployed configuration.

```text
Business requirements
  -> functional and non-functional requirements
  -> current-state assessment
  -> options and technology evaluation
  -> HLD and security review
  -> approval
  -> LLD
  -> implementation and testing
  -> operational handover
  -> controlled production release
```

Every requirement maps to an architecture component, an implementation task, a test, a security control, an operational procedure, and evidence. Every major component has a purpose, responsibility, owner, technology, dependencies, capacity assumption, failure mode, and support procedure. Each architecture decision records alternatives, rationale, consequences, and the date it is revisited.

The Solution Architect, or the equivalent owner, is responsible for scope and boundaries, option evaluation, security and compliance, data flows, integrations, risks, dependencies, traceability, cross-team review, approval evidence, and keeping the documents synchronized with the delivered system.

## 6. Architecture and dependency direction

### 6.1 Boundaries

```text
UI / delivery  ->  application/use cases  ->  domain rules
                         |                         |
                         v                         v
                    ports/interfaces  <-  infrastructure/adapters
                         |
                         v
                 databases, queues, external systems
```

The names may differ; the direction may not:

- the domain depends on no UI framework, transport, database engine, search engine, job scheduler, real-time or media library (in the default profile: not on React, HTTP, Oracle, SQL Server, Elasticsearch, Hangfire, SignalR, or WebRTC);
- controllers and hubs translate transport concerns and call application services; they contain no business rule;
- the data layer owns database queries and persistence details (§10.3);
- integration adapters own external protocols and mapping (§18);
- background jobs call application services and never duplicate request logic;
- the client calls the server only through its shared endpoint functions and hooks (§13.1).

### 6.2 Separation of concerns and file organization

Separation of concerns is a design constraint, not a preference. Each layer, module, class, and function has one reason to change. Presentation, application, domain rules, workflow, persistence, integration, transport contracts, mapping, validation, configuration, and observability stay separate and communicate through explicit contracts.

Server code:

- every top-level class, interface, enum, record, struct, or delegate is in its own file named exactly after it; unrelated types never share a file;
- a file named `Models`, `Types`, `Common`, `Helpers`, or `Misc` is a dumping ground and a defect;
- file paths and namespaces follow the owning bounded context and layer; a contract lives at the boundary that owns it and is never copied into another layer;
- a partial type spans files only where a framework or generated-code boundary requires it; generated files stay isolated and carry no handwritten logic;
- tests: one test class per file, test names describing one behavior, shared fixtures and builders in their own files.

Client code:

- one component per file, named after it, with its props type beside it;
- every server contract type is declared once, in the one shared contract module;
- shared components, hooks, helpers, and labels live in their shared folders (§13.1); a screen never carries a private copy.

Both:

- composition and dependency injection over inheritance; a type depends on abstractions at a boundary and never reaches through layers for a hidden service or data context;
- each file lives with the tier that owns it: client assets, TypeScript, styles, browser tests, and the client build configuration under the client; server code, migrations, SQL, server configuration, and server tests under the server. When the server must ship a web asset, it references the client file at build time rather than holding a copy;
- the service graph is validated for every registration and environment switch: build with scope validation, resolve every named service path, and test both sides of every registration branch. A successful compile is not proof that startup can construct the graph;
- no interface, layer, mediator, event bus, repository, or pattern exists to look sophisticated; an abstraction removes a real coupling, supports a real variant, or provides a test seam; a layer with one implementation and no second use in sight is removed.

### 6.3 Pattern selection

| Need | Pattern | Rule |
|---|---|---|
| One contract with several algorithms | Strategy | Select by data or configuration; keep the caller stable. |
| External API or legacy protocol | Adapter / anti-corruption layer | Keep external names and quirks at the boundary. |
| Controlled creation of related objects | Factory | Only when creation has real policy or variants. |
| Cross-cutting behavior | Decorator / middleware | Keep ordering explicit and tested. |
| Reusable validation or query predicate | Specification | Composable, free of transport concerns. |
| Domain notification | Domain event | Persisted or delivered reliably; never an invisible control flow. |
| Transactional persistence | Unit of work | Only when the transaction boundary is genuinely shared. |
| Long-running process | Workflow engine (§9) | Persist state, transitions, actor, timestamps, failure reason. |

Prefer plain composition when a pattern would have one implementation, one caller, or no independently changing behavior.

## 7. One concept, one source of truth

One kind of thing has one spelling, one format, one owner, and one path: status values, error codes, permissions, routes, DTOs, query keys, formatters, labels, settings, business rules, converters, UI controls, units, date and number formats, and the way a screen says "all" or "none".

Before adding anything:

1. search for the existing concept and every consumer;
2. extend the shared implementation when the concept is the same;
3. add a parameter or a strategy when only the data or the algorithm varies;
4. create a new abstraction only when the concept is genuinely different;
5. remove the old path when the new path replaces it.

Never write the same SELECT, insert, mapping, calculation, authorization rule, formatter, component, or API call twice. Fix a defect at the highest shared level that owns the concept, never only where it was reported; find every consumer first. A new item appears in the work report with what was searched and why nothing existing fit; the gate checks each item against the codebase, and a duplicate fails the gate and gets a register row.

A shared shape is a component, never a CSS class: nothing checks that a screen spelled a class right, and a misspelled class renders silently as nothing. A grid of read-only panels or tiles that merely resembles a form stays a plain class.

Reusable utility modules exist for repeated technical operations with a stable meaning, grouped by responsibility so they can be found and tested; a generic `Utils` dumping ground and a business rule hidden in a vaguely named utility are defects.

Each reference concept has one representation. A field that names a catalogue row uses one documented foreign-key approach; free text, magic numbers, English keywords, and a second lookup table for the same meaning never coexist. Closed values are rejected at the boundary; a natural key or legacy code belongs at the adapter edge, never as a second domain convention. A difference an engine or a legacy system forces is one approach with a recorded exception in the column, the comment, or the adapter that owns it.

This is not a license to over-abstract: share what is the same concept, add a prop or a parameter where one consumer differs, and never merge unrelated code because it looks alike.

## 8. Business rules and configuration

### 8.1 Where logic lives

Business rules live in the application and domain layers. `[T1]` No database holds logic: no stored procedure, function, package, trigger, or computed column carrying a business expression, in the product's schema, in any simulation schema, or in anything the product installs in a partner's database; a deployment script creates tables, keys, indexes, sequences, and descriptions, nothing that runs. The client holds no business rule: what is allowed, what happens next, a deadline, a count of attempts, a derived value are decided on the server and returned (§13.2); the client keeps layout, formatting, show/hide from a flag the server sent, input masks, and the shape check of a field before sending, which the server repeats.

### 8.2 Business decisions are data

A business decision is data when it varies by customer, site, role, environment, workflow, or time. The code stays generic; the decision lives in a typed catalogue, a configuration record, or a strategy selected by a column. Each business code is spelled once, in its catalogue (an enum, a constants class, the seed); everything else refers to the catalogue, and a string literal equal to a business code anywhere else is a defect, detected by a test that scans the source. Generic code (the workflow engine, shared UI components) names no business code at all, not even through its catalogue. What the data already models is read from the data, never repeated in code: where a case goes, who may act on a step, what is switched on, what a code means.

### 8.3 Settings

Configuration has a clear owner and scope:

- immutable startup settings may come from deployment configuration; what cannot move out of it is enumerated in one documented bootstrap list, and nothing else lives there;
- every other mutable operational setting lives in the authorized settings store and is editable through the settings experience, with secret values stored encrypted, shown masked, revealed only with an explicit permission and an audit line, saved with "keep old value" semantics, and with a clear missing-required-setting state that blocks the dependent feature, not the whole system;
- `[T1]` secrets live in the approved secret mechanism named in the companion file and are never logged, returned, printed, or pasted;
- system-wide (general) settings and business/site settings are separate models, organized by responsibility (integrations, identity and security, infrastructure, interface, monitoring, risk), searchable by name in each language, description, category, and related functionality; an empty or misleading category is removed;
- a business setting has a default plus an optional per-site override, in both directions for a Boolean; the effective value is explicit: inherited, override enabled, override disabled, or override configured;
- removing an override restores the current default, and changing the default changes every inheriting site without rewriting rows; both are visible to every application instance within the limit of §21.1;
- every setting has a type, validation, description, owner, audit trail, and safe failure behavior;
- the settings screen is a projection of one authoritative settings model, never a second definition; when a setting is reviewed or changed, the complete path is inspected: catalogue, model, API, client, configuration files, consumers, inheritance, validation, tests, and hidden, duplicated, misclassified, or differently named settings are corrected.

### 8.4 Build once, configure per environment

Nothing that differs between environments lives in source: hosts, URLs, ports, domains, database names and providers, connection strings, paths, storage locations, API and integration endpoints, CORS origins, timeouts, retry policies, cache durations, feature flags, credentials, certificates, broker addresses, mail servers, proxies, logging destinations, limits, schedules, integration switches. Bind a named options object; never read a magic string at a call site. A missing required value stops the start; it never falls back to a developer's machine, and a default never carries a credential. A default in code is allowed only where configuration wins over it and the default is harmless. The gate's environment-value scan (§4.3 Stage 5) classifies every hit: guarded default, deployment file, dev-server config, or violation. The client receives its configuration from the server at sign-in; the only build-time client value is the API base URL. Nothing at runtime reaches an address outside the boundary CF-16 records.

## 9. Workflow, queues, reporting, and dashboards

### 9.1 Applicability (CF-08)

A system is **workflow-governed** when it has at least one business process with at least two states, at least one human-performed step, and at least one transition selected by role, data, or time. A workflow-governed system runs every such process through one workflow engine. A status flag, an `if`/`switch` on state in a controller, job, or screen, scattered status columns, or duplicated transitions are a second implementation and a defect. A system with zero such processes records `WORKFLOW: none — <date> — <owner>` in CF-08, and §9.2–§9.3 do not apply until a change adds a qualifying process, which reopens the record.

Evidence: CF-08 lists every workflow-governed process with its definition id, or carries the `WORKFLOW: none` line. The gate checks every persisted state field that drives a human-performed transition: it maps to one listed process, or the gate fails.

### 9.2 The engine

The workflow engine is its own bounded subsystem with a stable contract, independent tests, and no business code in it (§8.2). It provides:

- versioned definitions of typed steps, transitions, guards, conditions, roles, permissions, assignments, deadlines, timers, escalation, notifications, and terminal states;
- a safe rule and condition model validated and evaluated server-side; configuration changes behavior without redeploying code and never executes administrator-supplied code;
- draft, validate, publish, activate, deprecate, rollback, and effective-version operations with authorization, approval, audit, and an immutable definition history; publishing creates an immutable version only after validation and approval; activation is atomic per scope and raises a version-change event; when instances disagree about the active version of a scope, the engine rejects new transitions for that scope and raises an alert rather than evaluating a partial definition;
- a default definition plus scoped overrides only where the product requires them, with the effective version visible;
- a runtime that persists each instance with current state, context, actor, timestamps, definition version, pending work, retries, failure reason, and correlation id;
- transactional, idempotent commands for start, advance, approve, reject, assign, claim, release, return, cancel, suspend, resume, and retry; a declared concurrency token prevents two actors from advancing one instance; the loser receives a conflict (§11.2);
- a migration policy for active instances when a definition changes: each instance stays pinned to its version or migrates through a tested plan; publication is rejected when neither is safe; history is never reinterpreted; rollback publishes a new version and never edits history;
- extension points for domain actions and integrations through adapters, while the engine keeps ownership of transitions, invariants, history, and authorization;
- durable outbox delivery for notifications and integrations with retries, deduplication, dead-letter handling, and a stated rule for unavailable delivery;
- validation and simulation that detect unreachable steps, invalid transitions, dead ends, permission gaps, unsafe cycles, missing handlers, impossible deadlines, and incompatible versions before publication;
- operational views for definition versions, active instances, queues, SLA timers, failures, retries, stuck work, and audit history, each behind an explicit permission.

The engine exposes one authoritative transition decision to HTTP, real-time hubs, background jobs, scheduled work, and clients. A screen displays the permitted actions the server returned; it never computes them.

### 9.3 Queues and distribution: one model

Every piece of work waiting for a person is a work item in the workflow queues; no screen or feature keeps a queue of its own. Choosing a desk for a case, an owner for a request, or a reviewer for a referral are all distributions of the same model:

1. one work-item store;
2. one distributor with pluggable strategies (least load, longest since last item, by lane, by priority, by free capacity); the strategy is data on the queue, and a new strategy is one class plus its catalogue value;
3. one availability rule (a live connection, a status, the required role at the scope), with any exception recorded as data on the queue, never as code;
4. capacity per queue (items an assignee holds at once; empty = unlimited) and return-on-absence per queue (minutes after disconnect before items return; empty = never);
5. a claim is a conditional update on a declared concurrency token, so two assignees never receive the same item; a returned item keeps its waiting time;
6. every give, take, release, return, and failure is an immutable history line (who, when, why) readable on the item;
7. two notifications: "assigned to you" to the assignee, "the queue changed" to the queue's scope group (§14).

A queue, a distribution, or an availability check written outside this model is a finding with a register row.

### 9.4 Reporting and dashboards

Report definitions, filters, columns, permissions, and output formats have one authoritative model. Reports run against authorized projections, page or stream large results, and never accept SQL from the browser. Dashboards use server-side aggregation, declare their freshness (§3.2 NFR-PERF-04), and expose failures and data gaps rather than displaying plausible zeros. A dashboard answer is cached for its refresh interval so that N viewers cost one query (§21.1).

## 10. Database

### 10.1 Schema

- Every table the product creates has its own surrogate `ID` as the primary key and the first column; a natural key is a unique constraint, never the primary key, and no composite primary key is built from the row's own key columns. A legacy or partner table is not the product's schema (§10.5).
- Every table and mapped column carries its description in the product's business language: what the value is, its format or unit, an enum's code list, and "UTC" for timestamps; the description lives in the entity metadata and in the deployment scripts and data dictionary, generated from one source.
- Every `*_CODE` or reference column naming a catalogue row is a foreign key or an id; the exceptions are listed, with their reasons, in the data dictionary.
- Timestamps are stored in UTC and converted only at the display boundary.
- Uniqueness, required values, ranges, and relationships are constraints, not conventions.
- A schema change is one entity edit plus one migration per supported provider plus the deployment scripts and the data dictionary, produced by one tool and committed together. `[T1]` An applied migration is never edited; a new migration follows. Nothing creates a column, index, or table outside the entities.
- Schema changes are additive or explicitly versioned, reversible where feasible, and tested against a representative existing database.
- Data and code with no consumer are retired in the same change: no dead column, index, permission, setting, endpoint, or file (§24).

### 10.2 Providers

For every supported provider (default profile: Oracle and SQL Server):

- application and domain code is provider-neutral; provider-specific SQL, types, error numbers, identity and sequence details, and tuning live in the data layer only, in the one conventions and error-mapping place;
- migrations and every changed query are run on every supported provider before the gate passes;
- `[T1]` data access uses bind parameters; user input is never concatenated into SQL;
- queries select only required columns, project to DTOs, avoid N+1, and aggregate and count in SQL; generated SQL and execution plans are inspected for important queries;
- every index has an owner, a selectivity reason, a write-cost note, and removal criteria;
- Oracle specifics (byte versus character length semantics, empty string as NULL, time zones, CLOB/BLOB storage, identifier limits, sequence or identity generation) and the equivalents of any other provider are handled at the adapter boundary.

### 10.3 Data access has one home

Each table has one repository class in the data layer that owns its reads and writes: queries only, returning rows or records declared beside it. Services, jobs, and controllers depend on its interface and never write LINQ or SQL against that table elsewhere; a test fails on LINQ or SQL against a table outside its repository. A business rule a query needs (which statuses are alive, a site's waiting rule) stays in the logic layer and is passed in as an argument; the data layer names no business code. A legacy or partner database follows the same rule with its own repositories beside its own context.

### 10.4 Reference data, seeding, and startup

- Every lookup, role, permission, status, code, initial configuration row, and other reference value has one catalogue and is written by the seeder, in the same change that adds its consumer; never by hand, by script, or by a migration. A migration changes schema; a one-time data correction of a row the seed itself wrote is the only data it may carry.
- Re-running the seed is safe: create what is missing, fill what is empty, leave edits a person saved or published alone. A second startup against the same database writes nothing (tested). A startup correction runs once, records that it ran, and never touches a row a person saved.
- A row the code stops reading is retired by the seed in the same change.
- Large lists are data files with a catalogue class, not code.
- The check is an empty database: create one, start against it, compare row counts with a working installation. Also test an existing database, partial reference data, repeated startup, migration parity, rollback and forward compatibility, and every supported provider.

### 10.5 Legacy and partner databases

A legacy or partner database is an external contract. `[T1]` Nothing the product ships creates, alters, or drops anything in it: no table, column, index, view, sequence, grant, trigger, or script, not even an optional one for its administrator. The product reads its existing tables and writes rows into its existing tables only at the integration points the owner enumerated, through its own adapter, context, and repositories, with no migrations. A record sent to it is never modified, re-read, compared, or repaired afterwards to make local state look correct; what the product must remember about the exchange (a delivery log, an idempotency record) lives in the product's own database. A simulation of a legacy database exists only on the one environment CF-03 allows, created from shipped scripts, by the schema's owner, and never on a partner's server.

## 11. API and error contract

### 11.1 Envelope (default, CF-10)

One contract across the product. If a contract exists, preserve it; otherwise:

```jsonc
// 2xx
{ "data": { }, "count": 95 }        // count only when the endpoint pages
// a write with nothing to return answers 204 with no body
// 4xx / 5xx, never a data key
{ "errors": [ { "code": "VL00012", "message": "…", "details": [ { "field": "plate", "message": "…" } ] } ] }
```

- HTTP status carries transport semantics; the application error code is immutable and used for support and localization.
- `details` is `[{ field, message }]`, present only on a validation failure that names fields.
- Banned on the wire: `isSuccess`, `success`, `statusCode`, `pagesCount`, a correlation or reference id in the body, `controller`, `action`, handler, service, query, assembly, procedure, or stack names, and any success sentence: the screen owns the wording of a confirmation.
- Every response, success or failure, carries the correlation header (default `X-Correlation-Id`); middleware sets it once and re-sets it after any rewrite.
- Every response field has a consumer and a documented meaning; a field is never added because another API has it.
- DTOs only, never a persistence entity; only data the caller is authorized to see and only fields the client needs; projection happens in the query.
- Every list is paged with the server's ceiling (default 100 rows; default page 20); a request above the ceiling is served the ceiling; `count` is the rows matching across all pages; cursor or keyset pagination for very large sets.
- Idempotency keys for retryable create and command operations where a duplicate would matter.
- Versioning and compatibility rules are defined before a public contract changes.
- Every input is validated on the server: type, length, range, enum, ownership, file content, and business invariants, whatever the screen already checked.

### 11.2 Errors and status map

Every error is declared once in the central catalogue and raised from there; an exception is never constructed at a call site, and a controller never assembles error JSON. Default code format `^[A-Z]{2}[0-9]{5}$`: two letters for the category, five digits numbered contiguously per category, a message in the product's language with positional placeholders. Default categories: `VL` validation, `BS` business rule, `DT` not found, `AU` unauthenticated, `FB` forbidden, `CF` conflict, `IN` integration, `SY` system. A released code is never renumbered or reused. The matched controller and action go to the log line, never to the wire.

| Status | When |
|---|---|
| 400 | the request itself is malformed |
| 401 | authentication missing or refused |
| 403 | authenticated, not permitted |
| 404 | no such resource, or its existence must not be disclosed |
| 409 | conflicts with current state: a concurrency token lost, a value taken |
| 412 | an explicit precondition failed |
| 422 | understood and well-formed, but a domain rule refuses it |
| 500 | unexpected server failure |
| 502 | an upstream system returned an invalid response |
| 503 | temporarily unable to serve |
| 504 | an upstream system did not answer in time |

A request that never reaches an action (missing parameter, unparseable body) still answers in the contract. `[T1]` An unexpected exception says nothing to the caller: no type name, stack frame, SQL, path, internal URL, credential, or token; the detail goes to the log under the correlation id. The status map is tested by the contract tests.

### 11.3 Documentation

The published API description is generated from the code and describes the actual endpoints and response types; no second hand-maintained list exists. A new endpoint declares its non-standard responses so the generated description is right, is never excluded from the description unless it is genuinely not part of the API, and is read on the reference page as part of the gate.

### 11.4 GraphQL

GraphQL is used only when its query flexibility solves a measured problem. It never bypasses authorization, pagination, DTO boundaries, query limits, or server-side validation.

## 12. Security, privacy, and identity

### 12.1 Controls

Every endpoint, hub method, job trigger, and file operation is authenticated, or explicitly anonymous with a documented reason beside it. Authorization is checked server-side at the resource, action, scope (tenant, site, port, department), and field-sensitivity level, and a resource is fetched by id only together with the caller's right to it.

- `[T1]` validate and normalize input; parameterized data access only;
- `[T1]` protect against XSS, CSRF where applicable, SSRF, injection, insecure direct object references, unsafe deserialization, and path traversal;
- CORS is narrow; cookies are `Secure`, `HttpOnly`, with an intentional `SameSite`, domain, and path; TLS, content-security policy, and security headers are configured and tested;
- `[T1]` never put a secret, token, password, connection string, personal value, or private payload in a URL, a log, an exception message, a screenshot, a test fixture, or a client bundle;
- sensitive values are encrypted at rest and masked by default; revealing one requires an explicit permission and an audit line;
- uploads are validated by size (default ≤ 10 MB per file, CF-11), an allow-list of types, content sniffing, a server-generated storage name, and server-chosen serving headers; a file is never served with the type the client chose;
- expensive or externally connected operations are rate-limited and bounded by CF-11 settings; a missing limit stops the start;
- security events are logged without the secret or the full sensitive payload;
- retention and deletion rules for personal data are defined per data class (CF-18).

### 12.2 Scopes and access model

The scope model is defined once (CF-09). An "all scopes" permission enumerates the active scopes the user may act on; a more specific grant never silently contradicts it, and the wider grant wins. A screen that needs a scope asks for it explicitly; a screen that aggregates across scopes says so and enforces the corresponding permission; a screen that needs none shows none. The project uses one access model, RBAC or ABAC; a second layer of allow/deny policies that can contradict a role's grant is a defect.

### 12.3 Sessions (default, CF-12)

Session identifiers are random, unguessable, scoped, and regenerated after sign-in and after any privilege change. Defaults: idle timeout 30 minutes; absolute lifetime 12 hours; access-token lifetime ≤ 60 minutes with refresh rotation on use; a revocation or permission change is effective on every instance within 60 seconds (§21.1); multi-channel sessions are listed and revocable by the user and an administrator. APIs use an approved identity protocol (OAuth 2.0 / OIDC) and gateway policy where the organization provides them. Privileged access uses MFA and PAM; where CF-16 records that the organization provides neither, the compensating control is a `[T1]` risk-acceptance record (§1.2). Security logs are access-controlled, encrypted, tamper-evident or immutable where required, retained per CF-18, and forwarded to the SIEM CF-16 names.

### 12.4 Browser device and workstation identity

A browser exposes no trustworthy hardware identity. User agent, fonts, canvas, audio, IP address, and fingerprints are unstable, shared by several people, and privacy-sensitive; they are never the identity of a managed workstation. WebAuthn and passkeys authenticate a person, not a shared PC; they are not device identity either.

When the product must recognize a shared company workstation:

- use managed-device claims or the organization's device-management integration when it controls the PCs;
- otherwise use an explicit registration flow with a random identifier and a non-extractable browser-held private key (WebCrypto, stored in IndexedDB) or a secure registration cookie;
- store only a server-generated device record and public key; never trust a client-supplied device name or id by itself;
- re-identify by a server challenge and a signature; support revocation and re-registration; record who registered the device;
- device recognition is routing and context, never authentication; every user still signs in and is authorized;
- design for several users on one workstation, cleared browser data, private browsing, browser replacement, key loss, and shared devices;
- never block the application when recognition is unavailable; offer an explicit, authorized fallback.

## 13. Client profile: React, TypeScript, and Vite

### 13.1 Rules

Components have one responsibility and explicit props. Reusable components live in the shared UI layer, reusable logic in hooks and utilities, every server call in one endpoint function in the one endpoint module, every server resource behind one hook with its key from the one query-key module, every contract type in the one shared contract module, every label in the one localization file. A screen never calls the transport directly, never writes its own query key, and never carries a private copy of a component, a format helper, a label, or a permission check; a test fails on a direct call or an inline key once a resource has its hook.

- strict TypeScript; `tsc --noEmit` is a required gate; `any` never silences a real type problem; unknown values are narrowed at boundaries;
- server state is separate from local UI state; query caches are invalidated or updated after every write;
- every user action handles loading, empty, error, success, retry, disabled, and permission-denied states; nothing waits silently;
- messages are clear sentences from the localization file saying what happened and what to do, never a raw technical error;
- stable keys, no unnecessary effects, every subscription, timer, and listener cleaned up, no state mutation;
- error boundaries for recoverable failures and one global unhandled-error path;
- route-level code splitting: sign-in, the shell, and the first screen are eager, everything else loads on first open; the production entry chunk is inspected after every dependency change;
- `[T1]` build-time environment variables are public; no secret in them or in the bundle; the API base URL is the only build-time value, and all other client configuration comes from the server;
- container-aware responsive layout, keyboard navigation, visible focus, semantic HTML, a label on every control, ARIA only where semantics do not already exist, contrast from the design tokens, no horizontal scrolling at any entry of §2.2;
- localization and RTL without placing Arabic and English on one visual line where bidirectional reordering would make it unreadable;
- light and dark themes from design tokens, never page-specific color literals;
- `user-select: none`, `touch-action: none`, and hidden overflow are never a substitute for a usable interaction design;
- `prefers-reduced-motion` is honored: non-essential animation stops or simplifies and background loops idle.

### 13.2 The screen offers exactly what the server accepts

For every action, the server returns the authoritative allowed or denied result, or the data needed to derive it safely, as a flag per row or per page. The screen shows the action when the flag says yes and hides it when it says no; it never composes a permission, status, or ownership rule of its own from codes. For the same caller and the same record, the screen and the server can never answer differently; two checks that can disagree are a defect wherever they are found. A rule the server does not enforce does not exist, because the API may be called without the screens. A hidden button is never security and a visible button never grants authority.

The UI is tested at every entry of §2.2, keyboard-only, with screen-reader landmarks, touch, a slow network, and reduced motion. Rendered behavior is never proven by source inspection alone.

### 13.3 Operational and spatial screens

For systems that coordinate people, locations, lanes, devices, or workflows, provide authorized screens for:

- active sessions and presence, and disconnected sessions, distinguishing a connection, a user identity, and a registered device;
- device-to-location mapping, integration configuration, health, recent failures, and last successful communication;
- workflow and queue state, assignment history, current owner, next allowed action, and reason for refusal;
- audit and search views that trace a user action, API call, external call, job, and business record without exposing a secret.

For an editable spatial layout, use SVG or canvas with an object model that keeps every element of the layout independently selectable and persistable; keep layout editing separate from live device control; saving and reloading preserves positions and associations; a spatial editor is never replaced with dashboard cards or generic boxes when spatial relationships are the feature.

## 14. Real-time profile: SignalR

A real-time hub is a transport, not a database and not an authorization boundary.

- hubs stay thin; commands call the same application services as HTTP;
- connections and each sensitive method are authenticated and authorized;
- groups carry scoped broadcasts with server-validated membership;
- connection ids are ephemeral; a connection registry holds presence and a sweep removes stale connections (default sweep 3 minutes, CF-11); a connection or an "online" flag is never the only source of business truth;
- a multi-instance deployment (CF-16) uses a supported backplane, and reconnects are tested;
- every message carries type, event id, correlation id, schema version, server timestamp, and enough data for the client to act safely;
- client handlers are idempotent and tolerate duplicate, delayed, out-of-order, and missed events; after a reconnect the server sends an authoritative refresh or version token;
- message size and frequency are bounded by CF-11 settings; a group receives only the data it needs; `[T1]` no secret and no unfiltered personal data in a broadcast;
- the queue and assignment notifications follow §9.3;
- tests cover connect, disconnect, reconnect, authorization change, two clients racing, and a server restart.

## 15. Media profile: WebRTC

The real-time hub or another authenticated channel carries signaling only; media flows through WebRTC.

- HTTPS and secure transports; DTLS-SRTP protects media;
- STUN for discovery and TURN where direct connection fails; TURN credentials are short-lived; `[T1]` no permanent TURN, cloud, or service credential ships in the browser;
- who may create, join, publish, subscribe, or renegotiate a session is authorized server-side; room membership is validated server-side and abandoned rooms expire;
- a documented offer/answer and ICE state machine with glare (perfect-negotiation) handling;
- permission denial, device change, mute, track replacement, reconnect, ICE restart, and cleanup are handled; tracks stop and peer connections close on leaving a page; listeners are removed;
- codecs, resolution, bitrate, and participant count are constrained to CF-11 limits;
- client-reported microphone, camera, or connection status is never authoritative evidence;
- session metadata and audit events are recorded; media is recorded only when the product explicitly requires it with consent and retention controls;
- tests cover two peers, many peers, NAT and TURN fallback, denied permissions, network change, tab suspension, and simultaneous negotiation.

## 16. Search and log-store profile: Elasticsearch

The search engine is for search, analytics, and log investigation; it is never the authoritative transactional store and never a general-purpose cache.

- mappings, analyzers, aliases, index versioning, retention, and ownership are defined before indexing;
- the relational source of truth feeds the index through an outbox or durable change feed; indexing and bulk operations are idempotent with per-item retry;
- aliases give zero-downtime reindexing; a production mapping is never changed in place when a new index is required;
- queries are bounded in size, sorted explicitly, use a chosen deep-pagination strategy (search-after or point-in-time), and restrict expensive features;
- search is eventually consistent unless a stronger guarantee is explicitly implemented;
- `[T1]` no secret is indexed; personal data is minimized, masked, retained, deleted, and access-controlled per CF-18 and §19.4;
- logs are structured with correlation ids; request and response bodies are not indexed unbounded;
- indexing lag, rejected writes, shard health, query latency, storage growth, and failed bulk items are monitored;
- tests cover source-to-index mapping, retries, reindexing, deletion, authorization filters, and degraded availability.

## 17. Background-jobs profile: Hangfire

Background jobs are durable execution, never a replacement for workflow state (§9). Every job is:

- idempotent or protected by a business idempotency key;
- safe to retry and safe to run after a process restart;
- bounded, observable, and correlated to the originating command;
- explicit about queue, timeout, cancellation, retry count, backoff, and failure state;
- independent of an HTTP request, a scoped service, an open browser, or in-memory-only state;
- written so a partial batch failure does not discard unrelated work (catch inside the loop, detach the failed item, continue);
- protected against duplicate scheduling and concurrent execution where necessary;
- tested with a fake clock and deterministic seams.

The job dashboard is behind authentication and an explicit permission, exposed only on the environment CF-03 allows. `[T1]` Job arguments carry no credential, personal payload, or binary document; they carry a reference, and the job applies access control when it reads it.

## 18. Integration boundaries and test doubles

Each external system is a named integration with one adapter, one contract, one configuration owner, and one observable health path, recorded in the integration catalogue (CF-17) with protocol, direction, pathway, settings, timeout, retry policy, last success and failure, call count, latency, and failure reason.

- A new or changed integration updates, in the same change: the adapter, a contract example for every case, the case-aware contract test, the settings it reads, the mock, and the operational documentation; the collection runs against the mock before the work is done, reported in numbers. A contract is read from its transcript or specification, never remembered; where no real answer exists, a realistic example is written from the contract and labeled as such.
- A mock is a transport-level double reached through the real adapter, the same timeout, the same call log; only the address in configuration differs. `[T1]` Production code never fabricates an outside answer, returns a stub because a dependency is unavailable, or hides a missing integration behind a null object; a method that builds its own return value without having called anything is a simulation, including one that returns an empty list.
- The set of systems an installation points at a mock is a declaration, not a code switch: a server outside the environment CF-03 allows refuses to start when the declaration is non-empty, and the declaration feeds a visible badge.
- When the outside system is a database, the double is a controlled schema owned by the test environment, reached through the same adapter path; its tables never become product entities (§10.5).
- Every integration address comes from a setting and points inside the approved boundary (CF-16): the partner's internal endpoint or the internal mock server. No public mock service, CDN, telemetry, map tiles, or update endpoint is called at runtime; a default in code or a seed is never an address outside the boundary.
- Inbound device or camera payloads are validated, authenticated, deduplicated, mapped from device id to a configured site, lane, or context by data, and recorded with the raw-event reference and processing status; routing is never a hard-coded device switch.
- Integration health and operational links (API documentation, job monitoring, log search) are exposed only behind explicit permissions.
- An outside source that is down is recorded as unavailable with its failure reason; the product never substitutes a value for it.

## 19. Infrastructure, resilience, and operations

The deployment model follows availability, residency, security, support, and capacity requirements (CF-16). A cloud-native or Kubernetes deployment is chosen only when CF-16 names the team that operates it and its on-call coverage; a container does not create high availability by itself.

### 19.1 Environment and platform controls

- Development, testing, staging, and production data, identities, networks, secrets, and credentials are isolated. `[T1]` Production data or privileges never enter a lower environment without approved protection and masking.
- Infrastructure is code: versioned, reviewed, scanned, with drift detection. Resource naming, network rules, compute, storage, autoscaling, deployment order, rollback, and ownership are explicit.
- `[T1]` Data and backups stay in the approved jurisdictions; where the requirement is Saudi residency, primary data, replicas, logs, backups, telemetry, support access, and disaster-recovery copies are proven to remain in Saudi Arabia.
- Only required services, ports, protocols, routes, and identities are enabled; hosts, containers, images, and managed services are hardened against the approved baseline.
- Resource utilization, capacity, saturation, cost, and waste are monitored continuously, with threshold and anomaly alerts that have an owner and a runbook, and budget, forecast, and waste alerts.
- Production administration goes through approved private or local paths with MFA, PAM, session logging, and break-glass procedures; a production control plane is never exposed for convenience.

### 19.2 High availability, recovery, and continuity

- Single points of failure in the application, gateway, database, cache, broker, identity path, storage, and critical integrations are removed or documented and accepted.
- RTO and RPO are defined per critical capability (§3.2); backups are automated, encrypted, retained per CF-18, and restored on a schedule (default every 180 days) with the measured RTO and RPO recorded.
- A geographically separate recovery capability exists when risk and contract require it; failover, data loss, dependency loss, operator access, and recovery ordering are tested.
- A business-continuity plan covers people, manual fallback, communications, degraded operation, and critical business functions.
- A validated exit and portability plan covers cloud or platform dependencies: export data, recreate infrastructure, transfer secrets safely, run the workload elsewhere.
- Resilience tests proportionate to risk: terminate instances, delay dependencies, fill queues, lose a zone, expire certificates, exhaust connections, restore from backup; alerts, recovery, idempotency, and user messaging are verified.

### 19.3 Zero trust and network security

- Every user, device, service, network, and request is untrusted until authenticated, authorized, and evaluated for context and risk; network location never grants access.
- DMZ, gateways, application services, databases, management, integrations, and environments are segmented with least-privilege rules and private connectivity where required.
- Internet-facing services sit behind an approved WAF with DDoS and IPS controls; outbound traffic goes through approved proxies with secure DNS where the environment requires them.
- `[T1]` TLS 1.2 or later only, weak protocols and ciphers disabled; sensitive data encrypted at rest and in transit.
- Keys, certificates, signing keys, and service credentials are stored, rotated, revoked, and audited through the approved key-management process.
- Identity, SIEM, IAM, PAM, endpoint and malware protection, and security monitoring are integrated where the organization provides them (CF-16), with a defined behavior when one is unavailable.
- MFA for privileged and high-risk access, the access model of CF-09, PAM for privileged sessions, secure cookie flags, token expiry and rotation, and periodic access reviews.
- OWASP secure-development and verification practices, dependency and image scanning on every build, vulnerability scanning, penetration testing and patching per §3.2, and DLP controls.

### 19.4 Data governance

- Confidentiality, integrity, and availability are preserved; data owners, sources, definitions, metadata, lineage, classification, business context, storage, residency, retention, archive, and secure disposal are defined.
- Data is tagged by classification, and the classification drives access control, encryption, logging, DLP, masking, anonymization, or tokenization.
- `[T1]` Personal data is minimized, masked by default, access-restricted, monitored, and audited; it never enters logs or lower environments without approved protection.
- Consistency across systems follows an explicit ownership and synchronization strategy; divergence is surfaced, never hidden behind a dashboard or a retry loop.
- Applicable laws and standards (PDPL, NCA controls, ISO/IEC 27001, NDMO guidance, the airlines, a national digital standard) are identified by jurisdiction and contract, each control mapped to an owner and evidence; compliance is never claimed from technology names.

## 20. Performance and scalability

Performance is measured at the user-visible boundary and at the bottleneck, never inferred from elegant code. Budgets exist for important journeys (§3.2) and are measured as P50, P95, and P99 latency, error rate, throughput, database time, external-call time, queue time, CPU, memory, connections, cache hit rate, and job failure rate.

### 20.1 Capacity

**The verdict ladder.** A load result is one of, best first: PASS · SCALED · UNVERIFIED (with its reason) · FAIL, each earned by a named check. PASS only at the full load and data shape of the budget; a run at reduced load reports its scale and is never PASS — the budget stays UNVERIFIED until a full run (the `perf-workload` skill).

"Millions of transactions per hour" is a capacity requirement, not a slogan. Convert it to a workload: 1 000 000 transactions per hour is 278 transactions per second at a flat rate. The capacity NFR names `Ravg`, `Rpeak`, burst duration, concurrency, read/write mix, payload size, fan-out, durability point, tenant isolation, and `headroom_percent`; default headroom is 30 %, so tested steady-state capacity is at least 1.30 × `Rpeak` for the stated burst while meeting the latency and error budgets. The complete path is sized and tested: edge, gateway, application instances, database, cache, broker, search, notifications, storage, logs, background workers, and third-party dependencies.

- The request path stays short and bounded; long-running, retryable, fan-out, report, export, media, and integration work moves to durable jobs or messages, and an asynchronous business action returns a trackable operation id.
- Stateless application nodes scale horizontally; session state, locks, rate limits, idempotency records, and cache invalidation live in an explicitly designed shared or partitioned store; process-local memory never decides correctness (§21.1).
- Partitioning by tenant, time, or business key follows measured access patterns, with shard keys, hot-key protection, rebalancing, cross-partition rules, and ownership defined first.
- The database is protected by set-based operations, proper indexes, bounded connection pools, read/write separation only when justified, queue backpressure, admission control, and rate limits; a larger pool is not a substitute for a query plan.
- Load, stress, soak, spike, failover, recovery, and degradation tests run with production-shaped data; the tested capacity, saturation point, bottleneck, error budget, recovery time, and remaining headroom are recorded.
- Graceful degradation is defined for cache loss, search loss, broker loss, a slow dependency, and a full queue; authorization, auditability, idempotency, and integrity are preserved while optional features degrade.
- Capacity assumptions are versioned architecture decisions, re-tested after schema, query, dependency, workflow, deployment, or traffic-shape changes.

### 20.2 Parallelism and asynchronous execution

When one action performs several independent operations, start them together and await their combined result; keep operations sequential only when a real dependency, transaction rule, ordering requirement, rate limit, or resource limit requires it.

| Situation | Execution |
|---|---|
| B needs the result of A | Sequential. |
| A, B, and C are independent reads or external calls | Start together, await all. |
| Operations share a transaction, mutable state, or a single non-thread-safe context | Ordered, or an explicitly safe design. |
| Many independent items | Bounded concurrency; never an unbounded task per item. |
| One failure may be tolerated | Explicit partial-success policy; report each result. |
| One failure invalidates the action | Cancel the group; return one consistent failure. |

- In .NET, create the independent tasks first and use `Task.WhenAll`; pass the request `CancellationToken` to every operation; never `.Result`, `.Wait()`, or synchronous I/O to fake parallelism, and never `Task.Run` around synchronous work to pretend it is asynchronous.
- Never run concurrent operations on one Entity Framework `DbContext`; use one set-based query, separate contexts, or a deliberate transaction design.
- Bound concurrency with a semaphore, channel, rate limiter, or `Parallel.ForEachAsync`; the limit matches database connections, external limits, CPU, memory, and fairness.
- Never run duplicate work in parallel; deduplicate requests and use idempotency keys where retries or double clicks are possible.
- In the client, request independent resources together through the shared query layer; avoid effect waterfalls without bypassing authorization, cache ownership, or error states.
- Parallel jobs are independently retryable and idempotent, with queue and concurrency limits; one durable work item per unit of work, never uncontrolled threads inside a job.
- Real-time messages and negotiation events arrive out of order; use correlation ids, state checks, and an explicit state machine.
- Measure the improvement and the new resource use; parallelism that exhausts a pool, causes throttling, raises lock contention, or destabilizes the service is a regression.

```csharp
var portsTask = ports.GetAsync(cancellationToken);
var permissionsTask = permissions.GetForUserAsync(userId, cancellationToken);
var settingsTask = settings.GetEffectiveAsync(siteId, cancellationToken);

await Task.WhenAll(portsTask, permissionsTask, settingsTask);

var result = new PageModel(await portsTask, await permissionsTask, await settingsTask);
```

The example is valid only when the three operations are independent and the data-access implementation supports the concurrency.

### 20.3 Message brokers

A broker (RabbitMQ in the default profile) is used only when asynchronous delivery, buffering, fan-out, or decoupling solves a measured problem. Before publishing: message contract, schema version, exchange and queue ownership, routing key, ordering scope, delivery guarantee, acknowledgment point, retry and backoff policy, dead-letter handling, maximum size, retention, and observability. Consumers are idempotent, bounded, and restart-safe; an outbox couples a database write with its publication; nothing is acknowledged before durable processing; exactly-once is never assumed; an unbounded queue never hides a failing consumer. Tests cover duplicate delivery, poison messages, out-of-order messages, broker unavailability, consumer restart, and backlog recovery.

### 20.4 Backend and database

- aggregate, filter for authorization, sort, and page in the database; never load a table to count, search, or compute a dashboard in application code;
- return projections, never full entity graphs; avoid N+1, unnecessary joins, lazy-loading surprises, and repeated round trips;
- cancellation tokens end to end;
- caching only as §21.1 allows;
- bounded concurrency, pooled connections, batching, and streaming for large data; large request and response bodies are streamed with bounded buffers;
- pooled HTTP clients (`IHttpClientFactory`), never a new client per request;
- timeouts, retries with backoff, circuit breakers, and idempotency for every external dependency, each with a limit from CF-11.

### 20.5 Frontend and network

- optimize measured bottlenecks only; no blanket memoization;
- virtualize large lists with server pagination; never render thousands of DOM nodes unnecessarily;
- lazy-load routes and heavy features; inspect bundle size and entry chunks;
- debounce search; coalesce safe duplicate reads;
- prefer the real-time channel, webhooks, or an event stream to polling; when polling is required, bound it and pause it when the tab is hidden;
- compress and stream large files; never a large binary inside normal JSON;
- test slow CPU, slow network, mobile hardware, large data, and many concurrent users.

### 20.6 Regression discipline

Compare the same workload before and after. A regression is investigated even when the average is unchanged if P95, P99, errors, memory, or resource use worsens (a P95 moving 280 ms to 650 ms is +132 % and needs a reason). "Faster" is never claimed without a measurement and its denominator.

## 21. Caching, offline work, and consistency

### 21.1 Caching

Before caching, answer: what is cached, who owns it, how long it is valid, which write invalidates it, what happens on a miss, what happens when the cache is unavailable, and whether stale data is safe. A cached answer is held until the write that changes it clears it; the lifetime is only a backstop. A cache with no way to be cleared is unfinished unless it is explicitly derived data whose staleness budget is a product requirement. A permission cache has a revocation strategy, and a cache failure degrades safely rather than granting access.

Lifetime classes are named once in one central policy and read from settings; no inline duration anywhere. Default classes (CF-13):

| Class | Default lifetime | Holds | Cleared by |
|---|---|---|---|
| `ReadOnce` | 24 h | settings, page catalogue | the write |
| `Reference` | 10 min | lookups, codes, published workflow definitions | the write |
| `Permissions` | 60 s | effective permissions on the stale-token path | any grant change |
| `PermissionStamp` | 1 s | whether a token's permissions are current | any grant change |
| `Derived` | 20 s | dashboard counts | time only |

On a multi-instance deployment (CF-16), a write on one instance reaches every instance within 60 seconds for permissions and within 10 seconds for settings and workflow definitions, through a backplane, a publish/subscribe channel, or a version stamp polled at ≤ 10 s; a process-local-only cache for these is allowed only when CF-16 records a single-instance deployment.

### 21.2 Offline

Every operation of an offline-capable feature is classified: allowed offline and synchronizable; read-only with cached data; requiring online confirmation; forbidden offline. An offline command queue persists an idempotency key, schema version, retry policy, conflict rule, and user-visible status. The server remains authoritative after synchronization; conflicting work is never overwritten silently.

## 22. Logging, audit, and observability

Technical telemetry and business audit are separate:

- technical logs describe errors, warnings, latency, dependency failures, retries, and infrastructure; structured, with correlation ids; request and response bodies redacted by default; high-volume informational events sampled; a log never becomes the performance problem;
- business audit records who did what, to which resource, when, from which authorized context, and what changed; durable, tamper-evident where required, queryable, and never replaced by a debug log;
- `[T1]` neither logs a password, token, secret, connection string, or unnecessary personal data;
- retention defaults (CF-18): audit and security logs ≥ 12 months, immutable and encrypted; technical logs ≥ 90 days; backups per the recovery NFR; a contractual minimum is enforced and tested;
- alerts, dashboards, retention, and ownership are defined before an integration is called observable; the monitored metrics are those of §20.

Where investigation is a product requirement, an authorized audit view correlates a user action, UI control, HTTP request, real-time message, job, integration call, database change, and business record. Screenshots and evidence from live checks are written to an evidence folder and referenced, not pasted into reports.

## 23. Testing standard

Tests belong at the layer that owns the rule, the server first. Every defect gets a test that reproduces it; a race or a flaky behavior is proven before it is fixed. For a new rule, the first test is shown failing before the change, and a test written after a defect is put back failing once before it counts.

- unit tests for domain rules, strategies, validators, mappers, and reducers;
- workflow-engine tests for definition validation, reachability, guards, permissions, version publication, active-instance migration, timers, concurrency, retries, duplicate commands, and audit history;
- integration tests for repositories, migrations on every provider, transactions, concurrency, caching, and external adapters;
- API contract tests for status codes, envelopes, errors, authorization, pagination, idempotency, and the banned-field list;
- convention tests: schema descriptions, one-type-per-file, error catalogue format, service graph, seed coverage, second-start no-op, data-access ownership, no hard-coded business codes, no hard-coded environment values, no simulation;
- real-time and media protocol tests for authorization, reconnection, races, and cleanup;
- client tests for hooks, components, loading, error, and empty states, keyboard use, the viewport matrix, and localization;
- end-to-end tests for complete business journeys;
- performance and load tests with production-shaped data and concurrent users;
- security tests for unauthorized access, injection, uploads, secrets, and data leakage.

Tests are deterministic: fake clocks, controlled signals, fixtures, and seams instead of sleeps or wall-clock bounds. A flaky test is a defect, never a rerun. The affected classes run while working; the full suite, the type check, and the client tests run once at the gate, with counts before and after reported.

After a change to shared settings, reference data, permissions, workflow definitions, queues, or context mappings, the complete affected business journey is rerun with several users and contexts, then the regression scenarios; a page-level green test is not enough when a shared rule can change routing, visibility, assignment, or data interpretation elsewhere.

## 24. Code quality and cleanup

- one responsibility per class and per method; a method that needs a comment to split it into parts is split;
- dependencies on interfaces registered in DI, never on a concrete class across layers; no `new` of a service; no static state between requests;
- async all the way with the cancellation token passed on; no `.Result`, `.Wait()`, or `async void` except a framework-required handler;
- names in the business's words; no abbreviation the next reader must guess;
- comments explain why (the decision, the register row, the incident), never what the line already says;
- no magic number or string: a setting when it may change per site or environment, a named constant otherwise;
- small functions, early returns, explicit failure paths, no dead branches; a warning is fixed, or suppressed narrowly with the reason;
- no duplicated logic, data access, label, or CSS control pattern (§7);
- a change deletes, in the same change, everything it leaves unused: a column or table (by migration on every provider), an entity property, a DTO field, a method, a class, a test of removed behavior, an endpoint, a permission, a setting, a never-released error code, a page, a component, a hook, a CSS rule, a label, a script, an image, a file; rows the code stops reading are retired the seed's way; the coder's report lists what was deleted, and the gate checks the merged diff. Unused code that no current change left behind is a finding that waits for the owner's approval like any clean-up;
- no commented-out code, debug prints, temporary bypasses, or fake production data.

## 25. Definition of done

A change is done only when every applicable item is true:

- scope and acceptance criteria are explicit, and the change is a defect or an approved enhancement;
- the server/client authority split is documented;
- existing code was searched; every new item is listed with why nothing existing fit, and none duplicates an existing one;
- architecture and dependency direction remain valid; every file sits in its tier;
- every top-level server type follows one-type-per-file; no dump file, no duplicate contract;
- workflow behavior runs through the engine, and definitions, transitions, active instances, migration, and audit are tested when workflow exists;
- validation, authorization, error handling, audit, and observability are present;
- migrations on every provider, seed data, DTOs, client types, and integration contracts agree; the mock and its examples are updated;
- loading, empty, error, success, disabled, denied, offline, and retry states are handled;
- accessibility and every affected entry of the support matrix pass;
- build, server tests, `tsc --noEmit`, client tests, and applicable integration and end-to-end tests pass; counts before and after are reported;
- performance, bundle, and database effects are measured when a budget is affected;
- every delegated artifact records its worker class and identifier-check evidence; every external review ended with a terminal reply or `REVIEW FAILED`;
- `RELAXED [T1]` lists every relaxed rule, each with a complete, unexpired record;
- no secret or personal data was exposed; the environment-value scan shows only classified, guarded defaults;
- everything left unused was removed;
- the final diff contains only approved files;
- every unrun check is named `UNVERIFIED` with the reason and the substitute evidence.

## 26. Required AI work report

For every implementation or review:

```text
RESULT:        what was changed or concluded
SCOPE:         files and systems touched
REUSE:         what was searched; what was reused; why nothing fit for each new item
DESIGN:        authority split, patterns, data flow, failure behavior
SECURITY:      authentication, authorization, validation, secrets, privacy checks
PERFORMANCE:   measurements, budgets, query and bundle effects, scale assumptions
TESTS:         commands, exit codes, counts before and after, environments, tree id
MODELS:        model id per stage (plan, review, code, hunt) and each worker's class
NEW ITEMS:     queries, classes, methods, converters, helpers, components, hooks, styles, labels, settings, errors, endpoints
CLEANUP:       what the change left unused and deleted
UNVERIFIED:    checks that did not run, why, and the substitute evidence
RISKS:         remaining risks, conflicts, compatibility concerns, approvals needed
RELAXED [T1]:  rule id · approval date · review date, one per relaxed rule; none when none
GATE:          PASS, or FAIL with the failing output pasted
```

The closing answer: the result in one or two sentences, at most one table of at most six rows, then what is not true or not verified yet. The caveat is never the part that gets cut, and no success word hides it.

## 27. Explain complex mechanisms visually

When an answer explains a mechanism, architecture, workflow, concurrency decision, or any idea with more than three moving parts, it includes one rendered explanatory visual when the medium supports it: one everyday analogy, every important real part mapped to an analogy element, a layout that matches the relationship, and concise alt text. One main concept per visual; at most 50 words on the graphic; never a graphic for a simple status or path; Arabic and English never share a line where bidirectional text would become unreadable; no copyrighted characters, logos, or branded styles without permission.

## 28. Final principle

Put every operation in the safest and most efficient location, minimize unnecessary work, make one authoritative decision, reuse existing concepts, measure the result, and leave the system clearer than it was before the change.

## Appendix A — Source coverage

This master preserves the durable rules of the supplied material and removes product names, private paths, worker names, board ids, and branch numbers; those belong in the companion file (§0.3).

| Source area | Where it lives here |
|---|---|
| Product objectives (Word draft) | §2.1; §8.3 settings; §9 workflow, reporting, dashboards; §13.3 operational and spatial screens; §18 integrations; §21.2 offline |
| React and frontend organization | §6.2 client files; §13 |
| .NET and backend organization | §6; §8.4; §10; §11; §17; §20.2 |
| Separation of concerns and file organization | §6.2 |
| Dynamic workflow requirement | §9.1 applicability; §9.2 engine; §9.3 queues |
| Oracle, SQL Server, and schema rules | §10 |
| Parallelism and concurrency | §20.2 |
| SignalR, sessions, queues, distribution | §9.3; §12.3; §14 |
| WebRTC and device identity | §12.4; §15 |
| RabbitMQ, Elasticsearch, Hangfire | §16; §17; §20.3 |
| API, error, performance standards | §11; §20; §21.1 |
| The pipeline: plan, argue, hunt, gate (the factory CLI and its skills) | §0.2 definitions; §4.3 stages; §4.5 time caps; §4.6 review contracts; §26 report |
| Authority conflicts and risk acceptance | §1 |
| Worker source boundary | §4.2 |
| Review reliability | §4.6 |
| Reuse, no duplication, no simulation, mocks | §7; §10.3; §18 |
| Register, approvals, lanes, delivery safety | §4.4; §4.5; §4.7 |
| Explainer graphics and answer shape | §26; §27 |
| NFR workbook, General and UI | §3; §2.2; §12.3 |
| NFR workbook, Infrastructure | §19.1; §19.2 |
| NFR workbook, Cybersecurity | §12; §19.3 |
| NFR workbook, Data | §19.4; §22 |
| Solution Architect document | §5 |
| Project-specific material not copied | §0.3 companion file entries CF-01 to CF-18 |

## Appendix B — Standards and reference basis

Use the current authoritative version when a contract does not name another:

- [W3C WCAG 2.2](https://www.w3.org/TR/WCAG22/): the success criteria §2.2 and §3.4 cite (1.4.3, 1.4.4, 1.4.10, 1.4.11, 2.4.7, 2.4.11, 2.5.8).
- [RFC 9110, HTTP Semantics](https://www.rfc-editor.org/rfc/rfc9110): the status codes of §11.2.
- [Microsoft ASP.NET Core performance best practices](https://learn.microsoft.com/en-us/aspnet/core/fundamentals/best-practices?view=aspnetcore-10.0): asynchronous I/O, pagination, data access, connection reuse, long-running work.
- [OWASP Application Security Verification Standard](https://owasp.org/projects/asvs): verifiable security requirements for §12 and §19.3.
- [NIST SP 800-207, Zero Trust Architecture](https://csrc.nist.gov/pubs/sp/800/207/final): the trust model of §19.3.

These references guide the rules; they never replace the project's approved legal, regulatory, security, accessibility, or service-level requirements.

## Appendix C — Corrections in revision 1.1

| # | Was | Now |
|---|---|---|
| 1 | No document header although §5 demands one of every artifact | Header with id, version, status, owner, reviewers, history |
| 2 | Sections numbered 1–22 with eight unnumbered sections between them | Sections 0–28 with subsections; every cross-reference by number |
| 3 | "Project companion file" referenced but never defined | §0.3 defines eighteen entries with defaults; every rule that needs a project value names its entry |
| 4 | Relaxation clause vs decision order left open who may relax a security rule | §1.2 risk-acceptance record with six fields; `[T1]` tags; law never waived |
| 5 | "Supported sizes", "named viewport sizes", "future browsers": no sizes, versions, or pass conditions | §2.2 viewport matrix V1–V6 with measured pass conditions; browser and assistive-technology matrix; 90-day rule |
| 6 | "General quality" listed the adjectives the same section forbids | §3.2 category register with sixteen proposed, numbered rows; §3.1 eight fields |
| 7 | "percentile workload" and the capacity paragraph duplicated in §3 and §14 | §3.3 corrected wording; capacity stated once in §20.1 |
| 8 | "Non-trivial" and "significant" undefined; "unmeasured" beside `UNVERIFIED` | §0.2 one definition of non-trivial; one word `UNVERIFIED` with a fixed shape |
| 9 | Worker boundary: "external worker" and "unnecessary private source" undefined | §4.2 classes A and B, identifier check extended to TypeScript types and table names |
| 10 | "Time-box external workers" without a number, stated apart from the review caps | §4.5 one set of caps (10 min reviewer, 5 min worker, 3 and 2 rounds, 5 lanes) referenced from §4.6 |
| 11 | Review contract: no terminal reply, rounds, or independence | §4.6 (`SOUND`/`CLEAN`, `REVIEW FAILED`, `NOT EXPANDED`, `SELF-REVIEWED`) |
| 12 | Stage 4 "prioritize" the four areas; no trigger for a delegated hunt | §4.3 Stage 4: real input first, orchestrator reads all, delegated hunt owed only for the four areas, skipping stated |
| 13 | Stage 5 lacked the environment-value scan, class-name check, old-shape check, tree id, counts before and after | §4.3 Stage 5 |
| 14 | Workflow mandated for "every system", then scoped two paragraphs later; revision 1.0.1 inverted the clause to "is not a second implementation" | §9.1 applicability threshold; the flag/switch clause reads "is a second implementation and a defect" |
| 15 | Engine capabilities listed twice; queue model stated in both the workflow and SignalR sections | One engine list (§9.2); one queue model (§9.3) referenced from §14 |
| 16 | Primary-key rule with a "legacy constraint" exception; no "first column" | §10.1: own `ID`, first column, no exception; legacy tables are not the product's schema |
| 17 | One-type-per-file applied to the client, contradicting the one shared contract module | §6.2 server rule and client rule stated separately |
| 18 | "For Oracle and any second provider"; domain rule named only the default stack | §10.2 every supported provider; §6.1 generic rule with the profile in parentheses |
| 19 | API: no status map, `details` shape, 204 rule, banned-field list, header name, code format, page ceiling | §11.1, §11.2 defaults |
| 20 | Settings "immediately" propagate while caches are process-local | §21.1 cross-instance limits (60 s permissions, 10 s settings and workflow) and the single-instance exception |
| 21 | No cache lifetime classes, retention periods, session limits, upload limit, restore cadence | §21.1, §22, §12.3, §12.1, §19.2 defaults |
| 22 | MFA and PAM unconditional although an organization may not provide them | §12.3: provided or covered by a `[T1]` record |
| 23 | Device identity did not say whether WebAuthn applies | §12.4: it authenticates a person, not a shared PC |
| 24 | Logic-in-database rule did not name computed columns or deployment scripts; client-rule boundary implicit | §8.1 |
| 25 | Data access, seeding, no-simulation, legacy boundary carried less than their sources | §10.3, §10.4, §10.5, §18 |
| 26 | Work report had a `PASS` field instead of a gate verdict; no model per stage | §26 `MODELS` and `GATE` |
| 27 | Mixed British and American spelling; "owner", "project owner", "product-owner", "user" for one person | American spelling; one term, product owner |

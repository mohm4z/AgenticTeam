# Rules for anyone changing this repository

Each section holds its binding rules; the full text, with reasons, examples and exceptions, is in `.factory/rules-details/` under the same heading, named at the section's end where `.factory/rules-details/` has that section.
Read it when the work needs a detail the section does not give. Where the two differ, this file wins and the other is corrected in the same change; a guard check verifies that they agree.
A rule is cited by its section name, never by a number or a line; a value the project decides is cited by its name in «Project values».

## Project values
| Value | What the project writes here |
|---|---|
| Project name | The product's name and one paragraph on what it is |
| Stack and database engines | API, client, database engine(s), test engine, mock server, how users sign in |
| Solution layout and allowed dependencies | The project list, the allowed-reference table and the client's folder layout |
| Modules | The modules, the technology each owns, what still ties each to the shared projects |
| Environments | The environment names; which may skip HTTPS or simulate; the secret policy; the environment a closed work item is verified in |
| Main branches | The release branches that take only the lead's pull requests |
| Integration branch | The branch per sprint or release that task branches merge into, and its merge style (squash, merge commit) |
| Task branch pattern | The branch names per work item kind |
| Pull request title pattern | The title format of a task's pull request |
| Work tracker | The tracker, its states, columns, kinds, sprint calendar and story fields |
| Lead | Who approves enhancements, plans, merges and exceptions |
| Answer language | The language of answers, questions, comments and messages; the digit system |
| API envelope | The success and error response shapes |
| Naming conventions | Table prefixes, key column, folder kinds, comment language |
| Support matrix | The devices, sizes, browsers and text direction to pass |
| Performance targets | The budgets, percentiles and availability |
| Limits and retention | Session, lockout, upload, page size, log retention, message limits, lanes at once, lanes per gate |
| Accepted risks | Each recorded exception to a rule: decision, reason, compensation, review date |
| Check commands | What CHECK runs: build, type check, test suite, render check |
| Round and time limits | Fix rounds, argue rounds, worker silence before escalation |
| Work folder | Where lane, session and hand-off files live |
| Main model and reviewer models | The main agent's model, the coder's model and effort, the reviewers, the escalation order of workers, models never used |
| Network policy | Whether the product may reach the internet at runtime; what may leave a developer's PC; where deliverables are kept |
| Migration policy | How schema changes are produced (one regenerated create migration, or chained migrations); where the tool runs |
| Protected paths | Generated files never resolved or edited by hand (migrations, generated scripts, data dictionary, client layout guard) |
| Guard checks | The automated checks that hold the rules, and the allowed exceptions each one lists |

## Words
- **main agent** — the session that decides, rules on findings and runs every gate.
- **coder** — the one sub-agent per lane that writes code.
- **lane** — one piece of work in its own worktree and branch.
- **gate** — the one branch a set of lanes merges into, checked once.
- **CHECK** — the full check run before a pull request (Project values: Check commands).
- **argue** — a reviewer of a different vendor attacks the spec before code.
- **hunt** — a reviewer hunts defects in the written code.
- **refute** — another model tries to disprove each finding.
- **second-family reviewer** — a reviewer model from a different vendor.
- **main tree** — the primary checkout, not a lane worktree.
- **the lead** — Project values: Lead.

## One concept, one source of truth
- Fix at the highest shared level that owns the concept, after finding every consumer; search before adding anything and extend the shared piece; share only what is the same concept. A concept several modules need is one table and one service; if the product has several subsystems, a new one joins by data, never by being named in shared code.
- Done only when the root cause, every consumer and every parallel copy are fixed and verified.
- Details: `.factory/rules-details/design-and-reuse.md`.

## One approach, never two
- Things of one kind share one convention (codes, names, formats, units, routes, DTO shapes); an outside system's difference lives at the edge, never in the schema. Dates become text, and text dates, in one place per side; a lookup the code branches on is closed.
- Every code column naming a catalogue row is a foreign key, an id, or deleted; a new unkeyed one needs the lead's word.
- Details: `.factory/rules-details/design-and-reuse.md`.

## Reuse is proved, and data access has one home
- The same query, converter, logic or repository written twice is a defect. Each coder's report lists everything it added and what it searched first; the gate checks each item against the codebase.
- Server: one repository class per table owns every query on it. Client: one function per server call, one hook per resource, keys and types declared once. Logic (rules, calculations) is generic and written once.
- Details: `.factory/rules-details/design-and-reuse.md`.

## Where a file lives
- Server projects have one dependency direction; a reference the other way is a defect caught by a guard check; every project is in the solution (Project values: Solution layout and allowed dependencies). If the project has modules: each is contracts plus implementation, reached only through contracts, with no database key between modules' tables; a module is separated only when it has no edge to the shared logic or data projects (Project values: Modules).
- Server and client code live in separate trees; a misplaced file is moved with `git mv`, never copied.
- Details: `.factory/rules-details/design-and-reuse.md`.

## One type per file
Every class, record, struct, interface, enum and delegate lives in its own file named after it, in its kind folder and its folder's namespace (Project values: Naming conventions); nested types stay in their owner; generated migrations are the one exception; a guard check fails otherwise.

## Nothing left unused after a change
- A change deletes in the same change everything it leaves unused (column, property, method, endpoint, permission, setting, page, label, file) after searching every use. The report lists what it deleted and the gate checks it. Unused code no current change left is a finding, removed on the lead's approval unless small.
- Details: `.factory/rules-details/design-and-reuse.md` «Nothing left unused after a change».

## Code quality standard
- Design: one responsibility per class and method, DI interfaces, no abstraction with one implementation, async all the way with the `CancellationToken`, no `.Result`, `.Wait()`, `async void`. Readability: names in business words, comments say why, no magic values, a warning fixed or its suppression explained. Security: a permission on every endpoint, input validated on the server, ORM parameters only, no secret or personal value in a URL, log, error or fixture, uploads checked, a resource by id only with the caller's right. Usability: loading, empty, error and success states, labels from the one label file, keyboard, contrast, text direction.
- Test at the layer that owns the rule, fail-first and deterministic, with counts before and after; the gate runs the selected checks, CHECK runs all (Project values: Check commands).
- Details: `.factory/rules-details/design-and-reuse.md` «Code quality standard».

## The authority split — the client computes for speed, the server decides for trust
- The client is never a security boundary. The server owns authentication, authorization, which data a caller receives, every rule that changes state, validation, transactions, official calculations, secrets and audit. The client owns presentation and work on data it holds, never trusted for a decision. An identity a client sends is checked against the token's; a hidden control is usability, never security. Session and lockout values: Project values: Limits and retention.
- Details: `.factory/rules-details/authority-and-logic.md`.

## The screen offers exactly what the server accepts
- One rule per action, on the server, sent to the screen as a flag per row or page; the screen never composes its own check. For the same caller and row they never differ; a disagreement is a defect fixed so the screen follows the server.
- Every check lives in the server first; access is roles and permissions only. If data is divided by a scope, a page declares what it does with the scope and carries no picker of its own.
- Details: `.factory/rules-details/authority-and-logic.md`.

## Logic lives in the logic layer only — never in a database, never in the client
- No database holds logic (no procedure, function, trigger or computed column carrying a business expression); a deployment script creates tables, keys, indexes and descriptions, nothing that runs. The client holds no business rule (what is allowed, what is next, a deadline, a derived value); it keeps presentation and the shape check of a field. A rule found on the wrong side is a finding with its row.

## Business decisions are data, not code
- What the data models (routing, who may act, grants, settings, codes) is read from the data, never a code list in logic. A behaviour that differs becomes a property of data, set by the seed and editable on its screen. A business code is spelled once, in its catalogue; generic code names none; permission codes are members of one catalogue, never strings.
- Details: `.factory/rules-details/authority-and-logic.md`.

## Database schema
- Every table and column has a comment and a name per Project values: Naming conventions. A schema change is one entity edit plus the migration tool (Project values: Migration policy); generated files are never edited by hand (Project values: Protected paths).
- Engine-specific SQL lives only in the data layer and adapters; a changed query runs on every supported engine (Project values: Stack and database engines).
- Details: `.factory/rules-details/data.md`.

## Reference data is seeded
- Every lookup and initial row is written by the seeder in the change that needs it; re-running is safe and leaves admin edits alone. A row the code stops reading is retired by the seed; no start-up code repairs an older database; a second start writes nothing.
- Details: `.factory/rules-details/data.md`.

## Settings — general and business, one default and a scope's override
- If the project keeps settings in a table: a setting has a level (general: one value; business: one default and an optional override per scope), category, name, description, type, secret and required flags. The API returns the effective value with its source; removing an override restores the default.
- A secret is stored encrypted, shown masked, revealed only with its permission.

## Errors
- Never construct an exception: declare once in the error catalogue and raise from it. Codes follow one format, are numbered contiguously per prefix and are permanent; the response carries code and message only.
- Status by semantics: 400 malformed · 401 unauthenticated · 403 not permitted · 404 absent or undisclosed · 409 conflicts with state · 412 precondition failed · 422 domain rule refuses · 500 unexpected · 502/503/504 upstream. `details` `[{ field, message }]` only for field validation; a request that never reaches an action answers in this contract too.

## API responses
- One success and one error shape (Project values: API envelope); leave only through the shared helpers. Never an entity, always a DTO; no success sentence from the server; every response carries a correlation id header.
- The API documents itself: each endpoint owes the reference a standard exit. The smallest useful response; `count` only when paging; keyset for very large sets.
- Details: `.factory/rules-details/contract.md`.

## Support matrix and accessibility
- The support matrix (Project values) is tested in every theme the product supports and the text direction. Each entry has no horizontal overflow, reflows at 320 px and 200 % zoom, targets ≥ 24 × 24 px, contrast ≥ 4.5:1 (non-text 3:1) and a visible focus (WCAG 2.2 AA).
- Colours come from design tokens; reduced motion is honoured; unhandled failures reach the diagnostics recorder and a recoverable one an error boundary.
- Details: `.factory/rules-details/contract.md`.

## Performance
- Aggregate in the database; every list paged; read the SQL and plan of an important query, project only needed columns, no N+1; stream large bodies; one pooled `HttpClient`. Every outside call has a timeout, retry with backoff, breaker, idempotency key, correlation id and explicit failure state. Client: optimize measured bottlenecks only, virtualize large lists, debounce search, polling last. Budgets come from a measurement by P50/P95/P99 (Project values: Performance targets); «faster» is never claimed without one.
- On conflict: security, correctness, integrity, reliability, performance, maintainability.
- Details: `.factory/rules-details/runtime.md`.

## Independent work runs together — from the page to the database
- Work that does not need another's result never waits for it, at every layer: each page section has its own hook, no request waterfall; independent async server operations start together (`Task.WhenAll`, the token passed), bounded, no `Task.Run` around synchronous work. Never two operations at once on one `DbContext`; one transaction owner and one atomic save.
- A concurrency change carries a test of overlap, order, bound, cancellation and rollback, with before and after numbers.
- Details: `.factory/rules-details/runtime.md`.

## Caching
- Each lifetime is chosen, named once and read from configuration; a cached answer is held until the write that changes it clears it, time being only a backstop; a cache with no way to be cleared is unfinished. If the product has dashboards, their moving counts may expire by time. The provider is a configuration choice (memory for one instance, a shared store for several). The client cache is keyed from one key file; a write invalidates keys, never reloads the page.

## A request happens more than once — concurrency, jobs, offline
- Design for the duplicate (double click, two tabs, retry, race): optimistic concurrency with a declared token (the loser gets 409) and idempotency. A job is idempotent and retry-safe. If the project has a workflow engine, a job never holds workflow state; the engine does.
- If the product works offline, it is designed from the start with a command queue, the server authoritative after sync.

## Real-time, background jobs, search and messaging
- If the project has a real-time channel: one authenticated hub that holds no rule and calls the same services as HTTP; membership by server permission check; size and rate bounded. If it has a job runner, search store or message broker: each belongs to one module, reached through its contract; job arguments are ids; the search store is never authoritative.
- If a broker delivers an outbox: the row stays the authority and consumers are idempotent.
- Details: `.factory/rules-details/runtime.md`.

## Technical logs and business audit are two things
- Technical logs are structured with the correlation id, never a secret or a large body. Business audit is authoritative and separately queryable. One list of sensitive fields, one masking function; any logging exception is a recorded decision (Project values: Accepted risks).
- Details: `.factory/rules-details/runtime.md`.

## The service graph
- Every switch that changes a registration makes a second graph; a guard check builds each with `ValidateOnBuild` and `ValidateScopes`. A test written after a defect is put back failing once before it counts.

## No simulation in the code
- Nothing composes an answer an outside system should give (no stub, twin, null object); a pretend answer comes from the mock server through the real adapter. What is mocked is declared in configuration; a server outside the developer and development environments refuses to start with it non-empty.
- Details: `.factory/rules-details/outside-systems.md`.

## An integration and its mock move together
- A new or changed integration updates, in the same change, the mock's contract, one example per case, its test and a run against the mock reported in numbers. If the project keeps a catalogue of outside systems, a new outside system is also its seeded catalogue rows. The work tracker is developer tooling, not an outside system; where no real answer exists, a realistic example from the contract, labelled as such.
- Details: `.factory/rules-details/outside-systems.md`.

## Nothing needs the internet
- Follow Project values: Network policy. Outside systems are reached at addresses from configuration; what leaves a developer's PC is named and nothing else leaves; nothing typed into an outside service names a project entity, rule or value.
- Details: `.factory/rules-details/outside-systems.md`.

## Built once, configured per environment
- Nothing that differs between environments lives in source; a named options object binds it; a missing required value stops the start. Everything not needed to start and reach the database is a setting; client configuration comes from the server; files the system needs live in the repository, by relative path.
- The startup code asks for the environment by name (Project values: Environments); a secret is never echoed, logged or pasted.
- Details: `.factory/rules-details/environments-and-delivery.md`.

## Repository hygiene
- Only application code is committed; configuration files hold real values only as Project values: Accepted risks records, and are never printed. The integration branch is the lead's alone, made from the main branch; one task branch per work item (Project values: Task branch pattern).
- Main branches take only the lead's pull requests.
- Details: `.factory/rules-details/environments-and-delivery.md`.

## Delivery — commit, merge, push, pull requests
- A task reaches the integration branch only by its own pull request: one work item, one task branch, opened after CHECK passes with the integration branch merged in (Project values: Check commands). Its title follows Project values: Pull request title pattern and the work item is linked; the developer's own agent and the second-family reviewer review first, then the lead's AI reviews it and merges it into the integration branch under the lead's standing word, and leaves to the lead what only the lead decides (Project values: Integration branch). The release stays the lead's own hand: CHECK whole, then pull requests to the main branches, each approved by the lead. Never resolve the project's generated files by hand; resolve a conflict hunk by hunk from both sides, never `-X ours` or `-X theirs`.
- Never a force-push; after a push the remote tip equals the local commit.
- Details: `.factory/rules-details/environments-and-delivery.md`.

## Running locally
- A new PC starts from the repository's setup guide (tools, tokens and scopes, clone, database, mock server, API, client, pipeline), each step with its check; on a new PC, or when asked to set it up, the pc-setup skill leads it (Claude runs it; the developer does only what only a person can); the lead's project setup is the project-setup skill's; start in the order mock server, API, client. Stop only a process you started, by address or command line.
- A restore never clears a shared cache.
- Details: `.factory/rules-details/environments-and-delivery.md`.

## When rules conflict, and how a check that did not run is reported
- The order: law, safety, security and data integrity; the lead's explicit decision; what the repository enforces; these rules; convenience and cost. A request reaching the first is put to the lead with the risk named before anything is built. `UNVERIFIED — <check> — <why> — <what stands in for it>` is the one way to report a check that did not run, never dropped from the closing answer. Workers are class A (sub-agents and the reviewer: read source within the brief, never a credential) or B (any other outside model: redacted excerpts only).
- Every report has one shape: RESULT · SCOPE · REUSE · CLEANUP · TEST (commands, exit codes, counts before and after, tree id) · MODELS · UNVERIFIED · RISKS · GATE.
- Details: `.factory/rules-details/how-work-is-done.md`.

## Ask when anything is unclear, and say what it conflicts with
- Anything that can be read two ways is asked at once, before the spec and any code; a guess never stands in; answers are recorded as dated «Q → A» lines. Every request is answered with whether it conflicts with the system, a page, a scenario or the technical side; «none found» only after looking.
- Questions are in the answer language, one thing each, as options with the recommended first and one concrete example each, naming no setting key, file or class; an option that costs a schema change or a new mechanism says so. What is already answered is never asked again; an unclear question is asked again with concrete values.

## No enhancement without the lead's approval
- An enhancement (anything not a defect) is suggested, never done on one's own initiative; it waits for the lead's approval after a plain explanation per row. A spec decision beyond the row is one too.
- No plan waits for the lead: his split is precise enough to code from, the developer's agent writes and argues the task's spec, and the lead's AI reviews it at the pull request. A developer's addition beyond the task is allowed only listed under SCOPE in the pull request's report, so the review sees it; one touching schema, contract, permissions or exposure goes to the lead; otherwise change exactly what was asked.
- Details: `.factory/rules-details/how-work-is-done.md`.

## Every task is registered first
- The register is the work tracker alone (Project values: Work tracker); the kinds are Bug, Enhancement, Task and User Story under its Epic; the id is the tracker's own number. A finding is a Bug with a Severity and the tag `finding`; every confirmed finding gets a row at once.
- A small finding no user would see that touches no contract, schema, authorization or exposure is fixed where found and listed under SCOPE. Never a row for small tasks, what a check enforces, wishes or delivery mechanics.
- Details: `.factory/rules-details/how-work-is-done.md`.

## Before a row is worked, its story says whether it is still true
- Before the spec, read the row's User Story (description, acceptance criteria, notes); the spec states what it says and the date. Story and row disagree → correct the row, follow the story; an out-of-scope story is never built; a story's state never changes without the lead's yes.

## The main agent decides and verifies every other model
- The main agent briefs every model and checks it at every step: a worker's diff is read line by line, its checks re-run, its report checked against the tree. A finding is a suspicion until confirmed.
- Details: `.factory/rules-details/pipeline-and-workers.md`.

## Parallel lanes, one gate
- Independent work runs in parallel lanes, each merged into one gate that is checked once.
- Details: `.factory/rules-details/pipeline-and-workers.md`.

## The pipeline — plan, argue, code, verify, hunt, gate
- Priority: quality, correctness, completeness, reliability, verification, efficiency, cost; a useful verification is never skipped to save time. Repository context is never invented; a named feature is located first. The commands are the `factory` CLI's; the mechanics are in the skills each agent names.
- The boundary: nothing reaches an outside model (class B) before a mechanical check; no project name, schema, business rule or credential goes to a cloud worker. No paid model runs without the lead's word in that message, except the reviewer and the named last resort (Project values: Main model and reviewer models).
- Details: `.factory/rules-details/pipeline-and-workers.md`.

## Workers — who does what
- The main agent writes every spec, rules on findings, makes every decision, review and gate, owns the tracker commands, the commit message, the pull request text and merge conflicts; it never pushes. No sub-agent except the lane's coder writes source: any other never creates, edits or deletes a source file; its brief says so and the main agent checks `git status` after it. A session works only with a token the tracker accepts. The brief stands alone (path, branch, exact command, what not to touch, what to report in numbers); the main agent verifies every report.
- A failure or worker silence moves up one step (Project values: Round and time limits); credentials never go on a command line, screen or log. Commit, push, merge or deploy only on the word of the lead, or the developer for their own task branch; the lead's standing word covers the lead's AI merging task pull requests into the integration branch. The integration and main branches are otherwise the lead's alone, and the release to the main branches is the lead's own hand.
- Details: `.factory/rules-details/pipeline-and-workers.md`.

## Keep the cost down
- Highest effort only for specs, design arguments and unknown-cause debugging; the main session runs on the main model, the rest on the cheapest worker that does it right. One brief per stretch of work; screenshots are saved, not read; output into context is filtered to summaries and failures.
- A fresh session per sprint with a hand-off note (Project values: Work folder).
- Details: `.factory/rules-details/how-work-is-done.md`.

## Answers
- Result first, one small table, then what was not verified; no preamble, recap or status footer; a rejected finding carries its reason. Language and digits per Project values: Answer language; business in the business language, technical names as written; short plain sentences; a diagram where it helps.
- Details: `.factory/rules-details/how-work-is-done.md`.

# Bayan's code rules — take or leave (review of 2026-12-09)

Source: Bayan's CLAUDE.md code groups and docs/rules/{design-and-reuse,authority-and-logic,data,contract,runtime,outside-systems,environments-and-delivery}.md. Layers: M managed CLAUDE.md, P project template, R path-scoped rule, S skill, T mechanical test, L leave.

## Section table
| # | Section | Generic rule | Layer | Bayan guard / why L |
|---|---|---|---|---|
| 1 | One concept, one source of truth | Fix at the shared owner after finding every consumer; search before adding; a cross-module concept is one table + one service. | P+R+S | T partly: DataAccessOwnershipTests, domainBoundaries guard. "A system joins by data" is L. |
| 2 | One approach, never two | One convention per kind; dates/text conversions through one helper. | P+T | GregorianDatesGuardTests, dates guard. Plate key, legacy codes, *_CODE keys are L. |
| 3 | Reuse is proved, one home for data access | One repository per table; one API function and one hook per resource; the report lists every new item and what was searched. | P+T+S | DataAccessOwnershipTests, resourceHooks and pagedKeys guards — portable. |
| 4 | Where a file lives | Fixed dependency direction; server and client trees; git mv. | T+R | AssemblyReferencesTests, BackendLayoutTests, DomainBoundaryTests, clientTree guard — portable. The project list is L. |
| 5 | One type per file | One top-level type per file; namespace = folder. | T | OneTypePerFileTests — portable. |
| 6 | Nothing unused after a change | Delete what the change leaves unused; list it. | M+T | Analyzers IDE0051/52/60, knip or ts-prune, ESLint no-unused-vars (no Bayan test). |
| 7 | Code quality standard | Design, security, usability, readability, tests. | P+T+S | Analyzers/ESLint; review checklist as a skill; fail-first and determinism as P. |
| 8 | Authority split | The server owns authentication, authorization, authoritative state, integrity, secrets; the client is never a security boundary. | M | Bayan's sign-in and device rules are L. |
| 9 | The screen offers what the server accepts | Per-row action flags from the server; checks on the server first. | P+R | ActionRightTests partly. Port scope is L. |
| 10 | Logic only in the logic layer | None in the database, the controller or the client. | P+T | NoHardCodedBusinessCodesTests; a DDL/trigger scan is portable. |
| 11 | Business decisions are data | Behaviour varying by state/role/type is data; a code spelled once. | P+T | NoHardCodedBusinessCodesTests, PermissionCodesClientFileTests — portable. |
| 12 | Workflow engine | | L (S with a workflow product) | domain |
| 13 | Queues and distribution | | L | domain |
| 14 | Database schema | Every table/column commented; naming; first column ID; generated migration never hand-edited. | P+R+T | SchemaConventionTests, AddMigrationScriptTests. Arabic comments, Oracle-only are L. |
| 15 | Reference data is seeded | Idempotent seed; retired rows retired by the seed; a second start writes nothing. | P+T | SeedCoverageTests, SecondStartTests, RetiredRowsNamedTests. |
| 16 | Settings | Default + override; secrets encrypted and masked; only bootstrap values in files. | P+T | SettingRequirementTests, BootstrapSettingsTests. Port overrides are L. |
| 17 | Bayan's words | | L | Generic form: a glossary/banned-words guard test. |
| 18 | Errors | Errors declared in a catalogue; contiguous codes; status by semantics; code + message only. | P+T | ErrorCatalogTests — portable. |
| 19 | API responses | One envelope; correlation id; DTOs only; banned wire fields; self-documenting API. | P+T | ApiContractTests — portable. |
| 20 | Support matrix and accessibility | Viewport/theme matrix; no horizontal overflow; WCAG 2.2 AA. | P+S+T | Playwright + axe template. RTL is L. |
| 21 | Performance | Paged lists; projection; no N+1; outside calls with timeout and retry; measured budgets. | R+S+T | IdBatchesGuardTests, StablePagingOrder tests. |
| 22 | Independent work runs together | Independent awaits together; one DbContext never concurrent. | R+S | DashboardTogetherTests partly. |
| 23 | The numbers | | L | "Budgets from measurement" folds into 21. |
| 24 | Caching | Lifetimes named once; every cache can be cleared. | P+R | ServiceGraphTests. |
| 25 | A request happens more than once | Concurrency tokens, idempotent jobs, an offline queue. | M+R | A test that every mutable entity declares a concurrency token. |
| 26 | SignalR, WebRTC, Hangfire, Elasticsearch, Kafka | A technology is reached through one owner module. | P (principle), L (details) | BackgroundJobsReferenceGuardTests → "a package referenced only by its owner". |
| 27 | Technical logs vs business audit | Structured logs with correlation id, no secrets; audit separate and append-only. | M+T | AuditSameCommitGuardTests, AuditAppendOnlyTests. EH-16 is L. |
| 28 | The service graph | Each DI switch built with ValidateOnBuild. | T | ServiceGraphTests — portable. |
| 29 | No simulation in code | Outside systems mocked by a mock server through the real adapter. | P | A start-up refusal of mocks outside dev is portable. |
| 30 | An integration and its mock move together | Contract collection, mock and catalogue rows in the same change. | S+T | PostmanCollectionTests. |
| 31 | Old system untouched | | L | Generic form: a DDL scan for a read-only database. |
| 32 | Nothing needs the internet | Production calls no internet host; developer egress is a named list; external questions name the technology only. | M+T | AllowedOriginsGuardTests. |
| 33 | Operations ownership | | L | |
| 34 | Built once, configured per environment | Nothing environment-specific in source; a missing required value stops the start. | P+T | AllowedOriginsGuardTests, TopologyGuardTests, SettingRequirementTests. |
| 35 | Repository hygiene | Only application code committed; branch naming fixed. | M+T | Branch policy. |
| 36 | Delivery | One task, one branch, one PR; no force-push; conflicts hunk by hunk; protected paths regenerated. | M+T | Azure branch policies, path filters. |
| 37 | Running locally | | P (short) + L | |
| 38 | Master rules | | L | The factory replaces it. |

## Guard tests worth templating (rules as tests)
| Template | Generic check | Bayan source |
|---|---|---|
| Project dependency graph | allowed references, no cycles | AssemblyReferencesTests, DomainBoundaryTests |
| Layout and kind folders | one type per file, namespace = folder | OneTypePerFileTests, BackendLayoutTests |
| Data access ownership | no DbSet LINQ outside the table's repository | DataAccessOwnershipTests |
| Schema convention | comments, ID first, naming, migration fresh against entities | SchemaConventionTests, AddMigrationScriptTests |
| Error catalogue | code format, contiguity, no raw exceptions | ErrorCatalogTests |
| API contract | envelope, banned fields, correlation id, OpenAPI exits | ApiContractTests |
| Seed idempotency | second start writes nothing | SecondStartTests, SeedCoverageTests |
| Hard-coded codes | a literal equal to a catalogue code is a defect | NoHardCodedBusinessCodesTests |
| Service graph | every DI switch validated | ServiceGraphTests |
| Forbidden direct API | DateTime.Now, direct formatting, direct fetch | SystemClockGuardTests, GregorianDatesGuardTests, dates guard |
| Paging and batches | stable order, no unbounded IN | StablePagingOrder tests, IdBatchesGuardTests |
| Audit | same commit, append-only | AuditSameCommitGuardTests, AuditAppendOnlyTests |
| Unbounded waits | every test wait has a deadline | UnboundedWaitGuardTests |
| Client tree and hooks | layout, one hook and key per resource, no page-level api call | clientTree, resourceHooks, pagedKeys guards |
| Start-up refusal | mocks or empty origins refuse to start | AllowedOriginsGuardTests, TopologyGuardTests |
| Rules agree | CLAUDE.md and its details agree; every rule cites a test | RulesFilesAgreeTests |
| Permission codes | client constants generated from the server catalogue | PermissionCodesClientFileTests |
| Contract collection | an example per case and a test script | PostmanCollectionTests |
| Accessibility render | no overflow across the matrix, axe clean | the gate render step |

## Proposed managed CLAUDE.md (M, every project, every role) — 25 lines
Truth: verify with a tool before claiming, UNVERIFIED otherwise · read the code before asserting · another model's report is a lead · ask when a request reads two ways · do exactly what was asked.
Security: the server decides auth and authoritative state · no secret or personal value in code, logs, URLs, fixtures, commits or chat · no project data to a service off the approved list · never force-push, hand-edit a protected path or skip hooks · no destructive action without the owner's word in that message.
Delivery: one task, one branch, one PR, linked; the reviewer is never the author or its model · commit/push/merge only on the PC owner's word · conflicts hunk by hunk · the work item named in every branch, commit and PR title.
Discipline: search before writing, report what was searched · delete what the change leaves unused · fix at the shared owner · fail-first tests · register confirmed findings; fix small unseen ones in place · prefer a machine check to prose.
Reporting: one report shape · say plainly what was not done · verdict first, one table at most · filter tool output; fresh session at a sprint boundary · Codex is a read-only critic.

## Proposed project CLAUDE.md template (P) — 30 lines
Design: dependency direction in one test · one repository per table · one API function and one hook per resource · a business code spelled once · one type per file · dates through one helper, the clock injected · logic in the logic layer · a technology through its one owner.
Contract: errors from the catalogue · one response envelope with a correlation id · every endpoint permission-checked and validated, DTOs only · the screen follows server action flags · lists paged, stable order, bounded.
Data: every table and column commented, ID first · entity edit then the migration tool, generated files untouched · idempotent seeds · environment values in configuration, a missing required one stops the start.
Runtime: independent awaits together, one DbContext never concurrent · duplicates expected (tokens, idempotent jobs, 409) · outside calls with timeout, retry, correlation id; no internet in production · audit in the same commit, append-only.
Quality: loading/empty/error/success states, one label file, colours from tokens · deterministic tests · tests at the owning layer, counts in the report · integration and its mock together · a glossary guard test · pipeline order · the gate's check list · path-scoped rules for migrations, repositories, client, tests · the rules files agree, a test compares them.

Not verified by the reader: test names, class summaries and CLAUDE.md read in full; test bodies and the detail files not read line by line, so "portable" is a judgement from summaries.

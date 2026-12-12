# the project — the concurrency policy

What runs together in the project, what waits, and why — the ledger of every orchestration the 2026-11-13 survey found, the page
sections, the one bound on extra database scopes, and how to add a group of reads. a work item (the enterprise plan's §9), written
by Lane 540 on 2026-11-13. The rule is `CLAUDE.md`; this file applies it and never restates it — where the two differ,
`CLAUDE.md` wins and this file is corrected in the same change.

## 1. The rule

`CLAUDE.md` «Independent work runs together — from the page to the database» (the lead, 2026-11-13), its four points, with
their full text in `docs/rules/runtime.md` under the same heading:

1. **The page** — each independent section asks at once, through its own hook, and draws on its own (section 3 below).
2. **The server** — independent operations inside one action start together, under a bound sized to the connection pool
   (section 4 below); in order only where a result, a business rule, a transaction or a limit requires it.
3. **The data** — never two operations at once on one `DbContext`; a batched query beats concurrent ones; separate contexts
   only where a different snapshot is acceptable; one transaction owner per business command.
4. **The proof** — tests of the overlap, the order kept, the bound, cancellation and rollback, and the before-and-after numbers
   under the load test.

The order of precedence when they conflict is `CLAUDE.md` «Performance»: security, correctness, data integrity, reliability,
performance, maintainability.

## 2. The ledger

One row per entry of the survey (`handoff/enterprise-2026-11-13/inputs/concurrency-ledger.md`, sections A1–A4 for the server and
B for the client; its IDs kept). Columns as the enterprise plan's §9: the operations, the prerequisite, the data and transaction
owner, the downstream resource, the per-operation timeout, the total deadline, the active limit, the waiting limit, the retry
owner and its maximum, cancellation, partial failure, the decision and the evidence. «—» is none; «req ctx» is the request's
own `DbContext`; «own scope» a DI scope of its own (`OwnScope`). Decisions: **SEQ** sequence required · **BATCH** one query
preferred · **BOUND** safe bounded overlap · **DONE** already overlapped · **BG** background with durable intent · **CAND** a
candidate wait not taken in this wave. A decision of this session is in bold with its row.

### 2.1 Already overlapped (A1)

| Use case | Operations | Prerequisite | Owner | Downstream | Per-op timeout | Total deadline | Active limit | Waiting limit | Retry owner / max | Cancellation | Partial failure | Decision | Evidence |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| B1 Registration: Najm policy + X-ray reading | two `InOwnScopeAsync`, `Task.WhenAll` | validated request, settings | own scope each | Najm HTTP; legacy DB | Polly attempt; legacy none | 30 s (`IntegrationHttpDefaults.Timeout`) | 2 per registration | — | Polly, safe methods only | yes | each costs only its own answer | DONE | `RegistrationCallsTogetherTests` |
| B2 Assembly: Absher, low-energy X-ray, Najm | three `InOwnScopeAsync`, `Task.WhenAll` | an airport; Najm enabled | own scope each | legacy DB; Najm HTTP | as B1 | none on the cabin/job path | 3 per assembly | — | as B1 | yes | per source; a defect thrown, no sibling cancelled | DONE | `MovementAssemblyTogetherTests` |
| B5 Kiosk escalation within a budget | assembly in its own scope, `Task.WhenAny` with the budget | — | own scope to the assembly's end | as B2 | — | `AssemblyBudget` 30 s | 1 per escalation | — | — | linked source on the wait's end | the case goes to the desk without a snapshot | DONE | `KioskTests` (a kiosk that stops waiting) |
| B29 Single fill of a cache key | per-key turn in `CacheFillGuard` | — | the guard (singleton) | — | — | — | 1 factory per key | waiters, cancellable | — | each waiter's token | a failed factory lets one waiter run its own | DONE | `CacheFillRaceTests` |

### 2.2 Candidates (A2)

| Use case | Operations | Prerequisite | Owner | Downstream | Per-op timeout | Total deadline | Active limit | Waiting limit | Retry owner / max | Cancellation | Partial failure | Decision | Evidence |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| B18 System stats («مراقبة النظام») | histogram, distinct users, integration stats, outbox counts, open staffed lanes, unconsumed reads, running and due; then the last errors | the last errors need the failed systems | first reads in own scopes, the rest and the last errors on req ctx | the project DB | provider default | — | `Performance.ParallelReadSlots` across the process | 0 (admission, never a queue) | EF execution strategy | yes, one token to every read | the first added read's exception, as before | **BOUND — a work item, Lane 540**; cached through `ICacheService` (one fill per key) | `DashboardTogetherTests`, `DashboardRelationalTests`, `IndependentReadsTests` |
| B18 Pipeline («مسار العمل») | open items, flow edges, state durations, opened today, outcomes today, roots per hour; then item states and versions | the versions need the edges' and durations' rows | as above | the project DB | provider default | — | as above | 0 | EF execution strategy | yes | as above | **BOUND — a work item, Lane 540**; «today» from the airports' midnight | as above |
| B16 Central desk load | states, events of the last day, airports with desk work, airports waiting (every airport only) | the SLA and capacity loops need the airports | as above | the project DB | — | — | as above | 0 | — | yes | as above | **BOUND — a work item, Lane 540** for the head reads; the SLA and capacity loops stay (BATCH, not taken) | `DeskLoadRelationalTests` |
| B13 Outbox delivery | per row: claim, re-read, deliver, save, project | an older feed row of the same movement first | one ctx for the batch | barrier, X-ray host, SMTP, legacy feed | Polly attempt; SMTP 30 s | none per batch | 1 | — | outbox 5 or 10 over Polly over Hangfire 0 | yes | a row fails alone | **decided after the load campaign (E17), a work item** | `OutboxRelationalTests` |
| B14 Workflow timers sweep | per due instance: fire, back off | — | own scope per instance | effects' own | effect's own | none | 1 | — | back-off 5 min | yes | per instance | **a work item, lane 542** | `TimerSweepTests` |
| B12 Assessment sweep | per movement: risk, thresholds, record, follow | — | one ctx for the sweep | SAS risk engine | `Risk.SasTimeoutMs` 5 s | none | 1 | — | Hangfire 2 and the sweep | yes | per id | **a work item, lane 542** | — |
| B10a Camera read: two hub sends after the commit | live push, then notify | the notify's arguments read on req ctx | req ctx | SignalR | — | — | 1 | — | — | yes | — | **rejected**: the sends' argument reads share the request's context, so only a few ms of hub sends could overlap | `CameraSamplesRelationalTests` |
| B3 Assembly start-up reads | catalogue, then Najm enabled, then the partner calls | Najm needs its switch | req ctx | cache | — | — | — | — | — | yes | — | **rejected**: both reads are cached (`Reference`, `ReadOnce`) — microseconds to gain | — |
| B11 Automatic registration job | read, checks, codes, assembly, traffic and direction reads, movement types, register | the cabin reads share the job's ctx with the assembler | job scope | the project DB and B2 | — | Hangfire lock only | per read | — | Hangfire 0; the desk is the recovery | yes | refusal goes to the desk | **decided after the load campaign, a work item** | auto-registration tests |
| B19 Work item detail | definition, visibility, listed, branch, items, subject detail, data, lookups, names, briefs | the permission checks gate the rest | req ctx | the project DB | — | — | 1 | — | — | yes | — | CAND (low; mostly cached) | work queue tests |
| B6b Registration: reference ids | six cached `_reference.*IdAsync` | — | req ctx | cache | — | — | — | — | — | yes | — | **BATCH — a work item** (the broad-services lane, 1816) | — |
| B10b Camera ingest lookups | six cached lookups | — | req ctx | cache, DB | — | — | — | — | — | yes | — | BATCH (not taken) | — |
| B7 Risk, then thresholds | SAS risk, cached threshold setting | — | as the adapter's | SAS DB | 5 s | — | — | — | — | yes | fallback result | CAND (value about nil) | — |
| B40 Reference sync from the legacy system | per domain: legacy read, upsert | — | job ctx | legacy DB | none | job lock 600 s | 1 | — | Hangfire 1 | yes | not read to the end | CAND (not confirmed) | `LegacyFeedReferenceTests` |

### 2.3 Sequence required (A3)

| Use case | Operations | Prerequisite | Owner | Downstream | Per-op timeout | Total deadline | Active limit | Waiting limit | Retry owner / max | Cancellation | Partial failure | Decision | Evidence |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| B4 Assembly NIC → history → Istimara | three sources in the board's order | each skip rule reads the earlier answers | caller ctx, the draft | NIC HTTP, legacy DB, OCR | Polly; none; OCR deadline | — | 1 | — | Polly | yes | per source | SEQ: first source wins | movement assembly tests |
| B6 Registration preamble | bind, resolve, validate, idempotency, cabin gate, entry, the two questions | validation before idempotency; the cabin's turn before the number | req ctx | the project DB | — | — | one registration per cabin | — | — | yes | refusal throws | SEQ | `RegistrationCallsTogetherTests` |
| B8 Registration transaction | number, lock, insert, supersede, start, claims, close review, outbox, audit | fixed lock order | one transaction | the project DB | — | — | per cabin | — | number redraw + EF strategy (different faults) | yes | all or nothing | SEQ | registration relational tests |
| B9 Registration after commit | closures, learn, item states, linked hashes | — | req ctx | the project DB | — | — | — | — | — | yes | — | SEQ today; **a work item** asks to batch them (1816) | — |
| B15 Central sweep | complete and promote cases, then notify | one unit of work | one ctx | the project DB, SignalR | — | job lock 60 s | 1 | — | Hangfire 0 | yes | per-case transaction | SEQ | `CentralReviewCompletionTests` |
| B20 Select a cabin | read, device, transaction, push, notify | transaction before notifications | req ctx | the project DB, SignalR | — | — | — | — | — | yes | — | SEQ | lane service tests |
| B21 Dealing run assign | plan, roster, selection, picks in one transaction | — | one transaction | the project DB | — | lock 3600 s | one run per period | — | Hangfire 0 | yes | rollback | SEQ; BG above the ceiling | dealing run tests |
| B22 Population build | page by page, each saved | page n before n+1 | job ctx | the project DB | — | lock 3600 s | one per period | — | Hangfire 0; the run row | yes | progress kept | BG with SEQ inside | population builder tests |
| B23 Quality write commands | read, check, write in one save | read before write | req ctx | the project DB | — | — | — | — | — | yes | transaction | SEQ | functional tests |
| B35 Legacy readers | settings, header query, passengers query | passengers need the header's key | adapter's ctx | legacy DB | none (flagged) | — | — | — | — | yes | `IntegrationException` | SEQ | Absher tests |
| B41 Legacy feed apply | nine tables in one legacy transaction | keys and sequences | legacy ctx | legacy DB | — | — | 1 | — | the outbox (B13) | yes | rollback | SEQ | legacy feed tests |
| B36 NIC and Najm clients | settings reads, one HTTP call | settings first | adapter's ctx | HTTP | Polly | 30 s | — | — | Polly | yes | — | BATCH (settings in one read) | `IntegrationHttpTests` |
| B38 Alerts evaluation | settings, counts, probes, save | reads before signals | own scope per tick | the project DB, Hangfire storage | — | the tick | 1 | — | the next tick | stopping token | logged | SEQ | alert tests |
| B42 Audit and call logging | write in a scope of their own | — | own scope | the project DB | — | — | — | — | — | partly | — | SEQ by design (a separate transaction owner) | audit service tests |
| B37 EF retry owner | execution strategy on both engines | — | the ctx | DB | — | — | — | — | one owner, `DbErrors.TransientRetryCount` | yes | — | SEQ (infrastructure) | `RetryingTransaction` tests |

### 2.4 Bounded, background and gates (A4)

| Use case | Operations | Prerequisite | Owner | Downstream | Per-op timeout | Total deadline | Active limit | Waiting limit | Retry owner / max | Cancellation | Partial failure | Decision | Evidence |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| B31 Azure Boards client | one request per call behind the limiter | the limiter | singleton limiter | dev.azure.com (Local) | 30 s | attempts × 30 s + back-off | `RequestsPerSecond` | the limiter's delays | the client's own loop | yes | typed exceptions | BOUND | `AzureBoardsClientTests` |
| B32 Team board pull-request search | `Task.WhenAll` over five sources | — | singleton client | Azure Repos | 30 s | — | 5 | — | as B31 | yes | all or nothing | DONE | `AzureTeamBoardSourceTests` |
| B33 Member distances | `Parallel.ForEachAsync` | the heads first | a slot per member | Azure Repos | 30 s | the phase deadline | `RequestsPerSecond` | — | as B31 | yes | per member | BOUND | `AzureTeamBoardSourceTests` |
| B34 Outbound HTTP pipeline | standard resilience handler, safe-method retry | — | named client | partner HTTP | package default | 30 s | package default | package default | Polly only | yes | breaker | BOUND | `IntegrationHttpTests` |
| B25 OCR | singleton semaphore, deadline | — | singleton | CPU | `Ocr.TimeoutSeconds` | the same deadline | `Ocr.MaxConcurrent` | the deadline only | — | yes | `Errors.Ocr.EngineUnavailable` | BOUND | OCR engine tests |
| B24 Sample difference reads | `Wait(0)`, refuse when busy | — | singleton | the project DB | — | ceilings | `maxConcurrentReads` | 0 (409) | — | yes | busy refusal | BOUND | — |
| B26 API call log queue | bounded channel, one reader | — | the writer's scope | the project DB | — | — | 1 reader | 10,000, oldest dropped | — | stopping token | dropped under load | BG, not durable | API call log tests |
| B27 Diagnostics recorder | bounded channel, one loop | — | singleton | local files | — | 5 s at shutdown | 1 | capacity | — | partly | dropped when full | BG | `DiagnosticsHttpTests` |
| B28 Test runner (Local tool) | run in the background, pump the process | — | singleton | child process | — | — | 1 run | — | — | the run's own | — | BG, not durable (a Local/Development tool) | test runner tests |
| B30 Process-wide gates | one holder at a time | — | static or singleton | — | — | — | 1 | unbounded but cancellable; 0 for the download | — | yes | — | BOUND (one central instance) | `DeviceRebindTests`, `KioskCallTests` |
| B39 Hangfire jobs | `DisableConcurrentExecution`, explicit `AutomaticRetry` | — | job scope | — | — | lock 60–3600 s | 1 per job | — | assessment 2, reference sync 1, others 0 | Hangfire's token | — | BG | job tests |
| B43 Other background sweeps | scans | — | own scopes | the project DB | — | — | — | — | — | — | — | not read to the end | — |

### 2.5 The client (B)

| Use case | Operations | Prerequisite | Owner | Downstream | Per-op timeout | Total deadline | Active limit | Waiting limit | Retry owner / max | Cancellation | Partial failure | Decision | Evidence |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| F1 Missing Epic checks | one request per missing Epic | the Epics list | TanStack cache | the project API → Azure | — | — | the browser's | — | none | yes | 404 drops, other errors keep | BATCH (one read by ids) | `useMissingEpics` tests |
| F2 Catalogue counts | `Promise.all` over two suites | — | one query key | the project API | — | — | 2 | — | one retry | yes | all or nothing | DONE | testing tests |
| F3 Fixture images | one image after another | — | mutation | the project API (Local tool) | — | — | 1 | — | — | no | first failure stops | CAND (three images at most, a Local tool) | — |
| F4 Camera read from a fixture | image, then send | the send needs the image | mutation | the project API | — | — | 1 | — | — | no | — | SEQ | — |
| F5 Registration documents | hashes together, then upload | the upload needs the movement id | component | the project API | — | — | files | — | idempotency by hash | no | — | DONE + SEQ | registration page tests |
| F6 Reference codes tab | names → codes, gated on systems too | the lookup's name | TanStack | the project API | — | — | 1 | — | one retry | yes | — | **a work item**, fixed in lane 555 (1817) | reference page tests |
| F7 Test data tabs | probe, then right and status | the probe decides | TanStack | the project API | — | — | — | — | none | yes | tab not drawn | SEQ (a Local tool; 1734) | — |
| F8 PDF viewer | two module loads together | — | module loads | static assets | — | — | 2 | — | — | — | — | DONE | `PdfViewer` tests |
| F9 Device registration | challenge, register, prove, bind | each needs the server's answer | hook | the project API | — | — | 1 | — | none | no | — | SEQ (the key and fingerprint pair: CAND) | `useDevice` tests |
| F10 Sketch: camera then barrier | save camera, save barrier | the barrier names the camera | mutations | the project API | — | — | 1 | — | none | no | stop at the first failure | SEQ | `PortSketch.test.tsx` |
| F11 Sign-in bootstrap | `me(airport)`, else `me(null)` | fallback | provider | the project API | — | — | 1 | — | the fallback | no | — | SEQ | auth provider tests |
| F12 Write then refetch | save, then refetch or second save | read after write, row version | mutations | the project API | — | — | 1 | — | idempotency key | partly | — | SEQ | the hooks' tests |
| F13 Refetch after a reconnect | every active query at once | — | TanStack | the project API | — | — | mounted queries | — | one retry | yes | — | **a work item, lane 541**: the reconnect delays spread (jitter) | `hub.test.ts` |
| F14 Every other `enabled:` gate | a selection gate (an id, an airport, a dialog) | the user's choice | — | — | — | — | — | — | — | yes | — | no waterfall | — |

## 3. The page sections

From the survey of every routed page (`handoff/enterprise-2026-11-13/inputs/page-sections.md`): about 195 sections over 70 routes.
A route not listed asks for its sections together already and draws each on its own — no change. «Real» is a request that needs
another's answer (an id, a right, an airport, a business order); a draw-gate is a page whose requests start together but one
query's loading or failure blanks sections that could draw alone. The decisions are lane 541's R11.

| Route | Independent sections → requests | Found | Decision | Row |
|---|---|---|---|---|
| `/monitoring/system` | stats → `/api/dashboard/system`; alerts → `/api/monitoring/alerts`; diagnostics → `/api/diagnostics/state` | the card waited for the stats; a stats failure blanked alerts and card | fixed: each section its own states | 1823, 1831 |
| `/quality/forms/:id` | form → `/api/quality/forms/{id}`; tag lists → `/api/reference/lookups` | the tag lists waited for the form | fixed: asked with the form | 1824 |
| `/quality/report-designs/:id` | design; programs → `/api/quality/report-designs/programs` | the programs waited for the design | fixed | 1825 |
| `/quality/sample-records` («العينة») | sampling plan; draw → `…/sampling/draws` | the draw waited for the plan | fixed | 1826 |
| `/quality/programs/:id/sampling` | setup → `…/sampling`; plan → `…/sampling/plan` | the plan waited for the setup | fixed: each section its own error | 1827 |
| `/quality/qualifications` («قيود المؤهلات») | program rules; qualifications → `/api/quality/qualifications` | the list waited for the rules | fixed | 1828 |
| `/quality/teams` (edit dialog) | team; departments → `/api/quality/teams/departments` | the departments waited for the team | fixed | 1829 |
| `/admin/integrations` | status; channels | the channels gate blanked the head | fixed: the head draws at once | 1831 |
| `/admin/reference` («الرموز») | lookup names, systems; codes | the codes waited for the systems | fixed by the other session | 1832 (1817) |
| `/admin/workflow` (link with `?definition=`) | list, catalog, roles, …; the definition | the definition waited for the list | fixed by the other session | 1833 (1817) |
| `/admin/settings` | settings, effective, unset, rights, keys, lookups | draw-gate | the other session's lane | 1817, 1734 |
| `/register` and its three other routes | lookups, colours, makes, countries, cabins, reads; cities, models, visit (real) | draw-gate on lookups and countries | the other session's lane | 1817, 1734 |
| `/testing/test-data` | probe; camera-key right; simulator status | right and status waited for the probe (judgment) | the other session's lane | 1734 |
| `/admin/roles` | roles, rights, queues, systems, permissions, catalogue | draw-gate on the roles | kept: the roles are the page's subject | 1831 |
| `/account` | account; photo (real: the attachment id); airports | draw-gate on the account | kept: the account is the page's subject | 1831 |
| `/reports` | list; the chosen report's page (real: the list's first) | draw-gate on the list | kept: the rows draw inside the list's choice | 1831 |
| `/testing/tests` | current run, recent runs, counts, catalogue; results (real) | draw-gate on the current run | kept: a Local/Development tool | 1831 |
| `/lanes` | layout; roster; sketch accounts | the layout gates every tab | kept: every tab needs the layout | 1831 |
| `/` (pipeline) | board → `/api/dashboard/pipeline`; definitions; queue names (real: the board's code) | — | kept | — |
| `/central` | reviews, load, availability; names and portrait of the open case (real) | — | kept | — |
| `/work/items/:id` | item; X-ray card (real: a movement only); names | — | kept | — |
| `/quality/cases/:id` | case; form and program cases (real: from the case) | — | kept | — |
| `/quality/month-review` | programs, months, period, review, tabs (real chain) | — | kept | — |
| `/quality/programs/:id/processing` | steps; templates (real: only for an editor) | — | kept | — |
| `/quality/cases` | inbox (real: the scope's default needs the first answer) | — | kept | — |
| `/testing/ocr-test` | rights; samples (real: the samples' right) | — | kept | — |
| `/kiosk` | challenge → sign-in → the registration screen (real) | — | kept | — |
| every route (the shell) | `/api/auth/me` → `/api/pages` → the page | one serial step at sign-in and on an airport change | open: the lead's call (the survey's «could not decide») | — |

## 4. The bound: `Performance.ParallelReadSlots`

- **What it is**: how many extra database scopes the whole process may hold at once for the independent reads of composed answers
  (`IIndependentReads`, `ReadGroup`); every extra scope is one more pooled connection while its read runs.
- **The row**: General, category «الأداء», Int, default **16**, from 0 to 64 (a value written outside reads as the nearer bound);
  not required, not secret; edited on the settings screen.
- **How it applies**: when a group starts it reads the limit and takes what is free now (`IReadSlots.TryTake`) — admission, never
  a queue; the reads not granted run one after another on the request's own context, as before. A lowered value governs every
  group that starts after the save; scopes already admitted finish their one read and give their slot back.
- **0** turns it off: every read runs on the request's context, one after another — the behaviour before a work item, and the first
  thing to set if a pool shortage is ever suspected.
- **Why 16**: both engines' default pool holds 100 connections per connection string; 16 extra leave 84 for the requests' own
  contexts, the jobs, the hub and the audit writers.
- **How to tune**: under the load campaign (E17, 300 and 390 sessions), compare the dashboard class's P95 and the pool's peak
  connections with 0 and with 16 (the same workload, the counters the lead approved). Raise it only while the peak leaves room
  under the pool's maximum for the other users above; lower it at the first wait for a connection. «Faster» is never claimed
  without both numbers and their denominator (`CLAUDE.md` «Performance»).

## 5. How to add a group of reads

1. Only reads that need nothing of each other and return records — never a command; a figure that may come from another snapshot.
2. `var reads = _independentReads.Begin(ct);` then `reads.Add((sp, c) => sp.GetRequiredService<IRepo>().ReadAsync(…, c))` in the old order.
3. Everything a read touches comes from `sp` — the repository, `IOfficerAvailability`, the settings lookup; capture only plain values.
4. Never an `IQueryable`, a tracked entity or a service from the calling class: EF throws when one context's query enters another's.
5. `await reads.RunAsync();` then `.Value` of each result; a read that needs another's answer runs after it, on the request's context.
6. Tests: every read held at its gate enters before any is released (`OperationGate`, `GatedCalls<T>`); with the setting at 0 one at a time.

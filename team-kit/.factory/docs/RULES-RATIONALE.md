<!-- The reasoning and the incidents behind the rules in CLAUDE.md: the full CLAUDE.md as it stood on 2026-09-25, kept whole when the rules were shortened. CLAUDE.md is binding; this file explains it. -->

﻿# the project — rules for anyone (human or AI assistant) changing this repository

the source project is a government case-handling system: a .NET 10 API (`backend/`), a React client
(`frontend/project-web`), and one database that runs on **Oracle or SQL Server** (`Database:Default`). `docs/ARCHITECTURE.md` explains
the design; this file is the short list of rules that are enforced by tests and must never be worked around.

## Database schema — mandatory, enforced by `tests/Project.Tests/SchemaConventionTests.cs`

1. **Every table and every column has an Arabic description.** Put `[Comment("...")]` (namespace `Microsoft.EntityFrameworkCore`)
   on the entity class and on each mapped property in `backend/Project.Data/Entities`. Write it in Arabic as a DBA or an auditor would
   read it: what the value is, its format or unit, the code list when it is an enum (`Registered مسجّلة، Released مفسوحة …`), and
   "بالتوقيت العالمي (UTC)" for timestamps. Look at `Movement` for the tone. A missing, empty or non-Arabic description fails
   `dotnet test`, blocks the schema tool, and stops the API from starting in Development.
2. **A schema change is one entity edit plus two migrations**, never a migration for one engine only, and never `dotnet ef` by hand:
   ```powershell
   .\tools\Add-Migration.ps1 -Name <WhatChanged>
   ```
   It adds the Oracle migration (`backend/Project.Data/Migrations/Oracle`) and the SQL Server migration (`Migrations/SqlServer`), regenerates
   `deploy/sqlserver/001_project_schema.sql`, writes the numbered Oracle script `deploy/oracle/NNN_<name>.sql`, regenerates
   `docs/DATA-DICTIONARY.md` (the descriptions live inside both schema scripts; the 900 files went with 116.1), and runs
   the schema tests. Commit all of it together with the entity
   change, and add the new Oracle script to the table in `deploy/oracle/README.md`.
3. **Provider-neutral code.** No Oracle- or SQL Server-specific SQL, store types or error numbers outside `Project.Data`. The two store
   types that differ live in `ProjectDbContext.ApplyConventions`; error classification in `Project.Data.Infrastructure.DbErrors`. The one
   exception is `Project.Integrations/LegacySystem`, which talks to the legacy Oracle databases. When you touch a query, run it on both engines
   (`Database:Default=SqlServer` against the local SQL Server Express, see `README.md`).
4. Never edit a migration that is committed and applied; add a new one. Never create a column, index or table outside the entities.

**The identity cache is off.** Row 21 measured the jump: SQL Server keeps 10,000 `bigint` identity values
ahead and drops them at an unclean stop — thirty tables sat at 10,000 + their row count on 2026-09-23. the change request turned the cache off once
and it was lost twice over: its Oracle list was typed by hand (one old table name, ORA-00942, the API did not start — F110.1) and held
only the tables of its day, and the 116.1 squash then dropped the migration with no test noticing. Asked «هل أضيف إلى سكربت إنشاء القاعدة
ما يمنع قفز أرقام السجلات بعد توقف مفاجئ؟», the lead answered «نعم، أضفه», then «القاعدتان الآن، كل الجداول» — so the generator writes
`NOCACHE` for every identity column it creates, the migration's lines come from the model, and `IdentityCacheTests` holds both.
- 2026-12-02, a work item «the project on Oracle alone»: «SQL Server is not used anywhere» — one database on Oracle, one create migration and one create script per context, regenerated whole by `tools/Add-Migration.ps1 -Context <name>`; Hangfire's store follows in step 2.

## Errors — mandatory, enforced by `tests/Project.Tests/ErrorCatalogTests.cs`

1. **Never construct an exception.** Every error is declared once in the catalog under `backend/Project.Logic/Errors`
   (one file per domain) and raised from there:
   ```csharp
   throw Errors.Lanes.CabinNotFound.Raise();
   throw Errors.Platform.PortNotAllowed.Raise(port);          // {0} in the template
   throw Errors.Movements.RegistrationIncomplete.RaiseWith(errors);   // per-field payload
   throw Errors.Integrations.Unreachable.RaiseFor("ClaimsHub", ex);        // integrations name their system
   ```
   The exception constructors are `internal` so this is the only way in. A message written at a call site has no code,
   which is the thing this exists to prevent.
2. **A code is two letters and five digits**, the letters being the category — `VL` validation, `BS` business rule,
   `DT` not found, `AU` unauthorised, `FB` forbidden, `CF` conflict, `IN` integration, `SY` system — and the digits
   running in sequence within it. Success stays `I000000`. To add an error take the next free number in its category;
   the tests fail on a duplicate, a malformed code, a prefix that disagrees with its category, a non-Arabic message, the
   same message twice in one category, a gap in the numbering, or a template whose placeholders are not `0..n`.
3. **Codes are permanent.** Support and officers quote them, and the client prints them on screen. Renumbering a
   released code breaks a runbook — add, never renumber.
4. **The code is the provenance, and it is the only thing published.** `ExceptionHandlingMiddleware` writes the
   matched controller and action to the **log line**, never to the response: what class served a request is the project's
   internal shape, and publishing it maps the backend for anyone probing it while telling an officer nothing they can
   act on. The screen shows the code under the message, right-aligned, and the correlation id beside it; `DT00005` is
   declared on exactly one line of the catalog, so it locates the failure more precisely than a controller name would,
   and the correlation id finds the log line that does name the endpoint. Nothing needs doing per endpoint.

## API responses — mandatory, enforced by `tests/Project.Tests/LogicTests.cs` (`ApiContractTests`)

the project has two response contracts and they do not overlap. The HTTP status says which one to expect, so no caller reads
a flag to find out whether its request worked.

```jsonc
// 2xx
{ "data": { }, "count": 95 }        // count only when the endpoint pages
// 4xx / 5xx
{ "errors": [ { "code": "CF00007", "message": "الكابينة مشغولة بموظف آخر" } ] }
```

1. **Leave through `Success`, `Page` or `Done`** on `ProjectControllerBase` — there is no fourth way. A write with
   nothing to return answers `Done()`, which is 204: a 200 carrying `true` is a body that says what the status said.
2. **A failure is thrown from the catalog, never assembled.** The middleware maps the exception type to the status
   (`ValidationException` → 422, `ConflictException` → 409, `IntegrationException` → 502 …) and writes the contract.
3. **These fields are banned from the wire** and a test asserts their absence: `isSuccess` and `statusCode` (the HTTP
   status already said it, and a second copy can disagree with the first), `pagesCount` (it is `ceil(count / pageSize)`
   and the caller chose the page size), `refId` (every response carries `X-Correlation-Id`), `controller` and `action`
   (see rule 4 above).
4. **No success sentence.** Which button was pressed is known only to the screen, so the Arabic confirmation lives in
   `frontend/project-web/src/shared/i18n/ar.ts` under `ar.done`, beside the button.
5. **Never return an entity.** Project to a DTO in the query, so the columns a screen does not draw are not read from
   disk, not serialized and not sent — `Project.Logic/Audit/AuditQueryService.cs` is the worked example: its three list
   endpoints leave `RequestBody`, `DataJson`, `RequestJson` and `ResponseJson` in the database where they belong.
6. **An unexpected exception says nothing.** No type name, stack frame, SQL or Oracle error reaches a caller; the
   detail goes to the log, which the correlation id finds.

## Performance — the rules that have already been paid for

1. **Aggregate in the database.** Never read a window of rows to count or average them in C#. The system dashboard
   groups by endpoint and a 25 ms duration bucket in one query and reads the percentile off the histogram; it used to
   pull every `ApiCallLog` row in the window into memory, every 30 seconds, per viewer.
2. **A dashboard answer is cached** for its refresh interval, so N viewers of the same window cost one query.
3. **Every list is paged and the ceiling is the server's** — `PagedRequest.MaxPageSize`, not the caller's number.
4. **Routes are split** (`app/router.tsx`). Sign-in, the shell and the home screen are eager; everything else, and the
   chart board inside the home screen, loads when it is first opened. Check the entry chunk after adding a dependency:
   `npm run build` prints it.

## Caching — mandatory

**A cached answer is read once and held until something changes it.** The duration is a backstop for a row
changed behind the application's back — a DBA, a restored backup, another instance — and never the mechanism.
Re-reading on a timer to discover that nothing changed is work done for nothing, and a cache that is not
cleared by the write that makes it wrong is a correctness defect, not a tuning problem.

**One exception, and only one: an answer computed over rows that are still moving.** The dashboard's counts have
no write to hang an invalidation on, because every declaration an officer submits changes them; there the
duration is the mechanism. That is `Derived`, and a new cache belongs in it only when nothing could clear it —
not when clearing it would merely be inconvenient.

**Every lifetime is named once, in `Project.Logic.Common.CacheLifetimes`,** and read from the settings rows
`Cache.*Seconds` so an environment can differ without a source change. Seconds and not a `TimeSpan` string, because
`Bind` throws on one it cannot read and a row that stops a start puts the screen which would fix it out of reach. A new cache picks the row that describes it; it does not
write its own `TimeSpan.FromMinutes(…)`. There were five such constants scattered across four services before
this rule, with no way to see them together.

| Row | What it holds | Why that long |
|---|---|---|
| `ReadOnce` — 1 day | settings, the page catalogue | they change when an administrator changes them and at no other time, and the write clears them |
| `Reference` — 10 minutes | lookups, codes, colours, makes, models, ports, countries, cities, published workflow definitions | edited by more people, read on every screen; a write still clears them |
| `Permissions` — 60 s | a user's effective permissions on the stale-token path, and whether the account may still act | these have to be right rather than cheap; an administrator's setting still overrides the first |
| `PermissionStamp` — 1 s | the one row every token is compared against | one primary-key read; short enough that instances agree, long enough not to run per request |
| `Derived` — 20 s | the dashboard's counts and percentiles | nothing can clear it; 20 s against a board that refreshes every 30 makes N viewers one query |

**A cache with no way to be cleared is unfinished.** Where nothing in the application writes the rows yet —
`SEC_PAGES` today — expose an explicit reload rather than requiring a restart: `POST /api/pages/reload`.
Restarting the API at a live site is not a refresh mechanism.

**The permission stamp is not a cache of permissions.** It is the number that says whether the permissions
already inside a token are still current: equal means trust the token and read nothing, different means read
the database. Shortening it is a latency decision; removing it means a revoked permission survives until the
token expires, which is a security decision and not one to make for performance.

## Every table has its own Id — mandatory

**No table is created without an `ID` of its own.** Not a join table, not a counter, not a table whose natural key
looks sufficient. `AuditableEntity` already carries it and most tables inherit it; the three that did not —
`SEC_ROLE_PERMISSIONS` keyed on the role and the permission, `MOVEMENT_COUNTERS` on the port and the day,
`IDEMPOTENCY_RECORDS` on the request key — now have one too.

**The natural key does not disappear; it becomes a unique constraint.** «One permission once per role» and «one
counter per port per day» are rules worth keeping and they are still enforced — what moves is the identity, not
the rule. A row is addressable by one column everywhere, which is what every tool, every screen, every audit
entry and every future foreign key expects.

A composite primary key is a defensible design in the abstract. It is not the design here, and half a schema in
each style is worse than either — see the section above.

## The service graph — mandatory, enforced by `tests/Project.Tests/ServiceGraphTests.cs`

**A graph is not exercised by testing the things in it.** Every class can be correct, every unit test can pass, and
the application can still be unable to start — because what fails is the shape the registrations make together, and
nothing that tests a part ever builds the whole.

That is not a hypothetical. From the change request until the change request, **thirteen change requests, the project could not start on any
server**:

```
ISettingsService → IReferenceService → ILegacyReferenceReader → LegacySystemConnectionFactory → ISettingsService
```

The container refuses a cycle the moment anything resolves `ISettingsService`, which is nearly every request. The
suite grew from 277 tests to 282 over those thirteen releases and every one of them passed the whole time, every
screen worked, and no gate, review or build said a word.

**It hid because a configuration switch changes which implementations are registered.** `Integrations:Mode` picks
the live adapter or the simulated one, and they do not have the same constructor: `SimulatedReferenceReader` takes
neither the connection factory nor the settings service, so the ring does not close under `Simulated`. `Local`
simulates. The six servers do not. The one machine this is developed on was the only one where the graph was
sound — and it is the only machine anybody ever started.

**So the rule is about switches, not about cycles.** A cycle is what happened to be wrong this time.

1. **Every switch that changes a registration makes a second graph, and a graph nobody builds is a graph nobody
   tests.** `ServiceGraphTests` builds the container for **each value of every such switch** — today `Live` and
   `Simulated` — with `ValidateOnBuild` and `ValidateScopes`, which walk every registration's constructor chain
   instead of waiting for the first request that needs it. Adding a switch of that kind means adding its values
   there, in the same change.
2. **`ValidateOnBuild` is not enough on its own** for a scoped service: it validates descriptors, and a scoped
   chain is only fully walked when something asks for it in a scope. The test resolves the services by name as
   well, and the ones the last failure ran through are named explicitly.
3. **Nothing in that test connects to anything** — the connection string points at `Server=nowhere` and the
   host-supplied services are stand-ins. The question it asks is «could this be made», which is the only question a
   graph defect answers wrongly, and the four of them run in a second.
4. **A test written after a defect is worth what it would have caught.** Put the defect back, watch the test fail,
   then restore the fix. A test that has never failed has never been shown to have teeth.

**And the wider reading, which is the part that generalises past dependency injection:** a machine that is
configured unlike every other machine is not a place a system can be shown to work. `Local` simulates its outside
systems, and that one difference hid a startup failure on every server for thirteen releases. When something is
only ever run in one configuration, what has been tested is that configuration — see
«Built once, configured per environment» below, which is the same thought from the other end.

## Reference data is seeded — mandatory

**Every lookup, reference and initial row is written by `ProjectSeeder`, so an empty database becomes a working
one on the first start and nothing has to be imported by hand.** That covers `REF_CODES` and its categories,
countries, cities, ports, colours, manufacturers and models, settings and their categories, permissions and
their groups, roles, pages, the integration catalogue, and anything else a screen reads before a user has
typed anything.

**Adding a row to one of those tables means adding it to the seed in the same change.** A row inserted by
hand, by a script, or by a migration exists on the machine where it was inserted and nowhere else: the next
environment, the next developer's clone and the next fresh install all come up without it, and the screen
that needed it is empty with no error to explain why.

**A migration is not a seeding mechanism.** Migrations carry schema, and a one-time data correction where a
column has moved — nothing else. Data a migration inserts is invisible to the seeder, so the seeder will not
re-add it, will not correct it, and will not know it should exist.

**Re-running the seed is expected and must be safe.** The convention every list here follows is: create the
row when it is missing; fill a field that is still empty; **leave alone anything an administrator may have
changed on a screen.** What the code owns follows the code — a setting's name, a channel's description — and
what describes this installation does not.

**A row the code stops reading is retired by the seed, never left behind.** `RetiredSettingKeys`, `RetiredPathwayCodes`,
`RetiredChannels` and `RetiredPermissionCodes` are the lists (all empty since 116.1's baseline of 2026-09-26); each deletes its rows from every database that ran the older seed,
clearing what names them first. A permission was the one that had no list: `admin.cameras.simulate` outlived its
button by eight releases, granted to ADMIN and offered on the roles screen, because deleting a code from the seed's
list only stops the seed adding it. Deleting a seeded row from the list means adding it to the retired list in the
same change, and a test holds that nothing in the code still reads it.

**Where the rows live.** Small lists are tuple arrays in `ProjectSeeder`. Large ones are a CSV compiled into
the assembly under `Project.Logic/Seeding/Data/` with a catalogue class beside it (`GeographyCatalog`,
`PageCatalog` and the other catalogues) — thousands of reference rows
arrive that way, and a spreadsheet somebody was sent is converted into one of those files rather than being
imported once into a database.

**The check is a new database, not a reading of the code.** Create an empty one, start the API against it,
and compare the row counts with a working installation. `tests/Project.Tests/SeedCoverageTests.cs` holds the
per-table expectations so a table that stops being seeded fails the build instead of the next deployment.

## No simulation in the code — mandatory

**Nothing in this application composes an answer an outside system was supposed to give.** Not a stub, not a
twin, not a null object: a method that builds its own return value without having called something is a
simulation whatever it returns, and «it only returns an empty list» is the form that hides longest.

Seven of them were deleted on 2026-09-21 — the registry, ClaimsHub, the payments service, the scanner host, the gate device, the legacy feed
writer and the legacy reference reader — along with the `Integrations:Mode` switch that chose between them
and a second camera-ingest endpoint that existed only to pretend a camera was attached. **A pretend answer
now comes from a Postman mock, over the wire, through the same adapter, the same timeout and the same
`INTEGRATION_CALLS` row as the real one.** The collections are in `tools/`; the only thing that differs
between a mock and the real service is the URL in the settings.

**The reason is not tidiness.** A simulated registry does not fail — it *answers*, with a name and a date of birth
it made up, and an officer reads that as the person in front of them. Code that can do that exists in the
binary on every server, one configuration mistake away from being reached.

**`Integrations:Mocked` is a declaration, not a switch.** It lists the systems an installation knows it has
pointed at a mock. It selects no implementation — there is only one of each — and the server never guesses
whether a URL is a mock, because it cannot. What it does is refuse to start when the list is non-empty and
the environment is not `Local`, which is the guard the mode switch used to be, and feed the «محاكاة» badge on
the integrations screen.

**Where the transport is a database, the mock is a schema.** A Postman mock cannot answer a database connection,
and for a while this file concluded that the legacy system therefore had none. That was the wrong conclusion:
what a mock has to be is *something at the other end of the same adapter*, and for a database that is a schema
with the old system's tables in it. the lead, 2026-09-21. `deploy/<engine>/legacy/020_legacy_simulation_schema.sql`
creates `KIT_LEGACY_SIM` on Oracle **and** on SQL Server, `Legacy.Provider` says which engine a machine has, and
the connection string is the only thing that differs — same adapter, same Dapper query, same `INTEGRATION_CALLS`
row. `Integrations:Mocked` names `LegacySystem` like any other system, and a server with that line refuses to
start. **No table of the simulation is an entity, in `ProjectDbContext`, or in any migration**: they are the old
system's tables, not the project's, and a test would be the wrong place to look for them.

**The feed is the one exception, and it is refused rather than simulated.** It calls a PL/SQL package with three
output parameters, which is Oracle and nothing else, so `Legacy.Provider = SqlServer` answers every read and
raises `IN00014` on a write. `Legacy.FeedEnabled` turns it off. Refusing is the honest outcome; answering
«accepted» to a feed nobody received is what the deleted twin used to do.

**Since TSK-14 (the lead, 2026-09-29) the feed is no exception.** «Never write a logic inside the database … Just use
entity framework», and for production «Yes, EF writes directly»: the package is gone, translated line by line into
`LegacyFeedApplier`, and the project writes the old system's tables itself through `LegacySystemDbContext` — the old system's
own context, with no migrations — on Oracle and SQL Server alike, so the SQL Server simulation is fed like the real
Oracle and `IN00014` is retired. The tables the feed writes are entities of that context; they are still in no migration
and never in `ProjectDbContext`. The paragraph above is the record of how it stood before.

## An integration and its mock move together — mandatory

**Any new integration, and any change to one that exists, updates the Postman collection and the mock server in
the same change.** the lead's rule, 2026-09-21. It is not a tidiness step and it is not optional: the collection
is the only description of those responses outside the adapters, so an adapter that moves without it leaves the
mock answering yesterday's shape — and every screen, every test and every developer machine goes on agreeing
with each other about something that is no longer true.

That means all of it: the request's method, path, headers and query · a saved example for **every** case the
change introduces, each reachable by its own `?case=` · the case-aware test script beside them · the settings
the script prints · and a run of the collection against the mock before the work is called done. Then say what
the run reported, in numbers.

Two tests hold the parts of this that a machine can check. `PostmanCollectionTests` fails when a URL setting an
adapter reads has no example at all, and fails when a field in an example is not one the adapter deserializes —
so a renamed field or a new system cannot pass the build quietly. What no test can check is whether the example
still matches what the **real** service sends; that is `LL7`, and it is why the contract file goes in
`migration/out/` and is read rather than remembered.

**An example written from a real transcript is anonymised before it enters the collection.** Measured 2026-09-24
(CL22): an outside system's live answer had been pasted in verbatim — a real owner's four names, national id,
passport number and chassis number — and the document reader's examples carried twelve real people's names,
document and personal numbers, barcodes, MRZ lines and a portrait, on the cloud mock and in six test files. Every
value that is a person's is replaced by a synthetic one of the same shape before the example is saved: names,
identifiers, passport and document numbers, VINs, barcodes, MRZ lines, photographs; a test asserts the synthetic
value or a non-personal field, never a value copied out of `migration/out/`. The transcripts themselves stay outside
the repository, as they always did.

The worked example is ClaimsHub. Its adapter was an invented `POST` carrying JSON nobody had agreed to; the real
contract is a `GET /details/verify` behind the airlines’ gateway, taking the crossing and the camera and answering
with the policy three levels down. Replacing it was one change that touched the port, the adapter, two settings,
the seed, the endpoint, the screen — **and the collection, its four examples, its test script and the mock**,
because a ClaimsHub adapter speaking the new contract to a mock still speaking the old one is a developer machine
that works and a site that does not.

## One approach, never two — mandatory

**Never solve the same kind of thing two different ways in the same place.** One concept, one source of truth says
do not write the *implementation* twice. This says something narrower and just as binding: where a set of things
share a kind, they share a convention — a code, a name, a unit, a format, a direction of sort, a way of saying yes.

It was broken in `REF_CODES`, which is the example worth keeping because it looked harmless. Fifty-two of its codes
were English keywords — `SUSPECT`, `CLEAR`, `RELEASE`, `SEIZED` — and two were the digits `1` and `2`, for the two
movement directions. Both spellings worked. Neither was wrong on its own. Together they meant that «what is a code
in this table» had two answers, so every reader and every future row had to ask which one applied. They are `ENTRY`
and `EXIT` now, and the numbers live in `LEGACY_CODE`, which is the column that exists to hold them.

The rule applies to anything that comes in a set: lookup codes · enum spellings · column names for the same fact ·
date and number formats · Arabic and English label style · units · route shapes · error categories · file and
folder naming · the shape of a DTO for the same kind of payload · the way a screen says «all» or «none».

**A difference an engine or a legacy system forces is not a second approach** — it is one approach with a recorded
exception, and it belongs in the column, the comment or the adapter that owns the exception rather than in a second
convention loose in the table. **The exception belongs at the edge, never in the schema.** `Direction` used to be
stored as a number «precisely because the legacy columns are numeric», and this file said so as the worked example.
It was the wrong example: an outside system's numbering had been copied into four columns rather than translated
once where that system is spoken. `REF_CODES.LEGACY_CODE` is the column that holds another system's spelling, the
adapters read it there, and the four columns point at the row like every other coded column.

**A lookup the application branches on is closed, and something must close it.** `MOVEMENT_DIRECTION` is a foreign
key now, so an administrator could otherwise add a third direction — a row that every rule written about entry and
exit would silently ignore. `UpsertAsync` refuses a code that is not one of the enum's members, which is what makes
the map from a row id to a `Direction` total and lets every reader use it without a fallback. A foreign key into a
lookup that code reasons about needs that guard, or the key has bought enforcement at the price of a hole.

**Before adding a row, a column, a code or a label, look at what is already there and match it.** When you cannot
match it, the answer is to change the existing ones too, in the same change — not to stand a second convention
beside the first.

**Every column that names a catalogue row is a key the database checks.** `REF_FIELD_LOOKUPS` used to record which
lookup or table each coded column read from, and it was deleted once the catalogue enforced what it described: a
relationship written down and not enforced is worse than either, and that table had become an instance of the
duplication it existed to prevent. The rule that replaced it is one line: **where the existing column can carry a
key it does, and where it cannot the column becomes an id.**

Both halves are in the schema, and a third answer turned out to be needed as often as either: **delete the column.**

**Thirty-four `*_CODE` columns carry a key**, counted by the query below — thirteen site codes, four country codes, two
plate cities as a composite on the country-and-city pair, a lane assignment's role, a permission on a page, an
instance's current and previous state and a history step's from-state, to-state and action as composites on the
definition the row is running, a state's queue, and a transition's from-state and to-state (thirty-six until EH-34
deleted a table that held two of them). **Eight could not carry one and became ids**: `COLORS.CODE` had no unique key, the camera writes its
colour as a number against a text column so no key could span the types, a model code is unique only inside its make
while a child catalogue carried its parent's id, a reference code's parent was named by a code *and* the lookup that code
lived in, and a state's one-key shortcut names a transition, which is identified by three columns two of which are the
state's own — see below.

**And six were deleted rather than keyed**, because each named a row that something else on the same table already
named: an instance's `DEFINITION_CODE` beside its `DEFINITION_ID`; a definition's `START_STATE_CODE` beside the very
state whose category says it; `REF_CODES.PARENT_LOOKUP` and `PARENT_CODE`; `CHASSIS_PATTERNS.MODEL_CODE` and its `-`
sentinel. Three more were **renamed**: `STATUS_CODE` on `API_CALL_LOGS`, `IDEMPOTENCY_RECORDS` and `INTEGRATION_CALLS`
is `HTTP_STATUS`, because 200, 404 and 502 are not the project codes and a column named as though they were is a false
positive in this audit for as long as it keeps the name.

**A composite foreign key built out of the row's own key columns is a trap, and it was measured twice.** A definition's
start state as `(ID, START_STATE_CODE)` made EF stop treating `ID` as store-generated — a property in a foreign key is
not value-generated by convention — and the scaffold dropped the IDENTITY off the primary key. A state's shortcut as
`(DEFINITION_ID, CODE, QUICK_ACTION_CODE)` made EF call it identifying and refuse to write `CODE`, so deleting a state
or a draft failed outright. Both are ids or gone now. What the composite would have added — that the transition starts
from *this* state — is checked when the draft is saved and again when it is published, where the author gets a sentence
instead of a key violation.

**Ten `*_CODE` columns carry no key.** That is measured, and the count comes from the query below rather than from a
list — this entry said *seven* while the query said **twenty-two**, and fifteen of those had never been looked at once;
later it said *eight* while the model had nine, two `LEGACY_CODE` columns long gone
and `CENTRAL_REVIEWS.PORT_CODE`, `IDEMPOTENCY_RECORDS.PORT_CODE` and `COUNTRIES.REGISTRY_CODE` never listed below. A number
in a document is not a measurement.

| What | Why there is no key |
|---|---|
| `PORT_CODE` on `MOVEMENT_COUNTERS`, `WORKFLOW_DEFINITIONS`, `CENTRAL_REVIEWS`, `IDEMPOTENCY_RECORDS` | **these four can be keyed and are not.** the lead said to leave the port columns alone in the change that did the rest; nothing about them is different from the thirteen port columns that do carry a key. The last two were never listed until L2 measured the model (2026-09-23) |
| `REF_CODES.LEGACY_CODE`, `COLORS.LEGACY_PLATE_CODE` and `COUNTRIES.REGISTRY_CODE` | the row's **own** identifier in another system — the old one, or the centre's numbering of a country — like `CODE` beside it. It points at nothing here, so there is nothing to point at |
| `PLATE_READS.PLATE_CODE` | the letter group a camera read off a plate. Text the vendor sent, not a code from a list |
| `WORKFLOW_TURNS.QUEUE_CODE` | an officer's turn in a work list. A queue row belongs to one version of a definition (`WORKFLOW_QUEUES.DEFINITION_ID`), and the turn must survive a new version being published, so it names the list by its code |
| `QUALITY_PROGRAM_STAGE_OWNERS.QUEUE_CODE` | a program's owner of a review stage. For the same reason as the turn: a queue row belongs to one version of a definition, and a stage outlives a new version of it, so the owner names the stage by its code |
| `API_CALL_LOGS.PORT_CODE` | an audit table records what was asked, including what does not exist. It is the `X-Port-Code` header as the request carried it, and the request refused for naming a port that is not there was the one whose log row the key refused. Its index stays |

The query is the check to run; the table above is what it is expected to return. Anything else in its answer is a
column somebody forgot to key, or one that should not exist at all — a code naming a row that another column on the
same table already names. `SchemaConventionTests` fails the build on the second kind, which is what
`WORKFLOW_INSTANCES.DEFINITION_CODE` was: a copy of the code of the row `DEFINITION_ID` points at, kept «for
searching without a join», surviving three rounds of keying because every round asked which columns had no key
rather than which columns should not be there.

```sql
-- every *_CODE column with no foreign key. Anything new here is either a deliberate entry in the table above
-- or a column somebody forgot to key.
SELECT c.TABLE_NAME + '.' + c.COLUMN_NAME FROM INFORMATION_SCHEMA.COLUMNS c
WHERE c.COLUMN_NAME LIKE '%[_]CODE' AND NOT EXISTS (
  SELECT 1 FROM sys.foreign_key_columns fkc
    JOIN sys.columns sc ON sc.object_id = fkc.parent_object_id AND sc.column_id = fkc.parent_column_id
    JOIN sys.tables t ON t.object_id = fkc.parent_object_id
  WHERE t.name = c.TABLE_NAME AND sc.name = c.COLUMN_NAME) ORDER BY 1;
```

## One concept, one source of truth — mandatory

**Never fix a defect only where it was reported, and never add a second implementation of something that already
exists.** Both halves of that sentence have been broken here and cost rework: a filter bar was moved to its proper
place on one queue screen while ten other list screens kept five older shapes, and a tile component was written a
second time in a second page file rather than shared.

### Fix at the level that owns the concept
Before finalising any fix, answer **"where else does this same rule, behaviour, concept or defect exist?"** and
search for the answer — do not assume the change is local. Trace every affected layer, module, endpoint, entity,
migration, screen and shared helper, then correct the **highest shared level that owns it** so the consumers
inherit the fix. A local patch is a defect when a systemic correction is available. Fix the root cause, not the
symptom: find the immediate failure, find the cause, find every consumer, find the parallel implementations, fix
it once at the right layer, propagate, then confirm no inconsistent copy remains.

### Search before you add
Before writing a new component, hook, service, validator, query, DTO, type, constant, utility, migration or
database object, **search for an equivalent first**. Reuse it, or improve it. If it is almost right, extend the
shared one — never stand a second one beside it. If you find duplication while working, consolidate it rather than
building on it; never add the third copy of something that already exists twice.

### A shared shape is a component, never a class name
**When several screens must look the same, what they share is a component.** A CSS class is not a shared
thing: nothing checks that a screen spelled it right, nothing lists who uses it, and nothing fails when it
does not exist.

Measured: the form layout in every dialog was a bare `<div className="grid cols-2">` written out at twenty
call sites, and the twenty-first wrote `form-grid` instead — **a class no stylesheet anywhere defines**. It
did not error, it did not warn, and `npm run build` was clean; the fields simply stacked full width, so the
التكاملات dialogs looked like nothing else in the application for as long as they existed. the lead's
words: «way the forms is not like the other system forms ?». A typed component makes that a compile error,
and gives one place to change what a form looks like.

`FormGrid` is that component. The same reasoning applies to every other repeated shape — a card, a toolbar,
a field row, a dialog footer: if two screens are meant to match, they import the same thing.

**The exception is a layout that merely resembles a form.** `grid cols-2` stays a plain class where it
arranges panels, tiles, read-only pairs or a list of checkboxes. Sharing those would be merging two things
because they look alike, which is the other half of this rule.

### Where the shared level is
Backend: base classes, interfaces, shared services, domain logic, extension methods, common validators, shared
policies, DI. A controller never reproduces logic that belongs in `Project.Logic`. Frontend: `shared/ui`,
`shared/utils`, `shared/api`, hooks, layouts, `shared/i18n/ar.ts`, configuration-driven behaviour — a screen never
carries its own copy of a component, a format helper, a label or a permission check. Database: no second table or
column for the same fact, no repeated SQL, no rule re-expressed per provider. A difference the engine forces is
not a licence to duplicate the business rule — see the schema section above.

### Duplication is prohibited in all of it
Schema, SQL, backend code, domain logic, business rules, validation, error handling, authorisation, API contracts,
DTO mappings, configuration, frontend logic, components, hooks, styling, localisation, constants, types, tests and
any documentation with a maintained source of truth.

**This is not a licence to over-abstract.** Share a thing when it is genuinely the same concept or is meant to be
governed by the same rule. Do not merge unrelated code because it looks alike. When one consumer needs to differ,
add an explicit extension point or a prop — not a copy.

### A fix is not done until
root cause identified · every consumer located · equivalents and duplicates searched for · the shared source of
truth found or created · the fix applied there · every affected layer updated · no unnecessary duplicate left ·
existing consumers still correct · verification covers the systemic behaviour, not only the reported screen.

## Built once, configured per environment — mandatory

the project is written on a development machine and deployed to company servers: another network, another database,
another domain. **Moving it there must never require a source change made only because the environment changed.**

- **Nothing that can differ between environments is written in source.** IP addresses · hostnames · server names ·
  URLs · ports · domains · database servers, names and providers · connection strings · file-system and storage
  paths · API, external-service and integration endpoints · CORS origins · allowed hosts · authentication settings ·
  timeouts · retries · cache durations · feature flags · credentials · certificates and their locations · broker and
  mail-server addresses · proxies · logging destinations · application limits · job schedules · integration switches.
- **Server configuration** is `appsettings.json` for what every environment shares and `appsettings.{Environment}.json`
  for the rest. Environment variables still win over both. Bind a named options object; never read a magic string
  at a call site.
- **Seven environments, and only the first is a person's computer.** `Local` is the developer's own machine and
  the **only** one allowed to simulate an outside system, show the API documentation, expose the Hangfire
  dashboard or serve without HTTPS redirection. `Development` is the development **server**, `Testing` the test
  server, then `Qa`, `Uat`, `PreProd`, `Production` — six servers that other people use, and a simulated answer
  on any of them is one an officer cannot tell from a real one. `Program.cs` asks `IsEnvironment("Local")` and
  never `IsDevelopment()`, which matches the name `Development` and would hand the development server exactly
  the licence this denies it.
- **There is no secret store, by decision.** the lead's words: «I need it clear in the app-setting without hiding
  passwords or anything». `dotnet user-secrets` is gone from the repository — the `UserSecretsId` is off the project,
  so the provider is not even registered — and connection strings, the signing key and the seed passwords are in the
  environment files where an operator can read them. The cost is stated once here and not argued again: whatever is
  in those files is in the git history of an Azure DevOps repository, and deleting it later does not remove it.
- **Three keys decide the database**, and they replace `ConnectionStrings` and `Data:Provider`:
  `Database:Default` (`Oracle` or `SqlServer`), `Database:Oracle` and `Database:SqlServer`. Both strings may be
  filled at once; `Default` chooses. Hangfire uses `Database:SqlServer` under its own schema rather than a fourth string.
- **Everything that is not needed to start the application and reach its database belongs in the `SETTINGS` table**,
  edited on the settings screen, not in a file that needs a deployment to change. That now includes the document
  reader, the OCR engine, the recurring schedule, the log level and the Kibana link. `ISettingLookup` is the one
  place the order is written — **the row, then `appsettings`, then the default in the code that asks** — and every
  moved setting was **deleted from all eight `appsettings` files in the same change**, so there is no second copy
  to disagree with the screen — a setting with a half in a file has two answers and the one nobody edited wins.
  `appsettings.json` went from 45 keys to 21 that way. `StartupSettingsReader` opens the table with the connection
  string that is already in configuration, **before a single service is registered**, which is what lets a value the
  host needs while it is being built still be a row: Elasticsearch, the attachments folder, response compression and
  the per-source log floors all arrive that way.
- **What cannot move, and why it is not a preference.** A value needed before the settings table can be read is not
  a candidate: the connection strings and the engine (they are how the table is reached), `Jwt:SigningKey` and
  `Seed:AdminPassword` (without them nobody can sign in to set them), `DataProtection:KeysPath` (the key that
  decrypts the secret settings cannot be a secret setting), `Jobs:Storage`/`SchemaName`/`WorkerCount` and
  `Cache:Provider` (choosing the shared cache without an address stops the start), `Integrations:Mode` (a server in
  simulated mode refuses to start, deliberately), and `Cors:Origins` / `AllowedHosts` (read before any user is known,
  and a wrong one locks the browser out of the screen that would fix it).
- **The test is not «read early».** It is: *would a wrong or missing value here stop the service starting, or stop
  somebody signing in?* If so it stays in a file, because then the screen is out of reach and the file is the only
  way back. It follows that anything which moves must be read **tolerantly** — naming a bad value in the log and
  using its default rather than refusing to start. `Compression:Level` used to throw on a typo and no longer does,
  for exactly that reason. `BootstrapSettings` lists them and the settings screen shows them read-only, with the reason and
  **whether each is set — never the value**, so «where is this configured?» still has one answer.
- **A required setting is a column, not a convention.** `SETTINGS.REQUIRED` is seeded from the code that reads the
  setting, never edited by an administrator, and `GET /api/settings/missing` is what the screen and the sidebar badge
  both ask with. Adding a setting the system cannot work without means adding it to `SettingRequirements.All`.
- **What is required is a requirement, not a key, and «set» is not «written down».** A requirement is satisfied by
  **any one** of its settings, because some things have two answers: the OCR engine needs its Arabic model, and it
  has it either from a folder on that server or by fetching it on first use. It was a flat list of keys, and that
  list could say neither of those things — so `Ocr.LicensePath` alone was marked required, a fresh installation
  reported nothing missing, the log said «The OCR engine is licensed from …», and every card came back «تعذّرت
  قراءة الصورة؛ التقط الصورة مرة أخرى بإضاءة أفضل», which reads as a camera fault and is not one. **A check that
  passes while the thing it guards cannot work is worse than no check, because it is evidence.** The second half is
  `SettingValues.IsSet`: a switch that is written down as `0` has a value and satisfies nothing, so «has a value»
  is the wrong test for a `Bool` and was the reason the «or» could not have worked even once it existed.
  `tests/Project.Tests/SettingRequirementTests.cs` holds both, and the defect was put back to watch it fail.
- **Client configuration comes from the server, not from the build.** `import.meta.env.VITE_*` is substituted when
  the bundle is compiled, so a value that differs per server cannot live there — it would need a rebuild to change,
  which is the opposite of «build once, configure per environment». `VITE_API_BASE` is the only legitimate one left
  and only because empty means same-origin, which every deployment wants. Anything else a screen needs is a settings
  row delivered in `/api/auth/me` — see `ui.docReader` and `ui.kibanaUrl`, and `session.clientSettings` for the
  modules that are not components and cannot use a hook.
- **Never buried in code** — not in a controller, service, component, hook, utility, repository, database or
  infrastructure code, startup, script, test, constant or static class.
- **A development default is allowed only where configuration wins over it and the default is harmless**, as
  `Program.cs` does for CORS. A required value that is missing should stop startup, not fall back to a developer's
  machine. A default that carries a credential is never harmless.

The gate greps for this (`CLAUDE.md` «The pipeline», gate step 9). **Its hits are leads, not verdicts** — a guarded fallback
and the design-time connection strings in `DataServiceCollectionExtensions` pass, because configuration wins and
nothing ever dials them. The first run caught one real violation: an operator link hard-coded to
`http://localhost:5601`, shipped to every user and wrong on every server. Fixed — and then fixed properly, because
the first fix only moved it to `VITE_KIBANA_URL`, which is still decided when the client is built.

## Repository hygiene
- Only application code is committed: no `Docs/`, `out/`, `images/`, analysis material, exports or local launch files.
- `appsettings*.json` carry real values, credentials included — see the configuration section. Never **echo, log or paste**
  one into a terminal, a commit message, an answer or a cloud worker: in a file the operator asked for is one thing, on a
  screen or in a prompt is another.
- `X-Port-Code`, `X-Device-Id` and `X-Queued-By` are security inputs: validated, never trusted as identity.
- Legacy PL/SQL that COMMITs (`stat_vhcl_nogam`, `chk*_rls`, …) is never called speculatively or from a test.
- Commit and push only when asked. Work on a `CRs/CR-n` branch — every CR branch lives under the `CRs/` folder (the lead, 2026-09-24). **Four long-lived branches — `main`, `development`,
  `testing`, `qa` — and none is pushed directly** (the lead, 2026-09-24: other members work in the same Azure repos):
  the release (then `/ipush`, now `factory release-prs`) commits the branch, merges `origin/main` into it and solves the conflicts, pushes it, then opens four pull
  requests — into `main`, `development`, `testing` and `qa`, in that order — a target that conflicts gets a helper branch
  `CRs/CR-n-<target>` carrying the resolved merge, so one target's commits never travel to another — and stops. the lead
  approves and completes the pull requests in Azure DevOps and asks for the next branch from `main` afterwards.
  Nothing merges into a long-lived branch from a developer's machine.

## Every task is registered before it is worked on — mandatory

**`docs/BACKLOG.md` is the register, and its name means what it says: a row in it is work that is not finished.**
the lead's words, 2026-09-21: *«any task i give it to you first register it there and mark it as not done, if you
work on it change it to done»*.

**Before the work starts, not after it.** The row goes in as ⬜ **not done** while the task is still only a
sentence in a conversation — which is the one moment at which it can be lost, and the reason the file exists.
Writing it afterwards makes the file a record of what happened rather than a register of what is owed, and those
two documents answer different questions.

**It becomes ✅ done only when it is verified, and the note says how.** A task with no verification named is not
done whatever the code looks like. There is no third status: half of something is still not done, and a row that
is partly closed says which half in its note — see `LL7`, where the collection is checked against the code and
cannot be checked against the real service.

**One table, six columns — Id, Parent, Priority, Task, Status, Notes — so the file opens and reads as a table.**
Description and clarifications go before or after it, and the long form of anything found goes under «The detail»
below the table, under the same id. **The open rows come first, and each half is ordered by priority** — critical, high,
medium, low (the lead, 2026-09-22), which `BacklogRegisterTests` holds along with the figures above the table. A task that was asked for carries the change
request that started it (`2.14`, `8.2`); something found while doing something else carries a severity letter
instead, because those are two different kinds of row and only one of them was ever requested. The parent is the
finding a task closes or the task it is one step of; the priority is a word — **critical**, **high**, **medium** or
**low** (the lead, 2026-09-22). Critical is where somebody is misled or a deployment fails, which is every `CL`
finding; high is what the lead asked for, what an outside reviewer marked High, and every `HL` finding; medium and
low are the `ML` and `LL` findings. The letters were `A`, `B` and `C` until the lead renamed them on 2026-09-30: every
id kept its number, `B12`, the one high finding, became `HL12`, and `A11`, medium, stayed `CL11` because `ML11` was
taken. A task the lead asks for is **high** unless he says otherwise.

**A short table of figures sits above the register**, and it is a reading of the rows rather than a second place to
record them: the total, how many are done and how many are not, and each of those split by the four priorities. It
is recounted whenever a row changes — a number that drifts from the table under it is worse than no number.

**Before a row is worked, the Miro boards say whether it is still true.** the lead, 2026-09-24, asked that any task or
issue in the backlog be verified on the Miro boards first, to see whether it is still true. The main board
`uXjVHpuhD0w=` carries the stories' detail documents and the Kanban, and a
row written from a reading of 2026-09-21 or 2026-09-23 may describe a story that has since been reworded, re-scoped or
dropped. The first step of every row is therefore a read of its story on the boards through the Miro connector, before
the spec; the spec says what the board says now and when it was read, and when board and row disagree the row's note is
corrected first and the work follows the board.
The sticky's **colour** is part of what the board says. The legend «معاني الألوان» on the board: green = reviewed and
classified · orange = for review · black = for deletion or careful review · pale yellow = not reviewed yet ·
**gray = outside the development scope (assumptions)**. the lead, 2026-09-24: *«In Miro, any sticky note in gray
means it is outside the scope of this system»* — a row whose story sits on a gray sticky is closed as out of scope
with the sticky named, and never built; a black one is not built until the lead says which of the two it is.

**What does not belong there:** anything a test already enforces — that is enforced, not owed — anything in this
file, which holds rules rather than tasks, anything that is a wish rather than a known gap — and never the mechanics
of delivering. A commit, a push, a merge, a branch, starting or stopping the application are how work reaches the
repository, not work that is owed, and they are not rows (the lead, 2026-09-21).

## Codex argues, Muse Spark hunts — mandatory

**Codex `gpt-6-astra` argues the spec of every non-trivial change before a line exists.** the lead's decision,
2026-09-21: *«make the codex mandatory in debate and argues … unless it takes long time and did not answer»*. The one
way out is the ten-minute cap — a Codex that has not answered in ten minutes is dropped (it was five until the lead
raised it on 2026-09-22), the stage proceeds on the other voices, and the closing answer says so in one clause. It is
never the only voice in a stage. It reads the repository itself, read-only, and is never handed `appsettings*.json`,
an auth file or a credential. How it is called is the `argue-plan` skill's (`codex.md`); its review of the
whole solution is `docs/reviews/2026-09-21-codex-remediation-handoff.md`, and every finding in it is a row of the register.

**Codex does not hunt — the lead, 2026-09-23 evening: it had used more than half of its allowance in two days.** The
hunt of a written change is the newest free Muse Spark's (`opencode/muse-spark-1.3-contributor-free`, `--variant
xhigh`, five-minute cap), beside Claude's own reading of the real files. A free-tier worker never receives a file that
names one of the project's entities, tables or columns, so Muse Spark hunts the spec and a redacted excerpt, and the real
input through the real code — the cheapest hunt, and the one that finds most — comes first, as the skill says.

## Opus 5.5 is the worker for everything that is not business or development — mandatory

**A deep search, running the application, a push, a pull, a merge, a build, a fetch, a file move, a translation, a
long mechanical edit, a whole-area review: delegated to Opus 5.5** — the lead, 2026-09-23 evening: *«delegate it to
Opus 5.5, it's your worker and your assistant in non-complex work»*. It is a sub-agent with the `opus` model, run in
the background with a self-contained brief, and it replaces `agy` and Codex as the ops worker. Claude keeps the
judgment (what to fetch, what to merge, when), the code that ships, the gate, and the verification of every report the
worker brings back — a worker's «done» is checked, never repeated. A push, a merge or a deploy still waits for
the lead's yes in that message. A worker silent for five minutes is dropped, the step is done here, and the closing
answer says so. The shared site keeps its one owner (see the rule on running locally); a worker started by Claude
runs under Claude's ownership and never touches another session's server.

## Claude orchestrates; every other AI runs through it — mandatory

**Claude is the orchestrator and the manager of every other model in this workspace.** the lead, 2026-09-23 night:
*«you are the orchestrator and the manager of all other AIs running through you»*. Codex, Muse Spark, MiMo, the
Opus 5.5 worker, any sub-agent: each is started by Claude, briefed by Claude, and its output is read, verified and
accepted or rejected by Claude — at every step, not at the end. Nothing another model produces reaches the
repository, the register or the closing answer without Claude having gone through it: a worker's diff is read line
by line, its tests are re-run here, its report is checked against the tree, and a finding it makes is a lead until
Claude has confirmed it. A model's «done» is never repeated as fact.

**The low-priority rows are the Opus 5.5 worker's to build, and Claude dives in at every step.** the lead, the same
message: *«ask Opus 5.5 to work on the low issues in the backlog and you dive in at every step»*. A low row goes
through the same stages as any change — registered, specified by Claude with numbers, argued by Codex, **coded by
the worker from Claude's spec**, hunted by Claude on the real diff, gated by Claude, committed by Claude — and the
worker gets the code stage only, on a self-contained brief that names the files it may touch and the verification it
must report. Critical, high and medium rows stay Claude's to code. The two run side by side — the lead, 2026-09-23: *«solve the medium issues in the backlog and drive Opus 5.5 to solve the low»* — so Claude codes a medium group while the worker builds a low batch, and the closing answer reports both. A worker's change that Claude has not read is not
done, and a row it closes is closed by Claude's verification, not the worker's report.

## Running locally
`taskkill /IM Project.Api.exe /F` before a build; `dotnet build backend/Project.Api`, then `dotnet run --no-build --project backend/Project.Api --urls http://localhost:5310`;
client `npm run dev -- --host localhost --port 5173` in `frontend/project-web` (5173 is fixed: it is the CORS origin). Development
logins are listed in `README.md`; passwords are the `Seed:*` keys in `appsettings.Local.json`, which is what both
launch profiles set.

**To sign in as any user while testing on `Local`, take the name from `SEC_USERS` and use the password `test`.**
the lead, 2026-09-22: *«u have all users in USERS table and the password is "test" for all of them»*, and again
*«take the User name from the table [SEC_USERS] and the password always "test" on the Local ENV»*. This is how an
officer's own screen is reached — a queue, a lane, a port scope — rather than only the administrator's.

It holds on `Local` and **nowhere else**: those rows are development data on a developer's own machine. The
`Seed:*` keys above are a different thing and still true, but they are the passwords of the accounts the seed
creates, which is a handful of the table. Nothing in this repository may ever write a password into a file, a
log, a commit message or a prompt — see the hygiene rules — and that includes this one when a real environment
is being discussed.

---

# the lead's words and the incidents behind the rules (moved out of `CLAUDE.md` on 2026-10-08)

`CLAUDE.md` keeps the rule and its date; this part keeps what he said and what happened, by section. The measured
incidents behind the pipeline's commands (the sandbox that returns nothing, the redaction artifacts, the reader that
passed its tests and misread three real cards, the undefined `form-grid` class, the `localhost:5601` link, the gate
that rejected a build at 400 px after the hunt had passed it) were in the retired pipeline manual beside the commands they shaped; the rules they produced are in `.factory/docs/rule-details/`.

## A request happens more than once
- A revision column existed, was commented as the concurrency check and was incremented on every write, but was never
  declared as the token: two officers taking the same work item were both told they had it, while only one did. One
  line declared it; the loser now gets a 409.
- A batch handler whose `catch` re-saved a conflicted record failed again uncaught and killed the whole batch — hence
  catch inside the loop, detach the conflicted entry, continue.

## Technical logs and business audit
- Asked whether the stored responses on «سجل التدقيق والاستدعاءات» should follow the masking rule 30.9:
  «لا تخفي شيء ولا تطبق أي قاعدة على الطلب الاستجابة، اجعل كل شيء مكشوف وواضح؛ لن يرى هذه الشاشة إلا أصحاب الصلاحية الذين
  لهم وصول لهذه الأسرار أصلًا، وألغِ القاعدة التي تخفي الأسرار».
- Asked separately about sign-in passwords and the hub's bearer token, with the consequence spelled out (every password
  readable in the log, its backups and exports): «لا إخفاء لأي شيء إطلاقًا، حتى كلمات المرور». The risk was named and he
  decided; it is not re-opened. The retired code was `RequestRedactor.RedactBody` (30.9 for persons' names, SEC-14 for
  secret-named values); base64 files are still replaced by their size.
- 2026-10-08, from the conflict fix of the Miro stories board (`uXjVEdd-ITY=`: NFR-066, NFR-067 and NFR-089 — one year,
  no sensitive data in logs and exports — against NFR-103 and NFR-120), the lead narrowed it by three decisions, each by name:
  HL47 — `API_CALL_LOGS` hides the secrets only (the sign-in password, the hub's `access_token`, the registry password), everything
  else in it stays clear as EH-16 decided; EH-61 — `INTEGRATION_CALLS` hides the personal fields and the secrets when the row
  is written, irreversibly, no original kept for anyone, the plate kept (the support key), and its retention is a setting
  with a 365-day floor; EH-62 — the diagnostics ZIP hides personal data (identity and passport numbers, names, plates) the
  way it strips credentials, reversing EH-56's decision ب. One list (`SensitiveFields`), one masking (`LogText.Mask`), one
  marker («[مخفي]»).

## An integration and its mock move together
- 2026-09-21: «if i ask you for any new integration or you update on any existing one you have to update the postman
  collections and mocks server is mandatory».
- 2026-09-30, lifting the anonymising rule for the development phase: «الغي هذه القاعدة الان فما زلنا في مرحلة التطوير».
  Earlier the three real استمارة photographs had entered the repository as OCR samples by his word:
  «تدخل المستودع كما هي».
- TSK-3, 2026-09-27, on the test-data screen: «I need to be able to add the scenarios with JSON files, not filling fields.
  This is a technical part and it should be a technical way. It means It is API then it should have JSON and the request
  JSON and the response if it is database means tables, ask me if it is not clear».
- 2026-09-25, when no live «No Data Found» answer existed for the centre's person lookups: «ضع أنت ردا من عندك — تخيل الرد
  او تصور الرد وقم بوضعه وتنفيذه واجراء الاختبارات عليه — لا تنتظر مني جلب مثال … لا يوجد لدي».

## One approach, never two
- 2026-09-24, on seeing the project's ten-row `COLORS` table beside a 632-row export of the old system's colours: «where is the
  rest of colors? … same we will have ID as PK, and the CODE hold the legacy system CODE». A design that keeps the project's own
  codes and adds a `LEGACY_CODE` column beside them is the one he rejected for imported lookups. 2026-10-08: «هذه هي
  القاعدة اليوم».
- B31, 2026-09-26: the kiosk stored a test car as «7453 ب ح ك», the inspector's plate-photo scan searched «7453BJK», and
  the queue answered «no match» with the car in it. He chose «One comparison key» over converting every plate to one
  stored spelling (screens would lose the camera's original) and over leaving the two spellings separate; the conversion
  covers Saudi plates only, so two different foreign plates never collapse into one key.
- 2026-09-19: «now in this table is see you use 2 approaches there one using English key word and sometimes you use
  numbers, so I need in all your rules just one mandatory rule the "don't ever use many approaches in the same thing"».

## the project's words
- DF-2, 2026-09-25: «The arm. The gate device. بوابة … All of them are the same thing» — so «حاجز» everywhere.
- EH-5, 2026-09-26, on seeing `Gate.BarrierUrl,CamerasAndBarriers` in the mock cases: «This will make a confusion. It will
  confuse the user and developers and everyone … one system for الكاميرات, one system for الحواجز … separate in
  everything in the system … the only connection between them may Camera ID». DF-2 had first merged them into one
  system; the codes `Camera` and `Barrier` were the ones `main` already had, so no deployed server needed its rows renamed.
- TSK-9, 2026-09-28: the drive-through passenger counter is «الأشعة منخفضة الطاقة», never «الجهاز الدولابي».

## One concept, one source of truth
- 2026-09-24: «one table for all attachments in the system and one folder … this table having the document id and this id
  will be in the rest of all tables … extendable and open close design pattern» — and the same for colours «like cities
  and countries».

## One type per file
- 2026-10-05: «Strict: every type its own file».

## Reuse is proved, and data access has one home
- 2026-10-03, asked whether the rules guarantee reuse: he chose rule plus gate check, a read-only audit, and the
  data-access hierarchy, and added «the same thing for the front end also». Later that day, after the queues (the lanes,
  the inspectors and the central desk each distributed work their own way, TSK-18): «search about the logic and make the
  logic generic».
- 2026-10-04, after asking why a store with queries sat in the logic layer: «انقلها إلى Project.Data»; and «any queries and
  search selects anything from the database … should be in the database layer and all logic layer can reuse them … one
  repository for one thing».
- What the audit found before the rule: one generic `IRepository<T>.Query()` with every service writing its own LINQ
  (14 services took `IRepository<Lane>`), 32 page files calling the API directly and 127 query keys written inline.

## Queues and distribution
- 2026-10-03: the nine principles were approved as «general, usable and extensible later».
- ML66, 2026-10-05: he chose option «أ» — the central desk's officers count wherever their central-registration role is
  granted, every other queue counts the role at the port.

## Nothing left unused after a change
- 2026-10-02: «never ever leave useless code after you change the code … you have to delete all this useless code and
  fields and everything related to it». The trigger: Lane 99 removed the manual lane choice but left
  `PlateReadDto.RegistrationDirection` sent and unread.

## Business decisions are data, not code
- ML40: the workflow engine hard-coded the reverse inspector's queues and role. the lead first asked for a rule
  for the engine, then (2026-09-29): «I need it as a general rule, all the code, not only workflow».
- 2026-09-25, asked which units needed an on/off setting per port: «كل هذا يجب أن يكون عن طريق ال workflow وليس عن طريق
  مفاتيح في الإعدادات — لماذا هناك نظام فرعي كامل اسمه workflow؟ … يجب على الشاشات كلها أن تقرأ من الورك فلو وليس من
  الإعدادات هل هي مفعلة أم لا». He chose one copy of the workflow per site over marking sites on each step of one shared workflow, and
  moved four settings into the workflow (`Flow.AutoXrayReferral`, `Flow.AutoRelease`, `Flow.ReleaseByInspector`,
  `Flow.RandomK9Percent`); `Flow.ReverseInspectionEnabled` was retired.

## Logic lives in the logic layer only
- 2026-09-29, after the Oracle feed package `KIT_LEGACY_FEED` and a lane about to write a SQL Server stored procedure:
  «never write a logic inside the database or inside the front end the logic only on the logic layer»; «Just use entity
  framework. I don't need to use any [stored procedure] in any way in any database in simulation … or anywhere else»;
  the feed: «Yes, EF writes directly». The client: «Business rules only».

## The screen offers exactly what the server accepts (124.1)
- 2026-09-29: «what is accepted in the back end is accepted from front end — can not have two checks for the same thing
  doing different rules of checks and come back with different results at all».

## the project never changes the old system's structure (123.1, 124.2)
- 2026-09-29: «لا تطلق تعديلات على النظام القديم فهذا خطير جدا» — after learning that two deployment scripts had added a
  table (the feed's log) and three plate indexes to the old system's database at every port.
- 2026-09-29: «إذا أرسلت للنظام القديم قيد حركة لا يتم التعديل عليه فيما بعد بأي طريقة أبدًا».

## Nothing needs the internet
- 2026-09-26: the development server has no internet access and «all the environment have no access to the internet»;
  the rule: «when you program the system you have to make sure it will not go to the internet at all or it will not need
  the internet at all». The port networks are closed: a call to the internet fails there and freezes, and a screen that
  waits for a web font or a CDN does not work at all.

## What the project owns in operations
- 2026-09-25: «There is no any backup. Don't take any backup for anything. The backup will be the responsibility of
  another team, not this system team» — the `Backup-Project.ps1` and `Restore-Project.ps1` scripts built for OPS-02 were
  deleted. «i did not need to take any backup, it should be fresh start, if i run the application it will create new
  database and connect to the elastic direct».
- Monitoring: he first said «on the existing Kibana»; Kibana turned out not to be running on the monitoring PC (only
  Elasticsearch, basic licence), so he chose alerts inside Project. CI pipeline: «لا نحتاجه».
- 2026-09-29: «the the project system did not works yet on any where still here from development»; «no, the feed runs at no site yet» — so Codex's request for an importer of the old feed log was refused.
- 2026-09-24 night, asked why the registry suspect rows were still open: «if this is the registry suspect RegistrySuspectPersonTests, there
  is no any call for the registry for suspect from the registry remove any and the risk engine is the only one for Risk massages».

## Built once, configured per environment
- TSK-12, 2026-09-28, after testing the project on a second machine and finding two databases pointing at different OCR
  paths: «لا حاجة لتثبيت أي Path على هذا الجهاز إطلاقًا لكي أتمكن من نقل المشروع على أي جهاز آخر».
- EH-6, 2026-09-26: after the development database PC was rebuilt a third time, he was offered a `Seed:Settings`
  section in `appsettings.Local.json` that kept the rule and chose the seed code anyway, for `Local` only.

## Delivery
- 2026-09-24: «you have to create PR for the main also … pull the main to the current branch CR-n then create 4 PRs».
- 2026-09-28: «any push should not be by Claude himself, should be by workers Sonnet or Haiku».
- 2026-09-23 night: «don't commit to the branch until I ask you to do it» and, seeing a worker's staged deletion of the
  licence: «don't remove this file AsposeKey.lic, leave it there».
- 2026-09-25, the change request: `appsettings.Local.json` had been left out of the commit because other members pull the
  repository; he chose «Commit it to the change request».

## Ask when anything is unclear
- 2026-09-25: «If anything is unclear, ask me immediately so you have a clear picture of what I mean and can determine if
  it conflicts with anything else … you must ask questions and seek clarification if something is ambiguous. You should
  also let me know if it conflicts with or causes issues for the system, any other page, any other business scenario, or
  the technical aspects».
- 2026-09-27, after four decisions were put to him in English inside a long answer: «اسأل الأسئلة بالعربي وكن واضحًا
  ومحددًا لكي أفهمك». 2026-09-28: «لماذا لم تعد تظهر لي الأسئلة بشكل خيارات وأنا أختار منها؟»; and on a question full of
  setting keys and environment names: «اسأل أسئلة بالعربي وكن واضحًا ومحددًا لكي أستطيع أن أفهم ماذا تقصد».
- EH-11, 2026-09-27: he chose «the cabin screen opens for the move permission»; the coder found it needed a new table
  `SEC_PAGE_ALTERNATIVES`; seeing the table: «لم اختر ذلك ربما فهمت مني خطأ او اخترت ذلك بالخطأ — لا حاجه لاضافة جدول صلاحيات
  موازي اذا كان سيحل هذا الامر اعطاء صلاحية اختيار الكبينه فليكن». The table was dropped and the permission granted.
- DF-34, 2026-09-28: asked (after a first question he found unclear, re-asked with the concrete values and an example) how
  a start-up correction should behave, he chose «مرة واحدة ثم يتوقف».

## No enhancement without the lead's approval
- 2026-09-29, Lane 61: three coder findings (C71, C75, C76) had been started as lanes after «start lanes for C71, C72, C75,
  C76, C77» over bare ids: «ممنوع إدخال أي تحسينات بدون أخذ موافقتي أولًا … لا مانع من الاقتراحات ولكن لا تنفّذ أي تحسينات
  دون الرجوع إليّ»; and «راجعني في كل الأشياء التي سوف تقوم بها».
- 2026-09-28, after Claude asked whether to change the default in his Codex config file too: «وما شأنك أنت بإعداداتي
  الخاصة بـ Codex؟ فقط غيّر الإعدادات التي أمرتك أن تغيّرها».

## Every task is registered first
- 2026-09-21: «any task i give it to you first register it there and mark it as not done, if you work on it change it to
  done. make this file readable and it can be opened and show as table, columns task and status notes»; «never register
  the tasks like push code to the azure or pull or create new branch or run the app or stop it».
- 2026-09-26: «i need to add a new name like defects and enhancements, i need to add tasks and the short cut is TSK».
- 2026-09-27: «when i said DF-n or EH-n or TSK-n that means n = last number +1».
- 2026-09-29: «SN means scenario, means add scenario for testing in the unit test»; «i need separate file for the test
  scenario … call it TestScenarios.md»; the same day a deadlock found in review was only going to be «named in the gate
  report» — hence every finding gets a row.
- 2026-09-30: the old `A`/`B`/`C` ids were renamed `CL`/`HL`/`ML`/`LL` with their numbers kept (`B12` → `HL12`).

## Claude decides and verifies every other model
- 2026-09-21: «i have a paid version of Codex gpt-6-Astra … make the codex is mandatory in debate and argues in the
  CLAUDE.md unless it take long time and did not answers … give the codex tasks also». 2026-09-22: «change the rule of 5
  minutes to be 10 of Codex waiting».
- 2026-09-23 evening: Codex had used more than half its allowance in two days, so it stopped hunting. 2026-09-25: «stop
  the argue with codex for now», and the alternating turns, because its allowance was nearly spent. 2026-09-28: resumed
  on his OpenAI account to save Claude's weekly limit, at medium on `gpt-6-astra`. 2026-10-05: «change that to codex sol
  6.1 --model gpt-6.1-sol -c 'model_reasoning_effort="high"'».
- 2026-09-28: «Why are you arguing with Fable? Where is the free AIs?» — after MiMo was silent once and GLM timed out
  once, the next argues and hunts had gone straight to a Fable sub-agent; hence no Fable fallback and the free models
  tried every time.
- 2026-09-23 night: «you are the orchestrator and the manager of all other AIs running through you».
- 2026-10-10, the review seats. The lanes took turns on `opencode` through one lock, so four lanes waited on each
  other; he chose «call the models directly, without opencode». What the day's tests showed: OpenCode's own free models
  refuse a direct call (HTTP 403, «OpenCode's free tier can only be used from within OpenCode»), so MiMo and Muse Spark
  stay inside `opencode` — and opencode 1.18.30 ran six at once with no lock, busy or limit line in any log, so the lock
  went. NVIDIA build's key answered (four calls at once to one model, no 429); OpenRouter answered on its free tier;
  Hugging Face answered HTTP 402 to every question (no free credit); Z.ai's own site gives GLM-5.3 only against a balance,
  and its free GLM-4.7-Flash was «temporarily overloaded» for the third time that day. His words: «Choice 1, and drop
  GLM-4.7, move Apodex up»; then, on the sheet corrected by the real-size test, «yes to the sheet, Sonnet in both seats»
  and «i dont need Fable 5.1 in the last i need sonnet 5.5».
- The real-size test behind the sheet (2026-10-10; a redacted spec of 45,102 characters with the argue prompt, and a
  redacted hunt folder of 52,803 characters with its spec or 4,943 without; every input through the boundary check first).
  **Holds a seat:** Nemotron 3 Ultra on NVIDIA build, argue starter — 113 s, four findings, each quoting the spec with a
  paste-ready fix. Nemotron 3 Super on NVIDIA build, argue bench — 53 s, one finding: it answers, not more. GPT-OSS 120B on
  Groq, argue bench — at high effort 23 s on 20,221 characters, four findings in the prompt's shape; its free plan refuses
  a message over about 24,000 characters, so it is asked for short specs only and a longer one is never cut for it. Kimi K3
  on NVIDIA build, hunt starter — on the excerpt without the spec 200 s, «CLEAN», which is what the refute had found for
  that lane; at high effort the same input took 589 s of the 600 s cap and named artefacts of the cut excerpt, so it runs
  at its default effort. MiMo and Muse Spark keep their seats through `opencode`. **Lost or never took a seat:** GLM-5.3
  and Kimi K3 with the whole spec — HTTP 504 at about 300 s, three times, streamed or not (hence a hunter on NVIDIA build
  gets no spec); GLM-5.3 on the excerpt alone — ten minutes of thinking and no finding; Mistral Large on NVIDIA build —
  HTTP 404, not offered to the account; Cohere North Mini Code on OpenRouter — looped on one sentence; Apodex 1.1 Mini on
  OpenRouter — spent its 16,000 tokens thinking and named only artefacts of the cut excerpt, so OpenRouter holds no seat;
  Hugging Face answers nothing without credit; Z.ai's GLM left the roster and the kit.
- The 2026-09-28 rule — no Fable fallback, nothing paid to replace a silent model — is lifted for **Sonnet 5.5 alone**
  (2026-10-10): the last resort of both seats, only when a free model of the seat was asked and none answered. «No Fable
  anywhere» stands word for word. Ruled at the lane's stop and shown to him: the bench is asked once, never in rounds; a
  step that asked no model (the boundary refused the spec, no excerpt) never asks Sonnet — the refusal is Claude's to read
  and fix; a message over a provider's limit is never cut; the sentence «retried once with a smaller excerpt» left the
  rules because nothing ran that retry; a refusal that names payment is terminal; only an answer's content counts, never
  thinking text; Sonnet's own last-resort hunt is not refuted by Sonnet and goes to Claude at the gate. His answer at the
  stop: no payment card is on the NVIDIA account or on the Groq account, so both keys are free-plan keys, and adding a
  payment method to either would make it a paid model — his decision alone. NVIDIA build's terms on training are not
  confirmed, so it is treated as a host that may train and gets only what any free model gets.
- 2026-10-10, the rate refusal that read as payment. Groq's ordinary refusal for rate, read live — HTTP
  429, code `rate_limit_exceeded`, type `tokens`, «Limit 8000, Used 5054, Requested 5191. Please try again in 16.8375s» —
  ends with an upgrade link whose path holds the word «billing». The kit matched its payment words over the whole body, so
  GPT-OSS was silent at once where 17 s would have answered. Since then a 429 is read from the provider's own code first
  (payment: the code or type `insufficient_quota`, or one that starts with `billing`; rate: `rate_limit_exceeded`, `tokens`,
  `requests`), from the words only when neither names a kind, and never inside a link; the wait is what the body asks,
  else the `Retry-After` header, else 30 s, inside the 600 s cap, and a rate refusal is asked again 20 times at most. A
  refusal that names payment stays terminal, as the rule says. The same lane: a seat script that stops on a
  missing input now prints its `SEAT` line as an error — `answered=0 asked=0`, every model `not-asked(error: …)` — so the
  run names it in `failed` and it is never read as the boundary's skip.

## Parallel lanes, one gate
- 2026-09-25: more than a hundred tasks, sent minutes apart — «parallel argue, parallel hunt … but only one gate and
  verify, because in this way we will take too much time».
- 2026-09-26: «i need you to name the tasks that working on lanes to be started with "Lane <n> " like Lane 1 , Lane 2
  after that what name at the last the tasks like you did».
- 2026-09-27: «i need columns Lane | Items | Status | Notes — Status: progress, done, not started, closed …etc»; on seeing
  «12» twice: «how that can be two lanes with the same number but different items». 2026-09-28: «In progress» shown for
  two lanes while nothing ran in the panel — hence the status «Spec». 2026-09-29: «lane status contain all tasks in
  backlog».
- 2026-09-28: Opus 5.5 paused as coder in favour of Fable in the morning, reversed the same afternoon when the Fable coder
  proved far more expensive: «update the rules resume continue with Opus 5.5 as a coder remove Fable from coding».
- 2026-10-11, the cut taken in the middle of a merge. Lane 220 was cut while another lane's merge-in-gate
  was writing the gate: its tree held 322 changed paths where the gate held 365 a moment later. The cut held the lanes
  folder's cut lock and the merge the gate's own, and neither waited for the other. Since then the cut takes the gate's merge
  lock for its snapshot — the one read of the gate's working files — and the same pair one level up is closed the same
  way: a gate is made, and a gate is merged into the main tree, under the main tree's merge lock.
- 2026-10-11, the runner jobs that answered a message. Four Haiku jobs in a row, each asked to run the
  cut, answered «lanes status ?» in place of running it, the relay note in their prompts; a worker started in a turn that
  holds a message of his receives it (measured five times that day), and no wording of a prompt keeps it out. The main
  session ran `cut_lane.sh` itself and edited each lane's run by hand to take the log. Since then the run takes the log
  of a cut or a merge-in-gate the main session ran (`args.cut`, `args.port`); who runs the two steps did not change, and
  he was told the same day that the main session runs them itself when a message of his is in the turn.

## The pipeline
- Why the lane template has a Tests table and edge tags: 68 fix-round items over 21 lanes were read for their cause — a test weaker than the spec 37 %, code that differed from the spec 22 %, proof missing 15 %, an edge case left undecided 13 %, rule hygiene 13 %; fix rounds were 29.8 % of a lane's cost. Template 2 answered with the Tests table, six tagged edge cases, the `<file>:<line>` report and the baseline proof; template 3 added five more tags, the Proof table and AMENDMENTS (`.claude/skills/spec-feature/SPEC_TEMPLATE.md`).
- 2026-10-12, the lane's new order, settled in chat drawing by drawing. Until then a lane was one run
  that began with Claude's brief, a Sonnet agent's check of Miro, the Opus coder's draft of the spec and the argue, stopped
  «waiting» for his yes, and was resumed; its steps after the yes were cut, code, verify, hunt and refute, one fix round,
  merge-in-gate, and at the gate «Claude's own hunt». His words, in the order he gave them: the stop and the yes move up —
  register, spec, his yes, then a lane that «will never stop»; «You will check the Miro … you will add one stage, we will
  call it ask.»; the cut becomes «private git»; verify, hunt and refute — he first wanted one stage, «Hunt», then agreed
  they stay three (three questions, three readers; a small fix skips hunt and refute and keeps verify); the gate's read is
  renamed «Gate review» — «Why the gate is hunting again?» — so «hunt» names one stage only; the fix: «limit 3 rounds, and
  use the simpler shape, and remove this word one round from the fix. It is just fixing.»
- The last change of that day, which made the order what it is: «I don't need to start a lane and then discover after some
  time it will stop or write any report to any enhancement because the argue found something. So we will … take out the
  argue and the correct specs from the lane to you. So you will be responsible about the argue and the correct specs
  before send it to the worker, the coder.» With it his earlier answer — «the programmer applies it and tells you at the
  end» — was withdrawn: nothing is applied beyond the plan without him, and «No enhancement without the lead's approval»
  stays as it is. «can you run parallel argue together?» — yes: Codex and the free arguers start together, so the turn
  file and the alternating turns of 2026-09-25 left the rules.
- The folder: «the folder should be outside the working space, like in the user temp folders»; asked for the exact place,
  «مجلد دائم في حساب المستخدم» — a permanent folder in the user's profile, not a temp folder, a fixed name with no session
  id, one folder per CR and lane; each stage writes one line in the lane's state file when it finishes, and a lane started
  again after the PC was off continues from the first unfinished stage.
- The retention: «every old lanes more than one month should be deleted» — every merged lane older than one month, its
  folder and its private worktree; for an unmerged one his answer was «يبقى وأخبرك به» — it stays, and he is told. A
  worktree's `node_modules` is a junction to the main tree, so it is removed as a link and never followed.
- Ruled on the argue of that spec, the same day (Codex, Nemotron 3 Ultra and MiMo answered; eleven findings accepted, one
  rejected): a state line means the stage succeeded, and the merge's line is written only after the merge and its check
  passed; rounds follow the run's flow — round 0 before any fix, round k after fix k; a stage that was interrupted is run
  again, and each is safe to run again; the log is written before the state line; the retention pairs a worktree with its
  folder from the state, never from a name; a lane numbered 224 or below and a gate numbered 66 or below count as merged —
  all were delivered by the change request, before a lane kept a state. Found while coding it: `verify_port.py` counts a removed line
  as still present when the same text stands elsewhere in the file, so
  the merge's line asks for every added line and reads the other count without obeying it; and `run_wait.sh`'s
  «script-exit=0» is not a script's own `exit=0` — `port_locked.sh` ends 0 after printing `exit=1`.

## Workers
- 2026-09-25: «i need to make sure this will not let sonnet to write any code it will just be in work missions».
- 2026-09-26, when the database PC came back empty: «checking database, run migrations, creating database, creating
  tables, columns, adding values there — all this from the operation works to the worker … and this kind of tasks don't
  register them».
- 2026-09-27: his screenshots and videos are examined by Claude itself, never described by a worker.
- 2026-09-28, after Claude had stopped the API, dropped the database and restarted it in its own shell: «why to run this
  by yourself? it should be a worker Haiku».

## Keep the cost down
- Where the money went (a measured investigation): about $1,190 spent, about 30 % of it on cache rebuilds; every session started at about 94k tokens and the main session's median was 343k; reading was the costly part (single reads of 330k, 222k and 60k tokens measured). Hence: filtered output, reads by line range, one brief per stretch of work.
- Token-saving trials, adopted: a longer prompt-cache lifetime −31 %; lean tool lists per agent −47 % of an agent's start context (12,589 → 5,542 tokens for a Bash+Read command agent with no `CLAUDE.md`); handing the worker its context and line ranges −35 % of start-up; auto-compaction at 500k; denying 7 unused tools −16.4 %. Recorded and not adopted: a code-graph pilot and the others whose saving did not repay their cost. `.factory/tests/engine` checks that every agent declares its own tool list.
- 2026-09-25: «stop the three sessions coordinations».
- 2026-09-28: one session of three days on Fable 5.1 carried 400–700k tokens into every step (every step re-sends the
  whole context) and took the Max x20 weekly limit to 95 % — hence a fresh session per CR and compaction past ~200k.
- 2026-10-03: hand-off notes in the handoff folder only.

## Answers
- A character budget per closing answer was missed in six of nine answers in one session, most of them on the turns that
  mattered most; the answers that ran long were carrying real caveats, and the shortest ones sometimes dropped them —
  hence the three-part shape instead of a length.
- 2026-09-19: «update your memories, rules, and code skill so that your answers are short, clear, and clean».
- 2026-09-22, with a screenshot of a mixed line reordered on screen: «اجعل الانجليزي في سطر والعربي في سطر حيث انها
  يتداخلان بشكل خطأ» and «لا افهم ما تقول في اغلب الاحيان».
- 2026-09-23 night, merging the explainer-graphic skill: «so I can understand you very well later».
- 2026-09-30: «هل يمكن ان تكتب لي بالعربي في مسائل البزنس — and if it tech ask in english».
- 2026-10-04: «لا ادري لماذا لغتك العربيه مكسره وغير واضحه في بعض الاحيان» — his example «على المبرمج أن يتعامل معها حين
  ينشر الزرع النسخة الجديدة», where «الزرع» was a literal translation of *seed*; the same day: technical words may stay in
  English inside the Arabic sentence.

## Running locally
- 2026-10-01, on `--host` with no value: «وعندما تبدأهم في اي مره قادمه اكتب للتتذكره دائما».
- 2026-09-22, on `Local` sign-in: «u have all users in USERS table and the password is "test" for all of them»; since 31.1
  (2026-09-25) the password is not checked at all on `Local`: «now you can login using username only».

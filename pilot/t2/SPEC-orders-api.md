# T2 · The orders API skeleton — spec for its coder (2026-12-09)

The trial's app is a small **orders** system the agentic factory will later change ("cancel an order"). T2 builds the skeleton a
colleague would have built before the factory arrives: the .NET 10 API on SQLite, its tests, its contract and the project's
guard tests. **This repository is not Bayan.** Bayan's rules do not apply to it, except: never read or touch anything under
`F:\ZatProj\ClaudeCode\Bayan\`, never print a secret. The repository's own rules are its `AGENTS.md`, which you write here.

Repository: `F:\ZatProj\ClaudeCode\AgenticTeam\pilot\pcs\lead\orders` (git initialised on `main`, empty). **Never commit, push,
add a remote or change git configuration.** The React storefront is not yours: it waits for a package download; leave
`storefront/` alone except for the one generated file named below.

## Stack and restore — no download
- .NET SDK 10.0.401 (installed), `net10.0`, nullable on, warnings as errors, implicit usings; central package management
  (`Directory.Packages.props`).
- Packages, exactly these versions (all already in this PC's NuGet cache): `Microsoft.EntityFrameworkCore.Sqlite` 10.0.11,
  `Microsoft.EntityFrameworkCore.Design` 10.0.11, `Microsoft.AspNetCore.OpenApi` 10.0.11, `Microsoft.AspNetCore.Mvc.Testing`
  10.0.11, `xunit` 2.9.3, `xunit.runner.visualstudio` 3.1.4, `Microsoft.NET.Test.Sdk` 17.14.1. Nothing else.
- Restore only from the cache: `dotnet restore Orders.slnx --source "$USERPROFILE/.nuget/packages"`. Never add nuget.org or any
  feed to a `nuget.config`, never run a restore without `--source`, never clear a cache. A package the cache lacks: stop and
  report its id and version.
- `dotnet ef` 10.0.11 is installed globally; generate migrations only with it, never by hand.
- Git Bash on Windows. Do not start the API on a port; tests use `WebApplicationFactory`.

## Layout (the factory's test selection depends on these paths — keep them)
```
Orders.slnx  Directory.Build.props  Directory.Packages.props  global.json (10.0.401, rollForward latestFeature)  .gitignore
factory.json            copy of F:\ZatProj\ClaudeCode\AgenticTeam\pilot\factory\tests\fixtures\factory.json, unchanged
AGENTS.md  CLAUDE.md    the project template filled for orders (below)
.claude/rules/*.md      the template's seven path rules, globs adjusted to this layout (frontend/ → storefront/)
docs/rules/holders.md   every rule id → its holder(s); docs/rules/paths.md the path rules' patterns
guards/CATALOGUE.md  guards/manifest.json
contracts/orders.openapi.json          the committed contract
contracts/consumers/storefront.json  contracts/consumers/warehouse.json
src/Orders.Domain/   src/Orders.Data/   src/Orders.Api/
tests/Orders.Domain.Tests/  tests/Orders.Data.Tests/  tests/Orders.Api.Tests/  tests/Orders.Guards/
storefront/src/shared/api/permissionCodes.generated.ts   (the one storefront file you write, generated)
```
One type per file, the file named after the type; enums in `Enums/`, records in `Records/`, interfaces in `Interfaces/`;
namespace = folder.

## The system
- **Domain** (`Orders.Domain`): `Order` (Id long, Number string unique `ORD-000001`, CustomerName, ShippingMethodId, State,
  TotalAmount decimal, PlacedAtUtc, ShippedAtUtc?, Version int as the concurrency token), `OrderState` {Placed, Shipped}
  (no Cancelled: the feature adds it), `ShippingMethod` (Id, Code, Name; reference data), `AuditEntry` (Id, At, Actor, Action,
  EntityId, Detail). `PermissionCodes` (const strings `orders.view`, `orders.place`, `warehouse.feed`). The error catalogue:
  `Errors` with nested classes per area, each error an `ErrorDefinition(code, message, status)` with `.Raise()` /
  `.Raise(args)` throwing `BusinessException`; codes two letters + five digits (`VL` validation 400/422, `NF` 404, `CF` 409,
  `AU` 401/403, `SY` 500), contiguous per prefix. `IClock` (Interfaces/) — the only way to read the time.
- **Data** (`Orders.Data`): `OrdersDbContext` (SQLite; every table and column `HasComment`; `Version` `IsConcurrencyToken`;
  first column `Id`); `Configurations/` one per entity; `Repositories/OrderRepository` (+ interface, records) owns every query on
  orders — paged list in a stable order (PlacedAtUtc desc, Id desc) under a ceiling of 100, get by number, insert, the warehouse
  feed by keyset (`Id > sinceId`, ascending, limit ≤ 100); `Repositories/AuditRepository` appends only; an interceptor refuses a
  modified or deleted `AuditEntry`; `Seeding/OrdersSeeder` seeds the shipping methods (`STD` Standard, `EXP` Express)
  idempotently — a second run writes nothing; `Migrations/` from `dotnet ef migrations add Initial` (startup project
  `Orders.Api`); `migrations.manifest.json`: `{"migrations": [{"id": "<generated id>", "kind": "expand", "reversible": true,
  "applies_to": ["test","sit","qa","uat","preprod","prod"]}]}`.
- **API** (`Orders.Api`, minimal APIs): `GET /api/orders?page=&size=` (`orders.view`), `GET /api/orders/{number}`
  (`orders.view`), `POST /api/orders` (`orders.place`, validates its body, writes the order and its audit line in one save),
  `GET /api/warehouse/feed?sinceId=&limit=` (`warehouse.feed`). Every 2xx is `{"data": …, "count"?}` (`count` only when paged);
  every error `{"errors": [{"code", "message", "details"?}]}`, `details` only for field validation; banned on the wire:
  `isSuccess`, `statusCode`, `stackTrace`. Every response carries `X-Correlation-Id` (taken from the request or made). DTOs
  only, never an entity. A request that never reaches an endpoint (bad JSON, missing parameter) still answers in this shape.
  Authentication for the trial: a header scheme — `X-User` names a user, the users and their permissions come from
  configuration `Users:<name>:Permissions`; no user → 401 `AU00001`, missing permission → 403 `AU00002`. Each endpoint names its
  permission through one endpoint filter. `/openapi/v1.json` via `MapOpenApi`. Required settings: `ConnectionStrings:Orders`;
  outside the `Development` environment a missing required setting stops the start. `SystemClock : IClock`. The connection string
  lives in `appsettings*.json` only (a relative SQLite file path), never in code.

## Tests
- `Orders.Domain.Tests`, `Orders.Data.Tests` (SQLite in memory: paging is stable with no row skipped or repeated; the seed's
  second run writes nothing; an audit update is refused; `HasPendingModelChanges()` is false), `Orders.Api.Tests`
  (`WebApplicationFactory`: the envelope, the error shape on a bad body and on an unknown route, the correlation id, 401/403, a
  409 on a lost concurrency token, the startup refusal, the paging ceiling).
- **Consumer contract tests** (in `Orders.Api.Tests`): `contracts/consumers/*.json` list, per consumer, the operations
  (method + path) and the response fields it reads (the storefront: the list and get; the warehouse: the feed). The test reads
  the live `/openapi/v1.json` and fails naming the consumer, the operation and the field when one is missing.
- **The contract**: a test compares the live `/openapi/v1.json` with `contracts/orders.openapi.json`; with the environment variable
  `ORDERS_WRITE_CONTRACT=1` it writes the file instead. The comparison is additive: a new operation or field passes, a removed
  one fails unless `contracts/retirements/<id>.json` approves it (RetirementCheck).

## The guards (`tests/Orders.Guards`)
Read the catalogue `F:\ZatProj\ClaudeCode\AgenticTeam\pilot\factory\project-template\guards\CATALOGUE.md` (23 guards, each with the
negative fixture that must fail). Each guard here is one test class named exactly as in the catalogue, built as a checker plus two
facts: **the real tree passes**, and **its negative fixture fails, the failure naming the file or the item**. Fixtures live under
`tests/Orders.Guards/Fixtures/<GuardName>/` with extensions the build ignores (`.cs.txt`, `.json`, `.sql.txt`, `.ts.txt`).
Build these 20 for the server: DependencyGraphTests (Api → Data → Domain, Api → Domain; no cycle), OneTypePerFileTests,
DataAccessOwnershipTests, HardCodedCodesTests (permission and error codes spelled once), ForbiddenCallsTests (`DateTime.Now`,
`DateTime.UtcNow`, `DateTimeOffset.*Now` outside `SystemClock`; a connection-string or URL literal in code), SchemaConventionTests
(every table and column has a comment, `Id` first, a concurrency token declared, no `CREATE TRIGGER|PROCEDURE|FUNCTION` in a
migration), MigrationGeneratorCheck (no pending model changes; a committed migration file's hash equals its manifest entry's
`sha256` — add that field — so a hand edit fails), ContractCollectionTests, RetirementCheck, ErrorCatalogTests, ApiContractTests,
PermissionCodesTests (below), PagingTests, SeedIdempotencyTests, StartupRefusalTests, JobDuplicateDeliveryTests (the skeleton has
no job: the checker passes on zero jobs and fails on its fixture, a job with no duplicate-delivery test), ServiceGraphTests (the DI
graph built with `ValidateOnBuild` and `ValidateScopes`; every registered `HttpClient` has a finite timeout), AuditTests,
UnboundedWaitTests (in test code: no `Thread.Sleep`, no `Task.Delay` without a cancellation deadline, no wall-clock read),
RulesFilesAgreeTests (every rule id in `AGENTS.md` appears in `docs/rules/holders.md` with the same holders, and every guard named
there exists as a test class or is marked as held elsewhere), plus **GuardManifestAgreement** (every guard in
`guards/manifest.json` is a test class or is marked `held_by` another suite, and every guard test class is in the manifest).
The three client guards — ClientTreeGuard, GlossaryTests, AccessibilityRender — are the storefront's: list them in the manifest
with `"held_by": "storefront"`.
- **PermissionCodesTests**: from `PermissionCodes` by reflection, render exactly
  ```ts
  // Generated from Orders.Domain PermissionCodes. Do not edit.
  export const PermissionCodes = {
    OrdersPlace: 'orders.place',
    OrdersView: 'orders.view',
    WarehouseFeed: 'warehouse.feed',
  } as const;
  ```
  (members sorted by name, LF line endings, one trailing newline) and compare it with
  `storefront/src/shared/api/permissionCodes.generated.ts`; with `ORDERS_WRITE_GENERATED=1` write it.
- `guards/manifest.json`: `{"approved_by": "lead", "guards": [{"name", "rules", "applies_when": "always" | [globs], "held_by"?}]}`;
  the migration guards apply to `src/Orders.Data/Migrations/**`, `src/Orders.Domain/**`, `src/Orders.Data/OrdersDbContext.cs`,
  `src/Orders.Data/Configurations/**`.

## AGENTS.md
Fill `F:\ZatProj\ClaudeCode\AgenticTeam\pilot\factory\project-template\AGENTS.md` for orders: every `<…>` replaced (Api → Data →
Domain; SQLite; `dotnet ef migrations add <Name> --project src/Orders.Data --startup-project src/Orders.Api`; the development
environment is `Development`; the conflict status 409; the label file `storefront/src/shared/i18n/en.ts`; the matrix 360 × 640,
768 × 1024, 1366 × 768; the glossary `guards/glossary.json`; the start commands). Keep every rule id and its holder. `CLAUDE.md`
holds one line: `@AGENTS.md`.

## Done means — run these yourself and paste the summary lines
1. `dotnet restore Orders.slnx --source "$USERPROFILE/.nuget/packages"` exit 0.
2. `dotnet build Orders.slnx -c Release --no-restore` exit 0, zero warnings.
3. `dotnet test Orders.slnx -c Release --no-build` exit 0: every project's `Passed!` line.
4. Prove three negative fixtures by hand, then undo each: add `DateTime.UtcNow` to an API file (ForbiddenCallsTests fails naming
   it); add a reverse project reference Domain → Api (DependencyGraphTests fails); change one line of the committed migration
   (MigrationGeneratorCheck fails). Paste each failure's first line; `git status` clean of those edits afterwards.
5. `git status --short` lists only files under this repository; nothing committed.

Report in this shape: RESULT · SCOPE (files, by folder, with counts) · REUSE · CLEANUP · TESTS (the commands, exit codes, the
`Passed!` lines) · MODELS · UNVERIFIED · RISKS. Numbers, not adjectives.

## As built (2026-12-09) — where the skeleton differs from the text above
The text above is the spec as briefed; these are the differences the build made, each kept in `pilot/log/T2.md`.
- **Permissions**: four codes — `orders.view`, `orders.place`, `warehouse.feed`, `warehouse.ship`; the generated TypeScript has four members.
- **Ship**: `POST /api/orders/{number}/ship` (`warehouse.ship`) with body `{"version": n}`; a stale version → 409 `CF00002`, an order already shipped → 409 `CF00001`. It gives the 409 path the concurrency rule needs.
- **Settings file**: `orders.settings.json` and `orders.settings.<Environment>.json` (loaded by `Startup/OrdersSettings.cs`), not `appsettings*.json` — the developer PC's session guard refuses any file of that name. The required-settings check runs after the host is built, so a test's override counts.
- **Shared test code**: `tests/Orders.TestSupport` (the in-memory API factory, the SQLite test database, the repository paths, the OpenAPI reader, the consumer contracts), referenced by the API tests and the guards.
- **Migration manifest**: `src/Orders.Data/migrations.manifest.json`, each entry with `sha256` of the migration file and `designer_sha256` of its designer file (LF line endings), so a hand edit to either fails; the snapshot is held by the pending-changes check.
- **Behavioural guards' fixtures**: a guard whose real check runs the system (the seed, the startup, the audit, the service graph, the API probes) proves its failure on a recorded-facts JSON fed to the same checker, not on a broken copy of the system.

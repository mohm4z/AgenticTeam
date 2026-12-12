# The guard catalogue

Each guard is a test in the project's guard suite. Its rule ids, what it holds, and the negative fixture that must fail.

| Guard | Rules | Holds | Negative fixture |
|---|---|---|---|
| DependencyGraphTests | DES-1, DES-8 | Allowed references, no cycles; a technology client's types used only inside its owner module | A project reference against the direction, and a module that uses a technology client's types through a transitive reference: the guard names both |
| OneTypePerFileTests | DES-2 | One type per file, namespace = folder | Two public types in one file: the guard names the file |
| DataAccessOwnershipTests | DES-3 | No query on a table outside its repository | A query on a table from a service: the guard names the call |
| ClientTreeGuard | DES-4, SCR-1 | One API function per endpoint, one hook and one key per resource, no API call in a page, labels and colours from their one source | A page that calls fetch, and a second function for one endpoint: the guard names both |
| HardCodedCodesTests | DES-5 | A literal equal to a catalogue code is a defect | A catalogue code's literal duplicated outside its declaration: the guard names it |
| ForbiddenCallsTests | DES-7, DAT-4 | The clock, date formatting and other forbidden direct calls; no host, URL or connection-string literal in code | The system clock read in logic, and a connection string written in code: the guard names both |
| SchemaConventionTests | DES-9, DAT-1, RUN-2 | Descriptions, key layout, naming, no executable object in a script, declared concurrency tokens | A column with no description and a trigger in a script: the guard names both |
| MigrationGeneratorCheck | DAT-2 | The migration regenerated from the base with the head's model equals the committed one, and a change to the owning model, its mapping or its configuration with no migration is pending (the protected pipeline) | A hand-edited line in a committed migration, and a model-only change with no migration file: the check fails for both |
| ContractCollectionTests | CON-1 | The contract diff is additive unless a valid RetirementCheck receipt covers that exact removal; an example per case and a test script for each integration | A removed response field with no retirement approval: the guard fails |
| RetirementCheck | CON-1 | A removed operation or field carries the consumer matrix with every consumer migrated and the retirement approval (the protected pipeline) | A retirement whose matrix still lists a consumer on the field: the check fails |
| ErrorCatalogTests | CON-2 | Code format, contiguous codes, every business error constructed only from the catalogue, only code and message on the wire | An error constructed outside the catalogue, and a response that carries a stack-trace field: the guard names both |
| ApiContractTests | CON-3, CON-4, RUN-2 | The envelope, banned wire fields, the correlation id, documented exits, DTOs only, a permission on every endpoint, an invalid request rejected before the handler has any effect, the conflict status | An endpoint that returns an entity, and one that accepts an invalid request or commits a side effect for it: the guard names both |
| PermissionCodesTests | CON-4 | Client constants generated from the server's catalogue | A permission typed by hand on the client: the guard names it |
| PagingTests | CON-5 | A stable order, a ceiling, every page reachable with no row skipped or repeated, no unbounded IN list | A list query with no order, and one whose second page repeats a row: the guard names both |
| SeedIdempotencyTests | DAT-3 | The first start's rows equal the canonical seed; a second start writes nothing | A seed that inserts on every run, and one that loads a wrong reference row: the guard fails on both |
| StartupRefusalTests | DAT-4 | Outside development, a missing required setting, mocks, or an empty allowed-origins list refuses to start | An application that starts outside development with a required setting absent: the guard fails |
| JobDuplicateDeliveryTests | RUN-2 | Every registered job has a duplicate-delivery test that asserts its committed effects happen once | A job with no duplicate-delivery test, and a job whose duplicate delivery commits its effect twice: the guard fails on both |
| ServiceGraphTests | RUN-3 | Every DI switch built and validated; every outside client with a timeout and the correlation handler | An outside client with no timeout: the guard names it |
| AuditTests | RUN-5 | Written in the same commit, append-only | An update on an audit row, and a rolled-back business write whose audit line survives: the guard fails on both |
| UnboundedWaitTests | Organisation: tests | Every wait in a test has a deadline; no fixed sleep and no wall-clock read in a test | A wait with no deadline, a fixed sleep and a wall-clock read in a test: the guard names each |
| AccessibilityRender | SCR-1 | No horizontal overflow across the project's matrix, axe clean | A table that overflows at the matrix's narrowest viewport: the render fails at that viewport |
| GlossaryTests | SCR-2 | A word the business does not use fails | A banned word in a label: the guard names it |
| RulesFilesAgreeTests | every id | Every declared rule-to-holder pair appears in this file, its detail file and the holder table, and every guard-held pair in this catalogue | One of two guards mapped to the same id removed from the catalogue: the test names the pair |

## The manifest check

The protected runner's manifest check is a separately required status, outside the guard inventory it compares: it checks the guards the runner executed, and their outcomes, against the approved manifest, which carries each guard's applicability predicate (the migration guards apply when a migration, the owning model, its mapping or its configuration changes, with or without a migration file in the diff); the runner derives not applicable from the diff itself, never from the PR, so a skipped, removed or wrongly omitted guard fails, the agreement test included. A removal from the manifest needs the lead's review. Fixtures: an ordinary React PR passes with the migration guards not applicable; a migration PR whose generator check is omitted is blocked; a model-only change with no migration file is blocked by the generator check; omitting either the comparator or a required test blocks the PR.

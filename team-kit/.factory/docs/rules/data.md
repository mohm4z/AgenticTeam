# Data — the full rules

## Database schema
1. Every table and column carries a description on the entity, in the comment language of Project values: Naming conventions. It says what the value is, its format or unit, an enum's code list, and "UTC" for timestamps.
2. A schema change is one entity edit plus one run of the migration tool (Project values: Migration policy). Generated files are never edited by hand.
   - The tool regenerates, for each engine, the create migration, its create script and the data dictionary.
   - Commit all of it together. Nothing chains onto the create migration: a change is the entity edit and a new run.
3. Engine-specific SQL, types and error numbers live only in the data project and in the named adapters. Run a changed query on each engine in use.
4. Never edit a generated create file by hand. Never create a column, index or table outside the entities. A data move is the seed's or a one-off data script, never a schema migration.
5. Every table has its own key column as its first column; a natural key is a unique constraint. Table prefix, key column name and name case follow Project values: Naming conventions.

## Reference data is seeded
- Every lookup, reference and initial row is written by the seeder in the change that needs it, never by hand, script or migration. Re-running is safe: create missing, fill empty, leave admin edits alone.
- The seed has two halves: creating runs only when seeding is enabled; correcting a row the seed wrote, or one naming a retired code, runs at every start.
- A row the code stops reading is retired by the seed in the same change. No start-up code repairs a database an older version wrote; a second start writes nothing, and a guard check verifies it.
- A correction touches only a row the seed itself wrote, never one a person edited. Limit each correction by its own predicate, or record it once in the audit table, and keep the "updated by" and "updated at" of the last person who saved.
- Large lists are data files, each with a catalogue class. The check is an empty database.

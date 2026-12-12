---
name: slice-work
description: "tasks of 1–3 days with acceptance, paths and dependencies. Used at step 8 (The lead splits the Feature into tasks)."
---

# slice-work

tasks of 1–3 days with acceptance, paths and dependencies

## Who

Team Lead

## Used at

- Step 8 · The lead splits the Feature into tasks (Team Lead + work-item-splitter)

## How

- Write specs/<feature>/split/split.json: feature, iteration, and per task key, title, acceptance, paths, dependency_kind (none, code, contract, data, order), depends_on, tags.
- The lead runs factory publish --dry-run, then factory publish.

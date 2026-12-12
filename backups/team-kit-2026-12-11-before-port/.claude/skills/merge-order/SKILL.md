---
name: merge-order
description: "the merge queue's decisions, each with its SHA pair. Used at step 16 (The lead merges; the pipeline deploys the sprint build to Test); step 19 (Their PRs take their turns; each owner proves on Test)."
---

# merge-order

the merge queue's decisions, each with its SHA pair

## Who

Team Lead

## Used at

- Step 16 · The lead merges; the pipeline deploys the sprint build to Test (Team Lead + lead-assistant → Pipelines → Test (Developer 5 as platform delegate))
- Step 19 · Their PRs take their turns; each owner proves on Test (Team Lead → Pipelines → Test; Developers 1 and 2 verify)

## How

- Work only inside the session's binding (the item, its paths, its profile); the guard refuses the rest.
- Mark every open point [NEEDS CLARIFICATION: ...]; a guess never stands in for a person's answer.
- A hand-off to people uses the evidence shape: RESULT, SCOPE, REUSE, CLEANUP, TESTS, MODELS, UNVERIFIED, RISKS.

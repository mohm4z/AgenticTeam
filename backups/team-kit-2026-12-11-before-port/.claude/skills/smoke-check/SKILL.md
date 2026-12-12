---
name: smoke-check
description: "the ten calls that prove the deployment. Used at step 16 (The lead merges; the pipeline deploys the sprint build to Test); step 31 (Production release); step 32 (Post-release health and the rollback decision; the Feature accepted); step 33 (If production breaks: the hotfix path from the tag)."
---

# smoke-check

the ten calls that prove the deployment

## Who

Team Lead · the platform delegate · lead-assistant

## Used at

- Step 16 · The lead merges; the pipeline deploys the sprint build to Test (Team Lead + lead-assistant → Pipelines → Test (Developer 5 as platform delegate))
- Step 31 · Production release (Team Lead → Pipelines → Production)
- Step 32 · Post-release health and the rollback decision; the Feature accepted (Developer 2 (on call) + Team Lead → Business Owner)
- Step 33 · If production breaks: the hotfix path from the tag (Team Lead → Developer 1 → release/1.8 → v1.8.1, the stages scaled; Business user 1 runs the fix's UAT script, the Business Owner signs)

## How

- Work only inside the session's binding (the item, its paths, its profile); the guard refuses the rest.
- Mark every open point [NEEDS CLARIFICATION: ...]; a guess never stands in for a person's answer.
- A hand-off to people uses the evidence shape: RESULT, SCOPE, REUSE, CLEANUP, TESTS, MODELS, UNVERIFIED, RISKS.

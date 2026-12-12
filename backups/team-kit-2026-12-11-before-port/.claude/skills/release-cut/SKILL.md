---
name: release-cut
description: "release/X.Y from the vetted SHA, the RC tag, the forward-port rule. Used at step 23 (Freeze: release/1.8 and the first candidate; Sprint 08 starts); step 26 (The prerelease fix on release/1.8 makes v1.8-rc.2); step 33 (If production breaks: the hotfix path from the tag)."
---

# release-cut

release/X.Y from the vetted SHA, the RC tag, the forward-port rule

## Who

Team Lead

## Used at

- Step 23 · Freeze: release/1.8 and the first candidate; Sprint 08 starts (Team Lead → Repos → Pipelines → SIT/QA environment)
- Step 26 · The prerelease fix on release/1.8 makes v1.8-rc.2 (Team Lead → Developer 2 → PR into release/1.8 → rc.2; forward-port to main)
- Step 33 · If production breaks: the hotfix path from the tag (Team Lead → Developer 1 → release/1.8 → v1.8.1, the stages scaled; Business user 1 runs the fix's UAT script, the Business Owner signs)

## How

- Work only inside the session's binding (the item, its paths, its profile); the guard refuses the rest.
- Mark every open point [NEEDS CLARIFICATION: ...]; a guess never stands in for a person's answer.
- A hand-off to people uses the evidence shape: RESULT, SCOPE, REUSE, CLEANUP, TESTS, MODELS, UNVERIFIED, RISKS.

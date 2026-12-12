---
name: spec-feature
description: "the lane spec: what changes, where, the tests, what is untouched. Used at step 11 (Spec and argue in the developer's session); step 21 (Bugfix: the short loop back, then the walkthrough passes); step 26 (The prerelease fix on release/1.8 makes v1.8-rc.2)."
---

# spec-feature

the lane spec: what changes, where, the tests, what is untouched

## Who

developers

## Used at

- Step 11 · Spec and argue in the developer's session (Developer 3 + spec-writer + critic)
- Step 21 · Bugfix: the short loop back, then the walkthrough passes (Developer 3 → critic (the hunt) → pr-reviewer (refutes) → PR → Team Lead + the blind pr-reviewer → Test → the walkthrough again)
- Step 26 · The prerelease fix on release/1.8 makes v1.8-rc.2 (Team Lead → Developer 2 → PR into release/1.8 → rc.2; forward-port to main)

## How

- Work only inside the session's binding (the item, its paths, its profile); the guard refuses the rest.
- Mark every open point [NEEDS CLARIFICATION: ...]; a guess never stands in for a person's answer.
- A hand-off to people uses the evidence shape: RESULT, SCOPE, REUSE, CLEANUP, TESTS, MODELS, UNVERIFIED, RISKS.

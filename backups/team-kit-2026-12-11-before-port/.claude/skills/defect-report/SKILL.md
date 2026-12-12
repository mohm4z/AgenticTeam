---
name: defect-report
description: "steps, expected, actual, evidence, severity, the RC. Used at step 20 (The integrated walkthrough on Test finds a Bug); step 25 (QA tests the candidate and blocks it); step 26 (The prerelease fix on release/1.8 makes v1.8-rc.2)."
---

# defect-report

steps, expected, actual, evidence, severity, the RC

## Who

QA engineer (in their own session); the qa-verifier calls e2e-run and regression-select

## Used at

- Step 20 · The integrated walkthrough on Test finds a Bug (Developers 1, 2, 3 + BA on Test)
- Step 25 · QA tests the candidate and blocks it (QA Engineer + qa-verifier)
- Step 26 · The prerelease fix on release/1.8 makes v1.8-rc.2 (Team Lead → Developer 2 → PR into release/1.8 → rc.2; forward-port to main)

## How

- Work only inside the session's binding (the item, its paths, its profile); the guard refuses the rest.
- Mark every open point [NEEDS CLARIFICATION: ...]; a guess never stands in for a person's answer.
- A hand-off to people uses the evidence shape: RESULT, SCOPE, REUSE, CLEANUP, TESTS, MODELS, UNVERIFIED, RISKS.

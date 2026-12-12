---
name: test-data-versioning
description: "synthetic or masked data, versioned with the candidate, reset per run. Used at step 25 (QA tests the candidate and blocks it)."
---

# test-data-versioning

synthetic or masked data, versioned with the candidate, reset per run

## Who

QA engineer (in their own session); the qa-verifier calls e2e-run and regression-select

## Used at

- Step 25 · QA tests the candidate and blocks it (QA Engineer + qa-verifier)

## How

- Work only inside the session's binding (the item, its paths, its profile); the guard refuses the rest.
- Mark every open point [NEEDS CLARIFICATION: ...]; a guess never stands in for a person's answer.
- A hand-off to people uses the evidence shape: RESULT, SCOPE, REUSE, CLEANUP, TESTS, MODELS, UNVERIFIED, RISKS.

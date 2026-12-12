---
name: consumer-contract-test
description: "the executable contract tests of the consumer matrix. Used at step 18 (Developers 1 and 2 build the API and the UI in parallel; Developers 4 and 5 the Returns Feature); step 24 (SIT: engineering tests the pinned candidate)."
---

# consumer-contract-test

the executable contract tests of the consumer matrix

## Who

the coder (integration-engineer hat)

## Used at

- Step 18 · Developers 1 and 2 build the API and the UI in parallel; Developers 4 and 5 the Returns Feature (Developer 1 (API) · Developer 2 (UI) · Developers 4 and 5)
- Step 24 · SIT: engineering tests the pinned candidate (Team Lead + Developers 4 and 5 + qa-verifier)

## How

- Work only inside the session's binding (the item, its paths, its profile); the guard refuses the rest.
- Mark every open point [NEEDS CLARIFICATION: ...]; a guess never stands in for a person's answer.
- A hand-off to people uses the evidence shape: RESULT, SCOPE, REUSE, CLEANUP, TESTS, MODELS, UNVERIFIED, RISKS.

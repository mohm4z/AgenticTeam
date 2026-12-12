---
name: e2e-run
description: "the Playwright suite with traces. Used at step 25 (QA tests the candidate and blocks it); step 27 (QA clears rc.2; UAT: the users record, the business owner signs)."
---

# e2e-run

the Playwright suite with traces

## Who

QA engineer (in their own session); the qa-verifier calls e2e-run and regression-select

## Used at

- Step 25 · QA tests the candidate and blocks it (QA Engineer + qa-verifier)
- Step 27 · QA clears rc.2; UAT: the users record, the business owner signs (QA Engineer + qa-verifier (e2e-run, regression-select) → Business users + Business Owner + business-analyst (uat-script))

## How

- Run the Playwright suite against the environment named in the brief; output under .verify/<run-id>/ only.

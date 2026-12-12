---
name: uat-feedback-to-items
description: "a user's recorded feedback as a Bug or change request draft. Used at step 27 (QA clears rc.2; UAT: the users record, the business owner signs)."
---

# uat-feedback-to-items

a user's recorded feedback as a Bug or change request draft

## Who

BA (the business-analyst agent) · UAT users

## Used at

- Step 27 · QA clears rc.2; UAT: the users record, the business owner signs (QA Engineer + qa-verifier (e2e-run, regression-select) → Business users + Business Owner + business-analyst (uat-script))

## How

- Work only inside the session's binding (the item, its paths, its profile); the guard refuses the rest.
- Mark every open point [NEEDS CLARIFICATION: ...]; a guess never stands in for a person's answer.
- A hand-off to people uses the evidence shape: RESULT, SCOPE, REUSE, CLEANUP, TESTS, MODELS, UNVERIFIED, RISKS.

---
name: code-hunt
description: "after the coder, on every task the launcher does not classify small, the critic hunts defects in the task's real files, never with the coder's model family. Used at step 13 (Sync, verify and self-review); step 21 (Bugfix: the short loop back, then the walkthrough passes)."
---

# code-hunt

after the coder, on every task the launcher does not classify small, the critic hunts defects in the task's real files, never with the coder's model family; small means every path in the diff matches the decision table's small patterns (labels, wording and documents outside contracts/, release and rules), published with fixtures, and any risk-path pattern overrides it

## Who

pr-reviewer · qa-verifier · security-reviewer · critic

## Used at

- Step 13 · Sync, verify and self-review (Developer 3 + critic (the hunt) + pr-reviewer + qa-verifier)
- Step 21 · Bugfix: the short loop back, then the walkthrough passes (Developer 3 → critic (the hunt) → pr-reviewer (refutes) → PR → Team Lead + the blind pr-reviewer → Test → the walkthrough again)

## How

- Work only inside the session's binding (the item, its paths, its profile); the guard refuses the rest.
- Mark every open point [NEEDS CLARIFICATION: ...]; a guess never stands in for a person's answer.
- A hand-off to people uses the evidence shape: RESULT, SCOPE, REUSE, CLEANUP, TESTS, MODELS, UNVERIFIED, RISKS.

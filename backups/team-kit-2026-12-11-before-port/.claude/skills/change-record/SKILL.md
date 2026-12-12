---
name: change-record
description: "the change authorization: source SHA, digest, bundle, flags, config, attestations, dated window, rollback. Used at step 30 (Change authorization: the change record for this digest); step 33 (If production breaks: the hotfix path from the tag)."
---

# change-record

the change authorization: source SHA, digest, bundle, flags, config, attestations, dated window, rollback

## Who

Scrum Master · Lead · the scheduled digest (a factory CLI job, no model)

## Used at

- Step 30 · Change authorization: the change record for this digest (Scrum Master / PM (change authority) + Team Lead + GRC officer + Business Owner; lead-assistant drafts the go/no-go brief through the lead)
- Step 33 · If production breaks: the hotfix path from the tag (Team Lead → Developer 1 → release/1.8 → v1.8.1, the stages scaled; Business user 1 runs the fix's UAT script, the Business Owner signs)

## How

- Work only inside the session's binding (the item, its paths, its profile); the guard refuses the rest.
- Mark every open point [NEEDS CLARIFICATION: ...]; a guess never stands in for a person's answer.
- A hand-off to people uses the evidence shape: RESULT, SCOPE, REUSE, CLEANUP, TESTS, MODELS, UNVERIFIED, RISKS.

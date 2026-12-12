---
name: verify-report
description: "the qa-verifier checks each claim of the coder's evidence report against the disk, answering blocking, minor or note in a fixed JSON schema bound to the final report's digest, the tree, the base and the run ids. Used at step 13 (Sync, verify and self-review)."
---

# verify-report

the qa-verifier checks each claim of the coder's evidence report against the disk, answering blocking, minor or note in a fixed JSON schema bound to the final report's digest, the tree, the base and the run ids; on a defect it checks the case's failing run on the pre-fix revision and its passing run on the final tree, or the recorded exception

## Who

pr-reviewer · qa-verifier · security-reviewer · critic

## Used at

- Step 13 · Sync, verify and self-review (Developer 3 + critic (the hunt) + pr-reviewer + qa-verifier)

## How

- Read .verify/evidence.json: the tree must equal the tree being reviewed, every selected command exit 0 with a summary line; a defect's fail-first evidence names the test that failed before the fix.

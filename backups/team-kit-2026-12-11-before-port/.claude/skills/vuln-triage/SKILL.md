---
name: vuln-triage
description: "CVSS, exploitability here, owner, deadline. Used at step 29 (GRC: the digest, the scans, a High finding, rc.3 and the re-attestations)."
---

# vuln-triage

CVSS, exploitability here, owner, deadline

## Who

GRC officer · security-reviewer

## Used at

- Step 29 · GRC: the digest, the scans, a High finding, rc.3 and the re-attestations (GRC officer + security-reviewer → Developer 3 → rc.3; Business Owner re-attests UAT on the diff)

## How

- Work only inside the session's binding (the item, its paths, its profile); the guard refuses the rest.
- Mark every open point [NEEDS CLARIFICATION: ...]; a guess never stands in for a person's answer.
- A hand-off to people uses the evidence shape: RESULT, SCOPE, REUSE, CLEANUP, TESTS, MODELS, UNVERIFIED, RISKS.

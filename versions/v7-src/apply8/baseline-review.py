REPS = {
  "data.js": [
    # A4/Q1: the design branch opens at step 5, bound to AB#1205
    (r'''tok:{D:{at:"sa",from:"sa"},R:{at:"sa"}},cards:{D:"Active"},spr:7,day:0,''',
     r'''tok:{D:{at:"sa",from:"sa"},R:{at:"sa"}},cards:{D:"Active"},spr:7,day:0,''' "\n" r'''  git:[{op:"branch",id:"doc",name:"docs/1205-cancel-design",from:"main"}],'''),
    # A4/Q1: step 5's binding and its scoped hook
    (r'''design threat modeling stays here, not at GRC."],skills:["architecture-decision","service-boundary-check","contract-first","consumer-matrix","perf-workload","nfr-checklist","threat-model-lite"],hooks:["PreToolUse: writes only under docs/adr and contracts"]''',
     r'''design threat modeling stays here, not at GRC.","The SA's docs session is bound to AB#1205 and works on docs/1205-cancel-design, made from main when the card goes Active; the contracts/ write holds on that branch only, and step 6's argue reads its head."],skills:["architecture-decision","service-boundary-check","contract-first","consumer-matrix","perf-workload","nfr-checklist","threat-model-lite"],hooks:["PreToolUse: writes only under docs/adr and contracts/, on docs/1205-cancel-design only (the SA agent's Edit list)"]'''),
    # A4: the branch event leaves step 7
    (r'''git:[{op:"branch",id:"doc",name:"docs/1205-cancel-design",from:"main"},{op:"pr",id:"doc",pr:37}''',
     r'''git:[{op:"pr",id:"doc",pr:37}'''),
    # N12/A4: PR 37's SHA pair
    (r'''"3f9a1c2 → main @ 5d0b7f1"''',
     r'''"3f9a1c2 onto main @ e8c1f47 → 5d0b7f1"'''),
    # A4/M1/G1/N11: the unreleased contract stays in contracts/, contained by the matrix mark and the release cut
    (r'''the contract change is unreleased: only the mock server and the in-repo generated client use it, and it is neither published nor handed to an outside consumer until the release that ships its provider."''',
     r'''the contract change is unreleased: main's generated client and the mock server carry it, but nothing calls it until 1211, which merges only after its provider 1210; no outside consumer is given it, and a release cut refuses a tag whose contracts/ holds an operation the consumer matrix marks unreleased without its provider."'''),
    # A4/M1/G1/Q1/F4: the verdict is the SA's attestation keyed to head and target; the path-owner vote on PR 37
    (r'''Before the lead approves, the SA posts round 2's verdict in PR 37's thread: the head 3f9a1c2 Codex read, the model gpt-6.2-sol and the verdict, as PR 41's thread does. The lead checks that the thread's SHA equals PR 37's head; any later push resets the approval and reopens the argue. The deputy would approve if the lead had written it."''',
     r'''Before the lead approves, the SA posts round 2's verdict in PR 37's thread: the head 3f9a1c2 Codex read, the target main @ e8c1f47, the model gpt-6.2-sol and the verdict, as PR 41's thread does. It is the SA's attestation of Codex's run, not a pipeline status: the lead checks both SHAs against PR 37 before approving; any later push resets the approval and reopens the argue, and a target move that changes the squash diff reopens it too. The deputy would approve if the lead had written it. The contracts/ owners are the SA and the lead, so on PR 37, which the SA wrote, the lead's approval fills that vote."'''),
    # A4: the agent's Edit list names the branch, which exists before the PR
    (r'''tools:"Read; Edit under docs/adr, and under contracts/ only on the design-baseline docs PR (drafts); Microsoft Learn MCP"''',
     r'''tools:"Read; Edit under docs/adr, and under contracts/ only on the design-baseline docs branch (drafts); Microsoft Learn MCP"'''),
    # A4 (NOTES): PEOPLE.sa.hooks carries the same scope as the agent
    (r'''hooks:["PreToolUse: writes allowed only under docs/adr and contracts"]''',
     r'''hooks:["PreToolUse: writes allowed only under docs/adr, and under contracts/ only on the design-baseline docs branch"]'''),
    # A5/F4: what the gate trusts, a new bullet before the protected check
    (r'''"Branch policy on sprint/07: a non-author required reviewer (the lead), a green validation that expires when the target moves, a linked item, squash only."''',
     r'''"Branch policy on sprint/07: a non-author required reviewer (the lead), a green validation that expires when the target moves, a linked item, squash only.","What the gate trusts: PR validation's own run is its test evidence; the evidence report's tree hash, checked below, is a consistency check, not proof; the PC's acceptance proof is the developer's attestation, re-proved on Test (step 17); a Codex verdict in the PR thread is its poster's attestation, which the human reviewer checks against the PR's head and target."'''),
    # N12: PR 44's verdict
    (r'''"#44 (Codex slot, auth tag) · Test #118 proved by Dev 1''',
     r'''"#44 Codex slot (auth tag): no open finding at 3d1c7e9 onto c2d81f5 · Test #118 proved by Dev 1'''),
    # A5/N12 (and R12's one true gap): the ports of a concurrency-tagged fix carry PR 55's verdict by recorded equivalence
    (r'''never the rest of main."],skills:["defect-report","spec-feature","verify","release-cut"]''',
     r'''never the rest of main.","PR 56 and fix-only PR 57 carry the concurrency tag, confirmed by the lead from the changed paths; each lands on 1f6c2d8, the tree PR 55 was reviewed on, with a squash diff equal to PR 55's, so the lead records PR 55's Codex verdict on each port's thread as carried; a port whose diff differs takes its own slot."],skills:["defect-report","spec-feature","verify","release-cut"]'''),
    # G1: step 31 marks the contract released, as step 7 promised
    (r'''"],skills:["migration-gate","smoke-check","release-notes-draft"],gate:"The production connection's check passed''',
     r'''","After the smoke, the lead marks the cancel operation and the OrderCancelled event released in the consumer matrix, as step 7 recorded: their provider 1210 is live in v1.8.0."],skills:["migration-gate","smoke-check","release-notes-draft"],gate:"The production connection's check passed'''),
  ],
  "app.js": [],
  "shell.html": [],
  "plan": [
    # A4: §3 Draft class, the SA's contracts/ scope names the branch
    (r'''for the solution-architect also <code>contracts/</code>, only on the design-baseline docs PR)''',
     r'''for the solution-architect also <code>contracts/</code>, only on the design-baseline docs branch)'''),
    # A4 (NOTES): who fills the contracts/ path-owner vote when the SA is the author
    (r'''Owners of protected paths (<code>contracts/</code>, auth, migrations, pipeline files) are added as required reviewers.</li>''',
     r'''Owners of protected paths (<code>contracts/</code>, auth, migrations, pipeline files) are added as required reviewers; an author's own vote does not count, so the <code>contracts/</code> owners are the SA and the lead, and on the design PR the SA wrote, the lead's approval fills that vote.</li>'''),
    # A5/F4: what the gate trusts
    (r'''no package-publish rights. Only test evidence is published.</li>''',
     r'''no package-publish rights. Only test evidence is published.</li>''' "\n" r'''        <li>What the gate trusts: PR validation's own run is its test evidence; the evidence report's tree hash is a consistency check, not proof; the PC's acceptance proof is the developer's attestation, re-proved on Test (step 17); a Codex verdict in the PR thread is its poster's attestation, which the human reviewer checks against the PR's head and target.</li>'''),
    # N11: an unreleased change is marked in the consumer matrix
    (r'''<li>OpenAPI and event schemas are versioned in <code>contracts/</code> in Repos. An Azure Artifacts feed''',
     r'''<li>OpenAPI and event schemas are versioned in <code>contracts/</code> in Repos; an unreleased change is marked unreleased in the consumer matrix until the production release that ships its provider. An Azure Artifacts feed'''),
    # A5/N12: a port carries a risk verdict only by recorded equivalence
    (r'''on a release fix and on its forward-port alike.</li>''',
     r'''on a release fix and on its forward-port alike. A port that lands on the tree the fix was reviewed on, with a squash diff equal to the reviewed one, carries that verdict, recorded on the port's thread; any other port takes its own slot.</li>'''),
    # M1/F4: the thread verdict is an attestation keyed to head and target
    (r'''is posted in the PR thread with the head SHA it read, the model and the verdict, so the file never has to name its own commit; a push after it resets the approval and reopens the review.</p>''',
     r'''is posted in the PR thread with the head SHA it read, the target SHA, the model and the verdict, so the file never has to name its own commit. It is its poster's attestation, not a pipeline status: the human reviewer checks both SHAs against the PR before approving; a push after it resets the approval and reopens the review.</p>'''),
    # M1/G1/N11: the publication boundary, enforced at the release cut by the consumer matrix
    (r'''before then only the mock server and the in-repo generated client use it, no outside consumer is given it, and a future Artifacts feed publishes contracts only from a released tag.</li>''',
     r'''until then main's generated client and the mock server carry it, nothing calls it before its provider merges, no outside consumer is given it, and a release cut refuses a tag whose <code>contracts/</code> holds an operation the consumer matrix marks unreleased without its provider; a future Artifacts feed publishes from a released tag only the operations the consumer matrix marks released.</li>'''),
  ],
}
NOTES = [
  "A4: refuter's BETTER applied: the docs/1205-cancel-design branch event moves from step 7 to step 5 with an AB#1205 binding bullet; step 5's hook, PEOPLE.sa.hooks and AGENTS.solution-architect.tools (plan 282 regenerates) and plan line 270 scope contracts/ to the design-baseline docs branch; no contracts/candidate/ folder (it would break plan 430's contract-tag rule and step 19's unchanged PR 46).",
  "A4/M1/G1/Q1: the verdict stays in PR 37's thread, stated plainly as the SA's attestation keyed to head 3f9a1c2 and target main @ e8c1f47, checked by the lead, expired by a push or a diff-changing target move (step 7 how[1]; plan §7 line 407); no 'factory argue' status under the lead's identity.",
  "M1/G1/N11: the candidate stays in contracts/: step 7 what, plan §6 line 365 and plan §10 line 471 say main's generated client carries it, nothing calls it before 1210 merges, and a release cut refuses a tag holding an operation the consumer matrix marks unreleased without its provider; the future feed publishes only operations marked released.",
  "G1: step 31 how gains the lead marking the cancel operation and OrderCancelled released in the consumer matrix, as step 7 how[2] promised.",
  "A5/F4: one merged sentence 'What the gate trusts' (validation's own run is the test evidence, the tree hash a consistency check, the PC proof an attestation re-proved on Test at step 17, a thread verdict an attestation checked by the reviewer) as a new step 14 how bullet and a new plan §6 li after line 345; the base-SHA-equals-target-tip check and the folded-in argue status were refuted and not added.",
  "A5/N12: step 26 how gains the ports' tag confirmation and PR 55's Codex verdict carried to PR 56 and PR 57 by recorded equivalence (same tree 1f6c2d8, equal squash diff); plan §7 line 387 gains the matching equivalence clause, so it no longer conflicts with 'bound to that revision'.",
  "N12: step 7 turn[2] '3f9a1c2 onto main @ e8c1f47 → 5d0b7f1' (e8c1f47 unused elsewhere); step 19 turn[3] '#44 Codex slot (auth tag): no open finding at 3d1c7e9 onto c2d81f5'. The step 26, 29 and 33 source heads are left to N7 (test-hold) and M5 (sync-rule).",
  "A5: PR 60's single completer (step 29 turn[3]) is left to R10 (test-hold); PR 56/57 source SHAs left to N7/M5.",
  "NOTES (path owners): plan §6 line 341 and step 7 how[1] say the contracts/ owners are the SA and the lead, so the lead's approval fills that vote on PR 37, which the SA wrote.",
  "R12: skipped: the refuter refuted the claim with quoted proof (step 29 how[1] and step 33 what already carry the ports' tag reasoning); its one true gap, step 26's PR 56/57, is covered by the A5/N12 bullet and plan 387 clause.",
  "Q1: covered by A4's step 5 branch and binding, the consumer-matrix release-cut rule and the attestation wording; no further change.",
]

# lease-claim: N1, G3, R15, F1, M2. Plain literals only.

REPS = {
  "data.js": [
    # N1 + F1 (BETTER): HOOKS.SessionStart, the lease is the item's Claim generation, read never written
    (r'''the trusted launcher, not the hook, holds one lease per claim (the item, the assignee, the Boards revision) outside the worktree, binds the session to it and rechecks it before every allowed write and before the human push; a failed check stops the session's process tree"]''',
     r'''the trusted launcher, not the hook, binds the session to the item's Claim generation, kept outside the worktree: factory claim, release and reassign (human-typed, revision-checked) set it and every claim increments it, a repeat claim by the same assignee included; the launcher reads it, never writes it, before every allowed write and before the human push, so a comment or a state move changes nothing; a changed or unreadable generation stops the session's process tree"]'''),
    # N1: step 10 what
    (r'''it rechecks the lease before every allowed write and before the push. Dev 2 claims 1211''',
     r'''it reads the claim's generation before every allowed write and before the push. Dev 2 claims 1211'''),
    # N1 + F1 (BETTER): step 10 how[2]
    (r'''"The launcher, not a hook, holds one lease per claim (the item, the assignee, the Boards revision), stored outside the worktree: it refuses a second session on that lease, rechecks it before every write the guard allows and before the human push, and on reassignment stops the old session's process tree and unmounts it before the new owner's launcher mounts."''',
     r'''"The launcher, not a hook, binds the session to 1212's Claim generation, stored outside the worktree: the claim PATCH increments it, so a second claim of 1212, even by Dev 3 on another PC, leaves the first session on a stale generation. The launcher reads it, never writes it, before every write the guard allows and before the human push; a changed or unreadable generation stops the session's process tree and unmounts the worktree."'''),
    # N1 + M2 + G3 (BETTER, one edit): WHATIF stale claim how[2], no expiry, quarantine, successor start point, salvage
    (r'''"Before the reassignment PATCH, the lead's factory reassign revokes the old lease; the old session's launcher stops its process tree and unmounts the worktree; the new owner's launcher mounts only after the old lease is released or expired."''',
     r'''"The lead's factory reassign increments the claim's generation in the reassignment PATCH itself, so the old PC's next write or push is refused, its launcher stops the process tree and quarantines the old worktree at its next start; the successor starts from the task branch's last pushed SHA, or from origin/sprint/NN if it was never pushed, and salvaged local work enters only as its own reviewed commit."'''),
    # R15 + F1 (BETTER, merged): step 14 how, the server-side refusal of stale evidence and of a stale owner
    (r'''squash only."],skills:["evidence-report"],gate:"PR validation green."''',
     r'''squash only.","The protected check entry point, not the PR's own verify.ps1, fails the validation when the evidence report's tree hash differs from the tree of the PR's source commit, and, for a feature/* or bugfix/* source, when the PR author or the latest pusher is not 1212's current Assigned To."],skills:["evidence-report"],gate:"PR validation green."'''),
  ],
  "app.js": [],
  "shell.html": [],
  "plan": [
    # N1 + M2 (BETTER): section 14, failure 11
    (r'''the lead's reassign revokes the lease before the Boards PATCH, the old session's launcher stops its process tree and unmounts the worktree, and the new owner's launcher mounts only after the lease is released or expired</td>''',
     r'''the lead's <code>factory reassign</code> increments the claim's generation in its revision-checked PATCH, so the old PC's next write or push is refused and its launcher quarantines the old worktree at its next start; the successor starts from the task branch's last pushed SHA (<code>origin/sprint/NN</code> if it was never pushed), and salvaged local work enters only as its own reviewed commit</td>'''),
    # N1 + F1 (BETTER): section 15, the trusted launcher
    (r'''holds one lease per claim (the item, the assignee, the Boards revision) outside the worktree, mounts only the claimed checkout as writable and rechecks the lease before every allowed write and before the human push.</li>''',
     r'''binds the session to the item's Claim generation outside the worktree (<code>factory claim</code>, <code>release</code> and <code>reassign</code> set it, revision-checked, and every claim increments it, a repeat claim by the same assignee included), mounts only the claimed checkout as writable, and reads the generation, never writes it, before every allowed write and before the human push; a changed or unreadable generation stops the process tree.</li>'''),
    # N1 (BETTER): reassign joins the CLI, section 15
    (r'''<code>claim</code>, <code>release</code> and <code>publish</code>, keyed by''',
     r'''<code>claim</code>, <code>release</code>, <code>reassign</code> (the lead's) and <code>publish</code>, keyed by'''),
    # N1 (BETTER): reassign joins the CLI, section 11
    (r'''factory claim|release|publish''',
     r'''factory claim|release|reassign|publish'''),
    # G3 (BETTER) + F1: section 15 Phase 1 go/no-go, the fence's negative cases
    (r'''<li><b>Ownership:</b> two PCs race for the same item and exactly one wins. A publish retried after a timeout creates no duplicate items.</li>''',
     r'''<li><b>Ownership:</b> two PCs race for the same item and exactly one wins; a repeat claim by the same developer on a second PC stops the first PC's session at its next write. Negative case: a reassignment while the old session runs a shell build with an uncommitted edit: the old PC's next write and its push are refused on the changed generation; its worktree is quarantined at its next start and never pushed as is; the successor starts from the last pushed SHA (<code>origin/sprint/NN</code> if none); any salvaged diff enters as its own reviewed commit. A publish retried after a timeout creates no duplicate items.</li>'''),
  ],
}

NOTES = [
  "N1: refuter's BETTER. The lease becomes the item's Claim generation, set by factory claim, release and reassign and incremented by every claim (a repeat claim included), read never written by the launcher before every allowed write and the push; no renewal, no TTL. Edited data.js HOOKS.SessionStart, step 10 what and how[2], WHATIF 'A claim goes stale' how[2] (which regenerates plan 2's copy); plan 14 failure 11, plan 15 launcher bullet, reassign added to the CLI lists in plan 11 (cli/) and plan 15.",
  "G3: refuter's BETTER. Plan 15 Phase 1 'Ownership' gets the negative case (reassignment during a shell build with an uncommitted edit: refused on the changed generation, quarantined, successor from the last pushed SHA or origin/sprint/NN, salvage as its own reviewed commit); data.js WHATIF left to N1's single edit.",
  "R15: refuter's BETTER, merged with F1 and narrowed. Step 14 how gains one element: the protected check entry point fails the validation when the evidence report's tree hash differs from the PR source commit's tree. The verify-rerun-after-sync half is left to test-hold's M3 and the PreToolUse catch-all row to isolation-generator, so neither is written twice.",
  "F1: refuter's BETTER. Lease sentence as N1 (generation, no renewal); the same new step 14 element adds: for a feature/* or bugfix/* source, the protected check fails when the PR author or the latest pusher is not 1212's current Assigned To.",
  "M2: refuter's BETTER (no edit of its own). Covered by N1's single WHATIF edit (no expiry; quarantine at the old PC's next start; successor from the last pushed SHA or origin/sprint/NN; salvage as its own reviewed commit) and plan 14 failure 11; the optional step 10 line was not added, so the sentence is not written twice.",
]

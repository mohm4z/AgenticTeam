# test-hold area: A6, N10, G4, R3, F5, M3, N7, F7, R10, Q3
REPS = {
  "data.js": [
    # A6 / N10 / R3 / F5 / G4 / Q3: the hold's three exits, the failed repair, the fix-only port's place in the Test queue (ENVS.test.src)
    (r'''an applied migration is never reverted (the expansion stays; undoing it is a later contract task); the hold stays until the re-proof passes",who:''',
     r'''an applied migration is never reverted (the expansion stays; undoing it is a later contract task); the hold ends at one of three exits, recorded on the Bug (on the merge turn when the build was red): the held proof or walkthrough passes; a repair turn's deployment passes it; or a reviewed revert's deployment passes the smoke and the data check, and the reverted task returns to Ready with the Bug linked. A repair whose deployment fails its proof keeps the hold, and the lead records there the next turn, a further repair or the revert, never an unrelated merge. A fix-only port waits for a held deployment like any merge, and behind a failed hold until its exit",who:'''),
    # A6 / F5: BRANCHES.sprint, the fix-only port at the next free Test turn
    (r'''reaches the open sprint branch the same day by a fix-only PR, never a merge of main''',
     r'''reaches the open sprint branch by a fix-only PR at the next free Test turn (the same day unless a Test hold is open), never a merge of main'''),
    # M3: BRANCHES.sprint, the integration PR's changed tree is re-proved on Test
    (r'''and CHECK whole reruns.",from:"origin/main"''',
     r'''and CHECK whole reruns. If the integration PR's merged tree differs from the proved sprint tip, the main build deploys to Test and the walkthrough's affected checks rerun before the RC is cut.",from:"origin/main"'''),
    # F7: BRANCHES.hotfix, patch/X.Y.Z takes release/X.Y's completion permissions too
    (r'''cut from that SHA with release/X.Y's branch policies, takes the PR''',
     r'''cut from that SHA with release/X.Y's branch policies and completion permissions, takes the PR'''),
    # G4: step 16 how, the hold is for the repair or the revert
    (r'''a failed proof keeps the hold for the repair turn.''',
     r'''a failed proof keeps the hold for its repair or revert turn.'''),
    # G4: step 20 gate
    (r'''the hold stays on Test #119 and its repair turn is the one merge allowed through.''',
     r'''the hold stays on Test #119 and only its repair or revert turn may land.'''),
    # F7: the sync events carry the fix branch and its head (step 26, 29, 33)
    (r'''{op:"sync",id:"s8",from:"main",sha:"4e21a07",fp:56,pr:57,''',
     r'''{op:"sync",id:"s8",from:"main",sha:"4e21a07",fp:56,pr:57,name:"fix/1230-double-click",head:"3e71c05",'''),
    (r'''{op:"sync",id:"s8",from:"main",sha:"8b3e6c1",fp:59,pr:60,''',
     r'''{op:"sync",id:"s8",from:"main",sha:"8b3e6c1",fp:59,pr:60,name:"fix/1255-logging-cve",head:"4a0e7c3",'''),
    (r'''{op:"sync",id:"s8",from:"main",sha:"c91d0a4",fp:62,pr:63,''',
     r'''{op:"sync",id:"s8",from:"main",sha:"c91d0a4",fp:62,pr:63,name:"fix/1260-cancel-timeout",head:"5d8c3a1",'''),
    # N7 / Q3: step 26 turn[2] heads, turn[3] validation, reviewer, completer, Test deployment
    (r'''PR 56 onto main @ 1f6c2d8 → 4e21a07 · fix-only PR 57: PR 56 (main @ 4e21a07) cherry-picked onto sprint/08 @ 1f6c2d8 → 6d7e1f3"''',
     r'''PR 56 6b9d2f8 onto main @ 1f6c2d8 → 4e21a07 · fix-only PR 57 from fix/1230-double-click @ 3e71c05: PR 56 (main @ 4e21a07) cherry-picked onto sprint/08 @ 1f6c2d8 → 6d7e1f3"'''),
    (r'''"PR 55 Codex slot (concurrency tag), no open finding, approved by the lead · PR 56 approved by the deputy, completed by the lead · PR 57 completed by the deputy · rc.2 digest''',
     r'''"validation #55, #56, #57 · PR 55 Codex slot (concurrency tag), no open finding, approved and completed by the lead · PR 56 approved by the deputy, completed by the lead · PR 57 reviewed and completed by the deputy (Dev 2 wrote it) · Test deployment #133: AB#1230 proved by Dev 2 · rc.2 digest'''),
    # N7 / Q3 / R10: step 29 turn[2] heads, turn[3] with PR 60 completed by the lead (as its what and mon say)
    (r'''PR 59 onto main @ 4e21a07 → 8b3e6c1 · fix-only PR 60: PR 59 (main @ 8b3e6c1) cherry-picked onto sprint/08 @ 6d7e1f3 → 2c8f0d9"''',
     r'''PR 59 9f15b6d onto main @ 4e21a07 → 8b3e6c1 · fix-only PR 60 from fix/1255-logging-cve @ 4a0e7c3: PR 59 (main @ 8b3e6c1) cherry-picked onto sprint/08 @ 6d7e1f3 → 2c8f0d9"'''),
    (r'''"PR 58 standard review, approved by the lead · PR 59 approved by the deputy, completed by the lead · PR 60 completed by the deputy · rc.3 digest''',
     r'''"validation #58, #59, #60 · PR 58 standard review, approved and completed by the lead · PR 59 approved by the deputy, completed by the lead · PR 60 reviewed by the deputy, completed by the lead (Dev 3 wrote it) · Test deployment #138: AB#1255 proved by Dev 3 · rc.3 digest'''),
    # N7 / Q3: step 33 turn[2] heads, turn[3] reviewer and Test deployment
    (r'''PR 62 onto main @ 8b3e6c1 → c91d0a4 · PR 63 onto sprint/08 @ 2c8f0d9 → a0c4d12"''',
     r'''PR 62 0b6f4e9 onto main @ 8b3e6c1 → c91d0a4 · fix-only PR 63 from fix/1260-cancel-timeout @ 5d8c3a1: PR 62 (main @ c91d0a4) cherry-picked onto sprint/08 @ 2c8f0d9 → a0c4d12"'''),
    (r'''standard review · merger: Lead for all three (Dev 1 wrote the fix)''',
     r'''standard review by the lead · merger: Lead for all three (Dev 1 wrote the fix) · Test deployment #145: AB#1260 proved by Dev 1'''),
  ],
  "app.js": [
    # F7: gitFold keeps the fix branch and its head on each sync
    (r'''(b.syncs=b.syncs||[]).push({from:g.from,sha:g.sha,fp:g.fp,pr:g.pr,base:g.base,into:g.into,k});''',
     r'''(b.syncs=b.syncs||[]).push({from:g.from,sha:g.sha,fp:g.fp,pr:g.pr,base:g.base,into:g.into,name:g.name,head:g.head,k});'''),
    # F7: gitLine prints the source head before the pick
    (r'''g.op==="sync"?`fix-only PR ${g.pr}: PR ${g.fp} (${names(g.from)} @ ${g.sha}) cherry-picked onto ${names(g.id)} @ ${g.base} → ${g.into}`''',
     r'''g.op==="sync"?`fix-only PR ${g.pr}${g.head?" from "+g.name+" @ "+g.head:""}: PR ${g.fp} (${names(g.from)} @ ${g.sha}) cherry-picked onto ${names(g.id)} @ ${g.base} → ${g.into}`'''),
    # F7: the Repos list prints it too
    (r'''map(s=>"PR "+s.pr+": PR "+s.fp+" (main @ "''',
     r'''map(s=>"PR "+s.pr+(s.head?" from "+esc(s.name)+" @ "+esc(s.head):"")+": PR "+s.fp+" (main @ "'''),
  ],
  "shell.html": [],
  "plan": [
    # A6 / N10 / R3 / F5 / G4 / M3 / Q3: section 6 Merging, the hold's exits, the failed repair, the queue, the integration re-proof
    (r'''an applied migration is never reverted (the expansion stays; undoing it is a later contract task); the hold stays until the re-proof passes; main moves only by the integration PR and the forward-ports.</li>''',
     r'''an applied migration is never reverted (the expansion stays; undoing it is a later contract task); the hold ends at one of three exits, recorded on the Bug (on the merge turn when the build was red): the held proof or walkthrough passes; a repair turn's deployment passes it; or a reviewed revert's deployment passes the smoke and the data check, and the reverted task returns to Ready with the Bug linked; a repair whose deployment fails its proof keeps the hold, and the lead records there the next turn, a further repair or the revert, never an unrelated merge; a fix-only port waits for a held deployment like any merge, and behind a failed hold until its exit; main moves only by the integration PR and the forward-ports; if the integration PR's merged tree differs from the proved sprint tip, the main build deploys to Test and the walkthrough's affected checks rerun before the RC is cut.</li>'''),
    # G4: section 6 flow note
    (r'''a failed proof keeping the hold for the one repair turn,''',
     r'''a failed proof keeping the hold for its repair or revert turn,'''),
    # F7: section 6 permissions, patch/X.Y.Z completes like the other three
    (r'''<li>Permissions on <code>main</code>, <code>sprint/NN</code> and <code>release/X.Y</code> let ordinary contributors push work branches and open PRs; only the lead and the deputy may complete a green PR into any of the three,''',
     r'''<li>Permissions on <code>main</code>, <code>sprint/NN</code>, <code>release/X.Y</code> and <code>patch/X.Y.Z</code> let ordinary contributors push work branches and open PRs; only the lead and the deputy may complete a green PR into any of the four,'''),
  ],
}
NOTES = [
  "A6: refuter's BETTER - ENVS.test.src (data.js) and plan section 6 Merging: the hold ends at one of three exits recorded on the Bug (the merge turn when the build was red): the proof passes, a repair's deployment passes it, or a reviewed revert's deployment passes the smoke and the data check and the reverted task returns to Ready with the Bug linked; a fix-only port waits behind a held deployment and a failed hold; BRANCHES.sprint's 'the same day' becomes 'at the next free Test turn (the same day unless a Test hold is open)'. The section 6 Test row and sprint/NN row are regenerated from these records; step 26's 'the same day' stays (no hold is open in the sample).",
  "N10: merged into A6's exit 3 (the revert's exit without a re-proof of every merged slice, per the A6 refuter: the reverted merge is always the newest, so the smoke and the data check cover the difference).",
  "G4: verifier's fix - the failed repair keeps the hold and the lead records the next turn (a further repair or the revert, never an unrelated merge) in ENVS.test.src and plan Merging; step 20 gate 'its repair turn is the one merge allowed through' -> 'only its repair or revert turn may land'; plan section 6 flow note 'the one repair turn' -> 'its repair or revert turn'; step 16 how 'the repair turn' -> 'its repair or revert turn' for the same reading.",
  "R3: covered by A6's exit 3 (no separate change).",
  "F5: covered by A6 - exit 3 plus BRANCHES.sprint's 'next free Test turn'; the arbitration ('one deployment at a time ... the next merge waits') already existed, so only its reconciliation with 'the same day' was added.",
  "M3: verifier's fix - BRANCHES.sprint (after 'and CHECK whole reruns') and plan Merging: if the integration PR's merged tree differs from the proved sprint tip, the main build deploys to Test and the walkthrough's affected checks rerun before the RC is cut; the revert half is A6.",
  "N7: verifier's fix with the deployment numbers aligned to release-artifact-db's G5 series - steps 26, 29, 33 turn[2] carry the forward-port heads (PR 56 6b9d2f8, PR 59 9f15b6d, PR 62 0b6f4e9) and each fix-only PR's branch and head (fix/1230-double-click @ 3e71c05, fix/1255-logging-cve @ 4a0e7c3, fix/1260-cancel-timeout @ 5d8c3a1, step 33's PR 63 now in the same form as 57 and 60); turn[3] names validation #55-#57 and #58-#60 (#61-#63 already there), the reviewer and completer of every PR (PRs 55 and 58 'approved and completed by the lead'), and the Test deployment of the proof (#133, #138, #145).",
  "F7: refuter's BETTER - plan section 6 permissions name patch/X.Y.Z and 'any of the four'; BRANCHES.hotfix gives patch/X.Y.Z release/X.Y's 'branch policies and completion permissions'; the three sync events carry name and head; app.js gitFold keeps name and head in b.syncs, gitLine and the Repos list print 'fix-only PR 57 from fix/1230-double-click @ 3e71c05: PR 56 (main @ 4e21a07) cherry-picked onto ...' (only when a head is recorded). sync-rule's map label (line 778) reads the same s.name and s.head.",
  "R10: verifier's fix - step 29 turn[3] 'PR 60 completed by the deputy' -> 'PR 60 reviewed by the deputy, completed by the lead (Dev 3 wrote it)', one completer in turn, what and mon; 'UNVERIFIED until tested' and the pre-kickoff test already stand in plan section 6.",
  "Q3: refuter's BETTER - the union of the corrected A6 (exit 3 without the slices' re-proof), F7 (app.js 33 copies name and head) and N7 (heads, validation, Test deployments in turn[3]) and R10; no further change.",
  "NOTES (verifier): plan section 6 caption line 318 'a sync pull request from main' is patched by sync-rule (same wording intent), not here; plan line 742 is the Round 6 debate record, which truthfully records 'sync PRs from main' as that round's result, and line 741 records their replacement by fix-only PRs, so it is left as history; plan 324 and step 20's single repair turn are fixed under G4; PRs 55 and 58 now name their completer.",
]

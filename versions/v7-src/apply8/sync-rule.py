# sync-rule area: A7, F6, N9, M5, BS
REPS = {
  "data.js": [
    (r'''the sprint is frozen: a later fix goes to the next sprint/NN; one that must still land''',
     r'''the sprint is frozen and takes no fix-only PR: a forward-port that lands on main after the freeze reaches the release only through the integration PR's landing, which is qualified on Test before the RC is cut, and the next sprint/NN, cut from main after that PR, already holds it, so no pick follows (a pick that comes out empty on the current tip is abandoned with that reason); one that must still land'''),
    (r'''Protected. Cut from the vetted main SHA when the sprint's integration PR is in and QA will overlap the next sprint. vX.Y-rc.N tags''',
     r'''Protected. Cut from the vetted main SHA for each release, once the sprint's integration PR is in; the rc tags on it are the only release-build trigger. vX.Y-rc.N tags'''),
    (r'''what:"QA will overlap the next sprint, so the lead cuts release/1.8 from the vetted main SHA 1f6c2d8''',
     r'''what:"The lead cuts release/1.8 from the vetted main SHA 1f6c2d8'''),
    (r'''Sprint 07 proof e02f6b3 = rc.1's tree)",sit:"rerun''',
     r'''Sprint 07 proof: Test deployment #121 on e02f6b3, whose tree equals main's 1f6c2d8 = rc.1's source)",sit:"rerun'''),
    (r'''Sprint 07 proof e02f6b3 = rc.1's tree)",sit:"re-attested''',
     r'''Sprint 07 proof: Test deployment #121 on e02f6b3, whose tree equals main's 1f6c2d8 = rc.1's source)",sit:"re-attested'''),
  ],
  "app.js": [
    (r'''const txt="fix-only PR "+s.pr+" · PR "+s.fp+" picked onto "+esc(b.name)+" @ "+esc(s.base)+" → "+esc(s.into);''',
     r'''const txt="fix-only PR "+s.pr+" · "+(s.head?esc(s.name)+" @ "+esc(s.head)+" (PR "+s.fp+")":"PR "+s.fp)+" picked onto "+esc(b.name)+" @ "+esc(s.base)+" → "+esc(s.into);'''),
  ],
  "shell.html": [],
  "plan": [
    (r'''reaches sprint/08 by a sync pull request from main (57, 60)''',
     r'''reaches sprint/08 by a fix-only pull request, the forward-port cherry-picked onto the sprint tip (57, 60)'''),
  ],
}
NOTES = [
  "A7: BRANCHES.sprint rule (data.js) - after the freeze the sprint takes no fix-only PR; a late forward-port reaches the release only through the integration PR's landing, qualified on Test before the RC; the next sprint/NN already holds it, so no pick follows and an empty pick is abandoned with its reason (plan section 6 branch table regenerated from it).",
  "F6: merged with A7 - the same one-sentence change in BRANCHES.sprint (verifier's fix; no refuter spoke).",
  "N9: skipped - verdict refuted: a fix-only PR is a PR into sprint/NN, so the pair-bound completion, approval reset and conflict-return rules already bind it (plan section 6 lines 341, 342, 355, 358; step 15 and 19 how).",
  "M5: refuter's BETTER, split by owner - app.js map sync label (drawRepos, line 778) prints the fix branch and its head ('fix-only PR 57 · fix/1230-double-click @ <head> (PR 56) picked onto sprint/08 @ 1f6c2d8 → 6d7e1f3'), falling back to the old text while no head is recorded; the sync events' name/head, gitFold, gitLine, the Repos list and the turn heads are test-hold's F7/N7 (same edit), the Test deployment numbers in env.test are release-artifact-db's A9/G5.",
  "BS: refuter's BETTER - BRANCHES.release cut unconditionally for each release with the rc tags as the only release-build trigger (matches BRANCHES.tag and the FAQ); step 23 what drops 'QA will overlap the next sprint, so'; steps 26 and 29 rc.st.test name the Sprint 07 proof by Test deployment #121 and tree equality with main's 1f6c2d8, so deleting sprint/07 loses no evidence. Plan section 6 caption: the 'sync pull request from main' becomes the fix-only PR cherry-picked onto the sprint tip (verifier NOTES contradiction). The receipt half (production deployment record, v1.8.0 and the hotfix base tied to it) is left to prod-auth F8 and hotfix-uat A10.",
]

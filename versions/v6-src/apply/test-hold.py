# -*- coding: utf-8 -*-
# Area: test-hold. Claims: N7, N10, G4, R3, R10, F5, F7, M3.
# Plain literals only: nothing runs on import.

REPS = {
  "data.js": [
    # N10 + G4 (refuter's BETTER, migration-qualified) + R3 + F5 (BETTER: per-slice hold, failed proof keeps it) + M3: one Test hold rule
    (r'''the deployed SHA is held from the merge until the owner's proof, and for a story its walkthrough, is recorded; the next merge waits for it",who:''',
     r'''each slice's deployment is held until its owner's proof passes, and the deployment carrying a story's last slice until its walkthrough passes; the next merge waits for it. If the sprint build turns red or a held proof or walkthrough fails, merging pauses: only a repair turn (a reviewed bugfix PR) or a reviewed revert of the failing merge's application code, each recorded like a merge turn with its SHA pair, may land and redeploy; an applied migration is never reverted (the expansion stays; undoing it is a later contract task); the hold stays until the re-proof passes",who:'''),
    # F5: step 16 deploy-gate said 'recorded', which a failed proof would satisfy
    (r'''and the deployed SHA is held until the owner's proof on it is recorded.''',
     r'''and the deployed SHA is held until the owner's proof on it passes; a failed proof keeps the hold for the repair turn.'''),
    # R3: step 20 gate keeps the hold on #119 and names the one repair turn
    (r'''gate:"Blocked: the walkthrough failed; Bug AB#1220 filed and claimed.''',
     r'''gate:"Blocked: the walkthrough failed; Bug AB#1220 filed and claimed; the hold stays on Test #119 and its repair turn is the one merge allowed through.'''),
    # N10: step 21 turn names PR 48 as the repair turn for the failed, held #119
    (r'''"validation #48 · standard review · Test deployment #121"]''',
     r'''"repair turn for #119's failed walkthrough · validation #48 · standard review · Test deployment #121 · walkthrough re-run: passed"]'''),
    # M3 (BETTER, conditional): step 14 reruns verify after a sync that changed the tree
    (r'''how:["The push is the developer's, never the agent's: the agent runs under a separate identity with no push right.",''',
     r'''how:["If the sync changed the tree, verify and the acceptance proof rerun on the merged tree and the evidence report names the new tree hash before the push; here origin/sprint/07 is still 5d0b7f1, so the tree and the evidence are unchanged.","The push is the developer's, never the agent's: the agent runs under a separate identity with no push right.",'''),
    # M3: the same condition in PEOPLE.d1 does (shared by d2-d5)
    (r'''"Syncs origin/sprint/NN into the branch, pushes, opens the PR into sprint/NN with the evidence;''',
     r'''"Syncs origin/sprint/NN into the branch (if that changed the tree, verify and the acceptance proof rerun and the evidence names the new tree hash), pushes, opens the PR into sprint/NN with the evidence;'''),
    # F7: protected refs provisioned before use, on the folders (PEOPLE.lead does, branch-policy)
    (r'''every merge turn records the PR, the source and target SHA and the validation run.",''',
     r'''every merge turn records the PR, the source and target SHA and the validation run; the policies and permissions are set on the sprint/, release/ and patch/ folders before kickoff, so every new ref is protected when it is cut.",'''),
    # R10 (BETTER): the narrowed completion rule, which keeps PR 52 valid
    (r'''squash-merges in order. A PR the lead wrote is completed by the deputy.",''',
     r'''squash-merges in order. A PR the lead wrote is completed by the deputy; the completer never wrote any part of the PR that was not already reviewed at a recorded merge turn, and with no such merger completion pauses.",'''),
    # N7 + R10 + F7 (BETTER: no new event fields, the turn carries them): step 26 target-before, landing, sync PR 57, validation runs
    (r'''turn:["AB#1230 prerelease fix","PR 55 · PR 56 (forward-port)","c3a90f2 → release/1.8 @ b77d2a1 · → main @ 4e21a07","Codex slot (concurrency tag) · rc.2 digest sha256:a71e…"]''',
     r'''turn:["AB#1230 prerelease fix","PR 55 · PR 56 (forward-port) · PR 57 (sync)","PR 55 c3a90f2 onto release/1.8 @ 1f6c2d8 → b77d2a1 · PR 56 onto main @ 1f6c2d8 → 4e21a07 · PR 57 onto sprint/08 @ 1f6c2d8 → 6d7e1f3","validation #55, #56, #57 · Codex slot (concurrency tag) · rc.2 digest sha256:a71e…"]'''),
    # N7 + R10 + F7: step 29
    (r'''"PR 58 · PR 59 (forward-port)","f17b4c0 → release/1.8 @ d410c9e · → main","rc.3 digest sha256:5be2… · re-scan · re-attestations"]''',
     r'''"PR 58 · PR 59 (forward-port) · PR 60 (sync)","PR 58 f17b4c0 onto release/1.8 @ b77d2a1 → d410c9e · PR 59 onto main @ 4e21a07 → 8b3e6c1 · PR 60 onto sprint/08 @ 6d7e1f3 → 2c8f0d9","validation #58, #59, #60 · rc.3 digest sha256:5be2… · re-scan · re-attestations"]'''),
    # N7 + R10 + F7: step 33, with the completer of PR 61, 62 and 63
    (r'''"2d7f9a3 onto release/1.8 @ d410c9e → 7a5e2b0 · → main @ c91d0a4","standard review · scaled stages · CR-0413"]''',
     r'''"PR 61 2d7f9a3 onto release/1.8 @ d410c9e → 7a5e2b0 · PR 62 onto main @ 8b3e6c1 → c91d0a4 · PR 63 onto sprint/08 @ 2c8f0d9 → a0c4d12","validation #61, #62, #63 · standard review · merger: Lead for all three (Dev 1 wrote the fix) · scaled stages · CR-0413"]'''),
    # R10 (BETTER): step 33 what names who completes PR 62 and PR 63
    (r'''PR 61 is reviewed by the lead;''',
     r'''PR 61 is reviewed and completed by the lead, as are forward-port PR 62 and PR 63 into sprint/08, since their only new content is Developer 1's fix;'''),
  ],
  "app.js": [],
  "shell.html": [],
  "plan": [
    # F7: section 15 (rollout), before kickoff: the protected refs set on the folders before use
    (r'''<li><b>Before kickoff:</b> the deputy merger and the path owners named and tested, and the spend ceilings recorded.</li>''',
     r'''<li><b>Before kickoff:</b> the deputy merger and the path owners named and tested; the branch policies and permissions set on the <code>sprint/</code>, <code>release/</code> and <code>patch/</code> folders, so every new ref is protected when it is cut; and the spend ceilings recorded.</li>'''),
  ],
}

NOTES = [
  "N7: steps 26, 29 and 33 turn[1..3] now give each PR (55-63, syncs 57, 60, 63 included) its target-before SHA, landing SHA and validation run; PR 52 left as it is (data.js STEPS).",
  "N10: ENVS.test src gains the failed-proof route (a failed proof or walkthrough keeps the hold; only a repair turn or a reviewed revert lands); step 21 turn[3] names PR 48 as the repair turn for #119's failed walkthrough.",
  "G4: refuter's BETTER applied in ENVS.test src (one route for a red build or a failed hold: repair PR or revert of the application code only; an applied migration is never reverted); the plan's Test row follows from ENVS; plan section 6 line 364 is generated hand text, see left_open.",
  "R3: merged into the same ENVS.test sentence (no second wording); step 20 gate now says the hold stays on Test #119 and its repair turn is the one merge allowed through.",
  "R10: refuter's BETTER: PEOPLE.lead does narrows completion to 'the completer never wrote any part of the PR not already reviewed at a recorded merge turn' (PR 52 stays valid); step 33 what and turn[3] name the lead as completer of PR 61, 62, 63; turns as in N7.",
  "F5: refuter's BETTER: ENVS.test holds each slice until its owner's proof passes and the last slice until the walkthrough passes, a failed proof keeping the hold; step 16 how 'is recorded' -> 'passes'. Part (c), Test after syncs, left to sync-rule (its N9 BETTER deploys each fix-only PR to Test, proved by the fix's owner) so the model does not get two rules.",
  "F7: refuter's BETTER: no new sync event fields (the turn strings of N7 carry target-before, landing and run); protected-ref sentence added to PEOPLE.lead does (branch-policy) and to plan section 15 'Before kickoff'.",
  "M3: refuter's BETTER: step 14 how gains the conditional rerun of verify and the acceptance proof after a tree-changing sync (unchanged here: origin/sprint/07 still 5d0b7f1); PEOPLE.d1 does (shared by d2-d5) states the same condition; the failed-proof part is the one ENVS.test sentence.",
]

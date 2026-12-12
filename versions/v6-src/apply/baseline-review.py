# baseline-review: N11 N12 G1 R1 R12 F4 M1
# Plain literals only; nothing runs on import.

REPS = {
  "data.js": [
    # G1 / R1 / N12(a) / M1: SA's card: the final verdict goes in the design PR's thread
    (r'''"Baselines the resolved design by a docs-only PR into main; the lead (or the deputy) approves as the non-author reviewer."],''',
     r'''"Baselines the resolved design by a docs-only PR into main and posts the critic's final verdict in its thread with the head SHA it read; the lead (or the deputy) approves as the non-author reviewer."],'''),
    # G1 / R1 / N12(a): step 6 round 2 — ARGUE.md keeps findings and rulings, the verdict is not committed
    (r'''at its head revision and closes or keeps each finding; ARGUE.md records that final revision and the verdict.","The rulings are written in ARGUE.md next to the design, with the revision each finding refers to.",''',
     r'''at its head revision and closes or keeps each finding; the verdict names that revision and is posted in the design PR's thread at step 7, never committed, so ARGUE.md never has to name its own commit.","The findings and rulings are written in ARGUE.md next to the design under docs/adr (the SA's hook allows it), with the revision each finding refers to.",'''),
    # G1 / R1: step 6 gate
    (r'''every business finding answered as a clarification; ARGUE.md's final revision is the head of the design PR.",out:"ARGUE.md with rulings; the design corrected",''',
     r'''every business finding answered as a clarification; round 2's verdict names the revision Codex read.",out:"ARGUE.md with findings and rulings; the design corrected; round 2's verdict for the PR thread",'''),
    # N11 / M1 / G1: step 7 what — the contract change is unreleased until the release ships its provider
    (r'''The Feature carries the baseline SHA 5d0b7f1; the contract is marked candidate in its file and is neither published nor handed to an outside consumer until its implementing task merges.",''',
     r'''The Feature carries the baseline SHA 5d0b7f1; the contract change is unreleased: only the mock server and the in-repo generated client use it, and it is neither published nor handed to an outside consumer until the release that ships its provider.",'''),
    # G1 / R1 / N12(a) / N11: step 7 how — the verdict in PR 37's thread; the unreleased record
    (r'''"The lead checks that ARGUE.md's final revision equals PR 37's head 3f9a1c2; any later commit reopens the argue. The deputy would approve if the lead had written it.",''',
     r'''"Before the lead approves, the SA posts round 2's verdict in PR 37's thread: the head 3f9a1c2 Codex read, the model gpt-6.2-sol and the verdict, as PR 41's thread does. The lead checks that the thread's SHA equals PR 37's head; any later push resets the approval and reopens the argue. The deputy would approve if the lead had written it.","The lead records on the Feature and in the consumer matrix that the cancel operation and the OrderCancelled event are unreleased; the production release that ships 1210 marks them released.",'''),
    # N11: step 7 out
    (r'''out:"ADR-031 and the candidate contract on main @ 5d0b7f1",''',
     r'''out:"ADR-031 and the unreleased contract change on main @ 5d0b7f1; the verdict in PR 37's thread",'''),
    # F4: step 14 — a sync that changes the tree forces fresh local proof
    (r'''"Branch policy on sprint/07: a non-author required reviewer (the lead), a green validation that expires when the target moves, a linked item, squash only."],skills:["evidence-report"],''',
     r'''"Branch policy on sprint/07: a non-author required reviewer (the lead), a green validation that expires when the target moves, a linked item, squash only.","If merging origin/sprint/07 changes the tree, verify and acceptance-proof rerun in the session and the evidence report is regenerated for the new tree hash before the push; the PR names that tree hash. Here sprint/07 is still 5d0b7f1, so step 13's evidence stands."],skills:["evidence-report"],'''),
    # R12: the lead's card — the critic replaces the standard pass
    (r'''"Reviews every PR as the required reviewer with pr-reviewer and, on a risk tag, the Codex critic in the one independent slot;''',
     r'''"Reviews every PR as the required reviewer, prepared by pr-reviewer as the standard pass; on a risk tag the Codex critic replaces that pass in the one independent slot;'''),
    # N12(b): step 26 turn — both SHAs, the reviewer and the verdict for PR 55, 56 and sync PR 57
    (r'''turn:["AB#1230 prerelease fix","PR 55 · PR 56 (forward-port)","c3a90f2 → release/1.8 @ b77d2a1 · → main @ 4e21a07","Codex slot (concurrency tag) · rc.2 digest sha256:a71e…"],''',
     r'''turn:["AB#1230 prerelease fix","PR 55 · PR 56 (forward-port) · sync PR 57","PR 55 c3a90f2 onto release/1.8 @ 1f6c2d8 → b77d2a1 · PR 56 onto main @ 1f6c2d8 → 4e21a07 · sync PR 57 main @ 4e21a07 into sprint/08 @ 1f6c2d8 → 6d7e1f3","PR 55 Codex slot (concurrency tag), no open finding, approved by the lead · PR 56 approved by the deputy, completed by the lead · PR 57 completed by the deputy · rc.2 digest sha256:a71e…"],'''),
    # N12(b): step 29 turn — both SHAs, the reviewer and the verdict for PR 58, 59 and sync PR 60
    (r'''turn:["AB#1255 CVE fix","PR 58 · PR 59 (forward-port)","f17b4c0 → release/1.8 @ d410c9e · → main","rc.3 digest sha256:5be2… · re-scan · re-attestations"],''',
     r'''turn:["AB#1255 CVE fix","PR 58 · PR 59 (forward-port) · sync PR 60","PR 58 f17b4c0 onto release/1.8 @ b77d2a1 → d410c9e · PR 59 onto main @ 4e21a07 → 8b3e6c1 · sync PR 60 main @ 8b3e6c1 into sprint/08 @ 6d7e1f3 → 2c8f0d9","PR 58 standard review, approved by the lead · PR 59 approved by the deputy, completed by the lead · PR 60 completed by the deputy · rc.3 digest sha256:5be2… · re-scan · re-attestations"],'''),
    # R12: step 29 how — tags confirmed on behaviour, for the fix and its forward-port
    (r'''the lead confirms the proposed tags from the changed paths (one package version), then the standard review;''',
     r'''the lead confirms the tags from the changed paths and the package's release notes and transitive diff (a patch version, no API or behaviour change named) for PR 58 and for forward-port PR 59, which the deputy reviews; then the standard review;'''),
    # R12: step 29 model
    (r'''model:"Sonnet; the lead confirmed no risk tag from the changed paths.",''',
     r'''model:"Sonnet; the lead confirmed no risk tag from the changed paths, the release notes and the transitive diff.",'''),
  ],
  "app.js": [],
  "shell.html": [],
  "plan": [
    # R12: section 7 — the basis for confirming tags
    (r'''The author proposes the tags, and the human reviewer confirms or corrects them before the slot runs.</li>''',
     r'''The author proposes the tags, and the human reviewer confirms or corrects them before the slot runs, from the changed paths and the change in behaviour (a dependency upgrade's release notes and transitive diff), on a release fix and on its forward-port alike.</li>'''),
    # G1 / R1 / N12(a) / M1: section 7 — where ARGUE.md lives and where the verdict goes
    (r'''The result is saved as <code>specs/&lt;feature&gt;/ARGUE.md</code> for a plan, or in the PR thread for a diff.</p>''',
     r'''The findings and rulings are saved as <code>ARGUE.md</code> next to what was argued (<code>docs/adr/</code> for the Feature baseline, which the SA's write hook allows; <code>specs/&lt;feature&gt;/</code> for a lane spec). The final verdict, on a plan as on a diff, is posted in the PR thread with the head SHA it read, the model and the verdict, so the file never has to name its own commit; a push after it resets the approval and reopens the review.</p>'''),
    # N11 / M1: section 10 — the unreleased-contract rule (section 6 is generated, so it lands here)
    (r'''<li>Contract first: OpenAPI or event schema before code; additive by default; the changed seam is tested against every supported consumer.</li>''',
     r'''<li>Contract first: OpenAPI or event schema before code; additive by default; the changed seam is tested against every supported consumer. A contract change merged with its design is unreleased until a production release ships its provider: before then only the mock server and the in-repo generated client use it, no outside consumer is given it, and a future Artifacts feed publishes contracts only from a released tag.</li>'''),
  ],
}

NOTES = [
  "N11: data step 7 what/how/out — the contract change is unreleased (no in-file marker) until the release that ships its provider; the lead records it on the Feature and the consumer matrix; plan section 10 rule 'Contract first' gets the unreleased rule (refuter's BETTER; section 6 is generated, so the sentence lands in section 10).",
  "N12: (a) the baseline verdict leaves ARGUE.md for PR 37's thread (step 6 how/gate/out, step 7 how, plan section 7); (b) step 26 and step 29 turns now carry each PR's target-before and result SHAs, the sync's main and sprint/08 SHAs, the reviewer and the verdict for PR 55/56/57 and 58/59/60 (refuter's BETTER, with its corrected sprint/08 @ 1f6c2d8 and the deputy only reviewing the forward-ports).",
  "G1: refuter's BETTER — no PR status or branch policy; the SA posts round 2's verdict in the design PR thread with the head SHA, the model and the verdict; PEOPLE.sa.does names it; candidate half from N11.",
  "R1: merged with G1; ARGUE.md placed under docs/adr next to the design (step 6 how, plan section 7) so the SA's write hook allows it; lane-spec ARGUE.md stays in specs/<feature>/.",
  "R12: PEOPLE.lead.does[4] says the critic replaces the pr-reviewer pass; step 29 how and model confirm tags on the release notes and transitive diff for PR 58 and forward-port PR 59 (the deputy reviews); plan section 7 'When it runs' names that basis (verifier's FIX, not refuted).",
  "F4: step 14 how gets one item — a sync that changes the tree reruns verify and acceptance-proof and regenerates the evidence for the new tree hash; here sprint/07 is still 5d0b7f1 (verifier's FIX, not refuted; part 1 is G1's change).",
  "M1: merged into N11 and G1 — verdict in PR 37's thread; the in-repo generated client and the mock server may use the unreleased contract, no outside consumer and no publication before the release.",
]

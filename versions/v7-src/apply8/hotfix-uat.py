# hotfix-uat: A10 A12 F9 N8 R9 N6 R5 (patch pairs only; nothing runs on import)

REPS = {
  "data.js": [
    # NOTES 1: the final tag is applied at release (step 31), the release closes after the health window (step 32)
    (r'''out:"The release closed and the final tag applied; or a rollback and the hotfix path"}''',
     r'''out:"The final tag on the shipped SHA and the deployment receipt at the release; the release closed after the health window; or a rollback, with its own receipt, and the hotfix path"}'''),

    # F9 + R9: the production tag defined once, tied to the live receipt
    (r'''The PR targets release/X.Y only when its tip equals the shipped SHA of the final tag vX.Y.Z (a protected tag), required by a status at PR completion; otherwise patch/X.Y.Z, cut from that SHA''',
     r'''The production tag is the final tag vX.Y.Z (a protected tag) whose SHA equals the source SHA of the live production deployment receipt (the last successful production run, a rollback run included). The PR targets release/X.Y only when its tip equals that SHA, required by a status at PR completion that checks tag SHA = receipt SHA = release tip; otherwise patch/X.Y.Z, cut from that SHA'''),

    # N8: what a rollback leaves live, and where each defect is fixed then
    (r'''the final tag vX.Y.Z+1 after the release.''',
     r'''the final tag vX.Y.Z+1 after the release. A rollback writes its own receipt, so the production tag becomes the restored version's: the defect that caused the rollback is no longer live and is fixed on release/X.Y as a new candidate through the stages; a defect in the restored version starts from its tag, on its own release line or patch ref, tested against the schema production kept.'''),

    # A10: UAT re-attestation on an equivalence record (rc.st)
    (r'''uat:"re-attested by the business owner (logging package only; flags r14 unchanged; QA #126 green)"''',
     r'''uat:"re-attested by the business owner on an equivalence record: each step 27 UAT script mapped to its end-to-end case in QA #126, green on sha256:5be2… under flags r14"'''),

    # A10 + N6 + R5: the rehearsal's inputs (rc.st)
    (r'''rehearsal re-attested (bundle 0042 sha256:71aa… unchanged)''',
     r'''rehearsal re-attested: bundle 0042 sha256:71aa… unchanged, start schema 0041 = production's, the step 28 backup and restore path unchanged'''),

    # N6: the same on the pre-production rack
    (r'''"rehearsal re-attested: bundle unchanged"]''',
     r'''"rehearsal re-attested: bundle 0042 unchanged","start schema 0041 = prod's · restore path same"]'''),

    # A10: the UAT rack
    (r'''"rc.3 re-attested: diff + QA #126 + pre #127"''',
     r'''"rc.3 equivalence: UAT scripts ↔ QA #126 cases"'''),

    # A10 + N6 + R5: step 29 what (plan §2 row 29)
    (r'''re-attests the rehearsal because the migration bundle sha256:71aa… is unchanged, and the business owner re-attests the business acceptance on the diff (one logging package; no screen changed) and on QA #126 and pre-production #127, both run on sha256:5be2… under flags r14.''',
     r'''re-attests the rehearsal because its inputs are unchanged (bundle sha256:71aa…, start schema 0041 as in production, the step 28 backup and restore path), and the business owner re-attests the business acceptance on an equivalence record: each step 27 UAT script mapped to its end-to-end case in QA #126, green on sha256:5be2… under flags r14, with pre-production #127 on the same digest.'''),

    # A10: the business owner's monitor
    (r'''biz:["re-attested on rc.3","no screen change"]''',
     r'''biz:["re-attested on rc.3","UAT scripts ↔ QA #126 cases"]'''),

    # A10: a flag exclusion is a new approval input (What-if, rendered in plan §2)
    (r'''"A release without the story needs a verified end-to-end flag (the API and the event too, not only the menu entry) or the story's removal in a new RC."]}''',
     r'''"A release without the story needs a verified end-to-end flag (the API and the event too, not only the menu entry) or the story's removal in a new RC.","A flag exclusion on the same digest is a new flag set (r15): every attestation the production gate names (SIT, QA, business acceptance, pre-production, GRC) is rerun or re-attested for r15, and a new change record names r15."]}'''),

    # A12: the business owner signs the scaled UAT
    (r'''act:["prod","lead","d1","repos","ci","grco","pm"],e:[["prod","lead"],["lead","d1"],["d1","repos"],["repos","ci"],["ci","prod"],["grco","pm"]]''',
     r'''act:["prod","lead","d1","repos","ci","grco","pm","biz"],e:[["prod","lead"],["lead","d1"],["d1","repos"],["repos","ci"],["ci","prod"],["grco","pm"],["biz","pm"]]'''),

    # A12: step 33 rc.st: the spike run, the signer, CR-0413's own manifest, window and authorization
    (r'''uat:"the fix only · signed",pre:"smoke · migration gate: no change · passed",grc:"re-scan · attested",prod:"released · CR-0413 · health kept"''',
     r'''uat:"the fix only · AB#1260 script, 1 user · signed by the business owner 16:50",pre:"smoke · spike run #128: 150 cancels a minute (3× step 28's 50) over 2 million orders · P95 1.7 s ≤ 2.0 s · 0 timeouts · migration gate: no change · passed",grc:"re-scan · attested",prod:"released · CR-0413 (emergency, authorized by the PM 17:20) · source 7a5e2b0 · sha256:c0d4… · bundle sha256:71aa… · flags r14 · prod config r9 · window day 12 14:30-15:30 UTC (17:30-18:30 UTC+3) · receipt DR-0413 · health kept"'''),

    # F9 + R9: step 33 what: the tag checked against the live receipt
    (r'''release/1.8's tip d410c9e equals v1.8.0's shipped SHA, so the PR targets it,''',
     r'''v1.8.0's SHA d410c9e is the source SHA on the live receipt DR-0412 and release/1.8's tip, so the PR targets it,'''),

    # A12: step 33 what (plan §2 row 33): the scaled scope, the signer, the window and the authorization
    (r'''v1.8.1-rc.1 runs the same stages with a scaled scope and its own change record CR-0413, live at 17:45''',
     r'''v1.8.1-rc.1 runs the same stages with a scaled scope (spike run #128 at 3× step 28's load in pre-production, UAT of the fix signed by the business owner 16:50) and its own emergency change record CR-0413 (window 17:30-18:30 UTC+3, authorized by the PM 17:20), live at 17:45'''),

    # A12: how[1]
    (r'''"The scaled scope keeps every gate and shrinks each: smoke in SIT and pre-production, the regression selection in QA, UAT of the fix, the GRC re-scan of the new digest, a change record CR-0413,''',
     r'''"The scaled scope keeps every gate and shrinks each: smoke in SIT and pre-production, a spike run at the incident's load in pre-production (run #128, 3× step 28's workload), the regression selection in QA, UAT of the fix signed by the business owner, the GRC re-scan of the new digest, an emergency change record CR-0413 with its own manifest and window, authorized by the PM,'''),

    # F9 (d): step 33 gate checks the tag against the live receipt
    (r'''gate:"release/1.8 tip = d410c9e = v1.8.0's shipped SHA, required''',
     r'''gate:"release/1.8 tip = d410c9e = v1.8.0 = the source SHA of the live receipt DR-0412, required'''),

    # A12: step 33 gate (plan §2 row 33)
    (r'''the scaled attestations and CR-0413 for sha256:c0d4…;''',
     r'''the scaled attestations (spike run #128 green, UAT of the fix signed by the business owner) and CR-0413 for sha256:c0d4… with its own window, authorized by the PM;'''),

    # A12: the monitors
    (r'''pm:["CR-0413 recorded","scaled stages"]}},''',
     r'''pm:["CR-0413 authorized 17:20","window 17:30-18:30 · scaled stages"],biz:["UAT of the fix: AB#1260","signed 16:50"]}},'''),

    # F9 + R9 + N8: What-if 'Production breaks': the rollback's receipt, and the tag defined by the live receipt
    (r'''"hotfix/<id>-<slug> from the production tag; the PR targets release/X.Y only when its tip equals the final tag's shipped SHA,''',
     r'''"A rollback run writes its own receipt (v1.7.2 · sha256:9d0b… · its flag and config revision · schema 0042 kept). The defect that caused the rollback is no longer live: it is fixed on release/1.8 as a new candidate through the stages. A defect found in the live v1.7.2 starts from v1.7.2's SHA: the PR goes to release/1.7 when its tip equals that SHA, otherwise to patch/1.7.2, which yields v1.7.3-rc.N, tested against schema 0042.","hotfix/<id>-<slug> from the production tag, the tag whose SHA equals the live receipt's source SHA; the PR targets release/X.Y only when its tip equals that SHA,'''),
  ],
  "app.js": [],
  "shell.html": [],
  "plan": [],
}

NOTES = [
  "A10: step 29 rc.st.uat, env.uat, what and mon.biz re-attest UAT on an equivalence record (each step 27 UAT script mapped to its end-to-end case in QA #126 on sha256:5be2… under flags r14); WHATIF 'UAT rejects a story' gets the r15 line naming all five attestations (refuter's BETTER).",
  "A12: step 33 act and e add biz; rc.st.uat names the signer 16:50, rc.st.pre the spike run #128 (150 cancels a minute, 3x step 28's 50, P95 1.7 s, 0 timeouts), rc.st.prod starts 'released' (stClass stays ok) with CR-0413's authorization 17:20, source 7a5e2b0, digest, bundle, flags r14, prod config r9, window and receipt DR-0413; what, how[1], gate and mon carry the same, so plan §2 row 33 shows it (refuter's BETTER; #130 was taken, #128 is unused).",
  "F9: refuter's BETTER: 'from the production tag' kept everywhere; BRANCHES.hotfix defines it once as the final tag whose SHA equals the live deployment receipt's source SHA, the required status checking tag = receipt = release tip; step 33 gate and what check v1.8.0 = d410c9e = receipt DR-0412 = release tip. Parts (a) receipt at step 31 and (b) source SHA at step 30 are prod-auth A11's edits (see overlaps).",
  "N8: refuter's BETTER: BRANCHES.hotfix (generic) and WHATIF 'Production breaks' (sample, as its own how line after how[0]) say a rollback writes its own receipt; the v1.8 defect is fixed on release/1.8 as a new candidate; a defect in the live v1.7.2 goes to release/1.7 or patch/1.7.2 (v1.7.3-rc.N), tested against schema 0042.",
  "R9: merged with F9's BETTER: no live:'#132' git field and 'from the production tag' kept; the step 33 what and the WHATIF hotfix line name the live receipt as what the tag must equal.",
  "N6: step 29 rc.st.pre, env.pre and what state the rehearsal's inputs (bundle 0042 unchanged, start schema 0041 = production's, the step 28 backup and restore path) with no run number, per A10's refuter (#124 is the regression run).",
  "R5: the same single rehearsal edit as N6; the business journey is A10's equivalence record.",
  "NOTES 1 (verifier): ENVS.prod out no longer says the final tag is applied at close: the tag and the receipt at the release, the release closed after the health window, a rollback with its own receipt.",
  "Plan: no plan pair; §2 step rows and What-if cards and §6's branch and environment tables are generated from data.js; §16 rows 741-743 are the debate record of past versions and are left as written (A11's refuter).",
]

# prod-auth-hotfix: N5, N8, G7, R6, R9, F8, F9, M6
REPS = {
  "data.js": [
    # R6: the UAT room's label (also drawn in plan section 1 and as the 3D label) names who signs
    (r'''{id:"uat",t:"UAT",sub:"the business signs"''',
     r'''{id:"uat",t:"UAT",sub:"business owner signs"'''),
    # G7/N5/F8: the production room's gate binds flag set and prod config, and the connection's own check
    (r'''all for this digest and configuration revision. Only the lead's identity can run the production stage."}''',
     r'''all for this digest, flag set and production configuration revision; the production service connection's own check deploys only a run whose manifest matches the change record. Only the lead's identity can run the production stage."}'''),
    # F9: the patch ref may carry tags
    (r'''from:"release/X.Y",into:"SIT · QA · UAT · pre-production · GRC · production"}''',
     r'''from:"release/X.Y or patch/X.Y.Z",into:"SIT · QA · UAT · pre-production · GRC · production"}'''),
    # N8/F9/R9: the hotfix base is the final tag's shipped SHA, required at completion; the patch ref is governed and builds
    (r'''The PR targets release/X.Y only when its tip equals the SHA the production change record names; otherwise a protected patch branch is cut from that SHA, the PR merges there and that result is promoted (the deputy reviews when the lead wrote it).''',
     r'''The PR targets release/X.Y only when its tip equals the shipped SHA of the final tag vX.Y.Z (a protected tag), required by a status at PR completion; otherwise patch/X.Y.Z, cut from that SHA with release/X.Y's branch policies, takes the PR, and its vX.Y.Z+1-rc.N tags trigger the one build (the deputy reviews when the lead wrote it).'''),
    # N5/M6: step 27, the business acceptance names the flag set UAT ran
    (r'''"The business acceptance names the stories, the users, the RC and the digest."]''',
     r'''"The business acceptance names the stories, the users, the RC, the digest and the flag set UAT ran (flags r14)."]'''),
    # M6: step 29, the UAT re-attestation keeps the same flag set
    (r'''uat:"re-attested by the business owner (logging package only; QA #126 green)"''',
     r'''uat:"re-attested by the business owner (logging package only; flags r14 unchanged; QA #126 green)"'''),
    # F8/N5: step 30 rc badge, two values and a bounded, time-zoned window
    (r'''rc:{st:{prod:"authorized · CR-0412 · window Thu 20:00"}},''',
     r'''rc:{st:{prod:"authorized · CR-0412 · flags r14 · prod config r9 · window Thu 20:00-21:00 UTC+3"}},'''),
    # N5/M6: step 30 what, the flag set and the production configuration as two values
    (r'''the artifact digest sha256:5be2…, the configuration and flag revision production will run, the five''',
     r'''the artifact digest sha256:5be2…, the flag set the business owner accepted (flags r14) and the production configuration revision (prod config r9) as two separate values, the five'''),
    # F8: step 30 what, the window with its end and time zone
    (r'''GRC attestation), the deployment window, the on-call developer''',
     r'''GRC attestation), the deployment window Thu 20:00-21:00 UTC+3, the on-call developer'''),
    # N5/F8: step 30 how[0]
    (r'''"change-record: digest, configuration and flag revision, the five attestations, window, rollback, on-call;''',
     r'''"change-record: digest, flags r14 and prod config r9, the five attestations, the window with its end and time zone, rollback, on-call;'''),
    # N5/F8: step 30 gate
    (r'''recorded with its five attestations and the configuration revision.",''',
     r'''recorded with its five attestations, flags r14, prod config r9 and the window Thu 20:00-21:00 UTC+3.",'''),
    # F8: step 30 monitors
    (r'''mon:{pm:["CR-0412 recorded","digest 5be2… · Thu 20:00"],lead:["production authorized","execute Thu 20:00"]}}''',
     r'''mon:{pm:["CR-0412 recorded","5be2… · Thu 20:00-21:00 UTC+3"],lead:["production authorized","execute Thu 20:00-21:00"]}}'''),
    # N5/G7/F8/M6: step 31 how[0], the check on the connection, only the pipeline uses it
    (r'''"The production environment's check, configured on the environment and not in the candidate's YAML, compares the change record (digest, configuration and flag revision, the five attestations, the window) with what the stage will deploy and refuses a missing, mismatched or expired item; only the release pipeline and the lead may use the production service connection."''',
     r'''"The required check and the trusted deployment template sit on the production service connection and on the environment, outside the candidate's YAML; only the release pipeline may use the connection. The check compares CR-0412 (the approvals, digest sha256:5be2…, flags r14, prod config r9, the target, the window Thu 20:00-21:00 UTC+3) with the run's manifest and refuses a missing, mismatched or expired item."'''),
    # N5: step 31 gate carries the check in one line, so plan section 2 shows it
    (r'''gate:"Deployed digest equals the authorized one; migration gate green; smoke green; v1.8.0 on d410c9e.",''',
     r'''gate:"The production connection's check passed: the run's digest, flags r14 and prod config r9 equal CR-0412's, inside its window; migration gate green; smoke green; v1.8.0 on d410c9e.",'''),
    # N8/R9/F9: step 33 what
    (r'''release/1.8's tip d410c9e equals the SHA CR-0412 names, so the PR targets it (a moved tip would mean a protected patch branch from that SHA).''',
     r'''release/1.8's tip d410c9e equals v1.8.0's shipped SHA, so the PR targets it, and a required status checks that again at PR 61's completion (a moved tip would mean patch/1.8.0 from that SHA).'''),
    # F8: step 33 how[1], the emergency path passes the same check
    (r'''a change record CR-0413; the migration gate runs as always (nothing to apply)."''',
     r'''a change record CR-0413, which passes the same production connection check; the migration gate runs as always (nothing to apply)."'''),
    # N8/R9: step 33 gate
    (r'''gate:"release/1.8 tip = d410c9e = the SHA CR-0412 names, checked before PR 61;''',
     r'''gate:"release/1.8 tip = d410c9e = v1.8.0's shipped SHA, required at PR 61's completion;'''),
    # N8/F9: WHATIF "Production breaks after the release" how[1]
    (r'''the PR targets release/X.Y only when its tip equals the SHA the change record names, else a protected patch branch from that SHA;''',
     r'''the PR targets release/X.Y only when its tip equals the final tag's shipped SHA, required at PR completion, else patch/X.Y.Z from that SHA with release/X.Y's policies;'''),
  ],
  "app.js": [],
  "shell.html": [],
  "plan": [],
}
NOTES = [
  "N5: step 27 how[3] names 'flags r14'; step 30 rc/what/how[0]/gate name flags r14 and 'prod config r9' as two values; step 31 how[0] puts the required check and trusted template on the production service connection and the environment, comparing CR-0412 with the run's manifest; step 31 gate carries the check in one line (plan section 2 mirrors it from data). Refuter's BETTER, not 'cfg r14' for both environments.",
  "N8: BRANCHES.hotfix, step 33 what and gate, and WHATIF 'Production breaks after the release' how[1] read the base from v1.8.0's shipped SHA (the final tag), required by a status at PR completion; no deployment record id added (refuter: DEP-131 collides with #131 and a live-deployment base breaks the rollback case).",
  "G7: ROOMS.prod gate: 'all for this digest, flag set and production configuration revision; the production service connection's own check deploys only a run whose manifest matches the change record' (merged with N5 and F8 into one sentence); the rc.3 UAT re-attestation on the diff is not treated as a defect.",
  "R6: ROOMS.uat sub 'the business signs' -> 'business owner signs' (the business owner signs now that there is no PO; 20 characters fits the 130 px box of plan section 1, generated from data, and the 3D label); binding as N5. No plan edit (section 1 is generated).",
  "R9: refuter's BETTER: step 33 stays in Play (the plan's lede declares the hotfix); only the base rule changes, as N8. No app.js opt/toggle, no retitle (the incident-as-opt-in wording is health-incident's M7).",
  "F8: step 31 how[0] drops 'and the lead' from the connection's users (only the release pipeline); window 'Thu 20:00-21:00 UTC+3' in step 30 rc, what, how[0], gate and monitors; step 33 how[1]: CR-0413 passes the same production connection check. The lead's 'runs the production stage under their own identity' kept everywhere (it means queuing).",
  "F9: BRANCHES.hotfix: patch/X.Y.Z cut from the shipped SHA with release/X.Y's branch policies takes the PR and its vX.Y.Z+1-rc.N tags trigger the one build; BRANCHES.tag from 'release/X.Y or patch/X.Y.Z'; the alias wording of BRANCHES.release left as it is.",
  "M6: only the missing half: step 27 acceptance and step 29 rc.st.uat re-attestation name flags r14; CR-0412 names flags r14 and prod config r9 separately; the step 31 connection check compares digest, flags r14 and prod config r9 with the run's manifest.",
]

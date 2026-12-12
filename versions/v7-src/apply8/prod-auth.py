# prod-auth: A11 F8 N5 M6 G7 R6 Q6
REPS = {
  "data.js": [
    # ROOMS.prod what (A11, Q6; NOTES: the record names more than digest, window and rollback)
    (r'''released by the lead through the pipeline after the change record names its digest, its window and its rollback plan.''',
     r'''released by the lead through the pipeline after the change record names its source SHA, digest, migration bundle, flags, production configuration, dated window and rollback plan; the run leaves one deployment receipt of what went live.'''),
    # ROOMS.prod gate (M6, G7, F8, N5)
    (r'''all for this digest, flag set and production configuration revision; the production service connection's own check deploys only a run whose manifest matches the change record. Only''',
     r'''all for this digest and flag set, each written under its signer's own identity, with the production configuration revision and its recorded diff from pre-production; the production service connection's own check deploys only a run whose manifest matches the change record, and its trusted template reads every deploy input from that manifest. Only'''),
    # PEOPLE.lead (NOTES)
    (r'''Runs the production stage under their own identity only after the change record names this digest, its window and its rollback plan;''',
     r'''Runs the production stage under their own identity only after the change record names this source SHA, digest, bundle, flags, configuration, dated window and rollback plan;'''),
    # PEOPLE.pm (NOTES: the same list where the PM records it)
    (r'''Records the change authorization before a production release: the artifact digest, the five attestations (SIT record, QA clearance, business acceptance, pre-production run, GRC), the deployment window and the rollback plan, on the release item;''',
     r'''Records the change authorization before a production release: the source SHA, the artifact digest, the migration bundle, the flag set and the production configuration revision, the five attestations (SIT record, QA clearance, business acceptance, pre-production run, GRC), the dated deployment window and the rollback plan, on the release item, read-only once recorded;'''),
    # SKILLS factory-azdo change-record (NOTES)
    (r'''change-record — the change authorization: digest, attestations, window, rollback''',
     r'''change-record — the change authorization: source SHA, digest, bundle, flags, config, attestations, dated window, rollback'''),
    # ENVS.prod src (Q6, N5)
    (r'''src:"the authorized artifact: the digest the change record names"''',
     r'''src:"the authorized artifact: the run's manifest the change record names (source SHA, digest, bundle, flags, configuration); the run writes the deployment receipt"'''),
    # Step 28 rollback-plan (Q6 better: v1.7.2's receipt)
    (r'''rollback-plan: redeploy the known-good manifest, v1.7.2 (sha256:9d0b…) with the configuration and flag revision its change record named, 6 minutes''',
     r'''rollback-plan: redeploy the known-good manifest v1.7.2's deployment receipt records (sha256:9d0b…, its bundle, flag and configuration revision), 6 minutes'''),
    # Step 29 rc.st.pre (M6 better: the pre-production configuration revision on step 29)
    (r'''pre:"rerun on rc.3 · regression #127 1,212 ✓ · P95 1.6 s · ''',
     r'''pre:"rerun on rc.3 · regression #127 1,212 ✓ · P95 1.6 s · config r9-pre (prod-shaped) · '''),
    # Step 29 env.pre (M6 better)
    (r'''"regression #127 ✓ · perf ✓ · DAST #77 ✓",''',
     r'''"regression #127 ✓ · perf ✓ · DAST #77 ✓","config r9-pre (prod-shaped) · flags r14",'''),
    # Step 30 rc.st.prod (A11 better: source SHA, the window in the model's calendar with UTC)
    (r'''prod:"authorized · CR-0412 · flags r14 · prod config r9 · window Thu 20:00-21:00 UTC+3"''',
     r'''prod:"authorized · CR-0412 · source d410c9e (build #207) · flags r14 · prod config r9 · window Sprint 08 day 10 (Thu) 17:00-18:00 UTC"'''),
    # Step 30 what, part 1 (A11: source SHA)
    (r'''the migration bundle 0042 sha256:71aa… production will apply, the artifact digest sha256:5be2…,''',
     r'''the source SHA d410c9e that release build #207 built, the migration bundle 0042 sha256:71aa… production will apply, the artifact digest sha256:5be2…,'''),
    # Step 30 what, part 2 (A11 window; M6 read-only)
    (r'''GRC attestation), the deployment window Thu 20:00-21:00 UTC+3, the on-call developer and the rollback plan;''',
     r'''GRC attestation), the deployment window Sprint 08 day 10 (Thu) 17:00-18:00 UTC (20:00-21:00 UTC+3), the on-call developer and the rollback plan; once recorded, CR-0412 is read-only;'''),
    # Step 30 how[0] + two new items (A11, M6 better, G7)
    (r'''"change-record: digest, flags r14 and prod config r9, the five attestations, the window with its end and time zone, rollback, on-call; the migration bundle digest beside the app digest; a missing or mismatched item refuses the record."''',
     r'''"change-record: source d410c9e, digest, flags r14 and prod config r9, the five attestations, the window with its sprint day, its end and UTC, rollback, on-call; the migration bundle digest beside the app digest; a missing or mismatched item refuses the record.","prod config r9 is recorded with its diff from config r9-pre, the configuration pre-production #127 ran: only environment values (endpoints, sizes, secret references) may differ, and a behavioural key in the diff refuses the record.","Each attestation is written on the release item by its signer's own identity in the named role; the check refuses one written by another identity. CR-0412 and its manifest are read-only once recorded; a change is a new record."'''),
    # Step 30 gate (A11, M6)
    (r'''recorded with its five attestations, flags r14, prod config r9 and the window Thu 20:00-21:00 UTC+3."''',
     r'''recorded with source d410c9e, its five attestations, flags r14, prod config r9 and its diff from config r9-pre, and the window Sprint 08 day 10 17:00-18:00 UTC (20:00-21:00 UTC+3); read-only from then on."'''),
    # Step 30 mon (A11 window; lines of at most 48 characters)
    (r'''mon:{pm:["CR-0412 recorded","5be2… · Thu 20:00-21:00 UTC+3"],lead:["production authorized","execute Thu 20:00-21:00"]}''',
     r'''mon:{pm:["CR-0412 recorded · read-only","d410c9e · 5be2… · 71aa…","day 10 17:00-18:00 UTC"],lead:["production authorized","execute day 10 17:00-18:00 UTC"]}'''),
    # Step 31 env.prod (R6: flags and config applied; A11/Q6: the receipt; 20:12 given its offset)
    (r'''"data check ✓ · smoke ✓","released 20:12 · watching"]''',
     r'''"data check ✓ · smoke ✓","flags r14 · prod config r9 applied","released 20:12 UTC+3 · watching","receipt DR-0412 · 17:12 UTC"]'''),
    # Step 31 what (N5 manifest defined once, R6 flags and config applied, A11 receipt)
    (r'''The pipeline deploys the digest the change record names, applies the expand-only migration under the pipeline identity through the migration gate, and runs the smoke.''',
     r'''The pipeline reads only the run's manifest (source d410c9e, sha256:5be2…, bundle sha256:71aa…, flags r14, prod config r9, target prod), fixed when the run is queued and read-only to the stage: it deploys that digest, applies bundle 0042's expand-only migration under the pipeline identity through the migration gate, sets flags r14 and prod config r9, runs the smoke and writes the deployment receipt DR-0412 once on the release item.'''),
    # Step 31 how[0] (A11/F8 bundle, F8/N5 no free parameter, M6 identity) + the receipt item (A11, Q6)
    (r'''The check compares CR-0412 (the approvals, digest sha256:5be2…, flags r14, prod config r9, the target, the window Thu 20:00-21:00 UTC+3) with the run's manifest and refuses a missing, mismatched or expired item."''',
     r'''The check compares CR-0412 (the approvals, each by its signer's own identity, source d410c9e, digest sha256:5be2…, bundle sha256:71aa…, flags r14, prod config r9, the target, the window Sprint 08 day 10 17:00-18:00 UTC) with the run's manifest and refuses a missing, mismatched or expired item. The trusted template takes no free parameter: the deploy, the migration gate and the flag and config apply read the digest, bundle, flags and config only from that checked manifest.","Deployment receipt DR-0412, written once by the run and never edited: run, target prod, source d410c9e, sha256:5be2…, bundle sha256:71aa…, flags r14, prod config r9, deployed 17:12 UTC. The receipt, not the change record, is the record of what is live."'''),
    # Step 31 gate (A11, F8)
    (r'''the run's digest, flags r14 and prod config r9 equal CR-0412's, inside its window;''',
     r'''the run's source d410c9e, digest, bundle sha256:71aa…, flags r14 and prod config r9 equal CR-0412's, inside its window; receipt DR-0412 written;'''),
    # Step 31 out (A11, Q6)
    (r'''out:"v1.8.0 in production",''',
     r'''out:"v1.8.0 in production; deployment receipt DR-0412 on the release item",'''),
    # Step 31 mon.lead (A11)
    (r'''mon:{lead:["release v1.8.0 live","smoke green · watching"]''',
     r'''mon:{lead:["release v1.8.0 live","receipt DR-0412 · 17:12 UTC","smoke green · watching"]'''),
    # Step 32 rollback branch (Q6 better)
    (r'''redeploy v1.7.2, the expansion stays''',
     r'''redeploy v1.7.2 from its deployment receipt, the expansion stays'''),
  ],
  "app.js": [],
  "shell.html": [],
  "plan": [
    # §10 rules: the release's Done (Q6: the receipt is part of the release's Done)
    (r'''The release has its own Done: the change record closed after the health window.''',
     r'''The release has its own Done: the deployment receipt written by the production run and the change record closed after the health window.'''),
  ],
}
NOTES = [
  "A11: refuter's BETTER applied: step 31 how[0] and gate compare bundle sha256:71aa… and source d410c9e; step 30 rc.st.prod, what, how[0], gate and mon name source d410c9e (build #207) and the window 'Sprint 08 day 10 (Thu) 17:00-18:00 UTC (20:00-21:00 UTC+3)' with no imported calendar date; step 31 out, a new how item, env.prod and mon.lead carry receipt DR-0412 (run, target, source, digest, bundle, flags r14, prod config r9, deployed 17:12 UTC); §16 rows 6 and 7 left as written (now true: CR-0412 names the source SHA); §2 rows regenerate from STEPS; hotfix base (step 33, BRANCHES) left to A12/F9.",
  "F8: step 31 how[0] adds the bundle to the compared list and 'The trusted template takes no free parameter: … only from that checked manifest'; gate compares the bundle; ROOMS.prod gate adds 'its trusted template reads every deploy input from that manifest'. Merged with A11's bundle edit, applied once.",
  "N5: step 31 what defines the run's manifest once (source, digest, bundle, flags r14, prod config r9, target prod; fixed when queued, read-only to the stage) and says the pipeline reads only it; the no-free-parameter sentence is F8's, shared; ENVS.prod src names the manifest.",
  "M6: refuter's BETTER applied: step 30 how gains the prod config r9 diff from config r9-pre (only environment values may differ; a behavioural key refuses the record) and the signer-identity and read-only sentences; config r9-pre goes on step 29 rc.st.pre and env.pre (not step 28); ROOMS.prod gate reworded to 'this digest and flag set, each written under its signer's own identity, with the production configuration revision and its recorded diff from pre-production'; step 31 check compares the approvals 'each by its signer's own identity'.",
  "G7: covered by M6's step 30 diff sentence, the step 29 config r9-pre lines and the ROOMS.prod gate rewording; no other change.",
  "R6: step 31 what now sets flags r14 and prod config r9 from the checked manifest; env.prod adds 'flags r14 · prod config r9 applied' (34 characters). §2 row 31 follows by regeneration.",
  "Q6: refuter's BETTER applied: receipt DR-0412 as A11 gives it, no imported date; step 28 rollback-plan and step 32's rollback branch point at v1.7.2's deployment receipt; step 32's decision record unchanged; plan §10 (rules) 'its own Done' adds the receipt.",
  "NOTES of the verifier resolved: SKILLS change-record, ROOMS.prod what, PEOPLE.lead and PEOPLE.pm now list source SHA, digest, bundle, flags, config, dated window and rollback; ROOMS.prod gate no longer claims the attestations named the production configuration; env.prod gives 20:12 its offset and the receipt the UTC time 17:12.",
]

REPS = {
  "data.js": [
    # N4/F12: the devops component's what
    (r'''Pipelines validates every PR, builds one artifact per tag and deploys that artifact''',
     r'''Pipelines validates every PR, builds one artifact per rc tag (a final tag is an alias on the shipped SHA and never builds) and deploys that artifact'''),
    # N4/F12: TOOLS Pipelines (feeds the plan's section 1 chip)
    (r'''one artifact and SBOM per tag, a deployment stage per environment''',
     r'''one artifact and SBOM per rc tag (a final tag is an alias and never builds), a deployment stage per environment'''),
    # N4/F12: BRANCHES.tag (feeds the plan's section 6 branch table)
    (r'''an approval given for one digest is void for the next."''',
     r'''an approval given for one digest is void for the next. Only the lead may create v* tags (the repository's tag permission on release/X.Y and patch/X.Y.Z); the release pipeline's trigger admits only vX.Y-rc.N and vX.Y.Z-rc.N on a protected release or patch ref, and a final tag starts no run. Each build records its source SHA, run number, app digest, migration bundle digest and SBOM."'''),
    # G5/R8/M4: step 16, Test deployment #112
    (r'''env:{test:["sprint/07 @ c2d81f5","migration 0042 applied · smoke green"]}''',
     r'''env:{test:["sprint/07 @ c2d81f5","gate: bundle 0042 · 0041→0042 applied","data check ✓ · smoke ✓"]}'''),
    # G5/R8/M4: step 19, Test deployments #118 and #119
    (r'''env:{test:["sprint/07 @ 9a04be3","deployed · migration 0042 · smoke green"]}''',
     r'''env:{test:["sprint/07 @ 9a04be3","#118, #119 · gate: bundle 0042","schema 0042 no-op · data ✓ · smoke ✓ (each)"]}'''),
    # G5/R8/M4: step 21, Test deployment #121 (the old line was 52 characters)
    (r'''"redeployed · migration gate: no change · smoke green"]}''',
     r'''"#121 · gate: bundle 0042 · 0042 no-op","data check ✓ · smoke ✓"]}'''),
    # N4/F12: step 23, the immutable build record of rc.1
    (r'''cit:"v1.8-rc.1 built once: digest sha256:3c9f… · SBOM · migration bundle 0042 (sha256:71aa…) · deployed to SIT/QA",''',
     r'''cit:"v1.8-rc.1 built once from 1f6c2d8 by release build #201: app sha256:3c9f… · bundle 0042 sha256:71aa… · SBOM · deployed to SIT/QA",'''),
    # G5/R8/M4: step 23, rc.1 on SIT/QA
    (r'''env:{qa:["v1.8-rc.1 · sha256:3c9f…","deployed · migration gate green"]}''',
     r'''env:{qa:["v1.8-rc.1 · sha256:3c9f…","gate: bundle 0042 sha256:71aa…","schema 0041→0042 applied","data check ✓ · smoke ✓"]}'''),
    # N4/F12/N6: step 26, the immutable build record of rc.2 (bundle digest recorded as built)
    (r'''v1.8-rc.2 built: sha256:a71e…''',
     r'''v1.8-rc.2 built from b77d2a1 by release build #204: app sha256:a71e… · bundle 0042 sha256:71aa… · SBOM'''),
    # F10: step 26, rc.2's Test badge is lineage, not a pass
    (r'''prev:"v1.8-rc.1 superseded",st:{test:"passed (sprint build e02f6b3, same tree as 1f6c2d8)"''',
     r'''prev:"v1.8-rc.1 superseded",st:{test:"not applicable (release-line fix; Sprint 07 proof e02f6b3 = rc.1's tree)"'''),
    # G5/R8/M4: step 26, rc.2 on QA (the old line was 74 characters)
    (r'''"deployed · migration gate: schema 0042, nothing to apply · SIT rerun green"]}''',
     r'''"gate: bundle 0042 sha256:71aa…","schema 0042 no-op · data ✓ · smoke ✓","SIT rerun green"]}'''),
    # N6: step 27, the configuration revision UAT accepted
    (r'''uat:"signed by the business owner"}}''',
     r'''uat:"signed by the business owner · flags r14"}}'''),
    # G5/R8/M4 + N6: step 27, rc.2 on UAT (the old line was 55 characters)
    (r'''"deployed · migration gate green · UAT: 2 users · signed"]''',
     r'''"gate: bundle 0042 sha256:71aa…","schema 0041→0042 applied","data ✓ · smoke ✓ · flags r14","UAT: 2 users · signed"]'''),
    # G5/R8/M4: step 28, rc.2 on pre-production
    (r'''env:{pre:["v1.8-rc.2 · sha256:a71e…","regression 1,212 ✓ · P95 1.6 s · rehearsal ✓"]}''',
     r'''env:{pre:["v1.8-rc.2 · sha256:a71e…","gate: bundle 0042 sha256:71aa…","schema 0041→0042 applied","data check ✓ · smoke ✓","regression 1,212 ✓ · P95 1.6 s","rehearsal ✓ (failure, restore, data)"]}'''),
    # N4/F12/N6: step 29, the immutable build record of rc.3
    (r'''cit:"rc.3 built: sha256:5be2… · re-scan clean''',
     r'''cit:"rc.3 built from d410c9e by release build #207: app sha256:5be2… · bundle 0042 sha256:71aa… (unchanged) · SBOM · re-scan clean'''),
    # F10 + N6: step 29, rc.3's Test and SIT badges (rc.st.uat is left to prod-auth-hotfix, which adds flags r14 there)
    (r'''superseded",st:{test:"passed (sprint build e02f6b3, same tree as 1f6c2d8)",sit:"re-attested (no flow change)"''',
     r'''superseded",st:{test:"not applicable (release-line fix; Sprint 07 proof e02f6b3 = rc.1's tree)",sit:"re-attested (no flow change) · contract tests + cross-service suite rerun on sha256:5be2… · passed"'''),
    # N6: step 29, rc.3's pre-production badge shows the bundle that carries the rehearsal over
    (r'''rehearsal re-attested (same migration bundle)"''',
     r'''rehearsal re-attested (bundle 0042 sha256:71aa… unchanged)"'''),
    # G5/R8/M4 + R5 + N6: step 29, rc.3 on QA and pre-production #131, and UAT's re-attestation (old lines 79, 85 and 45 characters)
    (r'''env:{qa:["v1.8-rc.3 · sha256:5be2…","deployed · migration gate: schema 0042, no-op · regression rerun #126 · cleared"],pre:["v1.8-rc.3 · sha256:5be2…","deployment #131 · regression #127 ✓ · perf ✓ · DAST #77 clean · rehearsal re-attested"],uat:["deployed: v1.8-rc.2 · sha256:a71e…","rc.3 re-attested on the diff · not redeployed"]}''',
     r'''env:{qa:["v1.8-rc.3 · sha256:5be2…","gate: bundle 0042 sha256:71aa…","schema 0042 no-op · data ✓ · smoke ✓","SIT rerun ✓ · QA rerun #126 · cleared"],pre:["v1.8-rc.3 · sha256:5be2…","#131 · gate: bundle 0042 sha256:71aa…","schema 0042 no-op · data ✓ · smoke ✓","regression #127 ✓ · perf ✓ · DAST #77 ✓","rehearsal re-attested: bundle unchanged"],uat:["deployed: v1.8-rc.2 · sha256:a71e…","rc.3 re-attested: diff + QA #126 + pre #127","not redeployed · flags r14"]}'''),
    # R5 + N6: step 29 what, the evidence of each re-attestation
    (r'''QA reruns the regression, pre-production reruns the full regression and the performance run and re-attests the rehearsal because the migration bundle is unchanged, and the business owner re-attests the business acceptance on the diff (one logging package; no screen changed).''',
     r'''engineering reruns the contract tests and the cross-service suite (SIT), QA reruns the regression, pre-production reruns the full regression and the performance run and re-attests the rehearsal because the migration bundle sha256:71aa… is unchanged, and the business owner re-attests the business acceptance on the diff (one logging package; no screen changed) and on QA #126 and pre-production #127, both run on sha256:5be2… under flags r14.'''),
    # N4: step 30, the change record names the bundle production will apply (prod-auth-hotfix rewrites the digest/flags/config clause next to it)
    (r'''records the change record on the release item: ''',
     r'''records the change record on the release item: the migration bundle 0042 sha256:71aa… production will apply, '''),
    (r'''a missing or mismatched item refuses the record.''',
     r'''the migration bundle digest beside the app digest; a missing or mismatched item refuses the record.'''),
    (r'''gate:"The change record CR-0412 for sha256:5be2… ''',
     r'''gate:"The change record CR-0412 for sha256:5be2… and bundle sha256:71aa… '''),
    # G5/M4: step 31, v1.8.0 in production
    (r'''env:{prod:["v1.8.0 · sha256:5be2…","released 20:12 · smoke green · watching"]}''',
     r'''env:{prod:["v1.8.0 · sha256:5be2…","gate: bundle 0042 sha256:71aa…","schema 0041→0042 applied (expand)","data check ✓ · smoke ✓","released 20:12 · watching"]}'''),
    # N4/F12: step 33, the immutable build record of the hotfix candidate
    (r'''v1.8.1-rc.1: sha256:c0d4…''',
     r'''v1.8.1-rc.1 built from 7a5e2b0 by release build #211: app sha256:c0d4… · bundle 0042 sha256:71aa… · SBOM'''),
    # G5/R8/M4: step 33, the hotfix's production, QA, UAT and pre-production deployments
    (r'''prod:["v1.8.1 · sha256:c0d4…","migration gate: schema 0042, no change · ''',
     r'''prod:["v1.8.1 · sha256:c0d4…","gate: bundle 0042 sha256:71aa…","schema 0042 no-op · data check ✓","'''),
    (r'''qa:["v1.8.1-rc.1 · sha256:c0d4…","regression selection #129''',
     r'''qa:["v1.8.1-rc.1 · sha256:c0d4…","gate: bundle 0042 sha256:71aa…","schema 0042 no-op · data ✓ · smoke ✓","regression selection #129'''),
    (r'''uat:["v1.8.1-rc.1 · sha256:c0d4…","the fix only''',
     r'''uat:["v1.8.1-rc.1 · sha256:c0d4…","gate: bundle 0042 sha256:71aa…","schema 0042 no-op · data ✓ · smoke ✓","the fix only'''),
    (r'''"smoke ✓ · migration gate: no change"]}''',
     r'''"gate: bundle 0042 sha256:71aa…","schema 0042 no-op · data ✓ · smoke ✓"]}'''),
    # M4: WHATIF "A migration fails on an environment", restore versus app rollback
    (r'''"The gate checked the backup and restore readiness before applying; the restore runs; the data check decides."''',
     r'''"The gate checked the backup and restore readiness before applying. A restore is a recorded decision of the lead (in production the on-call developer recommends) that names the writes it discards; it is never the app rollback, which redeploys the previous digest and keeps the expansion. The data check confirms the restore."'''),
  ],
  "app.js": [
    # N4/F12: the CI label's sub
    (r'''sub:"validate every PR · one artifact per tag"});''',
     r'''sub:"validate every PR · one artifact per rc tag"});'''),
    # N4/F12: the Pipelines panel
    (r'''build one artifact with its SBOM per tag, and deploy''',
     r'''build one artifact with its SBOM per rc tag (a final tag is an alias on the shipped SHA and never builds; only the lead creates tags), and deploy'''),
    # N4/F12: the CI label's fallback when a step has no cit
    (r'''cis.textContent=st.cit||"validate every PR · one artifact per tag";''',
     r'''cis.textContent=st.cit||"validate every PR · one artifact per rc tag";'''),
  ],
  "shell.html": [],
  "plan": [],
}

NOTES = [
  "N4: 'per tag' becomes 'per rc tag; a final tag is an alias and never builds' at data.js devops what and TOOLS Pipelines (so plan section 1's Pipelines chip), app.js def('ci') sub, the Pipelines panel and the CI label fallback; BRANCHES.tag (so plan section 6's table row) adds who may create tags, the rc-only trigger on a protected release or patch ref, and the build record; steps 23, 26, 29 and 33 cit carry source SHA, release build #201/#204/#207/#211, app digest, bundle 0042 sha256:71aa… and SBOM (shown on the Pipelines label); step 30 what, how and gate name the bundle sha256:71aa… (inserted beside, not inside, prod-auth-hotfix's flags/config edits). Plan debate-record Round 5 row left as history (refuter).",
  "F12: merged with N4 (same edits, refuter's BETTER): the final tags v1.8.0 and v1.8.1 are aliases that start no run; tag creation and builder admission stated in BRANCHES.tag.",
  "N6: step 29 rc.st.sit names its own rerun (contract tests + cross-service suite on sha256:5be2…, engineering not QA); rc.st.pre and the env line show bundle 0042 sha256:71aa… unchanged, recorded first in the cits of steps 26 and 29; the flag set UAT accepted, flags r14 (prod-auth-hotfix's name for it), is on step 27 rc.st.uat and env.uat, step 29 env.uat and step 29 what; step 29 rc.st.uat and step 30's flags are left to prod-auth-hotfix, which writes flags r14 there.",
  "G5: every DB-bearing env line (steps 16, 19, 21, 23, 26, 27, 28, 29 qa and pre #131, 31, 33 prod, qa, uat, pre) gets the gate record as separate entries of 48 characters or fewer (bundle, schema before→after or no-op, data check, smoke), each rc's bundle digest taken from its own build cit; the lines that were over 48 characters at steps 21, 26, 27 and 29 are shortened.",
  "R8: covered by the G5 entries on the replacement and shared pre-prod deployments (steps 26 qa, 27 uat, 28 pre, 29 qa and pre #131, 33 qa and uat).",
  "R5: step 29 what says the business owner re-attests on the diff and on QA #126 and pre-production #127 run on sha256:5be2…; the UAT env line says 'rc.3 re-attested: diff + QA #126 + pre #127'; rc.st.uat already cites QA #126 and is left to prod-auth-hotfix.",
  "F10: steps 26 and 29 rc.st.test become 'not applicable (release-line fix; Sprint 07 proof e02f6b3 = rc.1's tree)', so stClass paints them pending-grey, not a green pass; only rc.1 keeps the Test pass.",
  "M4: recording part as G5; WHATIF 'A migration fails on an environment' how[0] now says a restore is a recorded decision of the lead (the on-call developer recommends in production) naming the writes it discards, never the app rollback that redeploys the previous digest and keeps the expansion.",
]

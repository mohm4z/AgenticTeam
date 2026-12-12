# plan-fidelity: claims N20, F18. Plain literals only; nothing runs on import.

REPS = {
  "data.js": [
    # F18 (1): the UAT room's label says who records and who signs (shown on the 3D sign and the section 1 SVG)
    (r'''{id:"uat",t:"UAT",sub:"the business signs",''',
     r'''{id:"uat",t:"UAT",sub:"users record · business owner signs",'''),
    # F18 (2): the PM card names the five attestations of step 30
    (r'''the attestations (QA clearance, business acceptance, GRC), the deployment window''',
     r'''the five attestations (SIT record, QA clearance, business acceptance, pre-production run, GRC), the deployment window'''),
    # F18 (2): the FAQ names the same five
    (r'''["Who may release to production?","Nobody alone: QA clearance, the business owner's business acceptance and the GRC attestation for the same digest,''',
     r'''["Who may release to production?","Nobody alone: the SIT record, QA clearance, the business owner's business acceptance, the pre-production run and the GRC attestation for the same digest,'''),
    # F18 (2): the release item collects the same five (step 22's how)
    (r'''"The release item AB#1250 collects the SIT record, the QA clearance, the business acceptance, the GRC attestation and the change record."''',
     r'''"The release item AB#1250 collects the SIT record, the QA clearance, the business acceptance, the pre-production run, the GRC attestation and the change record."'''),
    # F18 (4): the delegate is a role, not Developer 5 (section 8 is generated from this)
    (r'''who:"Team Lead · Developer 5 · release-assistant"''',
     r'''who:"Team Lead · the platform delegate · release-assistant"'''),
    # N20: the named four-developer assignment, on Developer 5's card
    (r'''PEOPLE.d5.role+=" Developer 5 is the platform delegate: deploys and resets the Test environment for the lead and keeps the pipeline definitions.";''',
     r'''PEOPLE.d5.role+=" Developer 5 is the platform delegate in this five-PC sample: deploys and resets the Test environment for the lead and keeps the pipeline definitions. With four developers, Developer 4 is the delegate and runs the Returns lane alone (the API, then the job), and Developer 1 stays the deputy merger.";'''),
  ],
  "app.js": [
    # F18 (2) + the removed PO: the Pipelines panel's approvals list
    (r'''<dt>Approvals</dt><dd>QA clearance: the QA engineer · UAT: the PO's business acceptance · GRC: the officer's attestation · production: the change record, then the lead's identity runs the stage</dd>''',
     r'''<dt>Approvals</dt><dd>SIT: the engineering record · QA clearance: the QA engineer · UAT: the business owner's acceptance on the users' evidence · pre-production: the recorded regression, performance and rehearsal run · GRC: the officer's attestation · production: the change record naming all five for one digest, then the lead's identity runs the stage</dd>'''),
  ],
  "shell.html": [],
  "plan": [
    # F18 (3): section 16, round 6 decisions: rc.3 renewed, not every approval rerun
    (r'''every rc.3 approval redone on its own deployment;''',
     r'''every rc.3 approval renewed for the new digest: QA, the pre-production run and GRC rerun on rc.3's deployments, SIT, UAT and the migration rehearsal re-attested on the diff with a reason;'''),
    # F18 (3), verifier's note: section 16, round 5 decisions read as the current rule
    (r'''the users record, the PO signs the business acceptance, QA and GRC attest,''',
     r'''the users record, the PO signs the business acceptance, QA and GRC attest (now: the business owner signs, there is no product owner, and production needs five attestations with the SIT record and the pre-production run),'''),
    # F18: section 7, the argue's ruling still named the removed PO
    (r'''the lead decides technical questions, and the PO or domain expert decides business ones.''',
     r'''the lead decides technical questions, and the business owner (or the domain contact the BA names) decides business ones.'''),
    # F18: section 10, the constitution's owners still named the removed PO
    (r'''<td>Lead + PO</td>''',
     r'''<td>Lead + BA</td>'''),
    # N20: section 15, the named four-developer assignment before kickoff
    (r'''<li><b>Before kickoff:</b> the deputy merger and the path owners named and tested, and the spend ceilings recorded.</li>''',
     r'''<li><b>Before kickoff:</b> the deputy merger and the path owners named and tested, and the spend ceilings recorded. With four developers: Developer 1 the deputy merger, Developer 4 the platform delegate and the Returns lane alone (the API, then the job); with five, Developer 5 is the delegate.</li>'''),
  ],
}

NOTES = [
  "F18: data.js ROOMS uat sub 'the business signs' -> 'users record · business owner signs' (3D sign and the section 1 SVG).",
  "F18: data.js PEOPLE.pm.does[1], the FAQ 'Who may release to production?' and step 22's release-item how line now name the five attestations of step 30 (SIT record, QA clearance, business acceptance, pre-production run, GRC).",
  "F18: data.js SKILLS factory-release who 'Developer 5' -> 'the platform delegate' (section 8 regenerates from it).",
  "F18: app.js Pipelines panel Approvals: the removed PO replaced by the business owner, SIT and pre-production added, production names all five for one digest.",
  "F18: plan section 16 round-6 decisions: 'every rc.3 approval redone on its own deployment' -> QA, pre-production and GRC rerun on rc.3, SIT, UAT and the rehearsal re-attested on the diff (as step 29 shows).",
  "F18 (verifier's note): plan section 16 round-5 decisions keep their history and add '(now: the business owner signs, ... five attestations ...)'.",
  "F18 (PO removed today): plan section 7 argue ruling 'the PO or domain expert' -> 'the business owner (or the domain contact the BA names)'; section 10 constitution owners 'Lead + PO' -> 'Lead + BA'.",
  "N20: data.js PEOPLE.d5.role names the four-developer assignment (Developer 4 delegate and the Returns lane alone, Developer 1 deputy); plan section 15 'Before kickoff' states it too.",
  "N20 and F18 (5) parts that live only in gen_plan_v6.py templates (section 1, 4, 5 and 6 prose, the section 6 SVG branch list) are given as exact edits in left_open.",
]

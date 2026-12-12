# -*- coding: utf-8 -*-
# health-incident: A13 F11 N13 G8 M7 R16 Q7

REPS = {
  "data.js": [
    # PEOPLE.pm does[2]: lead time marked a local proxy; time to restore runs to the restoration signal
    (r"""merge-to-production lead time (from the merge into sprint/NN to the production deployment), deploy frequency, change-failure rate, time to restore (from detection to the recovery the health window measures, not to the deployment)""",
     r"""merge-to-production lead time (from the merge into sprint/NN to the production deployment; a local proxy, since DORA's change lead time starts at the commit), deploy frequency, change-failure rate, time to restore (from detection to the restoration signal: the end of the first 20 minutes after the fix in which at least 200 calls of the changed flow meet the health thresholds; not to the deployment, not to the keep decision)"""),
    # BRANCHES.hotfix: the incident follows the rollback checkpoint, not the health window
    (r"""after the health checkpoint and the rollback decision""",
     r"""after the rollback checkpoint and its recorded decision"""),
    # step 32 env.prod: the window's span, the three measures as counts, the keep time
    (r""""health window 60 min · 612 cancels: kept"]""",
     r""""window 20:12-21:12 · 612 cancel calls","1 5xx (0.16%) · P95 1.5 s","596/597 accepted → Cancelled (99.8%)","kept 21:12"]"""),
    # step 32 what: the counts behind keep and its time
    (r"""After 60 minutes and 500 cancel calls the rollback decision is recorded as 'keep',""",
     r"""After the 60 minutes, 20:12-21:12, and 612 cancel calls (1 5xx, 597 accepted, 14 refused for shipped orders) the rollback decision is recorded as 'keep' at 21:12,"""),
    # step 32 how: a breach inside the window; a later incident follows step 33
    (r"""A breach opens the rollback checkpoint (step 33's rule: roll back if the rollback plan is faster and loses nothing; redeploy v1.7.2, the expansion stays).""",
     r"""A breach inside the window opens the rollback checkpoint: roll back if the rollback plan is faster and loses nothing (redeploy v1.7.2, the expansion stays); an incident after the release closed follows step 33."""),
    # step 32 mon: whole counts, all three measures, lines of at most 48 characters
    (r"""mon:{d2:["on call: health window","5xx 0.02% over 612 cancels · P95 1.5 s · kept"],lead:["rollback decision: keep","release closed"]""",
     r"""mon:{d2:["on call: health window 20:12-21:12","1/612 cancel calls 5xx (0.16%)","P95 1.5 s · 596/597 → Cancelled","kept 21:12"],lead:["rollback decision: keep 21:12","release closed"]"""),
    # step 33 env.prod: the restoration signal and the keep window on separate short lines
    (r""""smoke green · live 17:45 · its own health window: 5xx 0.03% over 640 cancels, P95 1.4 s · restored 18:05 (measured) · kept"]""",
     r""""smoke green · live 17:45 · restored 18:05","signal 17:45-18:05: 213 calls · 0 5xx","P95 1.4 s · 208/208 accepted → Cancelled","keep window 17:45-18:45: 1/640 5xx (0.16%)","P95 1.4 s · 624/625 → Cancelled · kept 18:45"]"""),
    # step 33 what: a later incident, the rollback checkpoint
    (r"""On day 12 production breaks (the cancel call times out under a traffic spike, detected 14:05): Bug AB#1260. The health checkpoint runs first""",
     r"""On day 12, two days after v1.8.0 was kept, a later incident breaks production (the cancel call times out under a traffic spike, detected 14:05): Bug AB#1260. The rollback checkpoint runs first"""),
    # step 33 what: restoration signal versus keep window
    (r"""live at 17:45, and its health window measures the service restored at 18:05;""",
     r"""live at 17:45; its restoration signal shows the service restored at 18:05, and its own 60-minute window keeps it at 18:45;"""),
    # step 33 how[2]: restoration as its own signal; the keep window separate
    (r"""v1.8.1 gets its own health window. Restoration is the time that window first meets the step 32 thresholds (18:05), never the deployment time (17:45).""",
     r"""v1.8.1 gets its own health window, 17:45-18:45, kept at 18:45 over 640 cancel calls. Restoration is its own signal: the end of the first 20 minutes after the deploy in which at least 200 cancel calls meet the step 32 5xx and P95 thresholds and 99% of the accepted cancels reach Cancelled (17:45-18:05, 213 calls: 18:05), never the deployment time (17:45) nor the keep decision (18:45)."""),
    # step 33 out
    (r"""out:"v1.8.1 live 17:45, restored 18:05 (measured; detected 14:05);""",
     r"""out:"v1.8.1 live 17:45, restored 18:05 by its signal (detected 14:05), kept 18:45;"""),
    # step 33 mon lead
    (r"""mon:{lead:["v1.8.1 live 17:45 · restored 18:05","CR-0413 · PR 62, 63"]""",
     r"""mon:{lead:["v1.8.1 live 17:45 · restored 18:05","kept 18:45 after its own window","CR-0413 · PR 62, 63"]"""),
    # step 34 what: proxy label, deploy frequency's value, the restoration signal
    (r"""merge-to-production lead time (1212: 22 working days from its merge into sprint/07 on day 3 to v1.8.0 on Sprint 08 day 10), deploy frequency, change-failure rate (1 of 2 production deployments, v1.8.0, needed hotfix v1.8.1), time to restore (4 h 00 min: detected 14:05, restored 18:05 as measured by v1.8.1's health window; v1.8.1 live 17:45 is the deployment, not the recovery)""",
     r"""merge-to-production lead time, a local proxy since DORA's change lead time starts at the commit (1212: 22 working days from its merge into sprint/07 on day 3 to v1.8.0 on Sprint 08 day 10), deploy frequency (2 production deployments in Sprint 08), change-failure rate (1 of 2 production deployments, v1.8.0, needed hotfix v1.8.1), time to restore (4 h 00 min: detected 14:05, restored 18:05 by v1.8.1's restoration signal; neither its deployment at 17:45 nor its keep decision at 18:45 is the recovery)"""),
    # step 34 noinc.what
    (r"""merge-to-production lead time (1212: 22 working days from its merge into sprint/07 on day 3 to v1.8.0 on Sprint 08 day 10), deploy frequency, change-failure rate (0 of 1""",
     r"""merge-to-production lead time, a local proxy since DORA's change lead time starts at the commit (1212: 22 working days from its merge into sprint/07 on day 3 to v1.8.0 on Sprint 08 day 10), deploy frequency (1 production deployment in Sprint 08), change-failure rate (0 of 1"""),
    # step 34 how[1]
    (r"""incident detection and the measured restoration;""",
     r"""incident detection and the restoration signal;"""),
    # step 34 mon and noinc.mon: the lead-time figure marked a proxy
    ('"lead time 22 d · CFR 1/2 · MTTR 4h00"',
     '"merge→prod 22 d (proxy) · CFR 1/2 · MTTR 4h00"'),
    ('"lead time 22 d · CFR 0/1 · no incident"',
     '"merge→prod 22 d (proxy) · CFR 0/1 · no incident"'),
    # WHATIF "Production breaks after the release": the rollback checkpoint, not the health window
    ('s:"The health checkpoint, then the hotfix path"',
     's:"The rollback checkpoint, then the hotfix path"'),
    ('"The health window decides first:',
     '"The rollback checkpoint decides first:'),
  ],
  "app.js": [],
  "shell.html": [],
  "plan": [
    # section 2, the step 33 span (a generator literal, not model text)
    ("the incident branch: taken only when the health window fails",
     "the incident branch: a later production incident after the release was kept"),
    # section 13, Measure card
    ("DORA merge-to-production lead time and change-failure rate",
     "merge-to-production lead time (a local proxy for DORA's change lead time, which starts at the commit) and change-failure rate"),
  ],
}

NOTES = [
  "A13: step 32 mon.d2/env.prod/what and step 33 env.prod give whole counts (1/612 = 0.16%, 1/640 = 0.16%) and the third keep measure (596/597, 208/208, 624/625 accepted reach Cancelled), every screen line at most 48 characters; 612-1-597 = 14 refused; step 34 what/noinc.what, PEOPLE.pm does[2] and plan section 13 mark merge-to-production lead time a local proxy (DORA starts at the commit); the section 2 span reads 'a later production incident after the release was kept'.",
  "F11: step 32 how routes a breach inside the window to the rollback checkpoint and an incident after the release closed to step 33; step 33 how/what/out separate the restoration signal (17:45-18:05, 213 calls, 18:05) from v1.8.1's own keep window (17:45-18:45, kept 18:45); refuter's BETTER applied (span changed as a plan pair on the generated page since the generator is outside these files; PEOPLE.pm does[2] and step 33 what reworded).",
  "N13: merged with A13/M7 - step 32 mon.d2 as four short lines (1/612 5xx, P95 1.5 s, 596/597 Cancelled, kept 21:12); step 33 env.prod as five short lines carrying the signal's counts and the keep window's counts.",
  "G8: step 33 how defines restoration as its own signal (first 20 minutes after the deploy with at least 200 cancel calls meeting the 5xx and P95 thresholds and 99% Cancelled), so step 34's 4 h 00 min (14:05 to 18:05) stands; PEOPLE.pm does[2] and step 33 what reworded to the signal, as the refuter asked.",
  "M7: the signal's own counts include the accepted-to-Cancelled result (208/208) as the refuter asked; the keep window and 'kept 18:45' on separate lines of at most 48 characters; step 33 mon.lead adds 'kept 18:45 after its own window'.",
  "R16: proxy words in step 34 what and noinc.what, PEOPLE.pm does[2] and step 34 mon/noinc.mon ('merge→prod 22 d (proxy)'); time to restore names the restoration signal; plan section 13 pair; step 34 how[1] says 'the restoration signal'; deploy frequency gets its value (2 production deployments in Sprint 08, 1 without the incident), from the verifier's NOTES.",
  "Q7: four dated facts kept apart - v1.8.0 kept 21:12 on day 10 (step 32 what, env.prod, mon.d2, mon.lead), the later incident on day 12 'two days after v1.8.0 was kept' with 'The rollback checkpoint runs first', restored 18:05 by its signal, v1.8.1 kept 18:45 by its own window; WHATIF s and how[0] and BRANCHES.hotfix say rollback checkpoint instead of health window/checkpoint.",
]

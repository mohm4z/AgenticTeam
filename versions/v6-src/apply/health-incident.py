# health-incident: N13 G8 R16 F11 M7 -- exact (OLD, NEW) replacements, applied in order per file.
REPS = {
  "data.js": [
    (r"""at the sprint's end: commit-to-production lead time, deploy frequency, change-failure rate, time to restore;""",
     r"""at the sprint's end: merge-to-production lead time (from the merge into sprint/NN to the production deployment), deploy frequency, change-failure rate, time to restore (from detection to the recovery the health window measures, not to the deployment);"""),
    (r"""the health window (error rate, latency, the business flow)""",
     r"""the health window (the 5xx share of the changed calls, their P95, the business flow completed, over a minimum sample within a maximum wait)"""),
    (r"""rollback-plan: redeploy v1.7.2 (sha256:9d0b…), 6 minutes, the expansion stays; orders cancelled under v1.8 stay in the expanded columns and are listed for reconciliation after a rollback;""",
     r"""rollback-plan: redeploy the known-good manifest, v1.7.2 (sha256:9d0b…) with the configuration and flag revision its change record named, 6 minutes, the expansion stays; orders cancelled under v1.8 stay in the expanded columns and are listed for reconciliation after a rollback; their OrderCancelled events already published stand, and the list is matched against the events the warehouse feed received;"""),
    (r"""env:{prod:["v1.8.0 · sha256:5be2…","health window 60 min: kept"]},""",
     r"""env:{prod:["v1.8.0 · sha256:5be2…","health window 60 min · 612 cancels: kept"]},"""),
    (r"""the health window: the error rate, the P95 of the cancel call, the share of cancels that complete. After 60 minutes the rollback decision""",
     r"""the health window: the 5xx share of cancel calls, the P95 of the cancel call, the share of accepted cancels that reach Cancelled. After 60 minutes and 500 cancel calls the rollback decision"""),
    (r"""Keep only if, over at least the window's minimum of cancel calls (the window extends until it is reached), the error rate stays under 0.5%, cancel P95 ≤ 2.0 s (the step 28 budget) and cancels complete; a breach triggers the rollback plan (redeploy v1.7.2; the expansion stays).""",
     r"""Keep only if, over at least 500 cancel calls, the 5xx share of cancel calls stays under 0.5% (a refused cancel of a shipped order is an expected answer, not a 5xx), cancel P95 ≤ 2.0 s (the step 28 budget) and at least 99% of accepted cancels reach Cancelled within 5 minutes. The window runs 60 minutes and extends until 500 calls, at most 4 hours; with no signal at 4 hours the lead records keep-with-watch or rollback and why. A breach opens the rollback checkpoint (step 33's rule: roll back if the rollback plan is faster and loses nothing; redeploy v1.7.2, the expansion stays)."""),
    (r"""mon:{d2:["on call: health window","errors 0.02% · P95 1.5 s · kept"],""",
     r"""mon:{d2:["on call: health window","5xx 0.02% over 612 cancels · P95 1.5 s · kept"],"""),
    (r"""{t:"Two days later production breaks: the hotfix path from the tag",""",
     r"""{t:"If production breaks: the hotfix path from the tag",alt:"incident","""),
    (r"""smoke green · its own health window: kept"]""",
     r"""smoke green · live 17:45 · its own health window: 5xx 0.03% over 640 cancels, P95 1.4 s · restored 18:05 (measured) · kept"]"""),
    (r"""its own change record CR-0413, live at 17:45;""",
     r"""its own change record CR-0413, live at 17:45, and its health window measures the service restored at 18:05;"""),
    (r"""here the checkpoint recorded fix forward, and v1.8.1 gets its own health window.""",
     r"""here the checkpoint recorded fix forward, and v1.8.1 gets its own health window. Restoration is the time that window first meets the step 32 thresholds (18:05), never the deployment time (17:45)."""),
    (r"""out:"v1.8.1 in production (14:05 → 17:45);""",
     r"""out:"v1.8.1 live 17:45, restored 18:05 (measured; detected 14:05);"""),
    (r"""lead:["hotfix v1.8.1 live 17:45",""",
     r"""lead:["v1.8.1 live 17:45 · restored 18:05","""),
    (r"""time to restore (3 h 40 min: detected 14:05, v1.8.1 live 17:45);""",
     r"""time to restore (4 h 00 min: detected 14:05, restored 18:05 as measured by v1.8.1's health window; v1.8.1 live 17:45 is the deployment, not the recovery);"""),
    (r"""merge time, deployment time, incident time;""",
     r"""merge time, deployment time, incident detection and the measured restoration;"""),
    (r"""  mon:{pm:["retro: DORA from telemetry","lead time 22 d · CFR 1/2 · MTTR 3h40"]}}
];""",
     r"""  mon:{pm:["retro: DORA from telemetry","lead time 22 d · CFR 1/2 · MTTR 4h00"]},
  noinc:{what:"retro-metrics and dora-metrics from telemetry, not from the board: merge-to-production lead time (1212: 22 working days from its merge into sprint/07 on day 3 to v1.8.0 on Sprint 08 day 10), deploy frequency, change-failure rate (0 of 1 production deployments: v1.8.0 kept), no time to restore (no incident; step 33 plays one when opened); the spend per item against its ceiling. The sprint's lessons become rule and skill changes proposed to the factory repo by PR, released with a pinned version.",
   mon:{pm:["retro: DORA from telemetry","lead time 22 d · CFR 0/1 · no incident"]}}}
];"""),
  ],
  "app.js": [
    (r"""function stateAt(k){""",
     r"""/* the incident (an alt step) is a branch: Play, Next and the arrows skip it until it is opened (the Incident button, What if…, or its step button); a step's noinc holds its text without the incident */
let incident=false;
const isAlt=k=>k>0&&k<=STEPS.length&&!!STEPS[k-1].alt,skipped=k=>!incident&&isAlt(k);
const SV=i=>{const s=STEPS[i];return !incident&&s.noinc?Object.assign({},s,s.noinc):s};
const nextK=(k,d)=>{k+=d;return skipped(k)?k+d:k};
function stateAt(k){"""),
    (r""" for(let i=0;i<k;i++){const s=STEPS[i];""",
     r""" for(let i=0;i<k;i++){if(skipped(i+1))continue;const s=SV(i);"""),
    (r"""function screenLines(st,k,id){const s=k?STEPS[k-1]:null;""",
     r"""function screenLines(st,k,id){const s=k?SV(k-1):null;"""),
    (r"""to follow one change through ${STEPS.length} steps, from the business request to production.""",
     r"""to follow one change through ${STEPS.length-1} steps, from the business request to production and the retro. Step 33, a production incident, is a branch: it plays only when you open it (<b>Incident</b>, What if…, or its step button)."""),
    (r""" const s=STEPS[k-1],g=gitLine(s);""",
     r""" const s=SV(k-1),g=gitLine(STEPS[k-1]);"""),
    (r"""stepsEl.innerHTML=STEPS.map((s,i)=>`<li><button data-s="${i+1}" aria-label="Step ${i+1}: ${esc(s.t)}" """,
     r"""stepsEl.innerHTML=STEPS.map((s,i)=>`<li><button data-s="${i+1}"${s.alt?' class="off"':""} aria-label="Step ${i+1}: ${esc(s.t)}${s.alt?" (a branch: plays only when opened)":""}" """),
    (r""" clearTimeout(timer);k=Math.max(0,Math.min(STEPS.length,k));
 const prev=stateAt(cur),next=stateAt(k),step=k?STEPS[k-1]:null;const forward=GL&&animate&&k===cur+1&&!reduce();""",
     r""" clearTimeout(timer);k=Math.max(0,Math.min(STEPS.length,k));if(skipped(k))setIncident(true);
 const prev=stateAt(cur),next=stateAt(k),step=k?STEPS[k-1]:null;const forward=GL&&animate&&k===nextK(cur,1)&&!reduce();"""),
    (r"""timer=setTimeout(()=>go(cur+1,true),5200/(+speedSel.value))}""",
     r"""timer=setTimeout(()=>go(nextK(cur,1),true),5200/(+speedSel.value))}"""),
    (r"""if(cur>=STEPS.length)go(0,false);go(cur+1,true)};""",
     r"""if(cur>=STEPS.length)go(0,false);go(nextK(cur,1),true)};"""),
    (r"""$("nextBtn").onclick=()=>{stop();go(cur+1,true)};$("prevBtn").onclick=()=>{stop();go(cur-1,false)};""",
     r"""$("nextBtn").onclick=()=>{stop();go(nextK(cur,1),true)};$("prevBtn").onclick=()=>{stop();go(nextK(cur,-1),false)};
function setIncident(on){incident=on;$("incBtn").setAttribute("aria-pressed",String(on));stepsEl.querySelectorAll("button").forEach((b,i)=>b.classList.toggle("off",skipped(i+1)))}
$("incBtn").onclick=()=>{stop();setIncident(!incident);go(skipped(cur)?cur-1:cur,false)};"""),
    (r"""$("resetBtn").onclick=()=>{stop();if(zoomRoom)X3.exitRoom(true);go(0,false);""",
     r"""$("resetBtn").onclick=()=>{stop();if(zoomRoom)X3.exitRoom(true);setIncident(false);go(0,false);"""),
    (r"""if(e.key==="ArrowRight"){e.preventDefault();stop();go(cur+1,true)}else if(e.key==="ArrowLeft"){e.preventDefault();stop();go(cur-1,false)}""",
     r"""if(e.key==="ArrowRight"){e.preventDefault();stop();go(nextK(cur,1),true)}else if(e.key==="ArrowLeft"){e.preventDefault();stop();go(nextK(cur,-1),false)}"""),
  ],
  "shell.html": [
    (r""".steps button.cur{background:var(--accent);border-color:var(--accent);color:#16181D;font-weight:700}""",
     r""".steps button.cur{background:var(--accent);border-color:var(--accent);color:#16181D;font-weight:700}
.steps button.off{border-style:dashed;color:var(--muted)}"""),
    (r"""    <button class="btn" id="resetBtn">Reset</button>""",
     r"""    <button class="btn" id="resetBtn">Reset</button>
    <button class="btn" id="incBtn" aria-pressed="false" title="Step 33, a production incident and the hotfix path: when on, Play and Next pass through it; when off they skip it and the retro shows no incident">Incident</button>"""),
  ],
  "plan": [
    (r"""escaped defects, and DORA lead time and change-failure rate.""",
     r"""escaped defects, and DORA merge-to-production lead time and change-failure rate."""),
  ],
}
NOTES = [
  "N13: data.js step 32 how[0] gives the health rule numbers (5xx share of cancel calls < 0.5%, P95 <= 2.0 s, >= 99% of accepted cancels Cancelled within 5 min, >= 500 calls, 60 min extending to at most 4 h, a no-signal decision at 4 h; a breach opens step 33's rollback checkpoint); step 32 what says 'After 60 minutes and 500 cancel calls'; step 28 how[3] names the known-good manifest (v1.7.2, sha256:9d0b..., configuration and flag revision) and lets published OrderCancelled events stand, matched against the warehouse feed (no replay).",
  "G8: step 33 is an alt branch (alt:'incident', retitled 'If production breaks: ...'); app.js skips it in stateAt, Play, schedule, Next, Prev and the arrows until it is opened by the new Incident button (shell.html), WHATIF 10's 'Show step 33' or its step button; step 34 gets a noinc variant (CFR 0/1, no time to restore) so ordinary Play still reaches the retro.",
  "R16: PEOPLE.pm does[2] says merge-to-production lead time and time to restore to the measured recovery; plan section 13 (cost) says 'DORA merge-to-production lead time'; step 34 how[1] names incident detection and the measured restoration.",
  "F11: 'error rate' replaced by the 5xx share in step 32 what/how/mon and in ENVS prod (which feeds plan section 6); step 32 env and mon show the sample (612 cancels); step 33 env.prod[1] gives v1.8.1's window numbers and 'restored 18:05 (measured)' beside 'live 17:45'.",
  "M7: the restoration is plain text written once and repeated in step 33 what, how[2], env, out and mon.lead and step 34 what and mon.pm (MTTR 4h00: 14:05 -> 18:05; deployment 17:45 shown apart); no computation added; plan section 2 follows from data.js.",
]

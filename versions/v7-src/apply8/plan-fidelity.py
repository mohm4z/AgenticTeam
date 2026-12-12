REPS = {
  "data.js": [],
  "app.js": [
    (r'''x.font="17px Consolas, monospace";lines.forEach((l,i)=>{x.fillStyle=i===0?"#FFB020":"#C9D6FF";x.fillText(String(l).slice(0,48),12,62+i*26)});''',
     r'''x.font="17px Consolas, monospace";let y=62;lines.forEach((l,i)=>{x.fillStyle=i===0?"#FFB020":"#C9D6FF";wrapLines(x,String(l),W-24).forEach(r=>{if(y>H-8)return;x.fillText(r,12,y);y+=26})});'''),
  ],
  "shell.html": [],
  "plan": [
    (r'''and this version applies them all.. The model behind''',
     r'''and this version applies them all. The model behind'''),
    (r'''denies any unlisted tool, the migration generator is pinned and its output read-only; the evidence report's tree hash binds ARGUE.md, and the protected check compares it with the source commit's tree''',
     r'''denies any unlisted tool, Migrations/ is read-only in the writer's sandbox, and the launcher runs the pinned dotnet-ef credential-free on a read-only copy and imports only the migration pair and the snapshot after a lease recheck; the final argue verdict is posted in the PR thread with the head SHA Codex read, which the lead checks before approving, so ARGUE.md never names its own commit, and a lane's ARGUE.md under specs/ lies inside the task's tree hash; the protected check compares the evidence report's tree hash with the source commit's tree'''),
    (r'''against the change record, and the hotfix starts from the SHA the record names on a patch/X.Y.Z ref;''',
     r'''against the change record; the hotfix starts from the production tag on release/X.Y, and a required status at PR completion checks that the tip equals the final tag's shipped SHA, else patch/X.Y.Z is cut from that SHA;'''),
    (r'''the plan's counts, roster and UAT roles follow the model,''',
     r'''the plan's counts (34 steps, 14 people, 17 agent definitions, 43 instances), roster and UAT roles follow the model,'''),
  ],
}
NOTES = [
  "A20: plan section 16 Round 7 result cell (v3.2): the three overstated phrases now say what the operating text does (refuter's BETTER): Migrations/ read-only to the writer and the launcher importing the pinned dotnet-ef pair and snapshot after a lease recheck; the baseline verdict in the PR thread with the head SHA the lead checks, a lane's ARGUE.md inside the tree hash; the hotfix from the production tag on release/X.Y with the tip = final tag's shipped SHA status, else patch/X.Y.Z. No open item added (the refuter showed the hotfix source SHA is not open). Header: the stray second period removed, 'all applied' kept (true once the cell matches); footer left as it is.",
  "A20: app.js drawScreen: each line is wrapped with wrapLines(x,String(l),W-24) in place of slice(0,48), the first source line still amber, drawing stops at the canvas bottom (y > H-8), no '+n more' (refuter's BETTER); racks and monitors now show 'proved by Developer N', the measured restore and the keep times. The Pipelines screen keeps its cut; the CI label already shows the full cit.",
  "A20: part (2), the shared-skills list in renderObj, is left to app-agents-controls F16 (its devShared helper), so the two areas do not edit the same lines.",
  "F18: merged into A20's three replacements of the Round 7 cell; 'the plan's counts' now names what was checked (34 steps, 14 people, 17 agent definitions, 43 instances, each equal to the model and the plan's own text). The verifier's closing 'open:' clause is not added: the refuter showed the hotfix source SHA is closed in v3.2, and the generator input digest and the baseline verdict's status are this round's fixes in isolation-generator and baseline-review.",
]

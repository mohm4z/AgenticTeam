# app-git-replay: N14, R19, F13 — exact replacements for data.js and app.js (plain literals, nothing runs on import)

REPS = {
  "data.js": [
    (r'''into:"main, by one PR at the sprint's end"}''',
     r'''into:"main, by one PR at the sprint's end, after which the lead deletes sprint/NN"}'''),
  ],
  "app.js": [
    # R19 / N14 / F13: ordered event slots inside a step; the last event of step k lands on Now (tx(k))
    (r'''  (s.git||[]).forEach(g=>gitFold(st.git,g,i+1));''',
     r'''  (s.git||[]).forEach((g,j,a)=>gitFold(st.git,g,i+(j+1)/a.length)); // event j of a step's n lands at slot i+(j+1)/n: in data order, the last one on Now'''),
    # N14 tips, R19 PR slot: a branch records its tip and where its PR opened
    (r'''since:k,fromTag:g.tag||null,rebasedAt:0}''',
     r'''since:k,fromTag:g.tag||null,rebasedAt:0,prAt:0,tip:g.sha||null}'''),
    (r'''else if(g.op==="pr"){if(B[g.id])B[g.id].pr=g.pr}''',
     r'''else if(g.op==="pr"){if(B[g.id]){B[g.id].pr=g.pr;B[g.id].prAt=k}}'''),
    (r'''if(G.sprint===g.id)G.sprint=null}}''',
     r'''if(G.sprint===g.id)G.sprint=null}if(g.into==="main")G.mainTip=g.sha;else if(B[g.into])B[g.into].tip=g.sha}'''),
    (r'''if(b)(b.syncs=b.syncs||[]).push({from:g.from,sha:g.sha,pr:g.pr,into:g.into,k})}''',
     r'''if(b){(b.syncs=b.syncs||[]).push({from:g.from,sha:g.sha,pr:g.pr,into:g.into,k});b.tip=g.into}}'''),
    # N14: sprint/NN is deleted at its integration merge, said in the step text
    (r'''${/^f|^doc|^fp|^hot/.test(g.id)?" · branch deleted":""}''',
     r'''${/^f|^doc|^fp|^hot|^s\d/.test(g.id)?" · branch deleted":""}'''),
    # one connector run, smaller than the gap between two events of one step
    (r'''const TX0=-7.6,TX1=9.2,tx=k=>TX0+(k-1)*((TX1-TX0)/Math.max(1,STEPS.length-1));''',
     r'''const TX0=-7.6,TX1=9.2,tx=k=>TX0+(k-1)*((TX1-TX0)/Math.max(1,STEPS.length-1));
const EV=(TX1-TX0)/Math.max(1,STEPS.length-1)/10; // a connector's run: a tenth of a step, inside the gap between two events of one step'''),
    # N14: main is drawn up to Now, not across all 34 steps
    (r'''let nowLine,rowLabels={},relLabel,sprLabel;''',
     r'''let nowLine,mainTube,rowLabels={},relLabel,sprLabel;'''),
    (r''' const main=tube([V(TX0-.6,ROWS.main),V(TX1+.5,ROWS.main)],ROWC.main,.1);main.position.z=Z;reposG.add(main);''',
     r''' mainTube=tube([V(0,ROWS.main),V(1,ROWS.main)],ROWC.main,.1);mainTube.position.set(TX0-.6,0,Z);reposG.add(mainTube); // a unit tube, stretched to Now in drawRepos'''),
    # N14 / R19 / F13: fork at the event's slot (the hotfix at its production tag), stop at Now, merge at the merge's slot
    (r'''  const y0=rowById(G,b.base||b.from);const x0=tx(b.since)-.22;
  let x1,y1=null;if(b.merged){x1=Math.max(x0+.3,tx(b.merged.k)+.1);y1=rowById(G,b.merged.into)}else x1=Math.max(x0+.3,tx(k)+.1);
  const pts=[V(x0-.1,y0),V(x0,yb),V(x1,yb)];if(y1!=null)pts.push(V(x1+.1,y1));''',
     r'''  const y0=rowById(G,b.base||b.from);const x0=tx(b.since);const ft=b.fromTag?G.tags.find(t=>t.name===b.fromTag):null;
  let x1,y1=null,xm=0;if(b.merged){xm=tx(b.merged.k);x1=Math.max(x0+.02,xm-EV);y1=rowById(G,b.merged.into)}else x1=tx(k);
  const pts=[V(ft?tx(ft.k):x0-EV,y0),V(x0,yb)];if(x1>x0+.01)pts.push(V(x1,yb));if(y1!=null)pts.push(V(xm,y1));'''),
    # R19: the PR marker sits where the PR opened; after the merge it stays, small and dim
    (r'''R.ring.visible=!!(b.pr&&!b.merged);R.ring.position.set(x1,yb,Z);''',
     r'''R.ring.visible=!!b.prAt;R.ring.position.set(tx(b.prAt||k),yb,Z);R.ring.scale.setScalar(b.merged?.5:1);R.ring.material.emissiveIntensity=b.merged?.3:1.2;'''),
    # N14: the sprint and release rows name their tip; sprint/NN reads deleted after its integration merge
    (r'''  const isTask=/^(f|doc|fp|hot)/.test(b.id);
  const txt=esc(b.name)+(b.pr&&!b.merged?" · PR "+b.pr:"")+(b.merged?" · PR "+b.merged.pr+" → "+esc(b.merged.sha)+(isTask?" · deleted":""):"")''',
     r'''  const gone=/^(f|doc|fp|hot|s\d)/.test(b.id); // task branches and sprint/NN are deleted at their merge
  const txt=esc(b.name)+(b.tip&&/^(s\d|r)/.test(b.id)?" @ "+esc(b.tip):"")+(b.pr&&!b.merged?" · PR "+b.pr:"")+(b.merged?" · PR "+b.merged.pr+" → "+esc(b.merged.sha)+(gone?" · deleted":""):"")'''),
    # F13: the rebase leaves the new base's line at its first commit
    (r'''R.rb=tube([V(tx(b.rebasedAt)-.32,yf),V(tx(b.rebasedAt)-.06,yb)]''',
     r'''R.rb=tube([V(fb?tx(fb.since):tx(b.rebasedAt)-EV,yf),V(tx(b.rebasedAt),yb)]'''),
    # F13 / R19: the sync leaves main after the forward-port's merge, ends on Now, its label to the left
    (r'''const m=tube([V(tx(s.k)-.04,ROWS.main),V(tx(s.k)+.16,yb)],ROWC.main,.045);m.position.z=Z;reposG.add(m);const l=label("","system","br");l.position.set(tx(s.k)+.3,(ROWS.main+yb)/2,Z+.2);''',
     r'''const m=tube([V(tx(s.k)-EV,ROWS.main),V(tx(s.k),yb)],ROWC.main,.045);m.position.z=Z;reposG.add(m);const l=label("","system","br");l.center.set(1,.5);l.position.set(tx(s.k)-EV-.08,(ROWS.main+yb)/2,Z+.2);'''),
    # F13: neighbouring flags (v1.8.1-rc.1 and its alias v1.8.1) alternate height, as their labels already do
    (r'''const pole=new T.Mesh(new T.CylinderGeometry(.035,.035,1.1,8),mat("#F2F4F8"));pole.position.y=.55;''',
     r'''const h=(i%2)*.42;const pole=new T.Mesh(new T.CylinderGeometry(.035,.035,1.1+h,8),mat("#F2F4F8"));pole.position.y=(1.1+h)/2;'''),
    (r'''fl.position.set(.3,.95,0);''',
     r'''fl.position.set(.3,.95+h,0);'''),
    # N14: main grows to Now and names its tip
    (r'''nowLine.position.x=k?tx(k):TX0-.4;''',
     r'''mainTube.scale.x=(k?tx(k):TX0-.4)-(TX0-.6);rowLabels.main.element.textContent=ROWL.main+(G.mainTip?" @ "+G.mainTip:"");nowLine.position.x=k?tx(k):TX0-.4;'''),
  ],
  "shell.html": [],
  "plan": [],
}

NOTES = [
  "N14: app.js gitFold keeps a tip per target (branch sha, merge into, sync into; main in G.mainTip); the main tube is a unit tube stretched to Now each step and its row label reads 'main (protected) @ <tip>'; sprint/release labels read '<name> @ <tip>'; open branches end at tx(k), merges and syncs at their event slot (never past Now); sprint/NN reads 'deleted' at its integration merge on the board and in gitLine; data.js BRANCHES sprint 'into' says the lead deletes sprint/NN after the integration PR (refuter's BETTER: no new 'delete' op, no change to when a branch closes).",
  "R19: stateAt passes each git event an ordered slot i+(j+1)/n inside its step, and every fork, merge, rebase and sync connector runs EV = a tenth of a step (under the gap between two events), so step 26/29/33 read in data order: fix merge into release, rc tag, forward-port into main, then the sync; gitFold records prAt on 'pr' and keeps it after the merge, so the PR ring shows where the PR opened and stays small and dim once merged (refuter's BETTER, merged with N14's clamp).",
  "F13: the sync tube ends on its event slot (tx(k) when it is the step's last event) and its label is anchored by its right edge just left of the tube (center 1,.5), so neither passes Now; the hotfix forks from the v1.8.0 flag's x (b.fromTag); the rebase connector leaves sprint/08's line at its first commit (tx(fb.since)); v1.8.1-rc.1 and v1.8.1 now stand at their own event slots on the same row and alternate flag height like their labels; v1.8.0 stays its own flag at step 31 (refuter's BETTER (b) alternative, slot form; no sha added to the rebase data).",
]

# app-claims-monitors: N16, R21, F14 — claim closure, monitor lines, the proof owner, the 3D Boards wall.
REPS = {
  "data.js": [
    (r'''   mon (monitor screens), pc (the developers' claimed items), commits (merges on the sprint''',
     r'''   mon (monitor screens; a developer's lasts its own step only), pc (the developers' claimed
   items, cleared the step after they close), proof (whose acceptance an agent on Test proves
   in this step), commits (merges on the sprint'''),
    (r'''act:["test","tq","d3"],''',
     r'''act:["test","tq","d3"],proof:{tq:["d3"]},'''),
    (r'''pc:{1:{card:"A",t:"AB#1210 Cancel API"},''',
     r'''pc:{3:{card:null,t:null},1:{card:"A",t:"AB#1210 Cancel API"},'''),
    (r'''act:["lead","la","critL","repos","ci","test","d1","d2"],''',
     r'''act:["lead","la","critL","repos","ci","test","tq","d1","d2"],proof:{tq:["d1","d2"]},'''),
    (r'''spr:7,day:8,pc:{3:{card:null,t:null}},''',
     r'''spr:7,day:8,'''),
    (r'''cards:{F:"In review",S:"In review",RL:"New"},spr:7,day:15,''',
     r'''cards:{F:"In review",S:"In review",RL:"New"},spr:7,day:15,pc:{1:{card:null,t:null},2:{card:null,t:null},3:{card:null,t:null}},'''),
  ],
  "app.js": [
    (r'''/* the person an agent instance serves right now: the Test verifier follows the developer proving there */
function ownerOf(iid,step){const I=INST[iid];if(I.dyn&&step&&step.act.includes(I.room)){const d=step.act.find(a=>/^d[1-5]$/.test(a));if(d)return d}return I.owner}''',
     r'''/* the people an agent instance serves right now (an array): the Test verifier follows the step's recorded proof owners */
function ownerOf(iid,step){const I=INST[iid];return (I.dyn&&step&&step.proof&&step.proof[iid])||[I.owner]}'''),
    (r'''function screenLines(st,k,id){const s=k?STEPS[k-1]:null;if(s&&s.mon&&s.mon[id])return s.mon[id];const m=/^d([1-5])$/.exec(id);return (m?devScreen(st,+m[1]):null)||st.mon[id]||null}''',
     r'''/* a developer's screen is the claim held, or this step's own line: never an older step's text */
function screenLines(st,k,id){const s=k?STEPS[k-1]:null;if(s&&s.mon&&s.mon[id])return s.mon[id];const m=/^d([1-5])$/.exec(id);return (m?devScreen(st,+m[1]):st.mon[id])||null}
/* the cards the Boards show at this state: from Sprint 08 the closed Sprint 07 items leave the release view; the sidebar and the 3D wall both read this */
const boardCards=st=>CARDS.filter(cd=>st.cards[cd.id]&&(st.spr!==8||cd.spr!==7));'''),
    (r'''const lanes=COLS.map(c=>{const ids=CARDS.filter(cd=>st.cards[cd.id]===c&&(!rel||cd.spr!==7));''',
     r'''const lanes=COLS.map(c=>{const ids=boardCards(st).filter(cd=>st.cards[cd.id]===c);'''),
    (r'''goBtns([own,I.room])''',
     r'''goBtns([...own,I.room])'''),
    (r'''own=ownerOf(i,step);return''',
     r'''own=ownerOf(i,step).map(titleOf).join(", ");return'''),
    (r'''serves ${esc(titleOf(own))}''',
     r'''serves ${esc(own)}'''),
    (r'''const own=ownerOf("tq",step);if(s)s.textContent="for "+titleOf(own);else tq.labelObj.element.insertAdjacentHTML("beforeend",`<small>for ${esc(titleOf(own))}</small>`)}''',
     r'''const own=ownerOf("tq",step).map(titleOf).join(", ");if(s)s.textContent="for "+own;else tq.labelObj.element.insertAdjacentHTML("beforeend",`<small>for ${esc(own)}</small>`)}'''),
    (r''' // board cards
 CARDS.forEach(cd=>{const m=cardMeshes[cd.id],col=st.cards[cd.id];if(!col){m.visible=false;return}
  const ci=COLS.indexOf(col),same=CARDS.filter(c=>st.cards[c.id]===col).map(c=>c.id);''',
     r''' // board cards: the same set as the Boards sidebar
 const shown=boardCards(st);
 CARDS.forEach(cd=>{const m=cardMeshes[cd.id],col=st.cards[cd.id];if(!col||!shown.includes(cd)){m.visible=false;return}
  const ci=COLS.indexOf(col),same=shown.filter(c=>st.cards[c.id]===col).map(c=>c.id);'''),
  ],
  "shell.html": [],
  "plan": [],
}
NOTES = [
  "N16: claims close one step after their closing step, as steps 30 and 34 already do: data.js step 18 clears pc 3 (AB#1212, closed at 17), step 22 clears pc 1, 2 and 3 (AB#1210, AB#1211, AB#1220, closed at 21), and step 21 no longer clears pc 3 in its own step, so Dev 3's monitor shows his bugfix 'closed with evidence' while he acts; app.js screenLines gives d1-d5 no fallback to an older step's mon line (no more 'AB#1255 / PR 58' at 30-34, 'AB#1260 hotfix' at 34, d5's 'Test deployment #112' at 17); the proof owner is recorded: step field proof:{tq:[...]} at step 17 (d3) and step 19 (d1, d2, with tq added to step 19's act), ownerOf returns an array read from it (default [owner]), INST.tq.dyn kept; the three callers (inspector Serves goBtns, Agents tab 'serves', the tq 3D label) map the array; the step-field comment names proof and the one-step lifetimes.",
  "R21: the same three corrected parts as N16 (the refuter's BETTER): pc cleared at steps 18 and 22, no folded monitor fallback for developers, explicit proof owners at steps 17 and 19; the verifier shows 'for Developer 1, Developer 2' at step 19 and the default owner Developer 3 elsewhere, never Dev 5 at step 16.",
  "F14: one projection boardCards(st) in app.js (cards with a column, minus Sprint 07 cards once spr is 8) used by renderBoards' columns and by applyWorld, which hides any card mesh outside it and stacks 'same' from it, so from step 23 the 3D Boards wall drops C, A, B and G1 like the sidebar; the claim/monitor/owner part is N16's change, not repeated.",
]

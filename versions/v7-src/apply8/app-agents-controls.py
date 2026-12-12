# app-agents-controls: A17 A18 A19 F17 F16 N19 R22
REPS = {
  "data.js": [],
  "app.js": [
    # A19 + F17: a focus key carries the button's region, or the room of a Go inside button
    (r'''function focusKey(a){for(const at of ["data-stage","data-card","data-go","data-step","data-w","data-act","data-room"])if(a.hasAttribute(at))return `[${at}="${a.getAttribute(at)}"]`;return a.id?"#"+a.id:null}''',
     r'''/* a key names the button and its list (data-in), or the room a Go inside button opens: the same id in two lists keeps its own */
function focusKey(a){for(const at of ["data-stage","data-card","data-go","data-step","data-w","data-act","data-room"])if(a.hasAttribute(at))return `[${at}="${a.getAttribute(at)}"]`+(a.dataset.in?`[data-in="${a.dataset.in}"]`:at==="data-act"&&a.dataset.room?`[data-room="${a.dataset.room}"]`:"");return a.id?"#"+a.id:null}'''),
    # A19 + F17: every list of go buttons names its region; F16 + N19 + R22: one list of the developers' shared skills
    (r'''const goBtns=ids=>ids.filter(i=>OBJ[i]).map(i=>`<button data-go="${i}">${esc(titleOf(i))}</button>`).join("");''',
     r'''const goBtns=(ids,r)=>ids.filter(i=>OBJ[i]).map(i=>`<button data-go="${i}" data-in="${r}">${esc(titleOf(i))}</button>`).join("");
/* the skills all five developers share: the floor whiteboard and the floor inspector read this one list */
const devShared=()=>Object.keys(PEOPLE).filter(p=>/^d\d+$/.test(p)).map(p=>PEOPLE[p].skills).reduce((a,b)=>a.filter(s=>b.includes(s)));'''),
    (r'''<div class="rel">${goBtns(s.act)}</div>''', r'''<div class="rel">${goBtns(s.act,"step")}</div>'''),
    (r'''${goBtns(people)}''', r'''${goBtns(people,"people")}'''),
    (r'''${goBtns(ag)}''', r'''${goBtns(ag,"here")}'''),
    (r'''${chips(PEOPLE.d1.skills.slice(0,8))}''', r'''${chips(devShared())}'''),
    (r'''${goBtns(P.agents)}''', r'''${goBtns(P.agents,"agents")}'''),
    (r'''${goBtns([...own,I.room])}''', r'''${goBtns([...own,I.room],"serves")}'''),
    (r'''${goBtns(inst)}''', r'''${goBtns(inst,"same")}'''),
    (r'''${goBtns(relIds)}''', r'''${goBtns(relIds,"rel")}'''),
    # A17: the roster says what Show agents does
    (r'''"<b>Show agents</b> in the header lights a beacon over every agent and keeps every name on; click a row to fly to it."''',
     r'''"<b>Show agents</b> in the header lights a beacon over every agent (inside an office, over that office's agents) and turns their names on; a name that would cover another stays hidden until you zoom in. Click a row to fly to it."'''),
    (r'''${goBtns([...now])}''', r'''${goBtns([...now],"now")}'''),
    (r'''<button class="agrow${now.has(i)?" now":""}" data-go="${i}">''', r'''<button class="agrow${now.has(i)?" now":""}" data-go="${i}" data-in="roster">'''),
    # A19: a skipped step is never marked done
    (r'''b.classList.toggle("done",i+1<k);''', r'''b.classList.toggle("done",i+1<k&&!skipped(i+1));'''),
    # A17: an agent with no 3D build is named in the caption and kept in the Agents tab
    (r'''function boot(){X3.syncVis();go(0,false);renderAgents();tab(pStep);if(GL){goView("overview",0);requestAnimationFrame(frame)}}''',
     r'''function boot(){X3.syncVis();go(0,false);renderAgents();tab(pStep);if(GL){const nb=Object.keys(INST).filter(i=>!OBJ[i].root);if(nb.length)announce(capEl.innerHTML+` · <b>Not on the map yet</b>: ${nb.map(esc).join(", ")}; the <b>Agents</b> tab lists them.`);goView("overview",0);requestAnimationFrame(frame)}}'''),
    # A18: a label carries its object id; the press is handled by the map, not by the label
    (r'''root.add(l);o.labelObj=l;o.labelOn=true;
  l.element.addEventListener("click",e=>{e.stopPropagation();onPick(id)})}''',
     r'''root.add(l);o.labelObj=l;o.labelOn=true;l.element.dataset.oid=id}'''),
    # R22: a whiteboard heading wraps whole; the rows it pushes out are counted
    (r'''const hl=wrapLines(x,c.h,cw-26);if(hl.length>2){let s=hl[1];while(s&&x.measureText(s+"…").width>cw-26)s=s.slice(0,-1);hl.length=2;hl[1]=s+"…"}hl.forEach''',
     r'''const hl=wrapLines(x,c.h,cw-26);hl.forEach'''),
    # F16 + N19 + R22: the floor board reads the same shared list
    (r'''l:people.filter(p=>/^d\d+$/.test(p)).map(p=>PEOPLE[p].skills).reduce((a,b)=>a.filter(s=>b.includes(s)))}''',
     r'''l:devShared()}'''),
    # A17: chips only for agents the scene built
    (r'''Object.keys(INST).forEach(id=>{const A=AGENTS[INST[id].a];const sk=''',
     r'''Object.keys(INST).filter(id=>OBJ[id].root).forEach(id=>{const A=AGENTS[INST[id].a];const sk='''),
    # A18: a press on a name is forwarded to the map, so a drag orbits and a pinch zooms; a still click inspects
    (r'''canvas.addEventListener("pointerdown",e=>{
 if(gest){if(gest.drag)e.stopImmediatePropagation();return}
 if(e.button!==0||!e.isPrimary)return;
 const id=pickAt(e);gest=''',
     r'''/* a press on a name is a press on the map: a drag orbits, a pinch zooms, a still click inspects that object (as a click on its mesh) */
let labelHit=null;
$("labels").addEventListener("pointerdown",e=>{const l=e.target.closest(".lbl");if(!l||!l.dataset.oid)return;labelHit=l.dataset.oid;canvas.dispatchEvent(new PointerEvent("pointerdown",e))});
canvas.addEventListener("pointerdown",e=>{
 const lh=labelHit;labelHit=null;
 if(gest){if(gest.drag)e.stopImmediatePropagation();return}
 if(e.button!==0||!e.isPrimary)return;
 const id=lh||pickAt(e);gest='''),
    # A17: the toggle's announcement says the scope and the thinning
    (r'''announce("Every agent now carries a beacon and its name, in every office; the <b>Agents</b> tab lists them by office and says who each one serves.")''',
     r'''announce("Every agent in view now carries a beacon (inside an office, that office's agents) and its name, unless the name would cover another; the <b>Agents</b> tab lists them all by office and says who each one serves.")'''),
    # A18: a hand on the map stops a fly-to
    (r'''controls.addEventListener("start",()=>{fitName=null});''',
     r'''controls.addEventListener("start",()=>{fitName=null;camTween=null});'''),
    # N19: the slow-graphics check samples every frame that was drawn, settling frames included
    (r'''perfSkip=0,prevActive=false;''', r'''perfSkip=0,prevDrew=false;'''),
    (r'''{lastT=0;prevActive=false}''', r'''{lastT=0;prevDrew=false}'''),
    (r''' if(!perfDone){if(act&&prevActive&&rawDt>0){''',
     r''' const drew=act||dcLeft>0;
 if(!perfDone){if(drew&&prevDrew&&rawDt>0){'''),
    (r'''}}}prevActive=act}''', r'''}}}prevDrew=drew}'''),
  ],
  "shell.html": [
    # A18: a touch on a name is never taken by the page's own pan or zoom
    (r'''.lbl{pointer-events:auto;cursor:pointer;''', r'''.lbl{pointer-events:auto;touch-action:none;cursor:pointer;'''),
    # A17: the button and the help line say the scope
    (r'''title="A beacon and a name over every agent, in every office">Show agents</button>''',
     r'''title="A beacon and a name over every agent in view (inside an office, its own agents); a name that would cover another stays hidden">Show agents</button>'''),
    (r'''Show agents: a beacon over every agent · ''', r'''Show agents: a beacon over every agent in view · '''),
  ],
  "plan": [],
}
NOTES = [
  "A17: copy in app.js renderAgents (line 193), the agentsBtn announce (line 732) and shell.html's agentsBtn title and help line now state the room scope and that overlapping names are thinned; the INST chips loop (line 585) skips agents with no 3D root, and boot() names any such agent in the caption (the Agents tab already lists all from the data). The 'every instance has a builder' part is a future risk only, so no other guard.",
  "A18: refuter's BETTER applied. controls 'start' also clears camTween (a hand on the map stops a fly-to); a press on a label is forwarded to the canvas as a PointerEvent with labelHit, the canvas pointerdown takes gest.id=labelHit||pickAt(e), the label's own click listener is removed and attach() sets dataset.oid; shell.html .lbl gets touch-action:none so the browser does not cancel a touch that starts on a name. Stated change: a click on a name now behaves as a click on the mesh (onPick with {kbd:false}, no focus jump to the inspector), which also ends the two-ways behaviour the verifier NOTES found. The pan-speed part was refuted by the verifier (line 870 recomputes every frame) and is not touched.",
  "A19: refuter's BETTER applied. (1) go(): done only for i+1<k && !skipped(i+1), so a skipped step 33 is dashed and grey, never done. (2) Region keys instead of index: goBtns(ids,region) writes data-in (step, people, here, agents, serves, same, rel, now) and the roster rows data-in=roster; focusKey appends [data-in] to a data-go key. (3) focusKey appends [data-room] to a data-act key, so exitRoom's existing lookup (line 724, unchanged) finds [data-act=\"enter\"][data-room=<entry room>] and keeps its canvas fallback with no tab switch.",
  "F17: merged with A19 (same refuter BETTER): the region keys cover the pObj duplicates (Serves vs Related to, Their agents vs Related to, Who works here / Agents here vs Related to) and the pAg duplicates (At work now vs roster); room return keys on the entry room.",
  "F16: verifier's FIX: one devShared() helper beside goBtns; renderObj's floor 'Shared skills' and roomSkills' floor column both read it, so the inspector lists the 6 skills all five developers share (tasks-from-plan and argue-diff stay D1's). The Repos-walk part was refuted in substance by the verifier (applyWorld fades reposG once per step, the round-7 fix itself) and is skipped.",
  "N19: (1) merged with F16 (devShared). (2) frame(): const drew=act||dcLeft>0; the frame-time sample needs drew&&prevDrew, and prevActive is renamed prevDrew (declaration and the visibilitychange reset), so settling frames are sampled.",
  "R22: (1) merged with F16 (devShared). (2) whiteboard(): the two-line heading cap with an ellipsis is removed, so a heading wraps whole and the rows it pushes below the board are counted by the existing '+N more' counter, as the comment at line 320 says.",
  "Plan: no pair; the plan's text on the live map (the whiteboard wraps and counts its overflow; the inspector works without WebGL) already agrees, and no plan prose names Show agents or the shared skills.",
]

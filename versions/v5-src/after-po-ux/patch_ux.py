"""Camera controls that feel right, desk-moving as an opt-in, and the agents made visible: beacons, names, an Agents tab."""
import re
A = r"F:/ZatProj/ClaudeCode/AgenticTeam/src-v2/app.js"
S = r"F:/ZatProj/ClaudeCode/AgenticTeam/src-v2/shell.html"
R = r"C:/Users/Mohm4z/AppData/Local/Temp/claude/s/778423701887/scratchpad/v4/check_render.py"
log = []
def patch(path, reps):
    t = open(path, encoding="utf-8").read(); n0 = len(t)
    for a, b in reps:
        c = t.count(a)
        if c != 1: raise SystemExit(f"{path}: expected 1 got {c}: {a[:90]}")
        t = t.replace(a, b); log.append(f"{path.split('/')[-1]}: {a[:60]}")
    open(path, "w", encoding="utf-8", newline="\n").write(t)
    print(path.split("/")[-1], n0, "->", len(t))

RENDER_AGENTS = r'''/* ---------- the agents pane: every agent instance, by office, with its authority class ---------- */
function renderAgents(){
 const step=cur?STEPS[cur-1]:null,now=new Set(step?step.act.filter(a=>OBJ[a]&&OBJ[a].kind==="agent"):[]);
 const defs=new Set(Object.values(INST).map(I=>I.a)).size,n=Object.keys(INST).length;
 const rooms=ROOMS.filter(r=>Object.values(INST).some(I=>I.room===r.id));
 pAg.innerHTML=`<h3 tabindex="-1">The agents: ${n} on the map, ${defs} kinds</h3><p class="what">Each agent sits on the shelf beside the person it serves, in that person's office; the test verifier follows the developer proving on Test. The letter is its authority class: <b>W</b> the one writer, <b>D</b> drafts only, <b>R</b> read-only judge, <b>T</b> test runner. ${GL?"<b>Show agents</b> in the header lights a beacon over every agent and keeps every name on; click a row to fly to it.":"Click a row to read its role, inputs, outputs, skills, tools and what it may never do."}</p>
 ${step?`<dl><dt>At work now</dt><dd>${now.size?`<div class="rel">${goBtns([...now])}</div>`:'<span style="color:var(--muted)">no agent acts in this step</span>'}</dd></dl>`:""}
 ${rooms.map(r=>{const ids=Object.keys(INST).filter(i=>INST[i].room===r.id);return `<div class="aghd">${esc(r.t)} · ${ids.length}</div><div class="wi">${ids.map(i=>{const I=INST[i],A=AGENTS[I.a],own=ownerOf(i,step);return `<button class="agrow${now.has(i)?" now":""}" data-go="${i}"><span class="av" style="--k:${KCOL[A.k]}" title="${esc(AUTH[A.auth]||A.auth)}">${esc(A.auth)}</span><b>${esc(titleOf(i))}</b><span class="m">${esc(KNAME[A.k])} · ${esc(A.model)} · serves ${esc(titleOf(own))}${now.has(i)?" · at work in this step":""}</span></button>`}).join("")}</div>`}).join("")}`;
}
'''

patch(A, [
 ('zoomRoom=null,showAll=false,lowGPU=false,GL=false;', 'zoomRoom=null,showAll=false,showAgents=false,moveDesks=false,lowGPU=false,GL=false;'),
 ('const pStep=$("pStep"),pObj=$("pObj"),pWhat=$("pWhat");\nconst TABS=[["tStep",pStep],["tObj",pObj],["tWhat",pWhat]];',
  'const pStep=$("pStep"),pObj=$("pObj"),pWhat=$("pWhat"),pAg=$("pAg");\nconst TABS=[["tStep",pStep],["tObj",pObj],["tAg",pAg],["tWhat",pWhat]];'),
 ('ArrowRight:(i+1)%3,ArrowLeft:(i+2)%3,Home:0,End:2', 'ArrowRight:(i+1)%TABS.length,ArrowLeft:(i+TABS.length-1)%TABS.length,Home:0,End:TABS.length-1'),
 ('$("tStep").onclick=()=>tab(pStep);$("tObj").onclick=()=>tab(pObj);$("tWhat").onclick=()=>tab(pWhat);',
  '$("tStep").onclick=()=>tab(pStep);$("tObj").onclick=()=>tab(pObj);$("tAg").onclick=()=>{renderAgents();tab(pAg)};$("tWhat").onclick=()=>tab(pWhat);'),
 ('[pStep,pObj].forEach(p=>p.addEventListener("click",e=>{', '[pStep,pObj,pAg].forEach(p=>p.addEventListener("click",e=>{'),
 ('function onPick(id,opt){', RENDER_AGENTS + 'function onPick(id,opt){'),
 ('if(selId&&OBJ[selId]&&(OBJ[selId].kind==="agent"||OBJ[selId].kind==="person"||/^(repos|ci)$/.test(selId)||OBJ[selId].kind==="room"))keepFocus(pObj,()=>renderObj(selId));dirty=true}',
  'if(selId&&OBJ[selId]&&(OBJ[selId].kind==="agent"||OBJ[selId].kind==="person"||/^(repos|ci)$/.test(selId)||OBJ[selId].kind==="room"))keepFocus(pObj,()=>renderObj(selId));if(!pAg.hidden)keepFocus(pAg,renderAgents);dirty=true}'),
 ('function boot(){X3.syncVis();go(0,false);tab(pStep);', 'function boot(){X3.syncVis();go(0,false);renderAgents();tab(pStep);'),
 ('document.querySelectorAll("[data-view],#skillsBtn,#fxBtn,#layoutBtn,#lowBtn").forEach(b=>b.disabled=true);',
  'document.querySelectorAll("[data-view],#skillsBtn,#agentsBtn,#moveBtn,#fxBtn,#layoutBtn,#lowBtn").forEach(b=>b.disabled=true);'),
 ('window.__f3={STEPS,OBJ,go,onPick,stateAt,GL:false};', 'window.__f3={STEPS,OBJ,go,onPick,stateAt,renderAgents,GL:false};'),
 ('controls.enableDamping=true;controls.dampingFactor=0.08;controls.maxPolarAngle=Math.PI*0.47;controls.minDistance=5;controls.maxDistance=240;',
  'controls.enableDamping=true;controls.dampingFactor=0.12;controls.maxPolarAngle=Math.PI*0.47;controls.minDistance=5;controls.maxDistance=240;\n'
  '/* the wheel zooms towards the pointer; the pan follows the floor and speeds up as the camera comes close (frame() scales panSpeed by distance) */\n'
  'controls.zoomToCursor=true;controls.zoomSpeed=1.3;controls.rotateSpeed=.85;controls.panSpeed=1.6;controls.keyPanSpeed=40;controls.screenSpacePanning=false;'),
 ('function agent(k,s){', 'const BEACONS=[];\nfunction agent(k,s){'),
 ('orb.userData.spin=true;g.add(orb);\n g.scale.setScalar(s);return g;',
  'orb.userData.spin=true;g.add(orb);\n g.scale.setScalar(s);\n'
  ' /* the beacon (Show agents): a pole and a bobbing tip in world units, so every agent is found from the world view */\n'
  ' const bc=new T.Group();bc.scale.setScalar(1/s);bc.position.y=1.5;bc.userData.beacon=true;bc.visible=false;\n'
  ' const pole=new T.Mesh(new T.CylinderGeometry(.045,.045,2.4,6),new T.MeshBasicMaterial({color:c,transparent:true,opacity:.6}));pole.position.y=1.2;pole.userData.halo=true;bc.add(pole);\n'
  ' const tip=new T.Mesh(new T.OctahedronGeometry(.26,0),new T.MeshBasicMaterial({color:c}));tip.position.y=2.55;tip.userData.halo=true;tip.userData.bob=true;tip.userData.by=2.55;bc.add(tip);\n'
  ' g.add(bc);BEACONS.push(bc);return g;'),
 ('  if(o.kind==="agent")on=on&&!!(showAll||selId===o.id||(zoomRoom&&o.room===zoomRoom)||(selId&&PEOPLE[selId]&&PEOPLE[selId].agents.includes(o.id))||(step&&step.act.includes(o.id)));',
  '  if(o.kind==="agent"){on=on&&!!(showAll||showAgents||selId===o.id||(zoomRoom&&o.room===zoomRoom)||(selId&&PEOPLE[selId]&&PEOPLE[selId].agents.includes(o.id))||(step&&step.act.includes(o.id)));if(o.root)o.root.traverse(m=>{if(m.userData.beacon)m.visible=showAgents&&(!zoomRoom||o.room===zoomRoom)})}'),
 ('c.contains("ag")?4:', 'c.contains("ag")?(showAgents?2.5:4):'),
 ('$("skillsBtn").onclick=e=>{showAll=!showAll;e.currentTarget.setAttribute("aria-pressed",String(showAll));e.currentTarget.textContent=showAll?"Hide skills":"Show all skills";syncVis()};',
  '$("skillsBtn").onclick=e=>{showAll=!showAll;e.currentTarget.setAttribute("aria-pressed",String(showAll));e.currentTarget.textContent=showAll?"Hide skills":"Show all skills";syncVis()};\n'
  '$("agentsBtn").onclick=e=>{showAgents=!showAgents;e.currentTarget.setAttribute("aria-pressed",String(showAgents));e.currentTarget.textContent=showAgents?"Agents: shown":"Show agents";syncVis();if(showAgents)announce("Every agent now carries a beacon and its name, in every office; the <b>Agents</b> tab lists them by office and says who each one serves.")};\n'
  '$("moveBtn").onclick=e=>{moveDesks=!moveDesks;e.currentTarget.setAttribute("aria-pressed",String(moveDesks));e.currentTarget.textContent=moveDesks?"Move desks: on":"Move desks"};'),
 ('if(id&&OBJ[id]&&OBJ[id].drag&&OBJ[id].root){const p=planeHit(e);', 'if(moveDesks&&id&&OBJ[id]&&OBJ[id].drag&&OBJ[id].root){const p=planeHit(e);'),
 ('controls.listenToKeyEvents(canvas);',
  'controls.listenToKeyEvents(canvas);\n'
  '/* a wheel turned over a label still zooms the map */\n'
  '$("labels").addEventListener("wheel",e=>{e.preventDefault();canvas.dispatchEvent(new WheelEvent("wheel",{deltaX:e.deltaX,deltaY:e.deltaY,deltaMode:e.deltaMode,clientX:e.clientX,clientY:e.clientY,ctrlKey:e.ctrlKey,cancelable:true}))},{passive:false});'),
 (' if(controls.update())act=true;', ' controls.panSpeed=T.MathUtils.clamp(42/camera.position.distanceTo(controls.target),1.4,6);\n if(controls.update())act=true;'),
])
# the GL export gets renderAgents too
t = open(A, encoding="utf-8").read()
t, c = re.subn(r'window\.__f3=\{STEPS,OBJ,go,onPick,stateAt,(?!renderAgents)', 'window.__f3={STEPS,OBJ,go,onPick,stateAt,renderAgents,beacons:()=>BEACONS.filter(b=>b.visible).length,', t)
print("GL __f3 exports patched:", c)
open(A, "w", encoding="utf-8", newline="\n").write(t)

patch(S, [
 ('<h1>Agentic Factory <span>· live 3D offices · v4</span></h1>', '<h1>Agentic Factory <span>· live 3D offices · v3.2</span></h1>'),
 ('<button class="btn" id="skillsBtn" aria-pressed="false">Show all skills</button>',
  '<button class="btn" id="skillsBtn" aria-pressed="false">Show all skills</button>\n    <button class="btn" id="agentsBtn" aria-pressed="false" title="A beacon and a name over every agent, in every office">Show agents</button>'),
 ('<button class="btn" id="layoutBtn">Reset layout</button>',
  '<button class="btn" id="moveBtn" aria-pressed="false" title="When on, drag a desk to move it inside its office; when off, dragging always moves the camera">Move desks</button>\n    <button class="btn" id="layoutBtn">Reset layout</button>'),
 ('<button role="tab" id="tObj" aria-selected="false" aria-controls="pObj">Object</button>',
  '<button role="tab" id="tObj" aria-selected="false" aria-controls="pObj">Object</button>\n    <button role="tab" id="tAg" aria-selected="false" aria-controls="pAg">Agents</button>'),
 ('<div class="pane" role="tabpanel" id="pObj" aria-labelledby="tObj" hidden></div>',
  '<div class="pane" role="tabpanel" id="pObj" aria-labelledby="tObj" hidden></div>\n  <div class="pane" role="tabpanel" id="pAg" aria-labelledby="tAg" hidden></div>'),
 ('<div class="help">Drag empty space: orbit · right-drag: pan · wheel: zoom · drag a desk: move it inside its office · click: inspect · click an office: go inside · keys: arrows pan, +/− zoom, Esc back</div>',
  '<div class="help">Drag: orbit · right-drag or middle-drag: pan · wheel: zoom to the pointer · click: inspect · click an office: go inside · Show agents: a beacon over every agent · Move desks: drag a desk inside its office · keys: arrows pan, +/− zoom, Esc back</div>'),
 ('Arrow keys pan, plus and minus zoom. Use the inspector\'s object list to reach each office, person and agent by keyboard."',
  'Arrow keys pan, plus and minus zoom. Use the inspector\'s Agents tab and object list to reach each office, person and agent by keyboard."'),
 ('.legend span{display:inline-flex;gap:5px;align-items:center}.legend i{width:10px;height:10px;border-radius:50%;background:var(--k)}',
  '.legend span{display:inline-flex;gap:5px;align-items:center}.legend i{width:10px;height:10px;border-radius:50%;background:var(--k)}\n'
  '/* the agents pane */\n'
  '.aghd{margin:12px 0 4px;font-size:11.5px;color:var(--muted);text-transform:uppercase;letter-spacing:.05em}\n'
  '.agrow{display:grid;grid-template-columns:26px minmax(0,1fr);gap:2px 8px;align-items:center;text-align:left;width:100%;min-height:44px;padding:5px 8px;border-radius:8px;border:1px solid var(--line);background:var(--surface);cursor:pointer;color:var(--text)}\n'
  '.agrow:hover{border-color:var(--main)}.agrow.now{border-color:var(--accent);box-shadow:inset 0 0 0 1px var(--accent)}\n'
  '.agrow .av{grid-row:1/3;width:26px;height:26px;border-radius:7px;background:var(--k);color:#101216;font-weight:700;font-size:12px;display:flex;align-items:center;justify-content:center}\n'
  '.agrow b{display:block;font-size:12.5px}.agrow .m{font-size:11px;color:var(--muted)}'),
])

# the headless check counts the Agents tab and the beacon toggle
t = open(R, encoding="utf-8").read()
a = '        r["nogl_shown"] = pg.evaluate("()=>!!document.querySelector(\'.nogl\')")\n'
assert t.count(a) == 1, "check_render nogl line"
t = t.replace(a, a + '        r["agents_list"] = pg.evaluate("()=>{window.__f3.renderAgents();return document.querySelectorAll(\'#pAg [data-go]\').length}")\n')
b = '            r["fps_hint"] = pg.evaluate('
assert t.count(b) == 1, "check_render fps line"
i = t.find(b); j = t.find("\n", i) + 1
t = t[:j] + '            r["agents_on"] = pg.evaluate("""async()=>{document.getElementById(\'agentsBtn\').click();await new Promise(r=>setTimeout(r,500));return {pressed:document.getElementById(\'agentsBtn\').getAttribute(\'aria-pressed\'),labels:[...document.querySelectorAll(\'#labels .lbl.ag\')].filter(e=>e.style.display!==\'none\').length,beacons:window.__f3.beacons?window.__f3.beacons():-1}}""")\n' + t[j:]
open(R, "w", encoding="utf-8", newline="\n").write(t)
print("check_render.py patched")
print("\n".join(log))

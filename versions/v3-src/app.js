(function(){
"use strict";
const T=window.THREE,X=window.THREEX;
const $=id=>document.getElementById(id);
const reduce=()=>matchMedia("(prefers-reduced-motion: reduce)").matches;
const KCOL={human:"#8FB3FF",writer:"#4C86FF",judge:"#B48CFF",advisory:"#FFB020",enforce:"#FF7A6B",system:"#5FD3C6",env:"#4CD08A"};
const KNAME=KIND;
const ROOM={};ROOMS.forEach(r=>ROOM[r.id]=r);
const VIEWS={
 overview:{rooms:null,dir:[0.12,1.05,1]},
 think:{rooms:["biz","ba","sa","lead","pm"],dir:[0,.9,1]},
 azure:{rooms:["devops"],dir:[0,.9,1]},
 floor:{rooms:["floor"],dir:[0,.95,1]},
 testqa:{rooms:["test","qa"],dir:[-1,.9,.25]},
 release:{rooms:["uat","pre","grc","prod"],dir:[-1,.9,.25]}
};

/* ---------- renderer ---------- */
const canvas=$("gl"),stage=$("stage");
let renderer;
try{renderer=new T.WebGLRenderer({canvas,antialias:true,powerPreference:"high-performance"})}catch(e){renderer=null}
if(!renderer||!renderer.getContext()){stage.insertAdjacentHTML("beforeend",'<div class="nogl">This browser cannot run WebGL, so the 3D map cannot draw. Open the plan instead: <code>Agentic-Factory-Plan.html</code>.</div>');return}
renderer.setPixelRatio(Math.min(devicePixelRatio,2));
renderer.shadowMap.enabled=true;renderer.shadowMap.type=T.PCFShadowMap;renderer.shadowMap.autoUpdate=false;renderer.shadowMap.needsUpdate=true;
renderer.toneMapping=T.NeutralToneMapping;renderer.toneMappingExposure=1.12;
const scene=new T.Scene();scene.background=new T.Color("#16181D");scene.fog=new T.Fog("#16181D",140,320);
{const pm=new T.PMREMGenerator(renderer);scene.environment=pm.fromScene(new X.RoomEnvironment(),.04).texture;scene.environmentIntensity=.6;pm.dispose()}
const camera=new T.PerspectiveCamera(40,1,0.1,500);
camera.position.set(0,70,80);
const labelR=new X.CSS2DRenderer({element:$("labels")});
const controls=new X.OrbitControls(camera,canvas);
controls.enableDamping=true;controls.dampingFactor=0.08;controls.maxPolarAngle=Math.PI*0.47;controls.minDistance=5;controls.maxDistance=220;
controls.target.set(2,0,0);controls.update();
scene.add(new T.HemisphereLight("#DCE5FF","#2A2E38",1.2));
const sun=new T.DirectionalLight("#FFF6EA",2.0);sun.position.set(-30,60,40);sun.castShadow=true;
sun.shadow.mapSize.set(2048,2048);Object.assign(sun.shadow.camera,{left:-70,right:70,top:60,bottom:-60,near:1,far:180});sun.shadow.bias=-0.0004;sun.shadow.normalBias=.05;sun.shadow.radius=3;scene.add(sun);
let dirty=true;const shadowDirty=()=>{renderer.shadowMap.needsUpdate=true;dirty=true};
const fill=new T.DirectionalLight("#8FB3FF",0.55);fill.position.set(40,20,-40);scene.add(fill);
const roomLight=new T.PointLight("#BFD1FF",0,40,1.5);roomLight.position.set(0,9,0);scene.add(roomLight);
let composer=null,bloom=null,fx=true;
try{composer=new X.EffectComposer(renderer);composer.addPass(new X.RenderPass(scene,camera));bloom=new X.UnrealBloomPass(new T.Vector2(1,1),0.3,0.5,0.93);composer.addPass(bloom);composer.addPass(new X.OutputPass())}catch(e){composer=null}

/* floor + grid */
const floor=new T.Mesh(new T.PlaneGeometry(300,300),new T.MeshStandardMaterial({color:"#1D2028",roughness:.9}));
floor.rotation.x=-Math.PI/2;floor.receiveShadow=true;scene.add(floor);
const grid=new T.GridHelper(300,150,"#353B47","#272B34");grid.position.y=0.01;scene.add(grid);

/* ---------- helpers ---------- */
const world=new T.Group();scene.add(world);
const OBJ={};             // id -> {id,root,k,t,labelObj,pickables,home,room,drag,kind}
const pickables=[];
const LIFT={"#1C1F25":"#2C313C","#262A31":"#3B414E","#23262D":"#3B414E","#2B2F37":"#535B6B","#1E2127":"#3E4451","#15171C":"#2A2F3A","#3A3F49":"#5C6575","#24272E":"#454C5A","#2A2D35":"#5A6272","#22262D":"#363C4A","#2A2E36":"#525A6A","#1F232A":"#2F3644","#343943":"#4A5263","#C9D0DC":"#DDE3EC","#2E333D":"#4A5160"};
function mat(c,o){return new T.MeshStandardMaterial(Object.assign({color:LIFT[c]||c,roughness:.45,metalness:.15},o||{}))}
function rbox(w,h,d,r,m){const g=new X.RoundedBoxGeometry(w,h,d,3,r);const me=new T.Mesh(g,m);me.castShadow=true;me.receiveShadow=true;return me}
function label(html,k,cls){const el=document.createElement("div");el.className="lbl"+(cls?" "+cls:"");el.style.setProperty("--k",KCOL[k]||k);el.innerHTML=html;return new X.CSS2DObject(el)}
function reg(id,root,k,t,opts){
 opts=opts||{};
 const o={id,root,k,t,pickables:[],labelObj:null,room:opts.room||null,kind:opts.kind||"thing",drag:!!opts.drag,sub:opts.sub||""};
 root.traverse(m=>{if(m.isMesh&&!m.userData.halo){m.userData.oid=id;o.pickables.push(m);pickables.push(m)}});
 if(opts.label!==false){const l=label(esc(t)+(opts.sub?`<small>${esc(opts.sub)}</small>`:""),k,opts.cls);l.position.set(opts.lx||0,opts.ly||3,opts.lz||0);root.add(l);o.labelObj=l;
  l.element.addEventListener("click",e=>{e.stopPropagation();onPick(id)});}
 o.home=root.position.clone();
 OBJ[id]=o;return o;
}
function glowRing(c,r){const m=new T.Mesh(new T.TorusGeometry(r,0.06,8,48),new T.MeshBasicMaterial({color:c,transparent:true,opacity:.0}));m.rotation.x=Math.PI/2;m.position.y=0.08;m.userData.halo=true;return m}
function screenTex(w,h){const cv=document.createElement("canvas");cv.width=w;cv.height=h;const tx=new T.CanvasTexture(cv);tx.colorSpace=T.SRGBColorSpace;tx.anisotropy=4;return {cv,tx}}
function lightBg(c){const n=parseInt(c.slice(1),16),L=v=>{v/=255;return v<=.03928?v/12.92:Math.pow((v+.055)/1.055,2.4)};return .2126*L(n>>16&255)+.7152*L(n>>8&255)+.0722*L(n&255)>.3}
function drawScreen(sc,title,lines,col){
 const x=sc.cv.getContext("2d"),W=sc.cv.width,H=sc.cv.height;
 x.fillStyle="#13203A";x.fillRect(0,0,W,H);x.fillStyle=col||"#4C86FF";x.fillRect(0,0,W,34);
 x.fillStyle=lightBg(col||"#4C86FF")?"#16181D":"#fff";x.font="bold 20px Segoe UI, Arial";x.fillText(title,12,24);
 x.font="17px Consolas, monospace";(lines||[]).forEach((l,i)=>{x.fillStyle=i===0?"#FFB020":"#C9D6FF";x.fillText(l,12,62+i*26)});
 sc.tx.needsUpdate=true;
}
/* the whiteboard: where the room's skills are written */
function whiteboard(w,h,title,cols,col){
 const sc=screenTex(1024,Math.round(1024*h/w));const x=sc.cv.getContext("2d"),W=sc.cv.width,H=sc.cv.height;
 x.fillStyle="#EEF1F6";x.fillRect(0,0,W,H);x.fillStyle=col;x.fillRect(0,0,W,46);
 x.fillStyle=lightBg(col)?"#16181D":"#fff";x.font="bold 28px Segoe UI, Arial";x.fillText(title,18,33);
 const cw=(W-36)/cols.length;
 cols.forEach((c,ci)=>{let y=84;const cx=18+ci*cw;x.fillStyle="#1B1E26";x.font="bold 22px Segoe UI, Arial";x.fillText(c.h,cx,y);y+=12;
  x.strokeStyle=col;x.lineWidth=3;x.beginPath();x.moveTo(cx,y);x.lineTo(cx+cw-24,y);x.stroke();y+=30;
  x.font="20px Consolas, monospace";c.l.forEach(s=>{if(y>H-14)return;x.fillStyle=s.startsWith("@")?"#2F6BFF":"#2B2F37";x.fillText(s.replace(/^@/,""),cx,y);y+=26})});
 const m=new T.Mesh(new T.PlaneGeometry(w,h),new T.MeshBasicMaterial({map:sc.tx,toneMapped:false}));
 const frame=rbox(w+.16,h+.16,.08,.03,mat("#2E333D"));frame.position.z=-.05;const g=new T.Group();g.add(frame,m);g.userData.board=sc;return g;
}

/* ---------- builders ---------- */
function seated(k){
 const g=new T.Group(),c=KCOL[k];
 const seat=rbox(.95,.14,.95,.05,mat("#2E333D"));seat.position.y=.95;g.add(seat);
 const back=rbox(.95,1.05,.12,.05,mat("#2E333D"));back.position.set(0,1.5,.48);g.add(back);
 const post=new T.Mesh(new T.CylinderGeometry(.08,.12,.9,12),mat("#1E2127"));post.position.y=.5;g.add(post);
 const body=new T.Mesh(new T.CapsuleGeometry(.36,.55,6,16),mat(c,{roughness:.35,metalness:.05,emissive:c,emissiveIntensity:.12}));body.position.y=1.45;body.castShadow=true;g.add(body);
 [-.42,.42].forEach(x=>{const a=new T.Mesh(new T.CapsuleGeometry(.11,.5,4,10),mat(c,{emissive:c,emissiveIntensity:.08}));a.rotation.x=Math.PI/2;a.position.set(x,1.5,-.35);g.add(a)});
 const head=new T.Mesh(new T.SphereGeometry(.32,24,16),mat("#F2F4F8",{roughness:.3,emissive:"#F2F4F8",emissiveIntensity:.08}));head.position.y=2.12;head.castShadow=true;g.add(head);
 return g;
}
function standing(k){
 const g=new T.Group(),c=KCOL[k];
 const base=new T.Mesh(new T.CylinderGeometry(.8,.9,.16,32),mat("#262A31"));base.position.y=.08;g.add(base);
 const body=new T.Mesh(new T.CapsuleGeometry(.4,.9,6,16),mat(c,{roughness:.35,metalness:.05,emissive:c,emissiveIntensity:.12}));body.position.y=1.05;body.castShadow=true;g.add(body);
 const head=new T.Mesh(new T.SphereGeometry(.34,24,16),mat("#F2F4F8",{roughness:.3,emissive:"#F2F4F8",emissiveIntensity:.08}));head.position.y=2.02;head.castShadow=true;g.add(head);
 return g;
}
function agent(k,s){
 const g=new T.Group(),c=KCOL[k];s=s||1;
 const pad=new T.Mesh(new T.CylinderGeometry(.6,.68,.1,6),mat("#23262D"));pad.position.y=.05;g.add(pad);
 const padRing=new T.Mesh(new T.TorusGeometry(.64,.03,6,6),mat(c,{emissive:c,emissiveIntensity:.9}));padRing.rotation.x=Math.PI/2;padRing.position.y=.11;g.add(padRing);
 const core=new T.Mesh(new T.IcosahedronGeometry(.42,1),new T.MeshPhysicalMaterial({color:c,emissive:c,emissiveIntensity:.55,roughness:.15,metalness:0,clearcoat:1,clearcoatRoughness:.1,flatShading:true}));core.position.y=1.05;core.userData.bob=true;core.userData.by=1.05;g.add(core);
 const orb=new T.Mesh(new T.TorusGeometry(.66,.03,8,48),mat(c,{emissive:c,emissiveIntensity:.8}));orb.position.y=1.05;orb.rotation.x=1.1;orb.userData.spin=true;g.add(orb);
 g.scale.setScalar(s);return g;
}
function desk(k,wide){
 const g=new T.Group(),W=wide||4.6;
 const top=rbox(W,.22,2.4,.06,mat("#2B2F37",{roughness:.4}));top.position.y=1.5;g.add(top);
 [[-1,-1],[1,-1],[-1,1],[1,1]].forEach(([x,z])=>{const l=new T.Mesh(new T.BoxGeometry(.14,1.4,.14),mat("#1E2127"));l.position.set(x*(W/2-.3),.7,z*.95);l.castShadow=true;g.add(l)});
 const sc=screenTex(512,256);
 const mon=rbox(3.2,1.8,.14,.05,mat("#15171C"));mon.position.set(0,2.75,-.7);g.add(mon);
 const scr=new T.Mesh(new T.PlaneGeometry(3,1.6),new T.MeshBasicMaterial({map:sc.tx,toneMapped:false}));scr.position.set(0,2.75,-.62);g.add(scr);
 const st=new T.Mesh(new T.BoxGeometry(.18,.6,.18),mat("#1E2127"));st.position.set(0,1.9,-.75);g.add(st);
 const kb=rbox(1.8,.06,.6,.02,mat("#3A3F49"));kb.position.set(0,1.65,.3);g.add(kb);
 const tower=rbox(.7,1.6,1.7,.08,mat("#24272E"));tower.position.set(W/2-.35,.8,-.3);g.add(tower);
 const led=new T.Mesh(new T.BoxGeometry(.05,1.2,.05),mat(KCOL[k],{emissive:KCOL[k],emissiveIntensity:1.6}));led.position.set(W/2-.72,.8,.56);g.add(led);
 g.userData.screen=sc;return g;
}
function shelf(n){const g=new T.Group();const w=Math.max(2.2,n*1.5+.4);const top=rbox(w,.12,1.5,.04,mat("#2E333D"));top.position.y=.75;g.add(top);[-1,1].forEach(s=>{const l=new T.Mesh(new T.BoxGeometry(.1,.75,1.3),mat("#1E2127"));l.position.set(s*(w/2-.1),.37,0);g.add(l)});g.userData.w=w;return g}
function roundTable(){
 const g=new T.Group();
 const top=new T.Mesh(new T.CylinderGeometry(1.9,1.9,.16,40),mat("#2B2F37"));top.position.y=1.1;top.castShadow=true;top.receiveShadow=true;g.add(top);
 const leg=new T.Mesh(new T.CylinderGeometry(.2,.4,1.1,16),mat("#1E2127"));leg.position.y=.55;g.add(leg);
 ["#FFB020","#4C86FF","#5FD3C6"].forEach((c,i)=>{const cd=rbox(.7,.05,.45,.02,mat(c,{emissive:c,emissiveIntensity:.25}));cd.position.set(-.8+i*.8,1.22,.1*i);cd.rotation.y=.2*i-.2;g.add(cd)});
 return g;
}
function rack(c){
 const g=new T.Group();
 const b=rbox(1.8,3.2,1.3,.08,mat("#24272E",{metalness:.4,roughness:.35}));b.position.y=1.6;g.add(b);
 for(let i=0;i<6;i++){const u=new T.Mesh(new T.BoxGeometry(1.5,.28,.08),mat("#2E333D"));u.position.set(0,.5+i*.45,.66);g.add(u);const l=new T.Mesh(new T.BoxGeometry(.12,.1,.06),mat(c,{emissive:c,emissiveIntensity:1.3}));l.position.set(-.6,.5+i*.45,.72);l.userData.led=true;g.add(l)}
 const sc=screenTex(512,256);
 const mon=rbox(3.2,1.8,.14,.05,mat("#15171C"));mon.position.set(0,4.1,0);g.add(mon);
 const scr=new T.Mesh(new T.PlaneGeometry(3,1.6),new T.MeshBasicMaterial({map:sc.tx,toneMapped:false}));scr.position.set(0,4.1,.08);g.add(scr);
 g.userData.screen=sc;return g;
}
function vault(){
 const g=new T.Group();const c=KCOL.enforce;
 const b=rbox(2.8,2.6,2.4,.15,mat("#2A2D35",{metalness:.5,roughness:.3}));b.position.y=1.3;g.add(b);
 const dial=new T.Mesh(new T.TorusGeometry(.5,.09,12,40),mat(c,{emissive:c,emissiveIntensity:1}));dial.position.set(0,1.4,1.22);g.add(dial);
 const stripe=new T.Mesh(new T.BoxGeometry(2.82,.08,2.42),mat(c,{emissive:c,emissiveIntensity:1.2}));stripe.position.y=.4;g.add(stripe);
 return g;
}
function scanner(){
 const g=new T.Group(),c=KCOL.enforce;
 [-1.4,1.4].forEach(x=>{const p=rbox(.5,3.4,.7,.08,mat("#2A2E36"));p.position.set(x,1.7,0);g.add(p)});
 const beam=rbox(3.4,.5,.8,.1,mat("#2A2E36"));beam.position.y=3.6;g.add(beam);
 const scan=new T.Mesh(new T.PlaneGeometry(2.3,3),new T.MeshBasicMaterial({color:c,transparent:true,opacity:.1,side:T.DoubleSide}));scan.position.y=1.7;g.add(scan);
 const lamp=new T.Mesh(new T.SphereGeometry(.3,20,14),mat(c,{emissive:c,emissiveIntensity:1.2}));lamp.position.y=4.2;g.add(lamp);
 return g;
}
/* ---------- the offices ---------- */
const WALL_H=2.6,WALL_T=.26;
const RG={};            // room id -> {g,r,ws:{},agents:{},board}
function wallMesh(len,c){const g=new T.Group();const w=rbox(len,WALL_H,WALL_T,.04,mat("#2E333D",{roughness:.8}));w.position.y=WALL_H/2;g.add(w);const cap=new T.Mesh(new T.BoxGeometry(len,.06,WALL_T+.04),mat(c,{emissive:c,emissiveIntensity:.9}));cap.position.y=WALL_H+.03;g.add(cap);return g}
function buildRoom(r){
 const g=new T.Group();g.position.set(r.x,0,r.z);world.add(g);const c=KCOL[r.k];
 const slab=rbox(r.w,.35,r.d,.12,mat("#1C1F25",{roughness:.7}));slab.position.y=.17;slab.castShadow=false;g.add(slab);
 const tint=new T.Mesh(new T.PlaneGeometry(r.w-.5,r.d-.5),new T.MeshStandardMaterial({color:c,transparent:true,opacity:.08,roughness:1}));tint.rotation.x=-Math.PI/2;tint.position.y=.355;g.add(tint);
 const rim=new T.LineSegments(new T.EdgesGeometry(new T.PlaneGeometry(r.w-.3,r.d-.3)),new T.LineBasicMaterial({color:c,transparent:true,opacity:.5}));rim.rotation.x=-Math.PI/2;rim.position.y=.36;g.add(rim);
 const walls=r.open==="s"?["n","e","w"]:r.open==="w"?["n","e","s"]:r.open==="n"?["e","w","s"]:[];
 walls.forEach(side=>{let w;if(side==="n"||side==="s"){w=wallMesh(r.w,c);w.position.set(0,.35,(side==="n"?-1:1)*(r.d/2-WALL_T/2))}else{w=wallMesh(r.d,c);w.rotation.y=Math.PI/2;w.position.set((side==="e"?1:-1)*(r.w/2-WALL_T/2),.35,0)}g.add(w)});
 if(r.id==="floor"){for(let i=1;i<5;i++){const p=rbox(.16,1.3,9,.03,mat("#2E333D",{roughness:.8}));p.position.set(-26+i*13-6.5,.35+.65,0);g.add(p)}}
 const lx=r.open==="w"?r.w/2-1.4:-r.w/2+2.4,lz=r.open==="w"?-r.d/2+1.2:-r.d/2+1.1;
 const o=reg(r.id,g,r.k,r.t,{kind:"room",sub:r.sub,cls:"zone",lx,ly:WALL_H+1.3,lz,label:true});
 RG[r.id]={g,r,ws:{},agents:{}};return g;
}
ROOMS.forEach(buildRoom);
function roomSkills(rid){
 const people=Object.keys(PEOPLE).filter(p=>PEOPLE[p].room===rid),ag=Object.keys(INST).filter(i=>INST[i].room===rid);
 const cols=[];
 if(rid==="floor"){const u=[];people.forEach(p=>PEOPLE[p].skills.forEach(s=>{if(!u.includes(s))u.push(s)}));cols.push({h:"Developers 1–5 — skills",l:u.slice(0,14)});cols.push({h:"the coder's hats",l:Object.keys(HATS).flatMap(h=>["@"+h].concat(HATS[h].slice(0,3).map(s=>"  "+s)))})}
 else people.forEach(p=>{const P=PEOPLE[p];if(!P.skills.length&&!P.does.length)return;cols.push({h:P.t+" — skills",l:P.skills.length?P.skills:["(no AI skills: decides and signs)"]})});
 if(ag.length){const seen=new Set();const l=[];ag.forEach(i=>{const a=INST[i].a;if(seen.has(a))return;seen.add(a);l.push("@"+a+(INST[i].hat?" ("+INST[i].hat+")":""));AGENTS[a].skills.slice(0,4).forEach(s=>l.push("  "+s))});cols.push({h:"agents · their skills",l})}
 return cols;
}
function addBoard(rid,title){const R=RG[rid],r=R.r,c=KCOL[r.k];const cols=roomSkills(rid);if(!cols.length)return;
 const w=Math.min(r.w-2.4,cols.length>1?9.5:6.5),h=w*.42;const b=whiteboard(w,h,title||("Skills · "+r.t),cols,c);
 if(r.open==="w"){b.rotation.y=-Math.PI/2;b.position.set(r.w/2-WALL_T-.05,.35+WALL_H/2+.25,0)}else{b.position.set(0,.35+WALL_H/2+.25,-r.d/2+WALL_T+.05)}
 R.g.add(b);R.board=b;b.traverse(m=>{if(m.isMesh){m.userData.oid=rid;pickables.push(m)}})}

/* ---------- workstations: a person, their desk, their agents on a shelf ---------- */
const AG={};            // instance id -> {root,...} (also in OBJ)
function workstation(pid,opts){
 opts=opts||{};const P=PEOPLE[pid],R=RG[P.room],r=R.r;
 const g=new T.Group();g.position.set(P.pos[0],.35,P.pos[1]);if(opts.rot)g.rotation.y=opts.rot;R.g.add(g);
 let d=null;
 if(opts.table){d=roundTable();g.add(d)}else if(opts.standing){const s=standing(P.k);g.add(s)}else{d=desk(P.k,opts.wide);g.add(d);const s=seated(P.k);s.position.set(0,0,1.75);g.add(s)}
 g.add(glowRing("#FFB020",opts.table?2.6:3.2));
 const o=reg(pid,g,P.k,P.t,{kind:"person",room:P.room,sub:P.sub||"",ly:opts.table?3.4:4.5,drag:true});
 if(d&&d.userData.screen)o.screen=d.userData.screen;
 R.ws[pid]=g;return g;
}
function agentShelf(rid,ids,x,z,rot,scale){
 const R=RG[rid],n=ids.length,sh=shelf(n);sh.position.set(x,.35,z);if(rot)sh.rotation.y=rot;R.g.add(sh);
 const w=sh.userData.w;
 ids.forEach((iid,i)=>{const I=INST[iid],A=AGENTS[I.a],big=/code$/.test(iid);const a=agent(A.k,(scale||.62)*(big?1.25:1));a.position.set(-w/2+.9+i*((w-1.8)/Math.max(1,n-1)||0),.81,0);sh.add(a);
  const t=I.t||I.a;const o=reg(iid,a,A.k,t,{kind:"agent",room:rid,ly:2.1,cls:"ag",label:true});o.inst=I;AG[iid]=o});
 return sh;
}
function agentPad(rid,ids,x,z,scale){const R=RG[rid];ids.forEach((iid,i)=>{const I=INST[iid],A=AGENTS[I.a];const a=agent(A.k,scale||.7);a.position.set(x+i*1.7,.35,z);R.g.add(a);const o=reg(iid,a,A.k,I.t||I.a,{kind:"agent",room:rid,ly:2.3,cls:"ag"});o.inst=I;AG[iid]=o})}

/* business */
workstation("biz",{wide:3.6});
/* analysis: BA + PO, three agents on the shelf, the whiteboard */
workstation("ba");workstation("po",{wide:3.6});agentShelf("ba",["poa","bana","dchk"],0,-3.3);addBoard("ba");
/* architecture */
workstation("sa");agentShelf("sa",["saa","critS","secD"],0,-3.3);addBoard("sa");
/* the lead */
workstation("lead");agentShelf("lead",["split","la","prvL","critL"],0,-3.3);addBoard("lead");
/* scrum master + the factory vault */
PEOPLE.pm.pos=[-1.8,0];workstation("pm");agentShelf("pm",["sm","res"],-1.8,-3.3);
{const v=vault();v.position.set(3.9,.35,.2);RG.pm.g.add(v);reg("fac",v,"enforce","Factory repo",{kind:"thing",room:"pm",sub:"rules · skills · hooks, by PR",ly:3.6})}
addBoard("pm");
/* the developer floor: five workstations, each with its five agents */
[1,2,3,4,5].forEach(n=>{const d="d"+n;workstation(d);agentShelf("floor",[d+"code",d+"spec",d+"rev",d+"ver",d+"crit"],PEOPLE[d].pos[0],-3.4,0,.5);
 const post=new T.Group();const pole=new T.Mesh(new T.CylinderGeometry(.08,.1,1.6,10),mat("#2E333D"));pole.position.y=.8;post.add(pole);const flag=rbox(.9,.5,.06,.04,mat("#2F6BFF",{emissive:"#2F6BFF",emissiveIntensity:.7}));flag.position.set(.45,1.4,0);post.add(flag);post.position.set(PEOPLE[d].pos[0]+3.4,.35,2.2);post.visible=false;RG.floor.g.add(post);
 const l=label("","writer","br");l.position.set(.4,1.9,0);post.add(l);RG.floor["post"+n]={g:post,l}});
addBoard("floor","Skills · the developers and their agents");
/* test environment */
{const rk=rack(KCOL.env);rk.rotation.y=-Math.PI/2;rk.position.set(3.2,.35,0);RG.test.g.add(rk);RG.test.rack=rk;agentPad("test",["tq"],-1.2,2.2,.6)}
/* QA */
PEOPLE.qae.pos=[-.5,.9];workstation("qae",{rot:-Math.PI/2});
{const rk=rack(KCOL.env);rk.rotation.y=-Math.PI/2;rk.position.set(4.2,.35,-2.3);RG.qa.g.add(rk);RG.qa.rack=rk;agentShelf("qa",["tcw","e2e","qv"],4.6,1.2,Math.PI/2)}
addBoard("qa");
/* UAT: a round table, two business users, the uat-assistant */
{const t=roundTable();t.position.set(-.5,.35,.6);RG.uat.g.add(t);RG.uat.table=t;t.traverse(m=>{if(m.isMesh){m.userData.oid="uat";pickables.push(m)}})}
workstation("u1",{standing:true});workstation("u2",{standing:true});agentPad("uat",["uata"],-.5,-2.9,.65);
{const rk=rack(KCOL.env);rk.rotation.y=-Math.PI/2;rk.position.set(4.4,.35,-2);RG.uat.g.add(rk);RG.uat.rack=rk}
addBoard("uat");
/* pre-production */
{const rk=rack(KCOL.env);rk.rotation.y=-Math.PI/2;rk.position.set(3.6,.35,.2);RG.pre.g.add(rk);RG.pre.rack=rk;agentPad("pre",["rela"],-1.5,-2.2,.65)}
addBoard("pre");
/* GRC: the officer, the scanner gate, two agents */
PEOPLE.grco.pos=[-1.4,1.4];workstation("grco",{rot:-Math.PI/2});
{const s=scanner();s.rotation.y=Math.PI/2;s.position.set(4,.35,0);RG.grc.g.add(s);RG.grc.scan=s;s.traverse(m=>{if(m.isMesh){m.userData.oid="grc";pickables.push(m)}});agentPad("grc",["vt","secR"],-2.2,-2.6,.6)}
addBoard("grc");
/* production: the vault and the monitoring screen */
{const v=vault();v.position.set(3.2,.35,.8);RG.prod.g.add(v);v.traverse(m=>{if(m.isMesh){m.userData.oid="prod";pickables.push(m)}});const rk=rack(KCOL.enforce);rk.rotation.y=-Math.PI/2;rk.position.set(-1.6,.35,-2);RG.prod.g.add(rk);RG.prod.rack=rk}

/* ---------- Azure DevOps: the Boards wall, the branch board, the Pipelines gate ---------- */
const COLX=i=>-5+i*2;
const boardsG=new T.Group();
(function(){
 const wall=rbox(12.6,5.6,.3,.1,mat("#1F232A"));wall.position.y=3;boardsG.add(wall);
 const head=new T.Mesh(new T.BoxGeometry(12.6,.5,.32),mat("#5FD3C6",{emissive:"#5FD3C6",emissiveIntensity:.5}));head.position.y=5.55;boardsG.add(head);
 COLS.forEach((c,i)=>{if(i){const d=new T.Mesh(new T.BoxGeometry(.04,4.6,.32),mat("#343943"));d.position.set(COLX(i)-1,2.8,0);boardsG.add(d)}
  const l=label(esc(c),"system");l.element.style.fontSize="10.5px";l.element.style.pointerEvents="none";l.position.set(COLX(i),5,.3);boardsG.add(l)});
 boardsG.add(glowRing("#FFB020",5));
 boardsG.position.set(-22.5,.35,0);RG.devops.g.add(boardsG);
})();
reg("boards",boardsG,"system","Azure Boards",{kind:"system",room:"devops",sub:"the sprint board · the lock",ly:6.8});
const cardMeshes={};
CARDS.forEach(cd=>{const sc=screenTex(256,64);const x=sc.cv.getContext("2d");x.fillStyle="#22262D";x.fillRect(0,0,256,64);x.fillStyle=KCOL[cd.k];x.fillRect(0,0,12,64);x.fillStyle="#F2F4F8";x.font="bold 22px Segoe UI, Arial";x.fillText(cd.t.slice(0,22),22,40);sc.tx.needsUpdate=true;
 const m=new T.Mesh(new T.BoxGeometry(1.8,.45,.06),[mat("#22262D"),mat("#22262D"),mat("#22262D"),mat("#22262D"),new T.MeshBasicMaterial({map:sc.tx,toneMapped:false}),mat("#22262D")]);
 m.visible=false;m.position.set(0,4.4,.2);boardsG.add(m);m.userData.oid="boards";pickables.push(m);cardMeshes[cd.id]=m});

/* the branch board: main, the sprint branch, five task lanes, the environment branches, the tag, the hotfix */
const reposG=new T.Group();const BR={};const beadG=new T.Group();const prG=new T.Group();
function tube(pts,c,r){const cv=new T.CatmullRomCurve3(pts,false,"centripetal",.0);const m=new T.Mesh(new T.TubeGeometry(cv,Math.max(8,pts.length*8),r||.08,10,false),mat(c,{emissive:c,emissiveIntensity:.9}));m.userData.curve=cv;return m}
function V(x,y,z){return new T.Vector3(x,y,z||0)}
(function(){
 const panel=rbox(17,7.6,.3,.1,mat("#1F232A"));panel.position.y=3.9;reposG.add(panel);
 const head=new T.Mesh(new T.BoxGeometry(17,.5,.32),mat("#2F6BFF",{emissive:"#2F6BFF",emissiveIntensity:.5}));head.position.y=7.45;reposG.add(head);
 const Z=.22;
 const add=(key,mesh,lbl,lx,ly,k)=>{mesh.position.z=Z;reposG.add(mesh);const l=label(lbl,k||"system","br");l.element.style.pointerEvents="none";l.position.set(lx,ly,Z+.2);reposG.add(l);BR[key]={m:mesh,l};return mesh};
 add("main",tube([V(-7.6,6.3),V(7.6,6.3)],"#2F6BFF",.1),"main (protected)",-5.6,6.75);
 add("sprint",tube([V(-5.6,6.3),V(-5.2,5.9),V(-4.9,5.0),V(6.0,5.0),V(6.3,5.9),V(6.6,6.3)],"#5FD3C6",.09),"sprint/07",-3.8,5.45);
 const FC=["#4C86FF","#5FD3C6","#FFB020","#B48CFF","#8FB3FF"];
 for(let n=1;n<=5;n++){const y=3.9-(n-1)*.62,x0=-4.4+(n-1)*.55,x1=-.2+(n-1)*1.1;
  add("f"+n,tube([V(x0-.5,5.0),V(x0-.2,4.6),V(x0,y),V(x1,y),V(x1+.3,4.6),V(x1+.6,5.0)],FC[n-1],.07),"",x0+.15,y+.38,"writer");
  const ring=new T.Mesh(new T.TorusGeometry(.26,.06,10,30),mat("#FFB020",{emissive:"#FFB020",emissiveIntensity:1.2}));ring.position.set(x1+.6,5.0,Z);reposG.add(ring);BR["f"+n].ring=ring;BR["f"+n].y=y;BR["f"+n].x=[x0,x1]}
 [["development",5.6],["testing",5.0],["qa",4.4]].forEach(([n,y],i)=>{add("env"+i,tube([V(7.0,6.3),V(7.5,6.0),V(7.9,y)],"#4CD08A",.06),n,7.2,y-.05,"env")});
 const flag=new T.Group();const pole=new T.Mesh(new T.CylinderGeometry(.04,.04,1.2,8),mat("#F2F4F8"));pole.position.y=.6;flag.add(pole);const fl=rbox(.9,.42,.05,.03,mat("#FFB020",{emissive:"#FFB020",emissiveIntensity:.8}));fl.position.set(.45,.95,0);flag.add(fl);flag.position.set(6.8,6.3,Z);
 add("tag",flag,"v1.8",6.4,7.35,"advisory");BR.tag.l.position.set(7.3,7.6,Z+.2);
 add("hot",tube([V(6.9,6.3),V(7.0,6.8),V(7.3,7.1),V(8.2,7.1),V(8.4,6.8),V(8.5,6.3)],"#FF7A6B",.06),"hotfix/<id>",7.0,7.5,"enforce");
 reposG.add(beadG,prG,glowRing("#FFB020",6.6));
 reposG.position.set(1.5,.35,0);RG.devops.g.add(reposG);
})();
reg("repos",reposG,"system","Azure Repos · branches",{kind:"system",room:"devops",sub:"main · sprint/NN · feature/<id> · tag",ly:8.6});
/* Pipelines gate */
const ciG=new T.Group();let lamp;
(function(){
 [-1.5,1.5].forEach(x=>{const p=rbox(.6,3.6,.8,.08,mat("#2A2E36"));p.position.set(x,1.8,0);ciG.add(p)});
 const beam=rbox(3.8,.6,.9,.1,mat("#2A2E36"));beam.position.y=3.8;ciG.add(beam);
 lamp=new T.Mesh(new T.SphereGeometry(.42,24,16),mat("#555B66",{emissive:"#000",emissiveIntensity:1.6}));lamp.position.y=4.6;ciG.add(lamp);
 const scan=new T.Mesh(new T.PlaneGeometry(2.4,3.2),new T.MeshBasicMaterial({color:"#5FD3C6",transparent:true,opacity:.08,side:T.DoubleSide}));scan.position.y=1.8;ciG.add(scan);
 const sc=screenTex(512,256);const mon=rbox(3.4,1.9,.14,.05,mat("#15171C"));mon.position.set(4.4,2.6,0);ciG.add(mon);const scr=new T.Mesh(new T.PlaneGeometry(3.2,1.7),new T.MeshBasicMaterial({map:sc.tx,toneMapped:false}));scr.position.set(4.4,2.6,.08);ciG.add(scr);ciG.userData.screen=sc;
 ciG.add(glowRing("#FFB020",2.6));
 ciG.position.set(24,.35,0);RG.devops.g.add(ciG);
})();
reg("ci",ciG,"system","Pipelines",{kind:"system",room:"devops",sub:"validate every PR · deploy every branch",ly:5.8});
addBoard("devops","Azure DevOps · policies and branches");
OBJ.boards.screen=null;

/* ---------- skill chips (shown in a room, or on demand) ---------- */
const chipSets=[];
function addChips(parent,skills,y,radius,stack,hooks){
 const grp=new T.Group();grp.position.y=y;parent.add(grp);
 const all=skills.map(t=>[t,""]).concat((hooks||[]).map(t=>[t,"hk"]));
 const list=all.length>8?all.slice(0,7).concat([["+"+(all.length-7)+" more · see the inspector","more"]]):all;
 list.forEach(([s,c],i)=>{const el=document.createElement("div");el.className="chip"+(c?" "+c:"");el.textContent=s;const o=new X.CSS2DObject(el);
  if(stack)o.position.set(stack.x,i*.58,stack.z);else{const a=i/list.length*Math.PI*2;o.position.set(Math.cos(a)*radius,(i%2)*.3,Math.sin(a)*radius)}
  grp.add(o)});
 grp.visible=false;chipSets.push(grp);return grp;
}
const chipOf={};
Object.keys(PEOPLE).forEach(id=>{const P=PEOPLE[id];if(!P.skills.length)return;const hk=(P.hooks||[]).map(h=>h.split(":")[0]);chipOf[id]=addChips(OBJ[id].root,P.skills,3.6,0,{x:3.1,z:-1.2},hk)});
Object.keys(AG).forEach(id=>{const A=AGENTS[INST[id].a];const sk=INST[id].hat?HATS[INST[id].hat]:A.skills;chipOf[id]=addChips(AG[id].root,sk,2.4,0,{x:.9,z:-.6})});
let showAll=false,zoomRoom=null;
function syncVis(){
 Object.keys(AG).forEach(id=>{const o=AG[id];const on=showAll||selId===id||(zoomRoom&&o.room===zoomRoom)||(selId&&PEOPLE[selId]&&PEOPLE[selId].agents.includes(id));if(o.labelObj)o.labelObj.visible=!!on});
 Object.entries(chipOf).forEach(([id,g])=>{g.visible=!!(showAll||selId===id)});
 dirty=true;
}

/* ---------- tokens ---------- */
const tokObj={};
Object.keys(TOKS).forEach(k=>{const c=TOKS[k].c;const m=new T.Mesh(new T.SphereGeometry(.42,24,16),new T.MeshStandardMaterial({color:c,emissive:c,emissiveIntensity:1.0,roughness:.3}));m.visible=false;m.userData.nofade=true;scene.add(m);
 const l=label(TOKS[k].l,c,"tok");l.userData.tok=true;l.position.y=.85;m.add(l);tokObj[k]={m,l}});

/* ---------- anchors ---------- */
const _v=new T.Vector3();
function anchor(id){
 const o=OBJ[id];if(!o)return new T.Vector3();
 if(o.kind==="room"){const R=RG[id];if(R.rack)return R.rack.localToWorld(new T.Vector3(0,5.4,0));if(id==="floor")return o.root.localToWorld(new T.Vector3(0,3.5,-4));return o.root.localToWorld(new T.Vector3(0,3.2,-2))}
 const h={boards:[0,6.2,.6],repos:[0,8.0,0],ci:[0,5.3,0],fac:[0,3.2,0]}[id];
 if(h)return o.root.localToWorld(new T.Vector3(...h));
 if(o.kind==="agent"){o.root.getWorldPosition(_v);return _v.clone().add(new T.Vector3(0,1.6,0))}
 return o.root.localToWorld(new T.Vector3(0,3.0,0));
}

/* ---------- state ---------- */
function stateAt(k){
 const st={tok:{},cards:{},commits:0,prs:0,ci:"idle",pc:{},branch:{},bl:{}};
 for(let i=0;i<k;i++){const s=STEPS[i];
  for(const t in (s.tok||{})){const v=s.tok[t];st.tok[t]=v&&v.at?{at:v.at,l:v.l||(st.tok[t]&&st.tok[t].l)||TOKS[t].l}:null}
  Object.assign(st.cards,s.cards||{});Object.assign(st.pc,s.pc||{});Object.assign(st.branch,s.branch||{});Object.assign(st.bl,BL[i+1]||{});
  if(s.commits!=null)st.commits=s.commits;if(s.prs!=null)st.prs=s.prs;if(s.ci)st.ci=s.ci;}
 return st;
}
function tokPos(st,t){
 const at=st.tok[t]&&st.tok[t].at;if(!at)return null;
 const same=Object.keys(TOKS).filter(k=>st.tok[k]&&st.tok[k].at===at);const i=same.indexOf(t);
 return anchor(at).add(new T.Vector3((i-(same.length-1)/2)*1,0,0));
}
function arc(a,b){const mid=a.clone().lerp(b,.5);mid.y+=1.5+a.distanceTo(b)*.14;return new T.QuadraticBezierCurve3(a,mid,b)}
/* ---------- step edges: streaming packets ---------- */
const edgeG=new T.Group();scene.add(edgeG);
let edges=[];
const DOTG=new T.SphereGeometry(.11,10,8),DOTM=new T.MeshBasicMaterial({color:"#FFD27A"});
function buildEdges(step){
 edgeG.children.forEach(o=>{if(o.isLine){o.geometry.dispose();o.material.dispose()}});edgeG.clear();edges=[];if(!step)return;
 step.e.forEach(([a,b])=>{if(!OBJ[a]||!OBJ[b])return;
  const geo=new T.BufferGeometry().setFromPoints(new Array(40).fill(0).map(()=>new T.Vector3()));
  const line=new T.Line(geo,new T.LineBasicMaterial({color:"#FFB020",transparent:true,opacity:.55}));line.userData.nofade=true;edgeG.add(line);
  const dots=[];for(let i=0;i<6;i++){const d=new T.Mesh(DOTG,DOTM);d.userData.nofade=true;edgeG.add(d);dots.push(d)}
  edges.push({a,b,line,dots});
 });
}
const akey=(...v)=>v.map(x=>x.x.toFixed(2)+","+x.y.toFixed(2)+","+x.z.toFixed(2)).join(";");
function updateEdges(t){
 edges.forEach(e=>{const A=anchor(e.a),B=anchor(e.b),key=akey(A,B);
  if(key!==e.key){e.key=key;e.c=arc(A,B);const pos=e.line.geometry.attributes.position;e.c.getPoints(39).forEach((p,i)=>pos.setXYZ(i,p.x,p.y,p.z));pos.needsUpdate=true;e.line.geometry.computeBoundingSphere()}
  e.dots.forEach((d,i)=>{const u=reduce()?i/6:((t*0.00025*(+speedSel.value))+i/6)%1;d.position.copy(e.c.getPoint(u))})});
}

/* ---------- relations ---------- */
const REL={};
const rel=(a,b)=>{if(!OBJ[a]||!OBJ[b]||a===b)return;(REL[a]=REL[a]||new Set()).add(b);(REL[b]=REL[b]||new Set()).add(a)};
STEPS.forEach(s=>s.e.forEach(([a,b])=>rel(a,b)));
Object.keys(INST).forEach(i=>{rel(i,INST[i].owner);rel(i,INST[i].room)});
Object.keys(PEOPLE).forEach(p=>rel(p,PEOPLE[p].room));
["boards","repos","ci"].forEach(s=>rel(s,"devops"));rel("fac","pm");
const relG=new T.Group();scene.add(relG);
function clearRel(){relG.children.forEach(l=>{l.geometry.dispose();l.material.dispose()});relG.clear();dirty=true}
function showRelations(id){clearRel();[...(REL[id]||[])].filter(r=>OBJ[r]).forEach(r=>{const geo=new T.BufferGeometry().setFromPoints(new Array(30).fill(0).map(()=>new T.Vector3()));const l=new T.Line(geo,new T.LineDashedMaterial({color:"#8FB3FF",dashSize:.5,gapSize:.35,transparent:true,opacity:.7}));l.userData.to=r;l.userData.nofade=true;relG.add(l)})}
function updateRelations(){if(!selId)return;relG.children.forEach(l=>{const A=anchor(selId),B=anchor(l.userData.to),key=akey(A,B);if(key===l.userData.key)return;l.userData.key=key;const pos=l.geometry.attributes.position;arc(A,B).getPoints(29).forEach((p,i)=>pos.setXYZ(i,p.x,p.y,p.z));pos.needsUpdate=true;l.computeLineDistances();l.geometry.computeBoundingSphere()})}

/* ---------- presentation tables per step ---------- */
const DAY={9:0,10:1,11:1,12:1,13:1,14:2,15:2,16:3,17:3,18:4,19:5,20:8,21:15,22:3,23:4,24:6,25:8,26:9,27:10,28:11,29:15};
const SPR=k=>k>=22?8:7;
const TR={7:["AB#1205 design","PR 37","3f9a1c2","sprint/07 @ 5d0b7f1","PR validation #37"],16:["AB#1212","PR 41","7b2e0d4","sprint/07 @ c2d81f5","PR validation #41 · Test deployed"],18:["AB#1220 bugfix","PR 42","a91c0e7","sprint/07 @ e02f6b3","PR validation #42 · Test redeployed"],20:["AB#1210 · AB#1211","PR 44 · PR 46","e5b7a90 · 48aa0c3","sprint/07 @ 9a04be3","#44, then #46 revalidated on the new sprint/07"],21:["sprint/07 → main · development · testing · qa","PR 47–50","9a04be3","main @ 1f6c2d8","CHECK whole · testing and qa deployed"],23:["AB#1230 bugfix","PR 51","b77d2a1","sprint/08 @ 0c4e9f2","PR validation #51"],28:["hotfix v1.8.1","PR 60","d3e1a55","main @ 77ab9c0","validation #60 · promoted, shortened"]};
const CIT={7:"design PR validation green",14:"PR validation #41 running",15:"PR validation #41 green",16:"sprint/07 → Test deployed",17:"Test: smoke green",18:"#42 green · Test redeployed",19:"PR #44, #46 running",20:"#44, #46 green · Test deployed",21:"CHECK whole · testing, qa deployed",22:"QA environments up",23:"PR #51 green (sprint/08)",24:"v1.8-rc → UAT",25:"v1.8-rc → pre-production",26:"scans on pre-production",27:"v1.8 → production · smoke green",28:"hotfix v1.8.1 promoted",29:"idle"};
const STAGES=[["test","Test"],["qa","QA"],["uat","UAT"],["pre","Pre-prod"],["grc","GRC"],["prod","Prod"]];
const STAGE_AT=k=>k>=27?5:k>=26?4:k>=25?3:k>=24?2:k>=21?1:k>=16?0:-1;
function monText(id,k,st){
 const L=(...a)=>a;
 switch(id){
  case "biz":return k>=27?L("v1.8 live","cancel works"):k>=24?L("UAT scripts","running them"):k>=1?L("request sent","cancel before shipping"):L("no request yet");
  case "ba":return k>=24?L("UAT scripts drafted","uat-script"):k>=17?L("internal test","walk-through on Test"):k>=4?L("clarifications answered","Feature Ready"):k>=3?L("stories 1203, 1204","Given/When/Then"):k>=2?L("AB#1200 outcome brief"):L("inbox");
  case "po":return k>=27?L("Feature accepted"):k>=24?L("UAT sign-off"):k>=2?L("priority: high","non-goals set"):L("backlog");
  case "sa":return k>=7?L("design merged","baseline 5d0b7f1"):k>=6?L("ARGUE.md: 5 findings","3 accepted · 1 to PO"):k>=5?L("design.md · ADR-031","contract: cancel + event"):L("no design item");
  case "lead":return k>=28?L("hotfix path","v1.8.1"):k>=27?L("release v1.8","approve production"):k>=21?L("sprint end: 4 PRs","CHECK whole"):k>=20?L("merge turns: 44, 46"):k>=16?L("merge turn: PR 41"):k>=15?L("review PR 41","Codex + pr-reviewer"):k>=9?L("sprint/07 planned","rank · assign by name"):k>=8?L("items.json → 3 tasks"):k>=7?L("approve design PR 37"):L("triage queue");
  case "pm":return k>=29?L("retro metrics","DORA"):k>=10?L("digest: claims, runs","stale: none"):k>=9?L("sprint 07 plan","digest from tomorrow"):L("backlog refinement");
  case "qae":return k>=25?L("pre-prod regression","full suite"):k>=23?L("re-test AB#1230"):k>=22?L("e2e run #118","1 High: AB#1230"):k>=21?L("cases ready","QA env deployed"):k>=9?L("test plan: sprint 07"):L("test plan");
  case "grco":return k>=27?L("GRC approved","v1.8"):k>=26?L("scans: 1 High CVE","re-scan after fix"):L("no release in review");
 }
 const m=/^d([1-5])$/.exec(id);if(m){const n=+m[1],it=st.pc[n],c=st.cards[{1:"A",2:"B",3:"C"}[n]];const txt={Active:"claimed · building",["In review"]:"PR open · in review",Merged:"merged · prove on Test",Closed:"closed with evidence",Ready:"ready · in my queue"}[c]||(it?"claimed · building":"no item yet");
  const br=st.bl["f"+n];return it?L(it,txt).concat(br&&st.branch["f"+n]?[br]:[]):L("no item yet","open My queue")}
 return L("");
}
function envText(id,k){
 switch(id){
  case "test":return k>=20?["sprint/07 @ 9a04be3","deployed · smoke green"]:k>=18?["sprint/07 @ e02f6b3","redeployed"]:k>=16?["sprint/07 @ c2d81f5","deployed · smoke green"]:["sprint/06","idle"];
  case "qa":return k>=23?["qa @ 1f6c2d8","re-test AB#1230"]:k>=21?["testing, qa @ 1f6c2d8","deployed"]:["sprint 06 build","idle"];
  case "uat":return k>=24?["v1.8-rc","UAT running"]:["v1.7","idle"];
  case "pre":return k>=26?["v1.8-rc","scans running"]:k>=25?["v1.8-rc","regression running"]:["v1.7","idle"];
  case "prod":return k>=28?["v1.8.1","hotfix released"]:k>=27?["v1.8","released · monitoring"]:["v1.7","monitoring"];
 }return [""];
}

/* ---------- UI: boards pane ---------- */
const PTS={C:3,A:5,B:3,G1:1,G2:1},TOTAL=12;
const boardsPane=$("boardsPane");
function renderBoards(st,k){
 const day=DAY[k]||0,spr=SPR(k);
 const sprintCards=spr===7?["C","A","B","G1"]:["G2"];
 const left=s2=>sprintCards.reduce((a,c)=>a+(s2.cards[c]&&s2.cards[c]!=="Closed"?PTS[c]:0),0);
 const remaining=left(st);const total=spr===7?TOTAL:1;
 const phase=k<9?"Backlog refinement (before the sprint)":`Sprint ${String(spr).padStart(2,"0")} · day ${day} of 15`;
 const asg=id=>!["A","B","C"].includes(id)||k>=9;
 const burn=[];if(spr===7)for(let d=1;d<=15;d++){let r=null;if(day&&d<=day){const kk=Object.keys(DAY).map(Number).filter(x=>x<=21&&DAY[x]<=d&&x<=k);if(kk.length){r=left(stateAt(Math.max(...kk)))}}burn.push(r)}
 const W=250,H=54,px=d=>8+(d-1)*(W-16)/14,py=v=>6+(1-v/total)*(H-14);
 const ideal=`M${px(1)},${py(total)} L${px(15)},${py(0)}`;
 const act=burn.map((v,i)=>v==null?null:[px(i+1),py(v)]).filter(Boolean);
 const actual=act.length?"M"+act.map(p=>p.join(",")).join(" L"):"";
 const lanes=COLS.map(c=>{const ids=CARDS.filter(cd=>st.cards[cd.id]===c);
  return `<div class="lane"><h3><span>${esc(c)}</span><span>${ids.length}</span></h3><div class="drop">${ids.map(cd=>`<button class="card" data-card="${cd.id}" style="--k:${KCOL[cd.k]}"><span class="id">AB#${cd.t.split(" ")[0]}</span><span class="tt">${esc(cd.t.split(" ").slice(1).join(" "))}</span><span class="av" style="--k:${asg(cd.id)?KCOL[cd.own[1]]:"#555B66"}" title="${asg(cd.id)?"Assigned":"Unassigned"}">${asg(cd.id)?cd.own[0]:"–"}</span><span class="meta">${k>=9&&cd.rank?"rank "+cd.rank+" · ":""}${cd.pts?cd.pts+" pts · ":""}${esc(cd.kind)}</span></button>`).join("")}</div></div>`}).join("");
 const tr=TR[k];
 const turn=tr?`<b>Merge turn</b> · ${esc(tr[0])} · ${esc(tr[1])}<br>merger: Lead · source ${esc(tr[2])} → ${esc(tr[3])}<br>${esc(tr[4])}<br><small style="color:var(--muted)">Sample IDs and SHAs, for illustration.</small>`:"";
 const sa=STAGE_AT(k);
 const train=k>=16?`<div class="train" aria-label="Release train"><b>Release v1.8</b><div class="stg">${STAGES.map(([id,t],i)=>`<button data-room="${id}" class="${i<sa?"d":i===sa?"t":""}">${t}</button>`).join("")}</div></div>`:"";
 boardsPane.innerHTML=`<h2>Azure Boards</h2><p class="sub">Team Factory · Feature AB#1200 "cancel an order before it ships"</p>
 <div class="sprint"><div class="row"><span class="ph">${esc(phase)}</span><span style="color:var(--muted);font-size:12px">${day?remaining+" / "+total+" pts left":""}</span></div>
 <div class="days" aria-hidden="true">${Array.from({length:15},(_,i)=>`<i class="${i+1<day?"d":i+1===day?"t":""}"></i>`).join("")}</div>
 ${spr===7?`<svg viewBox="0 0 ${W} ${H}" width="100%" height="${H}" role="img" aria-label="Burndown: ${day?remaining+" of "+total+" points left on day "+day:"the sprint has not started"}"><path d="${ideal}" stroke="#8A93A6" stroke-dasharray="4 4" fill="none"/>${actual?`<path d="${actual}" stroke="#FFB020" stroke-width="2.5" fill="none"/>`:""}${act.length?`<circle cx="${act[act.length-1][0]}" cy="${act[act.length-1][1]}" r="3.2" fill="#FFB020"/>`:""}</svg>
 <div style="font-size:11px;color:var(--muted)">Burndown of an illustrative three-week sprint: dashed is ideal, amber is actual.</div>`:`<div style="font-size:11px;color:var(--muted)">Sprint 08: SIT, QA and the release of sprint 07's work run during it; its own tasks are not shown.</div>`}</div>
 ${train}${lanes}
 ${turn?`<div class="turn">${turn}</div>`:""}
 <div class="legend"><span><i style="--k:#8FB3FF"></i>Human</span><span><i style="--k:#4C86FF"></i>Writer</span><span><i style="--k:#B48CFF"></i>Judge</span><span><i style="--k:#FFB020"></i>Advisory</span><span><i style="--k:#FF7A6B"></i>Enforcement</span><span><i style="--k:#5FD3C6"></i>Azure DevOps</span><span><i style="--k:#4CD08A"></i>Environment</span></div>`;
}
boardsPane.addEventListener("click",e=>{const r=e.target.closest("[data-room]");if(r){onPick(r.dataset.room,{focus:true});return}const b=e.target.closest(".card");if(!b)return;const map={F:"po",S:"ba",D:"sa",A:"d1",B:"d2",C:"d3",G1:"d3",G2:"d2"};onPick(map[b.dataset.card],{focus:true})});

/* ---------- UI: inspector ---------- */
const pStep=$("pStep"),pObj=$("pObj"),pWhat=$("pWhat");
const TABS=[["tStep",pStep],["tObj",pObj],["tWhat",pWhat]];
function tab(which){TABS.forEach(([t,p])=>{const on=p===which;$(t).setAttribute("aria-selected",String(on));$(t).tabIndex=on?0:-1;p.hidden=!on})}
document.querySelector('[role="tablist"]').addEventListener("keydown",e=>{const i=TABS.findIndex(([t])=>$(t)===document.activeElement);if(i<0)return;const j={ArrowRight:(i+1)%3,ArrowLeft:(i+2)%3,Home:0,End:2}[e.key];if(j==null)return;e.preventDefault();tab(TABS[j][1]);$(TABS[j][0]).focus()});
function keepFocus(root,fn){const a=document.activeElement;let sel=null;const inside=!!a&&a!==document.body&&root.contains(a);
 if(inside){for(const at of ["data-card","data-go","data-step","data-w","data-act","data-room"])if(a.hasAttribute(at)){sel=`[${at}="${a.getAttribute(at)}"]`;break}if(!sel&&a.id)sel="#"+a.id}
 fn();if(!inside)return;const b=(sel&&root.querySelector(sel))||root.querySelector("[data-act],h3");if(b)b.focus({preventScroll:true})}
$("tStep").onclick=()=>tab(pStep);$("tObj").onclick=()=>tab(pObj);$("tWhat").onclick=()=>tab(pWhat);
const md=s=>esc(s).replace(/`([^`]+)`/g,"<code>$1</code>");
const chips=(a,c)=>a&&a.length?`<div class="chips">${a.map(x=>`<code${c?' class="hk"':""}>${esc(x)}</code>`).join("")}</div>`:'<span style="color:var(--muted)">none</span>';
const goBtns=ids=>ids.filter(i=>OBJ[i]).map(i=>`<button data-go="${i}">${esc(titleOf(i))}</button>`).join("");
const FAQH=`<div class="qa">${FAQ.map(([q,a])=>`<div><b>${esc(q)}</b>${esc(a)}</div>`).join("")}</div>`;
const PICK=()=>`<b style="display:block;margin-top:10px">Inspect any object</b><select class="sel" id="objPick" aria-label="Choose an object to inspect" style="width:100%;margin-top:4px"><option value="">Choose…</option>${objectOptions(null)}</select>`;
function renderStep(k){
 if(!k){pStep.innerHTML=`<h3 tabindex="-1">Ready to start</h3><p class="what">Press <b>Play</b> to follow one change through ${STEPS.length} steps, from the business request to production. Click any office to go inside it; click a person or an agent to read their role, skills and tools.</p>${FAQH}${PICK()}`;return}
 const s=STEPS[k-1];
 pStep.innerHTML=`<h3 tabindex="-1">Step ${k} · ${esc(s.t)}</h3><p class="what">${md(s.what)}</p>
 <dl><dt>Who</dt><dd>${esc(s.who)}</dd><dt>Gate</dt><dd class="gate">${esc(s.gate)}</dd><dt>Output</dt><dd>${esc(s.out)}</dd><dt>Model</dt><dd>${esc(s.model)}</dd></dl>
 <b>How it works</b><ol>${s.how.map(h=>`<li>${md(h)}</li>`).join("")}</ol>
 <dl><dt>Skills</dt><dd>${chips(s.skills)}</dd><dt>Hooks</dt><dd>${chips(s.hooks,1)}</dd>${s.pilot?`<dt>Pilot</dt><dd>${esc(s.pilot)}</dd>`:""}</dl>
 <div class="rel">${goBtns(s.act)}</div>${PICK()}`;
}
function titleOf(id){const o=OBJ[id];return o?o.t:id}
function kindOf(id){const o=OBJ[id];return o?o.k:"system"}
function renderObj(id){
 const o=OBJ[id];if(!o){renderObjEmpty();return}
 const k=o.k;let body="";
 const acts=`<div class="acts"><button class="btn" data-act="focus">Focus camera</button>${o.kind==="room"&&zoomRoom!==id?`<button class="btn" data-act="enter" data-room="${id}">Go inside</button>`:""}${o.kind!=="room"&&o.room&&zoomRoom!==o.room?`<button class="btn" data-act="enter" data-room="${o.room}">Go inside ${esc(titleOf(o.room))}</button>`:""}${zoomRoom?`<button class="btn" data-act="back">Back to the world</button>`:""}</div>`;
 if(o.kind==="room"){const r=ROOM[id],E=ENVS.find(e=>e.id===id);const people=Object.keys(PEOPLE).filter(p=>PEOPLE[p].room===id),ag=Object.keys(INST).filter(i=>INST[i].room===id);
  body=`<p class="what">${esc(r.what)}</p>${acts}<dl><dt>Gate out</dt><dd class="gate">${esc(r.gate)}</dd>${E?`<dt>Deployed from</dt><dd>${esc(E.src)}</dd><dt>Who tests</dt><dd>${esc(E.who)}</dd><dt>What runs</dt><dd>${esc(E.test)}</dd><dt>Leaves as</dt><dd>${esc(E.out)}</dd>`:""}</dl>
  ${people.length?`<b>Who works here</b><div class="rel">${goBtns(people)}</div>`:""}${ag.length?`<b>Agents here</b><div class="rel">${goBtns(ag)}</div>`:""}
  ${id==="devops"?`<b>The branches</b><dl>${BRANCHES.map(b=>`<dt>${esc(b.t)}</dt><dd>${esc(b.rule)} <small style="color:var(--muted)">who: ${esc(b.who)} · from: ${esc(b.from)} · into: ${esc(b.into)}</small></dd>`).join("")}</dl>`:""}
  ${id==="floor"?`<b>The developer's loop</b><ol>${PEOPLE.d1.does.map(h=>`<li>${md(h)}</li>`).join("")}</ol><dl><dt>Hooks in every session</dt><dd>${chips(HOOKS.map(h=>h[0]),1)}</dd></dl>`:""}`;
 }else if(o.kind==="person"){const P=PEOPLE[id];
  body=`<p class="what">${esc(P.role)}</p>${acts}${P.does.length?`<b>What they do</b><ol>${P.does.map(h=>`<li>${md(h)}</li>`).join("")}</ol>`:""}
  <dl><dt>Skills they run</dt><dd>${chips(P.skills)}</dd><dt>Their agents</dt><dd>${P.agents.length?`<div class="rel">${goBtns(P.agents)}</div>`:'<span style="color:var(--muted)">none</span>'}</dd><dt>Tools</dt><dd>${esc(P.tools||"-")}</dd><dt>Hooks</dt><dd>${chips((P.hooks||[]).map(h=>h),1)}</dd>${P.hat?`<dt>Coder hat</dt><dd>${esc(P.hat)} · ${esc(HATS[P.hat].join(" · "))}</dd>`:""}<dt>Never</dt><dd>${esc(P.never||"-")}</dd></dl>`;
 }else if(o.kind==="agent"){const I=INST[id],A=AGENTS[I.a];const inst=Object.keys(INST).filter(x=>INST[x].a===I.a&&x!==id);const sk=I.hat?HATS[I.hat]:A.skills;
  body=`<p class="what">${esc(A.does)}</p>${acts}<dl><dt>Serves</dt><dd><div class="rel">${goBtns([I.owner,I.room])}</div></dd><dt>Model</dt><dd>${esc(A.model)}</dd><dt>Inputs</dt><dd>${esc(A.in)}</dd><dt>Outputs</dt><dd>${esc(A.out)}</dd>
  <dt>Skills</dt><dd>${chips(sk)}</dd>${I.hat?`<dt>Hat</dt><dd>${esc(I.hat)} — the coder's other hats: ${esc(Object.keys(HATS).filter(h=>h!==I.hat).join(", "))}</dd>`:""}<dt>Tools</dt><dd>${esc(A.tools)}</dd><dt>Never</dt><dd>${esc(A.never)}</dd></dl>
  ${inst.length?`<b>The same agent elsewhere</b><div class="rel">${goBtns(inst)}</div>`:""}`;
 }else if(id==="repos"){
  body=`<p class="what">The branch board: every branch the team uses, who makes it, where it comes from and where it goes. The lanes light up as the steps play.</p>${acts}<dl>${BRANCHES.map(b=>`<dt>${esc(b.t)}</dt><dd>${esc(b.rule)}<br><small style="color:var(--muted)">who: ${esc(b.who)} · from: ${esc(b.from)} · into: ${esc(b.into)}</small></dd>`).join("")}</dl>`;
 }else if(id==="boards"){
  body=`<p class="what">Azure Boards is the lock: a task exists only here, is claimed here by a revision-checked PATCH, and moves here as the gates pass. The left pane is this board.</p>${acts}<dl><dt>Columns</dt><dd>${esc(COLS.join(" → "))}</dd><dt>Kinds</dt><dd>Feature · User Story · Task · Bug (with severity) · the design item</dd><dt>Claim</dt><dd>factory claim &lt;id&gt;: sets Assigned To and Active only if the revision did not change; the second claimer fails.</dd></dl>`;
 }else if(id==="ci"){
  body=`<p class="what">Pipelines validate every pull request (build, tests, analyzers, dependency and secrets scan) and deploy every branch to its environment: sprint/NN to Test on each merge, the testing and qa branches at the sprint's end, a tag through UAT, pre-production and production with an approval per stage.</p>${acts}<dl><dt>PR validation</dt><dd>required by branch policy on sprint/NN and main</dd><dt>Stages</dt><dd>${esc(STAGES.map(s=>s[1]).join(" → "))}</dd><dt>Approvals</dt><dd>UAT: the PO · pre-production: the lead · GRC: the officer · production: the lead's identity only</dd></dl>`;
 }else if(id==="fac"){
  body=`<p class="what">The factory repository: the rules (CLAUDE.md, AGENTS.md), the skills (one SKILL.md each), the hooks, the agent definitions and the CLI, released with a pinned version. Each project repo pins the release it uses. A change is a PR, argued like any design.</p>${acts}<b>Skills by pack</b><dl>${SKILLS.map(p=>`<dt>${esc(p.p)} <small style="color:var(--muted)">· ${esc(p.who)}</small></dt><dd>${p.s.map(s=>esc(s)).join("<br>")}</dd>`).join("")}</dl><b>Tools</b><dl>${TOOLS.map(t=>`<dt>${esc(t[0])}</dt><dd>${esc(t[1])}</dd>`).join("")}</dl><b>Hooks</b><dl>${HOOKS.map(h=>`<dt>${esc(h[0])}</dt><dd>${esc(h[1])}</dd>`).join("")}</dl>`;
 }
 const steps=STEPS.map((s,i)=>s.act.includes(id)?i+1:0).filter(Boolean);
 const relIds=[...(REL[id]||[])];
 pObj.innerHTML=`<h3 tabindex="-1"><span>${esc(o.t)}${o.sub?` <small style="color:var(--muted);font-weight:400">· ${esc(o.sub)}</small>`:""}</span><span class="pill" style="--k:${KCOL[k]}">${KNAME[k]}</span></h3>${body}
 ${relIds.length?`<b>Related to</b><div class="rel">${goBtns(relIds)}</div>`:""}
 ${steps.length?`<b style="display:block;margin-top:8px">Appears in steps</b><div class="rel">${steps.map(s=>`<button data-step="${s}">${s}. ${esc(STEPS[s-1].t)}</button>`).join("")}</div>`:""}
 <b style="display:block;margin-top:10px">All objects</b><select class="sel" id="objPick" aria-label="Choose an object to inspect" style="width:100%;margin-top:4px">${objectOptions(id)}</select>`;
}
function renderObjEmpty(){pObj.innerHTML=`<h3 tabindex="-1">Inspect an object</h3><p class="what">Click any office, person, agent or panel in the 3D world, or choose one here. An office opens to show the people, their agents and the skills written on its whiteboard.</p><select class="sel" id="objPick" aria-label="Choose an object to inspect" style="width:100%;margin-top:4px"><option value="">Choose…</option>${objectOptions(null)}</select>`}
function objectOptions(cur){
 return ROOMS.map(r=>{const ids=[r.id].concat(Object.keys(OBJ).filter(i=>OBJ[i].room===r.id));return `<optgroup label="${esc(r.t)}">${ids.map(i=>`<option value="${i}"${i===cur?" selected":""}>${esc(titleOf(i))}</option>`).join("")}</optgroup>`}).join("");
}
function renderWhat(i){
 pWhat.innerHTML=`<h3 tabindex="-1">What if…</h3><p class="what">The exceptions a team meets in its first sprints, and where each enters the cycle.</p><div class="wi">${WHATIF.map((w,j)=>`<button data-w="${j}" aria-expanded="${j===i}"><b>${esc(w.t)}</b><span>${esc(w.s)} · step ${w.step}</span></button>${j===i?`<div style="padding:4px 6px 8px"><ol>${w.how.map(h=>`<li>${md(h)}</li>`).join("")}</ol><button class="jump" data-step="${w.step}">Show step ${w.step}</button></div>`:""}`).join("")}</div>`;
}
renderWhat(-1);renderObjEmpty();
pWhat.addEventListener("click",e=>{const b=e.target.closest("[data-w]");if(b){keepFocus(pWhat,()=>renderWhat(+b.dataset.w));return}const j=e.target.closest("[data-step]");if(j){stop();go(+j.dataset.step,false);const sb=stepsEl.querySelector(`[data-s="${j.dataset.step}"]`);if(sb)sb.focus()}});
[pStep,pObj].forEach(p=>p.addEventListener("click",e=>{
 const g=e.target.closest("[data-go]");if(g){onPick(g.dataset.go,{focus:true});return}
 const s=e.target.closest("[data-step]");if(s){stop();go(+s.dataset.step,false);tab(pStep);return}
 const a=e.target.closest("[data-act]");if(!a)return;
 if(a.dataset.act==="focus")focusOn(selId);if(a.dataset.act==="enter")enterRoom(a.dataset.room);if(a.dataset.act==="back")exitRoom();
}));
[pObj,pStep].forEach(p=>p.addEventListener("change",e=>{if(e.target.id==="objPick"&&e.target.value)onPick(e.target.value,{focus:true})}));

/* ---------- selection, hover ---------- */
let selId=null;
function haloOf(id){const o=OBJ[id];if(!o)return null;let h=null;o.root.children.forEach(c=>{if(c.userData&&c.userData.halo)h=c});return h}
function setLabelOn(id,on){const o=OBJ[id];if(o&&o.labelObj)o.labelObj.element.classList.toggle("on",on)}
function onPick(id,opt){
 opt=opt||{};if(!id||!OBJ[id])return;const o=OBJ[id];
 if(o.kind==="room"&&!opt.focus){if(zoomRoom!==id)enterRoom(id)}
 else if(zoomRoom&&o.room&&o.room!==zoomRoom)enterRoom(o.room);
 else if(zoomRoom&&!o.room&&o.kind!=="room")exitRoom(true);
 if(selId)setLabelOn(selId,false);selId=id;setLabelOn(id,true);
 showRelations(id);renderObj(id);tab(pObj);syncVis();
 if(opt.focus)focusOn(id);
 const h=pObj.querySelector("h3");if(h&&opt.kbd!==false)h.focus({preventScroll:true});
}
const tip=$("tip");
function showTip(id,x,y){if(!id){tip.style.display="none";return}const o=OBJ[id],k=o.k;tip.innerHTML=`<b>${esc(o.t)}</b><span style="color:${KCOL[k]}">${KNAME[k]}</span> · click to inspect${o.kind==="room"?", or go inside":""}`;tip.style.display="block";const r=stage.getBoundingClientRect();tip.style.left=Math.min(x-r.left+14,r.width-270)+"px";tip.style.top=(y-r.top+14)+"px"}

/* ---------- picking + drag ---------- */
const ray=new T.Raycaster(),ptr=new T.Vector2(),plane=new T.Plane(new T.Vector3(0,1,0),-.35);
function pickAt(e){const r=canvas.getBoundingClientRect();ptr.set((e.clientX-r.left)/r.width*2-1,-(e.clientY-r.top)/r.height*2+1);ray.setFromCamera(ptr,camera);
 const hits=ray.intersectObjects(pickables.filter(m=>visibleDeep(m)&&(!zoomRoom||isDesc(m,RG[zoomRoom].g))),false);
 for(const h of hits){const id=h.object.userData.oid;if(!id)continue;if(zoomRoom&&id===zoomRoom&&hits.some(x=>x.object.userData.oid!==zoomRoom&&x.distance<h.distance+1.5))continue;return id}
 return null}
function visibleDeep(o){while(o){if(!o.visible)return false;o=o.parent}return true}
let gest=null;
function planeHit(e){const r=canvas.getBoundingClientRect();ptr.set((e.clientX-r.left)/r.width*2-1,-(e.clientY-r.top)/r.height*2+1);ray.setFromCamera(ptr,camera);const p=new T.Vector3();return ray.ray.intersectPlane(plane,p)?p:null}
canvas.addEventListener("pointerdown",e=>{
 if(gest){if(gest.drag)e.stopImmediatePropagation();return}
 if(e.button!==0||!e.isPrimary)return;
 const id=pickAt(e);gest={pid:e.pointerId,x:e.clientX,y:e.clientY,id,drag:null};
 if(id&&OBJ[id]&&OBJ[id].drag){const p=planeHit(e);if(p){const o=OBJ[id].root;const lp=o.parent.worldToLocal(p.clone());gest.drag={off:lp.sub(o.position),moved:false};controls.enabled=false;e.stopImmediatePropagation();try{canvas.setPointerCapture(e.pointerId)}catch(_){}}}
},{capture:true});
canvas.addEventListener("pointermove",e=>{
 if(gest&&e.pointerId!==gest.pid)return;
 if(gest&&gest.drag){if(Math.hypot(e.clientX-gest.x,e.clientY-gest.y)>4)gest.drag.moved=true;
  if(gest.drag.moved){const p=planeHit(e);if(p){const o=OBJ[gest.id].root;const lp=o.parent.worldToLocal(p.clone());o.position.x=T.MathUtils.clamp(lp.x-gest.drag.off.x,-80,80);o.position.z=T.MathUtils.clamp(lp.z-gest.drag.off.z,-60,60);placeParked();shadowDirty()}canvas.style.cursor="grabbing"}return}
 if(gest)return;
 const id=pickAt(e);canvas.style.cursor=id?"pointer":"grab";showTip(id,e.clientX,e.clientY)});
canvas.addEventListener("pointerleave",()=>showTip(null));
function endGesture(e,cancel){if(!gest||e.pointerId!==gest.pid)return;const g=gest;gest=null;controls.enabled=true;canvas.style.cursor="grab";
 if(g.drag&&g.drag.moved)return;if(cancel)return;
 if(Math.hypot(e.clientX-g.x,e.clientY-g.y)<=4&&g.id)onPick(g.id,{kbd:false})}
canvas.addEventListener("pointerup",e=>endGesture(e,false));
canvas.addEventListener("pointercancel",e=>endGesture(e,true));
canvas.addEventListener("lostpointercapture",e=>endGesture(e,true));
controls.listenToKeyEvents(canvas);
canvas.addEventListener("keydown",e=>{if(e.key!=="+"&&e.key!=="="&&e.key!=="-")return;e.preventDefault();fitName=null;const d=camera.position.clone().sub(controls.target),L=T.MathUtils.clamp(d.length()*(e.key==="-"?1.15:.87),controls.minDistance,controls.maxDistance);camera.position.copy(controls.target).addScaledVector(d.normalize(),L);controls.update();dirty=true});

/* ---------- camera moves ---------- */
let camTween=null,fitName="overview";
function flyTo(p,t,ms){
 const p0=camera.position.clone(),t0=controls.target.clone(),p1=new T.Vector3(...p),t1=new T.Vector3(...t);
 if(reduce()||!ms){camera.position.copy(p1);controls.target.copy(t1);controls.update();camTween=null;return}
 camTween={p0,t0,p1,t1,s:performance.now(),ms};
}
function focusOn(id){fitName=null;const o=OBJ[id];if(o&&o.kind==="room"){const f=fitRooms([id],roomDir(id));flyTo(f.p,f.t,900);return}const a=anchor(id);const d=/^(boards|repos|ci)$/.test(id)?18:zoomRoom?8:11;flyTo([a.x+d*.35,a.y+d*.7,a.z+d*.9],[a.x,a.y-1,a.z],900)}
document.querySelectorAll("[data-view]").forEach(b=>b.addEventListener("click",()=>{if(zoomRoom)exitRoom(true);goView(b.dataset.view,1000)}));

/* ---------- go inside a room ---------- */
function setFade(on,keepRoot){
 scene.traverse(m=>{if(!m.isMesh&&!m.isLine&&!m.isLineSegments)return;if(m===floor||m===grid||m.userData.nofade||m.userData.halo)return;
  if(keepRoot&&isDesc(m,keepRoot))return;
  const ms=Array.isArray(m.material)?m.material:[m.material];
  ms.forEach(mt=>{if(on){if(mt.userData.o0==null){mt.userData.o0=mt.opacity;mt.userData.t0=mt.transparent}mt.transparent=true;mt.opacity=Math.min(mt.userData.o0,.3)}else if(mt.userData.o0!=null){mt.opacity=mt.userData.o0;mt.transparent=mt.userData.t0;delete mt.userData.o0}mt.needsUpdate=true})});
 scene.traverse(o=>{if(!o.isCSS2DObject||o.userData.tok)return;if(keepRoot&&isDesc(o,keepRoot))return;if(o.element.classList.contains("ag"))return;o.visible=!on});dirty=true;
}
function haloOp(h,on){return on?(zoomRoom&&!isDesc(h,RG[zoomRoom].g)?.3:.9):0}
function isDesc(o,r){while(o){if(o===r)return true;o=o.parent}return false}
let savedPose=null,entryFocus=null;
function roomDir(id){const r=ROOM[id];return r.open==="w"?[-1,.75,.2]:r.open==="s"?[0,.78,1]:[0,.9,1]}
function enterRoom(id){
 if(zoomRoom===id||!RG[id])return;
 if(zoomRoom)exitRoom(true);else{savedPose={p:camera.position.toArray(),t:controls.target.toArray(),fit:fitName};entryFocus=document.activeElement}
 zoomRoom=id;fitName=null;const R=RG[id];
 setFade(true,R.g);syncVis();roomLight.position.set(R.r.x,8,R.r.z);roomLight.intensity=50;setActive(cur?STEPS[cur-1]:null);shadowDirty();
 const f=fitRooms([id],roomDir(id));flyTo(f.p,f.t,1100);
 $("backBtn").hidden=false;placeParked();
 if(selId)keepFocus(pObj,()=>renderObj(selId));
 announce(`Inside <b>${esc(R.r.t)}</b> · ${esc(R.r.sub)}. Click a person or an agent for their role, skills and tools.`);
}
function exitRoom(silent){
 if(!zoomRoom)return;
 setFade(false);zoomRoom=null;roomLight.intensity=0;$("backBtn").hidden=true;syncVis();setActive(cur?STEPS[cur-1]:null);shadowDirty();placeParked();
 if(selId)keepFocus(pObj,()=>renderObj(selId));
 const back="Back in the world view. "+(cur?`<b>Step ${cur} · ${esc(STEPS[cur-1].t)}</b>`:"Step 0.");
 if(silent){announce(back);return}
 if(savedPose){flyTo(savedPose.p,savedPose.t,1000);fitName=savedPose.fit}else goView("overview",1000);
 const f=entryFocus;entryFocus=null;if(f&&f.isConnected&&f!==document.body&&f.offsetParent!==null)f.focus({preventScroll:true});else canvas.focus({preventScroll:true});
 announce(back);
}
$("backBtn").onclick=()=>exitRoom();
addEventListener("keydown",e=>{if(e.key==="Escape"&&zoomRoom)exitRoom()});

/* ---------- toggles ---------- */
$("skillsBtn").onclick=e=>{showAll=!showAll;e.currentTarget.setAttribute("aria-pressed",String(showAll));e.currentTarget.textContent=showAll?"Hide skills":"Show all skills";syncVis()};
$("fxBtn").onclick=e=>{fx=!fx;e.currentTarget.setAttribute("aria-pressed",String(fx));dirty=true};
$("layoutBtn").onclick=()=>{Object.values(OBJ).forEach(o=>{if(o.drag)o.root.position.copy(o.home)});placeParked();shadowDirty();if(zoomRoom){const f=fitRooms([zoomRoom],roomDir(zoomRoom));flyTo(f.p,f.t,700)}};

/* ---------- step engine ---------- */
const stepsEl=$("steps"),countEl=$("count"),capEl=$("cap"),playBtn=$("playBtn"),speedSel=$("speed");
stepsEl.innerHTML=STEPS.map((s,i)=>`<li><button data-s="${i+1}" aria-label="Step ${i+1}: ${esc(s.t)}" title="${i+1}. ${esc(s.t)}">${i+1}</button></li>`).join("");
stepsEl.addEventListener("click",e=>{const b=e.target.closest("button");if(b){stop();go(+b.dataset.s,false)}});
let cur=0,curSt=stateAt(0),pend=null,playing=false,timer=0,moves=[],moveT0=0,moveDur=0;
function announce(s){capEl.innerHTML=s}
function placeParked(){Object.keys(tokObj).forEach(t=>{if(moves.find(m=>m.t===t))return;const p=tokPos(curSt,t),o=tokObj[t];if(p){o.m.visible=true;o.m.position.copy(p);o.l.element.textContent=curSt.tok[t].l}else o.m.visible=false});dirty=true}
function movePts(m){const a=m.from?anchor(m.from).add(m.off):m.start;return [a].concat(m.via.map(anchor)).concat([tokPos(curSt,m.t)||a])}
function applyAll(st,k,snap){applyWorld(st,k,snap);keepFocus(boardsPane,()=>renderBoards(st,k));if(zoomRoom)setFade(true,RG[zoomRoom].g);dirty=true}
function setActive(step){
 dirty=true;Object.values(OBJ).forEach(o=>{const h=haloOf(o.id);const on=!!(step&&step.act.includes(o.id));if(h)h.material.opacity=haloOp(h,on);if(o.labelObj&&o.id!==selId)o.labelObj.element.classList.toggle("on",on);
  if(o.kind==="agent"&&o.labelObj&&on)o.labelObj.visible=true;
  if(o.kind==="room"){const R=RG[o.id];R.g.children.forEach(c=>{if(c.isLineSegments)c.material.opacity=on?1:.5})}});
}
const BEADG=new T.SphereGeometry(.22,14,10),RINGG=new T.TorusGeometry(.3,.07,10,30);
function pool(g,n,mk){while(g.children.length<n)g.add(mk(g.children.length));g.children.forEach((c,i)=>c.visible=i<n)}
function applyWorld(st,k,snap){
 // board cards
 CARDS.forEach(cd=>{const m=cardMeshes[cd.id],col=st.cards[cd.id];if(!col){m.visible=false;return}
  const ci=COLS.indexOf(col),same=CARDS.filter(c=>st.cards[c.id]===col).map(c=>c.id);const tgt=new T.Vector3(COLX(ci),4.4-same.indexOf(cd.id)*.55,.2);
  if(snap||!m.visible||reduce()){m.position.copy(tgt)}m.userData.tgt=tgt;m.visible=true});
 // branches
 const on=key=>!!st.branch[key];
 BR.main.m.visible=true;BR.main.l.visible=true;
 BR.sprint.m.visible=BR.sprint.l.visible=on("sprint")||k>=7;BR.sprint.l.element.textContent=k>=22?"sprint/08":"sprint/07";
 for(let n=1;n<=5;n++){const b=BR["f"+n],v=on("f"+n);b.m.visible=v;b.ring.visible=v;b.l.visible=v;b.l.element.textContent=st.bl["f"+n]||("feature/<id> · Dev "+n);
  const post=RG.floor["post"+n];post.g.visible=v;post.l.element.textContent=st.bl["f"+n]||""}
 [0,1,2].forEach(i=>{BR["env"+i].m.visible=BR["env"+i].l.visible=on("env")});
 BR.tag.m.visible=BR.tag.l.visible=on("tag");BR.tag.l.element.textContent=k>=27?"v1.8":"v1.8-rc";
 BR.hot.m.visible=BR.hot.l.visible=on("hot");
 pool(beadG,st.commits,i=>{const b=new T.Mesh(BEADG,mat("#2F6BFF",{emissive:"#6F95FF",emissiveIntensity:1.2}));b.position.set(-4.6+i*1.0,5.0,.3);return b});
 pool(prG,st.prs,i=>{const r=new T.Mesh(RINGG,mat("#FFB020",{emissive:"#FFB020",emissiveIntensity:1.2}));r.position.set(-6.6+i*.8,7.1,.3);return r});
 // pipelines
 const cis=OBJ.ci.labelObj.element.querySelector("small");if(cis)cis.textContent=CIT[k]||"validate every PR · deploy every branch";
 drawScreen(ciG.userData.screen,"Pipelines",[CIT[k]||"idle","PR validation · CD stages",STAGES.map(s=>s[1]).slice(0,4).join(" › ")],"#5FD3C6");
 const lc=st.ci==="green"?"#4CD08A":st.ci==="run"?"#FFB020":"#555B66";lamp.material.color.set(lc);lamp.material.emissive.set(st.ci==="idle"?"#000":lc);lamp.userData.blink=st.ci==="run";
 // monitors
 Object.keys(PEOPLE).forEach(id=>{const o=OBJ[id];if(!o||!o.screen)return;const P=PEOPLE[id];drawScreen(o.screen,P.t+(P.sub?" · "+P.sub:""),monText(id,k,st),KCOL[P.k])});
 ["test","qa","uat","pre","prod"].forEach(id=>{const R=RG[id];if(R.rack)drawScreen(R.rack.userData.screen,ROOM[id].t,envText(id,k),KCOL[ROOM[id].k]);
  const litt=STAGE_AT(k)>=STAGES.findIndex(s=>s[0]===id);if(R.rack)R.rack.traverse(m=>{if(m.userData.led)m.material.emissiveIntensity=litt?1.4:.2})});
}
function go(k,animate){
 clearTimeout(timer);k=Math.max(0,Math.min(STEPS.length,k));
 const prev=stateAt(cur),next=stateAt(k),step=k?STEPS[k-1]:null;const forward=animate&&k===cur+1&&!reduce();
 cur=k;curSt=next;pend=null;setActive(step);buildEdges(step);keepFocus(pStep,()=>renderStep(k));
 countEl.textContent=`Step ${k} / ${STEPS.length}`;
 stepsEl.querySelectorAll("button").forEach((b,i)=>{b.classList.toggle("done",i+1<k);b.classList.toggle("cur",i+1===k);if(i+1===k)b.setAttribute("aria-current","step");else b.removeAttribute("aria-current")});
 announce(step?`<b>Step ${k} · ${esc(step.t)}</b> — ${esc(step.who)}`:"<b>Step 0</b>: press Play, or click any office to explore.");
 moves=[];
 if(forward){const launch={};Object.keys(TOKS).forEach(t=>{const spec=step.tok&&step.tok[t];const end=tokPos(next,t);if(!spec||!end)return;
   const from=spec.from||null,start=from?null:(tokPos(prev,t)||end),via=(spec.via||[]).filter(v=>OBJ[v]);
   if(!from&&!via.length&&start.distanceTo(end)<.01)return;
   if(from&&!OBJ[from])return;
   moves.push({t,from,start,via,label:next.tok[t].l,li:from?(launch[from]=(launch[from]||0)+1)-1:0});tokObj[t].m.visible=true});
  moves.forEach(m=>{if(m.from){const n=launch[m.from];m.off=new T.Vector3((m.li-(n-1)/2)*1.1,0,0)}tokObj[m.t].m.position.copy(movePts(m)[0])});
  moveT0=performance.now();moveDur=1100/(+speedSel.value)*Math.max(1,...moves.map(m=>m.via.length+1));}
 placeParked();
 if(moves.length)pend={st:next,k};else applyAll(next,k,!forward);
 if(!moves.length&&playing)schedule();
}
function schedule(){clearTimeout(timer);if(cur>=STEPS.length){stop();return}timer=setTimeout(()=>go(cur+1,true),5200/(+speedSel.value))}
function setPlay(p){playing=p;playBtn.textContent=p?"❚❚ Pause":"▶ Play";playBtn.setAttribute("aria-pressed",String(p))}
function stop(){setPlay(false);clearTimeout(timer);if(moves.length){moves=[];placeParked()}if(pend){applyAll(pend.st,pend.k,true);pend=null}dirty=true}
playBtn.onclick=()=>{if(playing){stop();return}setPlay(true);if(cur>=STEPS.length)go(0,false);go(cur+1,true)};
$("nextBtn").onclick=()=>{stop();go(cur+1,true)};$("prevBtn").onclick=()=>{stop();go(cur-1,false)};
$("resetBtn").onclick=()=>{stop();if(zoomRoom)exitRoom(true);go(0,false);if(selId)setLabelOn(selId,false);selId=null;clearRel();syncVis();renderObjEmpty();tab(pStep);goView("overview",900)};
const onKeys=e=>{if(e.target.tagName==="SELECT")return;if(e.key==="ArrowRight"){e.preventDefault();stop();go(cur+1,true)}else if(e.key==="ArrowLeft"){e.preventDefault();stop();go(cur-1,false)}};
$("ctl").addEventListener("keydown",onKeys);stepsEl.addEventListener("keydown",onKeys);
document.addEventListener("visibilitychange",()=>{if(document.hidden&&playing)stop()});

const BOB=[],SPIN=[];scene.traverse(o=>{if(o.userData.bob)BOB.push(o);if(o.userData.spin)SPIN.push(o)});
matchMedia("(prefers-reduced-motion: reduce)").addEventListener("change",()=>{if(!reduce())return;if(moves.length){moves=[];if(pend){applyAll(pend.st,pend.k,true);pend=null}placeParked();if(playing)schedule()}if(camTween){camera.position.copy(camTween.p1);controls.target.copy(camTween.t1);camTween=null}dirty=true});

/* ---------- fit views to the frame, declutter labels ---------- */
const _fv=new T.Vector3(),fitCam=new T.PerspectiveCamera();
function roomPts(ids){const pts=[];ROOMS.filter(z=>!ids||ids.includes(z.id)).forEach(z=>[-1,1].forEach(a=>[-1,1].forEach(b=>[0,4.5].forEach(y=>pts.push(new T.Vector3(z.x+a*z.w/2,y,z.z+b*z.d/2))))));return pts}
function fitRooms(ids,dirA){
 const pts=roomPts(ids);const box=new T.Box3().setFromPoints(pts);const t=box.getCenter(new T.Vector3());t.y=0;
 const dir=new T.Vector3(...dirA).normalize();let d=10;
 fitCam.copy(camera);
 for(let i=0;i<80;i++){fitCam.position.copy(t).addScaledVector(dir,d);fitCam.lookAt(t);fitCam.updateMatrixWorld();
  if(pts.every(p=>{_fv.copy(p).project(fitCam);return Math.abs(_fv.x)<=.92&&_fv.y<=.84&&_fv.y>=-.92&&_fv.z<1}))break;d*=1.06}
 d=Math.max(d,controls.minDistance+1);return {p:t.clone().addScaledVector(dir,d).toArray(),t:t.toArray()}}
function goView(name,ms){const v=VIEWS[name];if(!v)return;const f=fitRooms(v.rooms,v.dir);fitName=name;flyTo(f.p,f.t,ms)}
controls.addEventListener("start",()=>{fitName=null});
const lblRoot=$("labels");let dcN=0;
function declutter(){
 const items=[];lblRoot.querySelectorAll(".lbl:not(.tok),.chip").forEach(el=>{el.classList.remove("occ");if(el.style.display==="none")return;const r=el.getBoundingClientRect();if(!r.width)return;
  const c=el.classList,pr=c.contains("on")?0:c.contains("zone")?1:c.contains("br")?2:c.contains("ag")?4:c.contains("chip")?5:3;items.push({el,r,pr})});
 items.sort((a,b)=>a.pr-b.pr);const kept=[];
 items.forEach(it=>{const r=it.r;if(it.pr>0&&kept.some(k=>r.left<k.right-2&&r.right>k.left+2&&r.top<k.bottom-1&&r.bottom>k.top+1))it.el.classList.add("occ");else kept.push(r)});
}

/* ---------- loop ---------- */
function resize(){const w=stage.clientWidth,h=stage.clientHeight;if(!w||!h)return;renderer.setSize(w,h,false);labelR.setSize(w,h);camera.aspect=w/h;camera.updateProjectionMatrix();if(composer)composer.setSize(w,h);dirty=true;
 if(fitName&&!zoomRoom&&!camTween)goView(fitName,0)}
new ResizeObserver(resize).observe(stage);resize();
let lastT=0,edgeT=0,dcLeft=0;
function frame(now){
 requestAnimationFrame(frame);
 if(document.hidden)return;
 const t=now||0,dt=Math.min(50,t-(lastT||t)),rm=reduce(),amb=playing&&!rm;lastT=t;
 let act=dirty;dirty=false;
 if(camTween){const f=Math.min(1,(t-camTween.s)/camTween.ms),e=f<.5?4*f*f*f:1-Math.pow(-2*f+2,3)/2;camera.position.lerpVectors(camTween.p0,camTween.p1,e);controls.target.lerpVectors(camTween.t0,camTween.t1,e);if(f>=1)camTween=null;act=true}
 if(controls.update())act=true;
 if(amb){BOB.forEach(o=>o.position.y=o.userData.by+Math.sin(t*.002+o.id)*.1);SPIN.forEach(o=>o.rotation.z+=.01);edgeT+=dt;act=true}
 lamp.material.emissiveIntensity=lamp.userData.blink&&amb?1+Math.sin(t*.008)*.8:1.6;
 CARDS.forEach(cd=>{const m=cardMeshes[cd.id];if(m.userData.tgt&&m.position.distanceToSquared(m.userData.tgt)>1e-5){m.position.lerp(m.userData.tgt,rm?1:.12);act=true}});
 if(moves.length){const f=Math.min(1,(t-moveT0)/moveDur),e=f<.5?2*f*f:1-Math.pow(-2*f+2,2)/2;
  moves.forEach(m=>{const pts=movePts(m),n=pts.length-1,pos=e*n,i=Math.min(n-1,Math.floor(pos)),u=pos-i;tokObj[m.t].m.position.copy(arc(pts[i],pts[i+1]).getPoint(u));tokObj[m.t].l.element.textContent=m.label});
  act=true;if(f>=1){moves=[];if(pend){applyAll(pend.st,pend.k,false);pend=null}placeParked();if(playing)schedule()}}
 if(act)dcLeft=8;else if(dcLeft<=0)return;
 updateEdges(edgeT);updateRelations();
 if(fx&&composer)composer.render();else renderer.render(scene,camera);
 labelR.render(scene,camera);
 dcLeft--;if(dcLeft===0||dcN++%6===0)declutter();
}
syncVis();go(0,false);tab(pStep);goView("overview",0);requestAnimationFrame(frame);
window.__f3={STEPS,OBJ,RG,go,enterRoom,exitRoom,onPick,stateAt,anchor,camera,controls,goView};
})();

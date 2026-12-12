(function(){
"use strict";
const T=window.THREE,X=window.THREEX;
const $=id=>document.getElementById(id);
const reduce=()=>matchMedia("(prefers-reduced-motion: reduce)").matches;
const KCOL={human:"#8FB3FF",writer:"#4C86FF",judge:"#B48CFF",advisory:"#FFB020",enforce:"#FF7A6B",system:"#5FD3C6"};
const KNAME={human:"Human",writer:"Writer agent",judge:"Judge agent",advisory:"Advisory agent",enforce:"Enforcement",system:"Azure DevOps"};

/* ---------- objects of the world ---------- */
// extra agents that are not boxes in v1
const EXTRA={
 poa:{t:"po-assistant",k:"advisory",ros:"po-assistant",near:"po"},
 dchk:{t:"domain-checker",k:"judge",ros:"domain-checker",near:"spec"},
 qa:{t:"qa-verifier",k:"judge",ros:"qa-verifier",near:"rev"},
 sec:{t:"security-reviewer",k:"judge",ros:"security-reviewer",near:"rev"}
};
const POS={
 req:[-24,-20],po:[-18,-20],dom:[-12,-20],lead:[-6,-20],plan:[0,-20],poa:[-18,-16.6],
 pown:[8,-20],ba:[12.5,-22.6],spec:[16.5,-19],arch:[20.5,-22.6],critic:[24.5,-19],split:[28.5,-21.5],dchk:[12.5,-17.2],
 boards:[-8,-6],repos:[6,-6],ci:[14,-6],
 pc1:[-17,10],pc2:[0,10],pc3:[17,10],
 rev:[35,-15],qa:[32.4,-17.6],sec:[37.6,-17.6],la:[35,-7.5],merge:[35,0],learn:[35,7.5],fac:[35,14]
};
const ZONES=[
 {id:"business",t:"Business",c:"#8FB3FF",x:-12,z:-20,w:30,d:9},
 {id:"planning",t:"Planning owner's PC",c:"#4C86FF",x:18.5,z:-20,w:25,d:10},
 {id:"azure",t:"Azure DevOps",c:"#5FD3C6",x:3,z:-6,w:32,d:9},
 {id:"pcs",t:"Developer PCs",c:"#4C86FF",x:0,z:10.5,w:50,d:12},
 {id:"lead",t:"Lead's PC",c:"#B48CFF",x:35,z:-1.5,w:10,d:38}
];
const VIEWS={
 overview:{p:[6,46,50],t:[5,0,-2]},
 business:{p:[-12,14,-4],t:[-12,1,-20]},
 planning:{p:[18,14,-4],t:[18,1,-20]},
 azure:{p:[3,14,10],t:[3,2,-6]},
 pcs:{p:[0,22,34],t:[0,1,9]},
 lead:{p:[16,20,0],t:[35,1,-1]}
};

/* ---------- renderer ---------- */
const canvas=$("gl"),stage=$("stage");
let renderer;
try{renderer=new T.WebGLRenderer({canvas,antialias:true,powerPreference:"high-performance"})}catch(e){renderer=null}
if(!renderer||!renderer.getContext()){stage.insertAdjacentHTML("beforeend",'<div class="nogl">This browser cannot run WebGL, so the 3D map cannot draw. Open version 1 instead: <code>versions/Agentic-Factory-Plan-v1.html</code>, section 2.</div>');return}
renderer.setPixelRatio(Math.min(devicePixelRatio,2));
renderer.shadowMap.enabled=true;renderer.shadowMap.type=T.PCFShadowMap;renderer.shadowMap.autoUpdate=false;renderer.shadowMap.needsUpdate=true;
renderer.toneMapping=T.NeutralToneMapping;renderer.toneMappingExposure=1.1;
const scene=new T.Scene();scene.background=new T.Color("#16181D");scene.fog=new T.Fog("#16181D",110,260);
{const pm=new T.PMREMGenerator(renderer);scene.environment=pm.fromScene(new X.RoomEnvironment(),.04).texture;scene.environmentIntensity=.55;pm.dispose()}
const camera=new T.PerspectiveCamera(42,1,0.1,400);
camera.position.set(...VIEWS.overview.p);
const labelR=new X.CSS2DRenderer({element:$("labels")});
const controls=new X.OrbitControls(camera,canvas);
controls.enableDamping=true;controls.dampingFactor=0.08;controls.maxPolarAngle=Math.PI*0.47;controls.minDistance=6;controls.maxDistance=170;
controls.target.set(...VIEWS.overview.t);controls.update();
scene.add(new T.HemisphereLight("#DCE5FF","#2A2E38",1.25));
const sun=new T.DirectionalLight("#FFF6EA",2.1);sun.position.set(-20,40,25);sun.castShadow=true;
sun.shadow.mapSize.set(1024,1024);Object.assign(sun.shadow.camera,{left:-55,right:55,top:45,bottom:-45,near:1,far:120});sun.shadow.bias=-0.0004;sun.shadow.normalBias=.04;sun.shadow.radius=3;scene.add(sun);
let dirty=true;const shadowDirty=()=>{renderer.shadowMap.needsUpdate=true;dirty=true};
const fill=new T.DirectionalLight("#8FB3FF",0.6);fill.position.set(30,15,-30);scene.add(fill);
const pcLight=new T.PointLight("#BFD1FF",0,30,1.6);pcLight.position.set(0,9,0);scene.add(pcLight);
let composer=null,bloom=null,fx=true;
try{composer=new X.EffectComposer(renderer);composer.addPass(new X.RenderPass(scene,camera));bloom=new X.UnrealBloomPass(new T.Vector2(1,1),0.32,0.5,0.93);composer.addPass(bloom);composer.addPass(new X.OutputPass())}catch(e){composer=null}

/* floor + grid */
const floor=new T.Mesh(new T.PlaneGeometry(240,240),new T.MeshStandardMaterial({color:"#1D2028",roughness:.9}));
floor.rotation.x=-Math.PI/2;floor.receiveShadow=true;scene.add(floor);
const grid=new T.GridHelper(240,120,"#353B47","#272B34");grid.position.y=0.01;scene.add(grid);

/* ---------- helpers ---------- */
const world=new T.Group();scene.add(world);
const OBJ={};             // id -> {root,k,t,label,pickables,base,mats}
const pickables=[];
const LIFT={"#1C1F25":"#2C313C","#262A31":"#3B414E","#23262D":"#3B414E","#2B2F37":"#535B6B","#1E2127":"#3E4451","#15171C":"#2A2F3A","#3A3F49":"#5C6575","#24272E":"#454C5A","#2A2D35":"#5A6272","#22262D":"#363C4A","#2A2E36":"#525A6A","#1F232A":"#2F3644","#343943":"#4A5263","#C9D0DC":"#DDE3EC"};
function mat(c,o){return new T.MeshStandardMaterial(Object.assign({color:LIFT[c]||c,roughness:.45,metalness:.15},o||{}))}
function rbox(w,h,d,r,m){const g=new X.RoundedBoxGeometry(w,h,d,3,r);const me=new T.Mesh(g,m);me.castShadow=true;me.receiveShadow=true;return me}
function label(html,k,cls){const el=document.createElement("div");el.className="lbl"+(cls?" "+cls:"");el.style.setProperty("--k",KCOL[k]||k);el.innerHTML=html;return new X.CSS2DObject(el)}
function reg(id,root,k,t,opts){
 opts=opts||{};
 const o={id,root,k,t,pickables:[],labelObj:null,parentPc:opts.pc||0,interior:!!opts.interior,drag:opts.drag!==false};
 root.traverse(m=>{if(m.isMesh){m.userData.oid=id;o.pickables.push(m);pickables.push(m)}});
 if(opts.label!==false){const l=label(esc(t)+(opts.sub?`<small>${esc(opts.sub)}</small>`:""),k);l.position.set(0,opts.ly||3,0);root.add(l);o.labelObj=l;
  l.element.addEventListener("click",e=>{e.stopPropagation();onPick(id)});}
 o.home=root.position.clone();
 OBJ[id]=o;return o;
}
function glowRing(c,r){const m=new T.Mesh(new T.TorusGeometry(r,0.06,8,48),new T.MeshBasicMaterial({color:c,transparent:true,opacity:.0}));m.rotation.x=Math.PI/2;m.position.y=0.08;m.userData.halo=true;return m}

/* ---------- builders ---------- */
function person(k){
 const g=new T.Group(),c=KCOL[k];
 const base=new T.Mesh(new T.CylinderGeometry(.9,1,.18,32),mat("#262A31"));base.position.y=.09;base.receiveShadow=true;g.add(base);
 const ring=new T.Mesh(new T.TorusGeometry(.95,.05,8,40),mat(c,{emissive:c,emissiveIntensity:.6}));ring.rotation.x=Math.PI/2;ring.position.y=.2;g.add(ring);
 const body=new T.Mesh(new T.CapsuleGeometry(.42,.9,6,16),mat(c,{roughness:.35,metalness:.05,emissive:c,emissiveIntensity:.12}));body.position.y=1.05;body.castShadow=true;g.add(body);
 const head=new T.Mesh(new T.SphereGeometry(.36,24,16),mat("#F2F4F8",{roughness:.3,emissive:"#F2F4F8",emissiveIntensity:.08}));head.position.y=2.05;head.castShadow=true;g.add(head);
 g.add(glowRing("#FFB020",1.25));return g;
}
function agent(k){
 const g=new T.Group(),c=KCOL[k];
 const pad=new T.Mesh(new T.CylinderGeometry(.75,.85,.12,6),mat("#23262D"));pad.position.y=.06;pad.receiveShadow=true;g.add(pad);
 const padRing=new T.Mesh(new T.TorusGeometry(.8,.03,6,6),mat(c,{emissive:c,emissiveIntensity:.9}));padRing.rotation.x=Math.PI/2;padRing.position.y=.13;g.add(padRing);
 const core=new T.Mesh(new T.IcosahedronGeometry(.55,1),new T.MeshPhysicalMaterial({color:c,emissive:c,emissiveIntensity:.55,roughness:.15,metalness:0,clearcoat:1,clearcoatRoughness:.1,flatShading:true}));core.position.y=1.5;core.userData.bob=true;g.add(core);
 const orb=new T.Mesh(new T.TorusGeometry(.85,.035,8,48),mat(c,{emissive:c,emissiveIntensity:.8}));orb.position.y=1.5;orb.rotation.x=1.1;orb.userData.spin=true;g.add(orb);
 g.add(glowRing("#FFB020",1.1));return g;
}
function screenTex(w,h){const cv=document.createElement("canvas");cv.width=w;cv.height=h;const tx=new T.CanvasTexture(cv);tx.colorSpace=T.SRGBColorSpace;return {cv,tx}}
function lightBg(c){const n=parseInt(c.slice(1),16),L=v=>{v/=255;return v<=.03928?v/12.92:Math.pow((v+.055)/1.055,2.4)};return .2126*L(n>>16&255)+.7152*L(n>>8&255)+.0722*L(n&255)>.3}
function drawScreen(sc,title,lines,col){
 const x=sc.cv.getContext("2d"),W=sc.cv.width,H=sc.cv.height;
 x.fillStyle="#13203A";x.fillRect(0,0,W,H);x.fillStyle=col||"#4C86FF";x.fillRect(0,0,W,34);
 x.fillStyle=lightBg(col||"#4C86FF")?"#16181D":"#fff";x.font="bold 20px Segoe UI, Arial";x.fillText(title,12,24);
 x.font="17px Consolas, monospace";(lines||[]).forEach((l,i)=>{x.fillStyle=i===0?"#FFB020":"#C9D6FF";x.fillText(l,12,62+i*26)});
 sc.tx.needsUpdate=true;
}
function desk(k){
 const g=new T.Group();
 const top=rbox(4.6,.22,2.4,.06,mat("#2B2F37",{roughness:.4}));top.position.y=1.5;g.add(top);
 [[-2,-1],[2,-1],[-2,1],[2,1]].forEach(([x,z])=>{const l=new T.Mesh(new T.BoxGeometry(.14,1.4,.14),mat("#1E2127"));l.position.set(x,.7,z*.95);l.castShadow=true;g.add(l)});
 const sc=screenTex(512,256);
 const mon=rbox(3.2,1.8,.14,.05,mat("#15171C"));mon.position.set(0,2.75,-.7);g.add(mon);
 const scr=new T.Mesh(new T.PlaneGeometry(3,1.6),new T.MeshBasicMaterial({map:sc.tx,toneMapped:false}));scr.position.set(0,2.75,-.62);g.add(scr);
 const st=new T.Mesh(new T.BoxGeometry(.18,.6,.18),mat("#1E2127"));st.position.set(0,1.9,-.75);g.add(st);
 const kb=rbox(1.8,.06,.6,.02,mat("#3A3F49"));kb.position.set(0,1.65,.3);g.add(kb);
 const tower=rbox(.8,1.8,1.9,.08,mat("#24272E"));tower.position.set(2.9,.9,-.3);g.add(tower);
 const led=new T.Mesh(new T.BoxGeometry(.05,1.4,.05),mat(KCOL[k],{emissive:KCOL[k],emissiveIntensity:1.6}));led.position.set(2.48,.9,.66);g.add(led);
 g.userData.screen=sc;g.add(glowRing("#FFB020",3.2));return g;
}
function table(){
 const g=new T.Group();
 const top=new T.Mesh(new T.CylinderGeometry(1.7,1.7,.16,40),mat("#2B2F37"));top.position.y=1.1;top.castShadow=true;top.receiveShadow=true;g.add(top);
 const leg=new T.Mesh(new T.CylinderGeometry(.2,.35,1.1,16),mat("#1E2127"));leg.position.y=.55;g.add(leg);
 ["#FFB020","#4C86FF","#5FD3C6"].forEach((c,i)=>{const cd=rbox(.7,.05,.45,.02,mat(c,{emissive:c,emissiveIntensity:.25}));cd.position.set(-.8+i*.8,1.22,.1*i);cd.rotation.y=.2*i-.2;g.add(cd)});
 g.add(glowRing("#FFB020",2));return g;
}
function vault(){
 const g=new T.Group();const c=KCOL.enforce;
 const b=rbox(2.6,2.2,2.2,.15,mat("#2A2D35",{metalness:.5,roughness:.3}));b.position.y=1.1;g.add(b);
 const dial=new T.Mesh(new T.TorusGeometry(.5,.09,12,40),mat(c,{emissive:c,emissiveIntensity:1}));dial.position.set(0,1.2,1.12);g.add(dial);
 const stripe=new T.Mesh(new T.BoxGeometry(2.62,.08,2.22),mat(c,{emissive:c,emissiveIntensity:1.2}));stripe.position.y=.35;g.add(stripe);
 g.add(glowRing("#FFB020",2));return g;
}
/* ---------- zones ---------- */
ZONES.forEach(z=>{
 const s=rbox(z.w,.35,z.d,.12,mat("#1C1F25",{roughness:.7}));s.position.set(z.x,.17,z.z);s.castShadow=false;world.add(s);
 const tint=new T.Mesh(new T.PlaneGeometry(z.w-.6,z.d-.6),new T.MeshStandardMaterial({color:z.c,transparent:true,opacity:.07,roughness:1}));tint.rotation.x=-Math.PI/2;tint.position.set(z.x,.355,z.z);world.add(tint);
 const rim=new T.LineSegments(new T.EdgesGeometry(new T.PlaneGeometry(z.w-.3,z.d-.3)),new T.LineBasicMaterial({color:z.c,transparent:true,opacity:.45}));rim.rotation.x=-Math.PI/2;rim.position.set(z.x,.36,z.z);world.add(rim);
 const edge=new T.Mesh(new T.BoxGeometry(z.w,.04,.08),mat(z.c,{emissive:z.c,emissiveIntensity:1.3}));edge.position.set(z.x,.37,z.z-z.d/2+.06);world.add(edge);
 const l=label(esc(z.t),z.c,"zone");l.position.set(z.x-z.w/2+3,.6,z.z-z.d/2+.8);world.add(l);
 z.slab=s;
});

/* ---------- people, agents, things ---------- */
function place(g,id){const p=POS[id];g.position.set(p[0],.35,p[1]);world.add(g);return g}
const HUMANS=["req","po","dom","lead","merge"];
HUMANS.forEach(id=>{reg(id,place(person("human"),id),"human",N[id].t,{sub:N[id].s[0],ly:3})});
reg("plan",place(table(),"plan"),"human",N.plan.t,{sub:N.plan.s[0],ly:2.4});
reg("pown",place(desk("human"),"pown"),"human",N.pown.t,{sub:N.pown.s[0],ly:4.2});
["ba","spec","arch","critic","split","rev","la","learn"].forEach(id=>{reg(id,place(agent(N[id].k),id),N[id].k,N[id].t,{sub:N[id].s[0],ly:2.9})});
Object.keys(EXTRA).forEach(id=>{const e=EXTRA[id];reg(id,place(agent(e.k),id),e.k,e.t,{ly:2.7})});
reg("fac",place(vault(),"fac"),"enforce",N.fac.t,{sub:N.fac.s[0],ly:3.2});
OBJ.rev.t="Review slot";

/* Azure Boards wall */
const COLX=i=>-5+i*2;
const boardsG=new T.Group();
(function(){
 const wall=rbox(12.6,5.6,.3,.1,mat("#1F232A"));wall.position.y=3;boardsG.add(wall);
 const head=new T.Mesh(new T.BoxGeometry(12.6,.5,.32),mat("#5FD3C6",{emissive:"#5FD3C6",emissiveIntensity:.5}));head.position.y=5.55;boardsG.add(head);
 COLS.forEach((c,i)=>{if(i){const d=new T.Mesh(new T.BoxGeometry(.04,4.6,.32),mat("#343943"));d.position.set(COLX(i)-1,2.8,0);boardsG.add(d)}
  const l=label(esc(c),"system");l.element.style.fontSize="10.5px";l.element.style.pointerEvents="none";l.position.set(COLX(i),5,.3);boardsG.add(l)});
 boardsG.add(glowRing("#FFB020",5));
})();
reg("boards",place(boardsG,"boards"),"system","Azure Boards",{sub:"the sprint board",ly:6.8});
const cardMeshes={};
CARDS.forEach(cd=>{const sc=screenTex(256,64);const x=sc.cv.getContext("2d");x.fillStyle="#22262D";x.fillRect(0,0,256,64);x.fillStyle=KCOL[cd.k];x.fillRect(0,0,12,64);x.fillStyle="#F2F4F8";x.font="bold 24px Segoe UI, Arial";x.fillText(cd.t,22,40);sc.tx.needsUpdate=true;
 const m=new T.Mesh(new T.BoxGeometry(1.8,.45,.06),[mat("#22262D"),mat("#22262D"),mat("#22262D"),mat("#22262D"),new T.MeshBasicMaterial({map:sc.tx,toneMapped:false}),mat("#22262D")]);
 m.visible=false;m.position.set(0,4.4,.2);boardsG.add(m);m.userData.oid="boards";pickables.push(m);cardMeshes[cd.id]=m});
/* Repos rail */
const reposG=new T.Group();const beadG=new T.Group();const prG=new T.Group();
(function(){
 const rail=new T.Mesh(new T.CylinderGeometry(.16,.16,9,20),mat("#2F6BFF",{emissive:"#2F6BFF",emissiveIntensity:.8}));rail.rotation.z=Math.PI/2;rail.position.y=1.4;reposG.add(rail);
 const baseR=rbox(10,.3,2.4,.1,mat("#22262D"));baseR.position.y=.15;reposG.add(baseR);
 const l=label("main (protected)","system");l.element.style.fontSize="10.5px";l.element.style.pointerEvents="none";l.position.set(-3.6,2.2,0);reposG.add(l);
 reposG.add(beadG,prG,glowRing("#FFB020",4.6));
})();
reg("repos",place(reposG,"repos"),"system","Azure Repos",{sub:"main · branches · PRs",ly:3.6});
/* Pipelines gate */
const ciG=new T.Group();let lamp;
(function(){
 [-1.5,1.5].forEach(x=>{const p=rbox(.6,3.6,.8,.08,mat("#2A2E36"));p.position.set(x,1.8,0);ciG.add(p)});
 const beam=rbox(3.8,.6,.9,.1,mat("#2A2E36"));beam.position.y=3.8;ciG.add(beam);
 lamp=new T.Mesh(new T.SphereGeometry(.42,24,16),mat("#555B66",{emissive:"#000",emissiveIntensity:1.6}));lamp.position.y=4.6;ciG.add(lamp);
 const scan=new T.Mesh(new T.PlaneGeometry(2.4,3.2),new T.MeshBasicMaterial({color:"#5FD3C6",transparent:true,opacity:.08,side:T.DoubleSide}));scan.position.y=1.8;ciG.add(scan);
 ciG.add(glowRing("#FFB020",2.6));
})();
reg("ci",place(ciG,"ci"),"system","Pipelines",{sub:"protected gate",ly:5.8});

/* developer PCs: desk + mini pads (world) + interior (zoom) */
const STN=["q","c","s","v","p"],STNT={q:"My queue",c:"Claim",s:"Sandbox session",v:"Hooks · verify",p:"Sync · push · PR"},STNK={q:"human",c:"enforce",s:"writer",v:"enforce",p:"human"};
const PCX={};
function miniPad(k){const g=new T.Group();const m=new T.Mesh(new T.CylinderGeometry(.55,.6,.14,6),mat("#23262D"));m.position.y=.07;g.add(m);const t=new T.Mesh(new T.CylinderGeometry(.4,.4,.06,6),mat(KCOL[k],{emissive:KCOL[k],emissiveIntensity:.7}));t.position.y=.17;g.add(t);g.add(glowRing("#FFB020",.8));return g}
function stationMesh(s,pc){
 const g=new T.Group(),k=STNK[s],c=KCOL[k];
 const base=new T.Mesh(new T.CylinderGeometry(1.15,1.25,.2,6),mat("#262A31"));base.position.y=.1;g.add(base);
 if(s==="q"){const sc=screenTex(384,256);drawScreen(sc,"Saved query",["My Ready items","Assigned To = @Me","this project · team · sprint","by rank"],"#5FD3C6");
  const p=new T.Mesh(new T.PlaneGeometry(2,1.35),new T.MeshBasicMaterial({map:sc.tx,toneMapped:false,side:T.DoubleSide}));p.position.y=1.5;g.add(p)}
 if(s==="c"){const body=rbox(1,0.85,.45,.1,mat(c,{metalness:.6,roughness:.3}));body.position.y=.9;g.add(body);const sh=new T.Mesh(new T.TorusGeometry(.33,.09,12,30,Math.PI),mat("#C9D0DC",{metalness:.8,roughness:.2}));sh.position.y=1.32;g.add(sh)}
 if(s==="s"){const glass=new T.Mesh(new T.BoxGeometry(2.4,2.2,2.4),new T.MeshStandardMaterial({color:"#9DB8FF",transparent:true,opacity:.12,roughness:.1,metalness:.1,depthWrite:false}));glass.position.y=1.3;g.add(glass);
  const ed=new T.LineSegments(new T.EdgesGeometry(glass.geometry),new T.LineBasicMaterial({color:"#6F95FF"}));ed.position.y=1.3;g.add(ed)}
 if(s==="v"){const sh=new T.Mesh(new T.TorusGeometry(.75,.12,10,40),mat(c,{emissive:c,emissiveIntensity:.9}));sh.position.y=1.2;g.add(sh);const ck=new T.Mesh(new T.OctahedronGeometry(.35),mat("#4CD08A",{emissive:"#4CD08A",emissiveIntensity:1}));ck.position.y=1.2;g.add(ck)}
 if(s==="p"){[-.35,.35].forEach((x,i)=>{const r=new T.Mesh(new T.CylinderGeometry(.1,.1,1.6,12),mat(i?"#2F6BFF":"#FFB020",{emissive:i?"#2F6BFF":"#FFB020",emissiveIntensity:.7}));r.position.set(x,.95,0);g.add(r)});
  const ar=new T.Mesh(new T.ConeGeometry(.3,.5,16),mat("#F2F4F8"));ar.position.y=2;g.add(ar)}
 g.add(glowRing("#FFB020",1.5));return g;
}
const ILOC={q:[-5.6,2.6],c:[-3.4,5.4],s:[0,6.4],v:[3.4,5.4],p:[5.6,2.6]};
PCS.forEach((P,i)=>{
 const n=i+1,id="pc"+n,root=new T.Group();place(root,id);
 const d=desk("writer");root.add(d);
 const o=reg(id,root,"system","PC "+n+" · "+P.dev,{sub:"click to go inside",ly:4.6});
 o.screen=d.userData.screen;
 // mini pads in front of the desk (world view)
 STN.forEach((s,j)=>{const m=miniPad(STNK[s]);m.position.set(-3+j*1.5,0,3.2);root.add(m);m.traverse(x=>{if(x.isMesh){x.userData.oid=s+n;pickables.push(x)}});m.userData.mini=s+n});
 // hat agent above
 const hat=agent("writer");hat.position.set(-2.3,0,-.9);hat.scale.setScalar(.75);root.add(hat);hat.traverse(x=>{if(x.isMesh){x.userData.oid="hat"+n;pickables.push(x)}});
 OBJ["hat"+n]={id:"hat"+n,root:hat,k:"writer",t:P.hat+" · PC "+n,pickables:[],labelObj:null,parentPc:n,interior:false,drag:false,home:hat.position.clone()};
 // interior (hidden until zoom)
 const inner=new T.Group();inner.visible=false;root.add(inner);
 const floorI=new T.Mesh(new T.CircleGeometry(8.5,64),new T.MeshStandardMaterial({color:"#262B36",roughness:.75,transparent:true,opacity:.97}));floorI.rotation.x=-Math.PI/2;floorI.position.set(0,.06,3);inner.add(floorI);
 const rim=new T.Mesh(new T.TorusGeometry(8.5,.06,8,120),mat("#2F6BFF",{emissive:"#2F6BFF",emissiveIntensity:1}));rim.rotation.x=Math.PI/2;rim.position.set(0,.08,3);inner.add(rim);
 const st={};
 STN.forEach(s=>{const g=stationMesh(s,n);g.position.set(ILOC[s][0],.06,ILOC[s][1]);inner.add(g);
  const sid=s+n;g.traverse(x=>{if(x.isMesh){x.userData.oid=sid;pickables.push(x)}});st[s]=g;
  const l=label(esc(STNT[s])+`<small>${esc(N[sid].s[0])}</small>`,STNK[s]);l.position.set(0,3.1,0);g.add(l);l.element.addEventListener("click",e=>{e.stopPropagation();onPick(sid)});
  OBJ[sid]={id:sid,root:g,k:STNK[s],t:STNT[s]+" (PC "+n+")",pickables:[],labelObj:l,parentPc:n,interior:true,drag:false,home:g.position.clone()};
 });
 // agents inside the sandbox, with orbiting skill chips
 const hats=[P.hat].concat(n===1?["integration-engineer"]:[]);
 const sandboxAgents=[];
 hats.forEach((h,j)=>{const a=agent("writer");a.scale.setScalar(.7);a.position.set(-0.45+j*.9,.2,0);st.s.add(a);const oid=j?"ie"+n:"s"+n;a.traverse(x=>{if(x.isMesh){x.userData.oid=oid;pickables.push(x)}});sandboxAgents.push({g:a,ros:h});
  if(j){const l=label(esc(h),"writer");l.position.set(0,3.2,0);a.add(l);l.element.addEventListener("click",e=>{e.stopPropagation();onPick(oid)});OBJ[oid]={id:oid,root:a,k:"writer",t:h+" · PC "+n,pickables:[],labelObj:l,parentPc:n,interior:true,drag:false,home:a.position.clone()}}});
 PCX[n]={root,inner,st,desk:d,sandboxAgents,hat};
});

/* ---------- skill chips ---------- */
const chipSets=[];
function addChips(parent,skills,y,radius,cls,stack,hooks){
 const grp=new T.Group();grp.position.y=y;parent.add(grp);
 const all=skills.map(t=>[t,cls]).concat((hooks||[]).map(t=>[t,"hk"]));
 const list=all.length>8?all.slice(0,7).concat([["+"+(all.length-7)+" more · see the inspector","more"]]):all;
 list.forEach(([s,c],i)=>{const el=document.createElement("div");el.className="chip"+(c?" "+c:"");el.textContent=s;const o=new X.CSS2DObject(el);
  if(stack)o.position.set(stack.x,i*.62,stack.z);else{const a=i/list.length*Math.PI*2;o.position.set(Math.cos(a)*radius,(i%2)*.35,Math.sin(a)*radius)}
  o.userData.rank=i;grp.add(o)});
 grp.visible=false;const cs={grp,radius,stack:!!stack,pc:0,interior:false};chipSets.push(cs);return cs;
}
function rosterOf(n){return ROSTER.find(r=>r.n===n)}
const agentChips={};
["ba","spec","arch","critic","split","rev","la","learn","po","dom","lead","merge"].forEach(id=>{const I=INFO[id]||{},r=I.ros?rosterOf(I.ros):null;const sk=(I.skills||[]).concat(r?r.skills:[]);if(sk.length)agentChips[id]=addChips(OBJ[id].root,[...new Set(sk)],2.2,1.9)});
Object.keys(EXTRA).forEach(id=>{const r=rosterOf(EXTRA[id].ros);if(r)agentChips[id]=addChips(OBJ[id].root,r.skills,2.1,1.8)});
PCS.forEach((P,i)=>{const n=i+1,px=PCX[n],sk=(rosterOf(P.hat)||{skills:[]}).skills,V=INFO["v"+n]||{};
 const tag=(cs,interior)=>{cs.pc=n;cs.interior=interior;return cs};
 agentChips["s"+n]=tag(addChips(px.st.s,sk,3.9,0,"",{x:-.9,z:-1.5}),true);
 agentChips["hat"+n]=tag(addChips(px.hat,sk,2,1.7),false);
 agentChips["v"+n]=tag(addChips(px.st.v,V.skills||[],3.9,0,"",{x:1.7,z:-1.2},V.hooks||[]),true);
 px.sandboxAgents.slice(1).forEach(a=>{agentChips["ie"+n]=tag(addChips(a.g,(rosterOf(a.ros)||{skills:[]}).skills,3.6,0,"",{x:2.2,z:0}),true)});
});
function syncChips(){Object.entries(agentChips).forEach(([key,cs])=>{let v;
 if(zoomPc)v=cs.pc===zoomPc&&(key==="s"+zoomPc||key==="v"+zoomPc||showAll||selId===key||(key==="hat"+zoomPc&&selId==="s"+zoomPc));
 else v=!cs.interior&&(showAll||selId===key||(!!cs.pc&&selId==="s"+cs.pc));
 cs.grp.visible=v});dirty=true}
let showAll=false;

/* ---------- tokens ---------- */
const TOKC={R:"#8FB3FF",A:"#4C86FF",B:"#5FD3C6",C:"#FFB020"};
const tokObj={};
Object.keys(TOKS).forEach(k=>{const c=TOKC[k];const m=new T.Mesh(new T.SphereGeometry(.42,24,16),new T.MeshStandardMaterial({color:c,emissive:c,emissiveIntensity:1.05,roughness:.3}));m.visible=false;m.userData.nofade=true;scene.add(m);
 const l=label(TOKS[k].l,c,"tok");l.userData.tok=true;l.position.y=.85;m.add(l);tokObj[k]={m,l,path:null}});

/* ---------- anchors ---------- */
let zoomPc=0;
const _v=new T.Vector3();
function anchor(id){
 const m=/^([qcsvp])([123])$/.exec(id);
 if(m){const n=+m[2],px=PCX[n];
  if(zoomPc===n){px.st[m[1]].getWorldPosition(_v);return _v.clone().add(new T.Vector3(0,2.4,0))}
  const j=STN.indexOf(m[1]);const v=new T.Vector3(-3+j*1.5,1.1,3.2);return px.root.localToWorld(v)}
 const o=OBJ[id];if(!o)return new T.Vector3();
 const h={boards:[0,6.2,.6],repos:[2.5,2.6,0],ci:[0,5.3,0]}[id]||[0,(o.k==="human"&&id!=="plan")?2.9:2.6,0];
 if(/^pc[123]$/.test(id))return o.root.localToWorld(new T.Vector3(0,4,0));
 return o.root.localToWorld(new T.Vector3(...h));
}

/* ---------- state ---------- */
function stateAt(k){
 const st={tok:{},cards:{},commits:0,prs:0,ci:"idle",pc:{}};
 for(let i=0;i<k;i++){const s=STEPS[i];
  for(const t in (s.tok||{})){const v=s.tok[t];st.tok[t]=v?{at:v.at,l:v.l||(st.tok[t]&&st.tok[t].l)||TOKS[t].l}:null}
  Object.assign(st.cards,s.cards||{});Object.assign(st.pc,s.pc||{});
  if(s.commits!=null)st.commits=s.commits;if(s.prs!=null)st.prs=s.prs;if(s.ci)st.ci=s.ci;}
 return st;
}
function tokPos(st,t){
 const at=st.tok[t]&&st.tok[t].at;if(!at)return null;
 const same=Object.keys(TOKS).filter(k=>st.tok[k]&&st.tok[k].at===at);const i=same.indexOf(t);
 return anchor(at).add(new T.Vector3((i-(same.length-1)/2)*1,0,0));
}
function arc(a,b){const mid=a.clone().lerp(b,.5);mid.y+=1.5+a.distanceTo(b)*.18;return new T.QuadraticBezierCurve3(a,mid,b)}

/* ---------- step edges: streaming packets ---------- */
const edgeG=new T.Group();scene.add(edgeG);
let edges=[];
const DOTG=new T.SphereGeometry(.11,10,8),DOTM=new T.MeshBasicMaterial({color:"#FFD27A"});
function buildEdges(step){
 edgeG.children.forEach(o=>{if(o.isLine){o.geometry.dispose();o.material.dispose()}});edgeG.clear();edges=[];if(!step)return;
 step.e.forEach(([a,b])=>{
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
STEPS.forEach(s=>s.e.forEach(([a,b])=>{(REL[a]=REL[a]||new Set()).add(b);(REL[b]=REL[b]||new Set()).add(a)}));
Object.keys(EXTRA).forEach(id=>{const n=EXTRA[id].near;(REL[id]=REL[id]||new Set()).add(n);(REL[n]=REL[n]||new Set()).add(id)});
const relG=new T.Group();scene.add(relG);let relIds=[];
function clearRel(){relG.children.forEach(l=>{l.geometry.dispose();l.material.dispose()});relG.clear();dirty=true}
function showRelations(id){clearRel();relIds=[...(REL[id]||[])].filter(r=>OBJ[r]||/^[qcsvp][123]$/.test(r));
 relIds.forEach(r=>{const geo=new T.BufferGeometry().setFromPoints(new Array(30).fill(0).map(()=>new T.Vector3()));const l=new T.Line(geo,new T.LineDashedMaterial({color:"#8FB3FF",dashSize:.5,gapSize:.35,transparent:true,opacity:.7}));l.userData.to=r;l.userData.nofade=true;relG.add(l)})}
function updateRelations(){if(!selId)return;relG.children.forEach(l=>{const A=anchor(selId),B=anchor(l.userData.to),key=akey(A,B);if(key===l.userData.key)return;l.userData.key=key;const pos=l.geometry.attributes.position;arc(A,B).getPoints(29).forEach((p,i)=>pos.setXYZ(i,p.x,p.y,p.z));pos.needsUpdate=true;l.computeLineDistances();l.geometry.computeBoundingSphere()})}

/* ---------- UI: boards pane ---------- */
const PTS={C:3,A:5,B:3},RANK={C:1,A:2,B:3},OWN={F:["PO","human"],P:["PL","human"],A:["DA","writer"],B:["DB","system"],C:["DC","advisory"]};
const DAY={10:1,11:1,12:1,13:1,14:2,15:3,16:4,17:4,18:5,19:5,20:5,21:6,22:7,23:7,24:8,25:9,26:10};
const boardsPane=$("boardsPane");
function renderBoards(st,k){
 const day=DAY[k]||0;
 const remaining=["A","B","C"].reduce((a,c)=>a+(st.cards[c]&&st.cards[c]!=="Closed"?PTS[c]:(st.cards[c]?0:0)),0);
 const total=11;
 const phase=day?`Sprint 07 · day ${day} of 10`:(k>=9?"Sprint 07 starts tomorrow":"Backlog refinement (before the sprint)");const asg=id=>!["A","B","C"].includes(id)||k>=10;
 const burn=[];for(let d=1;d<=10;d++){let r=null;if(day&&d<=day){const kk=Object.keys(DAY).filter(x=>DAY[x]<=d).map(Number);const lastK=Math.max(...kk.filter(x=>x<=k));const s2=stateAt(lastK);r=["A","B","C"].reduce((a,c)=>a+(s2.cards[c]&&s2.cards[c]!=="Closed"?PTS[c]:0),0)}burn.push(r)}
 const W=250,H=54,px=d=>8+(d-1)*(W-16)/9,py=v=>6+(1-v/total)*(H-14);
 const ideal=`M${px(1)},${py(total)} L${px(10)},${py(0)}`;
 const act=burn.map((v,i)=>v==null?null:[px(i+1),py(v)]).filter(Boolean);
 const actual=act.length?"M"+act.map(p=>p.join(",")).join(" L"):"";
 const lanes=COLS.map(c=>{const ids=CARDS.filter(cd=>st.cards[cd.id]===c);
  return `<div class="lane"><h3><span>${esc(c)}</span><span>${ids.length}</span></h3><div class="drop">${ids.map(cd=>{const o=OWN[cd.id];return `<button class="card" data-card="${cd.id}" style="--k:${KCOL[cd.k]}"><span class="id">AB#${cd.t.split(" ")[0]}</span><span class="tt">${esc(cd.t.split(" ").slice(1).join(" "))}</span><span class="av" style="--k:${asg(cd.id)?KCOL[o[1]]:"#555B66"}" title="${asg(cd.id)?"Assigned":"Unassigned"}">${asg(cd.id)?o[0]:"–"}</span><span class="meta">${k>=10&&RANK[cd.id]?"rank "+RANK[cd.id]+" · ":""}${PTS[cd.id]?PTS[cd.id]+" pts · ":""}${cd.id==="F"?"Feature":cd.id==="P"?"Planning item":"Child of AB#1200"}</span></button>`}).join("")}</div></div>`}).join("");
 const TR={8:["AB#1201 docs","PR 37","3f9a1c2","5d0b7f1","PR validation #37"],19:["AB#1212","PR 41","c2d81f5","7b2e0d4","PR validation #41"],20:["AB#1212","PR 41","c2d81f5","7b2e0d4","PR validation #41"],22:["AB#1210","PR 44","e5b7a90","9a04be3","PR validation #44, rerun on the new main"],23:["AB#1211","PR 46","48aa0c3","1f6c2d8","PR validation #46, revalidated on the new main"]}[k];
 const turn=TR?`<b>Merge turn</b> · ${TR[0]} · ${TR[1]}<br>merger: Lead · source ${TR[2]} → target main @ ${TR[3]}<br>${TR[4]}<br><small style="color:var(--muted)">Sample IDs and SHAs, for illustration.</small>`:"";
 boardsPane.innerHTML=`<h2>Azure Boards</h2><p class="sub">Team Factory · Feature AB#1200 "cancel an order before it ships"</p>
 <div class="sprint"><div class="row"><span class="ph">${esc(phase)}</span><span style="color:var(--muted);font-size:12px">${day?remaining+" / "+total+" pts left":""}</span></div>
 <div class="days" aria-hidden="true">${Array.from({length:10},(_,i)=>`<i class="${i+1<day?"d":i+1===day?"t":""}"></i>`).join("")}</div>
 <svg viewBox="0 0 ${W} ${H}" width="100%" height="${H}" role="img" aria-label="Burndown: ${day?remaining+" of "+total+" points left on day "+day:"the sprint has not started"}"><path d="${ideal}" stroke="#8A93A6" stroke-dasharray="4 4" fill="none"/>${actual?`<path d="${actual}" stroke="#FFB020" stroke-width="2.5" fill="none"/>`:""}${act.length?`<circle cx="${act[act.length-1][0]}" cy="${act[act.length-1][1]}" r="3.2" fill="#FFB020"/>`:""}</svg>
 <div style="font-size:11px;color:var(--muted)">Burndown of an illustrative sprint: dashed is ideal, amber is actual; points count until the owner closes the item.</div></div>
 ${lanes}
 ${turn?`<div class="turn">${turn}</div>`:""}
 <div class="legend"><span><i style="--k:#8FB3FF"></i>Human</span><span><i style="--k:#4C86FF"></i>Writer</span><span><i style="--k:#B48CFF"></i>Judge</span><span><i style="--k:#FFB020"></i>Advisory</span><span><i style="--k:#FF7A6B"></i>Enforcement</span><span><i style="--k:#5FD3C6"></i>Azure DevOps</span></div>`;
}
boardsPane.addEventListener("click",e=>{const b=e.target.closest(".card");if(!b)return;const map={F:"po",P:"pown",A:"pc1",B:"pc2",C:"pc3"};onPick(map[b.dataset.card],{focus:true})});

/* ---------- UI: inspector ---------- */
const pStep=$("pStep"),pObj=$("pObj"),pWhat=$("pWhat");
const TABS=[["tStep",pStep],["tObj",pObj],["tWhat",pWhat]];
function tab(which){TABS.forEach(([t,p])=>{const on=p===which;$(t).setAttribute("aria-selected",String(on));$(t).tabIndex=on?0:-1;p.hidden=!on})}
document.querySelector('[role="tablist"]').addEventListener("keydown",e=>{const i=TABS.findIndex(([t])=>$(t)===document.activeElement);if(i<0)return;const j={ArrowRight:(i+1)%3,ArrowLeft:(i+2)%3,Home:0,End:2}[e.key];if(j==null)return;e.preventDefault();tab(TABS[j][1]);$(TABS[j][0]).focus()});
function keepFocus(root,fn){const a=document.activeElement;let sel=null;const inside=!!a&&a!==document.body&&root.contains(a);
 if(inside){for(const at of ["data-card","data-go","data-step","data-w","data-act"])if(a.hasAttribute(at)){sel=`[${at}="${a.getAttribute(at)}"]`;break}if(!sel&&a.id)sel="#"+a.id}
 fn();if(!inside)return;const b=(sel&&root.querySelector(sel))||root.querySelector("[data-act],h3");if(b)b.focus({preventScroll:true})}
$("tStep").onclick=()=>tab(pStep);$("tObj").onclick=()=>tab(pObj);$("tWhat").onclick=()=>tab(pWhat);
const md=s=>esc(s).replace(/`([^`]+)`/g,"<code>$1</code>");
const chips=(a,c)=>a&&a.length?`<div class="chips">${a.map(x=>`<code${c?' class="hk"':""}>${esc(x)}</code>`).join("")}</div>`:'<span style="color:var(--muted)">none</span>';
const QA=`<div class="qa"><div><b>Who takes the request first?</b>The Product Owner. It becomes a Feature in Boards (steps 1–2).</div><div><b>Who divides it?</b>One planning owner's docs session. The splitter drafts the items, and a human publishes and reconciles them (steps 3–9).</div><div><b>How do agents "listen" to Azure?</b>They don't poll. Each developer opens a saved query (Assigned To = @Me) and claims (steps 11–12).</div><div><b>Who merges inside each PC?</b>The developer syncs main into their own branch. Only the Lead or backup merges into main (steps 17, 20–23).</div></div>`;
const PICK=()=>`<b style="display:block;margin-top:10px">Inspect any object</b><select class="sel" id="objPick" aria-label="Choose an object to inspect" style="width:100%;margin-top:4px"><option value="">Choose…</option>${objectOptions(null)}</select>`;
function renderStep(k){
 if(!k){pStep.innerHTML=`<h3 tabindex="-1">Ready to start</h3><p class="what">Press <b>Play</b> to follow one change through ${STEPS.length} steps. Drag to orbit the world, click any object to inspect it, and click a developer PC to go inside it.</p>${QA}${PICK()}`;return}
 const s=STEPS[k-1];
 pStep.innerHTML=`<h3 tabindex="-1">Step ${k} · ${esc(s.t)}</h3><p class="what">${md(s.what)}</p>
 <dl><dt>Who</dt><dd>${esc(s.who)}</dd><dt>Gate</dt><dd class="gate">${esc(s.gate)}</dd><dt>Output</dt><dd>${esc(s.out)}</dd><dt>Model</dt><dd>${esc(s.model)}</dd></dl>
 <b>How it works</b><ol>${s.how.map(h=>`<li>${md(h)}</li>`).join("")}</ol>
 <dl><dt>Skills</dt><dd>${chips(s.skills)}</dd><dt>Hooks</dt><dd>${chips(s.hooks,1)}</dd>${s.pilot?`<dt>Pilot</dt><dd>${esc(s.pilot)}</dd>`:""}</dl>
 <div class="rel">${s.act.map(a=>`<button data-go="${a}">${esc(titleOf(a))}</button>`).join("")}</div>${PICK()}`;
}
function titleOf(id){const o=OBJ[id];if(o)return o.t;return N[id]?N[id].t:id}
function infoOf(id){if(EXTRA[id])return {ros:EXTRA[id].ros,steps:[]};
 const h=/^hat([123])$/.exec(id);if(h){const n=+h[1];return {ros:PCS[n-1].hat,role:"The hat this developer's sessions wear: the "+PCS[n-1].hat+" subagent and its skills. Go inside the PC to see the session itself.",steps:(INFO["s"+n]||{}).steps||[]}}
 if(id==="ie1")return {ros:"integration-engineer",role:"PC 1's second hat in the same session, for the API contract and its compatibility tests.",steps:(INFO.s1||{}).steps||[]};
 return INFO[id]||{}}
const ITEM={1:"1210",2:"1211",3:"1212"},SLUG={1:"1210-cancel-api",2:"1211-cancel-ui",3:"1212-db-expand"};
const perPc=(s,n)=>s&&n>1?s.replace(/AB-1210-cancel-api/g,"AB-"+SLUG[n]).replace(/1210/g,ITEM[n]):s;
function revNow(){return cur===18||cur===22?"Codex, the one cross-family slot, because a risk tag asks for it. QA adds evidence, not a second review.":cur===23?"pr-reviewer on Sonnet, the default slot.":"pr-reviewer on Sonnet by default; Codex when a risk tag asks for a cross-family review."}
function kindOf(id){if(EXTRA[id])return EXTRA[id].k;const o=OBJ[id];return o?o.k:(N[id]?N[id].k:"system")}
function renderObj(id){
 const I0=infoOf(id),mm=/^[qcsvp]([123])$/.exec(id),pn=mm?+mm[1]:0;
 const I=pn>1?Object.assign({},I0,{role:perPc(I0.role,pn),how:(I0.how||[]).map(h=>perPc(h,pn)),gate:perPc(I0.gate,pn)}):I0;
 const r=I.ros?rosterOf(I.ros):null,k=kindOf(id);
 const skills=[...new Set((I.skills||[]).concat(r?r.skills:[]).concat((I.extra||[]).flatMap(x=>{const e=rosterOf(x);return e?e.skills:[]})))];
 const m=/^(?:pc|hat|ie|[qcsvp])([123])$/.exec(id);const n=m?+m[1]:0;
 const t=/^s[123]$/.test(id)?"Claude session · "+PCS[n-1].hat+(n===1?" + integration-engineer":""):titleOf(id);
 const rel=[...(REL[id]||[])];
 pObj.innerHTML=`<h3 tabindex="-1"><span>${esc(t)}</span><span class="pill" style="--k:${KCOL[k]}">${KNAME[k]}</span></h3>
 <p class="what">${esc(I.role||(r&&r.p)||"")}</p>
 <div class="acts"><button class="btn" data-act="focus">Focus camera</button>${n&&zoomPc!==n?`<button class="btn" data-act="enter" data-pc="${n}">Go inside PC ${n}</button>`:""}${zoomPc?`<button class="btn" data-act="back">Back to the world</button>`:""}</div>
 ${I.how?`<b>How to work</b><ol>${I.how.map(h=>`<li>${md(h)}</li>`).join("")}</ol>`:""}
 <dl>${r?`<dt>Inputs</dt><dd>${esc(r.in)}</dd><dt>Outputs</dt><dd>${esc(r.out)}</dd>`:""}
 <dt>Skills</dt><dd>${chips(skills)}</dd><dt>Tools</dt><dd>${esc(I.tools||(r&&r.tools)||"-")}</dd><dt>Hooks</dt><dd>${chips(I.hooks,1)}</dd>
 ${id==="rev"?`<dt>Now</dt><dd>${esc(revNow())}</dd>`:""}<dt>Model</dt><dd>${esc(I.model||(r&&r.model)||"-")}</dd>${I.gate?`<dt>Gate</dt><dd class="gate">${esc(I.gate)}</dd>`:""}${r&&r.never&&r.never!=="-"?`<dt>Never</dt><dd>${esc(r.never)}</dd>`:""}</dl>
 ${rel.length?`<b>Related to</b><div class="rel">${rel.map(x=>`<button data-go="${x}">${esc(titleOf(x))}</button>`).join("")}</div>`:""}
 ${I.steps&&I.steps.length?`<b style="display:block;margin-top:8px">Appears in steps</b><div class="rel">${I.steps.map(s=>`<button data-step="${s}">${s}. ${esc(STEPS[s-1].t)}</button>`).join("")}</div>`:""}
 <b style="display:block;margin-top:10px">All objects</b><select class="sel" id="objPick" aria-label="Choose an object to inspect" style="width:100%;margin-top:4px">${objectOptions(id)}</select>`;
}
function renderObjEmpty(){pObj.innerHTML=`<h3 tabindex="-1">Inspect an object</h3><p class="what">Click any object in the 3D world, or choose one here. A developer PC opens to show what happens inside it.</p><select class="sel" id="objPick" aria-label="Choose an object to inspect" style="width:100%;margin-top:4px"><option value="">Choose…</option>${objectOptions(null)}</select>`}
function objectOptions(cur){
 const ids=Object.keys(OBJ).filter(i=>!/^[qcsvp][123]$/.test(i)).concat(...[1,2,3].map(n=>STN.map(s=>s+n)));
 return ids.map(i=>`<option value="${i}"${i===cur?" selected":""}>${esc(titleOf(i))}</option>`).join("");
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
 if(a.dataset.act==="focus")focusOn(selId);if(a.dataset.act==="enter")enterPc(+a.dataset.pc);if(a.dataset.act==="back")exitPc();
}));
[pObj,pStep].forEach(p=>p.addEventListener("change",e=>{if(e.target.id==="objPick"&&e.target.value)onPick(e.target.value,{focus:true})}));

/* ---------- selection, hover ---------- */
let selId=null;
function haloOf(id){const o=OBJ[id];if(!o)return null;let h=null;o.root.children.forEach(c=>{if(c.userData&&c.userData.halo)h=c});return h}
function setLabelOn(id,on){const o=OBJ[id];if(o&&o.labelObj)o.labelObj.element.classList.toggle("on",on)}
function pcOf(id){const m=/^(?:pc|hat|ie|[qcsvp])([123])$/.exec(id);return m?+m[1]:0}
const insidePc=id=>/^(?:ie|[qcsvp])[123]$/.test(id);
function onPick(id,opt){
 opt=opt||{};if(!id)return;const n=pcOf(id);
 if(/^pc[123]$/.test(id)&&!opt.focus){if(zoomPc!==n)enterPc(n)}
 else if(insidePc(id)){if(zoomPc!==n&&(opt.focus||zoomPc))enterPc(n)}
 else if(zoomPc&&n!==zoomPc)exitPc(true);
 if(selId)setLabelOn(selId,false);selId=id;setLabelOn(id,true);
 showRelations(id);renderObj(id);tab(pObj);syncChips();
 if(opt.focus)focusOn(id);
 const h=pObj.querySelector("h3");if(h&&opt.kbd!==false)h.focus({preventScroll:true});
}
const tip=$("tip");
function showTip(id,x,y){if(!id){tip.style.display="none";return}const k=kindOf(id);tip.innerHTML=`<b>${esc(titleOf(id))}</b><span style="color:${KCOL[k]}">${KNAME[k]}</span> · click to inspect${/^pc/.test(id)?", or go inside":""}`;tip.style.display="block";const r=stage.getBoundingClientRect();tip.style.left=Math.min(x-r.left+14,r.width-270)+"px";tip.style.top=(y-r.top+14)+"px"}

/* ---------- picking + drag ---------- */
const ray=new T.Raycaster(),ptr=new T.Vector2(),plane=new T.Plane(new T.Vector3(0,1,0),-.35);
function pickAt(e){const r=canvas.getBoundingClientRect();ptr.set((e.clientX-r.left)/r.width*2-1,-(e.clientY-r.top)/r.height*2+1);ray.setFromCamera(ptr,camera);
 const hits=ray.intersectObjects(pickables.filter(m=>!m.userData.halo&&visibleDeep(m)&&(!zoomPc||isDesc(m,PCX[zoomPc].root))),false);return hits.length?hits[0].object.userData.oid:null}
function visibleDeep(o){while(o){if(!o.visible)return false;o=o.parent}return true}
let gest=null;
function planeHit(e){const r=canvas.getBoundingClientRect();ptr.set((e.clientX-r.left)/r.width*2-1,-(e.clientY-r.top)/r.height*2+1);ray.setFromCamera(ptr,camera);const p=new T.Vector3();return ray.ray.intersectPlane(plane,p)?p:null}
canvas.addEventListener("pointerdown",e=>{
 if(gest){if(gest.drag)e.stopImmediatePropagation();return}
 if(e.button!==0||!e.isPrimary)return;
 const id=pickAt(e);gest={pid:e.pointerId,x:e.clientX,y:e.clientY,id,drag:null};
 if(id&&OBJ[id]&&OBJ[id].drag&&!zoomPc){const p=planeHit(e);if(p){gest.drag={off:p.sub(OBJ[id].root.position),moved:false};controls.enabled=false;e.stopImmediatePropagation();try{canvas.setPointerCapture(e.pointerId)}catch(_){}}}
},{capture:true});
canvas.addEventListener("pointermove",e=>{
 if(gest&&e.pointerId!==gest.pid)return;
 if(gest&&gest.drag){if(Math.hypot(e.clientX-gest.x,e.clientY-gest.y)>4)gest.drag.moved=true;
  if(gest.drag.moved){const p=planeHit(e);if(p){const o=OBJ[gest.id].root;o.position.x=T.MathUtils.clamp(p.x-gest.drag.off.x,-60,60);o.position.z=T.MathUtils.clamp(p.z-gest.drag.off.z,-45,45);placeParked();shadowDirty()}canvas.style.cursor="grabbing"}return}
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
function focusOn(id){fitName=null;const a=anchor(id);const d=/^(boards|repos|ci)$/.test(id)?16:zoomPc?9:11;flyTo([a.x+d*.35,a.y+d*.7,a.z+d*.9],[a.x,a.y-1,a.z],900)}
document.querySelectorAll("[data-view]").forEach(b=>b.addEventListener("click",()=>{if(zoomPc)exitPc(true);goView(b.dataset.view,1000)}));

/* ---------- zoom into a PC ---------- */
const fadeList=[];
function setFade(on,keepRoot){
 scene.traverse(m=>{if(!m.isMesh&&!m.isLine&&!m.isLineSegments)return;if(m===floor||m.userData.nofade||m.userData.halo)return;
  let p=m,inside=false;while(p){if(p===keepRoot){inside=true;break}p=p.parent}
  if(inside)return;
  const ms=Array.isArray(m.material)?m.material:[m.material];
  ms.forEach(mt=>{if(on){if(mt.userData.o0==null){mt.userData.o0=mt.opacity;mt.userData.t0=mt.transparent}mt.transparent=true;mt.opacity=Math.min(mt.userData.o0,.32)}else if(mt.userData.o0!=null){mt.opacity=mt.userData.o0;mt.transparent=mt.userData.t0;delete mt.userData.o0}mt.needsUpdate=true})});
 scene.traverse(o=>{if(!o.isCSS2DObject||o.userData.tok)return;if(keepRoot&&isDesc(o,keepRoot))return;o.visible=!on});dirty=true;
}
function haloOp(h,on){return on?(zoomPc&&!isDesc(h,PCX[zoomPc].root)?.3:.9):0}
function isDesc(o,r){while(o){if(o===r)return true;o=o.parent}return false}
let savedPose=null,entryFocus=null;
function pcPose(n){const P=PCX[n].root.position;return {p:[P.x,P.y+13,P.z+17],t:[P.x,P.y+1.5,P.z+3.5]}}
function enterPc(n){
 if(zoomPc===n)return;
 if(zoomPc)exitPc(true);else{savedPose={p:camera.position.toArray(),t:controls.target.toArray(),fit:fitName};entryFocus=document.activeElement}
 zoomPc=n;fitName=null;const px=PCX[n];px.inner.visible=true;
 px.root.children.forEach(c=>{if(c.userData.mini)c.visible=false});
 setFade(true,px.root);syncChips();pcLight.position.set(px.root.position.x,9,px.root.position.z+3.5);pcLight.intensity=60;setActive(cur?STEPS[cur-1]:null);shadowDirty();
 const v=pcPose(n);flyTo(v.p,v.t,1100);
 $("backBtn").hidden=false;placeParked();
 if(selId)keepFocus(pObj,()=>renderObj(selId));
 announce(`Inside PC ${n} · ${PCS[n-1].dev}: queue, claim, sandbox session, hooks and verify, sync and PR.`);
}
function exitPc(silent){
 if(!zoomPc)return;const px=PCX[zoomPc];px.inner.visible=false;px.root.children.forEach(c=>{if(c.userData.mini)c.visible=true});
 setFade(false);zoomPc=0;pcLight.intensity=0;$("backBtn").hidden=true;syncChips();setActive(cur?STEPS[cur-1]:null);shadowDirty();placeParked();
 if(selId)keepFocus(pObj,()=>renderObj(selId));
 const back="Back in the world view. "+(cur?`<b>Step ${cur} · ${esc(STEPS[cur-1].t)}</b>`:"Step 0.");
 if(silent){announce(back);return}
 if(savedPose){flyTo(savedPose.p,savedPose.t,1000);fitName=savedPose.fit}else goView("pcs",1000);
 const f=entryFocus;entryFocus=null;if(f&&f.isConnected&&f!==document.body&&f.offsetParent!==null)f.focus({preventScroll:true});else canvas.focus({preventScroll:true});
 announce(back);
}
$("backBtn").onclick=()=>exitPc();
addEventListener("keydown",e=>{if(e.key==="Escape"&&zoomPc)exitPc()});

/* ---------- toggles ---------- */
$("skillsBtn").onclick=e=>{showAll=!showAll;e.currentTarget.setAttribute("aria-pressed",String(showAll));e.currentTarget.textContent=showAll?"Hide skills":"Show all skills";syncChips()};
$("fxBtn").onclick=e=>{fx=!fx;e.currentTarget.setAttribute("aria-pressed",String(fx));dirty=true};
$("layoutBtn").onclick=()=>{Object.values(OBJ).forEach(o=>{if(!o.interior)o.root.position.copy(o.home)});placeParked();shadowDirty();if(zoomPc){const v=pcPose(zoomPc);flyTo(v.p,v.t,700)}};

/* ---------- step engine ---------- */
const stepsEl=$("steps"),countEl=$("count"),capEl=$("cap"),playBtn=$("playBtn"),speedSel=$("speed");
stepsEl.innerHTML=STEPS.map((s,i)=>`<li><button data-s="${i+1}" aria-label="Step ${i+1}: ${esc(s.t)}" title="${i+1}. ${esc(s.t)}">${i+1}</button></li>`).join("");
stepsEl.addEventListener("click",e=>{const b=e.target.closest("button");if(b){stop();go(+b.dataset.s,false)}});
let cur=0,curSt=stateAt(0),pend=null,playing=false,timer=0,moves=[],moveT0=0,moveDur=0;
function announce(s){capEl.innerHTML=s}
function placeParked(){Object.keys(tokObj).forEach(t=>{if(moves.find(m=>m.t===t))return;const p=tokPos(curSt,t),o=tokObj[t];if(p){o.m.visible=true;o.m.position.copy(p);o.l.element.textContent=curSt.tok[t].l}else o.m.visible=false});dirty=true}
function movePts(m){const a=m.from?anchor(m.from).add(m.off):m.start;return [a].concat(m.via.map(anchor)).concat([tokPos(curSt,m.t)||a])}
function applyAll(st,k,snap){applyWorld(st,k,snap);keepFocus(boardsPane,()=>renderBoards(st,k));if(zoomPc)setFade(true,PCX[zoomPc].root);dirty=true}
function placeToks(st){Object.keys(tokObj).forEach(t=>{const p=tokPos(st,t),o=tokObj[t];if(p){o.m.visible=true;o.m.position.copy(p);o.l.element.textContent=st.tok[t].l}else o.m.visible=false})}
function setActive(step){
 dirty=true;Object.values(OBJ).forEach(o=>{const h=haloOf(o.id);const on=!!(step&&step.act.includes(o.id));if(h)h.material.opacity=haloOp(h,on);if(o.labelObj&&o.id!==selId)o.labelObj.element.classList.toggle("on",on)});
 [1,2,3].forEach(n=>{PCX[n].root.children.forEach(c=>{if(c.userData.mini){const on=!!(step&&step.act.includes(c.userData.mini));c.children.forEach(x=>{if(x.userData.halo)x.material.opacity=haloOp(x,on)})}});
  STN.forEach(s=>{const g=PCX[n].st[s];const on=!!(step&&step.act.includes(s+n));g.children.forEach(x=>{if(x.userData&&x.userData.halo)x.material.opacity=haloOp(x,on)});const o=OBJ[s+n];if(o.labelObj)o.labelObj.element.classList.toggle("on",on)})});
}
const BEADG=new T.SphereGeometry(.3,16,12),RINGG=new T.TorusGeometry(.32,.07,10,30);
function pool(g,n,mk){while(g.children.length<n)g.add(mk(g.children.length));g.children.forEach((c,i)=>c.visible=i<n)}
const CIT={8:"docs PR validation green",17:"PR validation running",18:"PR validation green",19:"PR validation green",20:"main CI green after the merge",21:"PR validation running · A and B",22:"main CI green after the merge",23:"revalidated on the new main, then green"};
function applyWorld(st,k,snap){
 // board cards
 CARDS.forEach(cd=>{const m=cardMeshes[cd.id],col=st.cards[cd.id];if(!col){m.visible=false;return}
  const ci=COLS.indexOf(col),same=CARDS.filter(c=>st.cards[c.id]===col).map(c=>c.id);const tgt=new T.Vector3(COLX(ci),4.4-same.indexOf(cd.id)*.62,.2);
  if(snap||!m.visible||reduce()){m.position.copy(tgt)}m.userData.tgt=tgt;m.visible=true});
 // repos
 pool(beadG,st.commits,i=>{const b=new T.Mesh(BEADG,mat("#2F6BFF",{emissive:"#6F95FF",emissiveIntensity:1.2}));b.position.set(-3.5+i*1.6,1.4,0);return b});
 pool(prG,st.prs,i=>{const r=new T.Mesh(RINGG,mat("#FFB020",{emissive:"#FFB020",emissiveIntensity:1.2}));r.position.set(2.5+i*.9,2.2,.6);return r});
 const cis=OBJ.ci.labelObj.element.querySelector("small");if(cis)cis.textContent=CIT[k]||(k>=24?"main CI green":"protected gate");
 // pipeline lamp
 const lc=st.ci==="green"?"#4CD08A":st.ci==="run"?"#FFB020":"#555B66";lamp.material.color.set(lc);lamp.material.emissive.set(st.ci==="idle"?"#000":lc);lamp.userData.blink=st.ci==="run";
 // monitors
 const stateTxt=c=>({Active:"claimed · building",["In review"]:"PR open · in review",Merged:"merged · verify on dev",Closed:"closed with evidence",Ready:"ready · in my queue"}[c]||"no item yet");
 const map={1:"A",2:"B",3:"C"};
 [1,2,3].forEach(n=>{const it=st.pc[n],c=st.cards[map[n]],claimed=c&&!["New","Ready"].includes(c);drawScreen(OBJ["pc"+n].screen,"PC "+n+" · "+PCS[n-1].dev,it?[it,stateTxt(c)].concat(claimed?["work/AB-"+SLUG[n]]:[]):["no item yet","open My queue"],"#2F6BFF")});
 drawScreen(OBJ.pown.screen,"Planning owner",k>=3&&k<9?["AB#1201 docs session","spec · plan · tasks · ADR",k>=8?"docs PR merged":"writing"]:k>=9?["AB#1201 closed","baseline on main"]:["no planning item yet"],"#8FB3FF");
}
OBJ.pown.screen=OBJ.pown.root.userData.screen;
function go(k,animate){
 clearTimeout(timer);k=Math.max(0,Math.min(STEPS.length,k));
 const prev=stateAt(cur),next=stateAt(k),step=k?STEPS[k-1]:null;const forward=animate&&k===cur+1&&!reduce();
 cur=k;curSt=next;pend=null;setActive(step);buildEdges(step);keepFocus(pStep,()=>renderStep(k));
 countEl.textContent=`Step ${k} / ${STEPS.length}`;
 stepsEl.querySelectorAll("button").forEach((b,i)=>{b.classList.toggle("done",i+1<k);b.classList.toggle("cur",i+1===k);if(i+1===k)b.setAttribute("aria-current","step");else b.removeAttribute("aria-current")});
 announce(step?`<b>Step ${k} · ${esc(step.t)}</b> — ${esc(step.who)}`:"<b>Step 0</b>: press Play, or click any object to explore.");
 moves=[];
 if(forward){const launch={};Object.keys(TOKS).forEach(t=>{const spec=step.tok&&step.tok[t];const end=tokPos(next,t);if(!spec||!end)return;
   const from=spec.from||null,start=from?null:(tokPos(prev,t)||end),via=(spec.via||[]).slice();
   if(!from&&!via.length&&start.distanceTo(end)<.01)return;
   moves.push({t,from,start,via,label:next.tok[t].l,li:from?(launch[from]=(launch[from]||0)+1)-1:0});tokObj[t].m.visible=true});
  moves.forEach(m=>{if(m.from){const n=launch[m.from];m.off=new T.Vector3((m.li-(n-1)/2)*1.1,0,0)}tokObj[m.t].m.position.copy(movePts(m)[0])});
  moveT0=performance.now();moveDur=1100/(+speedSel.value)*Math.max(1,...moves.map(m=>m.via.length+1));}
 placeParked();
 if(moves.length)pend={st:next,k};else applyAll(next,k,!forward);
 if(!moves.length&&playing)schedule();
}
function schedule(){clearTimeout(timer);if(cur>=STEPS.length){stop();return}timer=setTimeout(()=>go(cur+1,true),4800/(+speedSel.value))}
function setPlay(p){playing=p;playBtn.textContent=p?"❚❚ Pause":"▶ Play";playBtn.setAttribute("aria-pressed",String(p))}
function stop(){setPlay(false);clearTimeout(timer);if(moves.length){moves=[];placeParked()}if(pend){applyAll(pend.st,pend.k,true);pend=null}dirty=true}
playBtn.onclick=()=>{if(playing){stop();return}setPlay(true);if(cur>=STEPS.length)go(0,false);go(cur+1,true)};
$("nextBtn").onclick=()=>{stop();go(cur+1,true)};$("prevBtn").onclick=()=>{stop();go(cur-1,false)};
$("resetBtn").onclick=()=>{stop();if(zoomPc)exitPc(true);go(0,false);if(selId)setLabelOn(selId,false);selId=null;clearRel();syncChips();renderObjEmpty();tab(pStep);goView("overview",900)};
const onKeys=e=>{if(e.target.tagName==="SELECT")return;if(e.key==="ArrowRight"){e.preventDefault();stop();go(cur+1,true)}else if(e.key==="ArrowLeft"){e.preventDefault();stop();go(cur-1,false)}};
$("ctl").addEventListener("keydown",onKeys);stepsEl.addEventListener("keydown",onKeys);
document.addEventListener("visibilitychange",()=>{if(document.hidden&&playing)stop()});

const BOB=[],SPIN=[];scene.traverse(o=>{if(o.userData.bob)BOB.push(o);if(o.userData.spin)SPIN.push(o)});
matchMedia("(prefers-reduced-motion: reduce)").addEventListener("change",()=>{if(!reduce())return;if(moves.length){moves=[];if(pend){applyAll(pend.st,pend.k,true);pend=null}placeParked();if(playing)schedule()}if(camTween){camera.position.copy(camTween.p1);controls.target.copy(camTween.t1);camTween=null}dirty=true});
/* ---------- fit views to the frame, declutter labels ---------- */
const _fv=new T.Vector3(),fitCam=new T.PerspectiveCamera();
const VZ={overview:null,business:["business"],planning:["planning"],azure:["azure"],pcs:["pcs"],lead:["lead"]};
function zonePts(ids){const pts=[];ZONES.filter(z=>!ids||ids.includes(z.id)).forEach(z=>[-1,1].forEach(a=>[-1,1].forEach(b=>[0,3.5].forEach(y=>pts.push(new T.Vector3(z.x+a*z.w/2,y,z.z+b*z.d/2))))));return pts}
function fitView(name){const v=VIEWS[name],t=new T.Vector3(...v.t),dir=new T.Vector3(...v.p).sub(t);let d=dir.length();dir.normalize();
 fitCam.copy(camera);const pts=zonePts(VZ[name]);
 for(let i=0;i<40;i++){fitCam.position.copy(t).addScaledVector(dir,d);fitCam.lookAt(t);fitCam.updateMatrixWorld();
  if(pts.every(p=>{_fv.copy(p).project(fitCam);return Math.abs(_fv.x)<=.94&&_fv.y<=.86&&_fv.y>=-.94&&_fv.z<1}))break;d*=1.06}
 return {p:t.clone().addScaledVector(dir,d).toArray(),t:v.t}}
function goView(name,ms){const f=fitView(name);fitName=name;flyTo(f.p,f.t,ms)}
controls.addEventListener("start",()=>{fitName=null});
const lblRoot=$("labels");let dcN=0;
function declutter(){
 const items=[];lblRoot.querySelectorAll(".lbl:not(.tok),.chip").forEach(el=>{el.classList.remove("occ");if(el.style.display==="none")return;const r=el.getBoundingClientRect();if(!r.width)return;
  const c=el.classList,pr=c.contains("on")?0:c.contains("zone")?1:c.contains("chip")?3:2;items.push({el,r,pr})});
 items.sort((a,b)=>a.pr-b.pr);const kept=[];
 items.forEach(it=>{const r=it.r;if(it.pr>0&&kept.some(k=>r.left<k.right-2&&r.right>k.left+2&&r.top<k.bottom-1&&r.bottom>k.top+1))it.el.classList.add("occ");else kept.push(r)});
}

/* ---------- loop ---------- */
function resize(){const w=stage.clientWidth,h=stage.clientHeight;if(!w||!h)return;renderer.setSize(w,h,false);labelR.setSize(w,h);camera.aspect=w/h;camera.updateProjectionMatrix();if(composer)composer.setSize(w,h);dirty=true;
 if(fitName&&!zoomPc&&!camTween)goView(fitName,0)}
new ResizeObserver(resize).observe(stage);resize();
let lastT=0,edgeT=0,dcLeft=0;
function frame(now){
 requestAnimationFrame(frame);
 if(document.hidden)return;
 const t=now||0,dt=Math.min(50,t-(lastT||t)),rm=reduce(),amb=playing&&!rm;lastT=t;
 let act=dirty;dirty=false;
 if(camTween){const f=Math.min(1,(t-camTween.s)/camTween.ms),e=f<.5?4*f*f*f:1-Math.pow(-2*f+2,3)/2;camera.position.lerpVectors(camTween.p0,camTween.p1,e);controls.target.lerpVectors(camTween.t0,camTween.t1,e);if(f>=1)camTween=null;act=true}
 if(controls.update())act=true;
 if(amb){BOB.forEach(o=>o.position.y=1.5+Math.sin(t*.002+o.id)*.12);SPIN.forEach(o=>o.rotation.z+=.01);chipSets.forEach(c=>{if(c.grp.visible&&!c.stack)c.grp.rotation.y+=.003});edgeT+=dt;act=true}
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
go(0,false);tab(pStep);requestAnimationFrame(frame);
window.__f3={STEPS,OBJ,go,enterPc,exitPc,onPick,stateAt,anchor,camera,controls};
})();

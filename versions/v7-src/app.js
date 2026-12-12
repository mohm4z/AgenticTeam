(function(){
"use strict";
const T=window.THREE,X=window.THREEX;
const $=id=>document.getElementById(id);
const reduce=()=>matchMedia("(prefers-reduced-motion: reduce)").matches;
const KCOL={human:"#8FB3FF",writer:"#4C86FF",judge:"#B48CFF",advisory:"#FFB020",enforce:"#FF7A6B",system:"#5FD3C6",env:"#4CD08A"};
const KNAME=KIND;
const ROOM={};ROOMS.forEach(r=>ROOM[r.id]=r);
const INK="#1E4DB7";   /* the writer blue used on light boards: 6.6:1 on #EEF1F6 */

/* ---------- the object registry: built from the data, so the text UI works without WebGL ---------- */
const OBJ={};
function def(id,k,t,kind,x){if(OBJ[id])throw new Error("duplicate object id: "+id);return OBJ[id]=Object.assign({id,k,t,kind,root:null,pickables:[],labelObj:null,room:null,drag:false,sub:"",screen:null},x||{})}
ROOMS.forEach(r=>def(r.id,r.k,r.t,"room",{sub:r.sub}));
Object.entries(PEOPLE).forEach(([id,P])=>def(id,P.k,P.t,"person",{room:P.room,sub:P.sub||"",drag:true}));
Object.entries(INST).forEach(([id,I])=>def(id,AGENTS[I.a].k,I.t||I.a,"agent",{room:I.room,inst:I}));
def("boards","system","Azure Boards","system",{room:"devops",sub:"the sprint board · the lock"});
def("repos","system","Azure Repos · branches","system",{room:"devops",sub:"main · sprint/NN · release/X.Y · tags"});
def("ci","system","Pipelines","system",{room:"devops",sub:"validate every PR · one artifact per rc tag"});
def("fac","enforce","Factory repo","thing",{room:"o-pm",sub:"rules · skills · hooks, by PR"});
const titleOf=id=>OBJ[id]?OBJ[id].t:id;
/* the people an agent instance serves right now (an array): the Test verifier follows the step's recorded proofs, and serves no one without one */
function ownerOf(iid,step){const I=INST[iid];return I.dyn?proofsOf(iid,step).map(p=>p.who):[I.owner]}
const proofsOf=(iid,step)=>(step&&step.proof&&step.proof[iid])||[];
/* who proved which item on which deployment, or idle when nothing is proved on Test in this step */
const proofLine=(iid,step,pre)=>{const P=proofsOf(iid,step);return P.length?pre+P.map(p=>`${titleOf(p.who)} (${p.item} · ${p.dep})`).join(", "):"idle · no proof this step"};

/* ---------- the state at step k: every step folded in order, so a jump shows the same history ---------- */
function gitFold(G,g,k){const B=G.br;
 if(g.op==="branch"){if(B[g.id])G.hist.push(B[g.id]);B[g.id]={id:g.id,name:g.name,from:g.from,base:g.from,open:true,pr:null,lane:g.lane||null,carried:false,since:k,fromTag:g.tag||null,rebasedAt:0,prAt:0,tip:g.sha||null,tipK:k};if(g.lane)G.lanes[g.lane]=g.id;if(/^s\d/.test(g.id))G.sprint=g.id;if(/^r/.test(g.id))G.release=g.id;if(!G.order.includes(g.id))G.order.push(g.id)}
 else if(g.op==="pr"){if(B[g.id]){B[g.id].pr=g.pr;B[g.id].prAt=k}}
 else if(g.op==="merge"){const b=B[g.id];if(b){b.open=false;b.pr=null;b.merged={into:g.into,sha:g.sha,pr:g.pr,k};if(b.lane&&G.lanes[b.lane]===g.id)G.lanes[b.lane]=null;if(g.del){b.deleted=k;if(G.sprint===g.id)G.sprint=null}}if(g.into==="main"){G.mainTip=g.sha;G.mainTipK=k}else if(B[g.into]){B[g.into].tip=g.sha;B[g.into].tipK=k}}
 else if(g.op==="tag"){G.tags.push({name:g.name,sha:g.sha,on:g.id,k,refused:/-rc\./.test(g.name)&&!!B[g.id]&&B[g.id].tip!==g.sha})}
 else if(g.op==="carry"){if(B[g.id])B[g.id].carried=true}
 else if(g.op==="rebase"){const f=B[g.from];if(B[g.id]){B[g.id].from=g.from;B[g.id].carried=false;B[g.id].rebasedAt=k;B[g.id].rbBase=g.base||null;B[g.id].rbAt0=f&&g.base&&f.tip===g.base?f.tipK:null}} // the connector leaves the base at the slot its recorded SHA became the tip
 else if(g.op==="sync"){const b=B[g.id];if(b){(b.syncs=b.syncs||[]).push({from:g.from,sha:g.sha,fp:g.fp,pr:g.pr,base:g.base,into:g.into,name:g.name,head:g.head,k,fk:G.mainTip===g.sha?G.mainTipK:k});b.tip=g.into;b.tipK=k}}
}
/* the incident (an alt step) is a branch: Play, Next and the arrows skip it until it is opened (the Incident button, What if…, or its step button); a step's noinc holds its text without the incident */
let incident=false;
const isAlt=k=>k>0&&k<=STEPS.length&&!!STEPS[k-1].alt,skipped=k=>!incident&&isAlt(k);
const SV=i=>{const s=STEPS[i];return !incident&&s.noinc?Object.assign({},s,s.noinc):s};
const nextK=(k,d)=>{k+=d;return skipped(k)?k+d:k};
function stateAt(k){
 const st={tok:{},cards:{},pc:{},commits:0,ci:"idle",cit:"",turn:null,day:0,spr:7,mon:{},env:{},rc:{ver:null,digest:null,prev:null,st:{}},git:{br:{},hist:[],lanes:{},tags:[],sprint:null,release:null,order:[]}};
 for(let i=0;i<k;i++){if(skipped(i+1))continue;const s=SV(i);
  for(const t in (s.tok||{})){const v=s.tok[t];st.tok[t]=v&&v.at?{at:v.at,l:v.l||(st.tok[t]&&st.tok[t].l)||TOKS[t].l}:null}
  Object.assign(st.cards,s.cards||{});
  Object.entries(s.pc||{}).forEach(([n,v])=>{st.pc[n]=v&&v.t?v:null});
  if(s.commits!=null)st.commits=s.commits;if(s.ci)st.ci=s.ci;if(s.cit)st.cit=s.cit;st.turn=s.turn||null;
  if(s.day!=null)st.day=s.day;if(s.spr)st.spr=s.spr;
  Object.entries(s.mon||{}).forEach(([id,l])=>st.mon[id]=l);Object.entries(s.env||{}).forEach(([id,l])=>st.env[id]=l);
  if(s.rc){if(s.rc.ver)st.rc={ver:s.rc.ver,digest:s.rc.digest||null,prev:s.rc.prev||null,st:Object.assign({},s.rc.st||{})};else Object.assign(st.rc.st,s.rc.st||{})}
  (s.git||[]).forEach((g,j,a)=>gitFold(st.git,g,i+(j+1)/a.length)); // event j of a step's n lands at slot i+(j+1)/n: in data order, the last one on Now
 }
 return st;
}
const laneBranch=(st,n)=>{const id=st.git.lanes[n];return id?st.git.br[id]:null};
function devScreen(st,n){const it=st.pc[n];if(!it||!it.t)return null;const c=it.card?st.cards[it.card]:null;const txt={Active:"claimed · building",["In review"]:"PR open · in review",Merged:"merged · prove on Test",Closed:"closed with evidence",Ready:"ready · in my queue",New:"filed"}[c]||"claimed · building";const b=laneBranch(st,n);return [it.t,it.s||txt].concat(b?[b.name+(b.carried?" · carried":"")]:[])}
/* a developer's screen is the claim held, or this step's own line: never an older step's text */
function screenLines(st,k,id){const s=k?SV(k-1):null;if(s&&s.mon&&s.mon[id])return s.mon[id];const m=/^d([1-5])$/.exec(id);return (m?devScreen(st,+m[1]):st.mon[id])||null}
/* the cards the Boards show at this state: from Sprint 08 the closed Sprint 07 items leave the release view; the sidebar and the 3D wall both read this */
const boardCards=st=>CARDS.filter(cd=>st.cards[cd.id]&&(st.spr!==8||cd.spr!==7));
function gitLine(s){if(!s.git||!s.git.length)return "";const names=id=>{for(let i=STEPS.indexOf(s);i>=0;i--){const g=(STEPS[i].git||[]).find(x=>x.op==="branch"&&x.id===id);if(g)return g.name}return id==="main"?"main":id};
 return s.git.map(g=>g.op==="branch"?`branch ${g.name} from ${names(g.from)}${g.tag?" at "+g.tag:""}`:g.op==="pr"?`PR ${g.pr} from ${names(g.id)}`:g.op==="merge"?`PR ${g.pr} merged into ${names(g.into)} @ ${g.sha}${/^f|^doc|^fp|^hot/.test(g.id)?" · branch deleted":""}${g.del?` · ${names(g.id)} deleted by the ${g.del}`:""}`:g.op==="tag"?`tag ${g.name} on ${g.sha}`:g.op==="carry"?`${names(g.id)} carried to the next sprint`:g.op==="sync"?`fix-only PR ${g.pr}${g.head?" from "+g.name+" @ "+g.head:""}: PR ${g.fp} (${names(g.from)} @ ${g.sha}) cherry-picked onto ${names(g.id)} @ ${g.base} → ${g.into}`:`${names(g.id)} rebased onto ${names(g.from)}${g.base?" @ "+g.base:""}`).join(" · ")}

/* ---------- shared UI state ---------- */
let cur=0,curSt=stateAt(0),pend=null,playing=false,timer=0,selId=null,zoomRoom=null,showAll=false,showAgents=false,moveDesks=false,lowGPU=false,GL=false;
let dirty=true;
/* the 3D hooks: no-ops until the 3D module replaces them, so the text UI runs on its own */
const X3={setActive(){},buildEdges(){},applyWorld(){},planMoves(){return false},placeParked(){},focusOn(){},enterRoom(){},exitRoom(){},syncVis(){},setLabelOn(){},showRelations(){},clearRel(){},goView(){},stopMoves(){},resetLayout(){}};

/* ---------- UI: boards pane ---------- */
const boardsPane=$("boardsPane");
function pointsAt(k2,spr){const s2=stateAt(k2);const cs=CARDS.filter(c=>c.spr===spr&&c.pts&&s2.cards[c.id]);return {total:cs.reduce((a,c)=>a+c.pts,0),left:cs.filter(c=>s2.cards[c.id]!=="Closed").reduce((a,c)=>a+c.pts,0)}}
const stClass=v=>/blocked/i.test(v)?"blk":/^pending|^—|^not applicable/.test(v)?"pend":/running|next|watching|^authorized/i.test(v)?"cur":"ok";
function renderBoards(st,k){
 const spr=st.spr,day=st.day,rel=spr===8;
 const phase=k<9?"Backlog refinement (before the sprint)":rel?`Sprint 08 · day ${day} of 15 · release v1.8 view`:`Sprint 07 · day ${day} of 15`;
 const pts=pointsAt(k,7);
 let burn=[],scopeNote="";if(k>=9&&!rel){const base=pointsAt(9,7).total;for(let d=1;d<=15;d++){if(d>day){burn.push(null);continue}const kk=[];STEPS.forEach((s,i)=>{if(i+1<=k&&s.spr===7&&(s.day||0)<=d)kk.push(i+1)});burn.push(kk.length?pointsAt(Math.max(...kk),7):{total:base,left:base})}
  const chg=burn.find(b=>b&&b.total!==base);if(chg){const d=burn.indexOf(chg)+1;const late=CARDS.find(c=>c.late&&st.cards[c.id]);scopeNote=`scope +${chg.total-base} pt on day ${d}${late?" ("+esc(late.t.split(" ").slice(0,1))+" Bug)":""}`}}
 const W=250,H=60,top=Math.max(pts.total,12),px=d=>8+(d-1)*(W-16)/14,py=v=>6+(1-v/top)*(H-14);
 const base0=k>=9?pointsAt(9,7).total:0;
 const ideal=`M${px(1)},${py(base0)} L${px(15)},${py(0)}`;
 const act=burn.map((v,i)=>v?[px(i+1),py(v.left)]:null).filter(Boolean);
 const scope=burn.map((v,i)=>v?[px(i+1),py(v.total)]:null).filter(Boolean);
 const path=a=>a.length?"M"+a.map(p=>p.join(",")).join(" L"):"";
 const stepPath=a=>a.length?a.map((p,i)=>i?`H${p[0]} V${p[1]}`:`M${p[0]},${p[1]}`).join(" "):"";
 const lanes=COLS.map(c=>{const ids=boardCards(st).filter(cd=>st.cards[cd.id]===c);
  return `<div class="lane"><h3><span>${esc(c)}</span><span>${ids.length}</span></h3><div class="drop">${ids.map(cd=>`<button class="card" data-card="${cd.id}" style="--k:${KCOL[cd.k]}"><span class="id">AB#${cd.t.split(" ")[0]}</span><span class="tt">${esc(cd.t.split(" ").slice(1).join(" "))}</span><span class="av" style="--k:${KCOL[cd.own[1]]}" title="Assigned to ${esc(cd.own[0])}">${esc(cd.own[0])}</span><span class="meta">${k>=9&&cd.rank?"rank "+cd.rank+" · ":""}${cd.pts?cd.pts+" pts · ":""}${esc(cd.kind)}${cd.spr?" · S0"+cd.spr:""}</span></button>`).join("")}</div></div>`}).join("");
 const tr=st.turn;
 const turn=tr?`<b>Merge turn</b> · ${esc(tr[0])} · ${esc(tr[1])}<br>${esc(tr[2])}<br>${esc(tr[3])}<br><small style="color:var(--muted)">Sample ids and SHAs, for illustration.</small>`:"";
 let train="";
 if(st.rc.ver){const relName=st.rc.ver.replace(/-rc\.\d+$/,""),hot=/^v\d+\.\d+\.\d+$/.test(relName);train=`<div class="train" role="group" aria-label="Release train: candidate ${esc(st.rc.ver)}"><b>Release ${esc(relName)}${hot?" (hotfix)":""} · candidate <code>${esc(st.rc.ver)}</code>${st.rc.digest?` · ${esc(st.rc.digest)}`:""}${st.rc.prev?`<br><span style="color:var(--muted);font-weight:400">${esc(st.rc.prev)}</span>`:""}</b><div class="stg">${STAGES.map(s=>{const v=st.rc.st[s.id]||"pending";return `<button data-room="${s.room}" data-stage="${s.id}" class="${stClass(v)}"><span>${esc(s.t)}</span><small>${esc(v)}</small></button>`}).join("")}</div></div>`}
 else if(k>=16){train=`<div class="train" role="group" aria-label="Release train: no candidate yet"><b>Release v1.8 · no candidate yet</b><div class="stg">${STAGES.map(s=>`<button data-room="${s.room}" data-stage="${s.id}" class="${s.id==="test"?"cur":"pend"}"><span>${esc(s.t)}</span><small>${s.id==="test"?"sprint build":"pending"}</small></button>`).join("")}</div></div>`}
 boardsPane.innerHTML=`<h2 tabindex="-1">Azure Boards</h2><p class="sub">Team Factory · Feature AB#1200 "cancel an order before it ships"</p>
 <div class="sprint"><div class="row"><span class="ph">${esc(phase)}</span><span style="color:var(--muted);font-size:12px">${!rel&&day?pts.left+" / "+pts.total+" pts left":""}</span></div>
 <div class="days" aria-hidden="true">${Array.from({length:15},(_,i)=>`<i class="${i+1<day?"d":i+1===day?"t":""}"></i>`).join("")}</div>
 ${!rel?`<svg viewBox="0 0 ${W} ${H}" width="100%" height="${H}" role="img" aria-label="Burndown of Feature AB#1200 in Sprint 07: ${day?pts.left+" of "+pts.total+" points left on day "+day+(scopeNote?"; "+scopeNote:""):"the sprint has not started"}"><path d="${ideal}" stroke="#8A93A6" stroke-dasharray="4 4" fill="none"/>${scope.length?`<path d="${stepPath(scope)}" stroke="#B48CFF" stroke-width="1.2" fill="none"/>`:""}${act.length?`<path d="${path(act)}" stroke="#FFB020" stroke-width="2.5" fill="none"/>`:""}${act.length?`<circle cx="${act[act.length-1][0]}" cy="${act[act.length-1][1]}" r="3.2" fill="#FFB020"/>`:""}</svg>
 <div style="font-size:11px;color:var(--muted)">Burndown of Feature AB#1200 in Sprint 07 (illustrative, 15 days): dashed ideal, amber remaining, violet the scope${scopeNote?" · <b>"+scopeNote+"</b>":""}.</div>`:`<div style="font-size:11px;color:var(--muted)">Sprint 08 as the release view: SIT, QA and the release of Sprint 07's work run during it; its own tasks (the carried Returns branches among them) are not shown.</div>`}</div>
 ${train}${lanes}
 ${turn?`<div class="turn">${turn}</div>`:""}
 <div class="legend"><span><i style="--k:#8FB3FF"></i>Human</span><span><i style="--k:#4C86FF"></i>Writer</span><span><i style="--k:#B48CFF"></i>Judge</span><span><i style="--k:#FFB020"></i>Advisory</span><span><i style="--k:#FF7A6B"></i>Enforcement</span><span><i style="--k:#5FD3C6"></i>Azure DevOps</span><span><i style="--k:#4CD08A"></i>Environment</span></div>`;
}
const CARD_OWNER=Object.fromEntries(CARDS.map(c=>[c.id,c.own[0].toLowerCase()]));
boardsPane.addEventListener("click",e=>{const r=e.target.closest("[data-room]");if(r){onPick(r.dataset.room,{focus:true});return}const b=e.target.closest(".card");if(!b)return;onPick(CARD_OWNER[b.dataset.card],{focus:true})});

/* ---------- UI: inspector ---------- */
const pStep=$("pStep"),pObj=$("pObj"),pWhat=$("pWhat"),pAg=$("pAg");
const TABS=[["tStep",pStep],["tObj",pObj],["tAg",pAg],["tWhat",pWhat]];
function tab(which){TABS.forEach(([t,p])=>{const on=p===which;$(t).setAttribute("aria-selected",String(on));$(t).tabIndex=on?0:-1;p.hidden=!on})}
document.querySelector('[role="tablist"]').addEventListener("keydown",e=>{const i=TABS.findIndex(([t])=>$(t)===document.activeElement);if(i<0)return;const j={ArrowRight:(i+1)%TABS.length,ArrowLeft:(i+TABS.length-1)%TABS.length,Home:0,End:TABS.length-1}[e.key];if(j==null)return;e.preventDefault();tab(TABS[j][1]);$(TABS[j][0]).focus()});
/* a key names the button and its list (data-in), or the room a Go inside button opens: the same id in two lists keeps its own */
function focusKey(a){for(const at of ["data-stage","data-card","data-go","data-step","data-w","data-act","data-room"])if(a.hasAttribute(at))return `[${at}="${a.getAttribute(at)}"]`+(a.dataset.in?`[data-in="${a.dataset.in}"]`:at==="data-act"&&a.dataset.room?`[data-room="${a.dataset.room}"]`:"");return a.id?"#"+a.id:null}
function keepFocus(root,fn){const a=document.activeElement;const inside=!!a&&a!==document.body&&root.contains(a);const sel=inside?focusKey(a):null;
 fn();if(!inside)return;const b=(sel&&root.querySelector(sel))||root.querySelector("[data-act],h2[tabindex],h3[tabindex]");if(b)b.focus({preventScroll:true})}
$("tStep").onclick=()=>tab(pStep);$("tObj").onclick=()=>tab(pObj);$("tAg").onclick=()=>{renderAgents();tab(pAg)};$("tWhat").onclick=()=>tab(pWhat);
const md=s=>esc(s).replace(/`([^`]+)`/g,"<code>$1</code>");
const chips=(a,c)=>a&&a.length?`<div class="chips">${a.map(x=>`<code${c?' class="hk"':""}>${esc(x)}</code>`).join("")}</div>`:'<span style="color:var(--muted)">none</span>';
const goBtns=(ids,r)=>ids.filter(i=>OBJ[i]).map(i=>`<button data-go="${i}" data-in="${r}">${esc(titleOf(i))}</button>`).join("");
/* the skills all five developers share: the floor whiteboard and the floor inspector read this one list */
const devShared=()=>Object.keys(PEOPLE).filter(p=>/^d\d+$/.test(p)).map(p=>PEOPLE[p].skills).reduce((a,b)=>a.filter(s=>b.includes(s)));
const FAQH=`<div class="qa">${FAQ.map(([q,a])=>`<div><b>${esc(q)}</b>${esc(a)}</div>`).join("")}</div>`;
const PICK=(id,cur)=>`<b style="display:block;margin-top:10px">Inspect any object</b><select class="sel objPick" id="${id}" aria-label="Choose an object to inspect" style="width:100%;margin-top:4px"><option value="">Choose…</option>${objectOptions(cur)}</select>`;
function renderStep(k){
 if(!k){pStep.innerHTML=`<h3 tabindex="-1">Ready to start</h3><p class="what">Press <b>Play</b> to follow one change through ${STEPS.length-1} steps, from the business request to production and the retro. Step 33, a production incident, is a branch: it plays only when you open it (<b>Incident</b>, What if…, or its step button). Click any office to go inside it; click a person or an agent to read their role, skills, tools and what they may never do.</p>${FAQH}${PICK("objPickS",null)}`;return}
 const s=SV(k-1),g=gitLine(STEPS[k-1]);
 pStep.innerHTML=`<h3 tabindex="-1">Step ${k} · ${esc(s.t)}</h3><p class="what">${md(s.what)}</p>
 <dl><dt>Who</dt><dd>${esc(s.who)}</dd><dt>Gate</dt><dd class="gate">${esc(s.gate)}</dd><dt>Output</dt><dd>${esc(s.out)}</dd><dt>Model</dt><dd>${esc(s.model)}</dd>${g?`<dt>Repos</dt><dd>${esc(g)}</dd>`:""}${s.rc&&s.rc.ver?`<dt>Candidate</dt><dd>${esc(s.rc.ver)}${s.rc.digest?" · "+esc(s.rc.digest):""}</dd>`:""}</dl>
 <b>How it works</b><ol>${s.how.map(h=>`<li>${md(h)}</li>`).join("")}</ol>
 <dl><dt>Skills</dt><dd>${chips(s.skills)}</dd><dt>Hooks</dt><dd>${chips(s.hooks,1)}</dd>${s.pilot?`<dt>Pilot</dt><dd>${esc(s.pilot)}</dd>`:""}</dl>
 <div class="rel">${goBtns(s.act,"step")}</div>${PICK("objPickS",null)}`;
}
function renderObj(id){
 const o=OBJ[id];if(!o){renderObjEmpty();return}
 const k=o.k;let body="";const step=cur?STEPS[cur-1]:null;
 const acts=GL?`<div class="acts"><button class="btn" data-act="focus">Focus camera</button>${o.kind==="room"&&zoomRoom!==id?`<button class="btn" data-act="enter" data-room="${id}">Go inside</button>`:""}${o.kind!=="room"&&o.room&&zoomRoom!==o.room?`<button class="btn" data-act="enter" data-room="${o.room}">Go inside ${esc(titleOf(o.room))}</button>`:""}${zoomRoom?`<button class="btn" data-act="back">Back to the world</button>`:""}</div>`:"";
 if(o.kind==="room"){const r=ROOM[id],E=ENVS.find(e=>e.id===id);const people=Object.keys(PEOPLE).filter(p=>PEOPLE[p].room===id),ag=Object.keys(INST).filter(i=>INST[i].room===id);
  body=`<p class="what">${esc(r.what)}</p>${acts}<dl><dt>Gate out</dt><dd class="gate">${esc(r.gate)}</dd>${E?`<dt>Deployed from</dt><dd>${esc(E.src)}</dd><dt>Who tests</dt><dd>${esc(E.who)}</dd><dt>What runs</dt><dd>${esc(E.test)}</dd><dt>Leaves as</dt><dd>${esc(E.out)}</dd>`:""}${curSt.env[id]?`<dt>Now</dt><dd>${curSt.env[id].map(esc).join(" · ")}</dd>`:""}</dl>
  ${people.length?`<b>Who works here</b><div class="rel">${goBtns(people,"people")}</div>`:""}${ag.length?`<b>Agents here</b><div class="rel">${goBtns(ag,"here")}</div>`:""}
  ${id==="devops"?`<b>The branches</b><dl>${BRANCHES.map(b=>`<dt>${esc(b.t)}</dt><dd>${esc(b.rule)} <small style="color:var(--muted)">who: ${esc(b.who)} · from: ${esc(b.from)} · into: ${esc(b.into)}</small></dd>`).join("")}</dl><p class="what" style="font-size:13px">${esc(BRANCHES_REMOVED)}</p>`:""}
  ${id==="floor"?`<b>The developer's loop</b><ol>${PEOPLE.d1.does.map(h=>`<li>${md(h)}</li>`).join("")}</ol><b>The coder's four bundles (chosen per task)</b><dl>${Object.keys(HATS).map(h=>`<dt>${esc(h)}</dt><dd>${esc(HATS[h].join(" · "))}</dd>`).join("")}</dl><dl><dt>Shared skills</dt><dd>${chips(devShared())}</dd><dt>Hooks in every session</dt><dd>${chips(HOOKS.map(h=>h[0]),1)}</dd></dl>`:""}`;
 }else if(o.kind==="person"){const P=PEOPLE[id];
  body=`<p class="what">${esc(P.role)}</p>${acts}${P.does.length?`<b>What they do</b><ol>${P.does.map(h=>`<li>${md(h)}</li>`).join("")}</ol>`:""}
  <dl><dt>Skills they run</dt><dd>${chips(P.skills)}</dd><dt>Their agents</dt><dd>${P.agents.length?`<div class="rel">${goBtns(P.agents,"agents")}</div>`:'<span style="color:var(--muted)">none</span>'}</dd><dt>Tools</dt><dd>${esc(P.tools||"-")}</dd><dt>Hooks</dt><dd>${chips((P.hooks||[]).map(h=>h),1)}</dd>${P.hat?`<dt>Usual bundle</dt><dd>${esc(P.hat)} · ${esc(HATS[P.hat].join(" · "))} <small style="color:var(--muted)">(the bundle is chosen per task)</small></dd>`:""}<dt>Never</dt><dd>${esc(P.never||"-")}</dd>${curSt.mon[id]||/^d[1-5]$/.test(id)?`<dt>Screen now</dt><dd>${esc((screenLines(curSt,cur,id)||["—"]).join(" · "))}</dd>`:""}</dl>`;
 }else if(o.kind==="agent"){const I=INST[id],A=AGENTS[I.a];const inst=Object.keys(INST).filter(x=>INST[x].a===I.a&&x!==id);const sk=I.hat?HATS[I.hat]:A.skills;const own=ownerOf(id,step);
  body=`<p class="what">${esc(A.does)}</p>${acts}<dl><dt>May</dt><dd><b>${esc(AUTH[A.auth]||A.auth)}</b></dd><dt>Serves</dt><dd><div class="rel">${goBtns([...own,I.room],"serves")}</div>${I.dyn?`<small style="color:var(--muted)">follows the developer proving on Test · ${esc(proofLine(id,step,"now: "))}</small>`:""}</dd><dt>Model</dt><dd>${esc(A.model)}</dd><dt>Inputs</dt><dd>${esc(A.in)}</dd><dt>Outputs</dt><dd>${esc(A.out)}</dd>
  <dt>Skills</dt><dd>${chips(sk)}</dd>${I.hat?`<dt>Bundle</dt><dd>${esc(I.hat)} — the coder's other bundles: ${esc(Object.keys(HATS).filter(h=>h!==I.hat).join(", "))}</dd>`:""}<dt>Tools</dt><dd>${esc(A.tools)}</dd><dt>Never</dt><dd>${esc(A.never)}</dd></dl>
  ${inst.length?`<b>The same agent elsewhere</b><div class="rel">${goBtns(inst,"same")}</div>`:""}`;
 }else if(id==="repos"){const G=curSt.git;const open=Object.values(G.br).filter(b=>b.open);
  body=`<p class="what">The branch board: every branch the team uses, who makes it, where it comes from and where it goes. The lanes light up as the steps play; a jump replays every branch, PR, merge and tag event, so the picture at step ${cur} is the same whichever way you reached it.</p>${acts}
  <dl><dt>Open now</dt><dd>${open.length?open.map(b=>esc(b.name)+(b.pr?" (PR "+b.pr+")":"")+(b.carried?" · carried":"")).join("<br>"):"main only"}</dd><dt>Tags</dt><dd>${G.tags.length?G.tags.map(t=>esc(t.name)+" @ "+esc(t.sha)+(t.refused?" (refused: not the release tip)":"")).join(" · "):"none yet"}</dd><dt>Fix-only PRs into the sprint</dt><dd>${(()=>{const sy=Object.values(G.br).concat(G.hist).flatMap(b=>(b.syncs||[]).map(s=>"PR "+s.pr+(s.head?" from "+esc(s.name)+" @ "+esc(s.head):"")+": PR "+s.fp+" (main @ "+esc(s.sha)+") onto "+esc(b.name)+" @ "+esc(s.base)+" → "+esc(s.into)));return sy.length?sy.join("<br>"):"none yet"})()}</dd></dl>
  <dl>${BRANCHES.map(b=>`<dt>${esc(b.t)}</dt><dd>${esc(b.rule)}<br><small style="color:var(--muted)">who: ${esc(b.who)} · from: ${esc(b.from)} · into: ${esc(b.into)}</small></dd>`).join("")}</dl><p class="what" style="font-size:13px">${esc(BRANCHES_REMOVED)}</p>`;
 }else if(id==="boards"){
  body=`<p class="what">Azure Boards is the lock: a task exists only here, is claimed here by a revision-checked PATCH, and moves here as the gates pass. The left pane is this board; the release item collects the attestations of a candidate.</p>${acts}<dl><dt>Columns</dt><dd>${esc(COLS.join(" → "))}</dd><dt>Kinds</dt><dd>Feature · User Story · Task · Bug (with severity) · the design item · the release item</dd><dt>Claim</dt><dd>factory claim &lt;id&gt;: sets Assigned To and Active only if the revision did not change; the second claimer fails; the launcher binds the session to the claim.</dd></dl>`;
 }else if(id==="ci"){
  body=`<p class="what">Pipelines validate every pull request (build, tests, analyzers, dependency and secrets scan), build one artifact with its SBOM per rc tag (a final tag is an alias on the shipped SHA and never builds; only the lead creates tags), and deploy that artifact to each environment behind its approval: the sprint build to Test on every merge, a release candidate to SIT/QA, UAT, pre-production and production. The migration bundle is applied under the pipeline identity at every DB-bearing deployment.</p>${acts}<dl><dt>Now</dt><dd>${esc(curSt.cit||"idle")}</dd><dt>PR validation</dt><dd>required by branch policy on sprint/NN, release/X.Y and main; expires when the target moves</dd><dt>Stages</dt><dd>${esc(STAGES.map(s=>s.t).join(" → "))}</dd><dt>Approvals</dt><dd>SIT: the engineering record · QA clearance: the QA engineer · UAT: the business owner's acceptance on the users' evidence · pre-production: the recorded regression, performance and rehearsal run · GRC: the officer's attestation · production: the change record naming all five for one digest, then the lead's identity runs the stage</dd></dl>`;
 }else if(id==="fac"){
  body=`<p class="what">The factory repository: the rules (CLAUDE.md, AGENTS.md), the skills (one SKILL.md each), the hooks, the agent definitions and the CLI, released with a pinned version. Each project repo pins the release it uses. A change is a PR, argued like any design.</p>${acts}<b>Skills by pack</b><dl>${SKILLS.map(p=>`<dt>${esc(p.p)} <small style="color:var(--muted)">· ${esc(p.who)}</small></dt><dd>${p.s.map(s=>esc(s)).join("<br>")}</dd>`).join("")}</dl><b>Tools</b><dl>${TOOLS.map(t=>`<dt>${esc(t[0])}</dt><dd>${esc(t[1])}</dd>`).join("")}</dl><b>Hooks</b><dl>${HOOKS.map(h=>`<dt>${esc(h[0])}</dt><dd>${esc(h[1])}</dd>`).join("")}</dl>`;
 }
 const steps=STEPS.map((s,i)=>s.act.includes(id)?i+1:0).filter(Boolean);
 const relIds=[...(REL[id]||[])];
 pObj.innerHTML=`<h3 tabindex="-1"><span>${esc(o.t)}${o.sub?` <small style="color:var(--muted);font-weight:400">· ${esc(o.sub)}</small>`:""}</span><span class="pill" style="--k:${KCOL[k]}">${KNAME[k]}</span></h3>${body}
 ${relIds.length?`<b>Related to</b><div class="rel">${goBtns(relIds,"rel")}</div>`:""}
 ${steps.length?`<b style="display:block;margin-top:8px">Appears in steps</b><div class="rel">${steps.map(s=>`<button data-step="${s}">${s}. ${esc(STEPS[s-1].t)}</button>`).join("")}</div>`:""}
 <b style="display:block;margin-top:10px">All objects</b><select class="sel objPick" id="objPickO" aria-label="Choose an object to inspect" style="width:100%;margin-top:4px">${objectOptions(id)}</select>`;
}
function renderObjEmpty(){pObj.innerHTML=`<h3 tabindex="-1">Inspect an object</h3><p class="what">Click any office, person, agent or panel in the 3D world, or choose one here. An office opens to show the people, their agents and the skills written on its whiteboard.</p><select class="sel objPick" id="objPickO" aria-label="Choose an object to inspect" style="width:100%;margin-top:4px"><option value="">Choose…</option>${objectOptions(null)}</select>`}
function objectOptions(curId){
 return ROOMS.map(r=>{const ids=[r.id].concat(Object.keys(OBJ).filter(i=>OBJ[i].room===r.id));return `<optgroup label="${esc(r.t)}">${ids.map(i=>`<option value="${i}"${i===curId?" selected":""}>${esc(titleOf(i))}</option>`).join("")}</optgroup>`}).join("");
}
function renderWhat(i){
 pWhat.innerHTML=`<h3 tabindex="-1">What if…</h3><p class="what">The exceptions a team meets in its first sprints, and where each enters the cycle.</p><div class="wi">${WHATIF.map((w,j)=>`<button data-w="${j}" aria-expanded="${j===i}"><b>${esc(w.t)}</b><span>${esc(w.s)} · step ${w.step}</span></button>${j===i?`<div style="padding:4px 6px 8px"><ol>${w.how.map(h=>`<li>${md(h)}</li>`).join("")}</ol><button class="jump" data-step="${w.step}">Show step ${w.step}</button></div>`:""}`).join("")}</div>`;
}
/* relations: who is linked to whom (from the steps' edges, the agents' owners, the rooms) */
const REL={};
const rel=(a,b)=>{if(!OBJ[a]||!OBJ[b]||a===b)return;(REL[a]=REL[a]||new Set()).add(b);(REL[b]=REL[b]||new Set()).add(a)};
STEPS.forEach(s=>s.e.forEach(([a,b])=>rel(a,b)));
Object.keys(INST).forEach(i=>{if(!INST[i].dyn)rel(i,INST[i].owner);rel(i,INST[i].room)});
Object.keys(PEOPLE).forEach(p=>{rel(p,PEOPLE[p].room);PEOPLE[p].agents.forEach(a=>rel(p,a))});
["boards","repos","ci"].forEach(s=>rel(s,"devops"));rel("fac","o-pm");
renderWhat(-1);renderObjEmpty();
const stepsEl=$("steps"),countEl=$("count"),capEl=$("cap"),playBtn=$("playBtn"),speedSel=$("speed");
function goStepFocus(k){stop();go(k,false);tab(pStep);const h=pStep.querySelector("h3");if(h)h.focus({preventScroll:true})}
pWhat.addEventListener("click",e=>{const b=e.target.closest("[data-w]");if(b){keepFocus(pWhat,()=>renderWhat(+b.dataset.w));return}const j=e.target.closest("[data-step]");if(j)goStepFocus(+j.dataset.step)});
[pStep,pObj,pAg].forEach(p=>p.addEventListener("click",e=>{
 const g=e.target.closest("[data-go]");if(g){onPick(g.dataset.go,{focus:true});return}
 const s=e.target.closest("[data-step]");if(s){goStepFocus(+s.dataset.step);return}
 const a=e.target.closest("[data-act]");if(!a)return;
 if(a.dataset.act==="focus")X3.focusOn(selId);if(a.dataset.act==="enter")X3.enterRoom(a.dataset.room);if(a.dataset.act==="back")X3.exitRoom();
}));
[pObj,pStep].forEach(p=>p.addEventListener("change",e=>{if(e.target.classList.contains("objPick")&&e.target.value)onPick(e.target.value,{focus:true})}));
/* select + navigate: one path for every click, button, train stage and picker */
/* ---------- the agents pane: every agent instance, by office, with its authority class ---------- */
function renderAgents(){
 const step=cur?STEPS[cur-1]:null,now=new Set(step?step.act.filter(a=>OBJ[a]&&OBJ[a].kind==="agent"):[]);
 const defs=new Set(Object.values(INST).map(I=>I.a)).size,n=Object.keys(INST).length;
 const rooms=ROOMS.filter(r=>Object.values(INST).some(I=>I.room===r.id));
 pAg.innerHTML=`<h3 tabindex="-1">The agents: ${n} on the map, ${defs} kinds</h3><p class="what">Each agent sits on the shelf beside the person it serves, in that person's office; the test verifier follows the developer proving on Test and is idle when nobody proves. The letter is its authority class: <b>W</b> the one writer, <b>D</b> drafts only, <b>R</b> read-only judge, <b>T</b> test runner. ${GL?"<b>Show agents</b> in the header lights a beacon over every agent (inside an office, over that office's agents) and turns their names on; a name that would cover another stays hidden until you zoom in. Click a row to fly to it.":"Click a row to read its role, inputs, outputs, skills, tools and what it may never do."}</p>
 ${step?`<dl><dt>At work now</dt><dd>${now.size?`<div class="rel">${goBtns([...now],"now")}</div>`:'<span style="color:var(--muted)">no agent acts in this step</span>'}</dd></dl>`:""}
 ${rooms.map(r=>{const ids=Object.keys(INST).filter(i=>INST[i].room===r.id);return `<div class="aghd">${esc(r.t)} · ${ids.length}</div><div class="wi">${ids.map(i=>{const I=INST[i],A=AGENTS[I.a],own=I.dyn?proofLine(i,step,"serves "):"serves "+ownerOf(i,step).map(titleOf).join(", ");return `<button class="agrow${now.has(i)?" now":""}" data-go="${i}" data-in="roster"><span class="av" style="--k:${KCOL[A.k]}" title="${esc(AUTH[A.auth]||A.auth)}">${esc(A.auth)}</span><b>${esc(titleOf(i))}</b><span class="m">${esc(KNAME[A.k])} · ${esc(A.model)} · ${esc(own)}${now.has(i)?" · at work in this step":""}</span></button>`}).join("")}</div>`}).join("")}`;
}
function onPick(id,opt){
 opt=opt||{};if(!id||!OBJ[id])return;const o=OBJ[id];
 if(GL){
  if(o.kind==="room"){if(zoomRoom&&zoomRoom!==id)X3.enterRoom(id);else if(!zoomRoom&&!opt.focus)X3.enterRoom(id)}
  else if(zoomRoom&&o.room&&o.room!==zoomRoom)X3.enterRoom(o.room);
 }
 if(selId)X3.setLabelOn(selId,!!(cur&&STEPS[cur-1].act.includes(selId)));selId=id;X3.setLabelOn(id,true);
 X3.showRelations(id);renderObj(id);tab(pObj);X3.syncVis();
 if(opt.focus&&GL&&!(o.kind==="room"&&zoomRoom===id))X3.focusOn(id);
 const h=pObj.querySelector("h3");if(h&&opt.kbd!==false)h.focus({preventScroll:true});
}

/* ---------- the step engine (runs with or without WebGL) ---------- */
stepsEl.innerHTML=STEPS.map((s,i)=>`<li><button data-s="${i+1}"${s.alt?' class="off"':""} aria-label="Step ${i+1}: ${esc(s.t)}${s.alt?" (a branch: plays only when opened)":""}" title="${i+1}. ${esc(s.t)}">${i+1}</button></li>`).join("");
stepsEl.addEventListener("click",e=>{const b=e.target.closest("button");if(b){stop();go(+b.dataset.s,false);tab(pStep)}});
function announce(s){capEl.innerHTML=s}
function applyAll(st,k,snap){X3.applyWorld(st,k,snap);keepFocus(boardsPane,()=>renderBoards(st,k));if(selId&&OBJ[selId]&&(OBJ[selId].kind==="agent"||OBJ[selId].kind==="person"||/^(repos|ci)$/.test(selId)||OBJ[selId].kind==="room"))keepFocus(pObj,()=>renderObj(selId));if(!pAg.hidden)keepFocus(pAg,renderAgents);dirty=true}
function go(k,animate){
 clearTimeout(timer);k=Math.max(0,Math.min(STEPS.length,k));if(skipped(k))setIncident(true);
 const prev=stateAt(cur),next=stateAt(k),step=k?STEPS[k-1]:null;const forward=GL&&animate&&k===nextK(cur,1)&&!reduce();
 cur=k;curSt=next;pend=null;X3.setActive(step);X3.buildEdges(step);keepFocus(pStep,()=>renderStep(k));
 countEl.textContent=`Step ${k} / ${STEPS.length}`;
 stepsEl.querySelectorAll("button").forEach((b,i)=>{b.classList.toggle("done",i+1<k&&!skipped(i+1));b.classList.toggle("cur",i+1===k);if(i+1===k)b.setAttribute("aria-current","step");else b.removeAttribute("aria-current")});
 announce(step?`<b>Step ${k} · ${esc(step.t)}</b> — ${esc(step.who)}${next.rc.ver?` · <span style="color:var(--muted)">${esc(next.rc.ver)}</span>`:""}`:"<b>Step 0</b>: press Play, or click any office to explore.");
 const moving=forward&&X3.planMoves(prev,next,step);
 X3.placeParked();
 if(moving)pend={st:next,k};else applyAll(next,k,!forward);
 if(!moving&&playing)schedule();
}
function schedule(){clearTimeout(timer);if(cur>=STEPS.length){stop();return}timer=setTimeout(()=>go(nextK(cur,1),true),5200/(+speedSel.value))}
function setPlay(p){playing=p;playBtn.textContent=p?"❚❚ Pause":"▶ Play";playBtn.setAttribute("aria-pressed",String(p))}
function stop(){setPlay(false);clearTimeout(timer);X3.stopMoves();if(pend){applyAll(pend.st,pend.k,true);pend=null}dirty=true}
playBtn.onclick=()=>{if(playing){stop();return}setPlay(true);if(cur>=STEPS.length)go(0,false);go(nextK(cur,1),true)};
$("nextBtn").onclick=()=>{stop();go(nextK(cur,1),true)};$("prevBtn").onclick=()=>{stop();go(nextK(cur,-1),false)};
function setIncident(on){incident=on;$("incBtn").setAttribute("aria-pressed",String(on));stepsEl.querySelectorAll("button").forEach((b,i)=>b.classList.toggle("off",skipped(i+1)))}
$("incBtn").onclick=()=>{stop();setIncident(!incident);go(skipped(cur)?cur-1:cur,false)};
$("resetBtn").onclick=()=>{stop();if(zoomRoom)X3.exitRoom(true);setIncident(false);go(0,false);if(selId)X3.setLabelOn(selId,false);selId=null;X3.clearRel();X3.syncVis();renderObjEmpty();tab(pStep);X3.goView("overview",900)};
const onKeys=e=>{if(e.target.tagName==="SELECT")return;if(e.key==="ArrowRight"){e.preventDefault();stop();go(nextK(cur,1),true)}else if(e.key==="ArrowLeft"){e.preventDefault();stop();go(nextK(cur,-1),false)}};
$("ctl").addEventListener("keydown",onKeys);stepsEl.addEventListener("keydown",onKeys);
document.addEventListener("visibilitychange",()=>{if(document.hidden&&playing)stop()});

/* =============================== the 3D world =============================== */
const VIEWS={
 overview:{rooms:null,dir:[0.12,1.05,1]},
 think:{rooms:["o-biz","o-ba","o-sa","o-lead","o-pm"],dir:[0,.9,1]},
 azure:{rooms:["devops"],dir:[0,.9,1]},
 floor:{rooms:["floor"],dir:[0,.95,1]},
 testqa:{rooms:["test","qa"],dir:[-1,.9,.25]},
 release:{rooms:["uat","pre","grc","prod"],dir:[-1,.9,.25]}
};
const canvas=$("gl"),stage=$("stage");
let renderer=null;
try{renderer=new T.WebGLRenderer({canvas,antialias:true,powerPreference:"high-performance"})}catch(e){renderer=null}
function boot(){X3.syncVis();go(0,false);renderAgents();tab(pStep);if(GL){const nb=Object.keys(INST).filter(i=>!OBJ[i].root);if(nb.length)announce(capEl.innerHTML+` · <b>Not on the map yet</b>: ${nb.map(esc).join(", ")}; the <b>Agents</b> tab lists them.`);goView("overview",0);requestAnimationFrame(frame)}}
if(!renderer||!renderer.getContext()){
 stage.insertAdjacentHTML("beforeend",'<div class="nogl"><div><b>This browser cannot run WebGL, so the 3D map cannot draw.</b><br>Everything else works: the steps and their explanations, the Azure Boards pane, the release train and the inspector, which lists every office, person, agent and branch. The written plan is <code>Agentic-Factory-Plan.html</code>.</div></div>');
 GL=false;document.querySelectorAll("[data-view],#skillsBtn,#agentsBtn,#moveBtn,#fxBtn,#layoutBtn,#lowBtn").forEach(b=>b.disabled=true);
 canvas.tabIndex=-1;canvas.setAttribute("aria-hidden","true");canvas.style.display="none";const hp=document.querySelector(".help");if(hp)hp.hidden=true;
 window.__f3={STEPS,OBJ,go,onPick,stateAt,renderAgents,GL:false};
 boot();return;
}
GL=true;
renderer.setPixelRatio(Math.min(devicePixelRatio,2));
renderer.shadowMap.enabled=true;renderer.shadowMap.type=T.PCFShadowMap;renderer.shadowMap.autoUpdate=false;renderer.shadowMap.needsUpdate=true;
renderer.toneMapping=T.NeutralToneMapping;renderer.toneMappingExposure=1.12;
const scene=new T.Scene();scene.background=new T.Color("#16181D");scene.fog=new T.Fog("#16181D",140,340);
{const pm=new T.PMREMGenerator(renderer);scene.environment=pm.fromScene(new X.RoomEnvironment(),.04).texture;scene.environmentIntensity=.6;pm.dispose()}
const camera=new T.PerspectiveCamera(40,1,0.1,500);camera.position.set(0,70,80);
const labelR=new X.CSS2DRenderer({element:$("labels")});
const controls=new X.OrbitControls(camera,canvas);
controls.enableDamping=true;controls.dampingFactor=0.12;controls.maxPolarAngle=Math.PI*0.47;controls.minDistance=5;controls.maxDistance=240;
/* the wheel zooms towards the pointer; the pan follows the floor and speeds up as the camera comes close (frame() scales panSpeed by distance) */
controls.zoomToCursor=true;controls.zoomSpeed=1.3;controls.rotateSpeed=.85;controls.panSpeed=1.6;controls.keyPanSpeed=40;controls.screenSpacePanning=false;
controls.target.set(2,0,0);controls.update();
scene.add(new T.HemisphereLight("#DCE5FF","#2A2E38",1.2));
const sun=new T.DirectionalLight("#FFF6EA",2.0);sun.position.set(-30,60,40);sun.castShadow=true;
sun.shadow.mapSize.set(2048,2048);Object.assign(sun.shadow.camera,{left:-75,right:75,top:60,bottom:-60,near:1,far:180});sun.shadow.bias=-0.0004;sun.shadow.normalBias=.05;sun.shadow.radius=3;scene.add(sun);
const shadowDirty=()=>{renderer.shadowMap.needsUpdate=true;dirty=true};
const fill=new T.DirectionalLight("#8FB3FF",0.55);fill.position.set(40,20,-40);scene.add(fill);
const roomLight=new T.PointLight("#BFD1FF",0,40,1.5);roomLight.position.set(0,9,0);scene.add(roomLight);
let composer=null,bloom=null,fx=true,fxWanted=true;
/* the composer's own dispose frees only its two targets and copy pass: the bloom and output passes are freed here */
function dropComposer(c){c.passes.forEach(p=>p.dispose&&p.dispose());if(c.dispose)c.dispose()}
function makeComposer(){let c=null;try{c=new X.EffectComposer(renderer);c.addPass(new X.RenderPass(scene,camera));const b=new X.UnrealBloomPass(new T.Vector2(1,1),0.3,0.5,0.93);c.addPass(b);c.addPass(new X.OutputPass());return {c,b}}catch(e){if(c)dropComposer(c);return null}}
{const mc=makeComposer();if(mc){composer=mc.c;bloom=mc.b}}

/* floor + grid */
const floor=new T.Mesh(new T.PlaneGeometry(320,320),new T.MeshStandardMaterial({color:"#1D2028",roughness:.9}));
floor.rotation.x=-Math.PI/2;floor.receiveShadow=true;scene.add(floor);
const grid=new T.GridHelper(320,160,"#353B47","#272B34");grid.position.y=0.01;scene.add(grid);

/* ---------- helpers ---------- */
const world=new T.Group();scene.add(world);
const pickables=[];
const auxLabels=[];      // labels that are not an object's own: branch names, column heads, posts — {l,room,on}
const LIFT={"#1C1F25":"#2C313C","#262A31":"#3B414E","#23262D":"#3B414E","#2B2F37":"#535B6B","#1E2127":"#3E4451","#15171C":"#2A2F3A","#3A3F49":"#5C6575","#24272E":"#454C5A","#2A2D35":"#5A6272","#22262D":"#363C4A","#2A2E36":"#525A6A","#1F232A":"#2F3644","#343943":"#4A5263","#C9D0DC":"#DDE3EC","#2E333D":"#4A5160"};
function mat(c,o){return new T.MeshStandardMaterial(Object.assign({color:LIFT[c]||c,roughness:.45,metalness:.15},o||{}))}
function rbox(w,h,d,r,m){const g=new X.RoundedBoxGeometry(w,h,d,3,r);const me=new T.Mesh(g,m);me.castShadow=true;me.receiveShadow=true;return me}
function label(html,k,cls){const el=document.createElement("div");el.className="lbl"+(cls?" "+cls:"");el.style.setProperty("--k",KCOL[k]||k);el.innerHTML=html;return new X.CSS2DObject(el)}
function aux(l,room,on){l.element.style.pointerEvents="none";auxLabels.push({l,room,on:on!==false});return l}
/* attach a built group to an object the data declared; a second attach is a duplicate */
function attach(id,root,opts){
 opts=opts||{};const o=OBJ[id];if(!o)throw new Error("unknown object: "+id);if(o.root)throw new Error("object built twice: "+id);
 o.root=root;root.traverse(m=>{if(m.isMesh&&!m.userData.halo){m.userData.oid=id;o.pickables.push(m);pickables.push(m)}});
 if(opts.label!==false){const l=label(esc(o.t)+(o.sub?`<small>${esc(o.sub)}</small>`:""),o.k,opts.cls);l.position.set(opts.lx||0,opts.ly||3,opts.lz||0);root.add(l);o.labelObj=l;o.labelOn=true;l.element.dataset.oid=id}
 o.home=root.position.clone();return o;
}
function glowRing(c,r){const m=new T.Mesh(new T.TorusGeometry(r,0.06,8,48),new T.MeshBasicMaterial({color:c,transparent:true,opacity:.0}));m.rotation.x=Math.PI/2;m.position.y=0.08;m.userData.halo=true;return m}
function screenTex(w,h){const cv=document.createElement("canvas");cv.width=w;cv.height=h;const tx=new T.CanvasTexture(cv);tx.colorSpace=T.SRGBColorSpace;tx.anisotropy=4;return {cv,tx,key:null}}
function lightBg(c){const n=parseInt(c.slice(1),16),L=v=>{v/=255;return v<=.03928?v/12.92:Math.pow((v+.055)/1.055,2.4)};return .2126*L(n>>16&255)+.7152*L(n>>8&255)+.0722*L(n&255)>.2}
/* a monitor: redrawn only when its text changes */
function drawScreen(sc,title,lines,col){
 lines=lines||[];const key=title+"|"+lines.join("|")+"|"+col;if(sc.key===key)return;sc.key=key;
 const x=sc.cv.getContext("2d"),W=sc.cv.width,H=sc.cv.height;
 x.fillStyle="#13203A";x.fillRect(0,0,W,H);x.fillStyle=col||"#4C86FF";x.fillRect(0,0,W,34);
 x.fillStyle=lightBg(col||"#4C86FF")?"#16181D":"#fff";x.font="bold 20px Segoe UI, Arial";x.fillText(title,12,24);
 x.font="17px Consolas, monospace";let y=62;lines.forEach((l,i)=>{x.fillStyle=i===0?"#FFB020":"#C9D6FF";wrapLines(x,String(l),W-24).forEach(r=>{if(y>H-8)return;x.fillText(r,12,y);y+=26})});
 sc.tx.needsUpdate=true;dirty=true;
}
/* a token wider than the column breaks after '/' or '-', else by characters */
function wrapLines(x,text,maxW){const out=[];let line="";const put=(p,sep)=>{const t=line?line+sep+p:p;if(x.measureText(t).width>maxW&&line){out.push(line);line=p}else line=t};
 String(text).split(" ").forEach(w=>{if(x.measureText(w).width<=maxW){put(w," ");return}w.split(/(?<=[\/-])/).flatMap(p=>x.measureText(p).width<=maxW?[p]:[...p]).forEach((p,i)=>put(p,i?"":" "))});if(line)out.push(line);return out}
/* the whiteboard: the room's skills, wrapped to the column; what does not fit is counted, never cut */
function whiteboard(w,h,title,cols,col){
 const PW=Math.min(2048,Math.round(108*w));const sc=screenTex(PW,Math.round(PW*h/w));const x=sc.cv.getContext("2d"),W=sc.cv.width,H=sc.cv.height,LH=25;
 x.fillStyle="#EEF1F6";x.fillRect(0,0,W,H);x.fillStyle=col;x.fillRect(0,0,W,46);
 x.fillStyle=lightBg(col)?"#16181D":"#fff";x.font="bold 28px Segoe UI, Arial";x.fillText(title,18,33);
 const cw=(W-36)/cols.length;
 cols.forEach((c,ci)=>{let y=86;const cx=18+ci*cw;x.fillStyle="#1B1E26";x.font="bold 21px Segoe UI, Arial";const hl=wrapLines(x,c.h,cw-26);hl.forEach(ln=>{x.fillText(ln,cx,y);y+=26});y+=4;
  x.strokeStyle=col;x.lineWidth=3;x.beginPath();x.moveTo(cx,y);x.lineTo(cx+cw-24,y);x.stroke();y+=28;
  x.font="19px Consolas, monospace";let rest=0;
  for(let i=0;i<c.l.length;i++){const s=c.l[i];const isA=s.startsWith("@");const lines=wrapLines(x,s.replace(/^@/,""),cw-28);if(y+lines.length*LH>H-44){rest=c.l.length-i;break}
   x.fillStyle=isA?INK:"#2B2F37";lines.forEach((ln,li)=>{x.fillText((li?"  ":"")+ln,cx,y);y+=LH})}
  if(rest){x.fillStyle="#5B6473";x.font="italic 18px Segoe UI, Arial";x.fillText("+"+rest+" more · open the inspector",cx,H-16);x.font="19px Consolas, monospace"}});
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
const BEACONS=[];
function agent(k,s){
 const g=new T.Group(),c=KCOL[k];s=s||1;
 const pad=new T.Mesh(new T.CylinderGeometry(.6,.68,.1,6),mat("#23262D"));pad.position.y=.05;g.add(pad);
 const padRing=new T.Mesh(new T.TorusGeometry(.64,.03,6,6),mat(c,{emissive:c,emissiveIntensity:.9}));padRing.rotation.x=Math.PI/2;padRing.position.y=.11;g.add(padRing);
 const core=new T.Mesh(new T.IcosahedronGeometry(.42,1),new T.MeshPhysicalMaterial({color:c,emissive:c,emissiveIntensity:.55,roughness:.15,metalness:0,clearcoat:1,clearcoatRoughness:.1,flatShading:true}));core.position.y=1.05;core.userData.bob=true;core.userData.by=1.05;g.add(core);
 const orb=new T.Mesh(new T.TorusGeometry(.66,.03,8,48),mat(c,{emissive:c,emissiveIntensity:.8}));orb.position.y=1.05;orb.rotation.x=1.1;orb.userData.spin=true;g.add(orb);
 g.scale.setScalar(s);
 /* the beacon (Show agents): a pole and a bobbing tip in world units, so every agent is found from the world view */
 const bc=new T.Group();bc.scale.setScalar(1/s);bc.position.y=1.5;bc.userData.beacon=true;bc.visible=false;
 const pole=new T.Mesh(new T.CylinderGeometry(.045,.045,2.4,6),new T.MeshBasicMaterial({color:c,transparent:true,opacity:.6}));pole.position.y=1.2;pole.userData.halo=true;bc.add(pole);
 const tip=new T.Mesh(new T.OctahedronGeometry(.26,0),new T.MeshBasicMaterial({color:c}));tip.position.y=2.55;tip.userData.halo=true;tip.userData.bob=true;tip.userData.by=2.55;bc.add(tip);
 g.add(bc);BEACONS.push(bc);return g;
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

/* ---------- the offices: a slab, three walls, a door side open, the name over the wall ---------- */
const WALL_H=2.6,WALL_T=.26;
const RG={};            // room id -> {g,r,ws:{},board,rack,...}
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
 attach(r.id,g,{cls:"zone",lx,ly:WALL_H+1.3,lz});
 RG[r.id]={g,r,ws:{}};return g;
}
ROOMS.forEach(buildRoom);
const AUTH_SHORT={W:"writes code",D:"drafts only",R:"read-only",T:"runs tests"};
function roomSkills(rid){
 const people=Object.keys(PEOPLE).filter(p=>PEOPLE[p].room===rid),ag=Object.keys(INST).filter(i=>INST[i].room===rid);
 const cols=[];
 if(rid==="floor"){cols.push({h:"Developers 1–5 · shared skills",l:devShared()});Object.keys(HATS).forEach(h=>cols.push({h:"bundle · "+h,l:HATS[h]}));
  cols.push({h:"agents on every desk",l:["@coder · "+AUTH_SHORT.W,"@spec-writer · "+AUTH_SHORT.D,"@pr-reviewer · "+AUTH_SHORT.R,"@qa-verifier · "+AUTH_SHORT.T,"@critic (Codex) · "+AUTH_SHORT.R]});return cols}
 if(rid==="devops"){return BRANCHES.map(b=>({h:b.t,l:["who: "+b.who,"from: "+b.from,"into: "+b.into]}))}
 const pc=[];people.forEach(p=>{const P=PEOPLE[p];if(!P.skills.length&&!P.does.length)return;const l=P.skills.length?P.skills:["(no AI skills: decides and signs)"];const same=pc.find(c=>c.l.join("|")===l.join("|"));if(same)same.ts.push(P.t);else pc.push({ts:[P.t],l})});pc.forEach(c=>cols.push({h:c.ts.join(" · ")+" · skills",l:c.l}));
 if(ag.length){const seen=new Set();const l=[];ag.forEach(i=>{const a=INST[i].a;if(seen.has(a))return;seen.add(a);const A=AGENTS[a];l.push("@"+a+" · "+(AUTH_SHORT[A.auth]||A.auth));(INST[i].hat?HATS[INST[i].hat]:A.skills).forEach(s=>l.push("  "+s))});cols.push({h:"agents · what each may do",l})}
 return cols;
}
function addBoard(rid,title,opts){opts=opts||{};const R=RG[rid],r=R.r,c=KCOL[r.k];const cols=roomSkills(rid);if(!cols.length)return;
 const w=opts.w||Math.min(r.w-2.4,cols.length>1?9.5:6.5),h=w*(opts.ratio||.42);const b=whiteboard(w,h,title||("Skills · "+r.t),cols,c);
 if(r.open==="w"){b.rotation.y=-Math.PI/2;b.position.set(r.w/2-WALL_T-.05,.35+WALL_H/2+.25+(opts.dy||0),0)}else{b.position.set(opts.x||0,.35+WALL_H/2+.25+(opts.dy||0),-r.d/2+WALL_T+.05)}
 R.g.add(b);R.board=b;b.traverse(m=>{if(m.isMesh){m.userData.oid=rid;pickables.push(m)}})}

/* ---------- workstations: a person, their desk, their agents on a shelf beside it ---------- */
const CLAMPS=[];
function fitClamps(){scene.updateMatrixWorld(true);const M=new T.Matrix4(),bb=new T.Box3(),box=new T.Box3();
 CLAMPS.forEach(({o,g,r,R})=>{bb.makeEmpty();const inv=new T.Matrix4().copy(R.g.matrixWorld).invert();g.traverse(m=>{if(!m.isMesh||!m.geometry)return;if(!m.geometry.boundingBox)m.geometry.computeBoundingBox();box.copy(m.geometry.boundingBox).applyMatrix4(M.multiplyMatrices(inv,m.matrixWorld));bb.union(box)});if(bb.isEmpty())return;
  const in0=WALL_T+.15,x0=-r.w/2+in0-(bb.min.x-g.position.x),x1=r.w/2-in0-(bb.max.x-g.position.x),z0=-r.d/2+in0-(bb.min.z-g.position.z),z1=r.d/2-in0-(bb.max.z-g.position.z);
  o.cl=x0<=x1&&z0<=z1?{x0,x1,z0,z1}:{x0:g.position.x,x1:g.position.x,z0:g.position.z,z1:g.position.z}})}
function workstation(pid,opts){
 opts=opts||{};const P=PEOPLE[pid],R=RG[P.room],r=R.r;
 const g=new T.Group();g.position.set(P.pos[0],.35,P.pos[1]);if(opts.rot)g.rotation.y=opts.rot;R.g.add(g);
 let d=null;
 if(opts.table){d=roundTable();g.add(d)}else if(opts.standing){const s=standing(P.k);g.add(s)}else{d=desk(P.k,opts.wide);g.add(d);const s=seated(P.k);s.position.set(0,0,1.75);g.add(s)}
 g.add(glowRing("#FFB020",opts.table?2.6:3.2));
 const o=attach(pid,g,{ly:opts.table?3.4:4.5});
 o.cl={x0:-Math.max(1,r.w/2-2.8),x1:Math.max(1,r.w/2-2.8),z0:-Math.max(1,r.d/2-2.2),z1:Math.max(1,r.d/2-2.2)};CLAMPS.push({o,g,r,R});
 if(d&&d.userData.screen)o.screen=d.userData.screen;
 R.ws[pid]=g;return g;
}
function agentShelf(rid,ids,x,z,rot,scale,parent){
 const R=RG[rid],n=ids.length,sh=shelf(n);sh.position.set(x,parent?0:.35,z);if(rot)sh.rotation.y=rot;(parent||R.g).add(sh);
 const w=sh.userData.w;
 ids.forEach((iid,i)=>{const I=INST[iid],A=AGENTS[I.a],big=/code$/.test(iid);const a=agent(A.k,(scale||.62)*(big?1.25:1));a.position.set(-w/2+.9+i*((w-1.8)/Math.max(1,n-1)||0),.81,0);sh.add(a);
  attach(iid,a,{ly:2.1,cls:"ag"})});
 return sh;
}
function agentPad(rid,ids,x,z,scale){const R=RG[rid];ids.forEach((iid,i)=>{const I=INST[iid],A=AGENTS[I.a];const a=agent(A.k,scale||.7);a.position.set(x+i*1.7,.35,z);R.g.add(a);attach(iid,a,{ly:2.3,cls:"ag"})})}

/* business */
workstation("biz",{wide:3.6});
/* analysis: the BA alone (no product owner on this team), two agents on the shelf, the whiteboard */
workstation("ba",{wide:3.6});agentShelf("o-ba",["bana","dchk"],0,-3.3);addBoard("o-ba");
/* architecture */
workstation("sa");agentShelf("o-sa",["saa","critS","secD"],0,-3.3);addBoard("o-sa");
/* the lead */
workstation("lead");agentShelf("o-lead",["split","la","prvL","critL"],0,-3.3);addBoard("o-lead");
/* scrum master + the factory vault */
PEOPLE.pm.pos=[-1.8,0];workstation("pm");agentShelf("o-pm",["sm","res"],-1.8,-3.3);
{const v=vault();v.position.set(3.9,.35,.2);RG["o-pm"].g.add(v);attach("fac",v,{ly:3.6})}
addBoard("o-pm");
function pickAs(g,id){g.traverse(m=>{if(m.isMesh){m.userData.oid=id;pickables.push(m)}})}
/* the developer floor: five workstations, each with its five agents and its branch post, parented to the desk so a drag moves them together */
const POST={};
[1,2,3,4,5].forEach(n=>{const d="d"+n;const ws=workstation(d);agentShelf("floor",[d+"code",d+"spec",d+"rev",d+"ver",d+"crit"],0,-3.4,0,.5,ws);
 const post=new T.Group();const pole=new T.Mesh(new T.CylinderGeometry(.08,.1,1.6,10),mat("#2E333D"));pole.position.y=.8;post.add(pole);const flag=rbox(.9,.5,.06,.04,mat("#2F6BFF",{emissive:"#2F6BFF",emissiveIntensity:.7}));flag.position.set(.45,1.4,0);post.add(flag);post.position.set(3.4,0,2.2);post.visible=false;ws.add(post);
 const l=label("","writer","br");l.position.set(.4,1.9,0);post.add(l);aux(l,"floor",false);POST[n]={g:post,l}});
addBoard("floor","Skills · the developers, the coder's bundles and the agents on every desk",{w:22,ratio:.3});
/* test environment: the rack and the verifier that follows the developer proving there */
{const rk=rack(KCOL.env);rk.rotation.y=-Math.PI/2;rk.position.set(3.2,.35,0);RG.test.g.add(rk);RG.test.rack=rk;pickAs(rk,"test");agentPad("test",["tq"],-1.2,2.2,.6)}
/* SIT + QA */
PEOPLE.qae.pos=[-.5,.9];workstation("qae",{rot:-Math.PI/2});
{const rk=rack(KCOL.env);rk.rotation.y=-Math.PI/2;rk.position.set(4.2,.35,-2.3);RG.qa.g.add(rk);RG.qa.rack=rk;pickAs(rk,"qa");agentShelf("qa",["tcw","qv"],4.6,1.2,Math.PI/2)}
addBoard("qa");
/* UAT: a round table, two business users, the uat-assistant */
{const t=roundTable();t.position.set(-.5,.35,.6);RG.uat.g.add(t);RG.uat.table=t;t.traverse(m=>{if(m.isMesh){m.userData.oid="uat";pickables.push(m)}})}
workstation("u1",{standing:true});workstation("u2",{standing:true});agentPad("uat",["uata"],-.5,-2.9,.65);
{const rk=rack(KCOL.env);rk.rotation.y=-Math.PI/2;rk.position.set(4.4,.35,-2);RG.uat.g.add(rk);RG.uat.rack=rk;pickAs(rk,"uat")}
addBoard("uat");
/* pre-production */
{const rk=rack(KCOL.env);rk.rotation.y=-Math.PI/2;rk.position.set(3.6,.35,.2);RG.pre.g.add(rk);RG.pre.rack=rk;pickAs(rk,"pre");agentPad("pre",["rela"],-1.5,-2.2,.65)}
addBoard("pre");
/* GRC: the officer, the scanner gate, two agents */
PEOPLE.grco.pos=[-1.4,1.4];workstation("grco",{rot:-Math.PI/2});
{const s=scanner();s.rotation.y=Math.PI/2;s.position.set(4,.35,0);RG.grc.g.add(s);RG.grc.scan=s;s.traverse(m=>{if(m.isMesh){m.userData.oid="grc";pickables.push(m)}});agentPad("grc",["vt","secR"],-2.2,-2.6,.6)}
addBoard("grc");
/* production: the vault and the monitoring screen */
{const v=vault();v.position.set(3.2,.35,.8);RG.prod.g.add(v);v.traverse(m=>{if(m.isMesh){m.userData.oid="prod";pickables.push(m)}});const rk=rack(KCOL.enforce);rk.rotation.y=-Math.PI/2;rk.position.set(-1.6,.35,-2);RG.prod.g.add(rk);RG.prod.rack=rk;pickAs(rk,"prod")}
fitClamps();

/* ---------- Azure DevOps: the Boards wall, the branch board, the Pipelines gate, the policy board ---------- */
const COLX=i=>-5+i*2;
const boardsG=new T.Group();
(function(){
 const wall=rbox(12.6,7.4,.3,.1,mat("#1F232A"));wall.position.y=3.9;boardsG.add(wall);
 const head=new T.Mesh(new T.BoxGeometry(12.6,.5,.32),mat("#5FD3C6",{emissive:"#5FD3C6",emissiveIntensity:.5}));head.position.y=7.55;boardsG.add(head);
 COLS.forEach((c,i)=>{if(i){const d=new T.Mesh(new T.BoxGeometry(.04,6.4,.32),mat("#343943"));d.position.set(COLX(i)-1,3.7,0);boardsG.add(d)}
  const l=label(esc(c),"system");l.element.style.fontSize="10.5px";l.position.set(COLX(i),7.0,.3);boardsG.add(l);aux(l,"devops")});
 boardsG.add(glowRing("#FFB020",5));
 boardsG.position.set(-22.5,.35,0);RG.devops.g.add(boardsG);
})();
attach("boards",boardsG,{ly:8.6});
const cardMeshes={};
CARDS.forEach(cd=>{const sc=screenTex(256,64);const x=sc.cv.getContext("2d");x.fillStyle="#22262D";x.fillRect(0,0,256,64);x.fillStyle=KCOL[cd.k];x.fillRect(0,0,12,64);x.fillStyle="#F2F4F8";x.font="bold 22px Segoe UI, Arial";x.fillText(cd.t.slice(0,22),22,40);sc.tx.needsUpdate=true;
 const m=new T.Mesh(new T.BoxGeometry(1.8,.45,.06),[mat("#22262D"),mat("#22262D"),mat("#22262D"),mat("#22262D"),new T.MeshBasicMaterial({map:sc.tx,toneMapped:false}),mat("#22262D")]);
 m.visible=false;m.position.set(0,6.3,.2);boardsG.add(m);m.userData.oid="boards";pickables.push(m);cardMeshes[cd.id]=m});

/* the branch board: time runs left to right, one row per kind of branch, replayed from the steps' git events */
const reposG=new T.Group();const beadG=new T.Group();
const PANEL_W=21,PANEL_H=9.4;
const ROWS={hot:8.6,main:7.8,mpr:7.1,rel:6.4,spr:5.6,l1:4.8,l2:4.2,l3:3.6,l4:3.0,l5:2.4};
const ROWC={hot:"#FF7A6B",main:"#2F6BFF",mpr:"#8FB3FF",rel:"#B48CFF",spr:"#5FD3C6",l1:"#4C86FF",l2:"#5FD3C6",l3:"#FFB020",l4:"#B48CFF",l5:"#8FB3FF"};
const ROWL={hot:"hotfix/<id>-<slug>",main:"main (protected)",mpr:"PRs into main",rel:"release/X.Y",spr:"sprint/NN",l1:"Dev 1",l2:"Dev 2",l3:"Dev 3",l4:"Dev 4",l5:"Dev 5"};
const TX0=-7.6,TX1=9.2,tx=k=>TX0+(k-1)*((TX1-TX0)/Math.max(1,STEPS.length-1));
const EV=(TX1-TX0)/Math.max(1,STEPS.length-1)/10; // a connector's run: a tenth of a step, inside the gap between two events of one step
const rowKeyOf=b=>b.id==="main"?"main":/^hot/.test(b.id)?"hot":/^r/.test(b.id)?"rel":/^s\d/.test(b.id)?"spr":/^(doc|fp)/.test(b.id)?"mpr":"l"+(b.lane||3);
const Z=.22;
function tube(pts,c,r){const cv=new T.CatmullRomCurve3(pts,false,"centripetal",.0);const m=new T.Mesh(new T.TubeGeometry(cv,Math.max(8,pts.length*8),r||.08,10,false),mat(c,{emissive:c,emissiveIntensity:.9}));return m}
function V(x,y,z){return new T.Vector3(x,y,z||0)}
const RP={};            // branch key -> {m,ring,l,rb}
const SYN={};           // sync key (branch@step) -> {m,l}
const TAGS={};          // tag name -> {flag,l}
let nowLine,mainTube,rowLabels={},relLabel,sprLabel;
(function(){
 const panel=rbox(PANEL_W,PANEL_H,.3,.1,mat("#1F232A"));panel.position.y=PANEL_H/2+.6;reposG.add(panel);
 const head=new T.Mesh(new T.BoxGeometry(PANEL_W,.5,.32),mat("#2F6BFF",{emissive:"#2F6BFF",emissiveIntensity:.5}));head.position.y=PANEL_H+.55;reposG.add(head);
 Object.keys(ROWS).forEach(k=>{const y=ROWS[k];const g=new T.Mesh(new T.BoxGeometry(PANEL_W-1.2,.02,.02),mat("#343943"));g.position.set(0,y,Z-.08);reposG.add(g);
  const l=label(ROWL[k],k==="main"?"system":k==="hot"?"enforce":k==="rel"?"judge":k==="mpr"?"human":"writer","br");l.position.set(-PANEL_W/2+1.5,y+.3,Z+.2);reposG.add(l);aux(l,"devops");rowLabels[k]=l});
 mainTube=tube([V(0,ROWS.main),V(1,ROWS.main)],ROWC.main,.1);mainTube.position.set(TX0-.6,0,Z);reposG.add(mainTube); // a unit tube, stretched to Now in drawRepos
 nowLine=new T.Mesh(new T.BoxGeometry(.04,PANEL_H-.6,.03),mat("#FFB020",{emissive:"#FFB020",emissiveIntensity:.9}));nowLine.position.set(TX0,PANEL_H/2+.6,Z);reposG.add(nowLine);
 const nl=label("now","advisory","br");nl.position.set(0,PANEL_H/2-.1,.2);nowLine.add(nl);aux(nl,"devops");
 reposG.add(beadG,glowRing("#FFB020",7.6));
 reposG.position.set(1.5,.35,0);RG.devops.g.add(reposG);
})();
attach("repos",reposG,{ly:PANEL_H+1.6});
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
attach("ci",ciG,{ly:5.8});
addBoard("devops","Branch policy · who makes which branch, from where, into where",{x:-36,w:11,ratio:.4});

/* ---------- skill chips (shown for the selected object, or all) ---------- */
function addChips(parent,skills,y,radius,stack,hooks){
 const grp=new T.Group();grp.position.y=y;parent.add(grp);
 const all=skills.map(t=>[t,""]).concat((hooks||[]).map(t=>[t,"hk"]));
 const list=all.length>8?all.slice(0,7).concat([["+"+(all.length-7)+" more · see the inspector","more"]]):all;
 list.forEach(([s,c],i)=>{const el=document.createElement("div");el.className="chip"+(c?" "+c:"");el.textContent=s;const o=new X.CSS2DObject(el);
  if(stack)o.position.set(stack.x,i*.58,stack.z);else{const a=i/list.length*Math.PI*2;o.position.set(Math.cos(a)*radius,(i%2)*.3,Math.sin(a)*radius)}
  grp.add(o)});
 grp.visible=false;return grp;
}
const chipOf={};
Object.keys(PEOPLE).forEach(id=>{const P=PEOPLE[id];if(!P.skills.length)return;const hk=(P.hooks||[]).map(h=>h.split(":")[0]);chipOf[id]=addChips(OBJ[id].root,P.skills,3.6,0,{x:3.1,z:-1.2},hk)});
Object.keys(INST).filter(id=>OBJ[id].root).forEach(id=>{const A=AGENTS[INST[id].a];const sk=INST[id].hat?HATS[INST[id].hat]:A.skills;chipOf[id]=addChips(OBJ[id].root,sk,2.4,0,{x:.9,z:-.6})});
/* one rule for every label: its own state × the room filter × the agent rule */
function syncVis(){
 const step=cur?STEPS[cur-1]:null;
 Object.values(OBJ).forEach(o=>{if(!o.labelObj)return;let on=o.labelOn!==false;
  if(zoomRoom)on=on&&(o.kind==="room"?o.id===zoomRoom:o.room===zoomRoom);
  if(o.kind==="agent"){on=on&&!!(showAll||showAgents||selId===o.id||(zoomRoom&&o.room===zoomRoom)||(selId&&PEOPLE[selId]&&PEOPLE[selId].agents.includes(o.id))||(step&&step.act.includes(o.id)));if(o.root)o.root.traverse(m=>{if(m.userData.beacon)m.visible=showAgents&&(!zoomRoom||o.room===zoomRoom)})}
  o.labelObj.visible=on});
 Object.entries(chipOf).forEach(([id,g])=>{g.visible=!!(showAll||selId===id)&&(!zoomRoom||OBJ[id].room===zoomRoom)});
 auxLabels.forEach(a=>{a.l.visible=a.on&&(!zoomRoom||a.room===zoomRoom)});
 dirty=true;
}

/* ---------- tokens ---------- */
const tokObj={};
Object.keys(TOKS).forEach(k=>{const c=TOKS[k].c;const m=new T.Mesh(new T.SphereGeometry(.42,24,16),new T.MeshStandardMaterial({color:c,emissive:c,emissiveIntensity:1.0,roughness:.3}));m.visible=false;m.userData.nofade=true;scene.add(m);
 const l=label(TOKS[k].l,c,"tok");l.userData.tok=true;l.position.y=.85;m.add(l);tokObj[k]={m,l}});

/* ---------- anchors ---------- */
const _v=new T.Vector3();
function anchor(id){
 const o=OBJ[id];if(!o||!o.root)return new T.Vector3();
 if(o.kind==="room"){const R=RG[id];if(R.rack)return R.rack.localToWorld(new T.Vector3(0,5.4,0));if(id==="floor")return o.root.localToWorld(new T.Vector3(0,3.5,-4));return o.root.localToWorld(new T.Vector3(0,3.2,-2))}
 const h={boards:[0,8.0,.6],repos:[0,PANEL_H+1,0],ci:[0,5.3,0],fac:[0,3.2,0]}[id];
 if(h)return o.root.localToWorld(new T.Vector3(...h));
 if(o.kind==="agent"){o.root.getWorldPosition(_v);return _v.clone().add(new T.Vector3(0,1.6,0))}
 return o.root.localToWorld(new T.Vector3(0,3.0,0));
}
function tokPos(st,t){
 const at=st.tok[t]&&st.tok[t].at;if(!at||!OBJ[at])return null;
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
 step.e.forEach(([a,b])=>{if(!OBJ[a]||!OBJ[b]||!OBJ[a].root||!OBJ[b].root)return;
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
const relG=new T.Group();scene.add(relG);
function clearRel(){relG.children.forEach(l=>{l.geometry.dispose();l.material.dispose()});relG.clear();dirty=true}
function showRelations(id){clearRel();[...(REL[id]||[])].filter(r=>OBJ[r]&&OBJ[r].root).forEach(r=>{const geo=new T.BufferGeometry().setFromPoints(new Array(30).fill(0).map(()=>new T.Vector3()));const l=new T.Line(geo,new T.LineDashedMaterial({color:"#8FB3FF",dashSize:.5,gapSize:.35,transparent:true,opacity:.7}));l.userData.to=r;l.userData.nofade=true;relG.add(l)})}
function updateRelations(){if(!selId)return;relG.children.forEach(l=>{const A=anchor(selId),B=anchor(l.userData.to),key=akey(A,B);if(key===l.userData.key)return;l.userData.key=key;const pos=l.geometry.attributes.position;arc(A,B).getPoints(29).forEach((p,i)=>pos.setXYZ(i,p.x,p.y,p.z));pos.needsUpdate=true;l.computeLineDistances();l.geometry.computeBoundingSphere()})}

/* ---------- selection, hover ---------- */
function haloOf(id){const o=OBJ[id];if(!o||!o.root)return null;let h=null;o.root.children.forEach(c=>{if(c.userData&&c.userData.halo)h=c});return h}
function setLabelOn(id,on){const o=OBJ[id];if(o&&o.labelObj)o.labelObj.element.classList.toggle("on",on)}
const tip=$("tip");
function showTip(id,x,y){if(!id){tip.style.display="none";return}const o=OBJ[id],k=o.k;tip.innerHTML=`<b>${esc(o.t)}</b><span style="color:${KCOL[k]}">${KNAME[k]}</span> · click to inspect${o.kind==="room"?", or go inside":""}`;tip.style.display="block";const r=stage.getBoundingClientRect();tip.style.left=Math.min(x-r.left+14,r.width-270)+"px";tip.style.top=(y-r.top+14)+"px"}

/* ---------- picking + drag (a desk stays inside its office) ---------- */
const ray=new T.Raycaster(),ptr=new T.Vector2(),plane=new T.Plane(new T.Vector3(0,1,0),-.35);
function pickAt(e){const r=canvas.getBoundingClientRect();ptr.set((e.clientX-r.left)/r.width*2-1,-(e.clientY-r.top)/r.height*2+1);ray.setFromCamera(ptr,camera);
 const hits=ray.intersectObjects(pickables.filter(m=>visibleDeep(m)&&(!zoomRoom||isDesc(m,RG[zoomRoom].g))),false);
 for(const h of hits){const id=h.object.userData.oid;if(!id)continue;if(zoomRoom&&id===zoomRoom&&hits.some(x=>x.object.userData.oid!==zoomRoom&&x.distance<h.distance+1.5))continue;return id}
 return null}
function visibleDeep(o){while(o){if(!o.visible)return false;o=o.parent}return true}
function isDesc(o,r){while(o){if(o===r)return true;o=o.parent}return false}
let gest=null;
function planeHit(e){const r=canvas.getBoundingClientRect();ptr.set((e.clientX-r.left)/r.width*2-1,-(e.clientY-r.top)/r.height*2+1);ray.setFromCamera(ptr,camera);const p=new T.Vector3();return ray.ray.intersectPlane(plane,p)?p:null}
/* a press on a name is a press on the map: a drag orbits, a pinch zooms, a still click inspects that object (as a click on its mesh) */
let labelHit=null;
$("labels").addEventListener("pointerdown",e=>{const l=e.target.closest(".lbl");if(!l||!l.dataset.oid)return;labelHit=l.dataset.oid;canvas.dispatchEvent(new PointerEvent("pointerdown",e))});
canvas.addEventListener("pointerdown",e=>{
 const lh=labelHit;labelHit=null;
 if(gest){if(gest.drag)e.stopImmediatePropagation();return}
 if(e.button!==0||!e.isPrimary)return;
 const id=lh||pickAt(e);gest={pid:e.pointerId,x:e.clientX,y:e.clientY,id,drag:null};
 if(moveDesks&&id&&OBJ[id]&&OBJ[id].drag&&OBJ[id].root){const p=planeHit(e);if(p){const o=OBJ[id].root;const lp=o.parent.worldToLocal(p.clone());gest.drag={off:lp.sub(o.position),moved:false};controls.enabled=false;e.stopImmediatePropagation();try{canvas.setPointerCapture(e.pointerId)}catch(_){}}}
},{capture:true});
canvas.addEventListener("pointermove",e=>{
 if(gest&&e.pointerId!==gest.pid)return;
 if(gest&&gest.drag){if(Math.hypot(e.clientX-gest.x,e.clientY-gest.y)>4)gest.drag.moved=true;
  if(gest.drag.moved){const p=planeHit(e);if(p){const O=OBJ[gest.id],o=O.root,cl=O.cl||{x0:-80,x1:80,z0:-60,z1:60};const lp=o.parent.worldToLocal(p.clone());o.position.x=T.MathUtils.clamp(lp.x-gest.drag.off.x,cl.x0,cl.x1);o.position.z=T.MathUtils.clamp(lp.z-gest.drag.off.z,cl.z0,cl.z1);placeParked();shadowDirty()}canvas.style.cursor="grabbing"}return}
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
/* a wheel turned over a label still zooms the map */
$("labels").addEventListener("wheel",e=>{e.preventDefault();canvas.dispatchEvent(new WheelEvent("wheel",{deltaX:e.deltaX,deltaY:e.deltaY,deltaMode:e.deltaMode,clientX:e.clientX,clientY:e.clientY,ctrlKey:e.ctrlKey,cancelable:true}))},{passive:false});
canvas.addEventListener("keydown",e=>{if(e.key!=="+"&&e.key!=="="&&e.key!=="-")return;e.preventDefault();fitName=null;const d=camera.position.clone().sub(controls.target),L=T.MathUtils.clamp(d.length()*(e.key==="-"?1.15:.87),controls.minDistance,controls.maxDistance);camera.position.copy(controls.target).addScaledVector(d.normalize(),L);controls.update();dirty=true});

/* ---------- camera moves ---------- */
let camTween=null,fitName="overview";
function flyTo(p,t,ms){
 const p0=camera.position.clone(),t0=controls.target.clone(),p1=new T.Vector3(...p),t1=new T.Vector3(...t);
 if(reduce()||!ms){camera.position.copy(p1);controls.target.copy(t1);controls.update();camTween=null;dirty=true;return}
 camTween={p0,t0,p1,t1,s:performance.now(),ms};
}
function focusOn(id){fitName=null;const o=OBJ[id];if(!o||!o.root)return;if(o.kind==="room"){const f=fitRooms([id],roomDir(id));flyTo(f.p,f.t,900);return}const a=anchor(id);const d=/^(boards|repos|ci)$/.test(id)?20:zoomRoom?8:11;flyTo([a.x+d*.35,a.y+d*.7,a.z+d*.9],[a.x,a.y-1,a.z],900)}
document.querySelectorAll("[data-view]").forEach(b=>b.addEventListener("click",()=>{if(zoomRoom)exitRoom(true);goView(b.dataset.view,1000)}));

/* ---------- go inside a room: fade the rest; labels follow syncVis, never this ---------- */
function setFade(on,keepRoot,from){
 const restore=mt=>{if(mt.userData.o0==null)return;mt.opacity=mt.userData.o0;if(mt.transparent!==mt.userData.t0){mt.transparent=mt.userData.t0;mt.needsUpdate=true}delete mt.userData.o0};
 (from||scene).traverse(m=>{if(!m.isMesh&&!m.isLine&&!m.isLineSegments)return;if(m===floor||m===grid||m.userData.nofade||m.userData.halo)return;
  const ms=Array.isArray(m.material)?m.material:[m.material];
  if(keepRoot&&isDesc(m,keepRoot)){ms.forEach(restore);return}
  ms.forEach(mt=>{if(!on){restore(mt);return}if(mt.userData.o0!=null)return;mt.userData.o0=mt.opacity;mt.userData.t0=mt.transparent;mt.opacity=Math.min(mt.opacity,.3);if(!mt.transparent){mt.transparent=true;mt.needsUpdate=true}})});
 dirty=true;
}
function haloOp(h,on){return on?(zoomRoom&&!isDesc(h,RG[zoomRoom].g)?.3:.9):0}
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
 announce(`Inside <b>${esc(R.r.t)}</b> · ${esc(R.r.sub)}. Click a person or an agent for their role, skills, tools and what they may never do.`);
}
function exitRoom(silent){
 if(!zoomRoom)return;
 setFade(false);zoomRoom=null;roomLight.intensity=0;$("backBtn").hidden=true;syncVis();setActive(cur?STEPS[cur-1]:null);shadowDirty();placeParked();
 if(selId)keepFocus(pObj,()=>renderObj(selId));
 const back="Back in the world view. "+(cur?`<b>Step ${cur} · ${esc(STEPS[cur-1].t)}</b>`:"Step 0.");
 if(silent){announce(back);return}
 if(savedPose){flyTo(savedPose.p,savedPose.t,1000);fitName=savedPose.fit}else goView("overview",1000);
 /* the inspector re-rendered the button that opened the room: find its successor by the same key */
 let f=entryFocus;entryFocus=null;if(f&&!f.isConnected&&f.nodeType===1){const k=focusKey(f);f=k&&document.querySelector(k)}if(f&&f.isConnected&&f!==document.body&&f.offsetParent!==null)f.focus({preventScroll:true});else canvas.focus({preventScroll:true});
 announce(back);
}
$("backBtn").onclick=()=>exitRoom();
addEventListener("keydown",e=>{if(e.key==="Escape"&&zoomRoom)exitRoom()});

/* ---------- toggles ---------- */
$("skillsBtn").onclick=e=>{showAll=!showAll;e.currentTarget.setAttribute("aria-pressed",String(showAll));e.currentTarget.textContent=showAll?"Hide skills":"Show all skills";syncVis()};
$("agentsBtn").onclick=e=>{showAgents=!showAgents;e.currentTarget.setAttribute("aria-pressed",String(showAgents));e.currentTarget.textContent=showAgents?"Agents: shown":"Show agents";syncVis();if(showAgents)announce("Every agent in view now carries a beacon (inside an office, that office's agents) and its name, unless the name would cover another; the <b>Agents</b> tab lists them all by office and says who each one serves.")};
$("moveBtn").onclick=e=>{moveDesks=!moveDesks;e.currentTarget.setAttribute("aria-pressed",String(moveDesks));e.currentTarget.textContent=moveDesks?"Move desks: on":"Move desks"};
$("fxBtn").onclick=e=>{fxWanted=!fxWanted;fx=fxWanted&&!lowGPU;e.currentTarget.setAttribute("aria-pressed",String(fxWanted));dirty=true};
$("layoutBtn").onclick=()=>{Object.values(OBJ).forEach(o=>{if(o.drag&&o.root&&o.home)o.root.position.copy(o.home)});placeParked();shadowDirty();if(zoomRoom){const f=fitRooms([zoomRoom],roomDir(zoomRoom));flyTo(f.p,f.t,700)}};
function setLow(on,why){lowGPU=on;renderer.setPixelRatio(on?1:Math.min(devicePixelRatio,2));fx=fxWanted&&!on;
 if(on&&composer){dropComposer(composer);composer=null;bloom=null}else if(!on&&!composer){const mc=makeComposer();if(mc){composer=mc.c;bloom=mc.b}}
 const s=on?1024:2048;if(sun.shadow.mapSize.x!==s){sun.shadow.mapSize.set(s,s);if(sun.shadow.map){sun.shadow.map.dispose();sun.shadow.map=null}}
 const b=$("lowBtn");if(b){b.setAttribute("aria-pressed",String(on));b.textContent=on?"Low GPU: on":"Low GPU"}$("fxBtn").disabled=on;resize();shadowDirty();
 if(why)announce(why)}
if($("lowBtn"))$("lowBtn").onclick=()=>setLow(!lowGPU);

/* ---------- the world at a step ---------- */
function setActive(step){
 dirty=true;Object.values(OBJ).forEach(o=>{if(!o.root)return;const h=haloOf(o.id);const on=!!(step&&step.act.includes(o.id));if(h)h.material.opacity=haloOp(h,on);if(o.labelObj&&o.id!==selId)o.labelObj.element.classList.toggle("on",on);
  if(o.kind==="room"){const R=RG[o.id];R.g.children.forEach(c=>{if(c.isLineSegments)c.material.opacity=on?1:.5})}});
 const tq=OBJ.tq;if(tq&&tq.labelObj){const s=tq.labelObj.element.querySelector("small");const own=proofLine("tq",step,"for ");if(s)s.textContent=own;else tq.labelObj.element.insertAdjacentHTML("beforeend",`<small>${esc(own)}</small>`)}
}
const BEADG=new T.SphereGeometry(.2,14,10);
function pool(g,n,mk){while(g.children.length<n)g.add(mk(g.children.length));g.children.forEach((c,i)=>c.visible=i<n)}
function rowById(G,id){if(id==="main")return ROWS.main;const b=G.br[id]||G.hist.find(h=>h.id===id);return b?ROWS[rowKeyOf(b)]:ROWS.main}
function branchKey(b){return b.id+"@"+b.since}
function drawRepos(st,k){
 const G=st.git;const all=G.hist.concat(Object.values(G.br));const live=new Set();
 all.forEach(b=>{const key=branchKey(b);live.add(key);const rk=rowKeyOf(b),yb=ROWS[rk],c=ROWC[rk];
  const y0=rowById(G,b.base||b.from);const x0=tx(b.since);const ft=b.fromTag?G.tags.find(t=>t.name===b.fromTag):null;
  let x1,y1=null,xm=0;if(b.merged){xm=tx(b.merged.k);x1=Math.max(x0+.02,xm-EV);y1=rowById(G,b.merged.into)}else x1=tx(k);
  const pts=[V(ft?tx(ft.k):x0-EV,y0),V(x0,yb)];if(x1>x0+.01)pts.push(V(x1,yb));if(y1!=null)pts.push(V(xm,y1));
  const gk=pts.map(p=>p.x.toFixed(2)+","+p.y.toFixed(2)).join("|")+(b.merged?"m":"o");
  let R=RP[key];
  if(!R){R=RP[key]={gk:null,m:null,c};const ring=new T.Mesh(new T.TorusGeometry(.24,.06,10,30),mat("#FFB020",{emissive:"#FFB020",emissiveIntensity:1.2}));ring.position.z=Z;reposG.add(ring);R.ring=ring;
   const l=label("",rk==="hot"?"enforce":rk==="rel"?"judge":"writer","br");l.position.set(x0+.1,yb+.34,Z+.2);reposG.add(l);aux(l,"devops");R.l=l;
   R.rb=null;R.rbk=""}
  if(R.gk!==gk){if(R.m){reposG.remove(R.m);R.m.geometry.dispose();R.m.material.dispose()}R.m=tube(pts,c,b.merged?.055:.08);R.m.position.z=Z;reposG.add(R.m);R.gk=gk}
  R.m.visible=true;R.m.material.emissiveIntensity=b.merged?.2:.9;R.m.material.color.set(b.merged?"#6B7280":LIFT[c]||c);
  R.ring.visible=!!b.prAt;R.ring.position.set(tx(b.prAt||k),yb,Z);R.ring.scale.setScalar(b.merged?.5:1);R.ring.material.emissiveIntensity=b.merged?.3:1.2;
  const gone=b.deleted||/^(f|doc|fp|hot)/.test(b.id); // task branches are deleted at their merge; sprint/NN when its merge records the lead's delete
  const txt=esc(b.name)+(b.tip&&/^(s\d|r)/.test(b.id)?" @ "+esc(b.tip):"")+(b.pr&&!b.merged?" · PR "+b.pr:"")+(b.merged?" · PR "+b.merged.pr+" → "+esc(b.merged.sha)+(gone?" · deleted":""):"")+(b.carried?" · carried":"")+(b.rebasedAt?" · rebased onto "+esc(G.br[b.from]?G.br[b.from].name:b.from)+(b.rbBase?" @ "+esc(b.rbBase):""):"");
  if(R.l.element.innerHTML!==txt)R.l.element.innerHTML=txt;R.l.element.style.opacity=b.merged?".7":"1";const A=auxLabels.find(a=>a.l===R.l);if(A)A.on=true;
  const fb=b.rebasedAt?(G.br[b.from]||G.hist.find(h=>h.id===b.from)):null;const yf=b.rebasedAt?rowById(G,b.from):0;const rbk=b.rebasedAt?tx(b.rebasedAt).toFixed(2)+"|"+yf+"|"+b.rbAt0:"";
  if(R.rbk!==rbk){if(R.rb){reposG.remove(R.rb);R.rb.geometry.dispose();R.rb.material.dispose();R.rb=null}if(rbk){R.rb=tube([V(b.rbAt0!=null?tx(b.rbAt0):tx(b.rebasedAt)-EV,yf),V(tx(b.rebasedAt),yb)],fb?ROWC[rowKeyOf(fb)]:ROWC.main,.05);R.rb.position.z=Z;reposG.add(R.rb)}R.rbk=rbk}
  if(R.rb)R.rb.visible=true});
 Object.keys(RP).forEach(key=>{if(live.has(key))return;const R=RP[key];if(R.m)R.m.visible=false;R.ring.visible=false;if(R.rb)R.rb.visible=false;const A=auxLabels.find(a=>a.l===R.l);if(A)A.on=false});
 /* fix-only PRs: a forward-port PR's commit cherry-picked onto the open sprint's tip, a connector from that commit on the main row (its recorded SHA) to the sprint row at the pick */
 const liveSy=new Set();
 all.forEach(b=>(b.syncs||[]).forEach(s=>{const key=b.id+"@"+s.k;liveSy.add(key);const yb=ROWS[rowKeyOf(b)];let Y=SYN[key];
  if(!Y){const xf=s.fk<s.k?tx(s.fk):tx(s.k)-EV;const m=tube([V(xf,ROWS.main),V(tx(s.k),yb)],ROWC.main,.045);m.position.z=Z;reposG.add(m);const l=label("","system","br");l.center.set(1,.5);l.position.set(xf-.08,(ROWS.main+yb)/2,Z+.2);reposG.add(l);aux(l,"devops");Y=SYN[key]={m,l}}
  const txt="fix-only PR "+s.pr+" · "+(s.head?esc(s.name)+" @ "+esc(s.head)+" (PR "+s.fp+")":"PR "+s.fp)+" picked onto "+esc(b.name)+" @ "+esc(s.base)+" → "+esc(s.into);if(Y.l.element.innerHTML!==txt)Y.l.element.innerHTML=txt;Y.m.visible=true;const A=auxLabels.find(a=>a.l===Y.l);if(A)A.on=true}));
 Object.keys(SYN).forEach(key=>{if(liveSy.has(key))return;SYN[key].m.visible=false;const A=auxLabels.find(a=>a.l===SYN[key].l);if(A)A.on=false});
 /* tags: a flag on the row of the branch they mark */
 const seen=new Set();
 G.tags.forEach((t,i)=>{seen.add(t.name);let F=TAGS[t.name];const y=rowById(G,t.on),x=tx(t.k);
  if(!F){const flag=new T.Group();const h=(i%2)*.42;const pole=new T.Mesh(new T.CylinderGeometry(.035,.035,1.1+h,8),mat("#F2F4F8"));pole.position.y=(1.1+h)/2;flag.add(pole);const isRel=/^v\d+\.\d+\.\d+$/.test(t.name);const fl=rbox(.6,.3,.05,.03,mat(isRel?"#4CD08A":"#FFB020",{emissive:isRel?"#4CD08A":"#FFB020",emissiveIntensity:.8}));fl.position.set(.3,.95+h,0);flag.add(fl);reposG.add(flag);
   const l=label(esc(t.name)+" @ "+esc(t.sha),isRel?"env":"advisory","br");l.position.set(.2,1.35+(i%2)*.42,.2);flag.add(l);aux(l,"devops");F=TAGS[t.name]={flag,l}}
  F.flag.position.set(x,y,Z);F.flag.visible=true;const A=auxLabels.find(a=>a.l===F.l);if(A)A.on=true});
 Object.keys(TAGS).forEach(n=>{if(seen.has(n))return;TAGS[n].flag.visible=false;const A=auxLabels.find(a=>a.l===TAGS[n].l);if(A)A.on=false});
 /* the row labels follow the live names; the now line follows the step */
 const spr=G.sprint?G.br[G.sprint].name:(k>=23?"sprint/08":"sprint/NN");rowLabels.spr.element.textContent=spr;
 rowLabels.rel.element.textContent=G.release?G.br[G.release].name:"release/X.Y";
 mainTube.scale.x=(k?tx(k):TX0-.4)-(TX0-.6);rowLabels.main.element.textContent=ROWL.main+(G.mainTip?" @ "+G.mainTip:"");nowLine.position.x=k?tx(k):TX0-.4;nowLine.visible=k>0;nowLine.children[0].element.textContent=k?"step "+k:"";
 /* commit beads on the open sprint branch */
 const sb=G.sprint?G.br[G.sprint]:null;const n=sb?Math.min(st.commits||0,22):0;
 pool(beadG,n,i=>{const b=new T.Mesh(BEADG,mat("#2F6BFF",{emissive:"#6F95FF",emissiveIntensity:1.2}));return b});
 if(sb){const x0=tx(sb.since),x1=tx(k);beadG.children.forEach((b,i)=>{if(i<n)b.position.set(x0+.3+(i*(Math.max(.4,x1-x0-.5))/Math.max(1,n-1||1)),ROWS.spr,Z+.1)})}
}
function applyWorld(st,k,snap){
 // board cards: the same set as the Boards sidebar
 const shown=boardCards(st);
 CARDS.forEach(cd=>{const m=cardMeshes[cd.id],col=st.cards[cd.id];if(!col||!shown.includes(cd)){m.visible=false;return}
  const ci=COLS.indexOf(col),same=shown.filter(c=>st.cards[c.id]===col).map(c=>c.id);const tgt=new T.Vector3(COLX(ci),6.3-same.indexOf(cd.id)*.5,.2);
  if(snap||!m.visible||reduce()){m.position.copy(tgt)}m.userData.tgt=tgt;m.visible=true});
 drawRepos(st,k);
 // the developers' posts: the branch they hold
 for(let n=1;n<=5;n++){const b=laneBranch(st,n),P=POST[n];P.g.visible=!!b;const A=auxLabels.find(a=>a.l===P.l);if(A)A.on=!!b;P.l.element.textContent=b?b.name+(b.pr?" · PR "+b.pr:"")+(b.carried?" · carried":""):""}
 // pipelines
 const cis=OBJ.ci.labelObj.element.querySelector("small");if(cis)cis.textContent=st.cit||"validate every PR · one artifact per rc tag";
 drawScreen(ciG.userData.screen,"Pipelines",[st.cit||"idle",st.rc.ver?"candidate "+st.rc.ver:"PR validation · sprint build",STAGES.map(s=>s.t).slice(0,4).join(" › ")],"#5FD3C6");
 const lc=st.ci==="green"?"#4CD08A":st.ci==="run"?"#FFB020":st.ci==="red"?"#FF7A6B":"#555B66";lamp.material.color.set(lc);lamp.material.emissive.set(st.ci==="idle"?"#000":lc);lamp.userData.blink=st.ci==="run";
 // monitors
 Object.keys(PEOPLE).forEach(id=>{const o=OBJ[id];if(!o||!o.screen)return;const P=PEOPLE[id];const lines=screenLines(st,k,id)||[k?"—":"no step yet"];drawScreen(o.screen,P.t+(P.sub?" · "+P.sub:""),lines,KCOL[P.k])});
 // racks: the environment's screen and its lights
 ["test","qa","uat","pre","prod"].forEach(id=>{const R=RG[id];if(!R.rack)return;const lines=st.env[id]||[k?"idle":"—"];drawScreen(R.rack.userData.screen,ROOM[id].t,lines,KCOL[ROOM[id].k]);
  const stg=STAGES.filter(s=>s.room===id).map(s=>st.rc.st[s.id]||"pending");const lit=stg.some(v=>!/^pending|^—/.test(v))||(id==="test"&&!!st.env.test);R.rack.traverse(m=>{if(m.userData.led)m.material.emissiveIntensity=lit?1.4:.2})});
 /* a step builds new meshes only under reposG (drawRepos); inside devops they stay lit */
 if(zoomRoom&&zoomRoom!=="devops")setFade(true,RG[zoomRoom].g,reposG);
 syncVis();
}
/* ---------- token moves ---------- */
let moves=[],moveT0=0,moveDur=0;
function placeParked(){Object.keys(tokObj).forEach(t=>{if(moves.find(m=>m.t===t))return;const p=tokPos(curSt,t),o=tokObj[t];if(p){o.m.visible=true;o.m.position.copy(p);o.l.element.textContent=curSt.tok[t].l}else o.m.visible=false});dirty=true}
function movePts(m){const a=m.from?anchor(m.from).add(m.off):m.start;return [a].concat(m.via.map(anchor)).concat([tokPos(curSt,m.t)||a])}
function planMoves(prev,next,step){
 moves=[];const launch={};
 Object.keys(TOKS).forEach(t=>{const spec=step.tok&&step.tok[t];const end=tokPos(next,t);if(!spec||!end)return;
  const from=spec.from||null,start=from?null:(tokPos(prev,t)||end),via=(spec.via||[]).filter(v=>OBJ[v]&&OBJ[v].root);
  if(!from&&!via.length&&start.distanceTo(end)<.01)return;
  if(from&&!(OBJ[from]&&OBJ[from].root))return;
  moves.push({t,from,start,via,label:next.tok[t].l,li:from?(launch[from]=(launch[from]||0)+1)-1:0});tokObj[t].m.visible=true});
 moves.forEach(m=>{if(m.from){const n=launch[m.from];m.off=new T.Vector3((m.li-(n-1)/2)*1.1,0,0)}tokObj[m.t].m.position.copy(movePts(m)[0])});
 moveT0=performance.now();moveDur=1100/(+speedSel.value)*Math.max(1,...moves.map(m=>m.via.length+1));
 return moves.length>0;
}
function stopMoves(){if(moves.length){moves=[];placeParked()}}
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
controls.addEventListener("start",()=>{fitName=null;camTween=null});
const lblRoot=$("labels");let dcN=0;
function declutter(){
 const items=[],els=[...lblRoot.querySelectorAll(".lbl:not(.tok),.chip")];els.forEach(el=>el.classList.remove("occ"));els.forEach(el=>{if(el.style.display==="none")return;const r=el.getBoundingClientRect();if(!r.width)return;
  const c=el.classList,pr=c.contains("on")?0:c.contains("zone")?1:c.contains("br")?2:c.contains("ag")?(showAgents?2.5:4):c.contains("chip")?5:3;items.push({el,r,pr})});
 items.sort((a,b)=>a.pr-b.pr);const kept=[];
 items.forEach(it=>{const r=it.r;if(it.pr>0&&kept.some(k=>r.left<k.right-2&&r.right>k.left+2&&r.top<k.bottom-1&&r.bottom>k.top+1))it.el.classList.add("occ");else kept.push(r)});
}

/* ---------- loop ---------- */
function resize(){const w=stage.clientWidth,h=stage.clientHeight;if(!w||!h)return;renderer.setSize(w,h,false);labelR.setSize(w,h);camera.aspect=w/h;camera.updateProjectionMatrix();if(composer)composer.setSize(w,h);dirty=true;
 if(fitName&&!zoomRoom&&!camTween)goView(fitName,0)}
new ResizeObserver(resize).observe(stage);resize();
let lastT=0,edgeT=0,dcLeft=0,perfN=0,perfSum=0,perfDone=false,perfSkip=0,prevDrew=false;
/* a hidden tab skips frames: the first interval back is no frame time */
document.addEventListener("visibilitychange",()=>{lastT=0;prevDrew=false});
function frame(now){
 requestAnimationFrame(frame);
 if(document.hidden)return;
 const t=now||0,rawDt=lastT?t-lastT:0,dt=Math.min(50,rawDt),rm=reduce(),amb=playing&&!rm;lastT=t;
 let act=dirty;dirty=false;
 if(camTween){const f=Math.min(1,(t-camTween.s)/camTween.ms),e=f<.5?4*f*f*f:1-Math.pow(-2*f+2,3)/2;camera.position.lerpVectors(camTween.p0,camTween.p1,e);controls.target.lerpVectors(camTween.t0,camTween.t1,e);if(f>=1)camTween=null;act=true}
 controls.panSpeed=T.MathUtils.clamp(42/camera.position.distanceTo(controls.target),1.4,6);
 if(controls.update())act=true;
 if(amb){BOB.forEach(o=>o.position.y=o.userData.by+Math.sin(t*.002+o.id)*.1);SPIN.forEach(o=>o.rotation.z+=.01);edgeT+=dt;act=true}
 lamp.material.emissiveIntensity=lamp.userData.blink&&amb?1+Math.sin(t*.008)*.8:1.6;
 CARDS.forEach(cd=>{const m=cardMeshes[cd.id];if(m.userData.tgt&&m.position.distanceToSquared(m.userData.tgt)>1e-5){m.position.lerp(m.userData.tgt,rm?1:.12);act=true}});
 if(moves.length){const f=Math.min(1,(t-moveT0)/moveDur),e=f<.5?2*f*f:1-Math.pow(-2*f+2,2)/2;
  moves.forEach(m=>{const pts=movePts(m),n=pts.length-1,pos=e*n,i=Math.min(n-1,Math.floor(pos)),u=pos-i;tokObj[m.t].m.position.copy(arc(pts[i],pts[i+1]).getPoint(u));tokObj[m.t].l.element.textContent=m.label});
  act=true;if(f>=1){moves=[];if(pend){applyAll(pend.st,pend.k,false);pend=null}placeParked();if(playing)schedule()}}
 const drew=act||dcLeft>0;
 if(!perfDone){if(drew&&prevDrew&&rawDt>0){if(perfSkip<30)perfSkip++;else{perfSum+=Math.min(rawDt,250);if(++perfN>=60){perfDone=true;if(perfSum/perfN>38&&!lowGPU)setLow(true,"Slow graphics detected: <b>Low GPU</b> is on (no glow, lighter shadows, native pixels). Turn it off in Display if the machine copes.")}}}prevDrew=drew}
 if(act)dcLeft=8;else if(dcLeft<=0)return;
 updateEdges(edgeT);updateRelations();
 if(fx&&composer)composer.render();else renderer.render(scene,camera);
 labelR.render(scene,camera);
 dcLeft--;if(dcLeft===0||dcN++%6===0)declutter();
}
Object.assign(X3,{setActive,buildEdges,applyWorld,planMoves,placeParked,focusOn,enterRoom,exitRoom,syncVis,setLabelOn,showRelations,clearRel,goView,stopMoves});
window.__f3={STEPS,OBJ,RG,go,enterRoom,exitRoom,onPick,stateAt,anchor,camera,controls,goView,setLow,renderAgents,beacons:()=>BEACONS.filter(b=>b.visible).length,GL:true};
boot();
})();

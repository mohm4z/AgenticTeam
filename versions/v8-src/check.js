const fs=require("fs");const src=fs.readFileSync(process.argv[2],"utf8");
const M=new Function(src+";return {KIND,AUTH,ROOMS,PEOPLE,AGENTS,INST,HATS,SKILLS,TOOLS,HOOKS,BRANCHES,BRANCHES_REMOVED,ENVS,STAGES,COLS,CARDS,TOKS,PILOT,STEPS,WHATIF,FAQ}")();
const ids=new Set(["boards","repos","ci","fac"]);M.ROOMS.forEach(r=>{if(ids.has(r.id))console.log("DUP room",r.id);ids.add(r.id)});
Object.keys(M.PEOPLE).forEach(p=>{if(ids.has(p))console.log("DUP person",p);ids.add(p)});
Object.keys(M.INST).forEach(i=>{if(ids.has(i))console.log("DUP inst",i);ids.add(i)});
const roomIds=new Set(M.ROOMS.map(r=>r.id));
Object.entries(M.PEOPLE).forEach(([p,P])=>{if(!roomIds.has(P.room))console.log("person room?",p,P.room);P.agents.forEach(a=>{if(!M.INST[a])console.log("person agent?",p,a)})});
Object.entries(M.INST).forEach(([i,I])=>{if(!M.AGENTS[I.a])console.log("inst agent?",i,I.a);if(!roomIds.has(I.room))console.log("inst room?",i,I.room);if(!M.PEOPLE[I.owner])console.log("inst owner?",i,I.owner)});
const skillSet=new Set();M.SKILLS.forEach(p=>p.s.forEach(s=>s.split(" — ")[0].split(" · ").forEach(x=>skillSet.add(x.trim().replace(/ \(.*\)$/,"")))));
Object.values(M.HATS).flat().forEach(s=>{if(!skillSet.has(s))console.log("hat skill not in packs:",s)});
const cardIds=new Set(M.CARDS.map(c=>c.id));
const bad=[];M.STEPS.forEach((s,i)=>{const k=i+1;
 s.act.forEach(a=>{if(!ids.has(a))bad.push([k,"act",a])});
 s.e.forEach(([a,b])=>{if(!ids.has(a))bad.push([k,"e",a]);if(!ids.has(b))bad.push([k,"e",b])});
 Object.entries(s.tok||{}).forEach(([t,v])=>{if(!M.TOKS[t])bad.push([k,"tok",t]);if(v&&v.at&&!ids.has(v.at))bad.push([k,"tok.at",v.at]);if(v&&v.from&&!ids.has(v.from))bad.push([k,"tok.from",v.from]);(v&&v.via||[]).forEach(x=>{if(!ids.has(x))bad.push([k,"tok.via",x])})});
 Object.keys(s.cards||{}).forEach(c=>{if(!cardIds.has(c))bad.push([k,"card",c]);if(!M.COLS.includes(s.cards[c]))bad.push([k,"col",s.cards[c]])});
 Object.keys(s.mon||{}).forEach(m=>{if(!M.PEOPLE[m])bad.push([k,"mon",m])});
 Object.entries(s.pc||{}).forEach(([n,v])=>{if(!M.PEOPLE["d"+n])bad.push([k,"pc",n]);if(v&&v.card&&!cardIds.has(v.card))bad.push([k,"pc.card",v.card])});
 Object.keys(s.env||{}).forEach(e=>{if(!roomIds.has(e))bad.push([k,"env",e])});
 (s.skills||[]).forEach(x=>{if(!skillSet.has(x))bad.push([k,"skill",x])});
 if(s.rc&&s.rc.st)Object.keys(s.rc.st).forEach(st=>{if(!M.STAGES.find(x=>x.id===st))bad.push([k,"rc.st",st])});
});
console.log("steps",M.STEPS.length,"bad refs",bad.length);bad.forEach(b=>console.log(" ",b.join(" ")));
Object.entries(M.PEOPLE).forEach(([p,P])=>P.skills.forEach(s=>{if(!skillSet.has(s))console.log("person skill not in packs:",p,s)}));
Object.entries(M.AGENTS).forEach(([a,A])=>A.skills.forEach(s=>{if(!skillSet.has(s))console.log("agent skill not in packs:",a,s)}));
// git replay sanity
const lanes={},br={};let errs=0;M.STEPS.forEach((s,i)=>(s.git||[]).forEach(g=>{const k=i+1;
 if(g.op==="branch"){if(br[g.id]&&br[g.id].open){console.log("step",k,"branch reopen while open",g.id);errs++}br[g.id]={name:g.name,open:true,pr:null,lane:g.lane};if(g.lane){if(lanes[g.lane]&&lanes[g.lane]!==g.id&&br[lanes[g.lane]]&&br[lanes[g.lane]].open){console.log("step",k,"lane busy",g.lane,lanes[g.lane],"->",g.id);errs++}lanes[g.lane]=g.id}}
 else if(g.op==="pr"){if(!br[g.id]||!br[g.id].open){console.log("step",k,"pr on closed/unknown",g.id);errs++}else br[g.id].pr=g.pr}
 else if(g.op==="merge"){if(!br[g.id]||!br[g.id].open){console.log("step",k,"merge of closed/unknown",g.id);errs++}else{if(g.id!=="main"&&!["s7","s8","r18","main"].includes(g.id)||true)br[g.id].open=false}if(g.into&&br[g.into])br[g.into].tip=g.sha}
 else if(g.op==="tag"){if(!br[g.id]){console.log("step",k,"tag on unknown",g.id);errs++}else if(br[g.id].tip&&br[g.id].tip!==g.sha){console.log("step",k,"tag off its branch tip",g.name,g.sha,"tip",br[g.id].tip);errs++}}
 else if(g.op==="carry"||g.op==="rebase"){if(!br[g.id]||!br[g.id].open){console.log("step",k,g.op,"on closed",g.id);errs++}}
 else if(g.op==="sync"){if(!br[g.id]||!br[g.id].open){console.log("step",k,"sync into closed/unknown",g.id);errs++}if(!g.pr||!g.sha||!g.into||g.from!=="main"){console.log("step",k,"sync incomplete",JSON.stringify(g));errs++}}
 else{console.log("step",k,"unknown git op",g.op);errs++}
}));console.log("git errs",errs);
const stagesSet=new Set(M.STAGES.map(s=>s.id));
fs.writeFileSync(process.argv[3],JSON.stringify(M));console.log("model.json written");

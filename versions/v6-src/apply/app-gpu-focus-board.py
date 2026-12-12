# -*- coding: utf-8 -*-
# area: app-gpu-focus-board · claims N19 R22 R24 F15 F16 F17 · app.js only
REPS = {
  "data.js": [],
  "app.js": [
    # F15 / N19(a) / R24: free every pass, not only the composer's own targets; also on a partial build
    (r'''function makeComposer(){try{const c=new X.EffectComposer(renderer);c.addPass(new X.RenderPass(scene,camera));const b=new X.UnrealBloomPass(new T.Vector2(1,1),0.3,0.5,0.93);c.addPass(b);c.addPass(new X.OutputPass());return {c,b}}catch(e){return null}}''',
     r'''/* the composer's own dispose frees only its two targets and copy pass: the bloom and output passes are freed here */
function dropComposer(c){c.passes.forEach(p=>p.dispose&&p.dispose());if(c.dispose)c.dispose()}
function makeComposer(){let c=null;try{c=new X.EffectComposer(renderer);c.addPass(new X.RenderPass(scene,camera));const b=new X.UnrealBloomPass(new T.Vector2(1,1),0.3,0.5,0.93);c.addPass(b);c.addPass(new X.OutputPass());return {c,b}}catch(e){if(c)dropComposer(c);return null}}'''),
    (r'''if(on&&composer){if(composer.dispose)composer.dispose();composer=null;bloom=null}''',
     r'''if(on&&composer){dropComposer(composer);composer=null;bloom=null}'''),
    # N19(b) / R24 / F16(1): reset the clock on a visibility change inside the 3D section (after lastT exists), count stalls capped
    (r'''let lastT=0,edgeT=0,dcLeft=0,perfN=0,perfSum=0,perfDone=false,perfSkip=0,prevActive=false;''',
     r'''let lastT=0,edgeT=0,dcLeft=0,perfN=0,perfSum=0,perfDone=false,perfSkip=0,prevActive=false;
/* a hidden tab skips frames: the first interval back is no frame time */
document.addEventListener("visibilitychange",()=>{lastT=0;prevActive=false});'''),
    (r'''if(act&&prevActive&&rawDt>0&&rawDt<250){if(perfSkip<30)perfSkip++;else{perfSum+=rawDt;''',
     r'''if(act&&prevActive&&rawDt>0){if(perfSkip<30)perfSkip++;else{perfSum+=Math.min(rawDt,250);'''),
    # N19(c) / F16(2): a step inside a room fades only what drawRepos rebuilt (reposG), not the whole scene
    (r'''function setFade(on,keepRoot){''',
     r'''function setFade(on,keepRoot,from){'''),
    (r''' scene.traverse(m=>{if(!m.isMesh&&!m.isLine&&!m.isLineSegments)return;if(m===floor||m===grid''',
     r''' (from||scene).traverse(m=>{if(!m.isMesh&&!m.isLine&&!m.isLineSegments)return;if(m===floor||m===grid'''),
    (r''' if(zoomRoom)setFade(true,RG[zoomRoom].g);''',
     r''' /* a step builds new meshes only under reposG (drawRepos); inside devops they stay lit */
 if(zoomRoom&&zoomRoom!=="devops")setFade(true,RG[zoomRoom].g,reposG);'''),
    # R22 / F16(4): a token wider than its column breaks after '/' or '-', else by characters
    (r'''function wrapLines(x,text,maxW){const words=String(text).split(" ");const out=[];let line="";words.forEach(w=>{const t=line?line+" "+w:w;if(x.measureText(t).width>maxW&&line){out.push(line);line=w}else line=t});if(line)out.push(line);return out}''',
     r'''/* a token wider than the column breaks after '/' or '-', else by characters */
function wrapLines(x,text,maxW){const out=[];let line="";const put=(p,sep)=>{const t=line?line+sep+p:p;if(x.measureText(t).width>maxW&&line){out.push(line);line=p}else line=t};
 String(text).split(" ").forEach(w=>{if(x.measureText(w).width<=maxW){put(w," ");return}w.split(/(?<=[\/-])/).flatMap(p=>x.measureText(p).width<=maxW?[p]:[...p]).forEach((p,i)=>put(p,i?"":" "))});if(line)out.push(line);return out}'''),
    # R22 / F16(4): a heading longer than two lines ends its second line with '…', never cut unmarked
    (r'''wrapLines(x,c.h,cw-26).slice(0,2).forEach(ln=>{x.fillText(ln,cx,y);y+=26});''',
     r'''const hl=wrapLines(x,c.h,cw-26);if(hl.length>2){let s=hl[1];while(s&&x.measureText(s+"…").width>cw-26)s=s.slice(0,-1);hl.length=2;hl[1]=s+"…"}hl.forEach(ln=>{x.fillText(ln,cx,y);y+=26});'''),
    # R22 / F16(3): the floor's shared column is what Developers 1-5 really share (6), not Developer 1's 12
    (r'''cols.push({h:"Developers 1–5 · shared skills",l:PEOPLE.d1.skills});''',
     r'''cols.push({h:"Developers 1–5 · shared skills",l:people.filter(p=>/^d\d+$/.test(p)).map(p=>PEOPLE[p].skills).reduce((a,b)=>a.filter(s=>b.includes(s)))});'''),
    # F17: one focus key for keepFocus and Back; the fallback is a focusable pane heading
    (r'''function keepFocus(root,fn){const a=document.activeElement;let sel=null;const inside=!!a&&a!==document.body&&root.contains(a);
 if(inside){for(const at of ["data-stage","data-card","data-go","data-step","data-w","data-act","data-room"])if(a.hasAttribute(at)){sel=`[${at}="${a.getAttribute(at)}"]`;break}if(!sel&&a.id)sel="#"+a.id}
 fn();if(!inside)return;const b=(sel&&root.querySelector(sel))||root.querySelector("[data-act],h3");if(b)b.focus({preventScroll:true})}''',
     r'''function focusKey(a){for(const at of ["data-stage","data-card","data-go","data-step","data-w","data-act","data-room"])if(a.hasAttribute(at))return `[${at}="${a.getAttribute(at)}"]`;return a.id?"#"+a.id:null}
function keepFocus(root,fn){const a=document.activeElement;const inside=!!a&&a!==document.body&&root.contains(a);const sel=inside?focusKey(a):null;
 fn();if(!inside)return;const b=(sel&&root.querySelector(sel))||root.querySelector("[data-act],h2[tabindex],h3[tabindex]");if(b)b.focus({preventScroll:true})}'''),
    (r'''boardsPane.innerHTML=`<h2>Azure Boards</h2>''',
     r'''boardsPane.innerHTML=`<h2 tabindex="-1">Azure Boards</h2>'''),
    (r''' const f=entryFocus;entryFocus=null;if(f&&f.isConnected&&f!==document.body&&f.offsetParent!==null)f.focus({preventScroll:true});else canvas.focus({preventScroll:true});''',
     r''' /* the inspector re-rendered the button that opened the room: find its successor by the same key */
 let f=entryFocus;entryFocus=null;if(f&&!f.isConnected&&f.nodeType===1){const k=focusKey(f);f=k&&document.querySelector(k)}if(f&&f.isConnected&&f!==document.body&&f.offsetParent!==null)f.focus({preventScroll:true});else canvas.focus({preventScroll:true});'''),
  ],
  "shell.html": [],
  "plan": [],
}
NOTES = [
  "F15: app.js makeComposer gains dropComposer (every pass's dispose, then the composer's); its catch frees a partly built composer; setLow calls dropComposer instead of composer.dispose().",
  "R24: same dropComposer in setLow; frame's perf sample counts Math.min(rawDt,250) instead of dropping intervals of 250 ms or more, so a machine slower than 4 fps reaches 60 samples and gets Low GPU.",
  "N19: (a) dropComposer as F15; (b) a visibilitychange listener after `let lastT` resets lastT and prevActive (not in the handler at the top, which runs before lastT exists when WebGL is missing); (c) setFade takes an optional subtree and applyWorld fades only reposG, and not at all inside devops.",
  "F16: the frame filter and the reset as N19(b); the applyWorld walk as N19(c); the floor's shared column and the board's headings and tokens as R22 (fades on room change and on new meshes were already right).",
  "R22: roomSkills shows the intersection of Developers 1-5's skills (6) under 'shared skills'; wrapLines breaks a token wider than its column after '/' or '-', else by characters; whiteboard ends a heading's second line with '…' when it needs more than two lines.",
  "F17: keepFocus's attribute list moves into focusKey; the fallback is [data-act],h2[tabindex],h3[tabindex]; the boards pane's h2 gets tabindex=-1; exitRoom re-finds a detached entry button by its focusKey before falling back to the canvas.",
]

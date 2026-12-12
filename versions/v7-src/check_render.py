import json, os, sys
from playwright.sync_api import sync_playwright

HTML = "file:///F:/ZatProj/ClaudeCode/AgenticTeam/Agentic-Factory-Live-3D.html"
OUT = r"C:\Users\Mohm4z\AppData\Local\Temp\claude\s\778423701887\scratchpad\v4\shots"
os.makedirs(OUT, exist_ok=True)
rep = {}

WALK_JS = """()=>({cap:document.getElementById('cap').innerText.slice(0,70),
 cards:document.querySelectorAll('#boardsPane .card').length,
 train:[...document.querySelectorAll('#boardsPane .train .stg button')].map(b=>b.className+':'+b.innerText.replace(/\\n/g,' ')).join(' | ').slice(0,260),
 labels:[...document.querySelectorAll('#labels .lbl')].filter(e=>e.style.display!=='none'&&!e.classList.contains('occ')).length,
 step:document.querySelector('#pStep h3')?document.querySelector('#pStep h3').innerText.slice(0,60):'NO STEP H3',
 repos:document.querySelector('#boardsPane .turn')?document.querySelector('#boardsPane .turn').innerText.slice(0,80):''})"""

with sync_playwright() as p:
    for mode in ("gl", "nogl"):
        args = ["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"] if mode == "gl" else ["--disable-webgl", "--disable-3d-apis"]
        b = p.chromium.launch(headless=True, args=args, executable_path="C:/Users/Mohm4z/AppData/Local/ms-playwright/chromium-1243/chrome-win64/chrome.exe")
        pg = b.new_page(viewport={"width": 1600, "height": 900})
        errs = []
        pg.on("console", lambda m: errs.append(m.type + ": " + m.text[:200]) if m.type in ("error", "warning") else None)
        pg.on("pageerror", lambda e: errs.append("PAGEERROR " + str(e)[:300]))
        pg.goto(HTML)
        pg.wait_for_timeout(4000)
        r = {}
        r["f3"] = pg.evaluate("()=>window.__f3?{GL:window.__f3.GL,objs:Object.keys(window.__f3.OBJ).length,steps:window.__f3.STEPS.length,noroot:Object.values(window.__f3.OBJ).filter(o=>!o.root).map(o=>o.id).slice(0,20)}:null")
        r["count"] = pg.inner_text("#count")
        r["dupIds"] = pg.evaluate("()=>{const seen={},d=[];document.querySelectorAll('[id]').forEach(e=>{if(seen[e.id])d.push(e.id);seen[e.id]=1});return d}")
        r["nogl_shown"] = pg.evaluate("()=>!!document.querySelector('.nogl')")
        r["agents_list"] = pg.evaluate("()=>{window.__f3.renderAgents();return document.querySelectorAll('#pAg [data-go]').length}")
        walk = []
        for k in range(1, 35):
            pg.evaluate("(k)=>window.__f3.go(k,false)", k)
            pg.wait_for_timeout(150)
            w = pg.evaluate(WALK_JS)
            w["k"] = k
            walk.append(w)
            if mode == "gl" and k in (10, 22, 29, 33):
                pg.screenshot(path=f"{OUT}/{mode}-step{k}.png")
        r["walk"] = walk
        r["pick"] = pg.evaluate("""()=>{const ids=['o-ba','d3','d3code','repos','tq','grc','boards','ci','fac','qa'];return ids.map(id=>{try{window.__f3.onPick(id,{focus:true});const h=document.querySelector('#pObj h3');return id+' -> '+(h?h.innerText.replace(/\\n/g,' ').slice(0,50):'NO H3')+' | selects='+document.querySelectorAll('#pObj select').length}catch(e){return id+' ERR '+e.message}})}""")
        r["whatif"] = pg.evaluate("""()=>{document.getElementById('tWhat').click();const b=document.querySelector('#pWhat [data-w="3"]');if(!b)return 'no what-if button';b.click();const j=document.querySelector('#pWhat .jump');if(!j)return 'no jump';j.click();return 'jumped to: '+document.getElementById('count').innerText+' focus='+(document.activeElement&&document.activeElement.tagName)+'/'+(document.activeElement&&document.activeElement.closest('#pStep')?'pStep':'other')}""")
        if mode == "gl":
            r["enter"] = pg.evaluate("""()=>{window.__f3.go(20,false);const n0=[...document.querySelectorAll('#labels .lbl')].filter(e=>e.style.display!=='none').length;window.__f3.enterRoom('floor');return {before:n0}}""")
            pg.wait_for_timeout(1500)
            r["enter"]["inFloor"] = pg.evaluate("()=>[...document.querySelectorAll('#labels .lbl')].filter(e=>e.style.display!=='none').length")
            r["enter"]["backShown"] = pg.evaluate("()=>!document.getElementById('backBtn').hidden")
            pg.screenshot(path=f"{OUT}/gl-floor-step20.png")
            pg.evaluate("()=>window.__f3.exitRoom(true)")
            pg.wait_for_timeout(800)
            r["enter"]["afterExit"] = pg.evaluate("()=>[...document.querySelectorAll('#labels .lbl')].filter(e=>e.style.display!=='none').length")
            pg.evaluate("()=>{window.__f3.go(29,false);window.__f3.enterRoom('devops')}")
            pg.wait_for_timeout(1800)
            pg.screenshot(path=f"{OUT}/gl-devops-step29.png")
            pg.evaluate("()=>{window.__f3.exitRoom(true);window.__f3.go(34,false);window.__f3.goView('overview',0)}")
            pg.wait_for_timeout(1800)
            pg.screenshot(path=f"{OUT}/gl-overview-step34.png")
            pg.evaluate("()=>window.__f3.enterRoom('o-ba')")
            pg.wait_for_timeout(1800)
            pg.screenshot(path=f"{OUT}/gl-analysis.png")
            pg.evaluate("()=>window.__f3.enterRoom('qa')")
            pg.wait_for_timeout(1800)
            pg.screenshot(path=f"{OUT}/gl-qa.png")
            r["low"] = pg.evaluate("()=>{window.__f3.setLow(true);return document.getElementById('lowBtn').getAttribute('aria-pressed')}")
            r["fps_hint"] = pg.evaluate("""async()=>{let n=0;const t0=performance.now();await new Promise(res=>{function f(){n++;if(performance.now()-t0>1500)res();else requestAnimationFrame(f)}requestAnimationFrame(f)});return Math.round(n/1.5)}""")
            pg.evaluate("()=>window.__f3.exitRoom&&window.__f3.exitRoom()")
            pg.wait_for_timeout(1500)
            pg.evaluate("()=>window.__f3.goView('overview',0)")
            pg.wait_for_timeout(600)
            r["agents_on"] = pg.evaluate("""async()=>{document.getElementById('agentsBtn').click();await new Promise(r=>setTimeout(r,500));return {pressed:document.getElementById('agentsBtn').getAttribute('aria-pressed'),labels:[...document.querySelectorAll('#labels .lbl.ag')].filter(e=>e.style.display!=='none').length,beacons:window.__f3.beacons?window.__f3.beacons():-1}}""")
            pg.wait_for_timeout(400)
            pg.screenshot(path=f"{OUT}/gl-agents-on.png")
        else:
            pg.screenshot(path=f"{OUT}/nogl-step34.png")
        r["scroll_ok"] = pg.evaluate("()=>document.documentElement.scrollWidth<=window.innerWidth")
        r["errors"] = errs[:40]
        rep[mode] = r
        b.close()

json.dump(rep, open(OUT + "/report.json", "w", encoding="utf-8"), indent=1)
short = {}
for m, r in rep.items():
    short[m] = {k: v for k, v in r.items() if k != "walk"}
    short[m]["walk_first3"] = r["walk"][:3]
    short[m]["walk_last2"] = r["walk"][-2:]
    short[m]["walk_cards_by_step"] = [w["cards"] for w in r["walk"]]
    short[m]["walk_labels_by_step"] = [w["labels"] for w in r["walk"]]
print(json.dumps(short, indent=1, ensure_ascii=False)[:9000])
print("PNG files:", sorted(f for f in os.listdir(OUT) if f.endswith(".png")))

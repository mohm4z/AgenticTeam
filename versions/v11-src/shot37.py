from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b = p.chromium.launch(headless=True, executable_path="C:/Users/Mohm4z/AppData/Local/ms-playwright/chromium-1243/chrome-win64/chrome.exe")
    for w, h in [(1366, 900), (412, 915)]:
        pg = b.new_page(viewport={"width": w, "height": h})
        errs = []
        pg.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
        pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.goto("file:///F:/ZatProj/ClaudeCode/AgenticTeam/Agentic-Factory-Plan.html#rules")
        pg.wait_for_timeout(800)
        if w == 1366:
            el = pg.locator("h3", has_text="Every rule id and its holder"); el.scroll_into_view_if_needed()
            pg.screenshot(path=r"C:\Users\Mohm4z\AppData\Local\Temp\claude\s\778423701887\scratchpad\v12\plan-rules.png")
        sw = pg.evaluate("document.documentElement.scrollWidth"); iw = pg.evaluate("window.innerWidth")
        pres = pg.evaluate("[...document.querySelectorAll('pre')].filter(e=>e.scrollWidth>e.clientWidth+1).map(e=>[e.textContent.slice(0,30),e.scrollWidth,e.clientWidth])")
        print(w, "console errors", len(errs), errs[:2], "scrollWidth", sw, "innerWidth", iw, "pre overflowing", pres)
        pg.close()
    b.close()

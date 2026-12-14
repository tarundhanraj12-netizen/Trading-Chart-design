import asyncio
from playwright.async_api import async_playwright
async def m():
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path="/usr/bin/google-chrome",args=["--no-sandbox"]);pg=await b.new_page(viewport={"width":1400,"height":900})
    errs=[];pg.on("pageerror",lambda e:errs.append(str(e)))
    await pg.add_init_script("if(!sessionStorage.getItem('i')){sessionStorage.setItem('i',1);localStorage.setItem('sfpView','plan');localStorage.removeItem('sfpNavC');localStorage.removeItem('sfpSideCal')}")
    await pg.goto("http://127.0.0.1:8765/");await pg.wait_for_timeout(7000)
    await pg.screenshot(path="/tmp/t/ux/tabs-week-expanded.png")
    await pg.click('[data-act="navc"]');await pg.wait_for_timeout(800)
    out=[]
    for v in ["Week","Charts","Calendar","Studies","Chart","Chart desk","Journal","Review","Insights"]:
      await pg.click(f'.nav button[title="{v}"]');await pg.wait_for_timeout(2500)
      out.append((v,await pg.evaluate("__T.S.view"),await pg.evaluate("Math.round(document.getElementById('side').getBoundingClientRect().width)"),await pg.evaluate("document.getElementById('shell').classList.contains('navc')")))
      if v in ("Week","Chart desk","Journal"):await pg.screenshot(path=f"/tmp/t/ux/tabs-{v.replace(' ','-').lower()}-collapsed.png")
    print("collapsed nav on every tab [tab, view, nav width px, collapsed]:",out)
    await pg.reload();await pg.wait_for_timeout(7000);print("collapsed state kept after reload:",await pg.evaluate("document.getElementById('shell').classList.contains('navc')"))
    await pg.click('[data-act="navc"]');await pg.wait_for_timeout(800);print("expand again: nav width",await pg.evaluate("Math.round(document.getElementById('side').getBoundingClientRect().width)"))
    await pg.click('.nav button[title="Week"]');await pg.wait_for_timeout(2000);print("Week tab: calendar shown openly (not folded):",await pg.evaluate("!!document.querySelector('#side .cal')&&!document.querySelector('#side .sidecal')"))
    await pg.click('.nav button[title="Chart"]');await pg.wait_for_timeout(2500);print("Chart tab: calendar folded by default:",await pg.evaluate("!!document.querySelector('#side .sidecal')&&!document.querySelector('#side .sidecal').open"))
    await pg.click('#side .sidecal summary');await pg.wait_for_timeout(400);await pg.reload();await pg.wait_for_timeout(7000);print("opened fold remembered after reload:",await pg.evaluate("document.querySelector('#side .sidecal').open"))
    await pg.click('#side .sidecal summary')
    print("page errors:",errs[:3]);await b.close()
asyncio.run(m())

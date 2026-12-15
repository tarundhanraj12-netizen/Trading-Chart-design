"""Viewport = 28 px Mac drag strip (the test build runs in the .desk shell) + the 1440x900 / 1920x1080 app area; rect tops are relative to the top bar top.
M5 V + Focus check. usage: layout.py <tag> [panels=1]. Measures region boxes in the app at 1440x900 and 1920x1080 (US500 m15),
the plot via LWC paneSize (excluding scales), then Focus on/off: layout boxes + visible logical range + price range must be identical.
Test home only (fake HOME, server on 8765 started by srv.sh). out/m5/layout_<tag>.json + png"""
import asyncio,json,sys
from playwright.async_api import async_playwright
TAG=sys.argv[1];OUT="<home>/development/market-desk-work/harness/out/m5"
CHROME="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
REG={"topbar":".mdtop","left":".side","toolbar":".extb","rail":".exrail","chartcard":".exbox","right":".exside","bottom":".exbp"}
JS="""(()=>{const o={};const DY=document.querySelector('.mdtop').getBoundingClientRect().top;o.dragstrip=DY;for(const [k,s] of Object.entries(%s)){const e=document.querySelector(s);if(!e||e.offsetParent===null&&getComputedStyle(e).position!=='fixed'){o[k]=null;continue}const r=e.getBoundingClientRect();o[k]=[+r.left.toFixed(2),+(r.top-DY).toFixed(2),+r.width.toFixed(2),+r.height.toFixed(2)]}
 const E=__T.EX;let p=null;try{p=E.chart.paneSize();o.plot=[p.width,p.height]}catch(e){o.plot=null}
 const r=E.chart.timeScale().getVisibleLogicalRange();o.range=r?[r.from,r.to]:null;
 const sr=E.series.coordinateToPrice(0),sl=E.series.coordinateToPrice(p?p.height-1:0);o.prices=[sr,sl];o.focus=!!__T.S.exFocus;o.ew=[E.w,E.h];return o})()"""%json.dumps(REG)
async def main():
    async with async_playwright() as p:
        br=await p.chromium.launch(executable_path=CHROME);res={"tag":TAG}
        for W,H in [(1440,928),(1920,1108)]:
            pg=await br.new_page(viewport={"width":W,"height":H});errs=[];pg.on("pageerror",lambda e:errs.append(str(e)[:200]))
            await pg.add_init_script("localStorage.setItem('sfpView','exec');localStorage.setItem('sfpExSym','US500');localStorage.setItem('sfpExTf','m15');localStorage.setItem('sfpExSide','1')")
            await pg.goto("http://127.0.0.1:8765/");await pg.wait_for_timeout(7000)
            a=await pg.evaluate(JS);res[f"{W}_open"]=a
            await pg.screenshot(path=f"{OUT}/chart_{TAG}_{W}.png")
            if W==1440:
                # Focus: enter and leave (key f, as e2e does), twice, also via the button
                await pg.keyboard.press("f");await pg.wait_for_timeout(1200);res["1440_focus_on"]=await pg.evaluate(JS)
                await pg.screenshot(path=f"{OUT}/focus_{TAG}_{W}.png")
                await pg.keyboard.press("f");await pg.wait_for_timeout(1200);b=await pg.evaluate(JS);res["1440_after_focus"]=b
                await pg.click('[data-act="exfocus"]');await pg.wait_for_timeout(1200);await pg.click('.exw2.focus',position={"x":5,"y":5}) if False else None
                await pg.keyboard.press("Escape");await pg.wait_for_timeout(1200);c=await pg.evaluate(JS);res["1440_after_focus_button_esc"]=c
                same=lambda x,y:all(x[k]==y[k] for k in list(REG)+["plot","range","prices","ew"])
                res["focus_layout_range_identical"]=same(a,b) and same(a,c)
                res["focus_diff"]={k:[a[k],b[k],c[k]] for k in list(REG)+["plot","range","prices","ew"] if not (a[k]==b[k]==c[k])}
            res[f"{W}_errors"]=errs;await pg.close()
        json.dump(res,open(f"{OUT}/layout_{TAG}.json","w"),indent=1);print(json.dumps(res,indent=1));await br.close()
asyncio.run(main())

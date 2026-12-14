import asyncio,json
from playwright.async_api import async_playwright
ALIGN="""(()=>{const E=__T.EX,H=__T.DRW.hosts.ex,se=E.series;let worst=0,n=0;
 for(const d of Object.values(__T.DK.drw)){if(d.sym!==E.sym||d.type!=='hline')continue;const el=H.svg.querySelector('[data-did="'+d.id+'"][y1]');if(!el)continue;const y=se.priceToCoordinate(d.p);if(y==null)continue;worst=Math.max(worst,Math.abs(+el.getAttribute('y1')-y));n++}
 const o1=document.querySelector('.exov').innerHTML;__T.F.exOverlay(true);const o2=document.querySelector('.exov').innerHTML;
 const d1=H.svg.innerHTML;__T.DRW.hosts.ex&&window.__drwR&&0;return {hlines:n,hlineMaxPxOff:+worst.toFixed(2),overlayUpToDate:o1===o2,overlayShapes:document.querySelector('.exov').children.length}})()"""
RNG="""(()=>{const E=__T.EX;return [E.series.coordinateToPrice(0),E.series.coordinateToPrice(E.chart.paneSize().height-1)].map(v=>+(+v).toFixed(3))})()"""
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path="/usr/bin/google-chrome",args=["--no-sandbox"]);pg=await b.new_page(viewport={"width":1500,"height":950})
        errs=[];pg.on("pageerror",lambda e:errs.append(str(e)))
        await pg.add_init_script("if(!sessionStorage.getItem('x')){sessionStorage.setItem('x',1);localStorage.setItem('sfpView','exec');localStorage.removeItem('sfpExSide');localStorage.removeItem('sfpExPs');localStorage.setItem('sfpExSym','EURUSD');localStorage.setItem('sfpExTf','m15')}")
        await pg.goto("http://127.0.0.1:8765/");await pg.wait_for_timeout(8000)
        await pg.select_option("[data-exsel]","EURUSD");await pg.wait_for_timeout(2500)
        lab=lambda:pg.evaluate("[document.querySelector('.exscb').textContent.trim(),document.querySelector('.expsb').textContent,__T.EX.chart.priceScale('right').options().autoScale]")
        R={}
        R["1 start"]=[await lab(),await pg.evaluate(RNG),await pg.evaluate(ALIGN)]
        async def mode(a):
            await pg.click('[data-act="exsc"]');await pg.wait_for_timeout(300);await pg.click(f'[data-exps="{a}"]');await pg.wait_for_timeout(900)
        for a,nm in [("vis","2 fit visible"),("week","3 fit week"),("day","4 fit trading day")]:
            await mode(a)
            fit=await pg.evaluate("""(()=>{const E=__T.EX,r=E.chart.timeScale().getVisibleLogicalRange(),b=E.bars,i0=Math.max(0,Math.ceil(r.from)),i1=Math.min(b.length-1,Math.floor(r.to));let lo=1e18,hi=-1e18;for(let i=i0;i<=i1;i++){lo=Math.min(lo,b[i].low);hi=Math.max(hi,b[i].high)}const yh=E.series.priceToCoordinate(hi),yl=E.series.priceToCoordinate(lo);return {bars:i1-i0+1,firstBar:new Date(b[i0].time*1000).toISOString().slice(0,16),lastBar:new Date(b[i1].time*1000).toISOString().slice(0,16),highY:Math.round(yh),lowY:Math.round(yl),paneH:E.h,allCandlesInside:yh>=0&&yl<=E.h}})()""")
            R[nm]=[await lab(),fit,await pg.evaluate(ALIGN)]
            await pg.screenshot(path=f"/tmp/t/s1/S2_{a}.png")
        await mode("auto");await pg.wait_for_timeout(500);R["5 back to auto"]=[await lab(),await pg.evaluate(ALIGN)]
        # manual by dragging the price axis
        box=await pg.evaluate("(r=>[r.left,r.top,r.width,r.height])(__T.EX.box.getBoundingClientRect())")
        x=box[0]+box[2]-30;y=box[1]+box[3]*0.45
        await pg.mouse.move(x,y);await pg.mouse.down();await pg.mouse.move(x,y+60,steps=8);await pg.mouse.move(x,y+140,steps=8);await pg.mouse.up();await pg.wait_for_timeout(600)
        m1=await pg.evaluate(RNG);R["6 manual (axis drag)"]=[await lab(),m1,await pg.evaluate(ALIGN)]
        await pg.screenshot(path="/tmp/t/s1/S2_manual.png")
        await pg.wait_for_timeout(6000);R["7 after 6 s of live prices"]=[await pg.evaluate(RNG),await pg.evaluate("__T.LV.on"),await pg.evaluate(ALIGN)]
        await pg.click('[data-extf="h1"]');await pg.wait_for_timeout(1500);R["8 on 1H (own scale)"]=[await lab()]
        await pg.click('[data-extf="m15"]');await pg.wait_for_timeout(1500);R["9 back on 15m"]=[await lab(),await pg.evaluate(RNG),await pg.evaluate(ALIGN)]
        await pg.click('[data-exsym="US100"]') if await pg.locator('[data-exsym="US100"]').count() else None;await pg.wait_for_timeout(2000)
        await pg.select_option("[data-exsel]","EURUSD");await pg.wait_for_timeout(2500);R["10 other asset and back"]=[await lab(),await pg.evaluate(RNG)]
        await pg.click('[data-act="exfocus"]');await pg.wait_for_timeout(1000);R["11 in Focus"]=[await pg.evaluate(RNG)]
        await pg.keyboard.press("Escape");await pg.wait_for_timeout(1000);R["12 Focus off"]=[await lab(),await pg.evaluate(RNG),await pg.evaluate(ALIGN)]
        await pg.reload();await pg.wait_for_timeout(9000);R["13 after reload"]=[await lab(),await pg.evaluate(RNG),await pg.evaluate(ALIGN)]
        await pg.click('.expsb');await pg.wait_for_timeout(800);R["14 pill -> Auto"]=[await lab(),await pg.evaluate(RNG)]
        await pg.mouse.move(x,y);await pg.mouse.down();await pg.mouse.move(x,y+120,steps=10);await pg.mouse.up();await pg.wait_for_timeout(500)
        await pg.mouse.dblclick(x,y);await pg.wait_for_timeout(800);R["15 axis double-click -> Auto"]=[await lab()]
        await pg.evaluate("__T.EX.chart.timeScale().scrollToPosition(-200,false)");await mode("vis")
        await pg.keyboard.press("Alt+r");await pg.wait_for_timeout(800)
        R["16 Alt+R reset"]=[await lab(),await pg.evaluate("(r=>[Math.round(r.from),Math.round(r.to),__T.EX.bars.length])(__T.EX.chart.timeScale().getVisibleLogicalRange())")]
        R["errors"]=errs[:5]
        for k,v in R.items():print(k,"=>",json.dumps(v))
        await b.close()
asyncio.run(main())

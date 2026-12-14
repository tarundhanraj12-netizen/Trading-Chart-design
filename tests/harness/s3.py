import asyncio,json
from playwright.async_api import async_playwright
SPAN="""(k=>{const E=__T.EX,b=E.bars,sp=__T.F.exPsSpan(k);if(!sp)return null;const [i0,i1]=sp;let lo=1e18,hi=-1e18;for(let i=i0;i<=i1;i++){lo=Math.min(lo,b[i].low);hi=Math.max(hi,b[i].high)}const yh=E.series.priceToCoordinate(hi),yl=E.series.priceToCoordinate(lo),r=E.chart.timeScale().getVisibleLogicalRange();
 return {from:new Date(b[i0].time*1000).toISOString().slice(0,16).replace('T',' '),to:new Date(b[i1].time*1000).toISOString().slice(0,16).replace('T',' '),bars:i1-i0+1,candlesInsidePane:yh>=0&&yl<=E.chart.paneSize().height,allInView:r.from<=i0&&r.to>=i1,label:document.querySelector('.exscb').textContent.trim()}})"""
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path="/usr/bin/google-chrome",args=["--no-sandbox"]);pg=await b.new_page(viewport={"width":1500,"height":950})
        errs=[];pg.on("pageerror",lambda e:errs.append(str(e)))
        await pg.add_init_script("localStorage.setItem('sfpView','exec');localStorage.removeItem('sfpExSide');localStorage.removeItem('sfpExPs')")
        await pg.goto("http://127.0.0.1:8765/");await pg.wait_for_timeout(8000)
        for sym in ["US500","EURUSD"]:
            await pg.select_option("[data-exsel]",sym);await pg.wait_for_timeout(2500)
            for a in ["day","lon","ny"]:
                await pg.evaluate("(()=>{const E=__T.EX,b=E.bars;let i=b.findIndex(x=>new Date(x.time*1000).toISOString().startsWith('2026-12-10T12:00'));E.chart.timeScale().setVisibleLogicalRange({from:i-60,to:i+60})})()");await pg.wait_for_timeout(400)
                await pg.click('[data-act="exsc"]');await pg.wait_for_timeout(300)
                if a=="day" and sym=="US500":await pg.screenshot(path="/tmp/t/s1/11 Scale menu with sessions.png")
                await pg.click(f'[data-exps="{a}"]');await pg.wait_for_timeout(900)
                print(sym,a,"=>",json.dumps(await pg.evaluate(SPAN+"('"+a+"')")))
                if sym=="US500":await pg.screenshot(path=f"/tmp/t/s1/12 Fit {a}.png")
            await pg.click('.expsb');await pg.wait_for_timeout(300)
        await pg.click('[data-extf="h4"]');await pg.wait_for_timeout(1500);await pg.click('[data-act="exsc"]');await pg.wait_for_timeout(300)
        print("4H menu items =>",await pg.evaluate("[...document.querySelectorAll('[data-exps]')].map(b=>b.dataset.exps)"))
        print("errors =>",errs[:4]);await b.close()
asyncio.run(main())

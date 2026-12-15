import asyncio,json
from playwright.async_api import async_playwright
SPAN="""(k=>{const E=__T.EX,b=E.bars,[i0,i1]=__T.F.exPsSpan(k);let lo=1e18,hi=-1e18;for(let i=i0;i<=i1;i++){lo=Math.min(lo,b[i].low);hi=Math.max(hi,b[i].high)}const yh=E.series.priceToCoordinate(hi),yl=E.series.priceToCoordinate(lo),r=E.chart.timeScale().getVisibleLogicalRange();
 return {from:new Date(b[i0].time*1000).toISOString().slice(0,16),to:new Date(b[i1].time*1000).toISOString().slice(0,16),bars:i1-i0+1,highY:Math.round(yh),lowY:Math.round(yl),paneH:E.h,candlesInsidePane:yh>=0&&yl<=E.h,allInView:r.from<=i0&&r.to>=i1}})"""
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome");pg=await b.new_page(viewport={"width":1500,"height":950})
        errs=[];pg.on("pageerror",lambda e:errs.append(str(e)))
        await pg.add_init_script("localStorage.setItem('sfpView','exec');localStorage.setItem('sfpExSide','');localStorage.removeItem('sfpExPs')")
        await pg.goto("http://127.0.0.1:8765/");await pg.wait_for_timeout(8000)
        await pg.select_option("[data-exsel]","US500");await pg.wait_for_timeout(2500)
        # put the right edge on Thursday 10 Dec 12:00 ET
        await pg.evaluate("(()=>{const E=__T.EX,b=E.bars;let i=b.findIndex(x=>new Date(x.time*1000).toISOString().startsWith('2026-12-10T12:00'));E.chart.timeScale().setVisibleLogicalRange({from:i-60,to:i})})()");await pg.wait_for_timeout(600)
        for a in ["week","day"]:
            await pg.click('[data-act="exsc"]');await pg.wait_for_timeout(300);await pg.click(f'[data-exps="{a}"]');await pg.wait_for_timeout(900)
            print("fit",a,"=>",json.dumps(await pg.evaluate(SPAN+"('"+a+"')")))
            await pg.screenshot(path=f"<home>/development/market-desk-work/harness/out/old/s1/S2_{a}.png")
            if a=="week":await pg.evaluate("(()=>{const E=__T.EX,b=E.bars;let i=b.findIndex(x=>new Date(x.time*1000).toISOString().startsWith('2026-12-10T12:00'));E.chart.timeScale().setVisibleLogicalRange({from:i-60,to:i})})()");await pg.wait_for_timeout(500)
        # focus restore with sidebar open, a section closed, manual scale
        await pg.click('[data-act="exside"]');await pg.wait_for_timeout(1200)
        await pg.click('[data-exsec="ba"] summary');await pg.wait_for_timeout(300)
        snap="""(()=>{const E=__T.EX,r=E.chart.timeScale().getVisibleLogicalRange();return JSON.stringify({sym:E.sym,tf:E.tf,side:!!document.querySelector('.exside'),secs:[...document.querySelectorAll('[data-exsec]')].map(d=>d.dataset.exsec+':'+d.open),from:+r.from.toFixed(2),to:+r.to.toFixed(2),top:+E.series.coordinateToPrice(0).toFixed(2),bottom:+E.series.coordinateToPrice(E.chart.paneSize().height-1).toFixed(2),chartW:E.box.clientWidth,chartH:E.box.clientHeight,scale:document.querySelector('.exscb').textContent.trim(),drawings:__T.DRW.hosts.ex.svg.children.length})})()"""
        before=await pg.evaluate(snap)
        await pg.keyboard.press("f");await pg.wait_for_timeout(1000);mid=await pg.evaluate(snap)
        await pg.keyboard.press("f");await pg.wait_for_timeout(1200);after=await pg.evaluate(snap)
        print("focus before =>",before);print("focus during =>",mid);print("focus after  =>",after);print("focus restores exactly =>",before==after)
        await pg.screenshot(path="<home>/development/market-desk-work/harness/out/old/s1/S2_after_focus.png")
        # fibs: not in Layers; More menu with confirm
        await pg.click('[data-act="exlay"]');await pg.wait_for_timeout(300);print("fib item in Layers =>",await pg.locator('.exlayp [data-act="exfibclr"]').count());await pg.keyboard.press("Escape");await pg.wait_for_timeout(300)
        nf="Object.values(__T.DK.drw).filter(d=>d.sym===__T.EX.sym&&d.type==='fib').length"
        if not await pg.evaluate(nf):
            await pg.keyboard.press("Alt+f");box=await pg.evaluate("(r=>[r.left,r.top])(__T.EX.box.getBoundingClientRect())");await pg.mouse.click(box[0]+400,box[1]+300);await pg.mouse.click(box[0]+600,box[1]+500);await pg.wait_for_timeout(500)
        n0=await pg.evaluate(nf)
        await pg.click('[data-act="exmore"]');await pg.wait_for_timeout(300);await pg.screenshot(path="<home>/development/market-desk-work/harness/out/old/s1/S2_more.png");await pg.click('[data-act="exfibclr"]');await pg.wait_for_timeout(400)
        dlg=await pg.evaluate("(document.querySelector('.drwdlg:not([hidden]),[class*=dlg]:not([hidden])')||{}).innerText||''");await pg.screenshot(path="<home>/development/market-desk-work/harness/out/old/s1/S2_fibconfirm.png")
        await pg.click('[data-dq="no"]');await pg.wait_for_timeout(300);n1=await pg.evaluate(nf)
        await pg.click('[data-act="exmore"]');await pg.wait_for_timeout(300);await pg.click('[data-act="exfibclr"]');await pg.wait_for_timeout(300);await pg.click('[data-dq="yes"]');await pg.wait_for_timeout(300);n2=await pg.evaluate(nf)
        await pg.keyboard.press("Meta+z");await pg.wait_for_timeout(500);n3=await pg.evaluate(nf)
        print("fibs: before / after Cancel / after Remove / after undo =>",[n0,n1,n2,n3],"| dialog:",dlg.replace("\n"," / ")[:120])
        # room for future buttons
        for w in [1500,1280]:
            await pg.set_viewport_size({"width":w,"height":900});await pg.wait_for_timeout(500)
            h0=await pg.evaluate("document.querySelector('.extb').getBoundingClientRect().height")
            await pg.evaluate("document.querySelector('.exslots').innerHTML=['Compare','Memory','● Live'].map(t=>'<button class=\"exb\">'+t+'</button>').join('')")
            h1=await pg.evaluate("document.querySelector('.extb').getBoundingClientRect().height")
            if w==1280:await pg.screenshot(path="<home>/development/market-desk-work/harness/out/old/s1/S2_slots_1280.png")
            await pg.evaluate("document.querySelector('.exslots').innerHTML=''")
            print(f"toolbar at {w}px: now / with 3 future buttons =>",h0,h1)
        print("errors =>",errs[:5]);await b.close()
asyncio.run(main())

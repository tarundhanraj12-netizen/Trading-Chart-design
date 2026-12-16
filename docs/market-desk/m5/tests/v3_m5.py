import asyncio,json,subprocess
from playwright.async_api import async_playwright
class PD(dict):
    def __setitem__(s,k,v):print(k,'=>',v,flush=True);super().__setitem__(k,v)
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome");pg=await b.new_page(viewport={"width":1500,"height":950})
        errs=[];pg.on("pageerror",lambda e:errs.append(str(e)))
        await pg.add_init_script("localStorage.setItem('sfpView','exec');localStorage.setItem('sfpExSide','');localStorage.removeItem('sfpExPs');localStorage.setItem('sfpExSym','GBPUSD');localStorage.setItem('sfpExTf','h1')")
        async def load():
            await pg.goto("http://127.0.0.1:8765/");await pg.wait_for_timeout(8000);await pg.select_option("[data-exsel]","GBPUSD");await pg.wait_for_timeout(2500)
            await pg.evaluate("__T.EX.chart.timeScale().setVisibleLogicalRange({from:__T.EX.bars.length-230,to:__T.EX.bars.length-5})");await pg.wait_for_timeout(800)
        await load();R=PD()
        box=await pg.evaluate("(r=>[r.left,r.top,r.width,r.height])(__T.EX.box.getBoundingClientRect())")
        async def tool(t):
            await pg.keyboard.press("Escape")
            if await pg.locator('.exrail [data-dr="%s"]'%t).count():await pg.click('.exrail [data-dr="%s"]'%t)
            else:
                await pg.click('.exrail [data-drg="rect"]') if t=="rect" else None;await pg.wait_for_timeout(150);await pg.click('.exrail .dfly button[data-dr="%s"]'%t)
            await pg.wait_for_timeout(150)
        async def rect(x1,y1,x2,y2):
            await tool("rect");await pg.mouse.move(box[0]+x1,box[1]+y1);await pg.mouse.down();await pg.mouse.move(box[0]+x2,box[1]+y2,steps=8);await pg.mouse.up();await pg.wait_for_timeout(600)
            return await pg.evaluate("__T.DRW.hosts.ex.sel")
        async def openop():
            if not await pg.locator('.exbox .drwop').count():await pg.click('.exbox .drwbar [data-dbo]');await pg.wait_for_timeout(250)
        async def slide(k,v):
            await pg.evaluate("(([k,v])=>{const i=document.querySelector('.exbox .drwop [data-dbr=\"'+k+'\"]');i.value=v;i.dispatchEvent(new Event('input',{bubbles:true}));i.dispatchEvent(new Event('change',{bubbles:true}))})(%s)"%json.dumps([k,v]));await pg.wait_for_timeout(500)
        get=lambda i:pg.evaluate("(d=>d?[d.lo===undefined?'none':d.lo,d.fo===undefined?'none':d.fo]:null)(__T.DK.drw['%s'])"%i)
        svg=lambda i:pg.evaluate("(id=>{const e=__T.DRW.hosts.ex.svg.querySelector('[data-did=\"'+id+'\"].fill');const g=e&&e.closest('g');return e?(g?'g '+g.getAttribute('stroke-opacity')+'/'+g.getAttribute('fill-opacity'):'no group')+' fill '+e.getAttribute('fill-opacity'):null})('%s')"%i)
        A=await rect(500,150,620,260);await openop();await slide("lo",50);await slide("fo",50)
        C=await rect(700,150,820,260)
        Bd=await rect(900,150,1020,260);await openop();await slide("lo",20);await slide("fo",90)
        svgC0=await svg(C)
        await pg.click('.exbox .drwop [data-dbod]');await pg.wait_for_timeout(1000)
        R["2. default saved (settings/chart)"]=await pg.evaluate("JSON.stringify(__T.CHS)")
        R["2. A explicit 50/50 after default change: stored / drawn"]=[await get(A),await svg(A)]
        R["2. C no fields after default change: stored / drawn same as before"]=[await get(C),await svg(C)==svgC0,await svg(C)]
        D=await rect(500,300,620,400);R["2. new D gets the default"]=await get(D)
        await openop();await pg.click('.exbox .drwop [data-dbos]');await pg.wait_for_timeout(1000)
        R["3. after clearing the default: settings / A / B / D"]=[await pg.evaluate("JSON.stringify(__T.CHS)"),await get(A),await get(Bd),await get(D)]
        await load();R["3. after reload: A / B / C / D"]=[await get(A),await get(Bd),await get(C),await get(D)]
        # 1. text floor
        T=await pg.evaluate("Object.values(__T.DK.drw).find(d=>d.sym==='US500'&&d.type==='text')")
        await pg.keyboard.press("Escape");await tool("text");await pg.mouse.click(box[0]+700,box[1]+330);await pg.wait_for_timeout(500);Tid=await pg.evaluate("__T.DRW.hosts.ex.sel")
        await pg.keyboard.press("Escape");await pg.wait_for_timeout(200)
        # write lo .1 into the stored doc via the server API, as a hand-edited or imported value
        await pg.evaluate("(async id=>{const d=Object.assign({},__T.DK.drw[id],{lo:.1,fo:.4});delete d.id;await fetch('/api/set',{method:'POST',headers:{'Content-Type':'application/json','X-SFP':'1'},body:JSON.stringify({path:'drawings/'+id,data:d})})})('%s')"%Tid)
        await load();print("T stored",await get(Tid),await pg.evaluate("JSON.stringify(__T.DK.drw['%s'])"%Tid))
        R["1. text with stored lo .1: stored / drawn text opacity / box fill"]=[await get(Tid),await pg.evaluate("(id=>{const s=__T.DRW.hosts.ex.svg,e=s.querySelector('[data-did=\"'+id+'\"]'),g=e.closest('g'),t=g.querySelector('text'),bx=g.querySelector('rect:not(.fill)');return [g.getAttribute('stroke-opacity'),t.getAttribute('fill-opacity'),bx&&bx.getAttribute('fill-opacity')]})('%s')"%Tid)]
        # open its popover: shows 30%, and nothing is written
        h0=await pg.evaluate("__T.DK.hist.length")
        bb=await pg.evaluate("(id=>{const r=__T.DRW.hosts.ex.svg.querySelector('[data-did=\"'+id+'\"].fill').getBoundingClientRect();return [r.left+r.width/2,r.top+r.height/2]})('%s')"%Tid)
        await pg.mouse.click(*bb);await pg.wait_for_timeout(300);await openop()
        R["1. popover shows / undo entries / stored after opening"]=[await pg.evaluate("document.querySelector('.exbox .drwop [data-dbr=\"lo\"]').value"),await pg.evaluate("__T.DK.hist.length")-h0,await get(Tid)]
        await pg.screenshot(path="<home>/development/market-desk-work/harness/out/old/s1/V Text minimum + controls.png")
        json.dump({"A":A,"B":Bd,"C":C,"D":D,"T":Tid},open("<home>/development/market-desk-work/harness/out/old/v3ids.json","w"))
        R["errors"]=errs[:4];await b.close()
asyncio.run(main())

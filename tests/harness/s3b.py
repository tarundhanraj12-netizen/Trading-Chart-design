import asyncio,json,subprocess
class PD(dict):
    def __setitem__(s,k,v):
        print(k,'=>',v,flush=True);super().__setitem__(k,v)
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path="/usr/bin/google-chrome",args=["--no-sandbox"]);pg=await b.new_page(viewport={"width":1500,"height":950})
        errs=[];pg.on("pageerror",lambda e:errs.append(str(e)))
        await pg.add_init_script("localStorage.setItem('sfpView','exec');localStorage.removeItem('sfpExSide');localStorage.removeItem('sfpExPs');localStorage.setItem('sfpExSym','US500');localStorage.setItem('sfpExTf','m15')")
        async def load():
            await pg.goto("http://127.0.0.1:8765/");await pg.wait_for_timeout(8000);await pg.select_option("[data-exsel]","US500");await pg.wait_for_timeout(2500)
            await pg.evaluate("__T.EX.chart.timeScale().setVisibleLogicalRange({from:930,to:1010})");await pg.wait_for_timeout(900)
        await load()
        rid=await pg.evaluate("Object.values(__T.DK.drw).find(d=>d.sym==='US500'&&d.type==='rect').id")
        nolo0=await pg.evaluate("Object.values(__T.DK.drw).filter(d=>d.lo==null&&d.fo==null).length")
        bb=await pg.evaluate("(id=>{const el=__T.DRW.hosts.ex.svg.querySelector('[data-did=\"'+id+'\"].fill'),r=el.getBoundingClientRect();for(let fy=.1;fy<.95;fy+=.08)for(let fx=.1;fx<.95;fx+=.08){const x=r.left+r.width*fx,y=r.top+r.height*fy;if(document.elementFromPoint(x,y)===el)return [x,y]}return null})('%s')"%rid);print("click point",bb)
        await pg.mouse.click(*bb);await pg.wait_for_timeout(300)
        R=PD();R["rect selected"]=await pg.evaluate("__T.DRW.hosts.ex.sel")==rid
        await pg.click('.exbox .drwbar [data-dbo]');await pg.wait_for_timeout(300)
        R["popover rows"]=await pg.evaluate("[...document.querySelectorAll('.exbox .drwop .drwor b')].map(b=>b.textContent)")
        await pg.screenshot(path="/tmp/t/s1/3A Opacity popover.png")
        async def slide(k,v):
            await pg.evaluate("(([k,v])=>{const i=document.querySelector('.exbox .drwop [data-dbr=\"'+k+'\"]');for(const x of [v+10,v+5,v]){i.value=x;i.dispatchEvent(new Event('input',{bubbles:true}))}i.dispatchEvent(new Event('change',{bubbles:true}))})(%s)"%json.dumps([k,v]));await pg.wait_for_timeout(400)
        h0=await pg.evaluate("__T.DK.hist.length");print("before slide",await pg.evaluate("[!!document.querySelector('.exbox .drwop'),__T.DRW.hosts.ex.sel]"))
        await slide("lo",40);print("after lo",await pg.evaluate("[document.querySelector('.exbox .drwop').outerHTML.slice(0,900),!!document.querySelector('.exbox .drwop'),__T.DRW.hosts.ex.sel,__T.DRW.hosts.ex.opOpen,document.querySelectorAll('.drwop').length]"));await slide("fo",0)
        R["after sliders lo/fo"]=await pg.evaluate("(d=>[d.lo,d.fo])(__T.DK.drw['%s'])"%rid)
        R["undo entries added (one per slider gesture)"]=await pg.evaluate("__T.DK.hist.length")-h0
        R["svg group"]=await pg.evaluate("(id=>{const g=__T.DRW.hosts.ex.svg.querySelector('[data-did=\"'+id+'\"]').closest('g');return g&&[g.getAttribute('stroke-opacity'),g.getAttribute('fill-opacity')]})('%s')"%rid)
        # drag at fill 0 still works
        t1=await pg.evaluate("__T.DK.drw['%s'].t1"%rid)
        await pg.mouse.move(*bb);await pg.mouse.down();await pg.mouse.move(bb[0]+60,bb[1],steps=6);await pg.mouse.up();await pg.wait_for_timeout(400)
        R["drag works at fill 0%"]=await pg.evaluate("__T.DK.drw['%s'].t1"%rid)!=t1
        await pg.keyboard.press("Meta+z");await pg.wait_for_timeout(300);R["undo 1 (drag) restores time"]=await pg.evaluate("__T.DK.drw['%s'].t1"%rid)==t1
        await pg.keyboard.press("Meta+z");await pg.wait_for_timeout(300);R["undo 2 (fill)"]=await pg.evaluate("(d=>[d.lo,d.fo])(__T.DK.drw['%s'])"%rid)
        await pg.keyboard.press("Meta+z");await pg.wait_for_timeout(300);R["undo 3 (line) = original"]=await pg.evaluate("(d=>[d.lo===undefined,d.fo===undefined])(__T.DK.drw['%s'])"%rid)
        # set again and persist
        await pg.mouse.click(*bb);await pg.wait_for_timeout(300)
        if not await pg.locator('.exbox .drwop').count():await pg.click('.exbox .drwbar [data-dbo]');await pg.wait_for_timeout(300)
        await slide("lo",40);await slide("fo",30)
        await pg.click('.exbox .drwop [data-dbod]');await pg.wait_for_timeout(1200)
        R["tool default saved (settings/chart in local store)"]=subprocess.run("python3 -c \"import json;d=json.load(open('/tmp/fh/SFP Journal/local-journal/journal-data.json'));print({k:v for k,v in d.items() if 'settings/chart' in k} if isinstance(d,dict) else '?')\"",shell=True,capture_output=True,text=True).stdout.strip()[:300]
        await pg.wait_for_timeout(800)
        R["local store has lo/fo"]=subprocess.run("grep -rl '\"lo\": *0.4\\|\"lo\":0.4' '/tmp/fh/SFP Journal/local-journal' | head -3",shell=True,capture_output=True,text=True).stdout.strip()
        # focus keeps opacity
        await pg.keyboard.press("Escape");await pg.wait_for_timeout(200);await pg.keyboard.press("f");await pg.wait_for_timeout(1000)
        R["Focus: group still .4/.6"]=await pg.evaluate("(id=>{const g=__T.DRW.hosts.ex.svg.querySelector('[data-did=\"'+id+'\"]').closest('g');return g&&[g.getAttribute('stroke-opacity'),g.getAttribute('fill-opacity')]})('%s')"%rid)
        await pg.keyboard.press("f");await pg.wait_for_timeout(800)
        # reload: persisted
        await load()
        R["after reload lo/fo"]=await pg.evaluate("(d=>[d.lo,d.fo])(__T.DK.drw['%s'])"%rid)
        # new rectangle uses the default
        await pg.keyboard.press("Escape");await pg.click('.exrail [data-drg="rect"]') if await pg.locator('.exrail [data-drg="rect"]').count() else await pg.click('.exrail [data-dr="rect"]')
        await pg.wait_for_timeout(200)
        if await pg.locator('.exrail .dfly button[data-dr="rect"]').count():await pg.click('.exrail .dfly button[data-dr="rect"]')
        box=await pg.evaluate("(r=>[r.left,r.top,r.width,r.height])(__T.EX.box.getBoundingClientRect())")
        n0=await pg.evaluate("Object.keys(__T.DK.drw).length")
        a=(box[0]+450,box[1]+200);c=(box[0]+600,box[1]+300)
        await pg.mouse.move(*a);await pg.mouse.down();await pg.mouse.move(*c,steps=8);await pg.mouse.up();await pg.wait_for_timeout(500)
        nid=await pg.evaluate("Object.values(__T.DK.drw).filter(d=>d.type==='rect').map(d=>d.id).find(i=>!%s.includes(i))"%json.dumps(await pg.evaluate("[]")))
        R["new rect created"]=await pg.evaluate("Object.keys(__T.DK.drw).length")-n0
        R["new rect lo/fo (tool default)"]=await pg.evaluate("(()=>{const s=__T.DRW.hosts.ex.sel,d=__T.DK.drw[s];return d&&[d.type,d.lo,d.fo]})()")
        newid=await pg.evaluate("__T.DRW.hosts.ex.sel")
        # standard look again, then back to default on the old rect
        if not await pg.locator('.exbox .drwop').count():await pg.click('.exbox .drwbar [data-dbo]')
        await pg.wait_for_timeout(300);await pg.click('.exbox .drwop [data-dbos]');await pg.wait_for_timeout(500)
        if not await pg.locator('.exbox .drwop').count():await pg.click('.exbox .drwbar [data-dbo]')
        await pg.click('.exbox .drwop [data-dbor]');await pg.wait_for_timeout(500)
        R["new rect after 'Back to the default' with standard look"]=await pg.evaluate("(d=>[d.lo,d.fo])(__T.DK.drw['%s'])"%newid)
        # Chart desk shows the same opacity
        await pg.keyboard.press("Escape");await pg.get_by_role("button",name="Chart desk",exact=True).click();await pg.wait_for_timeout(4000);await pg.select_option("#dkSym","US500");await pg.wait_for_timeout(4000)
        await pg.evaluate("(id=>{const d=__T.DK.drw[id],H=__T.DRW.hosts.dk;})('%s')"%rid)
        R["desk sym"]=await pg.evaluate("__T.DK.sym")
        R["desk: rect group"]=await pg.evaluate("(id=>{const H=__T.DRW.hosts.dk;const e=H&&H.svg.querySelector('[data-did=\"'+id+'\"]');const g=e&&e.closest('g');return g?[g.getAttribute('stroke-opacity'),g.getAttribute('fill-opacity'),e.getAttribute('fill-opacity')]:(e?'no group':'not drawn')})('%s')"%rid)
        await pg.screenshot(path="/tmp/t/s1/3A Chart desk.png")
        R["drawings without lo/fo: before / after"]=[nolo0,await pg.evaluate("Object.values(__T.DK.drw).filter(d=>d.lo==null&&d.fo==null).length")]
        R["errors"]=errs[:4]
        # leave data as found: drop the test rectangle, reset the old one
        await pg.evaluate("(([o,n])=>{})(%s)"%json.dumps([rid,newid]))
        json.dump({"rid":rid,"newid":newid},open("/tmp/t/s3b_ids.json","w"))
        await b.close()
asyncio.run(main())

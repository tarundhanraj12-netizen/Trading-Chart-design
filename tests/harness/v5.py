import asyncio,json,subprocess,sys
from playwright.async_api import async_playwright
async def run(label):
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path="/usr/bin/google-chrome",args=["--no-sandbox"]);pg=await b.new_page(viewport={"width":1500,"height":950})
        errs=[];pg.on("pageerror",lambda e:errs.append(str(e)))
        await pg.add_init_script("localStorage.setItem('sfpView','exec');localStorage.setItem('sfpExSym','GBPUSD');localStorage.setItem('sfpExTf','h1')")
        await pg.goto("http://127.0.0.1:8765/");await pg.wait_for_timeout(8000)
        r=await pg.evaluate("(()=>{const E=__T.E;return {CHS:JSON.stringify(__T.CHS),drawingsLoaded:Object.keys(__T.DK.drw).length,rectDefaultForNew:JSON.stringify(window.drwDefOp?drwDefOp('rect'):null)}})()")
        # new rectangle with the malformed/missing defaults
        box=await pg.evaluate("(r=>[r.left,r.top])(__T.EX.box.getBoundingClientRect())")
        await pg.click('.exrail [data-drg="rect"]') if await pg.locator('.exrail [data-drg="rect"]').count() else await pg.click('.exrail [data-dr="rect"]')
        await pg.wait_for_timeout(150)
        if await pg.locator('.exrail .dfly button[data-dr="rect"]').count():await pg.click('.exrail .dfly button[data-dr="rect"]')
        await pg.mouse.move(box[0]+400,box[1]+500);await pg.mouse.down();await pg.mouse.move(box[0]+480,box[1]+560,steps=6);await pg.mouse.up();await pg.wait_for_timeout(500)
        r["newRect"]=await pg.evaluate("(d=>JSON.stringify({lo:d.lo,fo:d.fo}))(__T.DK.drw[__T.DRW.hosts.ex.sel])")
        r["newRectDrawn"]=await pg.evaluate("(id=>{const e=__T.DRW.hosts.ex.svg.querySelector('[data-did=\"'+id+'\"].fill');const g=e.closest('g');return (g?'g '+g.getAttribute('stroke-opacity'):'no group')+' fill '+e.getAttribute('fill-opacity')})(__T.DRW.hosts.ex.sel)")
        r["errors"]=errs[:3];print(label,"=>",r);
        nid=await pg.evaluate("__T.DRW.hosts.ex.sel");await b.close();return nid
def server(fn):
    subprocess.run("pkill -f 'python3 server.py'",shell=True);import time;time.sleep(1)
    p="/tmp/fh/SFP Journal/local-journal/journal-data.json";d=json.load(open(p));fn(d);json.dump(d,open(p,"w"),indent=1)
    subprocess.Popen("cd '/tmp/fh/SFP Journal/Local App' && HOME=/tmp/fh setsid nohup python3 server.py > /tmp/t/server3.log 2>&1 &",shell=True);time.sleep(2)
async def main():
    ids=[]
    server(lambda d:d.__setitem__("settings/chart",{"drw":{"rect":{"lo":"abc","fo":7},"fib":"junk"},"ict":"x"}))
    ids.append(await run("malformed settings/chart"))
    server(lambda d:d.__setitem__("settings/chart",{"drw":None}))
    ids.append(await run("settings/chart with drw:null"))
    server(lambda d:d.pop("settings/chart",None))
    ids.append(await run("no settings/chart at all"))
    def clean(d):
        for i in ids:d.pop("drawings/"+i,None)
    server(clean)
asyncio.run(main())

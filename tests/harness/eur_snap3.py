import asyncio,json,sys
from playwright.async_api import async_playwright
out=sys.argv[1]
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path="/usr/bin/google-chrome",args=["--no-sandbox"]);pg=await b.new_page(viewport={"width":1500,"height":950})
        errs=[];pg.on("pageerror",lambda e:errs.append(str(e)))
        await pg.add_init_script("localStorage.setItem('sfpView','exec');localStorage.removeItem('sfpExSide');localStorage.removeItem('sfpExPs');localStorage.setItem('sfpExSym','EURUSD');localStorage.setItem('sfpExTf','m15')")
        await pg.goto("http://127.0.0.1:8765/");await pg.wait_for_timeout(8000)
        await pg.select_option("[data-exsel]","EURUSD");await pg.wait_for_timeout(2500)
        await pg.evaluate("__T.EX.chart.timeScale().setVisibleLogicalRange({from:700,to:1010})");await pg.wait_for_timeout(1200)
        r={"exec_drw":await pg.evaluate("__T.DRW.hosts.ex.svg.innerHTML"),"exec_ov":await pg.evaluate("document.querySelector('.exov').innerHTML"),"n":await pg.evaluate("Object.values(__T.DK.drw).filter(d=>d.sym==='EURUSD').map(d=>d.type).sort().join(',')")}
        await pg.evaluate("__T.S.view='desk';__T.F.render()");await pg.wait_for_timeout(5000)
        r["desk_drw"]=await pg.evaluate("(__T.DRW.hosts.dk&&__T.DRW.hosts.dk.svg.innerHTML)||''");r["errors"]=errs
        json.dump(r,open(out,"w"));print(out,len(r["exec_drw"]),len(r["exec_ov"]),len(r["desk_drw"]),r["n"],errs[:3])
        await b.close()
asyncio.run(main())

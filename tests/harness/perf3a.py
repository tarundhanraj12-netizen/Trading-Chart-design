import asyncio
from playwright.async_api import async_playwright
JS=r"""(()=>{const H=__T.DRW.hosts.ex,E=__T.E,G=E.drwGeo(H),L=Object.values(__T.DK.drw).filter(d=>d.sym==='US500');const run=f=>{const t=performance.now();for(let i=0;i<300;i++){let s='';for(const d of L)s+=E.drwOne(H,G,f(d),false)}return (performance.now()-t)/300};
 const a=run(d=>d),b=run(d=>Object.assign({},d,{lo:.5,fo:.5})),c=run(d=>Object.assign({},d));return {drawings:L.length,ms_per_full_redraw_today:+a.toFixed(3),ms_with_opacity:+b.toFixed(3),ms_copy_control:+c.toFixed(3)}})()"""
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path="/usr/bin/google-chrome",args=["--no-sandbox"]);pg=await b.new_page(viewport={"width":1500,"height":950})
        await pg.add_init_script("localStorage.setItem('sfpView','exec');localStorage.setItem('sfpExSym','US500');localStorage.setItem('sfpExTf','m15')")
        await pg.goto("http://127.0.0.1:8765/");await pg.wait_for_timeout(8000);await pg.select_option("[data-exsel]","US500");await pg.wait_for_timeout(2500)
        print(await pg.evaluate(JS));await b.close()
asyncio.run(main())

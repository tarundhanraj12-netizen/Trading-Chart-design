import asyncio,sys
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path="/usr/bin/google-chrome",args=["--no-sandbox"]);pg=await b.new_page(viewport={"width":1500,"height":950})
        await pg.add_init_script("localStorage.setItem('sfpView','exec');localStorage.setItem('sfpExSym','US500');localStorage.setItem('sfpExTf','m5');localStorage.setItem('sfpExWl2','1')")
        await pg.goto("http://127.0.0.1:8765/");await pg.wait_for_timeout(12000)
        r=await pg.evaluate("""(()=>{const F=__T.F,E=__T.EX,m=f=>{const t=performance.now();f();return performance.now()-t},avg=(f,n)=>{let s=0;for(let i=0;i<n;i++)s+=m(f);return +(s/n).toFixed(2)};
          const NEW=!!E.wsS;const pan=NEW?()=>{E.vk0="";F.exOverlay()}:()=>F.exOverlay(true);
          const tick=NEW?()=>{const b=E.bars[E.bars.length-1];b.close+=0.1;E.series.update(b)}:()=>{const b=E.bars[E.bars.length-1];b.close+=0.1;F.exSet()};
          return {version:NEW?"new":"old",render_ms:avg(F.render,5),overlay_per_pan_frame_ms:avg(pan,40),live_tick_redraw_ms:avg(tick,20),bars:E.bars.length}})()""")
        print(r);await b.close()
asyncio.run(main())

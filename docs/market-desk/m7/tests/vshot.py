"""M7 V + screenshot: toolbar card boxes at 1440 vs the board (board.json from gen2 page(1440,900)). usage: vshot.py <tag>"""
import asyncio,json,sys
from playwright.async_api import async_playwright
TAG=sys.argv[1];OUT="<work>/harness/out/m7"
CHROME="/Applications/Google Chrome.app/Contents/MacOS/Chrome" if False else "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
JS="""(()=>{const t=document.querySelector('.extb');const d=document.querySelector('.mdtop').getBoundingClientRect().top;const o=[];const q=(e,n)=>{const r=e.getBoundingClientRect();o.push([n,Math.round(r.x*10)/10,Math.round((r.y-d)*10)/10,Math.round(r.width*10)/10,Math.round(r.height*10)/10])};
q(t,'toolbar');for(const c of t.children){let e=c;if(c.classList.contains('exlayw'))e=c.firstElementChild;if(c.classList.contains('exnote')||c.classList.contains('exslots'))continue;q(e,e.dataset.act||e.className||e.getAttribute('aria-label'))}return o})()"""
async def main():
    async with async_playwright() as p:
        br=await p.chromium.launch(executable_path=CHROME)
        pg=await br.new_page(viewport={"width":1440,"height":928});errs=[];pg.on("pageerror",lambda e:errs.append(str(e)[:200]))
        await pg.add_init_script("localStorage.setItem('sfpView','exec');localStorage.setItem('sfpExSym','US500');localStorage.setItem('sfpExTf','m15');localStorage.setItem('sfpExSide','1')")
        await pg.goto("http://127.0.0.1:8765/");await pg.wait_for_timeout(7000)
        r=await pg.evaluate(JS);json.dump(r,open(f"{OUT}/vbox_{TAG}.json","w"));[print(x) for x in r];print(errs)
        await pg.screenshot(path=f"{OUT}/chart_{TAG}.png");await br.close()
asyncio.run(main())

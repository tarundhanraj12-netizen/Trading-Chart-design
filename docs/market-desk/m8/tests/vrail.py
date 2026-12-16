import asyncio,json,sys
from playwright.async_api import async_playwright
TAG=sys.argv[1];OUT="<work>/harness/out/m8"
CHROME="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
JS="""(()=>{const d=document.querySelector('.mdtop').getBoundingClientRect().top;const q=e=>{const r=e.getBoundingClientRect();return [r.x,r.y-d,r.width,r.height].map(z=>+z.toFixed(1))};
 const rl=document.querySelector('.exrail'),bs=[...rl.querySelectorAll(':scope>button,:scope>.dgp>button:not(.dgx)')],cs=document.querySelector('.exbox');
 return {rail:q(rl),first:q(bs[0]),last:q(bs[bs.length-1]),n:bs.length,chart:q(cs),icon:q(bs[0].querySelector('svg')),seps:[...rl.querySelectorAll(':scope>i')].map(q)}})()"""
async def main():
    async with async_playwright() as p:
        br=await p.chromium.launch(executable_path=CHROME)
        pg=await br.new_page(viewport={"width":1440,"height":928});errs=[];pg.on("pageerror",lambda e:errs.append(str(e)[:200]))
        await pg.add_init_script("localStorage.setItem('sfpView','exec');localStorage.setItem('sfpExSym','US500');localStorage.setItem('sfpExTf','m15')")
        await pg.goto("http://127.0.0.1:8765/");await pg.wait_for_timeout(7000)
        r=await pg.evaluate(JS);print(json.dumps(r),errs);json.dump(r,open(f"{OUT}/vrail_{TAG}.json","w"))
        await pg.screenshot(path=f"{OUT}/chart_{TAG}.png",clip={"x":0,"y":28,"width":1440,"height":900});await br.close()
asyncio.run(main())

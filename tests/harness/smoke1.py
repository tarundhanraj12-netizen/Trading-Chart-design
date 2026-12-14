import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path="/usr/bin/google-chrome",args=["--no-sandbox"]);pg=await b.new_page(viewport={"width":1500,"height":1000})
        errs=[];pg.on("pageerror",lambda e:errs.append(str(e)))
        await pg.add_init_script("localStorage.setItem('sfpView','week')")
        await pg.goto("http://127.0.0.1:8765/");await pg.wait_for_timeout(7000)
        out=[]
        for v in ["Week","Journal","Insights","Chart desk","Calendar","Chart","Charts","Review","Studies"]:
            await pg.get_by_role("button",name=v,exact=True).first.click() if await pg.get_by_role("button",name=v,exact=True).count() else await pg.locator("text="+v).first.click()
            await pg.wait_for_timeout(2500);out.append((v,await pg.evaluate("__T.S.view"),len(await pg.evaluate("document.querySelector('main').innerText"))))
        print("views:",out)
        print("errors:",errs[:6]);await b.close()
asyncio.run(main())

import asyncio,json
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path="/usr/bin/google-chrome",args=["--no-sandbox"]);pg=await b.new_page(viewport={"width":1500,"height":950})
        errs=[];pg.on("pageerror",lambda e:errs.append(str(e)))
        await pg.goto("http://127.0.0.1:8765/x404");await pg.evaluate("localStorage.setItem('sfpView','desk');localStorage.setItem('sfpDeskSym','US500')")
        await pg.goto("http://127.0.0.1:8765/");await pg.wait_for_timeout(9000)
        print("view:",await pg.evaluate("__T.S.view"),"| drawings loaded:",await pg.evaluate("Object.keys(__T.DK.drw).length"),"| rect with lo/fo loaded:",await pg.evaluate("JSON.stringify(__T.DK.drw['dmxn862zahoz'])"))
        print("svg elements for it in the 11 Dec desk:",await pg.evaluate("document.querySelectorAll('[data-did=\"dmxn862zahoz\"],[data-id=\"dmxn862zahoz\"]').length"))
        await pg.screenshot(path="/tmp/t/s1/3A 11 Dec app with new fields.png")
        for v in ["exec","week","insights","review","plan"]:
            await pg.evaluate("localStorage.setItem('sfpView','%s')"%v);await pg.reload();await pg.wait_for_timeout(5000)
        print("11 Dec app errors across Chart desk / Execution / Journal / Insights / Review:",errs[:5])
        await b.close()
asyncio.run(main())

import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path="/usr/bin/google-chrome",args=["--no-sandbox"]);pg=await b.new_page(viewport={"width":1500,"height":950})
        await pg.add_init_script("localStorage.setItem('sfpView','exec');localStorage.setItem('sfpExSym','EURUSD');localStorage.setItem('sfpExTf','m15');localStorage.removeItem('sfpExPs')")
        await pg.goto("http://127.0.0.1:8765/");await pg.wait_for_timeout(8000)
        await pg.select_option("[data-exsel]","EURUSD");await pg.wait_for_timeout(2000)
        await pg.click('.exrail [data-dr="clear"]');await pg.wait_for_timeout(200);await pg.click('[data-dq="yes"]');await pg.wait_for_timeout(3000)
        print(await pg.evaluate("Object.values(__T.DK.drw).filter(d=>d.sym==='EURUSD').length"));await b.close()
asyncio.run(main())

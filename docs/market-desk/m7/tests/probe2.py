import asyncio,sys
from playwright.async_api import async_playwright
M=sys.argv[1]
async def main():
    async with async_playwright() as p:
        br=await p.chromium.launch(executable_path="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome");pg=await br.new_page(viewport={"width":1440,"height":928})
        await pg.add_init_script("localStorage.setItem('sfpView','exec');localStorage.setItem('sfpExTf','m15')")
        await pg.goto("http://127.0.0.1:8765/");await pg.wait_for_timeout(8000)
        if M=="base":await pg.select_option("[data-exsel]","EURUSD")
        else:
            await pg.click('[data-act="exas"]');await pg.click('[data-exsym="EURUSD"]')
        await pg.wait_for_timeout(2500)
        print(await pg.evaluate("(()=>{const E=__T.EX,b=E.bars,l=b[b.length-1];return JSON.stringify({sym:E.sym,tf:E.tf,n:b.length,last:l,prev:b[b.length-2],lvon:__T.LV.on,lg:document.querySelector('.exlg').innerText.replace(/\\n/g,' ')})})()"))
        await br.close()
asyncio.run(main())

import asyncio,json,sys
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path="/usr/bin/google-chrome",args=["--no-sandbox"]);pg=await b.new_page()
        await pg.add_init_script("localStorage.setItem('sfpView','exec');localStorage.setItem('sfpExTf','mo1')")
        await pg.goto("http://127.0.0.1:8765/");await pg.wait_for_timeout(8000);out={}
        for s in ["EURUSD","US500"]:
            for tf in ["mo1","w1","d1","m15"]:
                await pg.select_option("[data-exsel]",s);await pg.click(f'[data-extf="{tf}"]');await pg.wait_for_timeout(2000);out[s+tf]=await pg.evaluate("JSON.stringify(__T.EX.bars)")
        json.dump(out,open(sys.argv[1],"w"));await b.close()
asyncio.run(main())

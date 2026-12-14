import asyncio,json
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path="/usr/bin/google-chrome",args=["--no-sandbox"]);pg=await b.new_page(viewport={"width":1500,"height":950})
        errs=[];pg.on("pageerror",lambda e:errs.append(str(e)))
        await pg.add_init_script("localStorage.setItem('sfpView','exec');localStorage.removeItem('sfpExPs');localStorage.setItem('sfpExTf','m1')")
        await pg.goto("http://127.0.0.1:8765/");await pg.wait_for_timeout(8000);await pg.select_option("[data-exsel]","US500");await pg.wait_for_timeout(3000)
        s=[]
        for i in range(8):
            s.append(await pg.evaluate("(b=>[new Date(b.time*1000).toISOString().slice(11,19),b.close])(__T.EX.bars[__T.EX.bars.length-1])"));await pg.wait_for_timeout(1000)
        print("1m live, last candle each second =>",s)
        await pg.screenshot(path="/tmp/t/s1/TF 1m US500 live.png")
        for tf in ["w1","mo1"]:
            await pg.click(f'[data-extf="{tf}"]');await pg.wait_for_timeout(2000);await pg.screenshot(path=f"/tmp/t/s1/TF {tf} US500.png")
        # tools on W: replay, fit week, drawings count
        await pg.click('[data-extf="w1"]');await pg.wait_for_timeout(1500)
        print("W: drawings drawn =>",await pg.evaluate("__T.DRW.hosts.ex.svg.children.length"))
        await pg.click('[data-act="exsc"]');await pg.wait_for_timeout(300);print("W scale menu =>",await pg.evaluate("[...document.querySelectorAll('[data-exps]')].map(b=>b.dataset.exps)"));await pg.keyboard.press("Escape")
        await pg.set_viewport_size({"width":1280,"height":900});await pg.wait_for_timeout(500);print("toolbar at 1280 =>",await pg.evaluate("document.querySelector('.extb').getBoundingClientRect().height"))
        print("errors =>",errs[:3]);await b.close()
asyncio.run(main())

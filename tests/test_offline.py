import asyncio, subprocess
from playwright.async_api import async_playwright


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
        pg = await b.new_page(viewport={"width": 1500, "height": 900})
        await pg.add_init_script("localStorage.setItem('sfpView','exec');localStorage.setItem('sfpExSym','US500');localStorage.setItem('sfpExTf','m5');")
        await pg.goto("http://127.0.0.1:8765/")
        await pg.wait_for_timeout(6000)
        lg = lambda: pg.evaluate("document.querySelector('.exlg').textContent")
        print("start:", await lg())
        # Replay: start 30 candles back, the chart must not move
        await pg.evaluate("(()=>{const E=__T.EX;const t=E.bars[E.bars.length-30].time;E.rp={t,speed:1,timer:0};E.rpPick=false;})()")
        await pg.evaluate("document.querySelector('[data-act=exreplay]')&&0")
        await pg.evaluate("(()=>{const E=__T.EX;E.bars=E.all.filter(b=>b.time<=E.rp.t)})()")
        a = await pg.evaluate("(()=>{const B=__T.EX.bars;return [B.length,B[B.length-1].close]})()")
        await pg.wait_for_timeout(4000)
        c = await pg.evaluate("(()=>{const B=__T.EX.bars;return [B.length,B[B.length-1].close]})()")
        print("replay before/after 4 s:", a, c, "unchanged" if a == c else "MOVED")
        await pg.evaluate("(()=>{__T.EX.rp=null})()")
        subprocess.run("pkill -f live_feed.py", shell=True)
        await pg.wait_for_timeout(19000)
        print("feed stopped 19 s:", await lg())
        await pg.screenshot(path="/tmp/t/offline.png", clip={"x": 0, "y": 0, "width": 1500, "height": 500})
        await b.close()
asyncio.run(main())

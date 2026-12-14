import asyncio, json, sys, time
from playwright.async_api import async_playwright

VIEW = sys.argv[1] if len(sys.argv) > 1 else "exec"
SYM = sys.argv[2] if len(sys.argv) > 2 else "US500"
TF = sys.argv[3] if len(sys.argv) > 3 else "m5"
SHOT = sys.argv[4] if len(sys.argv) > 4 else "/tmp/t/shot.png"


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
        pg = await b.new_page(viewport={"width": 1500, "height": 900})
        errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.on("console", lambda m: errs.append("console " + m.type + ": " + m.text) if m.type == "error" else None)
        await pg.add_init_script("""localStorage.setItem('sfpView','%s');localStorage.setItem('sfpExSym','%s');localStorage.setItem('sfpExTf','%s');localStorage.setItem('sfpDeskSym','%s');localStorage.setItem('sfpDeskTf','%s');""" % (VIEW, SYM, TF, SYM, TF if TF != "m5" else "m15"))
        await pg.goto("http://127.0.0.1:8765/")
        await pg.wait_for_timeout(6000)
        js_last = "(()=>{const B=%s;const b=B[B.length-1];return b&&[b.time,b.open,b.high,b.low,b.close,B.length]})()" % ("__T.EX.bars" if VIEW == "exec" else "__T.DK.bars")
        for i in range(4):
            v = await pg.evaluate(js_last)
            lg = await pg.evaluate("(document.querySelector('.exlg')||{}).textContent||(document.querySelector('#dkLive')||{}).textContent")
            print(round(time.time() % 100, 1), v, "|", lg)
            await pg.wait_for_timeout(1000)
        await pg.screenshot(path=SHOT)
        print("errors:", errs[:10])
        await b.close()

asyncio.run(main())

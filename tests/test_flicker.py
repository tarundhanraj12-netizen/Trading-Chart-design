import asyncio, sys
from playwright.async_api import async_playwright
VIEW = sys.argv[1] if len(sys.argv) > 1 else "exec"
SECS = int(sys.argv[2]) if len(sys.argv) > 2 else 75


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
        pg = await b.new_page(viewport={"width": 1500, "height": 900})
        await pg.add_init_script("localStorage.setItem('sfpView','%s');localStorage.setItem('sfpExSym','US500');localStorage.setItem('sfpExTf','m5');localStorage.setItem('sfpDeskSym','US500');localStorage.setItem('sfpDeskTf','m15');" % VIEW)
        await pg.goto("http://127.0.0.1:8765/")
        await pg.wait_for_timeout(5000)
        await pg.evaluate("""window.__rec=[];setInterval(()=>{const B=(%s);const b=B[B.length-1];if(b)__rec.push([Date.now(),b.time,b.close,B.length])},250)""" % ("__T.EX.bars" if VIEW == "exec" else "__T.DK.bars"))
        await pg.wait_for_timeout(SECS * 1000)
        rec = await pg.evaluate("__rec")
        back = [(i, rec[i - 1][1], r[1]) for i, r in enumerate(rec) if i and r[1] < rec[i - 1][1]]
        changes = sum(1 for i, r in enumerate(rec) if i and r[2] != rec[i - 1][2])
        gaps = [rec[i][0] - rec[i - 1][0] for i in range(1, len(rec))]
        print("samples", len(rec), "close changes", changes, "last-candle went backwards", len(back), back[:3])
        print("sampler interval ms: median", sorted(gaps)[len(gaps) // 2], "max", max(gaps))
        await b.close()
asyncio.run(main())

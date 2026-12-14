"""Profile the journal: frame times while panning/zooming and crosshair moves + top functions by self time.
usage: prof.py exec|desk SYM TF label"""
import asyncio, json, sys, collections
from playwright.async_api import async_playwright
VIEW, SYM, TF, LABEL = (sys.argv[1:] + ["exec", "US500", "m5", "run"])[:4]


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
        pg = await b.new_page(viewport={"width": 1500, "height": 950})
        await pg.add_init_script("localStorage.setItem('sfpView','%s');localStorage.setItem('sfpExSym','%s');localStorage.setItem('sfpExTf','%s');localStorage.setItem('sfpDeskSym','%s');localStorage.setItem('sfpDeskTf','%s');" % (VIEW, SYM, TF, SYM, TF if TF != "m5" else "m15"))
        await pg.goto("http://127.0.0.1:8765/")
        await pg.wait_for_timeout(7000)
        cdp = await pg.context.new_cdp_session(pg)
        await cdp.send("Profiler.enable"); await cdp.send("Profiler.setSamplingInterval", {"interval": 200})
        sel = ".exch" if VIEW == "exec" else "#dkChart"
        box = await pg.evaluate("(()=>{const r=document.querySelector('%s').getBoundingClientRect();return [r.left,r.top,r.width,r.height]})()" % sel)
        x0, y0, w, h = box
        # frame timing recorder
        await pg.evaluate("""window.__ft=[];(function f(t){if(window.__last)__ft.push(t-__last);window.__last=t;requestAnimationFrame(f)})(performance.now())""")
        res = {}
        await cdp.send("Profiler.start")
        for phase in ("idle", "pan", "zoom", "crosshair"):
            await pg.evaluate("window.__ft=[];window.__last=0")
            if phase == "idle":
                await pg.wait_for_timeout(4000)
            elif phase == "pan":
                await pg.mouse.move(x0 + w * 0.6, y0 + h * 0.5); await pg.mouse.down()
                for i in range(30): await pg.mouse.move(x0 + w * 0.6 - i * 8 * (1 if (i // 15) % 2 == 0 else -1), y0 + h * 0.5 + (i % 7))
                await pg.mouse.up()
            elif phase == "zoom":
                await pg.mouse.move(x0 + w * 0.5, y0 + h * 0.5)
                for i in range(16): await pg.mouse.wheel(0, 60 if i < 8 else -60); await pg.wait_for_timeout(16)
            else:
                for i in range(40): await pg.mouse.move(x0 + 80 + i * (w - 200) / 40, y0 + h * 0.4 + (i % 9) * 3); await pg.wait_for_timeout(8)
            ft = await pg.evaluate("__ft")
            ft = sorted(ft)
            res[phase] = {"frames": len(ft), "median_ms": round(ft[len(ft) // 2], 1) if ft else None, "p95_ms": round(ft[int(len(ft) * .95)], 1) if ft else None,
                          "long_over_50ms": sum(1 for x in ft if x > 50)}
        prof = (await cdp.send("Profiler.stop"))["profile"]
        nodes = {n["id"]: n for n in prof["nodes"]}
        cnt = collections.Counter(prof["samples"])
        dts = prof["timeDeltas"]; tot = collections.Counter()
        for sid, dt in zip(prof["samples"], dts): tot[sid] += dt
        by = collections.Counter()
        for nid, t in tot.items():
            n = nodes[nid]["callFrame"]; by[(n["functionName"] or "(anon)") + ":" + str(n["lineNumber"])] += t
        total = sum(by.values())
        print(LABEL, json.dumps(res))
        print("top self time (ms) of", round(total / 1000), "ms sampled:")
        for k, v in by.most_common(14): print("  %-40s %7.0f" % (k, v / 1000))
        await b.close()
asyncio.run(main())

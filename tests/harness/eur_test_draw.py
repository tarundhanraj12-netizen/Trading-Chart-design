import asyncio, json, sys
from playwright.async_api import async_playwright
OUT = "/tmp/t/draw"

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
        pg = await b.new_page(viewport={"width": 1500, "height": 950})
        errs = []
        pg.on("pageerror", lambda e: errs.append("PAGEERROR " + str(e)))
        await pg.add_init_script("localStorage.setItem('sfpView','exec');localStorage.setItem('sfpExSym','EURUSD');localStorage.setItem('sfpExTf','m15');localStorage.setItem('sfpExWl2','0')")
        await pg.goto("http://127.0.0.1:8765/"); await pg.wait_for_timeout(9000)
        box = await pg.evaluate("(()=>{const r=document.querySelector('.exbox svg.drw').getBoundingClientRect();return [r.left,r.top,r.width,r.height]})()")
        X0, Y0, W, H = box
        n = lambda: pg.evaluate("Object.values(__T.DK.drw).filter(d=>d.sym==='EURUSD').length+'/'+Object.values(__T.DK.pos).filter(d=>d.sym==='EURUSD').length")
        async def tool(name):
            el = pg.locator('.exrail button[data-dr="%s"]' % name)
            if await el.count() == 0:
                grp = await pg.evaluate("(()=>{const G=%s;for(const g of G)if(g.includes('%s'))return g[0]})()" % (json.dumps([["trend","ray","ext","hline","hray","vline","arrow"],["fib"],["rect","channel"],["long","short"],["prange","drange"],["text"]]), name))
                await pg.click('.exrail [data-drg="%s"]' % grp); await pg.wait_for_timeout(150)
                await pg.click('.exrail .dfly button[data-dr="%s"]' % name)
            else:
                await el.first.click()
            await pg.wait_for_timeout(120)
        async def drag(a, c, steps=8):
            await pg.mouse.move(X0 + a[0], Y0 + a[1]); await pg.mouse.down()
            for i in range(1, steps + 1): await pg.mouse.move(X0 + a[0] + (c[0] - a[0]) * i / steps, Y0 + a[1] + (c[1] - a[1]) * i / steps)
            await pg.mouse.up(); await pg.wait_for_timeout(150)
        cx, cy = W * 0.55, H * 0.5
        log = []
        two = ["trend", "ray", "ext", "arrow", "fib", "rect", "prange", "drange"]
        for k, t in enumerate(two):
            await tool(t); await drag((cx - 300 + k * 25, cy - 120 + k * 12), (cx - 150 + k * 25, cy - 40 + k * 12))
            log.append((t, await n()))
        for t in ["hline", "hray", "vline", "text"]:
            await tool(t); await pg.mouse.click(X0 + cx + 60, Y0 + cy - 200 + len(log) * 9); await pg.wait_for_timeout(150)
            if t == "text": await pg.keyboard.type(" London low"); await pg.keyboard.press("Escape")
            log.append((t, await n()))
        await tool("channel"); await drag((cx - 400, cy + 60), (cx - 250, cy + 20)); await pg.mouse.move(X0 + cx - 300, Y0 + cy + 90); await pg.wait_for_timeout(100); await pg.mouse.click(X0 + cx - 300, Y0 + cy + 90); await pg.wait_for_timeout(150)
        log.append(("channel", await n()))
        # click-move-click style
        await tool("trend"); await pg.mouse.click(X0 + cx - 100, Y0 + cy + 150); await pg.mouse.move(X0 + cx, Y0 + cy + 120); await pg.mouse.click(X0 + cx, Y0 + cy + 120); await pg.wait_for_timeout(150)
        log.append(("trend click-click", await n()))
        await tool("long"); await pg.mouse.click(X0 + cx + 150, Y0 + cy); await pg.wait_for_timeout(200); log.append(("long", await n()))
        await pg.keyboard.press("Escape")
        types = await pg.evaluate("Object.values(__T.DK.drw).filter(d=>d.sym==='EURUSD').map(d=>d.type).sort().join(',')")
        print("created:", log); print("types:", types)
        await pg.screenshot(path=OUT + "_all.png")
        # Alt shortcuts
        await pg.keyboard.press("Alt+KeyF"); af = await pg.evaluate("__T.DRW.hosts.ex.tool"); await pg.keyboard.press("Escape")
        await pg.keyboard.press("Alt+KeyH"); ah = await pg.evaluate("__T.DRW.hosts.ex.tool"); await pg.keyboard.press("Escape")
        await pg.keyboard.press("Alt+KeyT"); at = await pg.evaluate("__T.DRW.hosts.ex.tool"); await pg.keyboard.press("Escape")
        print("Alt+F/H/T ->", af, ah, at, "| after Esc:", repr(await pg.evaluate("__T.DRW.hosts.ex.tool")))
        # select the horizontal line by clicking it, drag it, undo, colour, lock, delete, undo
        hl = await pg.evaluate("(()=>{const d=Object.values(__T.DK.drw).find(d=>d.sym==='EURUSD'&&d.type==='hline');return [d.id,d.p,__T.EX.series.priceToCoordinate(d.p)]})()")
        hid, p0, yy = hl
        await pg.mouse.click(X0 + 300, Y0 + yy); await pg.wait_for_timeout(200)
        sel = await pg.evaluate("__T.DRW.hosts.ex.sel"); bar = await pg.evaluate("document.querySelector('.exbox .drwbar').textContent")
        await drag((300, yy), (300, yy - 60)); p1 = await pg.evaluate("__T.DK.drw['%s'].p" % hid)
        await pg.keyboard.press("Meta+z"); await pg.wait_for_timeout(200); p2 = await pg.evaluate("__T.DK.drw['%s'].p" % hid)
        print("select:", sel == hid, "| bar:", bar[:40], "| drag moved price", p0, "->", p1, "| undo ->", p2)
        await pg.click('.exbox .drwbar [data-dbc="#f23645"]'); col = await pg.evaluate("__T.DK.drw['%s'].color" % hid)
        await pg.click('.exbox .drwbar [data-dbl]'); lk = await pg.evaluate("__T.DK.drw['%s'].lock" % hid)
        await drag((300, yy), (300, yy - 80)); p3 = await pg.evaluate("__T.DK.drw['%s'].p" % hid)
        print("colour:", col, "| locked:", lk, "| drag when locked keeps price:", p3 == p2)
        await pg.click('.exbox .drwbar [data-dbl]')
        await pg.keyboard.press("Delete"); await pg.wait_for_timeout(150); gone = await pg.evaluate("!('%s' in __T.DK.drw)" % hid)
        await pg.keyboard.press("Meta+z"); await pg.wait_for_timeout(150); back = await pg.evaluate("'%s' in __T.DK.drw" % hid)
        print("Delete key removed:", gone, "| undo restored:", back)
        # fib options
        fid = await pg.evaluate("Object.values(__T.DK.drw).find(d=>d.sym==='EURUSD'&&d.type==='fib').id")
        await pg.evaluate("(()=>{})()")
        fy = await pg.evaluate("(()=>{const d=__T.DK.drw['%s'];return __T.EX.series.priceToCoordinate(d.p2+(d.p1-d.p2)*0.5)})()" % fid)
        await pg.mouse.click(X0 + W - 120, Y0 + fy); await pg.wait_for_timeout(200)
        fsel = await pg.evaluate("__T.DRW.hosts.ex.sel")
        if fsel == fid:
            await pg.click('.exbox .drwbar [data-dbf="f705"]'); await pg.click('.exbox .drwbar [data-dbf="fext"]')
        fo = await pg.evaluate("[__T.DK.drw['%s'].f705,__T.DK.drw['%s'].fext]" % (fid, fid))
        print("fib selected:", fsel == fid, "| 0.705 + extensions on:", fo)
        await pg.screenshot(path=OUT + "_fib.png")
        await pg.keyboard.press("Escape")
        # magnet: hline near a candle high snaps to it
        await pg.click('.exrail [data-dr="magnet"]')
        bh = await pg.evaluate("(()=>{const B=__T.EX.bars,b=B[B.length-6],ts=__T.EX.chart.timeScale();return [ts.logicalToCoordinate(B.length-6),__T.EX.series.priceToCoordinate(b.high),b.high]})()")
        await tool("hline"); await pg.mouse.click(X0 + bh[0], Y0 + bh[1] - 7); await pg.wait_for_timeout(150)
        mp = await pg.evaluate("Object.values(__T.DK.drw).filter(d=>d.type==='hline').sort((a,b)=>a.id<b.id?1:-1)[0].p")
        print("magnet: clicked 7px above the high", bh[2], "-> line at", mp, "| snapped:", abs(mp - bh[2]) < 1e-9)
        await pg.click('.exrail [data-dr="magnet"]')
        # hide all
        await pg.click('.exrail [data-dr="hide"]'); hid_n = await pg.evaluate("document.querySelector('.exbox svg.drw').children.length")
        await pg.click('.exrail [data-dr="hide"]'); show_n = await pg.evaluate("document.querySelector('.exbox svg.drw').children.length")
        print("hide all -> svg children", hid_n, "| show ->", show_n)
        # timeframe switch + replay: still drawn
        before = await n()
        await pg.click('[data-extf="h1"]'); await pg.wait_for_timeout(1500); h1n = await pg.evaluate("document.querySelector('.exbox svg.drw').children.length")
        await pg.screenshot(path=OUT + "_1h.png")
        await pg.click('[data-extf="m15"]'); await pg.wait_for_timeout(1500)
        await pg.click('[data-act="exreplay"]'); await pg.wait_for_timeout(300)
        await pg.mouse.click(X0 + W * 0.30, Y0 + H * 0.5); await pg.wait_for_timeout(800)
        rp = await pg.evaluate("!!__T.EX.rp"); rpn = await pg.evaluate("document.querySelector('.exbox svg.drw').children.length")
        await pg.screenshot(path=OUT + "_replay.png")
        await pg.click('.exrp [data-rp="exit"]'); await pg.wait_for_timeout(300)
        print("1H: svg children", h1n, "| replay on:", rp, "svg children", rpn)
        # clear all with confirm, then one undo restores all
        await pg.click('.exrail [data-dr="clear"]'); await pg.wait_for_timeout(100)
        dlg = await pg.evaluate("document.querySelector('.exbox .drwdlg').textContent")
        await pg.click('.exbox .drwdlg [data-dq="yes"]'); await pg.wait_for_timeout(150); after = await n()
        await pg.keyboard.press("Meta+z"); await pg.wait_for_timeout(200); und = await n()
        print("clear all:", before, "->", after, "| one undo ->", und, "| dialog:", dlg[:70])
        # desk shows the same drawings
        await pg.evaluate("localStorage.setItem('sfpDeskSym','EURUSD');localStorage.setItem('sfpDeskTf','m15')")
        await pg.click('[data-view="desk"], a[href="#desk"], nav >> text=Chart desk'); await pg.wait_for_timeout(3000)
        dn = await pg.evaluate("document.querySelector('#dkStage svg.drw')?document.querySelector('#dkStage svg.drw').children.length:-1")
        rail = await pg.evaluate("document.querySelectorAll('#dkRail [data-dr]').length")
        await pg.screenshot(path=OUT + "_desk.png")
        print("desk: drawing svg children", dn, "| rail buttons", rail)
        print("errors:", errs[:8])
        await b.close()
asyncio.run(main())

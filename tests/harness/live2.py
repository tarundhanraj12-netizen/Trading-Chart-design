import asyncio,json,sys
from playwright.async_api import async_playwright
SYMS=sys.argv[1].split(",");TFS=["m1","m5","m15","h1","h4","d1","w1","mo1"]
async def main():
    async with async_playwright() as p:
        br=await p.chromium.launch(executable_path="/usr/bin/google-chrome",args=["--no-sandbox"]);pg=await br.new_page(viewport={"width":1500,"height":950})
        errs=[];pg.on("pageerror",lambda e:errs.append(str(e)))
        await pg.add_init_script("localStorage.setItem('sfpView','exec');localStorage.removeItem('sfpExPs')")
        await pg.goto("http://127.0.0.1:8765/");await pg.wait_for_timeout(8000)
        last="(()=>{const b=__T.EX.bars[__T.EX.bars.length-1];return b?[b.time,b.close,__T.LV.on]:null})()"
        rng="(()=>{const E=__T.EX,h=E.chart.paneSize().height-1;return [+E.series.coordinateToPrice(0).toFixed(5),+E.series.coordinateToPrice(h).toFixed(5)]})()"
        for sym in SYMS:
            await pg.select_option("[data-exsel]",sym);await pg.wait_for_timeout(2500)
            for tf in TFS:
                await pg.click(f'[data-extf="{tf}"]');await pg.wait_for_timeout(1500)
                a=await pg.evaluate(last);seen=set()
                for i in range(6):
                    await pg.wait_for_timeout(1000);v=await pg.evaluate(last);seen.add(json.dumps(v[:2]) if v else "none")
                b=await pg.evaluate(last)
                # Manual scale: drag the axis, then live prices for 4 s
                box=await pg.evaluate("(r=>[r.left,r.top,r.width,r.height])(__T.EX.box.getBoundingClientRect())");x=box[0]+box[2]-30;y=box[1]+box[3]*0.45
                await pg.mouse.move(x,y);await pg.mouse.down();await pg.mouse.move(x,y+90,steps=8);await pg.mouse.up();await pg.wait_for_timeout(500)
                r1=await pg.evaluate(rng);await pg.wait_for_timeout(4000);r2=await pg.evaluate(rng)
                lab=await pg.evaluate("document.querySelector('.exscb').textContent.trim()")
                await pg.click('.expsb');await pg.wait_for_timeout(300)
                print(f"  {sym} {tf}: live={a and a[2]} distinct last-candle states in 6 s={len(seen)} (last candle {a and a[1]} -> {b and b[1]}) | Manual scale: {lab}, held through 4 s of live prices={r1==r2}")
        print("page errors:",errs[:4]);await br.close()
asyncio.run(main())

import asyncio,json,sys
from playwright.async_api import async_playwright
tag=sys.argv[1]
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path="/usr/bin/google-chrome",args=["--no-sandbox"]);pg=await b.new_page(viewport={"width":1500,"height":950})
        errs=[];pg.on("pageerror",lambda e:errs.append(str(e)))
        await pg.add_init_script("localStorage.setItem('sfpView','exec');localStorage.removeItem('sfpExSide');localStorage.removeItem('sfpExPs');localStorage.setItem('sfpExSym','EURUSD');localStorage.setItem('sfpExTf','m15')")
        await pg.goto("http://127.0.0.1:8765/");await pg.wait_for_timeout(8000);await pg.select_option("[data-exsel]","EURUSD");await pg.wait_for_timeout(2500)
        print("buttons =>",await pg.evaluate("[...document.querySelectorAll('[data-extf]')].map(b=>b.textContent)"),"| toolbar height",await pg.evaluate("document.querySelector('.extb').getBoundingClientRect().height"))
        for tf in ["m1","m5","m15","h1","h4","d1","w1","mo1"]:
            await pg.click(f'[data-extf="{tf}"]');await pg.wait_for_timeout(2200)
            if tf=="w1":wk=await pg.evaluate("""(()=>{const D=__T.F.DK.data.EURUSD,d=D.d1,w=__T.EX.bars,L=w[w.length-3];const days=d.filter(x=>x[0]>=L.time&&x[0]<L.time+7*86400);return [new Date(L.time*1000).toUTCString().slice(0,16),days.length,Math.max(...days.map(x=>x[2]))===L.high,Math.min(...days.map(x=>x[3]))===L.low,days[0][1]===L.open,days[days.length-1][4]===L.close]})()""");print("weekly candle = its days [week, days, high, low, open, close] =>",wk)
            r=await pg.evaluate("""(()=>{const E=__T.EX,b=E.bars,n=b.length,iso=t=>new Date(t*1000).toISOString().slice(0,16).replace('T',' ');const g=n>2?b.slice(-6).map((x,i,a)=>i?x.time-a[i-1].time:0).slice(1):[];
              return {bars:n,first:n?iso(b[0].time):'',last:n?iso(b[n-1].time):'',gaps_s:g.join('/'),legend:(document.querySelector('.exlg b')||{}).textContent,note:(document.querySelector('.exnote')||{}).textContent,ictShapes:document.querySelector('.exov').children.length,future:E.fut.length,futFirst:E.fut.length?iso(E.fut[0]):''}})()""")
            print(tf,"=>",json.dumps(r));await pg.screenshot(path=f"/tmp/t/s1/TF {tag} {tf}.png")
        # weekly candle = high/low of its days
        print("weekly check =>",await pg.evaluate("""(()=>{const D=__T.F.DK.data.EURUSD,d=D.d1,w=__T.EX.bars;const L=w[w.length-3];const days=d.filter(x=>x[0]>=L.time&&x[0]<L.time+7*86400);return [new Date(L.time*1000).toUTCString().slice(0,16),days.length,Math.max(...days.map(x=>x[2]))===L.high,Math.min(...days.map(x=>x[3]))===L.low,days[0][1]===L.open,days[days.length-1][4]===L.close]})()"""))
        print("errors =>",errs[:4]);await b.close()
asyncio.run(main())

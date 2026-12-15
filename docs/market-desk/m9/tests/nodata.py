"""M9 T-17: an asset whose files are missing keeps its dash, raises no page error, and is requested once (not retried). Moves one CSV aside and restores it."""
import asyncio,json,os,shutil,collections
from playwright.async_api import async_playwright
D="<work>/fh/TradingCharts/data_live/";F=D+"GBPUSD_15m_ET.csv";BK="<work>/harness/out/gbp.bak"
async def main():
    shutil.move(F,BK);ok=True
    try:
        async with async_playwright() as p:
            br=await p.chromium.launch(executable_path="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome");pg=await br.new_page(viewport={"width":1440,"height":928})
            errs=[];pg.on("pageerror",lambda e:errs.append(str(e)[:200]));L=[];pg.on("request",lambda r:L.append(r.post_data or "") if r.method=="POST" else None)
            await pg.goto("http://127.0.0.1:8765/");await pg.evaluate("localStorage.setItem('sfpView','exec');localStorage.setItem('sfpExSym','US500')");await pg.reload();await pg.wait_for_timeout(30000)
            rows=await pg.evaluate("Object.fromEntries([...document.querySelectorAll('.mkr')].map(e=>[e.dataset.mk,[e.querySelector('.mkp').textContent,e.querySelector('.mkq').textContent]]))")
            n=sum(1 for b in L if "GBPUSD_15m_ET.csv" in b)
            c1=rows["GBPUSD"]==["—",""];c2=all(v[0]!="—" for k,v in rows.items() if k!="GBPUSD");c3=n<=1;c4=not errs
            print("GBPUSD row",rows["GBPUSD"],"others filled",c2,"GBPUSD_15m requests",n,"page errors",errs)
            ok=c1 and c2 and c3 and c4;await br.close()
    finally:shutil.move(BK,F)
    print("OVERALL","PASS" if ok else "FAIL")
asyncio.run(main())

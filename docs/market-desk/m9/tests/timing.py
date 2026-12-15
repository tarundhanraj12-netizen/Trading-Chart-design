"""M9 T-17 cost: time to first chart paint (EX.bars>0 after navigation) and to all rows filled, extra requests/bytes. usage: timing.py <tag> <runs>  (browser test, test data)"""
import asyncio,json,sys,time
from playwright.async_api import async_playwright
TAG=sys.argv[1];N=int(sys.argv[2]);O="<work>/harness/out/m9/"
async def one(p):
    br=await p.chromium.launch(executable_path="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome");pg=await br.new_page(viewport={"width":1440,"height":928})
    await pg.goto("http://127.0.0.1:8765/");await pg.evaluate("localStorage.setItem('sfpView','exec');localStorage.setItem('sfpExSym','US500');localStorage.setItem('sfpExTf','m15')")
    reqs=[];tasks=[]
    async def on_resp(r):
        if r.request.method=="POST" and "/api/fs/readFile" in r.url:
            try:b=await r.body();reqs.append((r.request.post_data or "",len(b),time.time()))
            except Exception:pass
    pg.on("response",lambda r:tasks.append(asyncio.ensure_future(on_resp(r))))
    t0=time.time();await pg.reload()
    await pg.wait_for_function("window.__T&&__T.EX&&__T.EX.chart&&__T.EX.bars.length>0",timeout=30000,polling=20)
    tp=(time.time()-t0)*1000
    full=None
    try:
        await pg.wait_for_function("document.querySelectorAll('.mkp.na').length<=%d"%10**6 if False else "window.__T.S.view==='exec'",timeout=1000)
        for i in range(60):
            n=await pg.evaluate("[...document.querySelectorAll('.mkp')].filter(e=>e.textContent!=='—').length")
            if n>=int(sys.argv[3]) :
                full=(time.time()-t0)*1000;break
            await pg.wait_for_timeout(500)
    except Exception as e:pass
    await pg.wait_for_timeout(3000);await asyncio.gather(*tasks,return_exceptions=True)
    filled=await pg.evaluate("[...document.querySelectorAll('.mkp')].filter(e=>e.textContent!=='—').length")
    await br.close()
    csv=[r for r in reqs if ".csv" in r[0]]
    return {"paint_ms":round(tp),"rows_filled_ms":round(full) if full else None,"filled":filled,"csv_reads":len(csv),"csv_bytes":sum(r[1] for r in csv),"all_reads":len(reqs)}
async def main():
    R=[]
    async with async_playwright() as p:
        for i in range(N):R.append(await one(p));print(R[-1],flush=True)
    json.dump(R,open(O+f"timing_{TAG}.json","w"),indent=1)
    s=sorted(r["paint_ms"] for r in R);print(TAG,"paint ms median",s[len(s)//2],"min",s[0],"max",s[-1])
asyncio.run(main())

"""M9 click check (browser test, test data, fake home): a watchlist row (expanded card, collapsed strip) gives the same state snapshot as the M7 asset-list row.
Four runs with the same asset sequence on fresh pages: list/exp, row/exp, list/strip, row/strip. Compared: A==B, C==D. out/m9/click.json"""
import asyncio,json,sys
from playwright.async_api import async_playwright
CHROME="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome";O="<work>/harness/out/m9/"
SNAP=r"""(()=>{const E=__T.EX,S=__T.S,r=E.chart?E.chart.timeScale().getVisibleLogicalRange():null,h=__T.DRW.hosts.ex;
 const rd=x=>x==null?null:+(+x).toFixed(3);let pr=null;try{pr=[rd(E.series.coordinateToPrice(0)),rd(E.series.coordinateToPrice(E.chart.paneSize().height-1))]}catch(e){}
 const sb=document.querySelector('.exscb');
 return {sym:E.sym,tf:E.tf,nb:E.bars.length,auto:E.chart?E.chart.priceScale('right').options().autoScale:null,lab:sb?sb.textContent.replace(/[▾\s]/g,''):null,
  range:r?[rd(r.from),rd(r.to)]:null,price:pr,rp:E.rp?{t:E.rp.t,n:E.bars.length,play:!!E.rp.timer}:null,pick:!!E.rpPick,as:!!S.exAs,lay:S.exLay,sc:!!S.exSc,more:!!S.exMore,
  ls:[localStorage.getItem('sfpExSym'),localStorage.getItem('sfpExTf'),localStorage.getItem('sfpExL')],hide:__T.DRW.hide,focus:!!S.exFocus,hist:__T.DK.hist.length,
  svg:h&&h.svg?h.svg.innerHTML.length:null,tfOn:[...document.querySelectorAll('[data-extf].on')].map(b=>b.dataset.extf),fib:[E.fib,E.fibA,E.fibH],view:S.view,
  legend:(document.querySelector('.exlg')||{textContent:''}).textContent.slice(0,40),on:[...document.querySelectorAll('[data-mk].on')].map(e=>e.dataset.mk),
  assetBtn:(document.querySelector('.tba')||{textContent:''}).textContent}})()"""
async def run(mode,strip):
    R={}
    async with async_playwright() as p:
        br=await p.chromium.launch(executable_path=CHROME);pg=await br.new_page(viewport={"width":1440,"height":928});errs=[];pg.on("pageerror",lambda e:errs.append(str(e)[:200]))
        await pg.goto("http://127.0.0.1:8765/");await pg.evaluate("localStorage.setItem('sfpView','exec');localStorage.setItem('sfpExSym','US500');localStorage.setItem('sfpExTf','m15');localStorage.setItem('sfpExL','%s')"%("1" if strip else ""));await pg.reload()
        await pg.wait_for_function("window.__T&&__T.EX&&__T.EX.chart&&__T.EX.bars.length>0",timeout=30000);await pg.wait_for_timeout(2500)
        A=await pg.evaluate("__T.F.assets()")
        async def lst(a):
            await pg.click('[data-act="exas"]');await pg.click(f'.exas [data-exsym="{a}"]');await pg.mouse.move(2,2);await pg.wait_for_timeout(1800)
        for a in A:
            await lst("US500" if a!="US500" else "EURUSD");await pg.wait_for_timeout(500)
            if mode=="list":await lst(a)
            else:
                sel=f'.lsm[data-exsym="{a}"]' if strip else f'.mkr[data-exsym="{a}"]'
                await pg.click(sel);await pg.mouse.move(2,2);await pg.wait_for_timeout(1800)
            await pg.wait_for_timeout(900);R[a]=await pg.evaluate(SNAP)
        R["_errs"]=errs;await br.close()
    return R
async def main():
    res={};ok=True
    for strip in (0,1):
        a=await run("list",strip);b=await run("row",strip)
        d={k:(a[k],b[k]) for k in a if k!="_errs" and a[k]!=b[k]}
        # `on` (highlighted watchlist row) exists only in row snapshots of both runs -> same; assetBtn identical
        res["strip" if strip else "expanded"]={"assets":[k for k in a if k!="_errs"],"diff":d,"errs":[a["_errs"],b["_errs"]],"list":a,"row":b}
        print("strip" if strip else "expanded","assets",len(a)-1,"identical" if not d and not a["_errs"] and not b["_errs"] else "DIFF "+str(d)[:600])
        ok=ok and not d and not a["_errs"] and not b["_errs"]
    print("OVERALL","PASS" if ok else "FAIL")
    json.dump(res,open(O+"click.json","w"),indent=1,ensure_ascii=False)
asyncio.run(main())

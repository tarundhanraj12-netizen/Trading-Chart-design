import asyncio,sys,json
from playwright.async_api import async_playwright
tag=sys.argv[1]
SIZES=[("full",1920,1080),("1400",1400,900),("1180",1180,800),("half",960,1000)]
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path="/usr/bin/google-chrome",args=["--no-sandbox"])
        out={}
        for nm,w,h in SIZES:
            pg=await b.new_page(viewport={"width":w,"height":h});errs=[];pg.on("pageerror",lambda e:errs.append(str(e)))
            await pg.add_init_script("localStorage.setItem('sfpView','exec');localStorage.removeItem('sfpExPs');localStorage.setItem('sfpExTf','m15');localStorage.setItem('sfpExSym','US500');localStorage.removeItem('sfpExSide')"+(";localStorage.setItem('sfpNavC','1')" if len(sys.argv)>2 and nm in ("1180","half") else ""))
            await pg.goto("http://127.0.0.1:8765/");await pg.wait_for_timeout(8000);await pg.select_option("[data-exsel]","US500");await pg.wait_for_timeout(2500)
            await pg.evaluate("__T.EX.chart.timeScale().setVisibleLogicalRange({from:__T.EX.bars.length-120,to:__T.EX.bars.length+20})");await pg.wait_for_timeout(600)
            m=await pg.evaluate("""(()=>{const r=e=>e?e.getBoundingClientRect():null,q=s=>document.querySelector(s);const ch=r(q('.exch')),rail=r(q('.exrail')),tb=r(q('.extb')),lg=r(q('.exlg'));
              const ts=__T.EX.chart.timeScale(),r0=ts.getVisibleLogicalRange();let firstVisibleX=null;for(let i=Math.ceil(r0.from);i<r0.to;i++){const x=ts.logicalToCoordinate(i);if(x!=null&&x>=0){firstVisibleX=ch.left+x;break}}
              return {chartW:Math.round(ch.width),chartLeft:Math.round(ch.left),railRight:rail?Math.round(rail.right):null,firstCandleX:firstVisibleX&&Math.round(firstVisibleX),candlesUnderRail:rail&&firstVisibleX!=null&&firstVisibleX<rail.right,toolbarH:Math.round(tb.height),toolbarOverflow:q('.extb').scrollWidth>q('.extb').clientWidth+1,legendW:Math.round(lg.width),legendH:Math.round(lg.height)}})()""")
            await pg.screenshot(path=f"/tmp/t/ux/{tag}-{nm}.png")
            # select a drawing (the hline) and measure the bar vs price axis and legend
            sel=await pg.evaluate("(()=>{const H=__T.DRW.hosts.ex;const d=Object.values(__T.DK.drw).find(d=>d.sym==='US500'&&d.type==='rect');if(!d)return null;const e=H.svg.querySelector('[data-did=\"'+d.id+'\"].fill');if(!e)return null;const r=e.getBoundingClientRect();return [r.left+4,r.top+4]})()")
            if sel:
                await pg.mouse.click(*sel);await pg.wait_for_timeout(400)
                m["drawBar"]=await pg.evaluate("""(()=>{const b=document.querySelector('.exbox .drwbar'),lg=document.querySelector('.exlg'),ch=document.querySelector('.exch').getBoundingClientRect();if(!b||b.hidden)return 'not shown';const r=b.getBoundingClientRect(),l=lg.getBoundingClientRect(),axisLeft=ch.right-60;
                  const ov=(a,c)=>!(a.right<=c.left||c.right<=a.left||a.bottom<=c.top||c.bottom<=a.top);return {w:Math.round(r.width),h:Math.round(r.height),overAxis:r.right>axisLeft,overLegend:ov(r,l)}})()""")
                await pg.screenshot(path=f"/tmp/t/ux/{tag}-{nm}-selected.png")
            m["errors"]=errs[:2];out[nm]=m;print(nm,json.dumps(m));await pg.close()
        await b.close()
asyncio.run(main())

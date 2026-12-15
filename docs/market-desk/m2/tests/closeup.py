"""M2 close-up: Chart tab, ICT Everything (all options) + Zones + positions + one drawing per palette colour (incl. near-black #131722).
usage: closeup.py <tag> -> out/m2/closeup_<tag>.png (clip of the chart card at 1440x900). Test home only."""
import asyncio,json,sys
from playwright.async_api import async_playwright
TAG=sys.argv[1];OUT="<work>/harness/out/m2"
PAL=["#2962ff","#f23645","#089981","#ff9800","#9c27b0","#00bcd4","#787b86","#131722"]
async def main():
    async with async_playwright() as p:
        br=await p.chromium.launch(executable_path="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome");pg=await br.new_page(viewport={"width":1440,"height":900})
        ict=json.dumps(dict(fill=True,asia2=True,lop=True,eop=True,nyopp=True,eopp=True,aftpp=True,wo=True,mo=True,cbdr=True,asia=True,flout=True,sd=True,sdn=2,tbl=True,dow=True))
        await pg.add_init_script(f"localStorage.setItem('sfpView','exec');localStorage.setItem('sfpIct',{json.dumps(ict)});localStorage.setItem('sfpExTf','m15');localStorage.setItem('sfpExSym','US500')")
        await pg.goto("http://127.0.0.1:8765/");await pg.wait_for_timeout(6500)
        b=await pg.evaluate("(()=>{const a=__T.EX.bars,n=a.length;return {t:[a[n-150].time,a[n-110].time,a[n-70].time,a[n-30].time],P:a[n-1].close,tl:a[n-1].time}})()")
        P=b["P"]
        for i,c in enumerate(PAL):
            o=dict(type="trend",sym="US500",t1=b["t"][0]+i*600,p1=P*(1.0065-0.0016*i),t2=b["t"][1]+i*900,p2=P*(1.0065-0.0016*i-0.0012),color=c,text="" if i!=7 else "ink",lock=False)
            await pg.evaluate("(async([id,o])=>{await fetch('/api/set',{method:'POST',headers:{'Content-Type':'application/json','X-SFP':'1'},body:JSON.stringify({path:'drawings/'+id+'_'+o.sym,data:o})})})(%s)"%json.dumps([f"c{i}",o]))
        o=dict(type="fib",sym="US500",t1=b["t"][2],p1=P*1.02,t2=b["t"][3],p2=P*0.985,color="#787b86",text="",f705=True,lock=False);await pg.evaluate("(async([id,o])=>{await fetch('/api/set',{method:'POST',headers:{'Content-Type':'application/json','X-SFP':'1'},body:JSON.stringify({path:'drawings/'+id+'_'+o.sym,data:o})})})(%s)"%json.dumps(["cfib",o]))
        o=dict(type="text",sym="US500",t1=b["t"][1],p1=P*1.0105,t2=b["t"][1],p2=P*1.0105,color="#9c27b0",text="Purple text",lock=False);await pg.evaluate("(async([id,o])=>{await fetch('/api/set',{method:'POST',headers:{'Content-Type':'application/json','X-SFP':'1'},body:JSON.stringify({path:'drawings/'+id+'_'+o.sym,data:o})})})(%s)"%json.dumps(["ctx",o]))
        await pg.reload();await pg.wait_for_timeout(6500)
        await pg.evaluate("(()=>{const n=__T.EX.bars.length;__T.EX.chart.timeScale().setVisibleLogicalRange({from:n-170,to:n+18})})()");await pg.wait_for_timeout(1500)
        r=await pg.evaluate("(r=>[r.left,r.top,r.width,r.height])(document.querySelector('.exbox').getBoundingClientRect())")
        await pg.screenshot(path=f"{OUT}/closeup_{TAG}.png",clip=dict(x=r[0],y=r[1],width=r[2],height=r[3]))
        print("ok",r);await br.close()
asyncio.run(main())

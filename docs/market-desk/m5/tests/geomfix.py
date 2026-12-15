"""M2 checks G (geometry identical, colour/opacity stripped), S (stored drawings byte-identical after render) and U4 (paint-time ink).
usage: geom.py <tag>   -> out/m2/geom_<tag>.json (dumps) + printed S/U4 results. Test home only (fake HOME), server on 8765 started by srv.sh."""
import asyncio,json,re,sys,calendar,hashlib
from playwright.async_api import async_playwright
TAG=sys.argv[1]; OUT="<home>/development/market-desk-work/harness/out/m5"
MODE=sys.argv[2] if len(sys.argv)>2 else "cand"   # base: force the chart box to the candidate size (864x584 at 1440x928) so the plot is identical (800x554)
FIX="document.addEventListener('DOMContentLoaded',()=>{const s=document.createElement('style');s.textContent='.exw2 .exbox{width:864px!important;height:584px!important;flex:none}';document.head.appendChild(s)})"
JOURNAL="<home>/development/market-desk-work/fh/SFP Journal/local-journal/journal-data.json"
CHROME="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
PAL=["#2962ff","#f23645","#089981","#ff9800","#9c27b0","#00bcd4","#787b86","#131722"]
STRIP=lambda h:re.sub(r'\s(?:fill|stroke|fill-opacity|stroke-opacity|opacity|stop-color)="[^"]*"','',re.sub(r'(?:color|background)\s*:[^;"]*;?','',h))
def stored():
    d=json.load(open(JOURNAL));return {k:d[k] for k in sorted(d) if k.startswith("drawings/") or k.startswith("positions/")}
async def main():
    async with async_playwright() as p:
        br=await p.chromium.launch(executable_path=CHROME);pg=await br.new_page(viewport={"width":1440,"height":928})
        errs=[];pg.on("pageerror",lambda e:errs.append(str(e)[:200]))
        ict=json.dumps(dict(fill=True,asia2=True,lop=True,eop=True,nyopp=True,eopp=True,aftpp=True,wo=True,mo=True,cbdr=True,asia=True,flout=True,sd=True,sdn=2,tbl=True,dow=True))
        (await pg.add_init_script(FIX)) if MODE=="base" else None
        await pg.add_init_script(f"localStorage.setItem('sfpExSide','1');localStorage.setItem('sfpView','exec');localStorage.setItem('sfpIct',{json.dumps(ict)});localStorage.setItem('sfpExTf','m15')")
        res={"tag":TAG};dumps={}
        POST="(async([id,o])=>{await fetch('/api/set',{method:'POST',headers:{'Content-Type':'application/json','X-SFP':'1'},body:JSON.stringify({path:'drawings/'+id+'_'+o.sym,data:o})})})(%s)"
        for sym in ["US500","EURUSD"]:   # phase 1: inject test drawings (all tools x palette incl. near-black) into the TEST journal
            await pg.goto("http://127.0.0.1:8765/");await pg.wait_for_timeout(6500);await pg.select_option("[data-exsel]",sym);await pg.wait_for_timeout(2500)
            b=await pg.evaluate("(()=>{const a=__T.EX.bars;return [a[a.length-60].time,a[a.length-5].time,a[a.length-1].close,a.length]})()");t1,t2,P=b[0],b[1],b[2]
            types=[("trend",{}),("ray",{}),("ext",{}),("arrow",{}),("rect",{}),("channel",{"off":P*0.002}),("fib",{"f705":True,"fext":True}),("prange",{}),("drange",{})]
            for i,(ty,ex) in enumerate(types):
                for j,c in enumerate(PAL):
                    if j>1 and ty not in("trend","rect","fib","channel"):continue
                    o=dict(type=ty,sym=sym,t1=t1+j*900,p1=P*(1-0.002-0.0004*i),t2=t2-j*900,p2=P*(1+0.002-0.0004*i-0.0002*j),color=c,text="L" if j==0 else "",lock=False,**ex)
                    await pg.evaluate(POST%json.dumps([f"m2{ty}{j}",o]))
            for j,c in enumerate(PAL):
                for ty in("hline","vline","hray","text"):
                    o=dict(type=ty,sym=sym,t1=t1+j*1800,p1=P*(1+0.003-0.0006*j),t2=t1+j*1800,p2=P*(1+0.003-0.0006*j),p=P*(1+0.003-0.0006*j),color=c,text="Tx" if ty=="text" else "",lock=False)
                    await pg.evaluate(POST%json.dumps([f"m2{ty}{j}",o]))
        await pg.wait_for_timeout(1500);before=stored();res["stored_count_before"]=len(before)
        for sym in ["US500","EURUSD"]:   # phase 2: render + dump
            await pg.goto("http://127.0.0.1:8765/");await pg.wait_for_timeout(6500);await pg.select_option("[data-exsel]",sym);await pg.wait_for_timeout(2500)
            for tf in ["m15","h1"]:
                await pg.click(f'[data-extf="{tf}"]');await pg.wait_for_timeout(2500)
                await pg.evaluate("(()=>{const H=__T.DRW.hosts.ex,G=__T.E.drwGeo(H);const ts=Object.values(__T.DK.drw).filter(d=>d.sym===__T.EX.sym).flatMap(d=>[d.t1,d.t2].filter(Boolean));const L=ts.map(t=>__T.E.drwL(G,t));const a=Math.min(...L),z=Math.max(...L),m=Math.max(4,(z-a)*0.15);__T.EX.chart.timeScale().setVisibleLogicalRange({from:a-m,to:z+m})})()")
                await pg.wait_for_timeout(1200)
                d=await pg.evaluate("({ov:document.querySelector('.exov').innerHTML,drw:__T.DRW.hosts.ex.svg.innerHTML,tbl:(document.querySelector('.extbl')||{}).innerHTML||'',n:__T.DRW.hosts.ex.svg.children.length})")
                dumps[f"{sym}_{tf}"]={"ov":STRIP(d["ov"]),"drw":STRIP(d["drw"]),"tbl":STRIP(d["tbl"]),"n":d["n"],"raw_ov_len":len(d["ov"])}
                if sym=="US500" and tf=="m15":
                    await pg.screenshot(path=f"{OUT}/chart_{TAG}.png")
                    res["U4_paint_colours_by_stored_colour"]=await pg.evaluate("""(()=>{const sv=__T.DRW.hosts.ex.svg,o={};for(const d of Object.values(__T.DK.drw)){if(d.sym!=='US500'||!d.id.startsWith('m2'))continue;if(!['trend','rect','hline','vline'].includes(d.type))continue;const e=sv.querySelector('[data-did="'+d.id+'"]:not(.hit):not(.ns)');if(!e)continue;const v=e.getAttribute('stroke')||e.getAttribute('fill')||'?';(o[d.color]=o[d.color]||new Set()).add(v)}
                      return Object.fromEntries(Object.entries(o).map(([k,v])=>[k,[...v]]))})()""")
        try:   # swatch for the near-black colour is shown light and labelled
            await pg.goto("http://127.0.0.1:8765/");await pg.wait_for_timeout(6500);await pg.select_option("[data-exsel]","US500");await pg.wait_for_timeout(2500)
            await pg.evaluate("(()=>{const H=__T.DRW.hosts.ex,G=__T.E.drwGeo(H);const ts=Object.values(__T.DK.drw).filter(d=>d.sym===__T.EX.sym).flatMap(d=>[d.t1,d.t2].filter(Boolean));const L=ts.map(t=>__T.E.drwL(G,t));const a=Math.min(...L),z=Math.max(...L),m=Math.max(4,(z-a)*0.15);__T.EX.chart.timeScale().setVisibleLogicalRange({from:a-m,to:z+m})})()");await pg.wait_for_timeout(1000)
            bb=await pg.evaluate("(()=>{const e=__T.DRW.hosts.ex.svg.querySelector('line.hit[data-did=\"m2trend0_US500\"]');const r=e.getBoundingClientRect();return [r.left+r.width/2,r.top+r.height/2]})()")
            await pg.mouse.click(*bb);await pg.wait_for_timeout(600)
            res["swatches"]=await pg.evaluate("[...document.querySelectorAll('.dsw button')].map(b=>[b.dataset.dbc,b.getAttribute('aria-label'),b.style.backgroundColor])")
        except Exception as e: res["swatches"]="not reached: "+str(e)[:100]
        # every tab rendered on its own page (the init script of the first page forces the Chart tab), desk drawings dumped
        for v in ["plan","charts","cal","study","exec","desk","week","review","insights"]:
            q=await br.new_page(viewport={"width":1440,"height":900});q.on("pageerror",lambda e:errs.append(str(e)[:200]))
            await q.add_init_script(f"localStorage.setItem('sfpView','{v}');localStorage.setItem('sfpIct',{json.dumps(ict)});localStorage.setItem('sfpExSym','US500');localStorage.setItem('sfpExTf','m15')")
            await q.goto("http://127.0.0.1:8765/");await q.wait_for_timeout(7000)
            if v=="desk":
                d=await q.evaluate("(()=>{const s=document.querySelector('#dk svg.drw');return {drw:s?s.innerHTML:'',n:s?s.children.length:-1}})()")
                dumps["desk"]={"drw":STRIP(d["drw"]),"n":d["n"]};await q.screenshot(path=f"{OUT}/desk_{TAG}.png")
            await q.close()
        after=stored()
        res["S_drawings_positions_identical"]=(json.dumps(before,sort_keys=True)==json.dumps(after,sort_keys=True))
        res["S_sha_before"]=hashlib.sha256(json.dumps(before,sort_keys=True).encode()).hexdigest()[:16];res["S_sha_after"]=hashlib.sha256(json.dumps(after,sort_keys=True).encode()).hexdigest()[:16]
        res["S_has_131722"]=any(v.get("color")=="#131722" for v in after.values() if isinstance(v,dict))
        res["errors"]=errs
        json.dump(dumps,open(f"{OUT}/geom_{TAG}.json","w"),indent=0);json.dump(res,open(f"{OUT}/geom_{TAG}_res.json","w"),indent=1)
        print(json.dumps(res,indent=1));print({k:(v.get("n"),len(v.get("ov",""))+len(v.get("drw",""))) for k,v in dumps.items()})
        await br.close()
asyncio.run(main())

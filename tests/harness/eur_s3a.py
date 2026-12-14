import asyncio,json
from playwright.async_api import async_playwright
MATRIX=r"""(()=>{const H=__T.DRW.hosts.ex,E=__T.E,G=E.drwGeo(H),FO0={rect:.18,channel:.10,fib:.06,prange:.12,drange:.12,text:0};const res=[];const P=new DOMParser();
 const strip=el=>{const o=[];el.querySelectorAll('*').forEach(e=>{if(e.tagName==='g'&&e.hasAttribute('stroke-opacity')&&e.parentNode===el)return;const a=[...e.attributes].filter(x=>!/opacity/.test(x.name)).map(x=>x.name+'='+x.value).join(' ');o.push(e.tagName+' '+a+' '+e.textContent.length)});return o.join('\n')};
 const parse=s=>P.parseFromString('<svg xmlns="http://www.w3.org/2000/svg">'+s+'</svg>','image/svg+xml').documentElement;
 const eff=(e,attr)=>{let n=e;while(n&&n.getAttribute){const v=n.getAttribute(attr);if(v!=null)return +v;n=n.parentNode}return 1};
 const seen={};
 for(const d0 of Object.values(__T.DK.drw)){if(d0.sym!=='EURUSD'||seen[d0.type])continue;seen[d0.type]=1;const hasF=FO0[d0.type]!=null;
   const base=parse(E.drwOne(H,G,Object.assign({},d0,{lo:undefined,fo:undefined}),false)),g0=strip(base);
   for(const lo of [.1,.5,1])for(const fo of (hasF?[0,.5,1]:[null])){const d=Object.assign({},d0,{lo});if(fo!=null)d.fo=fo;const el=parse(E.drwOne(H,G,d,false));
     const strokes=[...el.querySelectorAll('line,path,rect,polyline')].filter(e=>{const s=e.getAttribute('stroke');return s&&s!=='transparent'&&s!=='none'&&!e.classList.contains('pt')});
     const strokeOk=strokes.every(e=>Math.abs(eff(e,'stroke-opacity')-(d0.type==='text'?Math.max(lo,.3):lo))<1e-6);
     const texts=[...el.querySelectorAll('text')];const tExp=d0.type==='text'?Math.max(lo,.3):Math.max(lo,.6);const textOk=texts.every(e=>Math.abs(eff(e,'fill-opacity')-tExp)<1e-6||e.closest('[fill="#fff"]'));
     let fillOk=true,fills=0;if(hasF){for(const e of el.querySelectorAll('[fill-opacity]')){if(e.tagName==='g'||e.tagName==='text'||e.classList.contains('pt'))continue;if(d0.type==='text'&&e.classList.contains('fill'))continue;if(e.tagName==='path'&&d0.type!=='channel')continue;fills++;if(Math.abs(+e.getAttribute('fill-opacity')-fo)>1e-6)fillOk=false}if(d0.type==='text'&&fo===0)fillOk=fills===0}
     const geomSame=strip(el)===g0||d0.type==='text';
     res.push([d0.type,lo,fo,strokes.length,strokeOk,texts.length,textOk,fills,fillOk,geomSame])}}
 return res})()"""
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path="/usr/bin/google-chrome",args=["--no-sandbox"]);pg=await b.new_page(viewport={"width":1500,"height":950})
        errs=[];pg.on("pageerror",lambda e:errs.append(str(e)))
        await pg.add_init_script("localStorage.setItem('sfpView','exec');localStorage.removeItem('sfpExSide');localStorage.removeItem('sfpExPs');localStorage.setItem('sfpExSym','EURUSD');localStorage.setItem('sfpExTf','m15')")
        await pg.goto("http://127.0.0.1:8765/");await pg.wait_for_timeout(8000)
        await pg.select_option("[data-exsel]","EURUSD");await pg.wait_for_timeout(2500)
        await pg.evaluate("__T.EX.chart.timeScale().setVisibleLogicalRange({from:700,to:1010})");await pg.wait_for_timeout(1000)
        rows=await pg.evaluate(MATRIX)
        bad=[r for r in rows if not (r[4] and r[6] and r[8] and r[9])]
        print("matrix rows:",len(rows),"| failures:",len(bad));[print("  FAIL",r) for r in bad]
        print("tools covered:",sorted(set(r[0] for r in rows)))
        print("sample rows [type,line,fill,#strokes,strokeOk,#texts,textOk,#fills,fillOk,geometrySame]:");[print(" ",r) for r in rows if r[0] in("rect","fib","channel","text","prange") and r[1]!=1][:6]
        json.dump(rows,open("/tmp/t/matrix.json","w"))
        # rendered screenshots at three settings
        for lo,fo,nm in [(1,None,"a today"),(.5,.5,"b line 50 fill 50"),(.1,0,"c line 10 fill 0"),(1,1,"d line 100 fill 100")]:
            await pg.evaluate("(([lo,fo])=>{for(const d of Object.values(__T.DK.drw))if(d.sym==='EURUSD'){if(lo===1&&fo===null){delete d.lo;delete d.fo}else{d.lo=lo;d.fo=fo}}__T.DRW.ver++})(%s)"%json.dumps([lo,fo]));await pg.wait_for_timeout(500)
            await pg.screenshot(path=f"/tmp/t/s1/3A {nm}.png")
        await pg.evaluate("for(const d of Object.values(__T.DK.drw)){delete d.lo;delete d.fo}__T.DRW.ver++")
        print("errors:",errs[:4]);await b.close()
asyncio.run(main())

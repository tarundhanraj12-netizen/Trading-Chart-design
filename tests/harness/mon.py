import asyncio,json,sys
from playwright.async_api import async_playwright
tag=sys.argv[1]; syms=sys.argv[2:] or ["EURUSD"]
JS=r"""(()=>{const E=__T.EX,b=E.bars,ts=E.chart.timeScale(),H=__T.DRW.hosts.ex,G=__T.E.drwGeo(H),n=b.length-1;
 const U=(y,m,d,h,mi)=>Date.UTC(y,m-1,d,h||0,mi||0)/1000,mi=t=>{const d=new Date(t*1000);return d.getUTCFullYear()*12+d.getUTCMonth()},ms=k=>Date.UTC(Math.floor(k/12),k%12,1)/1000;
 const exp=t0=>{const t=t0+25200,k=mi(t),s=ms(k),len=ms(k+1)-s;return (k-mi(b[0].time))+(t-s)/len};
 const P=[["Feb 2024 (leap) 29th 12:00",U(2024,2,29,12)],["Mar 2024 1st 00:00",U(2024,3,1)],["Feb 2025 1st",U(2025,2,1)],["Feb 2025 14th 12:00",U(2025,2,14,12)],["Feb 2025 28th 12:00",U(2025,2,28,12)],["Feb 2025 28th 23:59",U(2025,2,28,23,59)],["Mar 2025 1st",U(2025,3,1)],
  ["Jan 2026 16th",U(2026,1,16)],["Jan 2026 31st 12:00",U(2026,1,31,12)],["Jan 2026 31st 23:59",U(2026,1,31,23,59)],["Dec 2025 31st 23:00",U(2025,12,31,23)],["Jan 2026 1st 00:00 (year boundary)",U(2026,1,1)],
  ["Dec 2026 31st 12:00 (last bar)",U(2026,12,31,12)],["Feb 2027 27th (future)",U(2027,2,27)],["Mar 2027 1st (future)",U(2027,3,1)],["Aug 2023 15th (before first bar)",U(2023,8,15)]];
 const bw=ts.logicalToCoordinate(1)-ts.logicalToCoordinate(0);
 const rows=P.map(([nm,t])=>{const e=exp(t),xe=(f=>{const a=ts.logicalToCoordinate(f),c=ts.logicalToCoordinate(f+1);return a+(e-f)*(c-a)})(Math.floor(e)),x1=__T.F.exX(t),l2=__T.E.drwL(G,t);const xd=G.X(t);return [nm,+e.toFixed(4),+(l2-e).toFixed(4),x1==null?null:+(x1-xe).toFixed(2),xd==null?null:+(xd-xe).toFixed(2)]});
 let worstRT=0,worstAt=null;for(let l=-3;l<=n+5;l+=0.05){const t=__T.E.drwTL(G,l),l2=__T.E.drwL(G,t);const d=Math.abs(l2-l);if(d>worstRT){worstRT=d;worstAt=+l.toFixed(2)}}
 return {bars:b.length,barWidthPx:+bw.toFixed(1),rows,roundTripWorstLogical:+worstRT.toFixed(4),roundTripWorstAt:worstAt}})()"""
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path="/usr/bin/google-chrome",args=["--no-sandbox"]);pg=await b.new_page(viewport={"width":1500,"height":950})
        errs=[];pg.on("pageerror",lambda e:errs.append(str(e)))
        await pg.add_init_script("localStorage.setItem('sfpView','exec');localStorage.removeItem('sfpExPs');localStorage.setItem('sfpExTf','mo1')")
        await pg.goto("http://127.0.0.1:8765/");await pg.wait_for_timeout(8000)
        for sym in syms:
            await pg.select_option("[data-exsel]",sym);await pg.wait_for_timeout(2500)
            await pg.evaluate("__T.EX.chart.timeScale().setVisibleLogicalRange({from:-4,to:__T.EX.bars.length+5})");await pg.wait_for_timeout(600)
            r=await pg.evaluate(JS)
            print(f"[{tag}] {sym}: bars {r['bars']}, bar width {r['barWidthPx']} px, drwTL->drwL round trip worst {r['roundTripWorstLogical']} bars at l={r['roundTripWorstAt']}")
            print("   timestamp | expected logical | drawing-engine logical error (bars) | exX error (px) | drawing X error (px)")
            for row in r["rows"]:print("  ",row)
        print("errors",errs[:3]);await b.close()
asyncio.run(main())

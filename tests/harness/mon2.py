import asyncio,json,sys
from playwright.async_api import async_playwright
sym=sys.argv[1]
SETUP=r"""(async sym=>{const U=(y,m,d,h)=>Date.UTC(y,m-1,d,h||0)/1000,P=__T.EX.bars[__T.EX.bars.length-1].close;
 const D=[{id:'monT1',type:'trend',t1:U(2025,2,14,12),p1:P*0.97,t2:U(2026,1,16),p2:P*1.03,color:'#2962ff'},
          {id:'monR1',type:'rect',t1:U(2024,2,29,12),p1:P*0.95,t2:U(2025,3,1),p2:P*0.92,color:'#ff9800'},
          {id:'monT2',type:'trend',t1:U(2025,12,31,23),p1:P*1.05,t2:U(2027,2,27),p2:P*1.08,color:'#f23645'},
          {id:'monV1',type:'vline',t1:U(2026,1,31,12),color:'#089981'}];
 for(const d of D){const o=Object.assign({sym,text:''},d);delete o.id;await fetch('/api/set',{method:'POST',headers:{'Content-Type':'application/json','X-SFP':'1'},body:JSON.stringify({path:'drawings/'+d.id,data:o})})}return D.length})"""
CHECK=r"""(()=>{const E=__T.EX,b=E.bars,ts=E.chart.timeScale(),H=__T.DRW.hosts.ex,G=__T.E.drwGeo(H);
 const mk=t=>{const d=new Date(t*1000);return d.getUTCFullYear()*12+d.getUTCMonth()},ms=k=>Date.UTC(Math.floor(k/12),k%12,1)/1000;
 const exp=t0=>{const t=t0+25200,k=mk(t),s=ms(k);return k-mk(b[0].time)+(t-s)/(ms(k+1)-s)};
 const X=l=>{const f=Math.floor(l),a=ts.logicalToCoordinate(f),c=ts.logicalToCoordinate(f+1);return a+(l-f)*(c-a)};
 const out={};let worst=0;const chk=(nm,got,t)=>{const e=X(exp(t)),d=Math.abs(got-e);worst=Math.max(worst,d);out[nm]=+d.toFixed(2)};
 const D=__T.DK.drw,q=id=>H.svg.querySelector('[data-did="'+id+'"].hit,[data-did="'+id+'"].fill');
 let e=q('monT1');if(e){chk('trend1 start',+e.getAttribute('x1'),D.monT1.t1);chk('trend1 end',+e.getAttribute('x2'),D.monT1.t2)}else out.trend1='not drawn';
 e=q('monR1');if(e){chk('rect left',+e.getAttribute('x'),D.monR1.t1);chk('rect right',+e.getAttribute('x')+ +e.getAttribute('width'),D.monR1.t2)}else out.rect='not drawn';
 e=q('monT2');if(e){chk('trend2 start (31 Dec 23:00)',+e.getAttribute('x1'),D.monT2.t1);chk('trend2 end (future Feb 2027)',+e.getAttribute('x2'),D.monT2.t2)}else out.trend2='not drawn';
 e=q('monV1');if(e){chk('vline 31 Jan 12:00',+e.getAttribute('x1'),D.monV1.t1)}else out.vline='not drawn';
 const r=ts.getVisibleLogicalRange();return {range:[+r.from.toFixed(1),+r.to.toFixed(1)],bars:b.length,worstPx:+worst.toFixed(2),errPx:out}})()"""
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path="/usr/bin/google-chrome",args=["--no-sandbox"]);pg=await b.new_page(viewport={"width":1500,"height":950})
        errs=[];pg.on("pageerror",lambda e:errs.append(str(e)))
        await pg.add_init_script("localStorage.setItem('sfpView','exec');localStorage.removeItem('sfpExPs');localStorage.setItem('sfpExTf','mo1');localStorage.setItem('sfpExSym','%s')"%sym)
        async def load():
            await pg.goto("http://127.0.0.1:8765/");await pg.wait_for_timeout(8000);await pg.select_option("[data-exsel]",sym);await pg.wait_for_timeout(2500)
        await load();await pg.evaluate(SETUP,sym);await load()
        await pg.evaluate("__T.EX.chart.timeScale().setVisibleLogicalRange({from:-3,to:__T.EX.bars.length+6})");await pg.wait_for_timeout(700)
        print(sym,"initial =>",json.dumps(await pg.evaluate(CHECK)));await pg.screenshot(path=f"/tmp/t/s1/M {sym} monthly drawings.png")
        await pg.evaluate("__T.EX.chart.timeScale().setVisibleLogicalRange({from:12,to:32})");await pg.wait_for_timeout(700)
        print(sym,"zoomed in =>",json.dumps(await pg.evaluate(CHECK)));await pg.screenshot(path=f"/tmp/t/s1/M {sym} monthly zoomed.png")
        await pg.evaluate("__T.EX.chart.timeScale().scrollToPosition(-9,false)");await pg.wait_for_timeout(700)
        print(sym,"panned =>",json.dumps(await pg.evaluate(CHECK)))
        # mouse wheel zoom + drag pan, as a user would
        box=await pg.evaluate("(r=>[r.left,r.top,r.width,r.height])(__T.EX.box.getBoundingClientRect())")
        await pg.mouse.move(box[0]+box[2]/2,box[1]+box[3]/2);await pg.mouse.wheel(0,-300);await pg.wait_for_timeout(500)
        await pg.mouse.down();await pg.mouse.move(box[0]+box[2]/2-150,box[1]+box[3]/2,steps=8);await pg.mouse.up();await pg.wait_for_timeout(700)
        print(sym,"wheel zoom + drag pan =>",json.dumps(await pg.evaluate(CHECK)))
        await load();await pg.evaluate("__T.EX.chart.timeScale().setVisibleLogicalRange({from:-3,to:__T.EX.bars.length+6})");await pg.wait_for_timeout(700)
        print(sym,"after reload =>",json.dumps(await pg.evaluate(CHECK)))
        # replay from Jun 2025
        await pg.click('[data-act="exreplay"]');await pg.wait_for_timeout(400)
        xy=await pg.evaluate("(()=>{const E=__T.EX,i=E.bars.findIndex(x=>new Date(x.time*1000).toISOString().startsWith('2025-06')),x=E.chart.timeScale().logicalToCoordinate(i),r=E.box.querySelector('.exch').getBoundingClientRect();return [r.left+x,r.top+r.height/2]})()")
        await pg.mouse.click(*xy);await pg.wait_for_timeout(1200)
        print(sym,"replay started at",await pg.evaluate("__T.EX.rp&&new Date(__T.EX.rp.t*1000).toISOString().slice(0,10)"),"| bars shown",await pg.evaluate("__T.EX.bars.length"))
        await pg.evaluate("__T.EX.chart.timeScale().setVisibleLogicalRange({from:-3,to:45})");await pg.wait_for_timeout(800)
        print(sym,"replay at Jun 2025 (later drawing points in the future area) =>",json.dumps(await pg.evaluate(CHECK)))
        await pg.screenshot(path=f"/tmp/t/s1/M {sym} monthly replay.png")
        # drag an endpoint with the mouse: it should land on a month and stay there after reload
        await pg.click('[data-rp="exit"]') if await pg.locator('[data-rp="exit"]').count() else None;await pg.wait_for_timeout(800)
        await pg.evaluate("__T.EX.chart.timeScale().setVisibleLogicalRange({from:-3,to:__T.EX.bars.length+6})");await pg.wait_for_timeout(700)
        c=await pg.evaluate("(()=>{const H=__T.DRW.hosts.ex,e=H.svg.querySelector('[data-did=\"monT1\"].hit'),r=H.svg.getBoundingClientRect();return [r.left+ +e.getAttribute('x1'),r.top+ +e.getAttribute('y1'),r.left+ +e.getAttribute('x2'),r.top+ +e.getAttribute('y2')]})()")
        await pg.mouse.click((c[0]+c[2])/2,(c[1]+c[3])/2);await pg.wait_for_timeout(300)
        h=await pg.evaluate("(()=>{const H=__T.DRW.hosts.ex,e=H.svg.querySelector('circle.pt[data-did=\"monT1\"][data-k=\"b\"]'),r=H.svg.getBoundingClientRect();return e?[r.left+ +e.getAttribute('cx'),r.top+ +e.getAttribute('cy')]:null})()")
        if h:
            await pg.mouse.move(*h);await pg.mouse.down();await pg.mouse.move(h[0]+61,h[1],steps=8);await pg.mouse.up();await pg.wait_for_timeout(600)
            t2=await pg.evaluate("new Date(__T.DK.drw.monT1.t2*1000).toISOString()")
            print(sym,"endpoint dragged +61 px: stored t2 =",t2,"| check =>",json.dumps(await pg.evaluate(CHECK)))
            await load();await pg.evaluate("__T.EX.chart.timeScale().setVisibleLogicalRange({from:-3,to:__T.EX.bars.length+6})");await pg.wait_for_timeout(700)
            print(sym,"dragged endpoint after reload: t2 =",await pg.evaluate("new Date(__T.DK.drw.monT1.t2*1000).toISOString()"),"=>",json.dumps(await pg.evaluate(CHECK)))
        else: print("no handle")
        print("errors",errs[:3]);await b.close()
asyncio.run(main())

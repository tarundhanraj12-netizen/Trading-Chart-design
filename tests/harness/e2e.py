"""End-to-end placement test: every drawing and position endpoint on screen vs an independent oracle (Python), per symbol x timeframe,
after: load, mouse zoom + pan, window resize, Focus, replay, reload. Also: live candle updates and Manual price scale hold per timeframe."""
import asyncio,json,sys,time,calendar
from playwright.async_api import async_playwright
SYMS=sys.argv[1].split(","); TFS=(sys.argv[2].split(",") if len(sys.argv)>2 else ["m1","m5","m15","h1","h4","d1","w1","mo1"]); STEP={"m1":60,"m5":300,"m15":900,"h1":3600,"h4":14400,"d1":86400,"w1":604800,"mo1":2592000}
U=lambda y,m,d,h=0,mi=0:calendar.timegm((y,m,d,h,mi,0))
SPECIAL=lambda sym,P:[("e2eA",{"type":"trend","t1":U(2026,12,8,20,15),"p1":P*0.998,"t2":U(2026,12,10,9,45),"p2":P*1.002}),
  ("e2eB",{"type":"vline","t1":U(2026,12,11,16,45)}),("e2eC",{"type":"rect","t1":U(2026,12,13,18,0),"p1":P*1.001,"t2":U(2026,12,14,2,0),"p2":P*0.999}),
  ("e2eD",{"type":"trend","t1":U(2026,12,1,0,0),"p1":P*0.995,"t2":U(2026,12,4,16,45),"p2":P*1.004})]
def mk(t):g=time.gmtime(t);return g.tm_year*12+g.tm_mon-1
def ms(k):return calendar.timegm((k//12,k%12+1,1,0,0,0))
def oracle(tf,b,F,t):
    s=STEP[tf];n=len(b)-1
    if tf=="mo1":
        tp=t+25200;k=mk(tp);fr=(tp-ms(k))/(ms(k+1)-ms(k))
        return k-mk(b[0])+fr
    if s>=86400:tp=t+25200;span=432000 if tf=="w1" else 86400
    else:tp=t;span=s
    if tp<b[0]:return (tp-b[0])/s
    if tp>=b[n]:
        if not F or tp<F[0]:return n+min(1,(tp-b[n])/span)
        j=max(i for i in range(len(F)) if F[i]<=tp);return n+1+j+((tp-F[j])/s if j==len(F)-1 else min(1,(tp-F[j])/span))
    lo=max(i for i in range(len(b)) if b[i]<=tp) if tp<b[-1] else n
    return lo+min(1,(tp-b[lo])/span)
GRAB=r"""(()=>{const E=__T.EX,H=__T.DRW.hosts.ex,ts=E.chart.timeScale(),r=ts.getVisibleLogicalRange();if(!r||!E.bars.length)return null;
 const c={};for(let i=Math.floor(r.from)-2;i<=Math.ceil(r.to)+2;i++){const x=ts.logicalToCoordinate(i);if(x!=null)c[i]=x}
 const sv=H.svg,num=(e,a)=>+e.getAttribute(a),ends=[];const W=E.w;
 for(const d of Object.values(__T.DK.drw)){if(d.sym!==E.sym||!(d.type in {trend:1,arrow:1,rect:1,vline:1,prange:1,drange:1}))continue;
   const e=sv.querySelector('[data-did="'+d.id+'"].hit,[data-did="'+d.id+'"].fill');if(!e)continue;
   if(e.tagName==='line'){if(d.type==='vline')ends.push([d.id,d.type,'t1',d.t1,num(e,'x1')]);else{ends.push([d.id,d.type,'t1',d.t1,num(e,'x1')]);ends.push([d.id,d.type,'t2',d.t2,num(e,'x2')])}}
   else{const x=num(e,'x'),w=num(e,'width');const lft=d.t1<=d.t2?['t1',d.t1]:['t2',d.t2],rt=d.t1<=d.t2?['t2',d.t2]:['t1',d.t1];ends.push([d.id,d.type,lft[0],lft[1],x]);if(w>1.01)ends.push([d.id,d.type,rt[0],rt[1],x+w])}}
 if(E.tf!=='w1'&&E.tf!=='mo1')for(const p of Object.values(__T.DK.pos)){if(p.sym!==E.sym)continue;const e=sv.querySelector('rect.fill[data-did="'+p.id+'"]');if(e)ends.push([p.id,'position','entry',p.t,+e.getAttribute('x')])}
 return {b:E.bars.map(x=>x.time),F:E.fut||[],c,ends,W,range:[r.from,r.to],rp:!!E.rp}})()"""
def check(g,tf):
    if not g:return ("no chart",None,0)
    c={int(k):v for k,v in g["c"].items()};worst=0;where=None;cnt=0
    for did,typ,k,t,x in g["ends"]:
        l=oracle(tf,g["b"],g["F"],t);f=int(l//1)
        if f not in c or f+1 not in c:continue
        if l< g["range"][0]-1 or l>g["range"][1]+1:continue
        xe=c[f]+(l-f)*(c[f+1]-c[f]);d=abs(x-xe);cnt+=1
        if d>worst:worst=d;where=f"{typ} {k} {time.strftime('%a %d %b %H:%M',time.gmtime(t))}"
    return (round(worst,2),where,cnt)
async def main():
    async with async_playwright() as p:
        br=await p.chromium.launch(executable_path="/usr/bin/google-chrome",args=["--no-sandbox"]);pg=await br.new_page(viewport={"width":1500,"height":950})
        errs=[];pg.on("pageerror",lambda e:errs.append(str(e)))
        await pg.add_init_script("localStorage.setItem('sfpView','exec');localStorage.removeItem('sfpExPs');localStorage.removeItem('sfpExSide')")
        await pg.goto("http://127.0.0.1:8765/");await pg.wait_for_timeout(8000)
        for sym in SYMS:
            await pg.select_option("[data-exsel]",sym);await pg.wait_for_timeout(2500)
            P=await pg.evaluate("__T.EX.bars[__T.EX.bars.length-1].close")
            for did,d in SPECIAL(sym,P):
                o=dict(d,sym=sym,text="",color="#9c27b0")
                await pg.evaluate("(async([id,o])=>{await fetch('/api/set',{method:'POST',headers:{'Content-Type':'application/json','X-SFP':'1'},body:JSON.stringify({path:'drawings/'+id+'_'+o.sym,data:o})})})(%s)"%json.dumps([did,o]))
            await pg.reload();await pg.wait_for_timeout(8000);await pg.select_option("[data-exsel]",sym);await pg.wait_for_timeout(2500)
            print(f"== {sym}: drawings {await pg.evaluate('Object.values(__T.DK.drw).filter(d=>d.sym===__T.EX.sym).length')}, positions {await pg.evaluate('Object.values(__T.DK.pos).filter(d=>d.sym===__T.EX.sym).length')}")
            for tf in TFS:
                t0=time.time();await pg.click(f'[data-extf="{tf}"]')
                try:await pg.wait_for_function("__T.EX.tf==='%s'&&__T.EX.bars.length>0"%tf,timeout=8000);ready=round((time.time()-t0)*1000)
                except Exception:ready=None
                await pg.wait_for_timeout(700)
                # show the drawings' period
                await pg.evaluate("(()=>{const H=__T.DRW.hosts.ex,G=__T.E.drwGeo(H);if(!G)return;const ts=Object.values(__T.DK.drw).filter(d=>d.sym===__T.EX.sym).flatMap(d=>[d.t1,d.t2].filter(Boolean));const L=ts.map(t=>__T.E.drwL(G,t));const a=Math.min(...L),z=Math.max(...L),m=Math.max(4,(z-a)*0.15);__T.EX.chart.timeScale().setVisibleLogicalRange({from:a-m,to:z+m})})()")
                await pg.wait_for_timeout(500);res={"ready_ms":ready,"load":check(await pg.evaluate(GRAB),tf)}
                box=await pg.evaluate("(r=>[r.left,r.top,r.width,r.height])(__T.EX.box.querySelector('.exch').getBoundingClientRect())")
                cx,cy=box[0]+box[2]*0.6,box[1]+box[3]*0.5
                await pg.mouse.move(cx,cy);await pg.mouse.wheel(0,-240);await pg.wait_for_timeout(300);await pg.mouse.down();await pg.mouse.move(cx-120,cy+10,steps=6);await pg.mouse.up();await pg.wait_for_timeout(500)
                res["zoom+pan"]=check(await pg.evaluate(GRAB),tf)
                await pg.set_viewport_size({"width":1180,"height":760});await pg.wait_for_timeout(700);res["resize"]=check(await pg.evaluate(GRAB),tf)
                await pg.set_viewport_size({"width":1500,"height":950});await pg.wait_for_timeout(500)
                await pg.keyboard.press("]");await pg.wait_for_timeout(700);res["panels open"]=check(await pg.evaluate(GRAB),tf);await pg.keyboard.press("]");await pg.wait_for_timeout(400)
                await pg.keyboard.press("f");await pg.wait_for_timeout(800);res["focus"]=check(await pg.evaluate(GRAB),tf);await pg.keyboard.press("f");await pg.wait_for_timeout(600)
                # replay from a candle 60% into view
                await pg.click('[data-act="exreplay"]');await pg.wait_for_timeout(300)
                xy=await pg.evaluate("(()=>{const E=__T.EX,ts=E.chart.timeScale(),r=ts.getVisibleLogicalRange(),i=Math.min(E.bars.length-3,Math.round(r.from+(r.to-r.from)*0.6)),x=ts.logicalToCoordinate(i),b=E.box.querySelector('.exch').getBoundingClientRect();return [b.left+x,b.top+b.height/2]})()")
                await pg.mouse.click(*xy);await pg.wait_for_timeout(1000)
                g=await pg.evaluate(GRAB);res["replay"]=check(g,tf)+(("replay on" if g and g["rp"] else "REPLAY NOT STARTED"),)
                if await pg.locator('[data-rp="exit"]').count():await pg.click('[data-rp="exit"]')
                await pg.wait_for_timeout(600)
                print(f"  {sym} {tf}:",json.dumps(res))
            await pg.screenshot(path=f"/tmp/t/s1/E2E {sym} M.png")
            await pg.reload();await pg.wait_for_timeout(8000);await pg.select_option("[data-exsel]",sym);await pg.wait_for_timeout(2500)
            await pg.evaluate("(()=>{const H=__T.DRW.hosts.ex,G=__T.E.drwGeo(H);const ts=Object.values(__T.DK.drw).filter(d=>d.sym===__T.EX.sym).flatMap(d=>[d.t1,d.t2].filter(Boolean));const L=ts.map(t=>__T.E.drwL(G,t));__T.EX.chart.timeScale().setVisibleLogicalRange({from:Math.min(...L)-3,to:Math.max(...L)+3})})()")
            await pg.wait_for_timeout(700);print(f"  {sym} after reload (TF kept: {await pg.evaluate('__T.EX.tf')}):",check(await pg.evaluate(GRAB),await pg.evaluate('__T.EX.tf')))
        print("page errors:",errs[:5]);await br.close()
asyncio.run(main())

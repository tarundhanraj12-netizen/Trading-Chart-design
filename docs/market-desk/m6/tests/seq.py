"""M6 S1-S5 order-independence tests. usage: seq.py <S1|S2|S3|S4|S5> <tag>. Test home only."""
import asyncio,json,sys,os,random,itertools
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from lib import *
MODE=sys.argv[1];TAG=sys.argv[2] if len(sys.argv)>2 else "cand"
res={"mode":MODE,"steps":0,"fail":[],"minT3count":99,"refits":0}
def bad(msg):
    res["fail"].append(msg);print("FAIL",msg,flush=True)
async def check(pg,code,label,do3=True):
    fl,raw=await flags(pg);res["steps"]+=1
    if fl!=code:bad(f"{label}: flags {fl} != {code}")
    pl=await plot(pg)
    if not t1(pl,code):bad(f"{label}: plot {pl} vs {EXP[code]}")
    r=await t5(pg)
    if not t5ok(r):bad(f"{label}: T5 {({k:r[k] for k in ('ov','off','clip','tov','tbOut','fill','underRail')})}")
    if do3:
        c=await t3(pg)
        if c[2]<4:
            res["refits"]+=1;c=await t3(pg,True)
        res["minT3count"]=min(res["minT3count"],c[2])
        if not t3ok(c):bad(f"{label}: T3 {c}")
    return pl
async def prep(pg):
    await pg.select_option("[data-exsel]","US500");await pg.wait_for_timeout(1500);await pg.click('[data-extf="m15"]');await settle(pg,900)
    await pg.evaluate(FIT);await settle(pg,400)
async def s12(pg,start):
    perms=list(itertools.permutations("LRB"));await goto_state(pg,start)
    for i,co in enumerate(perms):
        for j,eo in enumerate(perms):
            code=list(start);path=f"{'-'.join(co)}|{'-'.join(eo)}"
            await goto_state(pg,start);await prep(pg)
            first,second=(co,eo)
            for ph,order in enumerate((co,eo)):
                for k in order:
                    await toggle(pg,k);code["LRB".index(k)]^=1
                    await check(pg,tuple(code),f"{path} {'collapse' if (ph==0)==(start==(0,0,0)) else 'expand'} {k}")
            await settle(pg,100)
    print(MODE,"steps",res["steps"],"fails",len(res["fail"]),flush=True)
async def s3(pg):
    rnd=random.Random(20261215);code=[0,0,0];await prep(pg);log=[]
    for i in range(200):
        k=rnd.choice("LRB");await toggle(pg,k);code["LRB".index(k)]^=1;log.append(k)
        await check(pg,tuple(code),f"step {i+1} {k}",do3=((i+1)%10==0))
    res["seq"]="".join(log);res["final"]=code
    await pg.reload();await pg.wait_for_function("window.__T&&__T.EX&&__T.EX.chart&&__T.EX.bars.length>0",timeout=30000);await settle(pg,2500)
    fl,raw=await flags(pg);pl=await plot(pg);res["T4"]={"flags":fl,"ls":raw["ls"],"plot":pl,"ok":fl==tuple(code) and t1(pl,tuple(code))}
    if not res["T4"]["ok"]:bad(f"T4 {res['T4']}")
    print("S3 final",code,res["T4"],flush=True)
async def s4(pg):
    out={}
    # a) Replay running
    await pg.click('[data-act="exreplay"]');await pg.wait_for_timeout(300)
    xy=await pg.evaluate("(()=>{const E=__T.EX,ts=E.chart.timeScale(),r=ts.getVisibleLogicalRange(),i=Math.min(E.bars.length-3,Math.round(r.from+(r.to-r.from)*0.6)),x=ts.logicalToCoordinate(i),b=E.box.querySelector('.exch').getBoundingClientRect();return [b.left+x,b.top+b.height/2]})()")
    await pg.mouse.click(*xy);await pg.wait_for_timeout(1000)
    rp0=await pg.evaluate("__T.EX.rp?{t:__T.EX.rp.t,n:__T.EX.bars.length}:null");out["replay_started"]=bool(rp0)
    await pg.keyboard.press("Shift+ArrowRight");await pg.wait_for_timeout(300)
    rp1=await pg.evaluate("({t:__T.EX.rp.t,n:__T.EX.bars.length})");code=[0,0,0];ok=True;rows=[]
    for k in "LRBLRB":
        await toggle(pg,k);code["LRB".index(k)]^=1
        rp=await pg.evaluate("__T.EX.rp?{t:__T.EX.rp.t,n:__T.EX.bars.length,ui:!document.querySelector('.exrp').hidden}:null")
        pl=await plot(pg);same=rp and rp["t"]==rp1["t"] and rp["n"]==rp1["n"]
        rows.append([k,tuple(code),same,rp and rp["ui"],pl,t1(pl,tuple(code))]);ok&=bool(same and t1(pl,tuple(code)))
        c=await t3(pg)
        if c[0]!=0:ok=False;rows[-1].append(("T3",c))
    out["replay"]={"ok":ok,"rows":rows,"bar_t":rp1["t"]}
    if not ok:bad("replay toggle")
    await pg.click('[data-rp="exit"]') if await pg.locator('[data-rp="exit"]').count() else None
    await settle(pg,600);await goto_state(pg,(0,0,0));await settle(pg,500)
    # b) drawing selected
    await prep(pg);bx=await pg.evaluate("(()=>{const e=document.querySelector('[data-did=\"e2eA_US500\"].hit,[data-did=\"e2eA\"].hit')||document.querySelector('.exov [data-did].hit');if(!e)return null;const r=e.getBoundingClientRect();return [r.left+r.width/2,r.top+r.height/2,e.dataset.did]})()")
    out["sel_target"]=bx
    if bx:
        await pg.mouse.click(bx[0],bx[1]);await pg.wait_for_timeout(500)
        s0=await pg.evaluate("(()=>{const H=__T.DRW.hosts.ex;return H.sel||null})()");out["selected"]=s0
        okb=bool(s0);rows=[];code=[0,0,0]
        for k in "LRBLRB":
            await toggle(pg,k);code["LRB".index(k)]^=1
            s1=await pg.evaluate("__T.DRW.hosts.ex.sel||null");bar=await pg.evaluate("!!document.querySelector('.exbox .drwbar')&&document.querySelector('.exbox .drwbar').offsetParent!==null")
            rows.append([k,s1==s0,bar]);okb&=(s1==s0 and bar)
        out["selection"]={"ok":okb,"rows":rows}
        if not okb:bad("selection toggle")
        await pg.keyboard.press("Escape");await pg.wait_for_timeout(300)
    # c) mid-drag: pointer down on a rectangle, move, toggle a panel with the pointer still down, move more, release
    await goto_state(pg,(0,0,0));await prep(pg)
    PT="(()=>{const E=__T.EX;const d=Object.values(__T.DK.drw).find(d=>d.sym===E.sym&&d.id.startsWith('e2eC'));if(!d)return null;const e=document.querySelector('[data-did=\"'+d.id+'\"].fill');if(!e)return null;const r=e.getBoundingClientRect();return [r.left+r.width/2,r.top+r.height/2,d.id]})()"
    ST="(did=>{const d=__T.DK.drw[did];return d?{t1:d.t1,t2:d.t2,p1:d.p1,p2:d.p2,drag:!!__T.DRW.hosts.ex.drag}:null})"
    bx=await pg.evaluate(PT)
    if bx:
        did=bx[2];prev=await pg.evaluate(ST+"('%s')"%did);out["drag_start"]=prev
        for key in "LRBLRB":
            await pg.evaluate(FIT);await settle(pg,400);bx=await pg.evaluate(PT)
            if not bx:bad("drag target not visible");break
            await pg.mouse.move(bx[0],bx[1]);await pg.mouse.down();await pg.mouse.move(bx[0]+25,bx[1]+10,steps=4)
            dr=await pg.evaluate("!!__T.DRW.hosts.ex.drag")
            if key=="R":await pg.keyboard.press("]")
            else:await pg.evaluate("s=>document.querySelector(s).click()",SEL[key])
            await settle(pg,500);dr2=await pg.evaluate("!!__T.DRW.hosts.ex.drag")
            await pg.mouse.move(bx[0]+45,bx[1]+20,steps=4);await pg.mouse.up();await settle(pg,600)
            st=await pg.evaluate(ST+"('%s')"%did)
            fin=all(st and isinstance(st[k],(int,float)) and st[k]==st[k] for k in ("t1","t2","p1","p2")) and not st["drag"]
            moved=st!=prev
            # the stored copy equals the in-memory one
            jr=json.load(open(JOURNAL));sd=jr.get("drawings/"+did)
            stored_eq=bool(sd) and all(abs(sd[k]-st[k])<1e-9 for k in ("t1","t2","p1","p2"))
            out.setdefault("drag",[]).append({"key":key,"was_dragging":dr,"drag_after_toggle":dr2,"state":st,"moved":moved,"clean":fin,"stored_equals_memory":stored_eq})
            if not fin or not dr or not stored_eq:bad(f"drag toggle {key} {out['drag'][-1]}")
            prev=st
        c=await t3(pg,True);out["drag_T3"]=c
        if c[0]!=0:bad(f"drag T3 {c}")
    res["S4"]=out;print(json.dumps(out)[:1500],flush=True)
async def s5(pg):
    out=[];code=[0,0,0]
    for first in ("L","R","B"):
        await goto_state(pg,(0,0,0));code=[0,0,0]
        await toggle(pg,first);code["LRB".index(first)]^=1
        for sym,tf in (("EURUSD","h1"),("US500","d1"),("EURUSD","m15")):
            await pg.select_option("[data-exsel]",sym);await pg.wait_for_timeout(2000);await pg.click(f'[data-extf="{tf}"]');await pg.wait_for_function("__T.EX.tf==='%s'&&__T.EX.bars.length>0"%tf,timeout=10000);await settle(pg,900)
            await check(pg,tuple(code),f"{first} then {sym} {tf}",do3=False);c=await t3(pg,True)
            if not t3ok(c):bad(f"S5 {first} {sym} {tf} T3 {c}")
            out.append([first,sym,tf,c])
        await toggle(pg,first);code["LRB".index(first)]^=1
        await check(pg,tuple(code),f"{first} back",do3=False);c=await t3(pg,True)
        if not t3ok(c):bad(f"S5 {first} back T3 {c}")
        out.append([first,"back",c])
    res["S5"]=out;print(out,flush=True)
async def main():
    async with async_playwright() as pw:
        br,pg,errs=await launch(pw);await goto(pg);await seed(pg);before=stored()
        if MODE=="S1":await s12(pg,(0,0,0))
        elif MODE=="S2":await s12(pg,(1,1,1))
        elif MODE=="S3":await s3(pg)
        elif MODE=="S4":await s4(pg)
        elif MODE=="S5":await s5(pg)
        res["page_errors"]=errs
        if MODE!="S4":res["stored_identical"]=(stored()==before)
        else:res["stored_after"]="see S4 drag rows (a drag may legitimately move a drawing)"
        await br.close()
    json.dump(res,open(f"{OUT}/{MODE}_{TAG}.json","w"),indent=1)
    print(MODE,"DONE steps",res["steps"],"fails",len(res["fail"]),"errors",res["page_errors"],"minT3count",res["minT3count"])
asyncio.run(main())

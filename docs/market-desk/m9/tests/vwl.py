"""M9 V (browser test, test data): the MARKETS card / strip against the boards at 1440 (board coords = app coords - 28 px Mac drag strip). Limit +-4 px.
usage: vwl.py <tag> ; out/m9/v_<tag>.json + png (expanded, strip). Board numbers derived from design/mockup/gen2.py (left column code) AND checked on the board PNGs."""
import asyncio,json,sys
from playwright.async_api import async_playwright
TAG=sys.argv[1];CHROME="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome";O="<work>/harness/out/m9/"
DY=28
JS=r"""(()=>{const R=e=>{if(!e)return null;const r=e.getBoundingClientRect();return {x:r.left,y:r.top,r:r.right,b:r.bottom,w:r.width,h:r.height}};const q=s=>document.querySelector(s);
 const rows=[...document.querySelectorAll('.mkr')].map(e=>({a:e.dataset.mk,box:R(e),ic:R(e.children[0]),nm:R(e.querySelector('.mkn')),pr:R(e.querySelector('.mkp')),ch:R(e.querySelector('.mkq')),fs:[getComputedStyle(e.querySelector('.mkn')).fontSize,getComputedStyle(e.querySelector('.mkp')).fontSize,getComputedStyle(e.querySelector('.mkq')).fontSize]}));
 const strip=[...document.querySelectorAll('.lsm')].map(e=>({a:e.dataset.mk,box:R(e),code:getComputedStyle(e.querySelector('.lsc')).fontSize,flag:R(e.querySelector('.mkf')),mark:e.querySelector('.mkb')?getComputedStyle(e.querySelector('.mkb')).color:null}));
 const sel=q('.mkr.on'),ssel=q('.lsm.on');
 return {side:R(q('.side')),hdr:R(q('.mkh span')),hdrBox:R(q('.mkh')),rows,strip,lab:R(q('.lslab')),labfs:q('.lslab')?getComputedStyle(q('.lslab')).fontSize:null,exp:R(q('.lsb.lx')),
  selBg:sel?getComputedStyle(sel).backgroundColor:null,sBg:ssel?getComputedStyle(ssel).backgroundColor:null,
  scrollH:q('.lsmk')?[q('.lsmk').scrollHeight,q('.lsmk').clientHeight]:null,scrollSide:[q('.side').scrollHeight,q('.side').clientHeight]}})()"""
async def main():
    res={};ok=True;fails=[]
    def chk(n,c,d=""):
        nonlocal ok
        if not c:ok=False;fails.append(n+" "+str(d))
        print(("PASS " if c else "FAIL ")+n,"" if c else d)
    def near(a,b,t=4):return abs(a-b)<=t
    async with async_playwright() as p:
        br=await p.chromium.launch(executable_path=CHROME);pg=await br.new_page(viewport={"width":1440,"height":928})
        await pg.goto("http://127.0.0.1:8765/");await pg.evaluate("localStorage.setItem('sfpView','exec');localStorage.setItem('sfpExSym','US500');localStorage.setItem('sfpExTf','m15');localStorage.setItem('sfpExL','')");await pg.reload()
        await pg.wait_for_function("window.__T&&__T.EX&&__T.EX.chart&&__T.EX.bars.length>0",timeout=30000);await pg.wait_for_timeout(3000)
        await pg.mouse.move(700,500)
        e=await pg.evaluate(JS);res["exp"]=e;await pg.screenshot(path=O+f"left_exp_{TAG}.png")
        if TAG=="cand":
            # board (gen2.py): card x 6..218 y 60; header = 14 pad + 24 + 8 pad -> first row top 107; rows 28 px, x 13..211 (198 wide), pad 5
            #   grid auto(20)|1fr|54|40 gap 4 -> icon left 18, name left 42, price right 162, change right 206
            chk("card x/w",near(e["side"]["x"],6) and near(e["side"]["w"],212),e["side"])
            chk("header box top/height (14+24+8)",near(e["hdrBox"]["y"]-DY,61) and near(e["hdrBox"]["h"],46) ,e["hdrBox"])
            for i,r in enumerate(e["rows"]):
                top=107+28*i;b=r["box"]
                chk(f"row{i} {r['a']} top/h/x/w",near(b["y"]-DY,top) and near(b["h"],28) and near(b["x"],13) and near(b["w"],198),(b,top))
                chk(f"row{i} icon-left/name-left/price-right/chg-right",near(r["ic"]["x"],18) and near(r["nm"]["x"],42) and near(r["pr"]["r"],162) and near(r["ch"]["r"],206),(r["ic"]["x"],r["nm"]["x"],r["pr"]["r"],r["ch"]["r"]))
                chk(f"row{i} font sizes 12/12/11",r["fs"]==["12px","12px","11px"],r["fs"])
            chk("selected row background = #11263C",e["selBg"]=="rgb(17, 38, 60)",e["selBg"])
            chk("left card does not scroll/clip at 900 (13 rows)",e["scrollSide"][0]<=e["scrollSide"][1]+1,e["scrollSide"])
            await pg.click('[data-act="exl"]');await pg.wait_for_timeout(2000);await pg.mouse.move(700,500)
            s=await pg.evaluate(JS);res["strip"]=s;await pg.screenshot(path=O+f"left_strip_{TAG}.png")
            # board strip: card 56 wide at x 6; label 9 px; first row top 120; rows 44x32 pitch 34; code 9.5 px; flag 16
            chk("strip card width 56",near(s["side"]["w"],56,1),s["side"])
            chk("strip label 9 px",s["labfs"]=="9px",s["labfs"])
            for i,r in enumerate(s["strip"]):
                top=120+34*i;b=r["box"]
                chk(f"strip{i} {r['a']} top/h/w/x",near(b["y"]-DY,top) and near(b["h"],32,0.6) and near(b["w"],44,0.6) and near(b["x"],12,2),(b,top))
                fl=14 if r["a"] in("EURUSD","GBPUSD","USDJPY","AUDUSD","USDCHF","NZDUSD","USDCAD") else 16   # board sym(): first flag of a pair is 0.86 x 16 = 14, single flags 16
                chk(f"strip{i} code 9.5px, flag {fl}",r["code"]=="9.5px" and near(r["flag"]["w"],fl,0.6),(r["code"],r["flag"]))
            shorts=[r for r in s["strip"] if r["mark"] and r["mark"]=="rgb(255, 92, 102)"]
            chk("short marks are #FF5C66",len(shorts)>=1,[r["mark"] for r in s["strip"]])
            chk("strip selected bg #11263C",s["sBg"]=="rgb(17, 38, 60)",s["sBg"])
            chk("strip holds all rows: scroll area fits (13 x 34 at 900)",s["scrollH"][0]<=s["scrollH"][1]+1,s["scrollH"])
            # more assets than fit: shrink the viewport and prove the strip scrolls (never clips)
            await pg.set_viewport_size({"width":1440,"height":560});await pg.wait_for_timeout(1500)
            t=await pg.evaluate("(()=>{const m=document.querySelector('.lsmk');m.scrollTop=m.scrollHeight;const L=[...document.querySelectorAll('.lsm')],last=L[L.length-1].getBoundingClientRect(),mr=m.getBoundingClientRect(),bk=document.querySelector('.lbk').getBoundingClientRect();return {sh:m.scrollHeight,ch:m.clientHeight,lastB:last.bottom,mB:mr.bottom,mT:m.scrollTop,bk:[bk.top,bk.bottom],ih:innerHeight}})()")
            res["strip_560"]=t
            chk("560 px high: strip list scrolls, last row reachable inside the list box, backup button still visible",t["sh"]>t["ch"] and t["lastB"]<=t["mB"]+1 and t["bk"][1]<=t["ih"],t)
        res["ok"]=ok;res["fails"]=fails;await br.close()
    json.dump(res,open(O+f"v_{TAG}.json","w"),indent=1)
    print("OVERALL","PASS" if ok else "FAIL",len(fails))
asyncio.run(main())

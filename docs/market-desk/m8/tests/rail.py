"""M8: every rail tool and flyout item draws, selects, shows drwBar and deletes cleanly; state snapshot dumped (ids stripped) for base/cand diff.
usage: rail.py <tag>. Browser test (test data), fake home only. Also screenshots each open flyout + rail crop."""
import asyncio,json,sys
from playwright.async_api import async_playwright
TAG=sys.argv[1];OUT="<work>/harness/out/m8"
CHROME="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
GRP=[["trend","ray","ext","hline","hray","vline","arrow"],["fib"],["rect","channel"],["long","short"],["prange","drange"],["text"]]
ONE=["hline","hray","vline","long","short","text"]
SNAP="""(()=>{const E=__T.EX,H=__T.DRW.hosts.ex;const sh=o=>{const c=Object.assign({},o);delete c.id;return c};
 return {drw:Object.values(__T.DK.drw).filter(d=>d.sym===E.sym).map(sh),pos:Object.values(__T.DK.pos).filter(d=>d.sym===E.sym).map(sh),tool:H.tool,sel:!!H.sel,hide:__T.DRW.hide,mag:__T.DRW.mag,
  bar:!!(H.bar&&!H.bar.hidden&&H.bar.offsetParent),barTitle:H.bar&&!H.bar.hidden?H.bar.querySelector('b')?.textContent:null}})()"""
async def main():
    res={};errs=[]
    async with async_playwright() as p:
        br=await p.chromium.launch(executable_path=CHROME)
        pg=await br.new_page(viewport={"width":1440,"height":928});pg.on("pageerror",lambda e:errs.append(str(e)[:200]))
        await pg.add_init_script("if(!sessionStorage.getItem('i8')){sessionStorage.setItem('i8','1');localStorage.setItem('sfpView','exec');localStorage.setItem('sfpExSym','US500');localStorage.setItem('sfpExTf','m15');localStorage.removeItem('sfpDrwGrp')}")
        await pg.goto("http://127.0.0.1:8765/");await pg.wait_for_function("window.__T&&__T.EX&&__T.EX.chart&&__T.EX.bars.length>0",timeout=30000);await pg.wait_for_timeout(2500)
        box=await pg.evaluate("(()=>{const r=document.querySelector('.exbox svg.drw').getBoundingClientRect();return [r.left,r.top,r.width,r.height]})()")
        X0,Y0,W,H=box;cx,cy=W*0.5,H*0.5
        W_=pg.wait_for_timeout
        async def tool(t):
            g=[g for g in GRP if t in g][0]
            if len(g)>1:
                await pg.click('.exrail [data-drg="%s"]'%g[0]);await W_(150)
                if TAG!="skip":await pg.screenshot(path=f"{OUT}/fly_{TAG}_{g[0]}.png",clip={"x":0,"y":80,"width":520,"height":560}) if t==g[0] or t==g[1] else None
                await pg.click('.exrail .dfly button[data-dr="%s"]'%t)
            else:await pg.click('.exrail button[data-dr="%s"]'%t)
            await W_(150)
        async def drag(a,c,steps=8):
            await pg.mouse.move(X0+a[0],Y0+a[1]);await pg.mouse.down()
            for i in range(1,steps+1):await pg.mouse.move(X0+a[0]+(c[0]-a[0])*i/steps,Y0+a[1]+(c[1]-a[1])*i/steps)
            await pg.mouse.up();await W_(200)
        s0=await pg.evaluate(SNAP);res["start"]=s0
        for k,t in enumerate([x for g in GRP for x in g]):
            await tool(t)
            if t in ONE:
                await pg.mouse.click(X0+cx+40,Y0+cy-60+k*6);await W_(250)
                if t=="text":await pg.keyboard.type("M8");await pg.keyboard.press("Enter");await W_(250)
            elif t=="channel":
                await drag((cx-200,cy+60),(cx-80,cy+20));await pg.mouse.move(X0+cx-130,Y0+cy+90);await W_(100);await pg.mouse.click(X0+cx-130,Y0+cy+90);await W_(250)
            else:await drag((cx-220+k*9,cy-100+k*8),(cx-60+k*9,cy-20+k*8))
            a=await pg.evaluate(SNAP)
            if not a["sel"]:  # click on the drawing to select if the tool deselected after create
                pass
            n=len(a["drw"])+len(a["pos"])-len(s0["drw"])-len(s0["pos"])
            await pg.click('.exrail button[data-dr="del"]');await W_(300)
            b=await pg.evaluate(SNAP)
            res[t]={"created":n,"selected":a["sel"],"bar":a["bar"],"barTitle":a["barTitle"],"drawing":(a["drw"]+a["pos"])[-1] if n else None,"deleted_clean":(b["drw"]==s0["drw"] and b["pos"]==s0["pos"]),"after_del_sel":b["sel"]}
            print(t,{k:v for k,v in res[t].items() if k!="drawing"},flush=True)
        # state-only rail buttons
        for d in ["magnet","hide"]:
            await pg.click(f'.exrail button[data-dr="{d}"]');await W_(200);x=await pg.evaluate(SNAP);await pg.click(f'.exrail button[data-dr="{d}"]');await W_(200);y=await pg.evaluate(SNAP)
            res[d]={"on":x["mag"] if d=="magnet" else x["hide"],"off":y["mag"] if d=="magnet" else y["hide"]};print(d,res[d])
        await tool("trend");await drag((cx-100,cy-50),(cx+50,cy));await pg.click('.exrail button[data-dr="undo"]');await W_(300)
        u=await pg.evaluate(SNAP);res["undo"]={"after_undo_count":len(u["drw"])-len(s0["drw"])};print("undo",res["undo"])
        await pg.click('.exrail button[data-dr="clear"]');await W_(300)
        res["clear_prompt"]=await pg.evaluate("!!document.querySelector('.drwask,.dlg,.modal,[role=dialog]')");await pg.keyboard.press("Escape");await W_(200)
        res["end"]=await pg.evaluate(SNAP)
        await pg.screenshot(path=f"{OUT}/rail_{TAG}.png",clip={"x":0,"y":80,"width":520,"height":560})
        await br.close()
    res["errors"]=errs;json.dump(res,open(f"{OUT}/rail_{TAG}.json","w"),indent=1);print("errors",errs)
asyncio.run(main())

"""M6 T1-T8 in all 8 states (US500 + EURUSD; 15m + one of 5m/1H/D/W/M in rotation). Test home only. usage: matrix.py <tag>"""
import asyncio,json,sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from lib import *
TAG=sys.argv[1] if len(sys.argv)>1 else "cand"
ROT=["m5","h1","d1","w1","mo1"]
async def setsym(pg,sym,tf):
    if await pg.evaluate("__T.EX.sym")!=sym:
        await pg.click('[data-act="exas"]');await pg.click('[data-exsym="'+sym+'"]');await pg.mouse.move(2,2);await pg.wait_for_timeout(2000)
    await pg.click(f'[data-extf="{tf}"]')
    await pg.wait_for_function("__T.EX.tf==='%s'&&__T.EX.bars.length>0"%tf,timeout=10000);await settle(pg,900)
async def main():
    res={};errs_all=[]
    async with async_playwright() as pw:
        br,pg,errs=await launch(pw);await goto(pg);await seed(pg);before=stored();await br.close()
        n=0
        for code in [(0,0,0),(1,1,1)]:
            br,pg,errs=await launch(pw);await goto(pg)
            st={"code":code,"combos":[],"T7":None,"T8":None,"T4":None}
            for ai,sym in enumerate(["US500","EURUSD"]):
                for tf in ["m15",ROT[n%5]]:
                    await goto_state(pg,(0,0,0));await setsym(pg,sym,tf)
                    b=await t5(pg);bw=b["range"][1]-b["range"][0];bpl=b["plot"]
                    await goto_state(pg,code);await settle(pg,500)
                    fl,raw=await flags(pg);a=await t5(pg);pl=a["plot"];aw=a["range"][1]-a["range"][0]
                    prop=abs((aw-bw)-(pl[0]-bpl[0])/a["bs"])<=1.0 and abs(a["bs"]-b["bs"])<0.01
                    c={"sym":sym,"tf":tf,"flags_ok":fl==code,"ls":raw["ls"],"plot":pl,"T1":t1(pl,code),"T2":{"fill":a["fill"],"lastVisible":a["lastVisible"],"underRail":a["underRail"],"proportional":prop,"barsBefore":round(bw,1),"barsAfter":round(aw,1),"plotBefore":bpl,"bs":a["bs"]},
                       "T5":t5ok(a),"T5d":{k:a[k] for k in ("ov","off","clip","scroll","tov","tbOut")}}
                    if sym=="US500" and tf=="m15":
                        await pg.screenshot(path=f"{OUT}/state_{TAG}_{''.join(map(str,code))}.png",clip={"x":0,"y":28,"width":1440,"height":900});st["boxes"]=a["boxes"]
                    c["T3"]=await t3(pg,True);c["T6"]=await t6(pg);c["T6ok"]=t6ok(c["T6"])
                    await pg.keyboard.press("Escape");await pg.wait_for_timeout(300)
                    await pg.set_viewport_size({"width":1180,"height":760});await settle(pg,900);c["T3_resize"]=await t3(pg);c["T5_resize"]=t5ok(await t5(pg))
                    await pg.set_viewport_size({"width":W,"height":H});await settle(pg,900)
                    st["combos"].append(c);print(code,sym,tf,"plot",pl,"T1",c["T1"],"T2",c["T2"]["fill"],c["T2"]["lastVisible"],prop,"T3",c["T3"],c["T3_resize"],"T6",c["T6ok"],"T5",c["T5"],flush=True);n+=1
            # T7 Focus (US500 m15 view)
            await setsym(pg,"US500","m15")
            snap=lambda: pg.evaluate("(()=>{const E=__T.EX,r=E.chart.timeScale().getVisibleLogicalRange(),p=E.chart.paneSize();return {pl:[p.width,p.height],r:[r.from,r.to],pr:[E.series.coordinateToPrice(0),E.series.coordinateToPrice(p.height-1)]}})()")
            f0,_=await flags(pg);t5a=(await t5(pg))["boxes"];s0=await snap()
            await pg.keyboard.press("f");await settle(pg,1000);inF=await pg.evaluate("!!document.querySelector('.exw2.focus')");f1,_=await flags(pg)
            await pg.keyboard.press("f");await settle(pg,1200);f2,_=await flags(pg);t5b=(await t5(pg))["boxes"];s2=await snap()
            st["T7"]={"enteredFocus":inF,"flags_in_focus":f1==code,"flags_after":f2==code,"boxes_identical":t5a==t5b,"plot_identical":s0["pl"]==s2["pl"],"range_identical":s0["r"]==s2["r"],"price_identical":s0["pr"]==s2["pr"],"s0":s0,"s2":s2}
            print(code,"T7",{k:v for k,v in st["T7"].items() if k not in("s0","s2")},flush=True)
            # T8 strip tooltips (Left or Right collapsed)
            if code[0] or code[1]:
                strips=[]
                if code[0]:strips+=[".lstrip .lsb"]
                if code[1]:strips+=[".exside.exstrip .exsx"]
                info=[]
                for sel in strips:
                    for el in await pg.query_selector_all(sel):
                        tt=await el.get_attribute("title");await el.hover();await pg.wait_for_timeout(200);info.append(tt)
                box=await pg.evaluate("(r=>[r.left,r.top,r.width,r.height])(__T.EX.box.querySelector('.exch').getBoundingClientRect())")
                cx,cy=box[0]+box[2]*0.5,box[1]+box[3]*0.35
                await pg.mouse.move(cx,cy);await pg.wait_for_timeout(300)
                tips=await pg.evaluate("""(()=>{const x=[...document.querySelectorAll('[role=tooltip],.tooltip,.tip,[class*=tooltip],[class*=Tooltip]')];const r=document.querySelector('.exch').getBoundingClientRect();return x.filter(e=>{const b=e.getBoundingClientRect();return b.width>0&&b.height>0&&b.right>r.left&&b.left<r.right&&b.bottom>r.top&&b.top<r.bottom}).map(e=>e.className)})()""")
                n0=await pg.evaluate("Object.keys(__T.DK.drw).length")
                await pg.click('[data-dr="trend"]');await pg.mouse.click(cx,cy);await pg.mouse.click(cx+120,cy+40);await pg.wait_for_timeout(700)
                n1=await pg.evaluate("Object.keys(__T.DK.drw).length")
                await pg.keyboard.press("Delete");await pg.wait_for_timeout(700);n2=await pg.evaluate("Object.keys(__T.DK.drw).length")
                st["T8"]={"titles":info,"all_have_title":all(info),"tooltip_elements_over_chart":tips,"drawing_started_at_once":n1==n0+1,"deleted_again":n2==n0}
                print(code,"T8",st["T8"],flush=True)
            # T4 reload
            await pg.reload();await pg.wait_for_function("window.__T&&__T.EX&&__T.EX.chart&&__T.EX.bars.length>0",timeout=30000);await settle(pg,2500)
            fl,raw=await flags(pg);pl=await plot(pg);st["T4"]={"flags":fl,"flags_ok":fl==code,"plot":pl,"T1":t1(pl,code)}
            print(code,"T4",st["T4"],flush=True)
            st["errors"]=errs[:];errs_all+=errs
            res["".join(map(str,code))]=st;await br.close()
        br,pg,errs=await launch(pw);await goto(pg);after=stored();await br.close()
    res["stored_drawings_identical"]=(before==after);res["page_errors"]=errs_all
    json.dump(res,open(f"{OUT}/matrix_{TAG}.json","w"),indent=1)
    print("stored identical:",before==after,"errors",errs_all)
asyncio.run(main())

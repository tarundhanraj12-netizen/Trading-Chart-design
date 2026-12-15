"""M7: every toolbar control exercised, same state change as base. usage: ctrl.py <base|cand>
Runs the same action list in both modes (base = M6 4d38161e selectors, cand = M7 selectors) and dumps a state snapshot after every action
to out/m7/ctrl_<mode>.json; compare.py diffs the two. Browser test (test data), fake home only."""
import asyncio,json,sys
from playwright.async_api import async_playwright
MODE=sys.argv[1];OUT="<work>/harness/out/m7"
CHROME="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
SNAP="""(()=>{const E=__T.EX,S=__T.S,r=E.chart?E.chart.timeScale().getVisibleLogicalRange():null,h=__T.DRW.hosts.ex;
 const rd=x=>x==null?null:+(+x).toFixed(3);let pr=null;try{pr=[rd(E.series.coordinateToPrice(0)),rd(E.series.coordinateToPrice(E.chart.paneSize().height-1))]}catch(e){}
 const sb=document.querySelector('.exscb');
 return {sym:E.sym,tf:E.tf,nb:E.bars.length,auto:E.chart?E.chart.priceScale('right').options().autoScale:null,lab:sb?sb.textContent.replace(/[\\u25be\\s]/g,''):null,
  range:r?[rd(r.from),rd(r.to)]:null,price:pr,rp:E.rp?{t:E.rp.t,n:E.bars.length,play:!!E.rp.timer}:null,pick:!!E.rpPick,
  lay:localStorage.getItem('sfpExLay'),ict:localStorage.getItem('sfpIct'),hide:__T.DRW.hide,focus:!!S.exFocus,hist:__T.DK.hist.length,
  svg:h&&h.svg?h.svg.innerHTML.length:null,side:!!S.exSide,tfOn:[...document.querySelectorAll('[data-extf].on')].map(b=>b.dataset.extf),wl:!!(document.querySelector('.exside [data-exsec="zn"]')),
  rpbar:(document.querySelector('.exrp')||{hidden:1}).hidden?0:1,replayOn:!!(document.querySelector('[data-act="exreplay"].on'))}})()"""
async def main():
    async with async_playwright() as p:
        br=await p.chromium.launch(executable_path=CHROME)
        pg=await br.new_page(viewport={"width":1440,"height":928});errs=[];pg.on("pageerror",lambda e:errs.append(str(e)[:200]))
        await pg.add_init_script("localStorage.setItem('sfpView','exec');localStorage.setItem('sfpExSym','US500');localStorage.setItem('sfpExTf','m15');localStorage.setItem('sfpExSide','1');localStorage.removeItem('sfpExLay');localStorage.removeItem('sfpIct');localStorage.removeItem('sfpExPs')") if False else None
        await pg.goto("http://127.0.0.1:8765/");await pg.wait_for_timeout(8000)
        await pg.evaluate("localStorage.setItem('sfpView','exec')");await pg.reload();await pg.wait_for_timeout(8000)
        R={};notes={};W=pg.wait_for_timeout
        async def snap(k,w=900):
            await W(w);R[k]=await pg.evaluate(SNAP)
        async def asset(a):
            if MODE=="base":notes.setdefault("asset_list_rows",await pg.locator("[data-exsel] option").count());await pg.select_option("[data-exsel]",a)
            else:
                await pg.click('[data-act="exas"]');notes.setdefault("asset_list_rows",await pg.locator('.exas [data-exsym]').count());await pg.click(f'.exas [data-exsym="{a}"]')
        async def layers_open(which):
            if MODE=="base":await pg.click('[data-act="exlay"]')
            else:await pg.click({"ict":'[data-act="exict"]',"zn":'[data-act="exzn"]',"all":'[data-act="exlay"]'}[which])
            await W(300)
        async def esc():
            await pg.keyboard.press("Escape");await W(300)
        await asset("US500");await snap("00 asset US500",2500)
        await asset("EURUSD");await snap("01 asset EURUSD",2500)
        await asset("US500");await snap("02 asset back US500",2500)
        for k in ["m1","m5","m15","h1","h4","d1","w1","mo1"]:
            notes.setdefault("tf_buttons",await pg.locator('[data-extf]').count())
            await pg.click(f'[data-extf="{k}"]');await snap("03 tf "+k,1500)
        await pg.click('[data-extf="m15"]');await snap("04 tf m15",1500)
        for a in ["vis","week","day","lon","ny","reset","vis","auto"]:
            await pg.click('[data-act="exsc"]');await W(300);notes["scale_items"]=await pg.locator('[data-exps]').count()
            await pg.click(f'[data-exps="{a}"]');await snap("05 scale "+a,900)
        # manual by axis drag then Auto through the menu
        box=await pg.evaluate("(r=>[r.left,r.top,r.width,r.height])(__T.EX.box.getBoundingClientRect())");x=box[0]+box[2]-30;y=box[1]+box[3]*0.45
        await pg.mouse.move(x,y);await pg.mouse.down();await pg.mouse.move(x,y+60,steps=6);await pg.mouse.up();await snap("06 manual by drag",900)
        await pg.click('[data-act="exsc"]');await pg.click('[data-exps="auto"]');await snap("07 menu Auto",900)
        await pg.keyboard.press("Alt+KeyR");await snap("08 Alt+R",900)
        # Replay: start, pick, step, play, pause, back, exit; shortcut Shift+arrows
        await pg.click('[data-act="exreplay"]');await snap("10 replay pick mode",600)
        await pg.mouse.click(box[0]+box[2]*0.6,box[1]+box[3]*0.5);await snap("11 replay started",1200)
        await pg.click('[data-rp="fwd"]');await snap("12 step fwd",600);await pg.click('[data-rp="fwd"]');await snap("13 step fwd 2",600)
        await pg.click('[data-rp="back"]');await snap("14 step back",600)
        await pg.keyboard.press("Shift+ArrowRight");await snap("15 Shift+Right",600);await pg.keyboard.press("Shift+ArrowLeft");await snap("16 Shift+Left",600)
        await pg.click('[data-rp="play"]');await W(2600);R["17 play (2.6 s)"]=await pg.evaluate(SNAP);R["17 play (2.6 s)"]["rp"]["n"]=R["17 play (2.6 s)"]["rp"]["n"]>=R["16 Shift+Left"]["rp"]["n"]+2
        await pg.click('[data-rp="play"]');await snap("18 pause",600)
        # the two feed pills in Replay
        notes["feed_in_replay"]=await pg.evaluate("[(document.getElementById('exLive')||{}).textContent||null,document.querySelector('#mdFeed span').textContent]")
        await pg.click('[data-rp="exit"]');await snap("19 exit replay",1200)
        await pg.click('[data-act="exreplay"]');await pg.click('[data-act="exreplay"]');await snap("20 replay toggle on/off",800)
        notes["feed_offline"]=await pg.evaluate("[(document.getElementById('exLive')||{}).textContent||null,document.querySelector('#mdFeed span').textContent,document.querySelector('#mdFeed').className]")
        await pg.evaluate("(()=>{__T.LV.on=true;__T.LV.first=1;__T.F.render()})()");await W(500)
        notes["feed_forced_live"]=await pg.evaluate("[(document.getElementById('exLive')||{}).textContent||null,document.querySelector('#mdFeed span').textContent,document.querySelector('#mdFeed').className]")
        await pg.evaluate("(()=>{__T.LV.on=false})()");await W(1500)
        # ICT / Zones / Layers
        await layers_open("ict");notes["ict_popup"]=await pg.evaluate("[...document.querySelectorAll('.exlayp [data-exlay]')].map(b=>b.dataset.exlay)")
        await pg.click('[data-exlay="ict"]');await snap("30 ICT toggle",800)
        if not await pg.locator('[data-act="exset"]').count():
            await pg.click('[data-exlay="ict"]');await snap("30b ICT toggle again (on)",800)
        await pg.click('[data-act="exset"]');await W(300);await pg.click('[data-ictk="wo"]');await snap("31 ICT setting Weekly open",800)
        await pg.click('[data-ictk="wo"]');await pg.click('[data-act="exset"]');await pg.click('[data-exlay="ict"]');await snap("32 ICT toggle back",800);await esc()
        await layers_open("zn");notes["zones_popup"]=await pg.evaluate("[...document.querySelectorAll('.exlayp [data-exlay],.exlayp [data-act=exwl]')].map(b=>b.dataset.exlay||b.dataset.act)")
        await pg.click('[data-exlay="zones"]');await snap("33 Zones toggle",800)
        if not await pg.locator('[data-act="exwl"]').count():
            await pg.click('[data-exlay="zones"]');await snap("33b Zones toggle again (on)",800)
        await pg.click('[data-act="exwl"]');await snap("34 All zones",800);await pg.click('[data-act="exwl"]');await pg.click('[data-exlay="zones"]');await snap("35 Zones back",800);await esc()
        await layers_open("all");notes["layers_popup"]=await pg.evaluate("[...document.querySelectorAll('.exlayp [data-exlay],.exlayp [data-act=exwl]')].map(b=>b.dataset.exlay||b.dataset.act)")
        await pg.click('[data-exlay="drw"]');await snap("36 Layers: Drawings off",800);await pg.click('[data-exlay="drw"]')
        await pg.click('[data-exlay="pos"]');await snap("37 Layers: Positions off",800);await pg.click('[data-exlay="pos"]')
        await pg.click('[data-exlay="ict"]');await snap("38 Layers: ICT on",800);await pg.click('[data-exlay="ict"]');await snap("39 Layers: ICT off",800);await esc()
        # undo: draw a horizontal line, undo it
        h0=(await pg.evaluate(SNAP))
        LT=await pg.evaluate("['trend','hline','ray'].find(k=>document.querySelector('[data-dr=\\''+k+'\\']'))");notes["line_tool"]=LT
        await pg.click(f'[data-dr="{LT}"]');await pg.mouse.click(box[0]+box[2]*0.4,box[1]+box[3]*0.4);await pg.mouse.click(box[0]+box[2]*0.5,box[1]+box[3]*0.3);await snap("40 hline drawn",800)
        await pg.keyboard.press("Escape")
        if MODE=="base":await pg.click('[data-dr="undo"]')
        else:await pg.click('[data-act="exundo"]')
        await snap("41 undo button",800)
        await pg.click(f'[data-dr="{LT}"]');await pg.mouse.click(box[0]+box[2]*0.4,box[1]+box[3]*0.4);await pg.mouse.click(box[0]+box[2]*0.5,box[1]+box[3]*0.3);await pg.keyboard.press("Escape");await W(500)
        await pg.keyboard.press("Meta+z");await snap("42 Cmd+Z",800)
        # refresh, more
        await pg.click('[data-act="exrefresh"]');await snap("50 refresh",3000)
        await pg.click('[data-act="exmore"]');await W(300);await pg.click('[data-act="exfibclr"]');await W(500)
        notes["fibclr_prompt"]=await pg.evaluate("document.body.innerText.includes('Other drawings and your long')");await esc()
        # Focus: button, Escape, F key, ] key
        await pg.click('[data-act="exfocus"]');await snap("60 Focus on (button)",1200);await esc();await snap("61 Escape leaves Focus",1200)
        await pg.keyboard.press("f");await snap("62 F key on",1200);await pg.keyboard.press("f");await snap("63 F key off",1200)
        await pg.keyboard.press("]");await snap("64 ] closes right panel",1000);await pg.keyboard.press("]");await snap("65 ] opens right panel",1000)
        # menus close on Escape and on outside click
        await pg.click('[data-act="exsc"]');await esc();notes["scale_menu_closes_on_Escape"]=await pg.locator('[data-exps]').count()==0
        await pg.click('[data-act="exsc"]');await pg.mouse.click(box[0]+100,box[1]+200);await W(300);notes["scale_menu_closes_on_outside_click"]=await pg.locator('[data-exps]').count()==0
        notes["errors"]=errs
        json.dump({"R":R,"notes":notes},open(f"{OUT}/ctrl_{MODE}.json","w"),indent=1);print(json.dumps(notes,indent=1));print(len(R),"snapshots")
        await pg.screenshot(path=f"{OUT}/ctrl_{MODE}_end.png");await br.close()
asyncio.run(main())

// ci2_chart_menu.js <candidate.html> <base.html>: CI2 (T-58) the Chart tab's right-click menu. Base = the build WITHOUT CI2 (the CI1 build 1be6129e... alone, or CI1 + CI3 + CI4 on the final stack).
//  S  source: the build minus the CI2 CSS / JS chunks is the base byte for byte (every edit is inside the CI2 slots); CSS rooted at .mddlg, tokens only; no network / timer / observer in the code
//  L  labels: every item's text for EURUSD / USDJPY / US500 / XAUUSD (5 / 3 / 2 / 2 decimals) and perps (BTC-PERP, 1 decimal; "Nasdaq 100 perp", the chart's own name, T-51); shortcuts; Paste enabled only with a clipboard + MDX.paste
//  O  orders: limit / stop pairing above and below the last price; Sell / Buy place a planned position with the exact entry and M28's defaults; saved; selected; undo; keys
//  D  Add order dialog: no side preselected, Place disabled until picked, wrong-side stop / target refused, R buttons, exact values
//  A  alerts: dialog, store, reload, line + bell label drawn, edit / remove menu, undo, Object tree group, key Option+A
//  V  vertical cursor line: lock / unlock, per symbol, localStorage mdVLock, reload
//  T  table view: visible candles only, newest first, formatted, windowed (2,000 rows -> <= 60 in the page)
//  R  object tree: Drawings tab with show / hide, lock, delete per row, hidden stay listed; undo; Reset, Copy, Settings, Remove indicators (+ undo), templates (save / load / delete)
//  F / B / Z4 / A18  final review: templates keep drawing templates; the bottom panel is current at once; no raw code in its Trades / Journal / News tabs; alert lines follow a rescale during a drag
//  N  no order / network: nothing is fetched, no broker, only positions / settings writes
"use strict";
const fs=require("fs");const {open,suite}=require("./lite.js");
const [APP,BASE]=process.argv.slice(2);if(!APP||!BASE){console.error("usage: node ci2_chart_menu.js <candidate.html> <base.html>");process.exit(2)}
const HTML=fs.readFileSync(APP,"utf8"),BHTML=fs.readFileSync(BASE,"utf8");const {ok,end}=suite("ci2_chart_menu");
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
const EXPOSE="(function(){const p=mdProbe();for(const k of Object.keys(p))window[k]=p[k];const m=MDX.ci2;Object.defineProperty(window,'CHS',{get:()=>m.CHS,configurable:true});Object.defineProperty(window,'ICTO',{get:()=>m.ICTO,configurable:true});window.EXLAY=m.EXLAY;window.dkRd=m.dkRd;window.mdAlerts=m.mdAlerts;return 1})()";
const FAKE=`(function(){const bars=[],t0=Date.UTC(2026,11,10,0,0)/1000;for(let i=0;i<200;i++){const o=+(1.08+i*0.0001).toFixed(5);bars.push({time:t0+i*900,open:o,high:+(o+0.0008).toFixed(5),low:+(o-0.0008).toFixed(5),close:+(o+0.0002).toFixed(5)})}
  const R={from:100,to:200},ts={coordinateToLogical:x=>x/8+100,logicalToCoordinate:l=>(l-100)*8,getVisibleLogicalRange:()=>R,coordinateToTime:x=>null,subscribeVisibleLogicalRangeChange(){},applyOptions(){},options:()=>({}),scrollToPosition(){},setVisibleLogicalRange(r){window.__vr=r}};
  const fmt=dec=>({format:p=>{const s=p<0?"\\u2212":"";return s+Math.abs(p).toFixed(dec)}});
  const se={priceToCoordinate:p=>(1.11-p)*20000,coordinateToPrice:y=>1.11-y/20000,priceFormatter:()=>fmt((DK.data[EX.sym]||{}).dec||2),applyOptions(){},setData(){},update(){},options:()=>({}),priceScale:()=>({options:()=>({autoScale:true}),applyOptions(){},width:()=>60}),createPriceLine:()=>({})};
  EX.chart={timeScale:()=>ts,priceScale:()=>se.priceScale(),applyOptions(){},options:()=>({}),subscribeCrosshairMove(){},subscribeClick(){},resize(){}};EX.series=se;EX.bars=bars;EX.all=bars;EX.w=1000;EX.h=640;window.__R=R;
  const r={left:100,top:50,right:1160,bottom:718,width:1060,height:668,x:100,y:50};EX.box.getBoundingClientRect=()=>r;const H=DRW.hosts.ex;H.w=1000;H.h=640;H.key="";H.svg.getBoundingClientRect=()=>r;return 1})()`;
const kd=(P,o,tgt)=>{const e=new P.w.KeyboardEvent("keydown",Object.assign({bubbles:true,cancelable:true},o));(tgt||P.d.body).dispatchEvent(e);return e};
const page=async(o)=>{o=o||{};const P=await open(o.html||HTML,Object.assign({view:"exec",ls:Object.assign({sfpExSym:"EURUSD",sfpExTf:"m15"},o.ls||{})},o.open||{}));P.ev=c=>P.w.eval(c);P.ev(EXPOSE);if(!o.nofake)P.ev(FAKE);P.net=[];
  const w=P.w;const f0=w.fetch;w.fetch=(...a)=>{P.net.push(String(a[0]));return f0(...a)};const X0=w.XMLHttpRequest;w.XMLHttpRequest=function(){P.net.push("XHR");return new X0()};w.navigator.sendBeacon=()=>{P.net.push("beacon");return true};
  P.clip=[];Object.defineProperty(w.navigator,"clipboard",{value:{writeText:async t=>{P.clip.push(t)}},configurable:true});
  P.cm=(x,y,t)=>{const ev=new w.MouseEvent("contextmenu",{bubbles:true,cancelable:true,clientX:x,clientY:y,button:2});(t||P.$(".exch")||P.$(".exbox")).dispatchEvent(ev);return ev};
  P.items=()=>P.$$("#mdLayer .mdpop:last-of-type .mdi").map(r=>r.querySelector(".mdlb").textContent);
  P.keys=()=>P.$$("#mdLayer .mdpop:first-of-type .mdi").map(r=>(r.querySelector(".mdky")||{textContent:""}).textContent);
  P.row=(txt,lvl)=>{const pops=P.$$("#mdLayer .mdpop"),pop=lvl==null?pops[pops.length-1]:pops[lvl];return[...pop.querySelectorAll(".mdi")].find(r=>r.querySelector(".mdlb").textContent.indexOf(txt)===0)};
  P.pick=async(txt,lvl)=>{const r=P.row(txt,lvl);if(!r)throw new Error("no row "+txt);r.dispatchEvent(new w.MouseEvent("click",{bubbles:true}));await sleep(30)};
  P.hover=txt=>{const r=P.row(txt);r.dispatchEvent(new w.Event("pointerover",{bubbles:true}))};
  P.store=()=>P.claude.store;P.pos=()=>Object.values(P.ev("JSON.parse(JSON.stringify(DK.pos))")).filter(x=>x.sym==="EURUSD");return P};
const near=(a,b,t)=>Math.abs(a-b)<=(t||1e-9);
(async()=>{
  /* ---------- S source ---------- */
  {const cs=HTML.indexOf("/* MARKET DESK CI2 (T-58): chart menu forms"),ce=HTML.indexOf("/* MD SLOT CI2 CSS */"),js=HTML.indexOf("/* MARKET DESK CI2 (T-58): the Chart tab's right-click menu"),je=HTML.indexOf("/* MD SLOT CI2 JS */");
    ok(cs>0&&ce>cs&&js>0&&je>js,"S1 one CI2 CSS chunk and one CI2 JS chunk, each just above its slot comment",[cs,ce,js,je]);
    const css=HTML.slice(cs,ce),code=HTML.slice(js,je);let u=HTML.slice(0,cs)+HTML.slice(ce,js)+HTML.slice(je);
    const BPH='return h+\'<div class="ebb" role="tabpanel">\'+body+\'</div>\'}\n',LIVE=/function exBpLive\(\)\{.*\/\* MARKET DESK CI2 \*\/\n/;
    const EDITS=[['<td class="sy">\'+esc(mkName(s))+\'</td><td class="\'+(lg?"up":"dn")','<td class="sy">\'+esc(s)+\'</td><td class="\'+(lg?"up":"dn")',1,"Positions symbol cell"],
      ['<td class="sy">\'+esc(mkName(t.asset||""))+\'</td>','<td class="sy">\'+esc(t.asset||"")+\'</td>',2,"Trades and Journal symbol cells"],
      ['"No medium or high releases for "+mkName(a)+" this week"','"No medium or high releases for "+a+" this week"',1,"News empty message"],
      ['drwBar(H);drwRender(H,true);exBpLive();return}','drwBar(H);drwRender(H,true);return}',1,"refresh after the risk reward tool's placing gesture"],
      ['if(dkIsPos(o))exBpLive();','',1,"refresh after a position is deleted"]];
    for(const [now,was,n,what] of EDITS){ok(u.split(now).length===n+1,"S1b edit outside the slots: "+what+" ("+n+")",u.split(now).length-1);u=u.split(now).join(was)}
    ok(LIVE.test(u)&&u.includes(BPH),"S1c one exBpLive() after exBpHtml()");u=u.replace(LIVE,"");
    ok(u===BHTML,"S2 the build minus the two CI2 chunks, and those reviewed edits, is the base (CI1) byte for byte",[u.length,BHTML.length]);
    const rules=css.replace(/\/\*[\s\S]*?\*\//g,"").split("}").map(x=>x.trim()).filter(Boolean).map(x=>x.split("{")[0].trim());
    ok(rules.length>10&&rules.every(sel=>sel.split(",").every(x=>/^\.mddlg(?![\w-])/.test(x.trim()))),"S3 every CI2 CSS rule is rooted at .mddlg ("+rules.length+")",rules.filter(sel=>!sel.split(",").every(x=>/^\.mddlg(?![\w-])/.test(x.trim()))));
    ok(!/#[0-9a-fA-F]{3,8}\b|rgba?\(|hsla?\(/.test(css.replace(/\/\*[\s\S]*?\*\//g,"")),"S4 no colour literal in the CI2 CSS");
    const cc=code.replace(/\/\*[\s\S]*?\*\//g,"");ok(!/#[0-9a-fA-F]{6}\b|rgba?\(|hsla?\(/.test(cc.replace('u4(d.color||DT_COL[d.type]||"#2962ff")',"")),"S4b no colour literal in the CI2 JS (one exception: the Drawings tab swatch keeps the base's own fallback colour, the literal moved verbatim from exDrwHtml, integration review fix)");
    ok(cc.split('u4(d.color||DT_COL[d.type]||"#2962ff")').length===2&&/function exDrwHtml\(\)\{[\s\S]*?u4\(d\.color\|\|DT_COL\[d\.type\]\|\|"#2962ff"\)/.test(BHTML),"S4c the swatch fallback is exactly the base's (u4(d.color||DT_COL[d.type]||\"#2962ff\")), once");
    ok(!/\b(setInterval|setTimeout|requestAnimationFrame\(\s*function|MutationObserver|ResizeObserver|XMLHttpRequest|WebSocket|sendBeacon|EventSource)\b/.test(cc.replace(/requestAnimationFrame\(\(\)=>\{raf=0|if\(!raf\)raf=requestAnimationFrame\(paint\)/g,"")),"S5 no timer, observer or network call in the CI2 code (the table view's one rAF is its scroll coalescing)");
    ok(!/\bfetch\s*\(/.test(cc),"S5b no fetch in the CI2 code");
    ok(HTML.split("MARKET DESK CI2").length-1>=2&&HTML.split("/* MD SLOT CI2 JS */").length===2&&HTML.split("/* MD SLOT CI2 CSS */").length===2,"S6 slot comments kept once each")}
  /* ---------- L labels ---------- */
  {const P=await page();const w=P.w;
    for(const [sym,dec,name] of [["EURUSD",5,"EURUSD"],["USDJPY",3,"USDJPY"],["US500",2,"US500"],["XAUUSD",2,"XAUUSD"],["HL:BTC",1,"BTC-PERP"],["HL:xyz:XYZ100",2,"Nasdaq 100"]]){/* T-53: every market printed as text goes through mkName, as the chart does: "Nasdaq 100", "BTC-PERP", never "HL:..." (it was pvName's "Nasdaq 100 perp" before main added mkName) */if(sym==="HL:xyz:XYZ100")P.ev("PV.by['HL:xyz:XYZ100']={id:'HL:xyz:XYZ100',coin:'xyz:XYZ100',name:'Nasdaq 100',short:'NQ',group:'Indices',dex:'xyz'}");
      P.ev("EX.sym="+JSON.stringify(sym));P.ev("DK.data["+JSON.stringify(sym)+"]=Object.assign(DK.data["+JSON.stringify(sym)+"]||{},{dec:"+dec+"})");P.ev("DRW.hosts.ex.key=''");
      const ev=P.cm(500,150);const px=(1.11-100/20000).toFixed(dec);
      ok(ev.defaultPrevented&&P.$("#mdLayer .mdpop"),"L1 "+sym+": right-click on the plot opens the menu and keeps the browser's own away");
      const it=P.items();const below=sym==="HL:BTC";const want=["Reset chart view","Copy price "+px,"Paste","Add alert on "+name+" at "+px+"\u2026","Sell 1 "+name+" @ "+px+(below?" stop":" limit"),"Buy 1 "+name+" @ "+px+(below?" limit":" stop"),"Add order on "+name+" at "+px+"\u2026","Lock vertical cursor line by time","Table view","Object tree","Chart template","Remove 2 indicators","Settings\u2026"];
      ok(JSON.stringify(it)===JSON.stringify(want),"L2 "+sym+" ("+dec+" decimals, "+name+"): every label with the price as the scale writes it",it);P.ev("mdMenu.close()")}
    P.ev("EX.sym='EURUSD'");P.ev("DRW.hosts.ex.key=''");P.cm(500,150);
        {const r=P.$$("#mdLayer .mdpop:first-of-type .mdi").map(x=>[x.querySelector(".mdlb").textContent.split(" ")[0],(x.querySelector(".mdky")||{textContent:""}).textContent]).filter(x=>x[1]);
      ok(JSON.stringify(r)===JSON.stringify([["Reset","\u2325 R"],["Paste","\u2318 V"],["Add","\u2325 A"],["Sell","\u2325 \u21e7 S"],["Buy","\u2325 \u21e7 B"],["Add","\u21e7 T"]]),"L3 shortcuts: \u2325 R, \u2318 V, \u2325 A, \u2325 \u21e7 S, \u2325 \u21e7 B, \u21e7 T",r)}
    ok(P.$$("#mdLayer .mdpop:first-of-type .mdsep").length===6,"L4 six separators as in the layout (after Reset, Paste, Add order, Lock, Chart template, Remove)",P.$$("#mdLayer .mdpop:first-of-type .mdsep").length);
    ok(P.row("Paste").classList.contains("dis"),"L5 Paste is disabled with nothing copied");P.ev("mdMenu.close()");
    P.ev("MDX.clip={kind:'drawing',obj:{}};window.__pa=[];MDX.paste=at=>__pa.push(at&&at.x)");P.cm(500,150);ok(!P.row("Paste").classList.contains("dis"),"L5b Paste is enabled once MDX.clip and MDX.paste exist");await P.pick("Paste");ok(P.ev("__pa.length")===1&&P.ev("__pa[0]")===400,"L5c Paste calls MDX.paste(at) with the cursor point",P.ev("__pa"));P.ev("MDX.clip=undefined;MDX.paste=undefined");
    P.ev("EXLAY.ict=false");P.ev("DRW.hosts.ex.key=''");P.cm(500,150);ok(P.items().indexOf("Remove 1 indicator")>=0,"L6 one indicator on: 'Remove 1 indicator'",P.items());P.ev("mdMenu.close()");
    P.ev("EXLAY.zones=false");P.cm(500,150);ok(P.items().every(x=>!/^Remove/.test(x))&&P.$$("#mdLayer .mdpop:first-of-type .mdsep").length===5,"L6b none on: no Remove item and no extra separator",P.items());P.ev("mdMenu.close()");
    P.ev("EXLAY.ict=true;EXLAY.zones=true");
    ok(P.errs.length===0,"L7 0 page errors",P.errs);P.close()}
  /* ---------- Z no raw market code on screen (T-53, main's m39_no_codes.js scans the page; it cannot open these) ---------- */
  {const P=await page();P.ev("PV.by['HL:xyz:XYZ100']={id:'HL:xyz:XYZ100',coin:'xyz:XYZ100',name:'Nasdaq 100',short:'NQ',group:'Indices',dex:'xyz'};PV.by['HL:BTC']={id:'HL:BTC',coin:'BTC',name:'BTC',group:'Crypto'}");
    const bad=[];const scan=tag=>{for(const el of P.$$("body *")){if(el.tagName==="SCRIPT"||el.tagName==="STYLE")continue;for(const at of ["title","aria-label","placeholder","value"]){const v=el.getAttribute&&el.getAttribute(at);if(v&&/HL:/.test(v))bad.push(tag+" ["+at+"] "+v.slice(0,80))}
      for(const n of el.childNodes)if(n.nodeType===3&&/HL:/.test(n.textContent)){bad.push(tag+" text <"+el.tagName+"."+el.className+"> "+n.textContent.trim().slice(0,80))};if(el.value&&/HL:/.test(el.value))bad.push(tag+" value "+el.value.slice(0,60))}};
    for(const sym of ["HL:xyz:XYZ100","HL:BTC"]){bad.length=0;P.ev("EX.sym="+JSON.stringify(sym));P.ev("DRW.hosts.ex.key=''");
      P.cm(500,150);scan(sym+" menu");await P.pick("Add alert");scan(sym+" alert dialog");P.ev("mdDlg.close()");
      P.ev("MDX.addAlert({sym:EX.sym,price:1.1,label:''})");scan(sym+" alert + toast");
      P.cm(500,150);await P.pick("Sell 1");scan(sym+" sell placed");
      P.cm(500,150);await P.pick("Add order");scan(sym+" add order dialog");P.ev("mdDlg.close()");
      P.ev("MDX.tableView()");scan(sym+" table view");P.ev("mdDlg.close()");
      P.ev("MDX.objectTree()");await sleep(30);scan(sym+" object tree");P.ev("mdMenu.close()");
      {const bp=P.$(".exbp"),nm=P.ev("mkName(EX.sym)"),n=P.ev("Object.values(DK.pos).filter(p=>p.sym===EX.sym).length"),cells=bp?[...bp.querySelectorAll("td.sy")].map(t=>t.textContent):[];
        ok(n===1&&nm!==sym&&cells.includes(nm)&&!/HL:/.test(bp.textContent),"Z3 "+sym+": the planned order placed on it is in the bottom panel's Positions table as "+nm+" ("+cells.join(",")+"), and the panel has no HL:...",[n,nm,cells])}
      ok(bad.length===0,"Z1 "+sym+": no HL:... code in any text, title, aria-label, placeholder or value with the menu, the alert and order dialogs, the table view and the object tree open",bad.slice(0,4))}
    ok(P.errs.length===0,"Z2 0 page errors",P.errs);P.close()}
  /* ---------- O orders ---------- */
  {const P=await page();const w=P.w,wr0=P.claude.writes.length;
    P.cm(500,150);let it=P.items();ok(it.includes("Sell 1 EURUSD @ 1.10500 limit")&&it.includes("Buy 1 EURUSD @ 1.10500 stop"),"O1 above the last price (1.1001): Sell limit, Buy stop");P.ev("mdMenu.close()");
    P.cm(500,250);it=P.items();ok(it.includes("Sell 1 EURUSD @ 1.10000 stop")&&it.includes("Buy 1 EURUSD @ 1.10000 limit")&&it.indexOf("Sell 1 EURUSD @ 1.10000 stop")<it.indexOf("Buy 1 EURUSD @ 1.10000 limit"),"O2 below the last price: Buy limit, Sell stop; Sell is still listed first (both sides always shown)",it);P.ev("mdMenu.close()");
    P.cm(500,150);await P.pick("Sell 1");let L=P.pos();const atr=P.ev("drwAtr(drwGeo(DRW.hosts.ex))");
    const o=L[0];ok(L.length===1&&o.dir===-1&&o.sym==="EURUSD"&&o.entry===1.105,"O3 Sell places one planned short with entry = the menu's price (1.105)",o);
    ok(o&&near(o.sl,+(1.105+1.5*atr).toFixed(5))&&near(o.tp,+(1.105-2*1.5*atr).toFixed(5)),"O4 stop = 1.5 x the recent candle size above, target 2R below (M28's click defaults)",[o.sl,o.tp,atr]);
    ok(P.ev("DRW.hosts.ex.sel")===o.id&&!P.$(".drwbar").hidden&&/Short position/.test(P.$(".drwbar").textContent),"O5 the position is selected and the M28 bar shows");
    ok(o.t===P.ev("EX.bars[150].time")&&o.week&&o.exitMode==="auto","O6 on the clicked candle, the same fields a click placement stores",o);
    ok(P.store()["positions/"+o.id]&&P.store()["positions/"+o.id].entry===1.105,"O7 saved like any position (positions/<id>)");
    kd(P,{key:"z",code:"KeyZ",metaKey:true});await sleep(40);ok(P.pos().length===0&&!P.store()["positions/"+o.id],"O8 \u2318Z removes it again (and the save)");
    P.cm(500,150);await P.pick("Buy 1");L=P.pos();ok(L.length===1&&L[0].dir===1&&L[0].entry===1.105&&near(L[0].sl,+(1.105-1.5*atr).toFixed(5))&&near(L[0].tp,+(1.105+3*atr).toFixed(5)),"O9 Buy places a planned long, entry 1.105, defaults below / above",L[0]);
    kd(P,{key:"z",code:"KeyZ",metaKey:true});
    /* keys: Option+Shift+S / B with a crosshair point, then without */
    P.ev("MDX.ci2.cpt({x:400,y:200})");kd(P,{key:"S",code:"KeyS",altKey:true,shiftKey:true});L=P.pos();ok(L.length===1&&L[0].dir===-1&&L[0].entry===1.1,"O10 \u2325\u21e7S with the pointer on the plot: a planned short at the cursor price (1.10000)",L[0]);kd(P,{key:"z",code:"KeyZ",metaKey:true});
    kd(P,{key:"B",code:"KeyB",altKey:true,shiftKey:true});L=P.pos();ok(L.length===1&&L[0].dir===1&&L[0].entry===1.1,"O11 \u2325\u21e7B: a planned long at the cursor price",L[0]);kd(P,{key:"z",code:"KeyZ",metaKey:true});
    P.ev("MDX.ci2.cpt(null)");kd(P,{key:"S",code:"KeyS",altKey:true,shiftKey:true});L=P.pos();ok(L.length===1&&L[0].entry===P.ev("dkRd('EURUSD',EX.bars[199].close)"),"O12 no pointer on the plot: the last price",L[0]);kd(P,{key:"z",code:"KeyZ",metaKey:true});
    P.ev("DRW.hosts.ex.tool='rect'");kd(P,{key:"S",code:"KeyS",altKey:true,shiftKey:true});ok(P.pos().length===0,"O13 a drawing tool is on: the key does nothing");P.ev("DRW.hosts.ex.tool=''");
    const typ=P.d.createElement("input");P.d.body.appendChild(typ);kd(P,{key:"S",code:"KeyS",altKey:true,shiftKey:true},typ);ok(P.pos().length===0,"O14 typing in a field: the key does nothing");typ.remove();
    ok(P.net.length===0,"N1 no fetch / XHR / beacon at all while placing planned orders",P.net);
    const wr=P.claude.writes.slice(wr0);ok(wr.every(p=>/^positions\//.test(p)),"N2 the only writes are positions/<id>",wr);
    ok(P.errs.length===0,"O15 0 page errors",P.errs);P.close()}
  /* ---------- D Add order dialog ---------- */
  {const P=await page();const w=P.w;P.ev("MDX.ci2.cpt({x:400,y:200})");kd(P,{key:"T",code:"KeyT",shiftKey:true});
    ok(P.ev("mdDlg.isOpen()")&&/Add order on EURUSD/.test(P.$(".mddlg .mddt").textContent),"D1 \u21e7T opens the Add order dialog");
    const f=P.$(".mddlg form"),inp=k=>f.querySelector('[data-mdf="'+k+'"]');
    ok(inp("buy").getAttribute("aria-pressed")==="false"&&inp("sell").getAttribute("aria-pressed")==="false"&&inp("ok").disabled&&inp("entry").value==="1.10000","D2 neither side is preselected, Place is disabled, entry prefilled with the cursor price");
    const sub=()=>{f.dispatchEvent(new w.Event("submit",{bubbles:true,cancelable:true}))};
    inp("buy").click();ok(!inp("ok").disabled&&inp("buy").getAttribute("aria-pressed")==="true"&&inp("sl").value&&inp("tp").value,"D3 picking Buy enables Place and fills the tool's defaults",[inp("sl").value,inp("tp").value]);
    inp("sl").value="1.10100";inp("sl").dispatchEvent(new w.Event("input",{bubbles:true}));sub();ok(P.pos().length===0&&/stop has to be below the entry on a long/.test(f.querySelector('[data-mdf="err"]').textContent)&&P.ev("mdDlg.isOpen()"),"D4 a stop on the wrong side is refused with M28's wording; the dialog stays",f.querySelector('[data-mdf="err"]').textContent);
    inp("sl").value="1.09800";inp("tp").value="1.09000";inp("tp").dispatchEvent(new w.Event("input",{bubbles:true}));sub();ok(P.pos().length===0&&/target has to be above the entry on a long/.test(f.querySelector('[data-mdf="err"]').textContent),"D5 a target on the wrong side is refused",f.querySelector('[data-mdf="err"]').textContent);
    f.querySelector('[data-mdr="2"]').click();ok(near(+inp("tp").value,1.104,1e-9),"D6 the 2R button sets the target 2 x the stop distance (1.1 + 2 x 0.002)",inp("tp").value);
    f.querySelector('[data-mdr="1.5"]').click();ok(near(+inp("tp").value,1.103,1e-9),"D6b 1.5R");
    inp("entry").value="1.10000";sub();const L=P.pos();ok(L.length===1&&L[0].dir===1&&L[0].entry===1.1&&L[0].sl===1.098&&L[0].tp===1.103&&!P.ev("mdDlg.isOpen()"),"D7 Place puts the long with the typed entry, stop and target, and closes",L[0]);
    kd(P,{key:"z",code:"KeyZ",metaKey:true});ok(P.pos().length===0,"D8 \u2318Z undoes it");
    kd(P,{key:"T",code:"KeyT",shiftKey:true});P.$(".mddlg [data-mdf=sell]").click();const f2=P.$(".mddlg form");f2.querySelector('[data-mdf="sl"]').value="1.0990";f2.querySelector('[data-mdf="tp"]').value="1.0900";f2.dispatchEvent(new w.Event("submit",{bubbles:true,cancelable:true}));
    ok(/stop has to be above the entry on a short/.test(f2.querySelector('[data-mdf="err"]').textContent),"D9 a short with the stop below the entry is refused");
    f2.querySelector('[data-mdf="sl"]').value="1.1020";f2.dispatchEvent(new w.Event("submit",{bubbles:true,cancelable:true}));const S2=P.pos();ok(S2.length===1&&S2[0].dir===-1&&S2[0].sl===1.102&&S2[0].tp===1.09,"D10 a short with stop above and target below is placed",S2[0]);
    kd(P,{key:"Escape",code:"Escape"});
    P.cm(500,150);await P.pick("Add order on");ok(P.ev("mdDlg.isOpen()")&&P.$(".mddlg form [data-mdf=entry]").value==="1.10500","D11 the menu item opens the same dialog with the menu's price");P.ev("mdDlg.close()");
    ok(P.net.length===0&&P.errs.length===0,"D12 no network, 0 page errors",[P.net,P.errs]);P.close()}
  /* ---------- A alerts ---------- */
  {const P=await page();const w=P.w;P.ev("MDX.ci2.cpt({x:400,y:200})");kd(P,{key:"\u00e5",code:"KeyA",altKey:true});
    ok(P.ev("mdDlg.isOpen()")&&/Add alert on EURUSD/.test(P.$(".mddlg .mddt").textContent)&&P.$('.mddlg [data-mdf="price"]').value==="1.10000","A1 \u2325A: the dialog opens with the cursor price");
    P.$('.mddlg [data-mdf="price"]').value="1.1050";P.$('.mddlg [data-mdf="label"]').value="NY open";P.$(".mddlg form").dispatchEvent(new w.Event("submit",{bubbles:true,cancelable:true}));await sleep(30);
    let al=P.ev("JSON.parse(JSON.stringify(CHS.alerts||[]))");ok(al.length===1&&al[0].sym==="EURUSD"&&al[0].price===1.105&&al[0].label==="NY open"&&al[0].did===null&&al[0].id&&al[0].at,"A2 Create stores {id, sym, price, label, did, at} in settings/chart alerts",al);
    ok(P.store()["settings/chart"]&&P.store()["settings/chart"].alerts.length===1,"A3 written to settings/chart");
    const g=P.$('.mdov .mdal[data-aid]');ok(!!g,"A4 a dashed alert line is drawn from the render cycle");const ln=g&&g.querySelector("line");
    ok(ln&&near(+/translate\(0 ([-\d.e]+)\)/.exec(g.getAttribute("transform")||"")[1]+ +ln.getAttribute("y1"),(1.11-1.105)*20000,1e-6)&&/6 4/.test(ln.getAttribute("stroke-dasharray"))&&near(+ln.getAttribute("x2"),1000),"A5 at the price's y (the group's transform, the line at 0 inside it), full plot width, dashed",ln&&ln.outerHTML);
    ok(/1\.10500/.test(g.textContent)&&/NY open/.test(g.textContent)&&g.querySelector("path"),"A6 a bell label with the price (and the label) at the right edge");
    ok(P.$(".mdov").style.pointerEvents==="none","A6b the overlay itself never takes the pointer; only the line and its label do");
    /* integration (lag): a drawing drag changes DRW.ver / the selection / the hover on every frame (the page's own render calls are not forced); none of that may rebuild the alert overlay: its alert group's key is the price scale + the alerts, its vertical-line group's key adds the time range */
    {const n0=P.$(".mdov .mdal");P.ev("(function(){const H=DRW.hosts.ex;DRW.ver++;H.sel='zz';H.hov='zz';MDX.ci2.soft();DRW.ver++;H.sel=null;H.hov=null;MDX.ci2.soft();return 1})()");
      ok(!!n0&&P.$(".mdov .mdal")===n0,"A6c a drawing change, a selection and a hover leave the alert overlay as it is (same DOM node: not rebuilt per drag frame)");
      ok(P.$$(".mdov .mdgv, .mdov .mdga").length===2,"A6d the overlay has two groups, vertical line and alerts, each redrawn on its own key")}
    /* click the line */
    g.querySelector("[data-aid]").dispatchEvent(new w.MouseEvent("click",{bubbles:true,clientX:300,clientY:150}));ok(P.items().join("|")==="Edit alert\u2026|Remove alert","A7 clicking the alert line opens Edit / Remove",P.items());
    await P.pick("Edit alert");ok(P.ev("mdDlg.isOpen()")&&P.$('.mddlg [data-mdf="price"]').value==="1.10500","A8 Edit opens the dialog with its price");
    P.$('.mddlg [data-mdf="price"]').value="1.1060";P.$(".mddlg form").dispatchEvent(new w.Event("submit",{bubbles:true,cancelable:true}));al=P.ev("JSON.parse(JSON.stringify(CHS.alerts))");ok(al.length===1&&al[0].price===1.106&&al[0].id,"A9 Save changes the price, same id",al);
    kd(P,{key:"z",code:"KeyZ",metaKey:true});ok(P.ev("CHS.alerts[0].price")===1.105,"A9b \u2318Z undoes the edit");
    /* a bad price is refused */
    kd(P,{key:"\u00e5",code:"KeyA",altKey:true});P.$('.mddlg [data-mdf="price"]').value="";P.$(".mddlg form").dispatchEvent(new w.Event("submit",{bubbles:true,cancelable:true}));ok(P.ev("CHS.alerts.length")===1&&P.ev("mdDlg.isOpen()"),"A10 an empty price keeps the dialog open and stores nothing");P.ev("mdDlg.close()");
    /* object tree lists it */
    P.ev("MDX.objectTree()");await sleep(30);ok(/Alerts/.test((P.$("#exDrwL")||{textContent:""}).textContent)&&P.$$("#exDrwL .mdalu li").length===1,"A11 the Object tree has an Alerts group with the alert",(P.$("#exDrwL")||{}).textContent);
    /* reload: the stored alert is drawn again */
    const st=JSON.parse(JSON.stringify(P.store()["settings/chart"]));P.close();
    const Q=await page({open:{mutDb:s=>{s["settings/chart"]=st}}});await sleep(30);Q.ev("DRW.hosts.ex.key=''");Q.ev("MDX.ci2.render()");
    ok(Q.ev("CHS.alerts&&CHS.alerts.length")===1&&!!Q.$(".mdov .mdal"),"A12 store -> reload: the same alert is loaded and drawn");
    Q.$(".mdov .mdal [data-aid]").dispatchEvent(new Q.w.MouseEvent("contextmenu",{bubbles:true,cancelable:true,clientX:300,clientY:150}));await Q.pick("Remove alert");
    ok(Q.ev("CHS.alerts.length")===0&&!Q.$(".mdov .mdal")&&Q.store()["settings/chart"].alerts.length===0,"A13 Remove (from the right-click menu on the line) deletes it everywhere");
    kd(Q,{key:"z",code:"KeyZ",metaKey:true});ok(Q.ev("CHS.alerts.length")===1&&!!Q.$(".mdov .mdal"),"A14 \u2318Z brings it back");
    /* MDX.addAlert (the CI4 contract) */
    const r=Q.ev("(function(){const a=MDX.addAlert({sym:'EURUSD',price:1.0999,label:'zone top',did:'dX'});return JSON.parse(JSON.stringify(a))})()");ok(r&&r.did==="dX"&&r.price===1.0999&&r.label==="zone top"&&Q.ev("CHS.alerts.length")===2,"A15 MDX.addAlert({sym, price, label, did}) stores it with the drawing id",r);
    Q.ev("EX.sym='GBPUSD';DRW.hosts.ex.key=''");Q.ev("MDX.ci2.render()");ok(!Q.$(".mdov .mdal"),"A16 alerts are per symbol: none drawn on another market");
    ok(Q.net.length===0&&Q.errs.length===0,"A17 no network; 0 page errors",[Q.net,Q.errs]);Q.close()}
  /* ---------- V vertical line ---------- */
  {const P=await page();const w=P.w;P.cm(500,150);ok(!!P.row("Lock vertical cursor line by time"),"V1 menu offers Lock vertical cursor line by time");await P.pick("Lock vertical");
    const lk=P.ev("JSON.stringify(MDX.ci2.vlock())"),t150=P.ev("EX.bars[150].time");ok(JSON.parse(lk).EURUSD===t150,"V2 locked at the cursor's bar time (per symbol)",lk);
    /* V2b / V2c (lag): while a drawing is dragged (H.drag) the overlay does no key work; the first render after the drag compares again and moves the line */
    {const vx=()=>P.$(".mdov .mdvl");const x0=vx();P.ev("(function(){const H=DRW.hosts.ex;H.drag={};__R.from+=10;__R.to+=10;DRW.ver++;MDX.ci2.soft();return 1})()");
      ok(vx()===x0,"V2b during a drawing drag the locked line is left alone (the same DOM node: no key work, no rebuild, on those frames; through the page's wrapped render, `MDX.ci2.soft()`, not the unwrapped copy EXPOSE hands out)");
      P.ev("(function(){const H=DRW.hosts.ex;H.drag=null;DRW.ver++;MDX.ci2.soft();return 1})()");
      ok(vx()!==x0&&!!vx(),"V2c the first render after the drag compares the keys again: the new time range redraws the line (a new node)");
      P.ev("(function(){__R.from-=10;__R.to-=10;DRW.hosts.ex.key='';DRW.ver++;MDX.ci2.render();return 1})()")}
    ok(JSON.parse(P.ev("localStorage.getItem('mdVLock')")).EURUSD===t150,"V3 stored in localStorage mdVLock");
    const ln=P.$(".mdov .mdvl line");ok(ln&&near(+ln.getAttribute("x1"),400,1e-6)&&/5 4/.test(ln.getAttribute("stroke-dasharray")),"V4 a dashed vertical line at that bar's x",ln&&ln.outerHTML);
    P.ev("EX.chart.timeScale().logicalToCoordinate=l=>(l-120)*8;DRW.hosts.ex.key='';MDX.ci2.render()");ok(near(+P.$(".mdov .mdvl line").getAttribute("x1"),240,1e-6),"V5 the line stays on its bar when the view moves (pan / zoom)");
    P.ev(FAKE);P.cm(500,150);const it=P.items();ok(it.includes("Unlock vertical cursor line")&&P.row("Unlock").getAttribute("aria-checked")==="true","V6 locked: the item reads 'Unlock vertical cursor line' with a check",it);await P.pick("Unlock");
    ok(P.ev("JSON.stringify(MDX.ci2.vlock())")==="{}"&&!P.$(".mdov .mdvl")&&P.ev("localStorage.getItem('mdVLock')")==="{}","V7 unlocking removes the line and the stored value");
    P.cm(500,150);await P.pick("Lock vertical");const st=P.ev("localStorage.getItem('mdVLock')");P.close();
    const Q=await page({ls:{mdVLock:st}});Q.ev("DRW.hosts.ex.key=''");Q.ev("MDX.ci2.render()");ok(!!Q.$(".mdov .mdvl"),"V8 reload: the locked line is drawn again");
    Q.ev("EX.sym='GBPUSD';DRW.hosts.ex.key=''");Q.ev("MDX.ci2.render()");ok(!Q.$(".mdov .mdvl"),"V9 per symbol: another market has no line");
    Q.ev("EX.sym='EURUSD';EX.tf='h1';DRW.hosts.ex.key=''");Q.ev("MDX.ci2.render()");ok(!!Q.$(".mdov .mdvl line"),"V10 a different timeframe: still drawn (the time maps to the containing bar)");
    ok(Q.errs.length===0,"V11 0 page errors",Q.errs);Q.close()}
  /* ---------- T table ---------- */
  {const P=await page();P.cm(500,150);await P.pick("Table view");
    const tv=P.$(".mddlg .mdtv");ok(tv&&tv.dataset.n==="100","T1 the dialog lists the visible candles only (logical 100..199 = 100 of 200)",tv&&tv.dataset.n);
    const rows=P.$$(".mddlg .mdtw .mdtr");ok(rows.length===60,"T2 only a 60-row window is in the page",rows.length);
    const b=P.ev("EX.bars[199]"),c=[...rows[0].children].map(x=>x.textContent);ok(c[0]===P.ev("exCrossTime(EX.bars[199].time)")&&c[1]===P.ev("exPxFmt(EX.bars[199].open)")&&c[2]===P.ev("exPxFmt(EX.bars[199].high)")&&c[3]===P.ev("exPxFmt(EX.bars[199].low)")&&c[4]===P.ev("exPxFmt(EX.bars[199].close)"),"T3 newest first: time (the chart's format) and O H L C at the scale's precision",c);
    ok(P.$$(".mddlg .mdth span").map(x=>x.textContent).join()==="Time (ET),Open,High,Low,Close","T4 header: Time (ET), Open, High, Low, Close");
    ok(/sticky/.test(HTML.slice(HTML.indexOf(".mddlg .mdth"),HTML.indexOf(".mddlg .mdth")+200)),"T4b the header row is sticky");
    const sc=P.$(".mddlg .mdts");sc.scrollTop=24*50;sc.dispatchEvent(new P.w.Event("scroll"));await sleep(60);const r2=P.$$(".mddlg .mdtw .mdtr");ok(r2.length===60&&r2[0].children[0].textContent===P.ev("exCrossTime(EX.bars[199-40].time)"),"T5 scrolling moves the window (rAF-coalesced)",r2[0].children[0].textContent);
    P.ev("mdDlg.close()");P.ev("window.__R.from=150;window.__R.to=170.4");P.cm(500,150);await P.pick("Table view");ok(P.$(".mddlg .mdtv").dataset.n==="21"&&P.$$(".mddlg .mdtw .mdtr").length===21,"T6 reopened after a pan: the new range (150..170 = 21 candles)",P.$(".mddlg .mdtv").dataset.n);P.ev("mdDlg.close()");
    /* 2,000 rows */
    P.ev("(function(){const b=[],t0=Date.UTC(2025,0,1)/1000;for(let i=0;i<2500;i++){const o=1.08+(i%50)*0.0001;b.push({time:t0+i*900,open:o,high:o+0.0008,low:o-0.0008,close:o+0.0002})}EX.bars=b;EX.all=b;window.__R.from=0;window.__R.to=2499})()");
    const t0=Date.now();P.cm(500,150);await P.pick("Table view");const dt=Date.now()-t0;ok(P.$(".mddlg .mdtv").dataset.n==="2500"&&P.$$(".mddlg .mdtw .mdtr").length===60,"T7 2,500 visible candles: 2,500 counted, 60 rows in the page",[P.$(".mddlg .mdtv").dataset.n,P.$$(".mddlg .mdtw .mdtr").length]);
    ok(dt<400,"T8 opens fast (jsdom "+dt+" ms)",dt);ok(P.$(".mddlg .mdtp").style.height==="60000px","T9 the scroll height is the full list (virtualised)");
    kd(P,{key:"Escape",code:"Escape"});ok(!P.ev("mdDlg.isOpen()"),"T10 Esc closes it");ok(P.errs.length===0,"T11 0 page errors",P.errs);P.close()}
  /* ---------- R object tree, reset, copy, settings, indicators, templates ---------- */
  {const t=Date.UTC(2026,11,10,0,0)/1000;const P=await page({nofake:true,open:{mutDb:st=>{st["drawings/d1"]={type:"rect",sym:"EURUSD",t1:t,p1:1.09,t2:t+9000,p2:1.08,text:"",color:"#2962ff"};st["drawings/d2"]={type:"hline",sym:"EURUSD",p:1.085,text:"",color:"#f23645"};st["drawings/d3"]={type:"trend",sym:"EURUSD",t1:t,p1:1.09,t2:t+9000,p2:1.08,text:"",color:"#089981"};st["drawings/o1"]={type:"rect",sym:"GBPUSD",t1:t,p1:1.3,t2:t+9000,p2:1.2,text:""}}}});const w=P.w;
    /* the chart is the page's own stub here: open the tree through the API */P.ev("MDX.objectTree()");await sleep(60);
    ok(P.ev("S.exRTab")==="drw"&&P.ev("S.exSide")===true&&!!P.$("#exDrwL"),"R1 Object tree opens the right panel at the Drawings tab");
    let rows=P.$$("#exDrwL .mdalu li").length,dr=P.$$("#exDrwL ul:not(.mdalu) li");ok(dr.length===3,"R2 one row per drawing on this market (3, not the GBPUSD one)",dr.length);
    const btn=(id,k)=>P.$('#exDrwL [data-mdot="'+k+":"+id+'"]');
    ok(dr.every(l=>l.querySelector('[data-mdot^="hid"]')&&l.querySelector('[data-mdot^="lock"]')&&l.querySelector("[data-exddel]")&&l.querySelector("[data-exdsel]")),"R3 every row: select, hide, lock, delete");
    btn("d1","hid").click();await sleep(30);ok(P.ev("DK.drw.d1.hid")===true&&P.$$("#exDrwL ul:not(.mdalu) li").length===3,"R4 hide sets hid and the row stays listed",P.ev("DK.drw.d1.hid"));
    ok(P.$$("#exDrwL .mdhid").length===1&&/eyeoff|M2 2l12 12/.test(btn("d1","hid").innerHTML)&&P.$('#exDrwL .mdhid [data-exdsel]')===null,"R5 the hidden row is dimmed with an eye-off icon");
    ok(!P.ev("drwList(DRW.hosts.ex,'EURUSD').some(d=>d.id==='d1')"),"R6 a hidden drawing is not drawn");
    kd(P,{key:"z",code:"KeyZ",metaKey:true});await sleep(30);P.ev("exDrwLive(true)");ok(P.ev("DK.drw.d1.hid")===undefined&&P.$$("#exDrwL .mdhid").length===0,"R7 \u2318Z shows it again",P.ev("DK.drw.d1.hid"));
    btn("d2","lock").click();await sleep(30);ok(P.ev("DK.drw.d2.lock")===true&&btn("d2","lock").getAttribute("aria-pressed")==="true","R8 lock sets lock and shows pressed");kd(P,{key:"z",code:"KeyZ",metaKey:true});ok(!P.ev("DK.drw.d2.lock"),"R8b \u2318Z unlocks");
    P.$('#exDrwL [data-exddel="d3"]').click();await sleep(120);P.ev("exDrwLive(true)");ok(!P.ev("DK.drw.d3")&&P.$$("#exDrwL ul:not(.mdalu) li").length===2,"R9 delete removes the drawing and its row");kd(P,{key:"z",code:"KeyZ",metaKey:true});await sleep(10);P.ev("exDrwLive(true)");ok(!!P.ev("DK.drw.d3")&&P.$$("#exDrwL ul:not(.mdalu) li").length===3,"R10 \u2318Z brings it back");
    ok(P.ev("DK.drw.d1.t1")===P.ev("Date.UTC(2026,11,10,0,0)/1000")&&P.ev("DK.drw.d1.p1")===1.09,"R10b geometry untouched");
    P.close()}
  {const P=await page();const w=P.w;
    /* reset */
    P.cm(500,150);await P.pick("Reset chart view");ok(P.ev("window.__vr&&window.__vr.from")===40&&P.ev("window.__vr.to")===240,"R11 Reset chart view = the page's own reset (default range 160 back, 40 forward)",P.ev("window.__vr"));
    /* copy */
    P.cm(500,150);await P.pick("Copy price");ok(P.clip.join()==="1.10500","R12 Copy price writes the formatted price to the clipboard",P.clip);ok(/Copied 1\.10500/.test(P.$(".toast")&&P.$(".toast").textContent),"R12b toast 'Copied 1.10500'");
    P.ev("Object.defineProperty(navigator,'clipboard',{value:undefined,configurable:true});window.__ec=[];document.execCommand=c=>{const t=document.querySelector('textarea[readonly]');__ec.push(c+':'+(t&&t.value));return true}");P.cm(500,250);await P.pick("Copy price");ok(P.ev("__ec.join()")==="copy:1.10000"&&!P.$("textarea[readonly]"),"R13 without the clipboard API: the textarea fallback copies and cleans up",P.ev("__ec"));
    /* settings */
    P.cm(500,150);await P.pick("Settings");ok(P.ev("S.exRTab")==="lay"&&P.ev("S.exSide")===true&&!!P.$(".exlayt"),"R14 Settings\u2026 opens the Chart tab's own settings (the Layers tab: layers, strength, ICT settings)");
    /* remove indicators */
    P.ev("EXLAY.ict=true;EXLAY.zones=true");P.cm(500,150);await P.pick("Remove 2");ok(P.ev("EXLAY.ict")===false&&P.ev("EXLAY.zones")===false&&/Removed 2 indicators/.test(P.$(".toast").textContent)&&/\u2318Z/.test(P.$(".toast").textContent),"R15 Remove 2 indicators turns ICT and Zones off with a toast that names \u2318Z",P.$(".toast").textContent);
    ok(JSON.parse(P.ev("localStorage.getItem('sfpExLay')")).ict===false,"R15b saved with the page's own layer key");
    kd(P,{key:"z",code:"KeyZ",metaKey:true});ok(P.ev("EXLAY.ict")===true&&P.ev("EXLAY.zones")===true,"R16 \u2318Z restores both");
    P.ev("EXLAY.zones=false");P.cm(500,150);await P.pick("Remove 1");ok(!P.ev("EXLAY.ict")&&!P.ev("EXLAY.zones"),"R17 Remove 1 indicator");kd(P,{key:"z",code:"KeyZ",metaKey:true});ok(P.ev("EXLAY.ict")===true&&P.ev("EXLAY.zones")===false,"R17b undo restores only what it removed");P.ev("EXLAY.zones=true");
    /* templates */
    P.ev("CHS.ict=.5;CHS.posFill=.4;EXLAY.pos=false;ICTO.cbdr=false;ICTO.sdn=3");P.cm(500,150);P.hover("Chart template");ok(P.items().join("|")==="Save chart template\u2026","R18 Chart template \u25b8 with nothing saved: only 'Save chart template\u2026'",P.items());
    await P.pick("Save chart template");ok(P.ev("mdDlg.isOpen()"),"R19 a name dialog");P.$('.mddlg [data-mdf="name"]').value="";P.$(".mddlg form").dispatchEvent(new w.Event("submit",{bubbles:true,cancelable:true}));ok(P.ev("mdDlg.isOpen()")&&!P.ev("CHS.chartTpl"),"R19b an empty name is refused");
    P.$('.mddlg [data-mdf="name"]').value="Quiet";P.$(".mddlg form").dispatchEvent(new w.Event("submit",{bubbles:true,cancelable:true}));await sleep(30);
    const tp=P.ev("JSON.parse(JSON.stringify(CHS.chartTpl))");ok(tp.Quiet&&tp.Quiet.chs.ict===.5&&tp.Quiet.chs.posFill===.4&&!("alerts" in tp.Quiet.chs)&&!("chartTpl" in tp.Quiet.chs)&&tp.Quiet.ict.cbdr===false&&tp.Quiet.ict.sdn===3&&tp.Quiet.lay.pos===false,"R20 saved as {chs, ict, lay} (no alerts / templates inside)",tp);
    ok(P.store()["settings/chart"].chartTpl.Quiet,"R20b written to settings/chart chartTpl");
    P.ev("CHS.ict=1;CHS.posFill=.2;EXLAY.pos=true;EXLAY.ict=false;ICTO.cbdr=true;ICTO.sdn=2;MDX.addAlert({sym:'EURUSD',price:1.09,label:'keep'})");
    P.cm(500,150);P.hover("Chart template");ok(P.items().join("|")==="Save chart template\u2026|Quiet","R21 the list shows it",P.items());await P.pick("Quiet");
    ok(P.ev("CHS.ict")===.5&&P.ev("CHS.posFill")===.4&&P.ev("EXLAY.pos")===false&&P.ev("EXLAY.ict")===true&&P.ev("ICTO.cbdr")===false&&P.ev("ICTO.sdn")===3&&/Template Quiet loaded/.test(P.$(".toast").textContent),"R22 click loads it through the page's own state (CHS, EXLAY, ICTO) and toasts 'Template Quiet loaded'",P.$(".toast").textContent);
    ok(JSON.parse(P.ev("localStorage.getItem('sfpIct')")).sdn===3&&JSON.parse(P.ev("localStorage.getItem('sfpExLay')")).pos===false&&P.store()["settings/chart"].ict===.5,"R22b ICT, layers and chart settings saved by the page's own keys");
    ok(P.ev("CHS.alerts.length")===1&&P.ev("CHS.chartTpl.Quiet")&&true,"R23 loading keeps the alerts and the other templates");
    P.cm(500,150);P.hover("Chart template");const k=P.row("Quiet").querySelector(".mdky");ok(k&&k.textContent==="\u00d7","R24 each template has a small \u00d7 to delete");k.dispatchEvent(new w.MouseEvent("click",{bubbles:true}));await sleep(20);
    ok(!P.ev("CHS.chartTpl.Quiet")&&!P.ev("mdMenu.isOpen()")&&/Template Quiet deleted/.test(P.$(".toast").textContent),"R25 \u00d7 deletes it (and not load it)",P.ev("JSON.stringify(CHS.chartTpl)"));
    ok(P.ev("CHS.ict")===.5,"R25b deleting did not load it");
    /* keyboard in the menu */
    P.cm(500,150);kd(P,{key:"ArrowDown",code:"ArrowDown"});kd(P,{key:"ArrowDown",code:"ArrowDown"});ok(P.$("#mdLayer .mdi.mdon .mdlb").textContent==="Copy price 1.10500","R26 arrow keys move over items (separators skipped)",P.$("#mdLayer .mdi.mdon .mdlb").textContent);kd(P,{key:"Enter",code:"Enter"});await sleep(20);ok(P.clip.includes("1.10500")&&!P.ev("mdMenu.isOpen()"),"R27 Enter runs it");
    P.cm(500,150);kd(P,{key:"Escape",code:"Escape"});ok(!P.ev("mdMenu.isOpen()"),"R28 Esc closes the menu");
    ok(P.net.length===0,"N3 no fetch / XHR across the whole menu",P.net);ok(P.errs.length===0,"R29 0 page errors",P.errs);P.close()}
  /* ---------- F final review: templates keep what is not chart appearance ---------- */
  {const legacy={ict:.3,drw:{rect:{lo:.5}},drwTpl:{rect:{Ghost:{color:"#000000"}}},alerts:[{id:"old",sym:"EURUSD",price:1.01,label:"old",did:null,at:1}],chartTpl:{Stale:{chs:{}}},future:"old"};
    const P=await page({open:{mutDb:s=>{s["settings/chart"]={chartTpl:{Legacy:{chs:legacy,ict:{},lay:{}}},drw:{rect:{lo:.7}},future:"now"}}}});await sleep(30);
    const j=c=>P.ev("JSON.stringify("+c+")"),st=()=>P.store()["settings/chart"];
    P.ev("CHS.ict=.6;CHS.zones=.8");P.ev("mdTplSave('Clean')");await sleep(20);
    ok(JSON.stringify(Object.keys(JSON.parse(j("CHS.chartTpl.Clean.chs"))).sort())==='["ict","zones"]',"F1 a template stores only chart-appearance keys (ict, zones, posFill)",j("CHS.chartTpl.Clean.chs"));
    if(P.ev("typeof md39TplSave")==="function")P.ev("md39TplSave(DRW.hosts.ex,{type:'rect',color:'#f23645',lw:3},'Supply')");else P.ev("CHS.drwTpl={rect:{Supply:{color:'#f23645',lw:3}}};1");
    P.ev("MDX.addAlert({sym:'EURUSD',price:1.09,label:'keep'});CHS.ict=.2;CHS.posFill=.9;mdTplSave('Other');1");await sleep(20);
    P.ev("mdTplLoad('Clean')");await sleep(30);
    ok(P.ev("!!(CHS.drwTpl&&CHS.drwTpl.rect.Supply)")&&!!st().drwTpl&&!!st().drwTpl.rect.Supply,"F2 save chart tpl, save drawing tpl, load chart tpl: the drawing template is kept in memory and in settings/chart",[j("CHS.drwTpl"),st().drwTpl]);
    ok(P.ev("CHS.ict")===.6&&P.ev("CHS.zones")===.8&&P.ev("CHS.posFill===undefined")&&st().ict===.6&&st().posFill===undefined,"F3 the appearance keys are merged in; a slider the template left standard is standard again",j("CHS"));
    ok(P.ev("CHS.alerts.length")===1&&j("CHS.drw")==='{"rect":{"lo":0.7}}'&&P.ev("CHS.future")==="now"&&st().future==="now"&&!!st().chartTpl.Other,"F4 alerts, drawing defaults, the other templates and an unknown key are untouched",j("CHS"));
    P.ev("delete CHS.drwTpl.rect.Supply;1");P.ev("mdTplLoad('Other')");await sleep(30);P.ev("mdTplLoad('Clean')");await sleep(30);
    ok(!P.ev("!!(CHS.drwTpl&&CHS.drwTpl.rect&&CHS.drwTpl.rect.Supply)")&&!(st().drwTpl&&st().drwTpl.rect&&st().drwTpl.rect.Supply),"F5 delete the drawing template, load older chart templates: it is not resurrected",st().drwTpl);
    P.ev("mdTplLoad('Legacy')");await sleep(30);
    ok(P.ev("CHS.ict")===.3&&!P.ev("!!(CHS.drwTpl&&CHS.drwTpl.rect&&CHS.drwTpl.rect.Ghost)")&&P.ev("CHS.alerts.length")===1&&P.ev("CHS.alerts[0].label")==="keep"&&P.ev("!CHS.chartTpl.Stale&&!!CHS.chartTpl.Clean")&&P.ev("CHS.future")==="now"&&j("CHS.drw")==='{"rect":{"lo":0.7}}'&&!(st().drwTpl&&st().drwTpl.rect.Ghost),"F6 a template saved by the old build (drwTpl, alerts, chartTpl, drw inside) loads its appearance keys only",j("CHS"));
    ok(P.errs.length===0,"F7 0 page errors",P.errs);P.close()}
  /* ---------- B final review: the bottom panel shows a position at once. Every check is synchronous, right after the action (the fake db replays every subscription after a write, so a full render follows on the next microtask and would hide the gap; the real app's positions listener does not render the Chart tab), and the section and its collapse button are the same nodes (a panel-only refresh, no render()) ---------- */
  {const P=await page();const w=P.w;await sleep(800);await P.settle();/* a perp without candles: a planned order stays open (nodata), so the Positions tab lists it (on a synthetic price file it could count as closed) */P.ev(FAKE);P.ev("PV.by['HL:BTC']={id:'HL:BTC',coin:'BTC',name:'BTC',group:'Crypto'};EX.sym='HL:BTC';DRW.hosts.ex.key='';1");
    const rows=()=>P.$$("#main .exbp td.sy").map(t=>t.textContent).filter(x=>x==="BTC-PERP"),total=()=>+((P.$('#main .exbp [data-exbt="pos"] i')||{textContent:"0"}).textContent),open0=total();
    const act=async fn=>{await P.settle();P.ev(FAKE);P.ev("DRW.hosts.ex.key=''");const sec=P.$("#main .exbp"),btn=sec.querySelector(".exbx");fn();return{rows:rows(),n:total()-open0,same:P.$("#main .exbp")===sec&&sec.querySelector(".exbx")===btn}};
    const listed=r=>r.rows.length===1&&r.n===1&&r.same,gone=r=>r.rows.length===0&&r.n===0&&r.same,click=el=>el.dispatchEvent(new w.MouseEvent("click",{bubbles:true}));
    ok(rows().length===0,"B0 nothing open on this market at the start",rows());
    let r=await act(()=>{P.cm(500,150);click(P.row("Sell 1"))});ok(listed(r),"B1 a planned order from the menu is in the Positions tab at once",r);
    r=await act(()=>{kd(P,{key:"z",code:"KeyZ",metaKey:true})});ok(gone(r),"B2 \u2318Z: the row goes at once",r);
    await P.settle();P.ev(FAKE);P.cm(500,150);await P.pick("Add order");const f=P.$(".mddlg form");f.querySelector('[data-mdf="buy"]').click();f.querySelector('[data-mdf="sl"]').value="1.00";f.querySelector('[data-mdf="tp"]').value="1.50";
    r=await act(()=>{f.dispatchEvent(new w.Event("submit",{bubbles:true,cancelable:true}))});ok(listed(r),"B3 the Add order dialog's order too",r);
    r=await act(()=>{P.ev("drwDelete(DRW.hosts.ex)")});ok(gone(r),"B4 deleting it: the row goes at once",r);
    const pe=(type,x,y,t)=>t.dispatchEvent(new w.MouseEvent(type,{bubbles:true,clientX:x,clientY:y,button:0}));
    r=await act(()=>{P.ev("drwTool(DRW.hosts.ex,'long')");pe("pointerdown",500,250,P.ev("DRW.hosts.ex.svg"));pe("pointerup",500,250,w)});ok(listed(r),"B5 the risk reward tool's own click placement (same gap in main): listed at once",r);
    await sleep(60);ok(P.errs.length===0,"B6 0 page errors",P.errs);P.close()}
  /* ---------- Z4 final review: no raw code in the Trades, Journal and News tabs ---------- */
  {const P=await page({open:{mutFiles:f=>{for(const k of Object.keys(f))if(/calendar|news|events/i.test(k))f[k]=String(f[k]).split("\n")[0]+"\n"}}});P.ev("PV.by['HL:BTC']={id:'HL:BTC',coin:'BTC',name:'BTC',group:'Crypto'};EX.sym='HL:BTC';DK.data['HL:BTC']=Object.assign({},DK.data.EURUSD);1");
    const day=new P.w.Date(P.w.Date.now()).toLocaleDateString("en-CA",{timeZone:"America/New_York"});
    P.ev("(function(){const d="+JSON.stringify(day)+",x=new Date(d+'T00:00:00Z');x.setUTCDate(x.getUTCDate()-((x.getUTCDay()+6)%7));const wk=x.toISOString().slice(0,10);S.trades.push({id:'t1',week:wk,date:d,time:'03:00',asset:'HL:BTC',side:'long',note:'n',r:'1'});return 1})()");
    const tab=async k=>{P.$('#main .exbp [data-exbt="'+k+'"]').click();await sleep(60);return P.$("#main .exbp").textContent};
    for(const [k,label] of [["trd","Trades"],["jnl","Journal"]]){const t=await tab(k),c=P.$$("#main .exbp td.sy").map(x=>x.textContent);ok(c.includes("BTC-PERP")&&!/HL:/.test(t),"Z4 "+label+" tab: a perp trade reads BTC-PERP, no HL:",[c,t.slice(0,200)])}
    let t=await tab("nws");await sleep(200);t=P.$("#main .exbp").textContent;ok(/No medium or high releases for BTC-PERP this week/.test(t)&&!/HL:/.test(t),"Z5 News tab's empty message names the market, not the id",t.slice(0,300));
    ok(P.errs.length===0,"Z6 0 page errors",P.errs);P.close()}
  /* ---------- A18 final review: a price-scale change during a drawing drag still moves the alert lines ---------- */
  {const P=await page();P.ev("MDX.addAlert({sym:'EURUSD',price:1.105});1");const g=()=>P.$(".mdov .mdal"),y=()=>+/translate\(0 ([-\d.e]+)\)/.exec(g().getAttribute("transform"))[1],n0=g(),y0=y();
    ok(near(y0,(1.11-1.105)*20000,1e-6),"A18 before: the line at its price",y0);
    for(const what of ["drag","draft","place"]){P.ev("(function(){const H=DRW.hosts.ex;H."+what+"="+(what==="draft"?"{type:'rect',id:'tmp',t1:EX.bars[100].time,p1:1.09,t2:EX.bars[110].time,p2:1.095,color:'#2962ff',text:''}":"{id:'none',k:'m',moved:false}")+";EX.series.priceToCoordinate=p=>(1.12-p)*10000;DRW.ver++;MDX.ci2.soft();return 1})()");
      ok(g()===n0&&near(y(),(1.12-1.105)*10000,1e-6),"A19 rescale during "+what+": the line moves to the new y, the same node (no rebuild)",[y(),(1.12-1.105)*10000]);
      P.ev("(function(){const H=DRW.hosts.ex;H."+what+"=null;EX.series.priceToCoordinate=p=>(1.11-p)*20000;DRW.ver++;MDX.ci2.soft();return 1})()");ok(g()===n0&&near(y(),y0,1e-6),"A19b back after "+what,y())}
    P.ev("(function(){const H=DRW.hosts.ex;H.drag={id:'none',k:'m'};EX.series.priceToCoordinate=p=>(2-p)*20000;DRW.ver++;MDX.ci2.soft();return 1})()");ok(g().getAttribute("display")==="none","A20 rescaled off the plot during a drag: the line is hidden");
    ok(P.errs.length===0,"A21 0 page errors",P.errs);P.close()}
  end()})().catch(e=>{console.log("CRASH",e&&e.stack||e);process.exit(1)});

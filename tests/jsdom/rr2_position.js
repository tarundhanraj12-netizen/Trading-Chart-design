// rr2_position.js <candidate.html> <base.html>: RR2, the long / short position tool like TradingView's. Base = main 47d719f (78643c53...).
//  U  not selected and not hovered: the SVG is byte-identical to the base's (long, short, stopped out, locked)
//  L  labels: distance, percent, ticks, Amount; Open PnL at the chart's last price; Closed PnL; no account money = no money fields
//  H  hover shows labels and handles, leaving hides them, nothing is written
//  D  handles: entry (price and time), target / stop, width; outcome, R and lots unchanged by the width; one undo step each
//  T  the floating toolbar: fill colours, exact prices, R buttons, lock, delete
//  A  price-axis and time-axis highlights
//  P  stored fields: additive only, written only by a user action; the connector's label call still works
"use strict";
const fs=require("fs");const {open,suite}=require("./lite.js");
const [APP,BASE]=process.argv.slice(2);if(!APP||!BASE){console.error("usage: node rr2_position.js <candidate.html> <base.html>");process.exit(2)}
const HTML=fs.readFileSync(APP,"utf8"),BHTML=fs.readFileSync(BASE,"utf8");const {ok,end}=suite("rr2_position");
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
const SETUP=`(function(){const el=document.createElement("div");document.body.appendChild(el);const bars=[],t0=Date.UTC(2026,11,10,0,0)/1000;
  for(let i=0;i<200;i++){const o=+(1.08+i*0.0001).toFixed(5);bars.push({time:t0+i*900,open:o,high:+(o+0.0008).toFixed(5),low:+(o-0.0008).toFixed(5),close:+(o+0.0002).toFixed(5)})}
  const ts={coordinateToLogical:x=>x/8+100,logicalToCoordinate:l=>(l-100)*8,getVisibleLogicalRange:()=>({from:100,to:200}),coordinateToTime:x=>null};
  const se={priceToCoordinate:p=>(1.11-p)*20000,coordinateToPrice:y=>1.11-y/20000};const T={locked:false,toasts:[]};
  const a={ok:()=>true,sym:()=>"EURUSD",bars:()=>bars,fut:()=>[],step:()=>900,ts:()=>ts,series:()=>se,lock:on=>{T.locked=on},toast:m=>T.toasts.push(m)};
  const H=drwAttach("ex",a,el,0,0,null);H.w=1000;H.h=640;T.H=H;T.bars=bars;window.__T=T;
  /* candles for the result: flat after the entry, so a position stays open unless a test says otherwise */
  window.__data=function(lo,hi,c){const m=[];for(let i=148;i<153;i++)m.push([bars[i].time,c,hi,lo,c]);DK.data.EURUSD={m15:m,h1:[],h4:[],d1:[],w1:[],mo1:[],dec:5,at:Date.now()};DRW.ver++};__data(1.0945,1.0955,1.0950);return 1})()`;
const SEED=`(function(){const b=__T.bars,q=(id,o)=>{DK.pos[id]=Object.assign({id,sym:'EURUSD',week:'2026-12-07',rp:'',exitMode:'auto',exitPrice:'',setup:'',grade:'',mist:[],note:''},o)};
  q('p1',{dir:1,t:b[150].time,entry:1.0950,sl:1.0930,tp:1.0990});DRW.ver++;drwRender(__T.H,true)})()`;
async function page(html){const P=await open(html||HTML,{view:"exec",ls:{sfpExSym:"EURUSD",sfpExTf:"m15"}});const raw=c=>P.w.eval(c);
  P.sync=()=>{const m=JSON.parse(raw("JSON.stringify(DK.pos)")),st=P.claude.store;for(const k of Object.keys(st))if(k.indexOf("positions/")===0&&!(k.slice(10) in m))delete st[k];for(const id of Object.keys(m))st["positions/"+id]=m[id]};
  P.ev=c=>{const r=raw(c);if(/DK\.pos\[|__seed/.test(c))P.sync();return r};
  P.ev("(function(){const p=mdProbe();for(const k of Object.keys(p))window[k]=p[k];return 1})()");P.ev(SETUP);P.ev("EX.tf='m15';EX.sym='EURUSD'");P.ev(SEED);P.sync();P.ev("DK.hist.length=0");return P}
const O=(P,id)=>JSON.parse(P.ev("JSON.stringify(DK.pos["+JSON.stringify(id||"p1")+"]||null)"));
const sel=(P,id)=>P.ev("drwSel(__T.H,"+JSON.stringify(id===undefined?"p1":id)+")");
const svg=P=>P.ev("__T.H.svg.innerHTML"),el=(P,q)=>P.w.eval("__T.H.svg").querySelector(q),els=(P,q)=>[...P.w.eval("__T.H.svg").querySelectorAll(q)];
const texts=P=>els(P,"text").map(e=>e.textContent),has=(P,s)=>texts(P).includes(s);
const handle=(P,k)=>els(P,'circle.pt[data-k="'+k+'"]')[0];
/* a drag through the engine's own handlers: down on the element, one move, up */
const drag=(P,k,x0,y0,x1,y1)=>{P.w.__el=typeof k==="string"?handle(P,k):k;P.ev("(function(){const H=__T.H,el=__el,mk=(x,y)=>({clientX:x,clientY:y,target:el,button:0,preventDefault(){},stopPropagation(){}});drwDown(H,mk("+x0+","+y0+"));drwMove(H,mk("+x1+","+y1+"));drwUp(H,mk("+x1+","+y1+"));drwRender(H,true);return 1})()");P.sync()};
const click=async(P,e)=>{e.dispatchEvent(new P.w.MouseEvent("click",{bubbles:true,cancelable:true}));await sleep(5);P.sync()};
const bar=P=>P.w.eval("__T.H.bar");
const bt=(P,i)=>P.ev("__T.bars["+i+"].time");
const near=(a,b)=>Math.abs(a-b)<1e-9;
(async()=>{
  /* ---------- U ---------- */
  {const B=await page(BHTML),C=await page();
    const more="(function(){const b=__T.bars;const q=(id,o)=>{DK.pos[id]=Object.assign({id,sym:'EURUSD',week:'2026-12-07',rp:'',exitMode:'auto',exitPrice:'',setup:'',grade:'',mist:[],note:''},o)};q('p2',{dir:-1,t:b[120].time,entry:1.0980,sl:1.1000,tp:1.0940});q('p3',{dir:1,t:b[110].time,entry:1.0950,sl:1.0948,tp:1.0990,lock:true});q('p4',{dir:1,t:b[160].time,entry:1.0950,sl:1.0930,tp:1.0990,exitMode:'manual',exitPrice:1.0970});DRW.ver++;drwRender(__T.H,true)})()";
    B.ev(more);C.ev(more);B.sync();C.sync();B.ev("drwRender(__T.H,true)");C.ev("drwRender(__T.H,true)");const a=svg(B),b=svg(C);ok(a.length>2000&&a===b,"U1 four positions, none selected or hovered: byte-identical to the base",[a.length,b.length]);
    ok(!/rr2l/.test(b)&&!/r="12" fill="transparent"/.test(b),"U2 no labels and no handles");B.close();C.close()}
  /* ---------- L ---------- */
  {const P=await page();P.ev("__data(1.0945,1.0965,1.0960)");sel(P);
    ok(has(P,"Target: 0.00400 (0.37%) 400, Amount: $500"),"L1 target label: distance, percent, ticks, amount",texts(P));
    ok(has(P,"Stop: 0.00200 (0.18%) 200, Amount: −$250"),"L2 stop label",texts(P));
    ok(has(P,"Open PnL: $125, Qty: 1.25 lots")&&has(P,"Risk/reward ratio: 2.00"),"L3 centre box: Open PnL at the loaded candles' last close (1.0960), Qty, ratio",texts(P));
    ok(P.ev("mdState().dkR(dkOutcome(DK.pos.p1).R)")==="+0.50R"&&texts(P).includes("Open +0.50R"),"L4 the outcome tag is unchanged",texts(P));
    const bg=els(P,"rect.rr2l").map(r=>r.getAttribute("fill"));ok(bg.join()==="#089981,#f23645,#089981","L5 label colours: target, stop, centre green in profit",bg);
    const yOf=r=>+r.getAttribute("y")+ +r.getAttribute("height")/2,ys=els(P,"rect.rr2l").map(yOf);ok(ys[0]<220&&ys[1]>340&&near(ys[2],271),"L6 long: target label above the box, stop below, centre just above the entry (the taller zone), clear of the handles",ys);
    P.ev("__data(1.0925,1.0955,1.0950)");P.ev("drwRender(__T.H,true)");ok(has(P,"Closed PnL: −$250, Qty: 1.25 lots"),"L7 stopped out: Closed PnL",texts(P));
    ok(els(P,"rect.rr2l")[2].getAttribute("fill")==="#f23645","L8 centre box red on a loss");
    P.ev("__data(1.0945,1.0955,1.0950);DK.pos.p1.dir=-1;DK.pos.p1.sl=1.0970;DK.pos.p1.tp=1.0910;DRW.ver++;drwRender(__T.H,true)");
    const y2=els(P,"rect.rr2l").map(yOf);ok(y2[0]>(1.11-1.0910)*20000&&y2[1]<(1.11-1.0970)*20000,"L9 short: target label below, stop above",y2);
    P.ev("__data(1.0945,1.0965,1.0960);drwRender(__T.H,true)");ok(has(P,"Open PnL: −$125, Qty: 1.25 lots")&&has(P,"Open −0.50R"),"L10 short PnL has the right sign, as the tag",texts(P));
    P.ev("S.settings=Object.assign({},S.settings,{deskAcct:{bal:0}});DRW.ver++;drwRender(__T.H,true)");const t=texts(P);
    ok(t.includes("Target: 0.00400 (0.37%) 400")&&t.includes("Stop: 0.00200 (0.18%) 200")&&t.includes("Risk/reward ratio: 2.00")&&!t.some(x=>/PnL|Qty|Amount|\$/.test(x)),"L11 no risk in $: no Amount, Qty or PnL",t);
    ok(!t.some(x=>/NaN|undefined|null|Infinity/.test(x))&&!P.errs.length,"L12 no NaN / undefined, no errors",[t,P.errs]);P.close()}
  {const P=await page();sel(P);const bad=[];/* the chart's own last bar is 1.1001 throughout; the box must not use it */
    for(const c of [1.0935,1.0950,1.0957,1.0983]){P.ev("__data(1.0934,1.0986,"+c+");drwRender(__T.H,true)");const R=(c-1.0950)/0.002,v=Math.round(250*Math.abs(R)),want="Open PnL: "+(R<-1e-9?"−$":"$")+v+", Qty",tag=P.ev("'Open '+mdState().dkR(dkOutcome(DK.pos.p1).R)");
      if(!texts(P).some(t=>t.startsWith(want))||!has(P,tag))bad.push([c,want,tag,texts(P)])}ok(!bad.length,"L13 the centre box PnL and the outcome tag agree at every price",bad);P.close()}
  /* ---------- H ---------- */
  {const P=await page();const w0=P.claude.writes.length;const ev=(type,tgt,rel)=>tgt.dispatchEvent(new P.w.MouseEvent(type,{bubbles:true,relatedTarget:rel||null}));
    ev("pointerenter",el(P,"rect.fill"));ok(els(P,"rect.rr2l").length===3&&els(P,'circle.pt[r="12"]').length===4,"H1 hover: three labels and four handles");
    ok(P.ev("__T.H.sel")===null,"H2 hover does not select");const first=el(P,"rect.fill"),grp=el(P,"g.rr2ov");ok(!!grp&&first===el(P,"rect.fill"),"H2b hover adds one group; the drawings are not redrawn");P.ev("drwRender(__T.H,true)");ok(els(P,"rect.rr2l").length===3&&els(P,"g.rr2ov").length===1,"H2c a redraw keeps the hovered labels, once");
    ev("pointerover",el(P,"rect.fill"));ev("pointerover",el(P,"line.ns"));ev("pointerenter",el(P,"line.ns"));ok(els(P,"rect.rr2l").length===3,"H3 moving between its parts keeps them");
    ev("pointerover",P.d.body);ok(els(P,"rect.rr2l").length===0&&P.ev("__T.H.hov")===null,"H4 leaving hides them");
    ok(P.claude.writes.length===w0&&P.ev("DK.hist.length")===0,"H5 nothing written, no undo step");P.close()}
  /* H6: a drawing that is not a position binds nothing */
  {const P=await page();P.ev("DK.drw.r={id:'r',type:'rect',sym:'EURUSD',t1:__T.bars[100].time,p1:1.0990,t2:__T.bars[120].time,p2:1.0950,text:''};DRW.ver++;drwRender(__T.H,true)");ok(typeof el(P,'rect.fill[data-did="r"]').onpointerenter!=="function"&&typeof el(P,'rect.fill[data-did="p1"]').onpointerenter==="function","H6 only a position's elements listen for hover");P.close()}
  /* ---------- D ---------- */
  {const P=await page();sel(P);const o0=O(P),keys=Object.keys(o0).join();
    ok(["tp","sl","en","te"].every(k=>handle(P,k))&&+handle(P,"tp").getAttribute("cx")===400&&Math.abs(handle(P,"en").getAttribute("cy")-300)<1e-6&&+handle(P,"te").getAttribute("cx")===510,"D1 handles at target, entry, stop (left edge) and width (right edge)",["tp","sl","en","te"].map(k=>handle(P,k)&&[handle(P,k).getAttribute("cx"),handle(P,k).getAttribute("cy")]));
    drag(P,"te",510,300,512,300);ok(JSON.stringify(O(P))===JSON.stringify(o0),"D2 a 2 px wobble changes nothing");
    const kv=()=>P.ev("JSON.stringify([dkOutcome(DK.pos.p1),mdState().dkLots(DK.pos.p1)])"),k0=kv();
    drag(P,"te",510,300,600,330);let o=O(P);ok(o.te===bt(P,175)&&o.t===o0.t&&o.entry===o0.entry&&o.sl===o0.sl&&o.tp===o0.tp,"D3 width handle: only te changes",o);
    ok(kv()===k0,"D4 outcome, R and lots unchanged by the width",[k0,kv()]);ok(+el(P,"rect.fill").getAttribute("width")===200,"D5 the box is 200 px wide");
    ok(P.claude.store["positions/p1"].te===o.te,"D6 saved");ok(P.ev("DK.hist.length")===1,"D7 one undo step");
    drag(P,"te",600,300,100,300);o=O(P);ok(o.te===bt(P,151),"D8 at least one bar wide",o.te);
    P.ev("dkUndo()");P.ev("dkUndo()");P.sync();ok(!("te" in O(P)),"D9 undo removes the width: the position is as it was",O(P));
    sel(P);drag(P,"en",400,300,400,310);o=O(P);ok(near(o.entry,1.0945)&&o.sl===o0.sl&&o.tp===o0.tp&&o.t===o0.t,"D10 entry handle down: only the entry price",o);
    drag(P,"en",400,310,400,600);o=O(P);ok(near(o.entry,o.sl+0.00001),"D11 entry stops one tick short of the stop",o.entry);
    P.ev("dkUndo()");P.ev("dkUndo()");P.sync();
    sel(P);drag(P,"te",510,300,600,300);sel(P);drag(P,"en",400,300,320,300);o=O(P);ok(o.t===bt(P,140)&&o.te===bt(P,165)&&o.entry===o0.entry&&o.sl===o0.sl&&o.tp===o0.tp,"D12 entry handle sideways: the tool moves in time, keeping its width",[o.t,o.te]);
    drag(P,el(P,"rect.fill"),360,260,440,240);o=O(P);ok(o.t===bt(P,150)&&o.te===bt(P,175)&&near(o.entry,1.0960)&&near(o.sl,1.0940)&&near(o.tp,1.1000),"D13 dragging the body moves prices, time and width together",o);
    for(let i=0;i<3;i++)P.ev("dkUndo()");P.sync();sel(P);
    drag(P,"tp",400,220,400,200);o=O(P);ok(near(o.tp,1.1)&&o.entry===o0.entry&&o.t===o0.t,"D14 target handle",o.tp);
    drag(P,"sl",400,340,400,100);o=O(P);ok(near(o.sl,o.entry-0.00001),"D15 stop handle stops one tick short of the entry",o.sl);
    P.ev("dkUndo()");P.ev("dkUndo()");P.sync();ok(Object.keys(O(P)).join().replace(",res","")===keys.replace(",res",""),"D16 no new field after price drags",Object.keys(O(P)));
    ok(!P.ev("__T.locked")&&!P.errs.length,"D17 chart unlocked, no errors",P.errs);P.close()}
  /* D18-D20: the width drag leaves the stored result alone */
  for(const [name,prep] of [["no candles loaded","delete DK.data.EURUSD"],["candles that do not reach the target","__data(1.0945,1.0955,1.0950)"]]){
    const P=await page();P.ev(prep+";DK.pos.p1.res={kind:'target',R:2,t:123};DRW.ver++;drwRender(__T.H,true)");sel(P);const r0=JSON.stringify(O(P).res);
    drag(P,"te",510,300,600,300);ok(!!O(P).te&&JSON.stringify(O(P).res)===r0&&JSON.stringify(P.claude.store["positions/p1"].res)===r0,"D18 width drag with "+name+": stored result byte-unchanged",[r0,O(P).res]);P.close()}
  {const P=await page();P.ev("delete DK.data.EURUSD;delete DK.pos.p1.res;DRW.ver++;drwRender(__T.H,true)");sel(P);drag(P,"te",510,300,600,300);ok(!!O(P).te&&!("res" in O(P)),"D19 width drag adds no result field",O(P));P.close()}
  /* D20: te not after t (an older build moved t and kept te) */
  for(const d of [0,-3600]){const P=await page();P.ev("DK.pos.p1.te=DK.pos.p1.t+("+d+");DRW.ver++;drwRender(__T.H,true)");sel(P);const a=P.$$(".mdax").filter(e=>e.style.display!=="none"&&/\d\d:\d\d$/.test(e.textContent)).map(e=>e.textContent);
    ok(+el(P,"rect.fill").getAttribute("width")===110&&+handle(P,"te").getAttribute("cx")===510&&a.length===2&&a[0]!==a[1],"D20 te "+(d?"before":"equal to")+" t is ignored: default width, handle and end time",[el(P,"rect.fill").getAttribute("width"),a]);P.close()}
  /* D21-D23: the entry handle with the magnet on */
  {const P=await page();P.ev("DRW.mag=true");sel(P);const e0=O(P);
    drag(P,"en",400,300,320,300);let o=O(P);ok(o.t===bt(P,140)&&o.entry===e0.entry,"D21 magnet, sideways: moves in time, the price is untouched",[o.t,o.entry]);P.ev("dkUndo()");P.sync();sel(P);
    drag(P,"en",400,300,320,303);o=O(P);ok(o.entry===e0.entry,"D22 magnet, sideways with a 3 px wobble: price untouched",o.entry);P.ev("dkUndo()");P.sync();sel(P);
    drag(P,"en",400,300,400,310);o=O(P);ok(near(o.entry,1.0942),"D23 magnet, vertical: snaps to the candle's low",o.entry);P.ev("DRW.mag=false");P.close()}
  /* ---------- T ---------- */
  {const P=await page();P.ev("drwRender(__T.H,true)");const w0=P.claude.writes.length;sel(P);const b=()=>bar(P);
    ok(b().classList.contains("mdftb")&&b().classList.contains("rr2tb")&&b().querySelector(".mdgrip")&&/Long position/.test(b().textContent),"T1 the floating toolbar, with a grip");
    ok(["entry","sl","tp"].every(k=>b().querySelector('[data-drr="'+k+'"]'))&&b().querySelectorAll("[data-drq]").length===4&&b().querySelector("[data-dbl]")&&b().querySelector("[data-dbd]")&&b().querySelector('[data-mdt="tfill"]')&&b().querySelector('[data-mdt="sfill"]'),"T2 price boxes, 1R-3R, lock, delete, two fill colours");
    ok(P.claude.writes.length===w0,"T3 selecting writes nothing");
    await click(P,b().querySelector('[data-mdt="tfill"]'));const sw=b().querySelector('[data-rr2c="tfc:#2962ff"]');ok(!!sw&&b().querySelector(".mdpal"),"T4 the target colour swatches open");
    await click(P,sw);ok(O(P).tfc==="#2962ff"&&P.claude.store["positions/p1"].tfc==="#2962ff"&&el(P,"rect.fill").getAttribute("fill")==="#2962ff"&&!b().querySelector(".mdpal"),"T5 target fill stored and drawn, popover closed",O(P));
    await click(P,b().querySelector('[data-mdt="sfill"]'));await click(P,b().querySelector('[data-rr2c="sfc:#ff9800"]'));ok(O(P).sfc==="#ff9800"&&els(P,"rect.fill")[1].getAttribute("fill")==="#ff9800"&&els(P,"rect.rr2l")[1].getAttribute("fill")==="#ff9800","T6 stop fill and its label",O(P));
    await click(P,b().querySelector('[data-mdt="sfill"]'));await click(P,b().querySelector('[data-rr2c="sfc:"]'));ok(!("sfc" in O(P))&&els(P,"rect.fill")[1].getAttribute("fill")==="#f23645","T7 Default colour removes the field");
    P.ev("dkUndo()");P.sync();ok(O(P).sfc==="#ff9800","T8 undo");
    await click(P,b().querySelector('[data-drq="3"]'));ok(near(O(P).tp,1.101),"T9 3R");
    await click(P,b().querySelector('[data-mdt="tfill"]'));ok(b().querySelector('[data-rr2c="tfc:#131722"]').getAttribute("aria-label")==="Ink (shown light on dark charts)","T9b the dark swatch is named Ink, as in the drawing palette");await click(P,b().querySelector('[data-mdt="tfill"]'));
    await click(P,b().querySelector("[data-dbl]"));ok(O(P).lock===true&&b().querySelector('[data-drr="entry"]').disabled&&!handle(P,"tp"),"T10 lock: boxes disabled, no handles",O(P));
    await click(P,b().querySelector("[data-dbl]"));ok(!O(P).lock&&!!handle(P,"tp"),"T11 unlock");
    await click(P,b().querySelector("[data-dbd]"));ok(O(P)===null&&b().hidden,"T12 delete hides the toolbar");P.ev("dkUndo()");P.sync();ok(!!O(P),"T13 undo brings it back");
    ok(!P.errs.length,"T14 no errors",P.errs);P.close()}
  /* ---------- A ---------- */
  {const P=await page(),ax=()=>P.$$(".mdax").filter(e=>e.style.display!=="none"),q=()=>ax().filter(e=>e.classList.contains("rr2ax"));
    ok(P.$$(".mdax").length===0,"A1 nothing before the first selection");sel(P);
    ok(q().map(e=>e.textContent).join()===P.ev("[1.0990,1.0950,1.0930].map(exPxFmt).join()"),"A2 price-axis labels for target, entry, stop",q().map(e=>e.textContent));
    ok(q().map(e=>e.style.background).join("|").replace(/\s/g,"")==="rgb(8,153,129)|rgb(120,123,134)|rgb(242,54,69)","A3 in their colours",q().map(e=>e.style.background));
    ok(ax().some(e=>e.classList.contains("mdaxp"))&&ax().some(e=>e.classList.contains("mdaxt"))&&ax().filter(e=>/\d\d:\d\d$/.test(e.textContent)).length===2,"A4 price band, time band, start and end times",ax().map(e=>e.className+" "+e.textContent));
    P.ev("DK.pos.p1.tp=1.1001;DRW.ver++;drwRender(__T.H,true)");{const top=+/,\s*([\d.]+)px/.exec(q()[0].style.transform)[1],yl=(1.11-P.ev("__T.bars[199].close"))*20000;ok(Math.abs(top-(yl-9))>=18-1e-6,"A2b a label at the last price is set beside the last-price label",[top,yl])}P.ev("DK.pos.p1.tp=1.0990;DRW.ver++;drwRender(__T.H,true)");
    sel(P,null);ok(ax().length===0,"A5 deselect hides all");
    sel(P);P.ev("DK.drw.r={id:'r',type:'rect',sym:'EURUSD',t1:__T.bars[100].time,p1:1.0990,t2:__T.bars[120].time,p2:1.0950,text:''};DRW.ver++");P.ev("drwSel(__T.H,'r')");
    ok(q().length===0&&ax().length===6,"A6 a rectangle selected next: its own two price labels, none of the position's",ax().map(e=>e.textContent));
    sel(P);P.ev("mdState().EXLAY.pos=false;DRW.ver++;drwRender(__T.H,true)");ok(ax().length===0&&bar(P).hidden,"A7 Positions layer off: highlights and toolbar hidden");P.close()}
  /* ---------- P ---------- */
  {const P=await page();sel(P);drag(P,"te",510,300,600,300);const saved=JSON.parse(JSON.stringify(P.claude.store["positions/p1"]));P.close();
    const Q=await page();Q.ev("Object.assign(DK.pos.p1,"+JSON.stringify(saved)+",{tfc:'#2962ff'});DRW.ver++;drwRender(__T.H,true)");ok(+el(Q,"rect.fill").getAttribute("width")===200&&el(Q,"rect.fill").getAttribute("fill")==="#2962ff","P1 a saved width and colour draw again");
    const L=Q.ev("(function(){const d=document.createElement('div');d.innerHTML='<svg>'+drwPosSvg({sel:'p1',ink:'#fff',bg:'#000'},{s:60,sym:'EURUSD',X:t=>t/900,Y:p=>(1.11-p)*20000},DK.pos.p1)+'</svg>';return JSON.stringify([...d.querySelectorAll('text')].map(e=>e.textContent))})()");
    ok(/Target: 0.00400/.test(L)&&/Risk\/reward ratio: 2.00/.test(L)&&!/NaN|undefined/.test(L),"P2 the connector's label call (no chart candles) works",L);
    ok(Q.ev("drwPosSvg({},{s:604800,sym:'EURUSD',X:t=>1,Y:p=>1},DK.pos.p1)")==="","P3 still hidden above the daily chart");
    ok((HTML.match(/MARKET DESK RR2 \(TradingView/g)||[]).length===1&&!/drwPosSvg[^\n]*pointermove/.test(HTML),"P4 one RR2 block, no pointermove work");Q.close()}
  end()})().catch(e=>{console.log("CRASH "+e.stack);process.exit(1)});

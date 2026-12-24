// m10d_tabs.js <candidate.html> <base.html>: M10d checks (T-23). Base = the M10c build (c6686b38...), the last one with the Chart desk and Charts tabs.
// Same fake world as m10_workflow.js (fixed clock 2026-12-15 08:10 New York, synthetic prices, fixture db), plus closed Chart-desk positions:
// EURUSD this week (desk only, graded), XAUUSD this week (next to its Journal trade), US500 last week (stop). Nothing real is read or written.
//  T  the top bar has exactly the 7 remaining tabs, in order, on every view
//  N  nothing on any tab opens the Chart desk or the Charts tab (rendered hooks on every view and the states that add buttons; every
//     navigation button clicked lands on one of the 7 tabs; the source has no assignment to either view)
//  V  a saved sfpView of "desk" or "charts" opens the Chart tab with 0 errors; their own storage keys are left as they were
//  D  Week, Journal, Review and Insights totals (and deskTrades()) with closed desk trades are identical to the base app's
//  A  the Chart tab's chart is created with layout.textColor = MC("--ink2"); every other option as in the base
//  W  workflow: Execution / Review open Review (this week) for a desk-only week, the Journal otherwise; every other row unchanged
//  K  (review fix) a position saved without res: after the Chart tab loads its candles, its res is stored exactly as the base stored it after
//     opening the Chart desk, and deskTrades(), Week, Journal, Review, Insights and the workflow equal the base's (and, before, it is not counted)
//  G  (review fix) the Week / Journal 4H / 1H / 15m buttons switch the Chart tab as its own asset and timeframe buttons do: replay running on
//     US100, a 1H button for EURUSD -> no replay, same page and saved keys as switching on the Chart tab
//  C  (M10c follow-ups) Calendar: the sync note in 24-hour time; elBadge's fallback text has no font-size="8"; an earnings row with no company
//     name has the title "TICKER earnings"
"use strict";
/* M42 (T-56) puts the Journal's tiles and the Insights filter in type groups, adds Add markets buttons and splits the Journal's add tile:
   those are taken out, and the tiles and options put in one order, before the main areas are compared */
function m42n(e){const c=e.cloneNode(true);c.querySelectorAll(".mpopen,.mpgh,.addtile[data-mpopen]").forEach(x=>x.remove());
  c.querySelectorAll(".addtile[data-act=newasset]").forEach(x=>{if(x.textContent==="+ Your own symbol")x.textContent="+ Add asset"});
  c.querySelectorAll("optgroup").forEach(g=>{while(g.firstChild)g.parentNode.insertBefore(g.firstChild,g);g.remove()});
  const srt=(box,sel,key)=>{const L=[...box.querySelectorAll(":scope > "+sel)];if(!L.length)return;const at=L[L.length-1].nextSibling;L.sort((a,b)=>key(a)<key(b)?-1:key(a)>key(b)?1:0).forEach(x=>box.insertBefore(x,at))};
  c.querySelectorAll(".grid").forEach(g=>srt(g,".tile[data-asset]",x=>x.getAttribute("data-asset")));
  c.querySelectorAll("select[data-fasset]").forEach(s=>srt(s,"option",x=>x.value?"1"+x.value:"0"));return c.innerHTML}
const fs=require("fs"),path=require("path");
const {JSDOM,VirtualConsole}=require("jsdom");
const prices=require("./prices.js");
const [APP,BASE]=process.argv.slice(2);
if(!APP||!BASE){console.error("usage: node m10d_tabs.js <candidate.html> <base.html>");process.exit(2)}
const HTML=fs.readFileSync(APP,"utf8"),BHTML=fs.readFileSync(BASE,"utf8");
const FIX=JSON.parse(fs.readFileSync(path.join(__dirname,"fixture.json"),"utf8"));
const NOW=Date.parse(FIX.now),WS="2026-12-14",LWS="2026-12-07";
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
let CUR=null;process.on("unhandledRejection",e=>{if(CUR)CUR("unhandledrejection",e)});process.on("uncaughtException",e=>{if(CUR)CUR("uncaught",e)});
const TABS=[["plan","Week"],["cal","Calendar"],["study","Studies"],["exec","Chart"],["week","Journal"],["review","Review"],["insights","Insights"]];
const TV=TABS.map(t=>t[0]);
// the app's S / EX / DK / DRW are block-scoped consts (not reachable from a test script); its function declarations are. The current view is the
// top bar's aria-current tab; a CSS token's colour is read exactly as the app's MC() reads it (the source of MC is checked to be that code)
const MCX=n=>'(function(n){const e=document.createElement("i");e.style.color="var("+n+")";document.body.appendChild(e);const c=getComputedStyle(e).color;e.remove();return c})("'+n+'")';

function seed(store){
  store["positions/p2"]={sym:"XAUUSD",dir:-1,t:Date.parse("2026-12-14T14:00:00Z")/1000,entry:2660,sl:2668,tp:2644,res:{kind:"target",R:2},grade:"B",week:WS,note:"Fixture closed position"};
  store["positions/p5"]={sym:"EURUSD",dir:1,t:Date.parse("2026-12-14T08:00:00Z")/1000,entry:1.05,sl:1.048,tp:1.054,res:{kind:"target",R:2},grade:"A",setup:"Sweep after release",week:WS,note:"Fixture desk-only week"};
  store["positions/p6"]={sym:"US500",dir:-1,t:Date.parse("2026-12-09T15:00:00Z")/1000,entry:6050,sl:6060,tp:6030,res:{kind:"stop",R:-1},mist:["Chased"],week:LWS,note:"Fixture last week"}}

function makeClaude(win,o){
  const clone=v=>v===undefined?undefined:JSON.parse(JSON.stringify(v));
  const store=clone(FIX.db),subs=[],files=Object.assign({},prices.files("~/TradingCharts/data_live")),writes=[];
  files["~/TradingCharts/forexfactory_calendar_ET.csv"]=FIX.calendarHeader+"\n"+FIX.calendar.join("\n")+"\n";
  files["~/TradingCharts/earnings_calendar_ET.csv"]=FIX.earningsHeader+"\n"+FIX.earnings.join("\n")+"\n";
  if(o.seed!==false)seed(store);if(o.db)o.db(store);if(o.files)o.files(files);
  const later=f=>Promise.resolve().then(f),fire=k=>subs.slice().forEach(([sk,f])=>{if(k&&sk!==k)return;try{f()}catch(e){}});
  const colDocs=c=>Object.keys(store).filter(k=>k.slice(0,k.indexOf("/"))===c).sort().map(k=>({id:k.slice(k.indexOf("/")+1),exists:true,data:()=>clone(store[k])}));
  const sub=(k,f)=>{later(()=>{subs.push([k,f]);f()});return()=>{}};
  const db={doc:p=>({onSnapshot:cb=>sub(p,()=>cb({id:p.split("/")[1],exists:p in store,data:()=>clone(store[p])})),
      get:()=>later(()=>({id:p.split("/")[1],exists:p in store,data:()=>clone(store[p])})),
      set:v=>later(()=>{writes.push(p);store[p]=clone(v);fire()}),update:v=>later(()=>{writes.push(p);store[p]=Object.assign(store[p]||{},clone(v));fire()}),
      delete:()=>later(()=>{writes.push(p);delete store[p];fire()})}),
    collection:c=>({onSnapshot:cb=>sub(c,()=>cb({docs:colDocs(c),size:colDocs(c).length}))})};
  const nf=p=>{const e=new win.Error("not_found: "+p);e.code="not_found";return e};
  const desktop={fs:{readFile:(p,enc)=>later(()=>{const v=files[p];if(v===undefined)throw nf(p);if(enc==="base64")return typeof v==="string"?Buffer.from(v).toString("base64"):v.b64;return typeof v==="string"?v:Buffer.from(v.b64,"base64").toString("latin1")}),
      writeFile:(p,d)=>later(()=>{files[p]=typeof d==="string"?d:{b64:Buffer.from(d).toString("base64")}}),
      exists:p=>later(()=>p in files),mkdir:()=>later(()=>{})},
    permissions:{state:async()=>"granted",request:async()=>({"full-access":"granted"})},app:{dock:{setIcon:async()=>{}}},window:{setOptions:async()=>{}}};
  return {use:n=>Promise.resolve(n==="db"?db:n==="desktop"?(o.noDesk?null:desktop):null),store,writes,files,fire};
}

async function open(o){o=o||{};const errs=[];const log=(k,e)=>errs.push(k+": "+(e&&e.message?e.message:String(e)).slice(0,200));CUR=log;
  const vc=new VirtualConsole();vc.on("jsdomError",e=>log("jsdomError",e&&e.detail&&e.detail.message?e.detail:e));vc.on("error",(...a)=>log("console.error",a.map(String).join(" ")));
  let claude=null;
  const dom=new JSDOM(o.html||HTML,{url:"https://app.local/market-desk.html",runScripts:"dangerously",pretendToBeVisual:true,virtualConsole:vc,beforeParse(w){
    const RD=w.Date;function FD(...a){if(!new.target)return new RD(NOW).toString();return a.length?new RD(...a):new RD(NOW)}FD.prototype=RD.prototype;FD.now=()=>NOW;FD.UTC=RD.UTC;FD.parse=RD.parse;w.Date=FD;
    w.localStorage.clear();w.localStorage.setItem("sfpView",o.view||"exec");for(const k in (o.ls||{}))w.localStorage.setItem(k,o.ls[k]);
    const noop=()=>{},px=b=>new Proxy(b,{get(t,k){if(k in t)return t[k];if(typeof k==="symbol")return undefined;return noop}});
    const ser=()=>{let d=[];return px({setData:x=>{d=x||[]},update:b=>{d.push(b)},data:()=>d,createPriceLine:()=>px({}),coordinateToPrice:()=>null,priceToCoordinate:()=>null,priceScale:()=>px({options:()=>({autoScale:true}),width:()=>60}),options:()=>({})})};
    const ts=()=>px({getVisibleLogicalRange:()=>null,getVisibleRange:()=>null,coordinateToLogical:()=>null,logicalToCoordinate:()=>null,timeToCoordinate:()=>null,coordinateToTime:()=>null,scrollPosition:()=>0,options:()=>({barSpacing:6,rightOffset:4}),width:()=>800,height:()=>28});
    w.__charts=[];
    w.LightweightCharts={createChart:(el,op)=>{const rec={cls:el&&el.className||"",op:JSON.parse(JSON.stringify(op||{})),clk:[]};w.__charts.push(rec);const T=ts(),PS=px({options:()=>({autoScale:true}),width:()=>60});return px({subscribeClick:f=>{rec.clk.push(f)},addCandlestickSeries:ser,addLineSeries:ser,addHistogramSeries:ser,addAreaSeries:ser,addBarSeries:ser,addBaselineSeries:ser,timeScale:()=>T,priceScale:()=>PS,options:()=>Object.assign({layout:{textColor:"#ccc"}},op||{}),paneSize:()=>({width:800,height:400}),chartElement:()=>el,autoSizeActive:()=>true})},
      CrosshairMode:{Normal:0,Magnet:1},LineStyle:{Solid:0,Dotted:1,Dashed:2},PriceScaleMode:{Normal:0},ColorType:{Solid:"solid"},version:()=>"stub"};
    w.fetch=()=>Promise.resolve({ok:false,status:404,json:async()=>({}),text:async()=>""});
    w.ResizeObserver=class{observe(){}unobserve(){}disconnect(){}};w.IntersectionObserver=class{observe(){}unobserve(){}disconnect(){}takeRecords(){return[]}};
    w.matchMedia=q=>({matches:false,media:q,addEventListener(){},removeEventListener(){},addListener(){},removeListener(){}});
    w.Element.prototype.scrollIntoView=function(){};w.scrollTo=()=>{};w.HTMLElement.prototype.scrollTo=function(){};
    let rafN=0;const rafCap=o.raf||200;w.requestAnimationFrame=cb=>++rafN>rafCap?rafN:w.setTimeout(()=>cb(NOW),16);w.cancelAnimationFrame=()=>{};
    const ctx=new Proxy({measureText:t=>({width:String(t).length*6}),createLinearGradient:()=>({addColorStop(){}}),getImageData:()=>({data:new Uint8ClampedArray(4)}),getLineDash:()=>[]},{get(t,k){return k in t?t[k]:()=>{}},set(){return true}});
    w.HTMLCanvasElement.prototype.getContext=function(){return ctx};w.HTMLCanvasElement.prototype.toDataURL=function(){return"data:image/png;base64,"};w.URL.createObjectURL=()=>"blob:t/1";w.URL.revokeObjectURL=()=>{};
    w.claude=claude=makeClaude(w,o)}});
  const w=dom.window,d=w.document,snap=()=>(d.getElementById("main")||{}).innerHTML+"\u0001"+(d.getElementById("side")||{}).innerHTML;
  const settle=async()=>{const t0=Date.now();let last=snap(),st=Date.now();while(Date.now()-t0<15000){await sleep(100);const c=snap();if(c!==last){last=c;st=Date.now()}else if(Date.now()-st>=900)return}};
  await settle();
  const ev=x=>{const sc=d.createElement("script");sc.textContent="window.__ev=(function(){return ("+x+")})()";d.head.appendChild(sc);sc.remove();const v=w.__ev;w.__ev=undefined;return v};
  return {w,d,errs,claude,settle,ev,$:s=>d.querySelector(s),$$:s=>[...d.querySelectorAll(s)],
    click:async s=>{const el=typeof s==="string"?d.querySelector(s):s;if(!el)throw new Error("not found: "+s);el.click();await settle()},
    view:()=>(d.querySelector('.mdnav [aria-current="page"]')||{dataset:{}}).dataset.viewGo,tabs:()=>[...d.querySelectorAll(".mdnav button")].map(b=>[b.dataset.viewGo,b.textContent.trim()]),
    cur:()=>(d.querySelector('.mdnav [aria-current="page"]')||{dataset:{}}).dataset.viewGo,
    main:()=>m42n(d.getElementById("main")),side:()=>d.getElementById("side").innerHTML,close:()=>{CUR=null;w.close()}};
}

const firstDiff=(a,b)=>{let i=0;while(i<a.length&&i<b.length&&a[i]===b[i])i++;return "at "+i+": "+JSON.stringify(a.slice(Math.max(0,i-60),i+80))+" vs "+JSON.stringify(b.slice(Math.max(0,i-60),i+80))};
let fails=0,n=0;const ok=(c,m)=>{n++;if(c)console.log("  ok  ",m);else{fails++;console.log("  FAIL",m)}};
// every hook that could open a view: what it targets, read from the rendered page
const BAD_ATTR=["data-godesk","data-chsym","data-dk-go","data-chbig"];
function badHooks(P){const out=[];for(const el of P.$$("*")){const D=el.dataset;
    if(D.viewGo!=null&&!TV.includes(D.viewGo))out.push("data-view-go="+D.viewGo);
    if(D.wgo!=null&&!["exec","journal"].includes(D.wgo))out.push("data-wgo="+D.wgo);
    if(D.mdgo!=null&&!["week","review"].includes(D.mdgo))out.push("data-mdgo="+D.mdgo);
    if(D.rv==="desk")out.push("data-rv=desk");
    for(const a of BAD_ATTR)if(el.hasAttribute(a))out.push(a);}
  return out}

(async()=>{
  console.log("== T: the top bar has the 7 remaining tabs, in order, on every view");
  let P;
  for(const v of TV){P=await open({view:v});const t=P.tabs();
    ok(JSON.stringify(t)===JSON.stringify(TABS)&&P.cur()===v,v+": top bar "+t.map(x=>x[1]).join(" | ")+" (current "+P.cur()+")");
    ok(P.errs.length===0,v+": no page errors"+(P.errs.length?" "+P.errs.join(" | "):""));P.close()}
  P=await open({html:BHTML});ok(P.tabs().length===9&&P.tabs().some(t=>t[0]==="desk")&&P.tabs().some(t=>t[0]==="charts"),"base: 9 tabs, with Chart desk and Charts (the test reads the right thing)");P.close();

  console.log("== N: nothing opens the Chart desk or the Charts tab");
  const states=[["plan",[]],["plan · 2nd asset",["__nth:1:[data-wsel]"]],["cal",[]],["study",[]],["exec",[]],["exec · strip",['[data-act="exl"]']],
    ["week",[]],["week · EURUSD",['.tile[data-asset="EURUSD"]']],["week · US100",['.tile[data-asset="US100"]']],["review",[]],["insights",[]]];
  let goexSeen=0;
  for(const [lab,acts] of states){P=await open({view:lab.split(" ")[0],ls:{sfpExSym:"EURUSD"}});
    for(const a of acts){const m=/^__nth:(\d+):(.*)$/.exec(a);await P.click(m?P.$$(m[2])[+m[1]]:a)}
    const b=badHooks(P);goexSeen+=P.$$("[data-goex]").length;
    ok(b.length===0,lab+": no hook targets the Chart desk or the Charts tab ("+P.$$("[data-view-go],[data-wgo],[data-mdgo],[data-goex],[data-rv]").length+" navigation hooks"+(b.length?"; bad: "+[...new Set(b)].join(" "):"")+")");
    ok(P.errs.length===0,lab+": no page errors");P.close()}
  ok(goexSeen>0,"the Week / Journal 4H · 1H · 15m buttons were rendered and checked ("+goexSeen+")");
  // click every navigation hook of a page, each on a fresh page, and see where it lands
  const landings=[];
  for(const [v,sel] of [["exec",".mdnav [data-view-go]"],["exec","#side [data-view-go],#side [data-mdgo]"],["plan","#main [data-wgo],#main [data-goex]"],["review","#main [data-rv=\"exec\"]"]]){
    P=await open({view:v,ls:{sfpExSym:"EURUSD"}});const k=P.$$(sel).length;P.close();
    for(let i=0;i<k;i++){P=await open({view:v,ls:{sfpExSym:"EURUSD"}});const el=P.$$(sel)[i];const tag=Object.keys(el.dataset).map(x=>x+"="+el.dataset[x]).join(",");
      await P.click(el);landings.push([v+" "+tag,P.view(),P.errs.length]);P.close()}}
  const off=landings.filter(x=>!TV.includes(x[1])||x[2]);
  ok(landings.length>=20&&off.length===0,landings.length+" navigation clicks, every one lands on one of the 7 tabs with no page error"+(off.length?"; off: "+off.map(x=>x.join(" ")).join(" | "):" ("+[...new Set(landings.map(x=>x[1]))].join(", ")+")"));
  const SRC=[/S\.view\s*=\s*"(desk|charts)"/g,/setItem\("sfpView",\s*"(desk|charts)"\)/g,/if\(dkOn\)dkShow\(\)/g,/\bch(Html|Mount)\(/g,/data-godesk|data-chsym|data-rv="desk"/g,/exPDbl/g];
  const cnt=(h,re)=>(h.match(re)||[]).length;
  ok(SRC.every(re=>cnt(HTML,re)===0)&&SRC.every(re=>cnt(BHTML,re)>0),"source: no assignment of either view, no render path to dkShow() / chHtml / chMount, no desk / Charts hooks, no double-click jump (exPDbl) (base: "+SRC.map(re=>cnt(BHTML,re)).join(", ")+"; candidate: "+SRC.map(re=>cnt(HTML,re)).join(", ")+")");
  P=await open({view:"exec"});
  ok(!/,dbl:id=>/.test(HTML)&&/,dbl:id=>\{if\(DK\.pos\[id\]\)exPDbl/.test(BHTML)&&P.ev("typeof exPDbl")==="undefined"&&P.ev("typeof exAttachDrw")==="function","the Chart tab's drawing layer has no double-click jump to the desk (adapter has no dbl; exPDbl gone)");
  // a Week-tab 4H button: the Chart tab, that asset, 4H
  await P.click('.mdnav [data-view-go="plan"]');const gx=P.$('[data-goex][data-tf="h4"]'),ga=gx&&gx.dataset.goex;
  if(gx)await P.click(gx);
  ok(gx&&P.view()==="exec"&&(P.$("#side .mkr.on")||{dataset:{}}).dataset.exsym===ga&&(P.$('#main .tbtf [aria-pressed="true"]')||{dataset:{}}).dataset.extf==="h4"&&P.w.localStorage.getItem("sfpExTf")==="h4"&&P.w.localStorage.getItem("sfpExSym")===ga&&P.w.localStorage.getItem("sfpView")==="exec"&&P.cur()==="exec",
    "the Week tab's 4H button opens the Chart tab on "+ga+" at 4H (sfpExSym / sfpExTf / sfpView saved) ["+[P.view(),(P.$("#side .mkr.on")||{dataset:{}}).dataset.exsym,(P.$('#main .tbtf [aria-pressed="true"]')||{dataset:{}}).dataset.extf,P.w.localStorage.getItem("sfpExTf"),P.w.localStorage.getItem("sfpExSym"),P.w.localStorage.getItem("sfpView")].join(",")+"]");
  ok(P.errs.length===0,"no page errors");P.close();

  console.log("== V: a saved sfpView of a removed tab");
  const KEEP={sfpChSym:"US500",sfpDeskSym:"GBPUSD",sfpDeskTf:"h1",sfpDeskAi:"1"};
  for(const v of ["desk","charts"]){P=await open({view:v,ls:KEEP});
    ok(P.view()==="exec"&&P.$("#main #exSlot .exbox")&&P.$("#side .mdwf")&&P.w.__charts.some(x=>/\bexch\b/.test(x.cls)),v+": opens the Chart tab and builds its chart (top bar "+P.view()+")");
    ok(P.$("#dk").hidden&&!P.$("#main").hidden,v+": the Chart desk section stays hidden, the main area shows");
    ok(P.errs.length===0,v+": 0 page errors"+(P.errs.length?" "+P.errs.join(" | "):""));
    ok(Object.keys(KEEP).every(k=>P.w.localStorage.getItem(k)===KEEP[k])&&P.w.localStorage.getItem("sfpView")===v,v+": sfpChSym / sfpDeskSym / sfpDeskTf / sfpDeskAi and sfpView left as stored");
    P.close()}
  P=await open({view:"desk",html:BHTML});ok(P.view()==="desk"&&!P.$("#dk").hidden,"base: the same saved view opened the Chart desk (the test reaches the old path)");P.close();

  console.log("== D: totals with closed desk trades, candidate vs base");
  const txt=(P,s)=>P.$$(s).map(e=>e.textContent.replace(/\s+/g," ").trim()).join(" | ");
  const grab=async(html)=>{const r={};let e=0;
    let Q=await open({html,view:"week"});r.journal=txt(Q,"#main section.stats");
    await Q.click('.tile[data-asset="EURUSD"]');r.journalE=txt(Q,"#main section.stats");e+=Q.errs.length;Q.close();
    Q=await open({html,view:"week",ls:{}});await Q.click('[data-act="prev"]');r.journalL=txt(Q,"#main section.stats")+" "+txt(Q,"#main h1");e+=Q.errs.length;Q.close();
    Q=await open({html,view:"review"});r.review=txt(Q,"#main section.stats")+" || "+txt(Q,"#main .rvwk")+" || "+txt(Q,"#main .rvday h3");
    r.rvExec=Q.$$('#main [data-rv="exec"]').length;r.rvDesk=Q.$$('#main [data-rv="desk"]').length;e+=Q.errs.length;Q.close();
    Q=await open({html,view:"insights"});r.ins=txt(Q,"#main .stat, #main .card.stat")+" || "+txt(Q,"#main table");r.insMain=Q.main();e+=Q.errs.length;Q.close();
    Q=await open({html,view:"plan"});r.dt=Q.ev("JSON.stringify(deskTrades())");r.wt=Q.ev('JSON.stringify(wtCtx("'+WS+'","2026-12-15",wkGrade("'+WS+'"),"").tw)');r.wtL=Q.ev('JSON.stringify(wtCtx("'+LWS+'","2026-12-15",wkGrade("'+LWS+'"),"").tw)');
    r.grade=Q.ev('JSON.stringify(wkGrade("'+WS+'"))');r.flow=JSON.stringify(["EURUSD","XAUUSD","US100","US500","GBPUSD"].map(a=>Q.ev('JSON.stringify(mdFlow("'+a+'").map(x=>[x.st,x.sub]))')));e+=Q.errs.length;Q.close();
    r.e=e;return r};
  const A=await grab(BHTML),B=await grab(HTML);
  const dt=JSON.parse(B.dt);
  ok(dt.length===3&&dt.some(t=>t.asset==="EURUSD"&&t.week===WS)&&dt.some(t=>t.asset==="US500"&&t.week===LWS),"deskTrades() has the 3 closed positions ("+dt.map(t=>t.asset+" "+t.r+"R").join(", ")+")");
  ok(A.dt===B.dt,"deskTrades() identical to base");
  ok(A.journal===B.journal&&A.journalE===B.journalE&&A.journalL===B.journalL,"Journal stats identical (this week: "+B.journal.slice(0,90)+")");
  ok(A.review===B.review&&/Trades\s*2/.test(B.review),"Review stats, week bar and days identical ("+B.review.slice(0,110)+")");
  ok(B.rvExec===2&&B.rvDesk===0&&A.rvDesk===2,"Review: each position keeps its Execution button; the Chart desk button is gone (base had "+A.rvDesk+")");
  ok(A.ins===B.ins&&A.insMain===B.insMain,"Insights stats and table identical; the whole Insights page byte-identical ("+B.insMain.length+" b)");
  ok(A.wt===B.wt&&A.wtL===B.wtL&&JSON.parse(B.wt).length===4,"Week tab trade list this week and last week identical ("+JSON.parse(B.wt).length+" this week, "+JSON.parse(B.wtL).length+" last week)");
  ok(A.grade===B.grade,"Week tab grading (wkGrade) identical");
  ok(A.flow===B.flow,"workflow states and sub-lines identical for EURUSD, XAUUSD, US100, US500, GBPUSD");
  ok(A.e===0&&B.e===0,"no page errors (base "+A.e+", candidate "+B.e+")");

  console.log("== A: the Chart tab's axis text");
  const axis=async html=>{const Q=await open({html,view:"exec"});const c=Q.w.__charts.filter(x=>/\bexch\b/.test(x.cls));
    const r={n:c.length,op:c[0]&&c[0].op,ink2:Q.ev(MCX("--ink2")),inkc:Q.ev(MCX("--ink-chart")),all:Q.w.__charts.map(x=>x.cls),e:Q.errs.length};Q.close();return r};
  const xa=await axis(BHTML),xb=await axis(HTML);
  ok(xb.n===1&&xb.op.layout.textColor===xb.ink2&&xb.ink2!==xb.inkc,"Chart tab: layout.textColor = MC(\"--ink2\") ("+xb.op.layout.textColor+"; --ink-chart is "+xb.inkc+")");
  ok(xa.n===1&&xa.op.layout.textColor===xa.inkc,"base: it was MC(\"--ink-chart\") ("+xa.op.layout.textColor+")");
  const strip=o=>{const c=JSON.parse(JSON.stringify(o));delete c.layout.textColor;return JSON.stringify(c)};
  ok(strip(xa.op)===strip(xb.op),"every other chart option identical to base (background, font, grid, scales, crosshair)");
  ok(HTML.includes('const MC=n=>{const e=document.createElement("i");e.style.color="var("+n+")";document.body.appendChild(e);const c=getComputedStyle(e).color;e.remove();return c};'),"the app's MC() is the reading used here");
  ok(/--ink2:light-dark\([^,]+,#BBC4CE\)/.test(HTML)&&/--ink-chart:#D1D4DC/.test(HTML),"tokens unchanged: --ink2 dark value #BBC4CE, --ink-chart #D1D4DC");
  ok((HTML.match(/MC\("--ink-chart"\)/g)||[]).length===(BHTML.match(/MC\("--ink-chart"\)/g)||[]).length-1&&/H\.colors=\(\)=>\{H\.ink=MC\("--ink-chart"\)/.test(HTML)&&/U4\.ink=MC\("--ink-chart"\)/.test(HTML),
    "only the axis option moved: drawings (H.ink), the u4() ink and the kept desk chart still read --ink-chart");
  ok(xb.e===0,"no page errors");

  console.log("== W: workflow rows for a desk-only week");
  const rows=P=>P.$$("#side .mdwr").map(b=>[b.dataset.mdstep,b.dataset.mdgo,b.title]);
  // EURUSD: this week only the closed desk position p5
  P=await open({ls:{sfpExSym:"EURUSD"}});const R=rows(P);
  ok(R.length===5&&R.slice(3).every(r=>r[1]==="review"&&/opens the Review tab \(this week\)$/.test(r[2]))&&R.slice(0,3).every(r=>r[1]==="week"&&/opens EURUSD in the Journal \(this week\)$/.test(r[2])),
    "EURUSD (desk only): Execution and Review go to Review, the first three to the Journal ("+R.map(r=>r[1]).join(",")+")");
  const Bs=await open({html:BHTML,ls:{sfpExSym:"EURUSD"}});
  const norm=h=>h.replace(/data-mdgo="review"/g,'data-mdgo="week"').replace(/opens the Review tab \(this week\)/g,"opens EURUSD in the Journal (this week)");
  const wf=Q=>Q.$("#side .mdwf").outerHTML+Q.$("#side .mdql").outerHTML;
  ok(norm(wf(P))===wf(Bs)&&wf(P)!==wf(Bs),"EURUSD: WORKFLOW and QUICK LINKS equal the base's except those two rows' target and tooltip"+(norm(wf(P))===wf(Bs)?"":" "+firstDiff(norm(wf(P)),wf(Bs))));Bs.close();
  await P.click('#side .mdwr[data-mdstep="4"]');
  const RH1="Review · week of 14\u201318 Dec 2026",h1=()=>(P.$("#main h1")||{}).textContent;
  const s4={view:P.view(),ls:P.w.localStorage.getItem("sfpView"),h1:h1(),on:(P.$('#main .rvwk [aria-selected="true"]')||{dataset:{}}).dataset.w};
  ok(s4.view==="review"&&s4.ls==="review"&&s4.h1===RH1&&s4.on===WS&&P.$$('#main [data-rv="exec"]').length===2,"row 4 opens Review on this week ("+s4.h1+")");
  const viaTop=await open({ls:{sfpExSym:"EURUSD"}});await viaTop.click('.mdnav [data-view-go="review"]');
  ok(P.main()===viaTop.main(),"same rendered page as the top bar's Review on this week");viaTop.close();
  ok(P.errs.length===0,"no page errors");P.close();
  P=await open({view:"review",ls:{sfpExSym:"EURUSD"}});await P.click('#main [data-rv="wk"][data-w="'+LWS+'"]');await P.click('#main [data-rv="filter"][data-m="FOMO / chased"]');
  const pre=[h1(),!!P.$("#main .rvchip.on")];await P.click('.mdnav [data-view-go="exec"]');await P.click('#side .mdwr[data-mdstep="5"]');
  ok(pre[0]==="Review · week of 7\u201311 Dec 2026"&&pre[1]&&P.view()==="review"&&h1()===RH1&&!P.$("#main .rvchip.on")&&!/Showing trades tagged/.test(P.main()),"row 5 opens Review on this week (from last week, filtered), with Review's mistake filter cleared");
  ok(P.errs.length===0,"no page errors");P.close();
  P=await open({ls:{sfpExSym:"EURUSD"}});await P.click('[data-act="exl"]');
  const L=P.$$(".lsf").map(b=>b.dataset.mdgo);
  ok(L.join(",")==="week,week,week,review,review","the strip's FLOW circles have the same targets ("+L.join(",")+")");
  await P.click('.lsf[data-mdstep="4"]');ok(P.view()==="review"&&h1()===RH1,"strip circle 4 opens Review on this week");
  await P.click('.mdnav [data-view-go="exec"]');await P.click('.lsf[data-mdstep="2"]');ok(P.view()==="week"&&(P.$("#main .card.detail")||{getAttribute:()=>""}).getAttribute("aria-label")==="EURUSD","strip circle 2 still opens the Journal on EURUSD");
  ok(P.errs.length===0,"no page errors");P.close();
  // the other assets: Journal everywhere, left column byte-identical to the base's
  for(const [a,why] of [["XAUUSD","a Journal trade and a desk position"],["US100","Journal trades only"],["GBPUSD","no trade this week"],["US500","a desk trade last week only"]]){
    P=await open({ls:{sfpExSym:a}});const Q=await open({html:BHTML,ls:{sfpExSym:a}});
    const wf=X=>X.$("#side .mdwf").outerHTML+X.$("#side .mdql").outerHTML;
    ok(rows(P).every(r=>r[1]==="week")&&wf(P)===wf(Q),a+" ("+why+"): every row opens the Journal; WORKFLOW and QUICK LINKS byte-identical to the base");
    await P.click('#side .mdwr[data-mdstep="4"]');await Q.click('#side .mdwr[data-mdstep="4"]');
    ok(P.view()==="week"&&P.main()===Q.main(),a+": row 4 opens the same Journal page as the base");
    ok(P.errs.length===0&&Q.errs.length===0,a+": no page errors");P.close();Q.close()}
  // a desk position arriving while the Chart tab is open turns a Journal week into a desk-only one in place (GBPUSD)
  P=await open({ls:{sfpExSym:"GBPUSD"}});
  P.claude.store["positions/p7"]={sym:"GBPUSD",dir:-1,t:Date.parse("2026-12-15T13:00:00Z")/1000,entry:1.27,sl:1.272,tp:1.266,res:{kind:"stop",R:-1},week:WS};
  P.claude.fire("positions");await sleep(1700);
  ok(rows(P).map(r=>r[1]).join(",")==="week,week,week,review,review","GBPUSD: a closed desk position arriving on the Chart tab re-targets Execution / Review to Review within 1.5 s");
  ok(P.claude.writes.length===0||P.claude.writes.every(w=>!/^positions\/p7$/.test(w)),"no db writes from the workflow");
  ok(P.errs.length===0,"no page errors");P.close();

  console.log("== K: a position saved without res is counted after the Chart tab loads its candles (as after the Chart desk)");
  // GBPUSD has no trade this week; p9 is drawn on Mon 08:00 with no res (as a position from another device or an older version would be)
  let p9=null;{const Q=await open({view:"plan"});Q.w.__T=Q.claude.files["~/TradingCharts/data_live/GBPUSD_15m_ET.csv"];
    const M=JSON.parse(Q.ev("JSON.stringify(dkCsv(window.__T).rows)")),t0=Date.parse("2026-12-14T08:00:00Z")/1000,R=M.filter(r=>r[0]>=t0);
    const e=R[0][4],mx=Math.max(...R.slice(1,40).map(r=>r[2])),d=mx-e;
    p9={sym:"GBPUSD",dir:1,t:R[0][0],entry:e,sl:+(e-d*0.45).toFixed(5),tp:+(e+d*0.9).toFixed(5),rp:"",exitMode:"auto",exitPrice:"",setup:"",grade:"",mist:[],note:"Fixture: saved without res",week:WS,made:1};Q.close()}
  const addP9=st=>{st["positions/p9"]=JSON.parse(JSON.stringify(p9))};
  const kGrab=async(html,go)=>{const r={};let e=0;
    const Q=await open({html,view:"plan",db:addP9,ls:{sfpExSym:go==="exsym"?"EURUSD":"GBPUSD",sfpDeskSym:"GBPUSD"}});
    r.pre=Q.ev('deskTrades().map(t=>t.id).join(",")');r.preRes=JSON.stringify(Q.claude.store["positions/p9"].res);
    if(go==="exsym"){await Q.click('.mdnav [data-view-go="exec"]');await Q.click('#side [data-exsym="GBPUSD"]')}else await Q.click('.mdnav [data-view-go="'+go+'"]');
    await sleep(1200);await Q.settle();
    r.res=JSON.stringify(Q.claude.store["positions/p9"].res);r.mem=Q.ev('JSON.stringify((deskTrades().find(t=>t.id==="desk:p9")||null))');r.dt=Q.ev("JSON.stringify(deskTrades())");
    r.writes=Q.claude.writes.filter(w=>/^(positions|drawings|trades|weeks)\//.test(w));
    r.wt=Q.ev('JSON.stringify(wtCtx("'+WS+'","2026-12-15",wkGrade("'+WS+'"),"").tw)');r.grade=Q.ev('JSON.stringify(wkGrade("'+WS+'"))');
    r.flow=JSON.stringify(["GBPUSD","EURUSD","XAUUSD"].map(a=>Q.ev('JSON.stringify(mdFlow("'+a+'").map(x=>[x.st,x.sub]))')));
    await Q.click('.mdnav [data-view-go="plan"]');r.week=Q.main().replace(/<canvas[^>]*>/g,"");r.weekT=txt(Q,"#main .wt-tr, #main .wt-row, #main [data-wtrow]");
    await Q.click('.mdnav [data-view-go="week"]');r.journal=txt(Q,"#main section.stats");
    await Q.click('.mdnav [data-view-go="review"]');r.review=txt(Q,"#main section.stats")+" || "+txt(Q,"#main .rvwk")+" || "+txt(Q,"#main .rvday h3");
    await Q.click('.mdnav [data-view-go="insights"]');r.ins=Q.main();
    e+=Q.errs.length;r.e=e;Q.close();return r};
  const KA=await kGrab(BHTML,"desk"),KB=await kGrab(HTML,"exec"),KC=await kGrab(HTML,"exsym"),K0=await kGrab(BHTML,"exec");
  const kr=JSON.parse(KB.res||"null");
  ok(KB.preRes===undefined&&!/desk:p9/.test(KB.pre)&&!/desk:p9/.test(KA.pre),"before: p9 has no res and deskTrades() leaves it out (base and candidate)");
  ok(K0.res===undefined&&!/desk:p9/.test(K0.dt),"base, Chart tab only: p9 stays without res (the base's Chart tab never stored it; the desk did)");
  ok(kr&&["target","stop"].includes(kr.kind)&&KA.res===KB.res,"after opening the Chart tab on GBPUSD: res stored, identical to the base after opening the Chart desk ("+KB.res+")");
  ok(KC.res===KA.res,"after switching the Chart tab to GBPUSD with its own asset button: the same res");
  ok(KB.writes.filter(w=>w==="positions/p9").length===1&&KA.writes.filter(w=>w==="positions/p9").length===1&&KB.writes.every(w=>w==="positions/p9"),"one write (positions/p9) to positions, drawings, trades or weeks, as in the base ("+KB.writes.join(",")+")");
  ok(KB.mem!=="null"&&KA.dt===KB.dt&&KA.dt===KC.dt,"deskTrades() identical to the base's and includes p9 ("+(JSON.parse(KB.mem)||{}).r+" R)");
  ok(KA.wt===KB.wt&&KA.grade===KB.grade&&JSON.parse(KB.wt).some(t=>t.asset==="GBPUSD"),"Week tab trade list (with GBPUSD) and grading identical to the base's");
  ok(KA.flow===KB.flow&&KA.flow===KC.flow,"workflow states and sub-lines (GBPUSD, EURUSD, XAUUSD) identical to the base's");
  ok(KA.journal===KB.journal,"Journal stats identical ("+KB.journal.slice(0,80)+")");
  ok(KA.review===KB.review,"Review stats, week bar and days identical ("+KB.review.slice(0,90)+")");
  ok(KA.ins===KB.ins&&KA.ins!==K0.ins,"Insights page byte-identical to the base's after the desk (and different from the base's without it: p9 counts)");
  ok(KA.e===0&&KB.e===0&&KC.e===0&&K0.e===0,"no page errors");
  ok(/function exKeepRes\(sym,D\)\{const P=Object\.values\(DK\.pos\|\|\{\}\)\.filter\(p=>p\.sym===sym\),k=sym\+"\|"\+D\.at\+"\|"\+P\.length;if\(EX\.krk===k\)return;EX\.krk=k;P\.forEach\(dkKeepRes\)\}/.test(HTML)
    &&HTML.includes('exEmptyUi();return}exKeepRes(EX.sym,D);')&&BHTML.includes('Object.values(DK.pos).filter(p=>p.sym===sym).forEach(dkKeepRes);'),"source: exSetData() runs the desk's pass (dkKeepRes on the symbol's positions) after the Chart tab's data loads");

  console.log("== G: the Week tab's timeframe buttons (data-goex, also the Journal's) switch the Chart tab as its own buttons do");
  const rpOn=async Q=>{await Q.click('#main [data-act="exreplay"]');const c=Q.w.__charts.find(x=>/\bexch\b/.test(x.cls));c.clk.forEach(f=>f({time:Date.parse("2026-12-14T08:00:00Z")/1000}));await Q.settle();
    await Q.click('#main [data-rp="play"]');await sleep(1500);const el=Q.$("#main .exrp");return !!el&&!el.hidden&&/\u23f8/.test(el.innerHTML)};
  const gState=Q=>({main:Q.main(),side:Q.side(),rp:(Q.$("#main .exrp")||{}).hidden,rpHtml:(Q.$("#main .exrp")||{}).innerHTML,on:(Q.$('#main [data-act="exreplay"]')||{className:""}).className,ls:["sfpExSym","sfpExTf","sfpView"].map(k=>Q.w.localStorage.getItem(k)).join(","),view:Q.view()});
  // the Journal's 4H / 1H / 15m buttons (in its quick check) are the same data-goex markup and handler; the fixture has no Journal quick check
  for(const [lab,pre,btn] of [["Week tab",'.mdnav [data-view-go="plan"]','[data-goex="EURUSD"][data-tf="h1"]']]){
    // these two pages keep their animation-frame loop running (the stub caps it at 200 frames elsewhere): the loop sets the drawing layer's "off" class while a replay start is being picked
    const X=await open({view:"exec",raf:1e9,ls:{sfpExSym:"US100",sfpExTf:"m15"}}),Y=await open({view:"exec",raf:1e9,ls:{sfpExSym:"US100",sfpExTf:"m15"}});
    const ra=await rpOn(X),rb=await rpOn(Y);
    await X.click(pre);await X.click('[data-wsel="EURUSD"]');const b=X.$(btn);
    if(b)await X.click(b);await sleep(1500);await X.settle();
    await Y.click(pre);await Y.click('[data-wsel="EURUSD"]');await Y.click('.mdnav [data-view-go="exec"]');await Y.click('#side [data-exsym="EURUSD"]');await Y.click('#main [data-extf="h1"]');await sleep(1500);await Y.settle();
    const sx=gState(X),sy=gState(Y);
    ok(ra&&rb,lab+": replay was running on US100 before the switch");
    ok(!!b&&sx.view==="exec"&&sx.rp===true&&sx.rpHtml===""&&!/\bon\b/.test(sx.on),lab+": its EURUSD 1H button opens the Chart tab with no replay (replay bar hidden, Replay button off)");
    ok(sx.ls==="EURUSD,h1,exec"&&sx.ls===sy.ls,lab+": saved keys as after the Chart tab's own switch ("+sx.ls+")");
    ok(sx.main===sy.main&&sx.side===sy.side,lab+": the Chart tab's page and left column identical to switching with its own asset and 1H buttons"+(sx.main===sy.main?"":" "+firstDiff(sx.main,sy.main)));
    ok(X.errs.length===0&&Y.errs.length===0,lab+": no page errors");X.close();Y.close()}
  ok(/\n  if\(d\.exsym\)\{exSetSym\(d\.exsym\);render\(\);return\}\n/.test(HTML)&&/\n  if\(d\.extf\)\{exSetTf\(d\.extf\);render\(\);return\}\n/.test(HTML)&&/exSetSym\(d\.goex\);if\(EX_TF\[d\.tf\]\)exSetTf\(d\.tf\);/.test(HTML),"source: data-exsym, data-extf and data-goex share exSetSym / exSetTf");
  {const body=BHTML.match(/\n  if\(d\.exsym\)\{(if\(d\.exsym!==EX\.sym\)\{.*?)render\(\);return\}\n/),fn=HTML.match(/\nfunction exSetSym\(a\)\{(.*?)\}\n/);
   ok(body&&fn&&body[1].replace(/d\.exsym/g,"a")===(fn[1]+"").replace("mdSymNote(a);/* MARKET DESK CI3 */",""),"exSetSym's body is the base's data-exsym handler with d.exsym read as a (CI3 (T-58) adds one call, mdSymNote(a), for the Recent list: removed before comparing; ci3_symbol_search.js tests it)");}

  console.log("== C: M10c follow-ups (Calendar)");
  const cw=store=>{store["calweeks/2026-12-13"]={news:FIX.calendar.filter(l=>l.slice(0,10)>="2026-12-13"&&l.slice(0,10)<="2026-12-19"),earn:FIX.earnings.filter(l=>l.slice(0,10)>="2026-12-13"&&l.slice(0,10)<="2026-12-19"),at:"2026-12-15T12:55:00.000Z"}};
  const sync=async html=>{const Q=await open({html,view:"cal",noDesk:true,db:cw});const t=(Q.$(".el-notes .el-ns")||{textContent:""}).textContent.replace(/\s+/g," ").trim(),e=Q.errs.length;Q.close();return[t,e]};
  const [sb,se]=await sync(BHTML),[sc,sce]=await sync(HTML);
  const hh=new Date("2026-12-15T12:55:00.000Z").toLocaleString([],{weekday:"short",hour:"2-digit",minute:"2-digit",hourCycle:"h23"});
  ok(/^Copied from your Mac [A-Z][a-z]{2} \d\d:\d\d\. It updates whenever Market Desk is open on your Mac\.$/.test(sc)&&sc.includes(hh)&&!/AM|PM/.test(sc),"sync note in 24-hour time: \""+sc+"\"");
  ok(/ (AM|PM)\./.test(sb)&&sb.replace(/ \d+:\d\d (AM|PM)\./,"")===sc.replace(/ \d\d:\d\d\./,""),"base: the same words with a 12-hour time (\""+sb.slice(0,40)+"\u2026\")");
  ok(se===0&&sce===0,"no page errors");
  const CAL={sfpCal:JSON.stringify({asset:"US500",imp:{High:1,Medium:1,Low:0,Holiday:1,Earn:1}})};
  const cal=async html=>{const Q=await open({html,view:"cal",ls:CAL,db:st=>{st["settings/app"]=Object.assign({},st["settings/app"]||FIX.db["settings/app"]);st["settings/app"].assets=(st["settings/app"].assets||[]).concat(["BTCUSD"])},
      files:f=>{const k="~/TradingCharts/earnings_calendar_ET.csv";f[k]=f[k]+"2026-12-16,Before open,ZZQ,,12,US500\n"}});
    const tx=[...Q.d.querySelectorAll("#main svg text.wt-bdgt")].filter(t=>t.textContent==="BT"),r={n:tx.length,fs:tx.map(t=>t.getAttribute("font-size")),e:Q.errs.length};
    const ev=[...Q.d.querySelectorAll("#main tr.el-r.earn td.ev")],z=ev.find(td=>/ZZQ/.test(td.textContent)||/ZZQ/.test(td.title||""));
    r.zt=z&&z.title;r.zv=z&&z.childNodes[0].textContent;r.others=ev.filter(td=>td!==z).map(td=>td.title+"|"+td.textContent);Q.close();return r};
  const ca=await cal(BHTML),cb=await cal(HTML);
  ok(cb.n>0&&cb.fs.every(v=>v===null)&&ca.n===cb.n&&ca.fs.every(v=>v==="8"),"elBadge fallback (BTCUSD): no font-size=\"8\" ("+cb.n+" badges; base had font-size "+ca.fs.join(",")+")");
  const ecss=(HTML.match(/\.ec \.wt-bdgt\{[^}]*\}/)||[""])[0];ok(ecss&&!/font-size/.test(ecss)&&!/\.wk2 \.wt-bdgt\{font-size:8px/.test(ecss),"its size comes from the Calendar's own text (rule "+ecss+" sets none), as wtBadge's does there");
  ok(cb.zt==="ZZQ earnings"&&cb.zv==="ZZQ earnings"&&ca.zt===" (ZZQ) earnings","an earnings row with no company name: title \""+cb.zt+"\" = its visible text (base \""+ca.zt+"\")");
  ok(cb.others.length>0&&JSON.stringify(ca.others)===JSON.stringify(cb.others),"every other earnings row's title and text unchanged ("+cb.others.length+" rows, e.g. "+(cb.others[0]||"").slice(0,50)+")");
  ok(ca.e===0&&cb.e===0,"no page errors");

  console.log((fails?"FAIL":"PASS")+" "+(n-fails)+"/"+n);process.exit(fails?1:0);
})().catch(e=>{console.error(e);process.exit(1)});

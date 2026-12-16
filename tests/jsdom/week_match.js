// week_match.js <app.html>: M11W (DECISIONS T-24), the Week tab as the approved design C round 3b at 1440 px.
// Same fake world as week_timeline.js (fixed clock 2026-12-15 08:10 New York, synthetic prices, fixture db with 4 December trades),
// plus a window width per open (innerWidth) for the layout defaults.
// Checks: (A) the shell's side column (#side) is hidden on the Week tab and shown on the other six tabs, at 1440 and 1200 px, by the
//   class wkw on #shell and the computed display; the top bar switches every tab; mdSideW() is 0 on the Week tab only; wtCentreW() at 1440
//   with both columns open = 1440 - padding - 236 - 256 - gaps; at 860 px the side stays in the page (stacked shell, the top bar's Month).
// (M) the Month card is under Markets in the left column, its four stats are the side column's for the same month (December with trades,
//   November without), its month buttons move S.month (the side column's month moves with it) and re-render, it collapses and the state
//   is kept in mdWeekUi.off across a reload, Back up now writes a backup, the collapsed strip keeps its backup button.
// (L) layout defaults: first visit at 1440 opens the right column, at 1200 it is folded; a stored layout without v:2 is migrated once at
//   1440 (rc true, lc / off / focus kept, v:2 saved), a stored v:2 layout is kept as stored, a stored layout without v at 1200 is neither
//   migrated nor saved; a stored Focus layout is migrated into the layout Focus restores; Focus still folds both columns and restores them.
// Every open: no page errors and no undefined / NaN / null text on the Week tab.
"use strict";
const fs=require("fs"),path=require("path");
const {JSDOM,VirtualConsole}=require("jsdom");
const prices=require("./prices.js");
const APP=process.argv[2];
if(!APP){console.error("usage: node week_match.js <app.html>");process.exit(2)}
const HTML=fs.readFileSync(APP,"utf8");
const FIX=JSON.parse(fs.readFileSync(path.join(__dirname,"fixture.json"),"utf8"));
const NOW=Date.parse(FIX.now);
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
// the chart stub of render.js (the Chart tab is visited by the tab switch checks)
function chartStub(){
  const noop=()=>{};
  const proxy=(base)=>new Proxy(base,{get(t,k){if(k in t)return t[k];if(typeof k==="symbol")return undefined;return noop}});
  const series=()=>{let data=[];const s=proxy({setData:d=>{data=d||[]},update:b=>{data.push(b)},data:()=>data,dataByIndex:()=>null,applyOptions:noop,options:()=>({}),
    createPriceLine:o=>proxy({applyOptions:noop,options:()=>o||{}}),removePriceLine:noop,coordinateToPrice:()=>null,priceToCoordinate:()=>null,
    barsInLogicalRange:()=>null,priceScale:()=>proxy({applyOptions:noop,options:()=>({autoScale:true}),width:()=>60}),setMarkers:noop,markers:()=>[]});return s};
  const ts=()=>proxy({fitContent:noop,setVisibleLogicalRange:noop,getVisibleLogicalRange:()=>null,setVisibleRange:noop,getVisibleRange:()=>null,
    coordinateToLogical:()=>null,logicalToCoordinate:()=>null,timeToCoordinate:()=>null,coordinateToTime:()=>null,scrollToPosition:noop,scrollToRealTime:noop,
    scrollPosition:()=>0,applyOptions:noop,options:()=>({barSpacing:6,rightOffset:4}),width:()=>800,height:()=>28,
    subscribeVisibleLogicalRangeChange:noop,unsubscribeVisibleLogicalRangeChange:noop,subscribeVisibleTimeRangeChange:noop,unsubscribeVisibleTimeRangeChange:noop,subscribeSizeChange:noop,unsubscribeSizeChange:noop});
  const createChart=(el,opts)=>{const T=ts(),PS=proxy({applyOptions:noop,options:()=>({autoScale:true}),width:()=>60});
    return proxy({addCandlestickSeries:series,addLineSeries:series,addHistogramSeries:series,addAreaSeries:series,addBarSeries:series,addBaselineSeries:series,removeSeries:noop,
      timeScale:()=>T,priceScale:()=>PS,applyOptions:noop,options:()=>Object.assign({layout:{textColor:"#ccc",background:{color:"transparent"}}},opts||{}),
      resize:noop,remove:noop,paneSize:()=>({width:800,height:400}),chartElement:()=>el,takeScreenshot:()=>null,
      subscribeCrosshairMove:noop,unsubscribeCrosshairMove:noop,subscribeClick:noop,unsubscribeClick:noop,subscribeDblClick:noop,unsubscribeDblClick:noop,
      setCrosshairPosition:noop,clearCrosshairPosition:noop,autoSizeActive:()=>true})};
  return {createChart,CrosshairMode:{Normal:0,Magnet:1},LineStyle:{Solid:0,Dotted:1,Dashed:2},PriceScaleMode:{Normal:0},ColorType:{Solid:"solid"},version:()=>"stub"};
}
let CUR=null;process.on("unhandledRejection",e=>{if(CUR)CUR("unhandledrejection",e)});process.on("uncaughtException",e=>{if(CUR)CUR("uncaught",e)});

function makeClaude(win,o){
  const clone=v=>v===undefined?undefined:JSON.parse(JSON.stringify(v));
  const store=clone(FIX.db),subs=[],files=Object.assign({},prices.files("~/TradingCharts/data_live")),writes=[];
  files["~/TradingCharts/forexfactory_calendar_ET.csv"]=FIX.calendarHeader+"\n"+FIX.calendar.join("\n")+"\n";
  files["~/TradingCharts/earnings_calendar_ET.csv"]=FIX.earningsHeader+"\n"+FIX.earnings.join("\n")+"\n";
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
      writeFile:(p,d)=>later(()=>{files[p]=typeof d==="string"?d:{b64:Buffer.from(d).toString("base64")}}),exists:p=>later(()=>p in files),mkdir:()=>later(()=>{})},
    permissions:{state:async()=>"granted",request:async()=>({"full-access":"granted"})},app:{dock:{setIcon:async()=>{}}},window:{setOptions:async()=>{}}};
  return {use:n=>Promise.resolve(n==="db"?db:n==="desktop"?desktop:null),store,writes,files,fire};
}

async function open(o){o=o||{};const errs=[];const log=(k,e)=>errs.push(k+": "+(e&&e.message?e.message:String(e)).slice(0,200));CUR=log;
  const vc=new VirtualConsole();vc.on("jsdomError",e=>log("jsdomError",e&&e.detail&&e.detail.message?e.detail:e));vc.on("error",(...a)=>log("console.error",a.map(String).join(" ")));
  let claude=null;const vw=o.vw||1440;
  const dom=new JSDOM(HTML,{url:"https://app.local/market-desk.html",runScripts:"dangerously",pretendToBeVisual:true,virtualConsole:vc,beforeParse(w){
    const RD=w.Date;function FD(...a){if(!new.target)return new RD(NOW).toString();return a.length?new RD(...a):new RD(NOW)}FD.prototype=RD.prototype;FD.now=()=>NOW;FD.UTC=RD.UTC;FD.parse=RD.parse;w.Date=FD;
    Object.defineProperty(w,"innerWidth",{value:vw,configurable:true});Object.defineProperty(w,"innerHeight",{value:900,configurable:true});
    w.localStorage.clear();w.localStorage.setItem("sfpView",o.view||"plan");for(const k in (o.ls||{}))w.localStorage.setItem(k,o.ls[k]);
    const SI=w.setInterval.bind(w);w.setInterval=(f,ms,...x)=>ms===60000?0:SI(f,ms,...x);
    w.LightweightCharts=chartStub();
    w.fetch=()=>Promise.resolve({ok:false,status:404,json:async()=>({}),text:async()=>""});
    w.ResizeObserver=class{observe(){}unobserve(){}disconnect(){}};w.IntersectionObserver=class{observe(){}unobserve(){}disconnect(){}takeRecords(){return[]}};
    // media queries: evaluate min-width / max-width against the fake window width
    w.matchMedia=q=>{const mn=/min-width:\s*(\d+)px/.exec(q),mx=/max-width:\s*(\d+)px/.exec(q);return{matches:(!mn||vw>=+mn[1])&&(!mx||vw<=+mx[1]),media:q,addEventListener(){},removeEventListener(){},addListener(){},removeListener(){}}};
    w.Element.prototype.scrollIntoView=function(){};w.scrollTo=()=>{};w.HTMLElement.prototype.scrollTo=function(){};
    let rafN=0;w.requestAnimationFrame=cb=>++rafN>200?rafN:w.setTimeout(()=>cb(NOW),16);w.cancelAnimationFrame=()=>{};
    const ctx=new Proxy({measureText:t=>({width:String(t).length*6}),createLinearGradient:()=>({addColorStop(){}}),getImageData:()=>({data:new Uint8ClampedArray(4)}),getLineDash:()=>[]},{get(t,k){return k in t?t[k]:()=>{}},set(){return true}});
    w.HTMLCanvasElement.prototype.getContext=function(){return ctx};w.HTMLCanvasElement.prototype.toDataURL=function(){return"data:image/png;base64,"};w.URL.createObjectURL=()=>"blob:t/1";w.URL.revokeObjectURL=()=>{};
    w.claude=claude=makeClaude(w,o)}});
  const w=dom.window,d=w.document,main=()=>d.getElementById("main");
  const settle=async()=>{const t0=Date.now();let last=main()?main().innerHTML:"",st=Date.now();while(Date.now()-t0<15000){await sleep(100);const c=main()?main().innerHTML:"";if(c!==last){last=c;st=Date.now()}else if(Date.now()-st>=800)return}};
  await settle();
  return {w,d,errs,claude,settle,vw,$:s=>d.querySelector(s),$$:s=>[...d.querySelectorAll(s)],click:async s=>{const el=typeof s==="string"?d.querySelector(s):s;if(!el)throw new Error("not found: "+s);el.click();await settle()},
    raw:()=>w.localStorage.getItem("mdWeekUi"),ui:()=>JSON.parse(w.localStorage.getItem("mdWeekUi")||"null"),close:()=>{CUR=null;w.close()}};
}

let fails=0,n=0;const ok=(c,m)=>{n++;if(c)console.log("  ok  ",m);else{fails++;console.log("  FAIL",m)}};
function bad(P){const m=P.d.getElementById("main"),t=m.textContent,at=[...m.querySelectorAll("*")].flatMap(e=>["title","aria-label"].map(k=>e.getAttribute(k)||"")).join(" ");
  return [/\bundefined\b/,/\bNaN\b/,/\bnull\b/,/\bInfinity\b/].filter(r=>r.test(t)||r.test(at)).map(String)}
const sideShown=P=>P.w.getComputedStyle(P.d.getElementById("side")).display!=="none";
const VIEWS=["plan","cal","study","exec","week","review","insights"];
// the side column's four month stats and the Month card's, as text
const sideStats=P=>P.$$("#side .mstat .v").map(e=>e.textContent.trim());
const cardStats=P=>P.$$("#wt-s-month .wt-mst b").map(e=>e.textContent.trim());
const sideMonth=P=>(P.$("#side .cal .ch b")||{}).textContent;
const cardMonth=P=>(P.$("#wt-s-month .wt-sm")||{}).textContent;

(async()=>{
  if(process.env.WM_PROBE){const pr=require(process.env.WM_PROBE);const P=await open(pr.o);console.log(await pr.f(P));P.close();process.exit(0)}
  console.log("== A: the shell's side column on each tab (1440 px)");
  let P=await open();
  ok(P.$("#shell.wkw")&&!sideShown(P),"Week tab: #shell has wkw and #side is not displayed");
  ok(P.w.getComputedStyle(P.d.getElementById("shell")).gridTemplateColumns.replace(/\s+/g,"").replace("0px","0")==="minmax(0,1fr)","Week tab: the shell grid has one column (the main area takes the side column's width)");
  ok(P.w.mdSideW()===0,"Week tab: mdSideW() is 0");
  const cw=P.w.wtCentreW();ok(cw===1440-56-236-256-12,"Week tab: wtCentreW() at 1440 with both columns open = 1440 - 56 - 236 - 256 - 12 ("+cw+")");
  ok(P.$("#side .cal")&&P.$("#side .mstat"),"the side column is still rendered (unchanged sideHtml), only not shown");
  for(const v of VIEWS.slice(1)){await P.click('[data-view-go="'+v+'"]');
    const on=P.$('[data-view-go="'+v+'"][aria-current="page"]');
    ok(on&&!P.$("#shell.wkw")&&sideShown(P),v+": top bar switches to it, #shell has no wkw, #side is displayed");
    if(v!=="study")ok(P.w.mdSideW()!==0,v+": mdSideW() is not 0 ("+P.w.mdSideW()+")")}
  await P.click('[data-view-go="plan"]');
  ok(P.$('[data-view-go="plan"][aria-current="page"]')&&P.$("#shell.wkw")&&!sideShown(P)&&P.$(".wk2.wt"),"back to Week: side hidden again, the Week tab renders");
  ok(P.errs.length===0,"no page errors ("+P.errs.join(" | ")+")");
  ok(bad(P).length===0,"no undefined / NaN / null text ("+bad(P).join(" ")+")");
  P.close();

  console.log("== A: 1200 px and 860 px");
  P=await open({vw:1200});
  ok(P.$("#shell.wkw")&&!sideShown(P)&&P.w.mdSideW()===0,"1200: Week tab hides #side, mdSideW() 0");
  await P.click('[data-view-go="week"]');ok(sideShown(P),"1200: Journal shows #side");
  P.close();
  P=await open({vw:860});
  // jsdom matches @media against its own 1024 px viewport, so the 860 px layout is checked at the rule level: every rule that names .wkw
  // sits in @media(min-width:861px), so at 860 px and below the stacked shell (and the Week tab's side) is as before
  const wkwRules=[];const walk=(L,m)=>{for(const r of L){if(r.cssRules&&r.media)walk(r.cssRules,r.media.mediaText);else if(r.selectorText&&/\.wkw\b/.test(r.selectorText))wkwRules.push([r.selectorText,m])}};
  for(const sh of P.d.styleSheets)walk(sh.cssRules,"");
  ok(wkwRules.length===2&&wkwRules.every(([s,m])=>/min-width:\s*861px/.test(m||"")),"860: the 2 .wkw rules are only inside @media(min-width:861px) ("+wkwRules.map(x=>x[0]+" @ "+x[1]).join(" ; ")+")");
  ok(P.$("#shell.wkw")&&P.$("#side .cal"),"860: the Week tab keeps the side's content in the page for the top bar's Month button");
  ok(P.w.mdSideW()===0,"860: mdSideW() 0 on the Week tab (the side is above the main area, not beside it)");
  await P.click('[data-act="showcal"]');ok(P.$("#side.showcal"),"860: the top bar's Month button still opens the side calendar on the Week tab");
  ok(P.errs.length===0,"860: no page errors ("+P.errs.join(" | ")+")");
  P.close();

  console.log("== M: the Month card under Markets");
  P=await open();
  const kids=P.$$(".wt-lc .wt-full > section").map(e=>e.id);
  ok(kids.join()==="wt-s-watch,wt-s-month","the left column holds Markets then Month ("+kids.join()+")");
  ok(P.$('.wt-lc[aria-label="Markets and month"]'),"the left column is labelled Markets and month");
  ok(cardMonth(P)==="December 2026"&&sideMonth(P)==="December 2026","the card shows December 2026, as the side column");
  const s1=sideStats(P),c1=cardStats(P);
  ok(s1.length===4&&c1.length===4&&s1.join("|")===c1.join("|"),"December: the 4 stats equal the side column's ("+c1.join(" | ")+")");
  ok(/^4$/.test(c1[1])&&/\d/.test(c1[0]),"December: 4 trades and a Month value");
  ok(P.$$("#wt-s-month .wt-mst span").map(e=>e.textContent).join()==="Month,Trades,Win rate,Avg trade","the stat names are Month, Trades, Win rate, Avg trade");
  ok(P.$("#wt-s-month .wt-mst small"),"the Month value shows the other unit too");
  ok(/Charts: ~\/SFP Journal/.test(P.$("#wt-s-month .wt-lcf").textContent)&&/last 2026-12-14/.test(P.$("#wt-s-month .wt-lcf").textContent),"footer: Charts folder and last backup date");
  ok(P.$('#wt-s-month .wt-lcf [data-act="backup"]'),"footer: the Back up now button");
  await P.click('#wt-s-month [data-mon="-1"]');
  ok(cardMonth(P)==="November 2026"&&sideMonth(P)==="November 2026","previous month: the card and the side column show November 2026");
  const s2=sideStats(P),c2=cardStats(P);ok(s2.join("|")===c2.join("|")&&c2[1]==="0","November: the 4 stats equal the side column's ("+c2.join(" | ")+")");
  ok(!P.$("#wt-s-month .wt-mst small"),"November: no trades, no second unit");
  await P.click('#wt-s-month [data-mon="1"]');await P.click('#wt-s-month [data-mon="1"]');
  ok(cardMonth(P)==="January 2027"&&sideMonth(P)==="January 2027","next month twice: January 2027 (across the year)");
  await P.click('#wt-s-month [data-mon="-1"]');ok(cardMonth(P)==="December 2026"&&cardStats(P).join("|")===sideStats(P).join("|"),"back to December");
  await P.click('[data-wtog="month"]');
  ok(P.$("#wt-s-month.off")&&P.ui().off.month===true,"the Month section collapses and is saved in mdWeekUi.off");
  ok(/4 trades/.test(P.$("#wt-s-month .wt-ss").textContent),"collapsed: the header sums the month ("+P.$("#wt-s-month .wt-ss").textContent+")");
  const saved=P.raw();
  const nb=Object.keys(P.claude.files).filter(k=>/backups\//.test(k)).length;
  await P.click('#wt-s-month [data-act="backup"]');await sleep(500);
  ok(Object.keys(P.claude.files).filter(k=>/backups\//.test(k)).length>=Math.max(1,nb),"Back up now in the card writes a backup file");
  await P.click('[data-wcol="lc"]');
  ok(P.$('.wt-lc .wt-rail [data-act="backup"]')&&!P.$("#wt-s-month"),"collapsed left strip keeps its backup button");
  ok(P.errs.length===0,"no page errors ("+P.errs.join(" | ")+")");
  P.close();
  P=await open({ls:{mdWeekUi:saved}});
  ok(P.$("#wt-s-month.off"),"after a reload the Month section is still collapsed");
  await P.click('[data-wtog="month"]');ok(P.$("#wt-s-month:not(.off)")&&!("month" in P.ui().off),"it opens again; back to the default leaves no entry");
  P.close();

  console.log("== L: layout defaults and the one-time migration");
  P=await open();
  ok(!P.$(".wt-rc-off")&&P.$(".wt-rc #wt-s-rules")&&P.raw()===null,"first visit at 1440: the right column is open (nothing saved yet)");
  await P.click("[data-wfocus]");
  ok(P.$(".wt-lc-off.wt-rc-off.wt-focus-on")&&P.ui().focus===true&&P.ui().pre.rc===true&&P.ui().v===2,"Focus folds both columns, remembers them, saves v:2");
  await P.click("[data-wfocus]");
  ok(!P.$(".wt-lc-off")&&!P.$(".wt-rc-off")&&P.ui().focus===false,"Focus again restores both columns");
  P.close();
  P=await open({vw:1200});
  ok(P.$(".wt-rc-off")&&!P.$(".wt-lc-off")&&P.raw()===null,"first visit at 1200: the right column is folded");
  P.close();
  P=await open({vw:1280});ok(!P.$(".wt-rc-off"),"first visit at 1280: the right column is open");P.close();
  const OLD='{"lc":true,"rc":false,"focus":false,"pre":null,"off":{"plan":true,"chart":false}}';
  P=await open({ls:{mdWeekUi:OLD}});
  let u=P.ui();
  ok(!P.$(".wt-rc-off")&&u.rc===true&&u.v===2,"stored layout without v at 1440: migrated to rc true and saved with v:2");
  ok(u.lc===true&&u.focus===false&&u.off.plan===true&&u.off.chart===false&&P.$("#wt-s-plan.off"),"migration keeps lc, focus and off");
  await P.click('.wt-rc [data-wcol="rc"]');ok(P.ui().rc===false&&P.ui().v===2,"folding it again is saved");
  const mine=P.raw();P.close();
  P=await open({ls:{mdWeekUi:mine}});ok(P.$(".wt-rc-off")&&P.ui().rc===false,"after that his own choice is kept (rc false stays)");P.close();
  P=await open({ls:{mdWeekUi:'{"v":2,"lc":true,"rc":false,"off":{}}'}});
  ok(P.$(".wt-rc-off")&&P.raw()==='{"v":2,"lc":true,"rc":false,"off":{}}',"stored {v:2, rc:false}: stays folded and is not rewritten");P.close();
  P=await open({vw:1200,ls:{mdWeekUi:'{"lc":false,"rc":false,"off":{}}'}});
  ok(P.$(".wt-rc-off")&&P.raw()==='{"lc":false,"rc":false,"off":{}}',"stored without v at 1200: not migrated, not saved");
  await P.click('[data-wtog="today"]');ok(P.ui().v===undefined,"a save at 1200 keeps it unmigrated (no v), so a later wide visit migrates");
  const narrow=P.raw();P.close();
  P=await open({ls:{mdWeekUi:narrow}});ok(!P.$(".wt-rc-off")&&P.ui().v===2&&P.ui().lc===false&&P.ui().off.today===true,"then at 1440 it migrates once (rc true, lc / off kept)");P.close();
  P=await open({ls:{mdWeekUi:'{"lc":false,"rc":false,"focus":true,"pre":{"lc":true,"rc":false},"off":{}}'}});
  u=P.ui();ok(P.$(".wt-focus-on.wt-lc-off.wt-rc-off")&&u.focus===true&&u.pre.rc===true&&u.pre.lc===true&&u.v===2,"stored Focus layout without v: Focus stays on, the layout it restores gets rc true");
  await P.click("[data-wfocus]");ok(!P.$(".wt-lc-off")&&!P.$(".wt-rc-off")&&P.ui().focus===false,"leaving Focus opens both columns");
  ok(P.errs.length===0&&bad(P).length===0,"no page errors, no undefined / NaN / null text ("+P.errs.concat(bad(P)).join(" | ")+")");
  P.close();
  P=await open({ls:{mdWeekUi:'{"lc":false,"rc":"x","off":{"plan":true,"bogus":true},"pre":5}'}});
  ok(P.$(".wt-lc-off")&&!P.$(".wt-rc-off")&&P.$("#wt-s-plan.off")&&P.ui().v===2&&P.errs.length===0,"a damaged layout without v keeps its good parts and is migrated");
  P.close();

  console.log("week_match: "+(fails?"FAIL":"PASS")+" ("+(n-fails)+"/"+n+")");
  process.exit(fails?1:0);
})().catch(e=>{console.log("CRASH",e&&e.stack||e);process.exit(1)});

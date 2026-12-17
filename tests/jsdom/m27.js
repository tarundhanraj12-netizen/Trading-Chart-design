// m27.js <candidate.html> <base.html>: M27 (DECISIONS T-35), the Watch popover shows the picked choice and takes it on the press.
//  (harness copied from m17_watch.js)
//  S  one M17 CSS block rooted at the Watch popover / Watch tab, tokens only; no new storage key; the drawings' records are never written
//  T  the right panel's Watch tab after Layers; with no zones: the monitor status line and an empty state
//  W  a rectangle's bar: Watch -> popover with his weekly bias pre-picked (never price), 15M, Watch this zone -> a watchzones doc linked
//     by the drawing's id; zones.json (bounds from the drawing) and weekplan.json written for the monitor; other drawing types get no Watch
//  E  moving the rectangle's edge bumps rev in the doc and zones.json; changing the confirmation timeframe in the popover bumps rev too
//  M  the monitor's state.json and alerts.jsonl show in the Watch tab (state, detail, counts, recent alert, a toast for a new alert)
//  A  Pause / Resume / Invalidate / Reset; Stop monitoring; Delete zone removes the watch and the drawing; #watch=<id> opens the chart
//  R  with nothing watched the page = the base byte for byte once the Watch tab button is cut; 0 page errors
"use strict";
const fs=require("fs"),path=require("path");
const {JSDOM,VirtualConsole}=require("jsdom");
const prices=require("./prices.js");
const [APP,BASE]=process.argv.slice(2);
if(!APP||!BASE){console.error("usage: node m27.js <candidate.html> <base.html>");process.exit(2)}
const HTML=fs.readFileSync(APP,"utf8"),BHTML=fs.readFileSync(BASE,"utf8");
const FIX=JSON.parse(fs.readFileSync(path.join(__dirname,"fixture.json"),"utf8"));
const NOW0=Date.parse(FIX.now);let NOW=NOW0;
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
let CUR=null;process.on("unhandledRejection",e=>{if(CUR)CUR("unhandledrejection",e)});process.on("uncaughtException",e=>{if(CUR)CUR("uncaught",e)});
const T0=Date.parse("2026-12-14T14:00:00Z")/1000;
const DRW0={
  "drawings/dA":{sym:"US500",type:"trend",t1:T0,p1:6040,t2:T0+7200,p2:6060,color:"#f23645",text:"PDH sweep"},
  "drawings/dB":{sym:"US500",type:"rect",t1:T0,p1:6030,t2:T0+3600,p2:6050},
  "drawings/dD":{sym:"EURUSD",type:"hline",t1:T0,p1:1.085,color:"#2962ff"},
  "drawings/dF":{sym:"EURUSD",type:"trend",t1:T0,p1:1.084,t2:T0+3600,p2:1.086}};
const DIR="~/TradingCharts/data_live",CODE=a=>prices.CODE[a]||a;

function makeClaude(win,o){
  const clone=v=>v===undefined?undefined:JSON.parse(JSON.stringify(v));
  const store=clone(FIX.db),subs=[],files=Object.assign({},prices.files(DIR)),writes=[];
  files["~/TradingCharts/forexfactory_calendar_ET.csv"]=FIX.calendarHeader+"\n"+FIX.calendar.join("\n")+"\n";
  files["~/TradingCharts/earnings_calendar_ET.csv"]=FIX.earningsHeader+"\n"+FIX.earnings.join("\n")+"\n";
  Object.assign(store,clone(DRW0));if(o.mutDb)o.mutDb(store);
  for(const a of o.drop||[])for(const k of Object.keys(files))if(k.startsWith(DIR+"/"+CODE(a)+"_"))delete files[k];
  if(o.mutFiles)o.mutFiles(files);
  const hang=p=>(o.hang||[]).some(a=>p.startsWith(DIR+"/"+CODE(a)+"_"));
  const later=f=>Promise.resolve().then(f),fire=()=>subs.slice().forEach(([sk,f])=>{try{f()}catch(e){}});
  const colDocs=c=>Object.keys(store).filter(k=>k.slice(0,k.indexOf("/"))===c).sort().map(k=>({id:k.slice(k.indexOf("/")+1),exists:true,data:()=>clone(store[k])}));
  const sub=(k,f)=>{later(()=>{subs.push([k,f]);f()});return()=>{}};
  const db={doc:p=>({onSnapshot:cb=>sub(p,()=>cb({id:p.split("/")[1],exists:p in store,data:()=>clone(store[p])})),
      get:()=>later(()=>({id:p.split("/")[1],exists:p in store,data:()=>clone(store[p])})),
      set:v=>later(()=>{writes.push(p);store[p]=clone(v);fire()}),update:v=>later(()=>{writes.push(p);store[p]=Object.assign(store[p]||{},clone(v));fire()}),
      delete:()=>later(()=>{writes.push(p);delete store[p];fire()})}),
    collection:c=>({onSnapshot:cb=>sub(c,()=>cb({docs:colDocs(c),size:colDocs(c).length}))})};
  const nf=p=>{const e=new win.Error("not_found: "+p);e.code="not_found";return e};
  const desktop={fs:{readFile:(p,enc)=>hang(p)?new Promise(()=>{}):later(()=>{const v=files[p];if(v===undefined)throw nf(p);if(enc==="base64")return typeof v==="string"?Buffer.from(v).toString("base64"):v.b64;return typeof v==="string"?v:Buffer.from(v.b64,"base64").toString("latin1")}),
      writeFile:(p,d)=>later(()=>{files[p]=typeof d==="string"?d:{b64:Buffer.from(d).toString("base64")}}),
      exists:p=>hang(p)?new Promise(()=>{}):later(()=>p in files),mkdir:()=>later(()=>{})},
    permissions:{state:async()=>"granted",request:async()=>({"full-access":"granted"})},app:{dock:{setIcon:async()=>{}}},window:{setOptions:async()=>{}}};
  return {use:n=>Promise.resolve(n==="db"?db:n==="desktop"?desktop:null),store,writes,files,fire};
}

async function open(o){o=o||{};NOW=o.now||NOW0;const errs=[];const log=(k,e)=>errs.push(k+": "+(e&&e.message?e.message:String(e)).slice(0,200));CUR=log;
  const vc=new VirtualConsole();vc.on("jsdomError",e=>log("jsdomError",e&&e.detail&&e.detail.message?e.detail:e));vc.on("error",(...a)=>log("console.error",a.map(String).join(" ")));
  let claude=null;
  const dom=new JSDOM(o.html||HTML,{url:"https://app.local/market-desk.html",runScripts:"dangerously",pretendToBeVisual:true,virtualConsole:vc,beforeParse(w){
    const RD=w.Date;function FD(...a){if(!new.target)return new RD(NOW).toString();return a.length?new RD(...a):new RD(NOW)}FD.prototype=RD.prototype;FD.now=()=>NOW;FD.UTC=RD.UTC;FD.parse=RD.parse;w.Date=FD;
    w.localStorage.clear();w.localStorage.setItem("sfpView",o.view||"exec");for(const k in (o.ls||{}))w.localStorage.setItem(k,o.ls[k]);
    const noop=()=>{},px=b=>new Proxy(b,{get(t,k){if(k in t)return t[k];if(typeof k==="symbol")return undefined;return noop}});
    // o.geo: a chart that draws: the box is 1000 x 640, the time scale shows the last 100 candles at 8 px each, prices map linearly
    // onto the candles' range (the same stub for base and candidate, so the overlay's coordinates can be compared)
    if(o.geo){for(const [k,v] of [["clientWidth",1000],["clientHeight",640]])Object.defineProperty(w.HTMLElement.prototype,k,{configurable:true,get(){return this.classList&&this.classList.contains("exbox")?v:0}})}
    const ser=(geo)=>{let d=[];const cand=()=>d.filter(b=>b&&b.open!=null);
      const p2c=p=>{if(!geo)return null;const c=cand();if(!c.length||p==null||!isFinite(p))return null;let hi=-Infinity,lo=Infinity;for(const b of c.slice(-300)){if(b.high>hi)hi=b.high;if(b.low<lo)lo=b.low}return hi>lo?+(20+(hi-p)/(hi-lo)*560).toFixed(4):null};
      return px({setData:x=>{d=(x||[]).slice()},update:b=>{const i=d.findIndex(y=>y.time===b.time);if(i>=0)d[i]=b;else d.push(b)},data:()=>d,createPriceLine:()=>px({}),coordinateToPrice:()=>null,priceToCoordinate:p2c,priceScale:()=>px({options:()=>({autoScale:true}),width:()=>60}),options:()=>({}),__cand:cand})};
    w.LightweightCharts={createChart:(el,op)=>{const rec={cs:null};
      const n=()=>rec.cs?rec.cs.__cand().length:0,from=()=>n()-100;
      const T=px({getVisibleLogicalRange:()=>o.geo&&n()?{from:from(),to:n()+5}:null,setVisibleLogicalRange:()=>{},getVisibleRange:()=>null,coordinateToLogical:()=>null,
        logicalToCoordinate:l=>o.geo&&n()?(l-from())*8:null,timeToCoordinate:t=>{if(!o.geo||!n())return null;const c=rec.cs.__cand();let i=c.findIndex(x=>x.time>=t);if(i<0)return null;return (i-from())*8},coordinateToTime:()=>null,scrollPosition:()=>0,options:()=>({barSpacing:8,rightOffset:4}),width:()=>940,height:()=>28});
      const PS=px({options:()=>({autoScale:true}),width:()=>60});
      // the chart's click handlers are kept (w.__clk), so a test can pick a Replay candle as a click on the chart does
      return px({subscribeClick:f=>{(w.__clk=w.__clk||[]).push([el,f])},addCandlestickSeries:()=>rec.cs=ser(!!o.geo),addLineSeries:()=>ser(false),addHistogramSeries:()=>ser(false),addAreaSeries:()=>ser(false),addBarSeries:()=>ser(false),addBaselineSeries:()=>ser(false),timeScale:()=>T,priceScale:()=>PS,options:()=>Object.assign({layout:{textColor:"#ccc"}},op||{}),paneSize:()=>({width:940,height:612}),chartElement:()=>el,autoSizeActive:()=>true})},
      CrosshairMode:{Normal:0,Magnet:1},LineStyle:{Solid:0,Dotted:1,Dashed:2},PriceScaleMode:{Normal:0},ColorType:{Solid:"solid"},version:()=>"stub"};
    w.fetch=()=>Promise.resolve({ok:false,status:404,json:async()=>({}),text:async()=>""});
    w.ResizeObserver=o.geo?class{constructor(cb){this.cb=cb}observe(el){w.setTimeout(()=>this.cb([{target:el,contentRect:{width:el.clientWidth,height:el.clientHeight}}],this),0)}unobserve(){}disconnect(){}}:class{observe(){}unobserve(){}disconnect(){}};w.IntersectionObserver=class{observe(){}unobserve(){}disconnect(){}takeRecords(){return[]}};
    w.matchMedia=q=>({matches:false,media:q,addEventListener(){},removeEventListener(){},addListener(){},removeListener(){}});
    w.Element.prototype.scrollIntoView=function(){};w.scrollTo=()=>{};w.HTMLElement.prototype.scrollTo=function(){};
    let rafN=0;w.requestAnimationFrame=cb=>++rafN>400?rafN:w.setTimeout(()=>cb(NOW),16);w.cancelAnimationFrame=()=>{};
    const ctx=new Proxy({_f:"#000000",measureText:t=>({width:String(t).length*6}),createLinearGradient:()=>({addColorStop(){}}),getImageData:()=>({data:new Uint8ClampedArray(4)}),getLineDash:()=>[]},
      {get(t,k){if(k==="fillStyle")return t._f;return k in t?t[k]:()=>{}},set(t,k,v){if(k==="fillStyle"&&/^#[0-9a-f]{6}$/i.test(String(v).trim()))t._f=String(v).trim().toLowerCase();return true}});
    w.HTMLCanvasElement.prototype.getContext=function(){return ctx};w.HTMLCanvasElement.prototype.toDataURL=function(){return"data:image/png;base64,"};w.URL.createObjectURL=()=>"blob:t/1";w.URL.revokeObjectURL=()=>{};
    w.claude=claude=makeClaude(w,o)}});
  const w=dom.window,d=w.document,snap=()=>(d.getElementById("main")||{}).innerHTML+"\u0001"+(d.getElementById("side")||{}).innerHTML;
  const settle=async()=>{const t0=Date.now();let last=snap(),st=Date.now();while(Date.now()-t0<15000){await sleep(100);const c=snap();if(c!==last){last=c;st=Date.now()}else if(Date.now()-st>=900)return}};
  await settle();
  const ev=x=>{const sc=d.createElement("script");sc.textContent="window.__ev=(function(){return ("+x+")})()";d.head.appendChild(sc);sc.remove();const v=w.__ev;w.__ev=undefined;return v};
  const fire=async(el,type)=>{el.dispatchEvent(new w.Event(type,{bubbles:true}));await settle()};
  return {w,d,errs,claude,settle,ev,fire,$:s=>d.querySelector(s),$$:s=>[...d.querySelectorAll(s)],ls:k=>w.localStorage.getItem(k),
    click:async s=>{const el=typeof s==="string"?d.querySelector(s):s;if(!el)throw new Error("not found: "+s);el.click();await settle()},
    close:()=>{CUR=null;w.close()}};
}

let n=0,fails=0;const ALLERR=[];const ok=(c,m)=>{n++;if(!c)fails++;console.log((c?"ok   ":"FAIL ")+m)};
const done=X=>{ALLERR.push(...X.errs);X.close()};
const MON="~/TradingCharts/monitor/";
const J=(X,p)=>{const v=X.claude.files[MON+p];try{return v?JSON.parse(v):null}catch(e){return "bad"}};
const WZ=X=>Object.entries(X.claude.store).filter(([k])=>k.startsWith("watchzones/")).map(([k,v])=>Object.assign({_k:k},v));
const tick=async(X,ms)=>{await sleep(ms||2300);await X.settle()};
const sel=async(X,id)=>{X.ev('(drwSel(drwActive(),"'+id+'"),0)');await X.settle()};
const bar=X=>X.ev('drwActive().bar');
(async()=>{
  console.log("== CSS");
  const blk=(HTML.match(/\/\* MARKET DESK M27[\s\S]*?\/\* END MARKET DESK M27 \*\//g)||[]);
  ok(blk.length===1&&/\.drwbar \.wzp \.btn\.on\{background:var\(--acc\);border-color:var\(--acc\);color:var\(--onacc\)/.test(blk[0])&&/\.drwbar \.wzp \.btn:disabled\{opacity:\.45/.test(blk[0])&&!/#[0-9a-f]{3,8}\b|\brgba?\(/i.test(blk[0].replace(/\/\*[\s\S]*?\*\//g,"")),"one M27 block: picked = filled theme blue, disabled faded, tokens only");
  console.log("== the popover");
  let X=await open({ls:{sfpExSym:"US500",sfpExRTab:"wz"}});
  await sel(X,"dB");await X.click(bar(X).querySelector("[data-wzt]"));
  const onv=k=>(bar(X).querySelector('[data-wzo="'+k+'"].on')||{dataset:{}}).dataset.v;
  const pd=async q=>{const el=bar(X).querySelector(q);const E=typeof X.w.PointerEvent==="function"?new X.w.PointerEvent("pointerdown",{bubbles:true,button:0}):new X.w.MouseEvent("pointerdown",{bubbles:true,button:0});el.dispatchEvent(E);await X.settle()};
  await pd('[data-wzo="dir"][data-v="bear"]');ok(onv("dir")==="bear","a press on Bearish picks it");
  await pd('[data-wzo="ctf"][data-v="5m"]');ok(onv("ctf")==="5m"&&bar(X).querySelector('[data-wzo="ctf"][data-v="5m"]').getAttribute("aria-pressed")==="true","a press on 5M picks it");
  await X.click(bar(X).querySelector('[data-wzo="dir"][data-v="bull"]'));ok(onv("dir")==="bull","a click still picks (Bullish)");
  await pd('[data-wzo="dir"][data-v="bear"]');await X.click(bar(X).querySelector("[data-wzgo]"));await tick(X);
  const L=WZ(X);ok(L.length===1&&L[0].dir==="bear"&&L[0].ctf==="5m"&&bar(X).querySelector("[data-wzt]").textContent==="Watching","Watch this zone arms it: bearish, 5M; the bar says Watching");
  ok(X.errs.length===0,"0 page errors"+(X.errs.length?": "+X.errs.join(" | "):""));
  done(X);
  console.log((fails?"FAIL: ":"PASS: ")+(n-fails)+"/"+n+" passed");process.exit(fails?1:0)})();

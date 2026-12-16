// m17_watch.js <candidate.html> <base.html>: M17 (DECISIONS T-26), watched zones. Base = main before M17 (32451182...).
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
if(!APP||!BASE){console.error("usage: node m17_watch.js <candidate.html> <base.html>");process.exit(2)}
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
  console.log("== S: source");
  const blk=(HTML.match(/\/\* MARKET DESK M17[\s\S]*?\/\* END MARKET DESK M17 \*\//g)||[]);
  const css=blk.length===1?blk[0].replace(/\/\*[\s\S]*?\*\//g,""):"";const sels=[...css.matchAll(/([^{}]+)\{[^}]*\}/g)].map(m=>m[1].trim()).filter(Boolean);
  const keysB=new Set(BHTML.match(/"sfp[A-Za-z]+"/g)),keysN=[...new Set(HTML.match(/"sfp[A-Za-z]+"/g))].filter(k=>!keysB.has(k));
  ok(blk.length===1&&sels.length>=10&&sels.every(x=>x.split(",").every(y=>/^(\.drwbar \.wzp\b|\.drwbar \.btn\.wzon$|\.exw2 \.exrpn \.wz[a-z]\b)/.test(y.trim())))&&!/#[0-9a-f]{3,8}\b|rgba?\(/i.test(css)&&!keysN.length,
    "one M17 CSS block, "+sels.length+" rules rooted at the Watch popover / tab, tokens only, no new storage key"+(keysN.length?" NEW: "+keysN:""));
  ok(!/drawings\/"\+[^;]*wz|db\.doc\("drawings/.test(blk.join("")+(HTML.match(/\/\* MARKET DESK M17 \(T-26\): watched zones\. [\s\S]*?setInterval\(wzTick,2000\);/)||[""])[0]),"the M17 code writes no drawing record (only watchzones/*)");

  console.log("== T: the Watch tab");
  const ls={sfpExSym:"US500",sfpExRTab:"wz"};
  let X=await open({ls});
  const tabs=X.$$(".exrt [data-exrt]").map(b=>b.dataset.exrt).join(",");
  ok(tabs==="ctx,drw,lay,wz"&&X.$("#exrt-wz").getAttribute("aria-selected")==="true","tabs ctx,drw,lay,wz; the saved Watch tab opens ("+tabs+")");
  let L=X.$("#wzL");ok(L&&/isn.t running yet/.test(L.textContent)&&/No zones watched/.test(L.textContent),"no zones: monitor-not-running line and the empty state");

  console.log("== W: watch a rectangle");
  await sel(X,"dA");ok(bar(X)&&!bar(X).querySelector("[data-wzt]"),"a trend line's bar has no Watch button");
  await sel(X,"dB");let B=bar(X);const wb=B&&B.querySelector("[data-wzt]");ok(wb&&wb.textContent==="Watch","the rectangle's bar has Watch");
  await X.click(wb);B=bar(X);let pop=B.querySelector(".wzp");
  const on=k=>(B.querySelector('[data-wzo="'+k+'"].on')||{}).dataset;
  ok(pop&&on("dir")&&on("dir").v==="bull"&&on("ctf").v==="1h"&&on("news").v==="auto"&&on("exp").v==="fri","popover: Bullish pre-picked from his US500 long bias, 1H, Calendar, Friday close");
  await X.click(B.querySelector('[data-wzo="ctf"][data-v="15m"]'));B=bar(X);
  const lab=B.querySelector("[data-wzl]");lab.value="NY open demand";await X.fire(lab,"input");B=bar(X);
  await X.click(B.querySelector("[data-wzgo]"));await tick(X);
  let ws=WZ(X),z=J(X,"zones.json"),wp=J(X,"weekplan.json");
  ok(ws.length===1&&ws[0].did==="dB"&&ws[0].dir==="bull"&&ws[0].ctf==="15m"&&ws[0].label==="NY open demand"&&ws[0].sym==="US500"&&ws[0].rev===0&&/^2026-12-15 08:1\d$/.test(ws[0].created),"one watchzones doc linked to dB: bull, 15m, label, created in NY time ("+(ws[0]&&ws[0].created)+")");
  ok(z&&z.zones&&z.zones.length===1&&z.zones[0].hi===6050&&z.zones[0].lo===6030&&z.zones[0].sym==="US500"&&z.zones[0].exp===""&&z.zones[0].on===true&&z._cal,"zones.json: bounds 6030-6050 from the drawing, Friday-close expiry, on");
  ok(wp&&wp.week==="2026-12-14"&&wp.assets&&wp.assets.US500&&wp.assets.US500.bias==="long","weekplan.json: this week's plan for the monitor's brief");
  ok(JSON.stringify(X.claude.store["drawings/dB"])===JSON.stringify({sym:"US500",type:"rect",t1:Date.parse("2026-12-14T14:00:00Z")/1000,p1:6030,t2:Date.parse("2026-12-14T14:00:00Z")/1000+3600,p2:6050}),"the drawing's record is unchanged");
  B=bar(X);ok(B.querySelector("[data-wzt]").textContent==="Watching"&&!B.querySelector(".wzp"),"the bar now says Watching, popover closed");

  console.log("== E: edits");
  X.claude.store["drawings/dB"].p2=6055;X.claude.fire();await tick(X);
  ws=WZ(X);z=J(X,"zones.json");ok(ws[0].rev===1&&z.zones[0].hi===6055&&z.zones[0].rev===1,"moving the edge: rev 1 in the doc and zones.json, hi 6055");
  await sel(X,"dB");B=bar(X);await X.click(B.querySelector("[data-wzt]"));B=bar(X);
  ok(B.querySelector('[data-wzo="ctf"][data-v="15m"].on')&&B.querySelector("[data-wzstop]"),"settings popover shows the saved choices and Stop monitoring");
  await X.click(B.querySelector('[data-wzo="ctf"][data-v="5m"]'));B=bar(X);await X.click(B.querySelector("[data-wzgo]"));await tick(X);
  ws=WZ(X);z=J(X,"zones.json");ok(ws[0].ctf==="5m"&&ws[0].rev===2&&z.zones[0].ctf==="5m"&&z.zones[0].rev===2,"changing the confirmation timeframe: rev 2");

  console.log("== M: the monitor's files");
  const id=ws[0].id;
  X.claude.files[MON+"state.json"]=JSON.stringify({_v:1,_utc:NOW,feed:{ok:true},calendar:{ok:true},zones:{[id]:{status:"WAITING_FOR_CONFIRMATION",rev:2,cycle:0,detail:"5M closed against",news:{cls:"normal"}}}});
  NOW+=11e3;await tick(X);L=X.$("#wzL");
  ok(/Monitor running/.test(L.textContent)&&/Live data connected/.test(L.textContent)&&/Waiting for confirmation/.test(L.textContent)&&/5M closed against/.test(L.textContent)&&/Awaiting confirmation 1/.test(L.textContent.replace(/\s+/g," ")),"state.json: running, live data, the zone waits for confirmation, its detail and count");
  const al={key:id+":2:0",id,sym:"US500",code:"ES",label:"NY open demand",dir:"bull",ctf:"5m",c:6052.5,close_t:"2026-12-15 08:25",late:false,gap:false};
  X.claude.files[MON+"alerts.jsonl"]=JSON.stringify(al)+"\n";X.claude.files[MON+"state.json"]=X.claude.files[MON+"state.json"].replace("WAITING_FOR_CONFIRMATION","ALERT_SENT");
  NOW+=11e3;await tick(X);L=X.$("#wzL");const toastT=(X.$("#toast")||X.$(".toast")||{textContent:""}).textContent;
  ok(/Alert sent/.test(L.textContent)&&/Recent alerts/.test(L.textContent)&&/6052\.5/.test(L.textContent)&&L.querySelector('[data-wza="reset"]')&&!L.querySelector('[data-wza="pause"]'),"alert: Alert sent, Recent alerts with the close, Reset offered");
  ok(/ES NY open demand: 5M confirmation/.test(X.d.body.textContent),"a toast for the new alert ("+toastT.slice(0,60)+")");
  NOW+=200e3;await tick(X);ok(/monitor stopped/.test(X.$("#wzL").textContent),"state.json older than 90 s: the monitor stopped");

  console.log("== A: actions");
  await X.click('#wzL [data-wza="reset"]');ws=WZ(X);ok(ws[0].cycle===1&&ws[0].on===true&&ws[0].inv===false,"Reset: new cycle");
  await X.click('#wzL [data-wza="pause"]');ws=WZ(X);ok(ws[0].on===false,"Pause");
  await X.click('#wzL [data-wza="pause"]');ws=WZ(X);ok(ws[0].on===true,"Resume");
  await X.click('#wzL [data-wza="inv"]');ws=WZ(X);await tick(X);z=J(X,"zones.json");ok(ws[0].inv===true&&z.zones[0].inv===true,"Invalidate reaches zones.json");
  done(X);
  X=await open({ls:{sfpExSym:"EURUSD",sfpExTf:"m1"},mutDb:s=>{s["watchzones/wzT"]={id:"wzT",did:"dB",sym:"US500",dir:"bear",ctf:"1h",tf:"h1",label:"T",created:"2026-12-15 08:00",on:true,inv:false,rev:0,cycle:0}}});
  X.w.location.hash="#watch=wzT";await tick(X,4500);
  ok(X.ls("sfpExSym")==="US500"&&X.ls("sfpExTf")==="h1"&&X.ls("sfpView")==="exec"&&!X.w.location.hash,"#watch=<id>: the zone's chart opens on its timeframe, the hash is cleared ("+X.ls("sfpExSym")+" "+X.ls("sfpExTf")+")");
  await sel(X,"dB");let Bb=bar(X);await X.click(Bb.querySelector("[data-wzt]"));Bb=bar(X);await X.click(Bb.querySelector("[data-wzstop]"));await tick(X);
  ok(!WZ(X).length&&J(X,"zones.json").zones.length===0&&X.claude.store["drawings/dB"],"Stop monitoring: the watch goes, the drawing stays, zones.json empty");
  await X.click(bar(X).querySelector("[data-wzt]"));Bb=bar(X);await X.click(Bb.querySelector('[data-wzo="dir"][data-v="bull"]'));await X.click(bar(X).querySelector("[data-wzgo]"));
  ok(WZ(X).length===1,"watching again");
  await sel(X,"dB");await X.click(bar(X).querySelector("[data-wzt]"));await X.click(bar(X).querySelector("[data-wzdel]"));await tick(X);
  ok(!WZ(X).length&&!X.claude.store["drawings/dB"],"Delete zone: the watch and the drawing go");
  done(X);

  console.log("== R: the rest renders as the base");
  const CUT=/<button type="button" role="tab" id="exrt-wz"[^>]*>Watch<\/button>/,bad=[];
  for(const [lab,ls2] of [["US100",{}],["XAUUSD 1H",{sfpExSym:"XAUUSD",sfpExTf:"h1"}],["Drawings tab",{sfpExSym:"US500",sfpExRTab:"drw"}],["plan view",{sfpView:"plan"}]]){
    // the MARKETS list rows: in one node process only the first page opened gets every price (a harness quirk that the base shows too,
    // older than M17; M17 does not touch the list), so each row is cut to its symbol on both sides
    const GB=/<button type="button" class="mkr" data-exsym="(\w+)"[\s\S]*?<\/button>/g;let why="";
    const P=await open({ls:ls2,view:ls2.sfpView}),Q=await open({html:BHTML,ls:ls2,view:ls2.sfpView});
    for(const s of ["main","side"]){const a=Q.$("#"+s).innerHTML.replace(GB,"<mkr $1>"),b=P.$("#"+s).innerHTML.replace(CUT,"").replace(GB,"<mkr $1>");if(a!==b){let i=0;while(a[i]===b[i])i++;why+=lab+"/"+s+" @"+i+": "+a.slice(i-40,i+60)+" ≠ "+b.slice(i-40,i+60)+" "}}
    done(P);done(Q);
    if(why)bad.push(why)}
  ok(bad.length===0,"4 pages: main and side = the base's once the Watch tab button is cut"+(bad.length?"; BAD: "+bad.join(" | "):""));
  ok(ALLERR.length===0,"0 page errors"+(ALLERR.length?": "+ALLERR.slice(0,5).join(" | "):""));
  console.log((fails?"FAIL":"PASS")+": "+(n-fails)+"/"+n+" passed");process.exit(fails?1:0);
})().catch(e=>{console.error(e);process.exit(1)});

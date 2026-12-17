// m18_week_live.js <candidate.html> <base.html>: M18 (DECISIONS T-27), the Week tab's chart follows the live feed every second.
//  L  with live.json fresh, a new running 15m candle for the main lane's asset shows in its line (the main lane) within a few seconds (no minute wait)
//  F  while the keyboard focus is on a control inside the timeline, the redraw waits; once the focus leaves, it catches up
//  O  a live.json older than 15 s changes nothing
//  S  the line: blue (wt-pline) with a glow (wt-pglow); a glowing head (wt-phalo) only while live; the Chart tab's drawing bar shows an open popover
//  D  a journal with no market list of its own lists DXY; one with its own list keeps it
//  R  with no live.json the Week tab = the base byte for byte once the line's two new polylines are put back as the old one; 0 page errors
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
const LIVE="~/TradingCharts/live/live.json";
// the main lane's last 15m candle from the fixture's file, and a live.json whose running 15m candle is the next one with a given close
const last15=(X,a)=>{const t=X.claude.files[DIR+"/"+CODE(a)+"_15m_ET.csv"].trim().split("\n");return t[t.length-1].split(",")};
const nextT=s=>{const d=new Date(Date.parse(s.replace(" ","T")+"Z")+15*60e3).toISOString();return d.slice(0,10)+" "+d.slice(11,16)};
const live=(X,a,t,c,age)=>{X.claude.files[LIVE]=JSON.stringify({_utc:NOW-(age||0),_t:"x",_src:"openapi",[CODE(a)]:{bar15:{t,o:c,h:c,l:c,c}}})};
const wait=ms=>sleep(ms||2600);
const chart=X=>(X.$("#wtTl .wt-prim")||{}).outerHTML||"";  // the main lane: the Week tab's line chart
const has=(h,v)=>[1,2,3,4,5].some(d=>h.indexOf(v.toFixed(d))>=0);
(async()=>{
  console.log("== L: a new running candle shows within seconds");
  let X=await open({view:"plan"});const a=(X.$(".wt-prim")||{dataset:{}}).dataset.wlane;ok(!!a&&/<path/.test(chart(X)),"the Week tab opens with a main lane ("+a+") drawn as a line");
  const L=last15(X,a),t1=nextT(L[0]),c1=+(+L[4]*1.0123).toPrecision(6);const h0=chart(X);
  ok(!has(h0,c1),"the chart doesn't show the test price before the live feed has it");
  live(X,a,t1,c1);await wait();
  ok(has(chart(X),c1),"the line chart shows the live close "+c1+" about a second later");
  ok(/class="wt-pglow"/.test(chart(X))&&/class="wt-pline"/.test(chart(X))&&/class="wt-phalo"/.test(chart(X)),"the line is blue with a glow, and its head glows while live");
  const c2=+(c1*1.0011).toPrecision(6);live(X,a,t1,c2);await wait();
  ok(has(chart(X),c2)&&!has(chart(X),c1),"the same running candle moving in place redraws the chart ("+c2+")");
  console.log("== F: a focused control holds the redraw");
  const b=X.$("#wtTl button");ok(!!b,"the timeline has a button to focus");
  if(b){b.focus();const c3=+(c2*1.0013).toPrecision(6);live(X,a,t1,c3);await wait();
    ok(X.d.activeElement===b&&!has(chart(X),c3),"with the focus on it, nothing is redrawn and the focus stays");
    b.blur();await wait();ok(has(chart(X),c3),"once the focus leaves, the chart catches up ("+c3+")")}
  console.log("== O: a stale feed changes nothing");
  const c4=+(c2*0.985).toPrecision(6);live(X,a,t1,c4,20000);await wait();ok(!has(chart(X),c4),"a live.json 20 s old is not drawn");
  await wait(16000);ok(!/wt-phalo/.test(chart(X)),"once the feed is 15 s old the head stops glowing");
  done(X);
  console.log("== S: source");
  ok(/\.exbox \.drwbar:has\(\.drwop\)\{overflow:visible\}/.test(HTML),"the Chart tab's drawing bar lets an open popover (Watch, Opacity) show");
  console.log("== D: DXY in the default list");
  let Y=await open({view:"plan",mutDb:st=>{delete st["settings/app"].assets}});ok(!!Y.$('[data-wsel="DXY"]'),"with no list of its own, the Markets column lists DXY");done(Y);
  Y=await open({view:"plan",mutDb:st=>{st["settings/app"].assets=["EURUSD","GBPUSD"]}});ok(!Y.$('[data-wsel="DXY"]')&&!!Y.$('[data-wsel="EURUSD"]'),"a journal's own list is kept as it is");done(Y);
  console.log("== R: with no live.json the Week tab = the base");
  const P=await open({view:"plan"}),Q=await open({html:BHTML,view:"plan"});const GB=/<button type="button" class="mkr" data-exsym="(\w+)"[\s\S]*?<\/button>/g;let why="";
  for(const s of ["main","side"]){const x=Q.$("#"+s).innerHTML.replace(GB,"<mkr $1>"),y=P.$("#"+s).innerHTML.replace(GB,"<mkr $1>").replace(/<polyline class="wt-pglow" points="([^"]*)"><\/polyline><polyline class="wt-pline" points="\1"><\/polyline>/g,'<polyline points="$1" style="fill:none;stroke:var(--ink);stroke-width:1.5;stroke-linejoin:round"></polyline>');if(x!==y){let i=0;while(x[i]===y[i])i++;why+=s+" @"+i+": "+x.slice(i-40,i+60)+" ≠ "+y.slice(i-40,i+60)}}
  done(P);done(Q);ok(!why,"main and side = the base's"+(why?"; BAD: "+why:""));
  ok(ALLERR.length===0,"0 page errors"+(ALLERR.length?": "+ALLERR.slice(0,5).join(" | "):""));
  console.log((fails?"FAIL":"PASS")+": "+(n-fails)+"/"+n+" passed");process.exit(fails?1:0);
})().catch(e=>{console.error(e);process.exit(1)});

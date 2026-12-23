// m21_m23.js <candidate.html> <base.html>: M21 (T-30) the Week line's travelling light, M22 (T-31) the collapsing left column, M23 (T-32) the Feed pill on every tab.
//  L  M21+M25: the Week lane line is the plain blue line with no glow; a sheen (M25, T-34) in the theme's blue sweeps along it
//  C  M22: on Review / Journal / Calendar / Insights / Studies a closed calendar fold collapses the left column to a strip; its calendar button opens it; closing the fold collapses it; Chart and Week unchanged
//  F  M23: on a tab without a chart the Feed pill is green "Live · cTrader" while live.json is fresh, amber when it is 15 s old, grey "Feed" with no feed
//  R  with the calendar column open (as wide as before), the main area of Journal / Calendar / Insights = the base's; 0 page errors
const fs=require("fs"),path=require("path");
const {JSDOM,VirtualConsole}=require("jsdom");
const prices=require("./prices.js");
const [APP,BASE]=process.argv.slice(2);
if(!APP||!BASE){console.error("usage: node m21_m23.js <candidate.html> <base.html>");process.exit(2)}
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

/* M42 (T-56) puts the Journal's tiles and the Insights filter in type groups, adds Add markets buttons and splits the Journal's add tile:
   those are taken out, and the tiles and options put in one order, before the main areas are compared */
function m42n(e){const c=e.cloneNode(true);c.querySelectorAll(".mpopen,.mpgh,.addtile[data-mpopen]").forEach(x=>x.remove());
  c.querySelectorAll(".addtile[data-act=newasset]").forEach(x=>{if(x.textContent==="+ Your own symbol")x.textContent="+ Add asset"});
  c.querySelectorAll("optgroup").forEach(g=>{while(g.firstChild)g.parentNode.insertBefore(g.firstChild,g);g.remove()});
  const srt=(box,sel,key)=>{const L=[...box.querySelectorAll(":scope > "+sel)];if(!L.length)return;const at=L[L.length-1].nextSibling;L.sort((a,b)=>key(a)<key(b)?-1:key(a)>key(b)?1:0).forEach(x=>box.insertBefore(x,at))};
  c.querySelectorAll(".grid").forEach(g=>srt(g,".tile[data-asset]",x=>x.getAttribute("data-asset")));
  c.querySelectorAll("select[data-fasset]").forEach(s=>srt(s,"option",x=>x.value?"1"+x.value:"0"));return c.innerHTML}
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
    let rafN=0;w.requestAnimationFrame=cb=>++rafN>(o.svgLen?1e6:400)?rafN:w.setTimeout(()=>cb(NOW),16);w.cancelAnimationFrame=()=>{};
    const ctx=new Proxy({_f:"#000000",measureText:t=>({width:String(t).length*6}),createLinearGradient:()=>({addColorStop(){}}),getImageData:()=>({data:new Uint8ClampedArray(4)}),getLineDash:()=>[]},
      {get(t,k){if(k==="fillStyle")return t._f;return k in t?t[k]:()=>{}},set(t,k,v){if(k==="fillStyle"&&/^#[0-9a-f]{6}$/i.test(String(v).trim()))t._f=String(v).trim().toLowerCase();return true}});
    w.HTMLCanvasElement.prototype.getContext=function(){return ctx};w.HTMLCanvasElement.prototype.toDataURL=function(){return"data:image/png;base64,"};w.URL.createObjectURL=()=>"blob:t/1";w.URL.revokeObjectURL=()=>{};
    if(o.svgLen){w.SVGElement.prototype.getTotalLength=function(){return 100};w.SVGElement.prototype.getPointAtLength=function(l){return{x:l,y:7}}}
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

const live=(X,age)=>{X.claude.files[LIVE]=JSON.stringify({_utc:NOW-(age||0),_t:"2026-12-17 09:30:05",_src:"openapi"})};
const wait=ms=>sleep(ms||2600);
const lane=X=>(X.$("#wtTl .wt-prim")||{}).outerHTML||"";
(async()=>{
  console.log("== L: the Week line and its sheen (M21 glow removed; M25 sheen replaces the M21 dot)");
  let X=await open({view:"plan",svgLen:true});let h=lane(X);
  ok(/class="wt-pline"/.test(h),"the main lane has the blue line");
  ok(!/wt-pglow|wt-phalo|wt-plight/.test(h),"no glow, no glowing head, no dot");
  const sh=X.$("#wtTl .wt-prim .wt-psheen"),pl=X.$("#wtTl .wt-prim .wt-pline"),gid=sh&&sh.dataset.g,gr=gid&&X.d.getElementById(gid);
  ok(!!sh&&sh.getAttribute("points")===pl.getAttribute("points")&&sh.getAttribute("stroke")==="url(#"+gid+")"&&!!gr&&gr.querySelectorAll("stop").length===3,"the sheen is the same line stroked with its own 3-stop gradient");
  const gx=()=>{const g=X.d.getElementById((X.$("#wtTl .wt-prim .wt-psheen")||{dataset:{}}).dataset.g);return g?[+g.getAttribute("x1"),+g.getAttribute("x2")]:[NaN,NaN]};
  const a=gx();await sleep(500);const b=gx();const x0=+sh.dataset.x0,x1=+sh.dataset.x1,w=(x1-x0)*.22;
  ok(isFinite(a[0])&&Math.abs((a[1]-a[0])-2*w)<0.3&&(a[0]!==b[0]||a[0]===-10000||b[0]===-10000),"the band is 44% of the line wide and moves ("+a[0]+" then "+b[0]+")");
  live(X);await wait();ok(/class="wt-psheen"/.test(lane(X))&&!/wt-phalo|wt-pglow|wt-plight/.test(lane(X)),"while live: the same line and sheen after the live redraw");
  done(X);
  const css=HTML.slice(HTML.indexOf("/* MARKET DESK M25"),HTML.indexOf("/* END MARKET DESK M25 */"));
  ok(/\.wk2 \.wt-pst1\{stop-color:color-mix\(in srgb,var\(--acc\),var\(--onacc\) 55%\)/.test(css)&&!/#[0-9a-f]{3,6}\b|\brgba?\(|\bhsla?\(|green/i.test(css)&&!/wt-plight|wtLight|WT_LIGHT_MS/.test(HTML),"the sheen uses the theme's blue only; no dot code left");
  console.log("== C: the left column collapses with its calendar");
  for(const v of ["review","week","cal","insights","study"]){X=await open({view:v});
    const c0=X.$("#shell").classList.contains("lcol")&&!!X.$("#side .mdls [data-act=sidecal]")&&!X.$("#side details.sidecal");
    await X.click("#side [data-act=sidecal]");const c1=!X.$("#shell").classList.contains("lcol")&&!!X.$("#side details.sidecal[open]")&&X.ls("sfpSideCal")==="1";
    const dd=X.$("#side details.sidecal");if(dd){dd.open=false;await X.fire(dd,"toggle")}
    const c2=X.$("#shell").classList.contains("lcol")&&!!X.$("#side .mdls")&&X.ls("sfpSideCal")==="";
    ok(c0&&c1&&c2,v+": collapsed strip at first ("+c0+"), the calendar button opens it ("+c1+"), closing the fold collapses it again ("+c2+")");done(X)}
  X=await open({view:"review",ls:{sfpSideCal:"1"}});ok(!X.$("#shell").classList.contains("lcol")&&!!X.$("#side details.sidecal[open]"),"a saved open fold opens the column");done(X);
  X=await open({view:"exec"});ok(!X.$("#shell").classList.contains("lcol")&&!X.$("#side .mdls"),"the Chart tab keeps its own left panel");done(X);
  X=await open({view:"plan"});ok(!X.$("#shell").classList.contains("lcol"),"the Week tab is unchanged");done(X);
  ok(/\.shell\.lcol\{grid-template-columns:68px minmax\(0,1fr\) 390px\}/.test(HTML),"the collapsed column is 68 px wide, as the Chart tab's");
  console.log("== F: the Feed pill on every tab");
  X=await open({view:"review"});ok(X.$("#mdFeed").className==="mdfeed idle","with no live file the pill is grey ("+X.$("#mdFeed").textContent+")");
  live(X);await wait();ok(X.$("#mdFeed").className==="mdfeed on"&&/Live/.test(X.$("#mdFeed").textContent),"live.json fresh: green "+X.$("#mdFeed").textContent);
  live(X,20000);await wait();ok(X.$("#mdFeed").className==="mdfeed off"&&/Offline/.test(X.$("#mdFeed").textContent),"live.json 20 s old: amber "+X.$("#mdFeed").textContent);done(X);
  X=await open({view:"cal"});live(X);await wait();ok(X.$("#mdFeed").className==="mdfeed on","the Calendar tab shows it green too");done(X);
  console.log("== R: main areas = the base");
  let why="";for(const v of ["week","cal","insights"]){const P=await open({view:v,ls:{sfpSideCal:"1"}}),Q=await open({html:BHTML,view:v,ls:{sfpSideCal:"1"}});await sleep(4000);await P.settle();await Q.settle();const x=m42n(Q.$("#main")),y=m42n(P.$("#main"));if(x!==y){let i=0;while(x[i]===y[i])i++;why+=v+" @"+i+": "+x.slice(Math.max(0,i-40),i+160)+" ≠ "+y.slice(Math.max(0,i-40),i+160)+"; "}done(P);done(Q)}
  ok(!why,"with the column open, Journal, Calendar and Insights main = the base's"+(why?"; BAD: "+why:""));
  ok(ALLERR.length===0,"0 page errors"+(ALLERR.length?": "+ALLERR.slice(0,5).join(" | "):""));
  console.log((fails?"FAIL":"PASS")+": "+(n-fails)+"/"+n+" passed");process.exit(fails?1:0);
})().catch(e=>{console.error(e);process.exit(1)});

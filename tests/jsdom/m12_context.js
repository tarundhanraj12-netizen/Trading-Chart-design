// m12_context.js <candidate.html> <base.html>: M12 checks (F0 §5 row M12). Base = the M11 build (ff0a7bc6...), commit 36487d2.
// Same fake world as m11_right_panel.js (fixed clock 2026-12-15 08:10 New York, synthetic prices from prices.js, fixture db, synthetic
// stored drawings). Nothing real is read or written.
//  S  source: one M12 CSS block, no colour literals; every class M12 introduces is absent from the base file; the functions M12 reads or
//     must not touch are byte-identical to the base (menu, ICT / Zones drawing, overlay, watchlist row, week lane, workflow, plans);
//     the ICT change handler differs only by the added exIctSync(); no new localStorage key; the bias tag reads plans() only
//  D  Market Context: every value equals its source, worked out here from the price files (last 15m close; % against the D1 close before
//     the trading day; week so far from Sunday 17:00 New York; daily high / low and PDH / PDL = the 15m candles of the Zones overlay's
//     trading day and the weekday before it, 17:00 to 17:00 New York) and equal to the app's own mdWlRow / wtLane / mdFlow; 6 assets,
//     4 timeframes; Z: the card's PDH = the Zones overlay's "PDH buy-stop raid" label (short bias), its PDL = "PDL sell-stop raid" (long
//     bias), on 15m and 5m, also across Sunday / Monday and on each side of the 17:00 roll; Replay: the card follows the replay candle
//     (= the Zones labels in Replay) and goes back to live when Replay stops; loading, no files, no D1 rows; bias tag = the plan (long,
//     short, wait, none, empty plan), unchanged when the price crashes, changed when the plan changes; the strip's bias; the range
//     profile = the chart's range table "Suggested SD" (shown only where that table is)
//  T  toggles: each of the 15 ICTO items and SD count, from the card and from the toolbar ICT menu (ICT settings), in both directions,
//     with both open: the same sfpIct value as the base's menu, every copy ticked alike; the card's switch = the menu's ICT switch
//     (sfpExLay); Defaults; the Layers tab and the toolbar menu open together stay alike
//  G  with a chart stub that maps logical index and price linearly (so the overlay draws), the whole chart box (ICT SVG, Zones SVG,
//     drawings SVG, range table, corner) after each toggle state made on the card = the base after the same state made in its menu,
//     byte for byte and with colour attributes removed; 2 assets x 2 timeframes x 22 states. wlSvg (its day finding moved into
//     wlDays): called directly on many cut-offs (each hour over 5 days, long and short) its SVG and zones = the base's; with every
//     zone drawn ("All zones"), live and in Replay, the chart box and the Zones list = the base's byte for byte
//  R  the Drawings and Layers tabs and the main page outside the right panel render as the base's; the strip = the base's plus the bias;
//     the cards' open / closed state is remembered ("sfpExCards") across re-renders and launches
"use strict";
const fs=require("fs"),path=require("path");
const {JSDOM,VirtualConsole}=require("jsdom");
const prices=require("./prices.js");
const [APP,BASE]=process.argv.slice(2);
if(!APP||!BASE){console.error("usage: node m12_context.js <candidate.html> <base.html>");process.exit(2)}
const HTML=fs.readFileSync(APP,"utf8"),BHTML=fs.readFileSync(BASE,"utf8");
const FIX=JSON.parse(fs.readFileSync(path.join(__dirname,"fixture.json"),"utf8"));
const NOW=Date.parse(FIX.now);
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
/* CI3 (T-56): the chart legend's symbol name is a button (class mdsn, same look). These byte compares are about the overlays and the page around it, so the candidate side is read with that button written back as its text; ci3_symbol_search.js tests the button itself. */
const NBTN=h=>String(h).replace(/<button type="button" class="mdsn"[^>]*>([^<]*)<\/button>/g,"$1");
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

async function open(o){o=o||{};const errs=[];const log=(k,e)=>errs.push(k+": "+(e&&e.message?e.message:String(e)).slice(0,200));CUR=log;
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

const on=x=>!process.env.M12_ONLY||process.env.M12_ONLY.includes(x);
let fails=0,n=0;const ok=(c,m)=>{n++;if(c)console.log("  ok  ",m);else{fails++;console.log("  FAIL",m)}};
const firstDiff=(a,b)=>{let i=0;while(i<a.length&&i<b.length&&a[i]===b[i])i++;return "at "+i+": "+JSON.stringify(a.slice(Math.max(0,i-60),i+80))+" vs "+JSON.stringify(b.slice(Math.max(0,i-60),i+80))};
const fnSrc=(h,name)=>{let i=h.indexOf("function "+name+"(");if(i<0)i=h.indexOf("const "+name+"=");if(i<0)return null;let j=h.indexOf("\n",i);while(j>=0&&/^\s/.test(h[j+1]))j=h.indexOf("\n",j+1);return h.slice(i,j<0?undefined:j)};
const openMenu=async X=>{if(X.$('.exlayw [data-act="exict"]').getAttribute("aria-expanded")!=="true")await X.click('.exlayw [data-act="exict"]');if(!X.$('.exlayw [data-ictk]')){if(!X.$('.exlayw [data-act="exset"]'))throw new Error("ICT menu: no settings button; menu "+((X.$('.exlayw [data-act="exict"]')||{}).outerHTML||"").slice(0,200)+" "+X.$$(".exlayw .exlayp").map(e=>e.outerHTML.slice(0,300)).join("|")+" errs "+X.errs.join(";"));await X.click('.exlayw [data-act="exset"]')}};
const KEYS=["cbdr","asia","flout","sd","wo","mo","dow","tbl","nyopp","eopp","aftpp","fill","asia2","lop","eop"];
const ALLERR=[];const done=X=>{ALLERR.push(...X.errs);X.close()};

// ---- expected Market Context values, worked out here from the price files the fake world serves (nothing from the app)
const PF=prices.files(DIR);
const rowsOf=(a,tf)=>{const t=PF[DIR+"/"+CODE(a)+"_"+tf+"_ET.csv"];if(!t)return[];return t.trim().split("\n").slice(1).map(l=>{const c=l.split(",");const s=c[0].length===10?c[0]+" 00:00":c[0];
  return [Date.parse(s.replace(" ","T")+":00Z")/1000,+c[1],+c[2],+c[3],+c[4]]})};
const F=(v,dec)=>v==null||!isFinite(v)?"—":v.toLocaleString("en-US",{minimumFractionDigits:dec,maximumFractionDigits:dec});
// the Zones overlay's days, worked out here with calendar dates (not the app's arithmetic): the trading day of a candle at t (New York wall
// clock) starts at 17:00 the evening before; a Saturday or Sunday trading day moves on to Monday; the previous day is the weekday before
const DAY=86400,wd=t=>new Date(t*1000).getUTCDay();
function zDays(t){let d=Math.floor((t+7*3600)/DAY)*DAY;while(wd(d)===0||wd(d)===6)d+=DAY;let p=d-DAY;while(wd(p)===0||wd(p)===6)p-=DAY;return [d,p]}
const hl=(rows,x,y)=>{const r=rows.filter(k=>k[0]>=x&&k[0]<y);return r.length?[Math.max(...r.map(k=>k[2])),Math.min(...r.map(k=>k[3]))]:[null,null]};
// o.m: the 15m rows (default: the file); o.upto: Replay (rows up to that candle; the week = the replay week; "—" where the 15m file
// starts after its Sunday 18:00, as wtLane's own test)
function expect(a,o){o=o||{};const dec=prices.SYMS[a][1],M=o.m||rowsOf(a,"15m"),m=o.upto!=null?M.filter(r=>r[0]<=o.upto):M,d1=o.d1||rowsOf(a,"D1"),L=m[m.length-1];
  const [day,pday]=zDays(L[0]),ws=day-(wd(day)-1)*DAY-DAY+17*3600,we=ws+5*DAY;
  const bk=Math.floor((L[0]+7*3600)/DAY)*DAY,pd=d1.filter(r=>r[0]<bk).pop(),ch=pd?(L[4]-pd[4])/pd[4]*100:null;
  const wk=M[0][0]<=ws+3600||o.upto==null?hl(m,ws,we):[null,null],td=hl(m,day-7*3600,day+17*3600),pv=hl(m,pday-7*3600,pday+17*3600);
  return {price:F(L[4],dec),chg:ch==null?"":(ch<0?"−":"+")+Math.abs(ch).toFixed(2)+"%",cc:ch==null?"":ch<0?"dn":"up",
    "Weekly high":F(wk[0],dec),"Weekly low":F(wk[1],dec),"Daily high":F(td[0],dec),"Daily low":F(td[1],dec),"PDH":F(pv[0],dec),"PDL":F(pv[1],dec),day,pday}}
// the Zones overlay's PDH / PDL label on the chart ("All zones" on): "PDH buy-stop raid 2649.51" -> "2,649.51" (the card's format)
const zLab=(X,lab,dec)=>{const t=X.$$(".exbox .exov text").map(e=>e.textContent).find(x=>x.startsWith(lab+" "));return t==null?null:F(+t.slice(lab.length+1),dec)};
// a 5m file made from the 15m file (each 15m candle -> 3 5m candles, the first carrying its high and low), so the 5m chart has the same days
const m5of=t15=>{const L=t15.trim().split("\n"),out=[L[0]];for(const l of L.slice(1)){const c=l.split(","),t=Date.parse(c[0].replace(" ","T")+":00Z");
  out.push(l);for(const k of [5,10]){const d=new Date(t+k*60e3).toISOString();out.push(d.slice(0,10)+" "+d.slice(11,16)+","+c[4]+","+c[4]+","+c[4]+","+c[4])}}return out.join("\n")+"\n"};
const PLAN=FIX.db["weeks/2026-12-14"].plans;
const PROF={low:"Low formed",high:"High formed"};
const card=X=>{const B=X.$("#mxMcB");if(!B)return null;const o={sym:(B.querySelector(".mxs b")||{}).textContent,price:(B.querySelector(".mxp b")||{}).textContent||null,
    chg:(B.querySelector(".mxp span")||{}).textContent||"",cc:(B.querySelector(".mxp span")||{className:""}).className,note:(B.querySelector(".mxn")||{}).textContent||null};
  for(const r of B.querySelectorAll(".mxl > div"))o[r.querySelector("dt").textContent]=r.querySelector("dd").textContent;
  const g=X.$('.mxc[data-exsec="mc"] .mxg');o.tag=g?g.textContent:null;o.tagCls=g?g.className:null;return o};
const tagOf=b=>b==="long"?"↑ Weekly long":b==="short"?"↓ Weekly short":b==="wait"?"Weekly wait":null;

(async()=>{
  let P,B;
  if(on("S")){
  console.log("== S: source");
  const ci=HTML.indexOf("/* MARKET DESK M12:"),cj=HTML.indexOf("/* END MARKET DESK M12 */"),css=ci>0&&cj>ci?HTML.slice(ci,cj):"";
  ok(HTML.split("/* END MARKET DESK M12 */").length===2&&css&&!/#[0-9a-fA-F]{3,8}\b|rgba?\(|hsla?\(/.test(css.replace(/\/\*[\s\S]*?\*\//g,"")),"one M12 CSS block, no colour literals in it (tokens only)");
  const ji=HTML.lastIndexOf("/* MARKET DESK M12: Market Context and ICT Everything cards"),jj=HTML.indexOf("setInterval(exCtxLive,1000);"),js=ji>0&&jj>ji?HTML.slice(ji,jj):"";
  {const C=new Set();for(const m of css.replace(/\/\*[\s\S]*?\*\//g,"").matchAll(/([^{}]+)\{/g))for(const c of m[1].matchAll(/\.(-?[_a-zA-Z][\w-]*)/g))C.add(c[1]);
    for(const m of js.matchAll(/class="([^"']*)/g))for(const c of m[1].split(/\s+/))if(c)C.add(c);
    for(const m of js.matchAll(/\?"(mx\w+)":/g))C.add(m[1]);for(const m of js.matchAll(/:"(mx\w+)"\)/g))C.add(m[1]);
    const REUSED=["exw2","exrpn","exside","exstrip","exlr","sw","m","up","dn","rptag"],inBase=c=>new RegExp("(?<![\\w-])"+c+"(?![\\w-])").test(BHTML);
    const nw=[...C].filter(c=>!REUSED.includes(c)),clash=nw.filter(inBase),reusedNotBase=[...C].filter(c=>REUSED.includes(c)&&!inBase(c));
    ok(nw.length>=15&&nw.every(c=>/^mx/.test(c))&&clash.length===0,"every class M12 introduces is absent from the base file ("+nw.length+": "+nw.sort().join(" ")+")"+(clash.length?"; CLASH: "+clash.join(" "):""));
    ok(reusedNotBase.length===0,"classes M12 reuses on purpose are the base's own: "+[...C].filter(c=>REUSED.includes(c)).join(" "));
    const ids=[...js.matchAll(/id="([\w-]+)"/g)].map(m=>m[1]),fns=[...js.matchAll(/(?:^|\n)(?:function |const |let )(\w+)/g)].map(m=>m[1]);
    ok(ids.length>=2&&ids.every(i=>!BHTML.includes('"'+i+'"')),"new element ids absent from the base: "+ids.join(" "));
    ok(fns.length>=10&&fns.filter(f=>new RegExp("(?<![\\w$])"+f+"(?![\\w$])").test(BHTML)).length===0,"new names absent from the base: "+fns.join(" "))}
  {const PROT=["exLayHtml","ictSvg","exOverlay","mdWlRow","wtLane","mdFlow","plans","exRsHtml","exX","exSetData","exLaySave","mdSym","mdWlLive","mdWlFill"];
    const bad=PROT.filter(f=>{const a=fnSrc(BHTML,f),b=fnSrc(HTML,f);return!a||a!==b});
    ok(bad.length===0,PROT.length+" functions byte-identical to the base ("+PROT.join(", ")+")"+(bad.length?"; differ: "+bad.join(" "):""))}
  {const DAY1="let dl=Math.floor(lastT/86400);if(lastT-dl*86400>=17*3600)dl++;while(((dl+4)%7)<1||((dl+4)%7)>5)dl++;\n  let pd=dl-1;while(((pd+4)%7)<1||((pd+4)%7)>5)pd--;const D=dl*86400,PD=pd*86400;",
      a=fnSrc(BHTML,"wlSvg")||"",b=fnSrc(HTML,"wlSvg")||"",h=fnSrc(HTML,"wlDays")||"";
    const exp=a.replace(DAY1,"const [D,PD]=wlDays(lastT);/* MARKET DESK M12: the day finding, shared with the Market Context card */");
    const hb=DAY1.replace(/lastT/g,"T").replace("const D=dl*86400,PD=pd*86400;","return[dl*86400,pd*86400]}");
    ok(a.split(DAY1).length===2&&b===exp&&h==="function wlDays(T){"+hb&&!BHTML.includes("wlDays"),"wlSvg = the base's with its day finding (17:00 roll, weekends skipped, the weekday before) moved unchanged into wlDays(T), which the card calls too")}
  {const lnB=BHTML.split("\n").find(l=>l.includes("ICTV=JSON.stringify(ICTO);exOverlay(true)}")),lnC=HTML.split("\n").find(l=>l.includes("ICTV=JSON.stringify(ICTO);exOverlay(true);exIctSync()"));
    ok(lnB&&lnC&&lnC.replace(";exIctSync()/* MARKET DESK M12 */","")===lnB,"the ICT change handler (data-ictk / data-ictn: ICTO, \"sfpIct\", ICTV, exOverlay) is the base's, plus exIctSync() at its end")}
  {const keys=h=>new Set([...h.matchAll(/localStorage\.setItem\("([^"]+)"/g)].map(m=>m[1]));const kb=keys(BHTML),kc=keys(HTML),add=[...kc].filter(k=>!kb.has(k));
    const jsKeys=[...js.matchAll(/localStorage\.(?:set|get|remove)Item\("([^"]+)"/g)].map(m=>m[1]);
    ok(add.length===1&&add[0]==="sfpExCards"&&!kb.has("sfpExCards")&&jsKeys.length===2&&jsKeys.every(k=>k==="sfpExCards")&&!/removeItem|clear\(/.test(js),"one new localStorage key, \"sfpExCards\" (the cards' open / closed state, UI only; read once, written on a toggle); no other key read or written by M12"+(add.length?": "+add.join(" "):""))}
  {const tagSrc=(/function exMcHtml\(\)\{[^\n]*\n[^\n]*\n[^\n]*/.exec(HTML)||[""])[0],strip=fnSrc(HTML,"exRsBias")||"";
    ok(/b=\(plans\(weekOf\(nyToday\(\)\)\)\[a\]\|\|\{\}\)\.bias/.test(tagSrc)&&/\(plans\(weekOf\(nyToday\(\)\)\)\[EX\.sym\]\|\|\{\}\)\.bias/.test(strip)&&!/m15|d1|close|DK\.data/.test(tagSrc.split("return")[0].replace("plans(weekOf(nyToday()))",""))&&!/m15|d1|DK\.data|mdWlRow/.test(strip),"the bias tag and the strip's bias are read from plans() only (no price input)")}
  {const exBody=js.slice(js.indexOf("function exMcVals"),js.indexOf("const exMcRows")),rg=fnSrc(HTML,"exMcRg")||"",ws=fnSrc(BHTML,"wlSvg")||"";
    ok(/mdWlRow\(a,P\)/.test(exBody)&&/wtLane\(a,wk\)/.test(exBody)&&/mdFlow\(a\)\[1\]\.sub/.test(exBody)&&/wlDays\(L\[0\]\),t=exMcRg\(m,T-25200,T\+61200\),p=exMcRg\(m,PT-25200,PT\+61200\)/.test(exBody)&&!/d1\[|\.d1\)|d\[i\]/.test(exBody.replace("exMcPx(L,D.d1||[],dec)",""))&&!/Math\.(max|min)\(|\.reduce\(/.test(exBody)&&
      ws.includes("const rg=(x,y)=>{let hi=-Infinity,lo=Infinity,n=0;for(const k of b){if(k.time<x||k.time>=y)continue;n++;if(k.high>hi)hi=k.high;if(k.low<lo)lo=k.low}return n?{hi,lo,d:hi-lo}:null};")&&rg.includes("let hi=-Infinity,lo=Infinity,n=0;for(const k of m){if(k[0]<x||k[0]>=y)continue;n++;if(k[2]>hi)hi=k[2];if(k[3]<lo)lo=k[3]}return n?[hi,lo]:null"),
      "Market Context reads mdWlRow / wtLane / mdFlow; daily and PDH / PDL = wlDays + wlSvg's rg on D.m15 (the D1 file is read only for the Replay %), the previous day = rg(PD-7h, PD+17h) as in wlSvg")}

  }
  if(on("D")){
  console.log("== D: Market Context values = their sources");
  const CASES=[["US500","m15"],["US500","m5"],["US500","h1"],["US500","d1"],["EURUSD","m15"],["USDJPY","h4"],["XAUUSD","m5"],["US100","h1"],["DXY","m15"],["NZDUSD","d1"],["USOIL","m15"],["USDCHF","m15"]];
  for(const [a,tf] of CASES){P=await open({ls:{sfpExSym:a,sfpExTf:tf}});const c=card(P),e=expect(a);
    const app=P.ev('(function(){const r=mdWlRow("'+a+'",{}),w=wtLane("'+a+'","2026-12-14");return JSON.stringify({ps:r.ps,cs:r.cs,cc:r.cc,hi:w&&w.hi,lo:w&&w.lo,prof:mdFlow("'+a+'")[1].sub})})()');
    const A=JSON.parse(app||"{}"),bias=(PLAN[a]||{}).bias,ep=(PLAN[a]&&PROF[PLAN[a].wprof])||"High / low not formed yet";
    const bad=[];for(const k of ["price","chg","cc","Weekly high","Weekly low","Daily high","Daily low","PDH","PDL"])if(!c||c[k]!==e[k])bad.push(k+" "+(c&&c[k])+" ≠ "+e[k]);
    if(!c||c.price!==A.ps||c.chg!==A.cs||c.cc!==A.cc||c["Weekly high"]!==F(A.hi,prices.SYMS[a][1])||c["Weekly low"]!==F(A.lo,prices.SYMS[a][1]))bad.push("≠ app's mdWlRow / wtLane "+app);
    if(!c||c["Weekly profile"]!==ep||c["Weekly profile"]!==A.prof)bad.push("profile "+(c&&c["Weekly profile"])+" (plan: "+ep+", mdFlow: "+A.prof+")");
    if(!c||c.sym!==a||c.tag!==tagOf(bias))bad.push("symbol / tag "+(c&&c.sym)+" "+(c&&c.tag)+" (plan bias "+bias+")");
    const wl=P.$('#side [data-mk="'+a+'"]');if(wl&&!/ — /.test(wl.getAttribute("title"))&&!wl.getAttribute("title").startsWith(a+"  "+c.price+(c.chg?"  "+c.chg:"")))bad.push("≠ the MARKETS row "+wl.getAttribute("title"));
    ok(bad.length===0&&P.errs.length===0,a+" on "+tf+": "+(c?c.price+" "+c.chg+" · week "+c["Weekly high"]+" / "+c["Weekly low"]+" · day "+c["Daily high"]+" / "+c["Daily low"]+" · PDH "+c.PDH+" PDL "+c.PDL+" · "+c["Weekly profile"]+" · tag "+(c.tag||"none"):"no card")+(bad.length?"; BAD: "+bad.join(" | "):"")+(P.errs.length?" errors: "+P.errs.join(";"):""));
    done(P)}
  // the card's values do not depend on the chart's timeframe
  {const out=[];for(const tf of ["m5","m15","h1","h4","d1"]){const X=await open({ls:{sfpExSym:"XAUUSD",sfpExTf:tf}});out.push(JSON.stringify(card(X)));done(X)}
    ok(out.every(x=>x===out[0]),"XAUUSD: the same card on 5m, 15m, 1H, 4H and D1")}
  // loading: the asset's files never answer
  P=await open({ls:{sfpExSym:"US30"},hang:["US30"]});{const c=card(P);
    ok(c&&c.note==="Loading prices…"&&c.price===null&&c["Weekly high"]===undefined&&c["Weekly profile"]==="High / low not formed yet"&&c.tag==="↓ Weekly short"&&P.errs.length===0,"loading (US30's files never answer): \"Loading prices…\", no numbers, profile and tag (the plan's short) still shown: "+JSON.stringify(c))}done(P);
  // no files: EXD false
  P=await open({ls:{sfpExSym:"GBPUSD"},drop:["GBPUSD"]});{const c=card(P);
    ok(c&&c.note==="No cTrader prices for GBPUSD"&&c.price===null&&c["PDH"]===undefined&&c.tag==="↓ Weekly short"&&P.errs.length===0,"no price files (GBPUSD): \"No cTrader prices for GBPUSD\", no numbers, tag from the plan: "+JSON.stringify(c))}done(P);
  // the day numbers do not come from the D1 file: today's and the previous two D1 rows removed -> daily, PDH and PDL unchanged
  P=await open({ls:{sfpExSym:"US500"},mutFiles:f=>{const k=DIR+"/ES_D1_ET.csv";f[k]=f[k].split("\n").filter(l=>!/^2026-12-1[145]/.test(l)).join("\n")}});{const c=card(P),e=expect("US500");
    ok(c&&c["Daily high"]===e["Daily high"]&&c["Daily low"]===e["Daily low"]&&c.PDH===e.PDH&&c.PDL===e.PDL&&c.price===e.price&&P.errs.length===0,"D1 rows of 11, 14 and 15 Dec removed (US500): daily "+(c&&c["Daily high"])+" / "+(c&&c["Daily low"])+", PDH / PDL "+(c&&c.PDH)+" / "+(c&&c.PDL)+" unchanged: they come from the 15m candles, not the D1 file")}done(P);
  // Z: the card's PDH / PDL = the Zones overlay's label on the chart (the only PDH / PDL the chart draws), 15m and 5m
  {const zCase=async(a,tf,lab,mut,note)=>{const sym=CODE(a),k15=DIR+"/"+sym+"_15m_ET.csv",k5=DIR+"/"+sym+"_5m_ET.csv";let M=null;
      const X=await open({geo:true,ls:{sfpExSym:a,sfpExTf:tf,sfpExWl2:"1"},mutFiles:f=>{if(mut)f[k15]=mut(f[k15]);f[k5]=m5of(f[k15]);M=f[k15].trim().split("\n").slice(1).map(l=>{const c=l.split(",");return [Date.parse(c[0].replace(" ","T")+":00Z")/1000,+c[1],+c[2],+c[3],+c[4]]})}});
      const dec=prices.SYMS[a][1],c=card(X),e=expect(a,{m:M}),z=zLab(X,lab,dec),key=lab.slice(0,3);
      const bad=[];if(!c)bad.push("no card");else{if(z==null)bad.push("no Zones label "+lab);if(c[key]!==z)bad.push("card "+key+" "+c[key]+" ≠ Zones "+z);for(const q of ["Daily high","Daily low","PDH","PDL"])if(c[q]!==e[q])bad.push(q+" "+c[q]+" ≠ "+e[q])}
      ok(bad.length===0&&X.errs.length===0,a+" "+tf+" ("+((PLAN[a]||{}).bias)+")"+(note?", "+note:"")+": card "+key+" "+(c&&c[key])+" = Zones \""+lab+" "+z+"\"; trading day "+new Date(e.day*1000).toISOString().slice(0,10)+", previous day "+new Date(e.pday*1000).toISOString().slice(0,10)+"; daily "+(c&&c["Daily high"])+" / "+(c&&c["Daily low"])+(bad.length?"; BAD: "+bad.join(" | "):"")+(X.errs.length?" errors "+X.errs.join(";"):""));done(X);return c};
    for(const tf of ["m15","m5"]){await zCase("XAUUSD",tf,"PDH buy-stop raid");await zCase("US30",tf,"PDH buy-stop raid");await zCase("US500",tf,"PDL sell-stop raid");await zCase("EURUSD",tf,"PDL sell-stop raid")}
    // Sunday / Monday and the 17:00 roll: spikes in the 15m file (XAUUSD, short: PDH; US500, long: PDL), the file cut on each side of Monday 17:00
    const T=(d,h,mi)=>"2026-12-"+d+" "+String(h).padStart(2,"0")+":"+String(mi||0).padStart(2,"0");
    const spike=(txt,at,dh,dl)=>txt.split("\n").map(l=>{if(!l.startsWith(at+","))return l;const c=l.split(",");const dec=(c[2].split(".")[1]||"").length;if(dh)c[2]=(+c[2]+dh).toFixed(dec);if(dl)c[3]=(+c[3]-dl).toFixed(dec);return c.join(",")}).join("\n");
    const cut=(txt,last)=>txt.split("\n").filter(l=>!/^\d{4}-/.test(l)||l.slice(0,16)<=last).join("\n");
    const SPX=t=>spike(spike(spike(t,T(13,18),200),T(14,16,45),80),T(14,18),60),SPL=t=>spike(spike(spike(t,T(13,18),0,300),T(14,16,45),0,120),T(14,18),0,90);
    for(const tf of ["m15","m5"]){
      const a1=await zCase("XAUUSD",tf,"PDH buy-stop raid",t=>cut(SPX(t),T(14,16,45)),"file ends Mon 14 Dec 16:45 (before the 17:00 roll): today = Monday from Sunday 17:00, previous day = Friday 11 Dec");
      const ex1=expect("XAUUSD",{m:rowsOf("XAUUSD","15m").filter(r=>r[0]<=Date.UTC(2026,11,14,16,45)/1000)});
      const a2=await zCase("XAUUSD",tf,"PDH buy-stop raid",t=>cut(SPX(t),T(14,18)),"file ends Mon 14 Dec 18:00 (after the roll): today = Tuesday, previous day = Monday from Sunday 17:00");
      const b1=await zCase("US500",tf,"PDL sell-stop raid",t=>cut(SPL(t),T(14,16,45)),"file ends Mon 16:45, low spikes");
      const b2=await zCase("US500",tf,"PDL sell-stop raid",t=>cut(SPL(t),T(14,18)),"file ends Mon 18:00, low spikes");
      // the spikes land where the 17:00 roll puts them: Sunday 18:00 and Monday 16:45 in Monday, Monday 18:00 in Tuesday
      const hiAt=(at)=>{const r=rowsOf("XAUUSD","15m").find(r=>r[0]===Date.parse(at.replace(" ","T")+":00Z")/1000);return r[2]},loAt=at=>{const r=rowsOf("US500","15m").find(r=>r[0]===Date.parse(at.replace(" ","T")+":00Z")/1000);return r[3]};
      const sunX=F(hiAt(T(13,18))+200,2),monX=F(hiAt(T(14,18))+60,2),sunL=F(loAt(T(13,18))-300,2),monL=F(loAt(T(14,18))-90,2);
      ok(a1&&a2&&b1&&b2&&a1["Daily high"]===sunX&&a1.PDH===ex1.PDH&&a2.PDH===sunX&&a2["Daily high"]===monX&&b1["Daily low"]===sunL&&b2.PDL===sunL&&b2["Daily low"]===monL,
        tf+": the Sunday 18:00 spike is Monday's (daily high "+(a1&&a1["Daily high"])+" before the roll, PDH "+(a2&&a2.PDH)+" after it; lows "+(b1&&b1["Daily low"])+" / "+(b2&&b2.PDL)+"), the Monday 18:00 spike is Tuesday's (daily "+(a2&&a2["Daily high"])+" / "+(b2&&b2["Daily low"])+"); before the roll the previous day skips the weekend to Friday (PDH "+(a1&&a1.PDH)+")")}}
  // Replay: the card follows the replay candle (as the corner and the Zones overlay), and goes back to live when Replay stops
  {const X=await open({geo:true,ls:{sfpExSym:"US500",sfpExTf:"m15",sfpExWl2:"1"}}),live=card(X),bad=[];const tags=[];
    for(const [lab,t] of [["Mon 14 Dec 03:00",Date.UTC(2026,11,14,3)/1000],["Fri 11 Dec 10:00",Date.UTC(2026,11,11,10)/1000],["Mon 14 Dec 16:45",Date.UTC(2026,11,14,16,45)/1000]]){
      X.ev("(exRp('pick'),1)");const ck=(X.w.__clk||[]).filter(([el])=>el&&el.closest&&el.closest(".exbox"));ck.forEach(([,f])=>f({time:t}));await sleep(1300);await X.settle();const c=card(X),e=expect("US500",{upto:t}),z=zLab(X,"PDL sell-stop raid",2);
      const tg=(X.$("#mxMcB .mxs .rptag")||{}).textContent||null;tags.push(tg+" ("+(c&&c.price)+", week "+(c&&c["Weekly high"])+" / "+(c&&c["Weekly low"])+", PDL "+(c&&c.PDL)+")");
      for(const q of ["price","chg","cc","Weekly high","Weekly low","Daily high","Daily low","PDH","PDL"])if(!c||c[q]!==e[q])bad.push(lab+" "+q+" "+(c&&c[q])+" ≠ "+e[q]);
      if(!c||c.PDL!==z)bad.push(lab+" PDL "+(c&&c.PDL)+" ≠ Zones "+z);if(tg!=="Replay "+["Sun","Mon","Tue","Wed","Thu","Fri","Sat"][wd(e.day)]+" "+new Date(e.day*1000).toISOString().slice(5,10))bad.push(lab+" tag "+tg);
      if(c&&c.tag!=="↑ Weekly long")bad.push(lab+" bias tag "+c.tag)}
    X.ev("(exRp('exit'),1)");await sleep(1300);await X.settle();const back=card(X);
    ok(bad.length===0&&JSON.stringify(back)===JSON.stringify(live)&&!X.$("#mxMcB .rptag")&&X.errs.length===0,"Replay (US500 15m) at Mon 03:00, Fri 10:00 and Mon 16:45: price, %, week so far, daily, PDH / PDL = the candles up to the replay candle (a week the 15m file does not reach back to: \"—\"), PDL = the Zones label in Replay: "+tags.join(" / ")+"; bias tag stays the plan's; Replay stopped: the live card again"+(bad.length?"; BAD: "+bad.join(" | "):"")+(X.errs.length?" errors "+X.errs.join(";"):""));done(X)}
  // bias = the plan, not the price: crash US500's last 15m close to 5,000.00; the tag stays "Weekly long", the price shows the crash
  P=await open({ls:{sfpExSym:"US500"},mutFiles:f=>{const k=DIR+"/ES_15m_ET.csv",L=f[k].trim().split("\n"),c=L[L.length-1].split(",");c[3]="4990.00";c[4]="5000.00";L[L.length-1]=c.join(",");f[k]=L.join("\n")+"\n"}});
  {const c=card(P);ok(c&&c.price==="5,000.00"&&c.cc==="dn"&&c.tag==="↑ Weekly long"&&c.tagCls==="mxg mxgl","price crashed to "+(c&&c.price)+" ("+(c&&c.chg)+"): the tag is still the plan's \""+(c&&c.tag)+"\"");
    const st=(P.$("aside.exside")||{}).className;
    // the plan changes: the tag follows
    P.claude.store["weeks/2026-12-14"].plans.US500.bias="short";P.claude.fire();await P.settle();await sleep(1200);await P.settle();const c2=card(P);
    ok(c2&&c2.tag==="↓ Weekly short"&&c2.tagCls==="mxg mxgs"&&c2.price==="5,000.00","plan changed to short (db): the tag reads \""+(c2&&c2.tag)+"\", the price is unchanged");
    P.claude.store["weeks/2026-12-14"].plans.US500.bias="";P.claude.fire();await P.settle();await sleep(1200);await P.settle();const c3=card(P);
    ok(c3&&c3.tag===null,"plan bias cleared: no tag (nothing inferred)");ok(P.errs.length===0,"no page errors")}done(P);
  for(const [a,exp] of [["USOIL","Weekly wait"],["NZDUSD",null],["USDCHF",null],["US30","↓ Weekly short"],["EURUSD","↑ Weekly long"]]){const X=await open({ls:{sfpExSym:a}});const c=card(X);
    ok(c&&c.tag===exp,a+": tag "+JSON.stringify(c&&c.tag)+" (plan: "+JSON.stringify(PLAN[a]===undefined?"no plan":PLAN[a].bias===undefined?"empty plan":PLAN[a].bias)+")");done(X)}
  // the strip
  for(const [a,exp] of [["US500","US500 · LONG"],["XAUUSD","XAUUSD · SHORT"],["USOIL",null],["NZDUSD",null]]){const X=await open({ls:{sfpExSym:a,sfpExSide:""}}),Y=await open({html:BHTML,ls:{sfpExSym:a,sfpExSide:""}});
    const s=X.$("aside.exside.exstrip"),b=X.$("aside.exstrip .mxsb"),sb=(Y.$("aside.exside.exstrip")||{}).outerHTML||"";
    const rest=s?s.outerHTML.replace(/<span class="mxsb[^"]*"[^>]*>[^<]*<\/span>/,""):"";
    ok(!!s&&(exp?b&&b.textContent===exp&&b===s.lastElementChild:!b)&&rest===sb&&!X.$(".mxc"),"strip ("+a+"): "+(exp?"\""+exp+"\" at its foot (text, not a control)":"no bias (plan "+JSON.stringify((PLAN[a]||{}).bias||"none")+")")+"; otherwise = the base's strip; no cards in the strip"+(rest!==sb?" "+firstDiff(sb,rest):""));
    done(X);done(Y)}
  // the range profile = the chart's range table "Suggested SD"
  {const prof=X=>{const t=X.$(".exbox .extbl");if(!t||t.hidden)return"";const r=[...t.children].find(r=>r.firstElementChild&&r.firstElementChild.textContent==="Suggested SD");return r?r.querySelector("b").textContent:""};
    const R=[];for(const [a,tf,ls] of [["EURUSD","m15",{}],["GBPUSD","m5",{}],["AUDUSD","m15",{}],["EURUSD","h1",{}],["US500","m15",{}],["XAUUSD","m15",{}],["EURUSD","m15",{sfpIct:JSON.stringify({tbl:false})}],["EURUSD","m15",{sfpExLay:JSON.stringify({ict:false,zones:true,pos:true})}]]){
      const X=await open({geo:true,ls:Object.assign({sfpExSym:a,sfpExTf:tf},ls)}),p=prof(X),f=X.$("#mxIcP");
      R.push([a+" "+tf+(Object.keys(ls).length?" "+Object.keys(ls)[0]:""),p,f&&!f.hidden?f.querySelector("b").textContent:"",f?f.hidden:null]);done(X)}
    ok(R.every(r=>r[1]===r[2]&&r[3]===!r[1])&&R.filter(r=>r[1]).length>=2&&R.filter(r=>!r[1]).length>=4,"range profile = the range table's Suggested SD, hidden where the chart shows none: "+R.map(r=>r[0]+" → "+(r[1]||"hidden")+(r[1]!==r[2]?" (card: "+r[2]+")":"")).join("; "))}

  }
  if(on("T")){
  console.log("== T: card toggles = menu toggles (same ICTO, same sfpIct), every copy alike");
  B=await open({html:BHTML,ls:{sfpExSym:"EURUSD"}});P=await open({ls:{sfpExSym:"EURUSD"}});await openMenu(B);await openMenu(P);
  const cardBox=k=>P.$('.mxc [data-ictk="'+k+'"]'),menuBox=(X,k)=>X.$('.exlayw [data-ictk="'+k+'"]');
  ok(KEYS.every(k=>cardBox(k)&&menuBox(P,k)&&menuBox(B,k))&&P.$$(".mxc [data-ictk]").length===15&&B.$$(".exlayw [data-ictk]").length===15,"setup: the toolbar ICT menu (ICT settings open) and the Context tab's card are open together; 15 ticks in each, the base menu has the same 15");
  ok(KEYS.every(k=>cardBox(k).checked===menuBox(P,k).checked&&menuBox(P,k).checked===menuBox(B,k).checked)&&P.ls("sfpIct")===B.ls("sfpIct"),"start: every tick alike in the card, the menu and the base's menu");
  const tbad=[];
  for(const k of KEYS){
    const v0=cardBox(k).checked;
    // card → : the base flips the same item in its menu
    cardBox(k).checked=!v0;await P.fire(cardBox(k),"change");menuBox(B,k).checked=!v0;await B.fire(menuBox(B,k),"change");
    if(!(P.ls("sfpIct")===B.ls("sfpIct")&&JSON.parse(P.ls("sfpIct"))[k]===!v0&&menuBox(P,k).checked===!v0&&cardBox(k).checked===!v0))tbad.push(k+" card→ (sfpIct "+P.ls("sfpIct")+" vs base "+B.ls("sfpIct")+", menu tick "+menuBox(P,k).checked+")");
    // menu → back
    menuBox(P,k).checked=v0;await P.fire(menuBox(P,k),"change");menuBox(B,k).checked=v0;await B.fire(menuBox(B,k),"change");
    if(!(P.ls("sfpIct")===B.ls("sfpIct")&&JSON.parse(P.ls("sfpIct"))[k]===v0&&cardBox(k).checked===v0&&menuBox(P,k).checked===v0))tbad.push(k+" menu→ (card tick "+cardBox(k).checked+")");
    if(!KEYS.every(j=>cardBox(j).checked===menuBox(P,j).checked&&menuBox(P,j).checked===menuBox(B,j).checked))tbad.push(k+": another tick out of line")}
  ok(tbad.length===0,"15 items x 2 directions: each change from the card writes the same sfpIct as the base menu's, and the menu's tick follows; each change from the menu brings the card's tick along"+(tbad.length?"; BAD: "+tbad.join(" | "):""));
  {const bad=[];for(const [from,v] of [["card","3"],["menu","1"],["card","4"],["menu","2"]]){const s=from==="card"?P.$(".mxc [data-ictn]"):P.$(".exlayw [data-ictn]");s.value=v;await P.fire(s,"change");
      const bs=B.$(".exlayw [data-ictn]");bs.value=v;await B.fire(bs,"change");
      if(!(P.ls("sfpIct")===B.ls("sfpIct")&&JSON.parse(P.ls("sfpIct")).sdn===+v&&P.$(".mxc [data-ictn]").value===v&&P.$(".exlayw [data-ictn]").value===v))bad.push(from+" "+v)}
    ok(bad.length===0,"SD count 3 / 1 / 4 / 2 from the card and the menu in turn: same sfpIct as the base, both selects alike"+(bad.length?"; BAD: "+bad.join(" "):""))}
  // the card's ICT switch = the menu's ICT Everything switch
  {const sw=X=>JSON.stringify([...X.d.querySelectorAll('[data-exlay="ict"]')].map(b=>b.getAttribute("aria-checked")));
    await P.click('.mxc [data-exlay="ict"]');await B.click('.exlayw [data-exlay="ict"]');
    const a1=P.ls("sfpExLay")===B.ls("sfpExLay")&&JSON.parse(P.ls("sfpExLay")).ict===false&&sw(P)==='["false","false"]';
    await P.click('.exlayw [data-exlay="ict"]');await B.click('.exlayw [data-exlay="ict"]');
    const a2=P.ls("sfpExLay")===B.ls("sfpExLay")&&JSON.parse(P.ls("sfpExLay")).ict===true&&sw(P)==='["true","true"]';
    ok(a1&&a2,"the card's \"Show on the chart\" switch = the menu's ICT Everything switch: off from the card, on from the menu, same sfpExLay as the base, both switches alike ("+P.ls("sfpExLay")+")")}
  // Defaults (menu) re-renders the card from ICTO
  {cardBox("fill").checked=true;await P.fire(cardBox("fill"),"change");menuBox(B,"fill").checked=true;await B.fire(menuBox(B,"fill"),"change");
    await P.click('.exlayw [data-act="exdef"]');await B.click('.exlayw [data-act="exdef"]');
    ok(P.ls("sfpIct")===B.ls("sfpIct")&&KEYS.every(k=>cardBox(k).checked===menuBox(P,k).checked&&menuBox(P,k).checked===menuBox(B,k).checked),"Defaults in the menu: same sfpIct as the base, the card's ticks back to the defaults")}
  ok(P.errs.length+B.errs.length===0,"no page errors");done(P);done(B);
  // the Layers tab and the toolbar menu open together (the Layers tab shows ICT settings while they are open)
  {const X=await open({ls:{sfpExSym:"EURUSD",sfpExRTab:"lay"}});await openMenu(X);
    const L=k=>X.$('.exrpb [data-ictk="'+k+'"]'),M=k=>X.$('.exlayw [data-ictk="'+k+'"]');const bad=[];
    if(!L("sd")||!M("sd"))bad.push("both copies not open");else for(const k of ["sd","cbdr","wo"]){const v=M(k).checked;M(k).checked=!v;await X.fire(M(k),"change");if(L(k).checked!==!v)bad.push(k+" menu→tab");L(k).checked=v;await X.fire(L(k),"change");if(M(k).checked!==v)bad.push(k+" tab→menu")}
    M("dow").checked=false;await X.fire(M("dow"),"change");await X.click('.exrt [data-exrt="ctx"]');
    const ctxOk=X.$('.mxc [data-ictk="dow"]')&&X.$('.mxc [data-ictk="dow"]').checked===false&&JSON.parse(X.ls("sfpIct")).dow===false;
    ok(bad.length===0&&ctxOk&&X.errs.length===0,"Layers tab and toolbar ICT menu open together: a change in either ticks the other (3 items, both ways); back on Context the card shows the same ICTO"+(bad.length?"; BAD: "+bad.join(" "):""));done(X)}

  }
  if(on("G")){
  console.log("== G: chart box (ICT, Zones and drawing SVG) = the base's, state by state");
  const STRIP=h=>h.replace(/\s(fill|stroke|color|stop-color|style|fill-opacity|stroke-opacity|opacity)="[^"]*"/g,"");
  const boxOf=X=>{const b=X.$(".exbox");return b?NBTN(b.innerHTML):""};
  for(const [a,tf] of [["EURUSD","m15"],["US500","m5"]]){
    B=await open({html:BHTML,geo:true,ls:{sfpExSym:a,sfpExTf:tf}});P=await open({geo:true,ls:{sfpExSym:a,sfpExTf:tf}});await openMenu(B);
    const svgN=X=>{const s=X.$(".exbox .exov");return s?s.children.length:0},drw=X=>X.$$(".exbox svg").reduce((n,s)=>n+s.querySelectorAll("*").length,0);
    const steps=[["start",null]].concat(KEYS.map(k=>["flip "+k,{k}]),[["SD count 4",{n:"4"}],["SD count 1",{n:"1"}],["ICT off",{sw:1}],["ICT on",{sw:1}],["Zones off (menu, both)",{zn:1}],["Zones on",{zn:1}]]);
    const bad=[],bytes=[],seen=new Set();let drawn=0;
    for(const [lab,s] of steps){
      if(s&&s.k){const c=P.$('.mxc [data-ictk="'+s.k+'"]'),m=B.$('.exlayw [data-ictk="'+s.k+'"]');c.checked=!c.checked;await P.fire(c,"change");m.checked=!m.checked;await B.fire(m,"change")}
      else if(s&&s.n){const c=P.$(".mxc [data-ictn]"),m=B.$(".exlayw [data-ictn]");c.value=s.n;await P.fire(c,"change");m.value=s.n;await B.fire(m,"change")}
      else if(s&&s.sw){await P.click('.mxc [data-exlay="ict"]');await B.click('.exlayw [data-exlay="ict"]')}
      else if(s&&s.zn){await P.click('.exlayw [data-act="exzn"]');const z=P.$('.exlayw [data-exlay="zones"]');if(z)await P.click(z);await P.click('.exlayw [data-act="exzn"]');
        await B.click('.exlayw [data-act="exzn"]');const zb=B.$('.exlayw [data-exlay="zones"]');if(zb)await B.click(zb);await openMenu(B)}
      await sleep(250);await P.settle();await B.settle();
      const hb=boxOf(B),hp=boxOf(P);if(STRIP(hb)!==STRIP(hp))bad.push(lab+" "+firstDiff(STRIP(hb),STRIP(hp)));if(hb!==hp)bytes.push(lab);
      if(svgN(P)>0)drawn++;seen.add((P.$(".exbox .exov")||{}).innerHTML);if(P.ls("sfpIct")!==B.ls("sfpIct")||P.ls("sfpExLay")!==B.ls("sfpExLay"))bad.push(lab+" storage")}
    const zOk=P.ls("sfpExLay")===B.ls("sfpExLay");
    ok(bad.length===0&&drawn>=steps.length-4&&seen.size>=12&&zOk&&(P.$(".exbox svg.drw")||{children:[]}).children.length>0,a+" "+tf+": "+steps.length+" states made on the card = the same states made in the base's menu: the chart box (ICT SVG, Zones SVG, drawings SVG, range table, corner) identical with colour attributes removed, overlay drawn in "+drawn+" states, "+seen.size+" different overlays ("+svgN(P)+" overlay groups and "+drw(P)+" SVG elements at the end; SVG layers: "+P.$$(".exbox svg").map(s=>(s.getAttribute("class")||"?")+":"+s.querySelectorAll("*").length).join(" ")+")"+(bad.length?"; BAD: "+bad.slice(0,4).join(" | "):""));
    ok(bytes.length===0,a+" "+tf+": and byte for byte, colours included"+(bytes.length?"; differ: "+bytes.join(" "):""));
    ok(P.errs.length+B.errs.length===0,"no page errors"+(P.errs.concat(B.errs).length?" "+P.errs.concat(B.errs).join(" | "):""));done(P);done(B)}

  // wlSvg with its day finding in wlDays: called directly, the base's and the candidate's give the same SVG, zones, list and conditions
  // on every cut-off (each hour from Thu 10 Dec 00:00 to Tue 15 Dec 08:00, so every 17:00 roll and the weekend), long and short
  {const Y=await open({html:BHTML,ls:{sfpExWl2:"1"}}),X=await open({ls:{sfpExWl2:"1"}});const res=[];
    for(const a of ["XAUUSD","US500","EURUSD"]){const R=rowsOf(a,"15m"),dec=prices.SYMS[a][1],t0=Date.UTC(2026,11,10)/1000,t1=Date.UTC(2026,11,15,8)/1000;
      const src="(function(){const R="+JSON.stringify(R)+",out=[];for(let cut="+t0+";cut<="+t1+";cut+=3600)for(const bias of [\"long\",\"short\"]){const b=R.filter(r=>r[0]<=cut).map(r=>({time:r[0],open:r[1],high:r[2],low:r[3],close:r[4]}));"+
        "const C={W:1000,H:640,bars:b,sym:\""+a+"\",tfSec:900,dec:"+dec+",X:t=>+((t-b[0].time)/900*2).toFixed(3),Y:p=>+(320-(p-b[b.length-1].close)/b[b.length-1].close*20000).toFixed(3)};"+
        "const s=wlSvg(C,bias);out.push(s+\"\\u0001\"+JSON.stringify(C.zones)+\"\\u0001\"+C.wl+\"\\u0001\"+JSON.stringify(C.cond||null))}return JSON.stringify(out)})()";
      const ob=JSON.parse(Y.ev(src)),oc=JSON.parse(X.ev(src));const pdh=new Set(oc.map(x=>(/PDH buy-stop raid ([\d.]+)/.exec(x)||[])[1]).filter(Boolean)),pdl=new Set(oc.map(x=>(/PDL sell-stop raid ([\d.]+)/.exec(x)||[])[1]).filter(Boolean));
      res.push([a,ob.length,ob.filter((x,i)=>x!==oc[i]).length,pdh.size,pdl.size])}
    ok(res.every(r=>r[1]>200&&r[2]===0&&r[3]>=4&&r[4]>=4)&&X.errs.length+Y.errs.length===0,"wlSvg called directly ("+res.map(r=>r[0]+": "+r[1]+" calls, "+r[2]+" differ, "+r[3]+" PDH / "+r[4]+" PDL levels").join("; ")+"): SVG, zones, Where to look list and conditions = the base's");done(X);done(Y)}
  // with every zone drawn ("All zones" on), live and in Replay: the chart box and the Zones list = the base's byte for byte
  {const bad=[],seen=[];const pick=async(X,t)=>{X.ev("(exRp('pick'),1)");(X.w.__clk||[]).filter(([el])=>el&&el.closest&&el.closest(".exbox")).forEach(([,f])=>f({time:t}));await sleep(300);await X.settle()};
    for(const [a,tf,rp] of [["XAUUSD","m15"],["XAUUSD","m5"],["US500","m15"],["EURUSD","m5"],["US30","m15"],["US500","m15",Date.UTC(2026,11,14,3)/1000],["XAUUSD","m15",Date.UTC(2026,11,11,10)/1000],["XAUUSD","m15",Date.UTC(2026,11,14,16,45)/1000]]){
      const ls={sfpExSym:a,sfpExTf:tf,sfpExWl2:"1"},Y=await open({html:BHTML,geo:true,ls}),X=await open({geo:true,ls});if(rp){await pick(Y,rp);await pick(X,rp)}
      const hb=Y.$(".exbox").innerHTML,hc=NBTN(X.$(".exbox").innerHTML),zb=(Y.$("#exZones")||{}).innerHTML,zc=(X.$("#exZones")||{}).innerHTML,lab=a+" "+tf+(rp?" Replay "+new Date(rp*1000).toISOString().slice(5,16):"");
      if(hb!==hc)bad.push(lab+" box "+firstDiff(hb,hc));if(zb!==zc)bad.push(lab+" Zones list");if(!/(PDH buy-stop|PDL sell-stop) raid/.test(hc))bad.push(lab+" no PDH / PDL line");
      if(X.errs.length||Y.errs.length)bad.push(lab+" errors "+X.errs.concat(Y.errs).join(";"));seen.push(lab+" ("+X.$$(".exbox .exov text").length+" labels)");done(X);done(Y)}
    ok(bad.length===0,"All zones on: the chart box (Zones SVG with every line and label, ICT, corner) and the Zones list = the base's byte for byte: "+seen.join(", ")+(bad.length?"; BAD: "+bad.join(" | "):""))}

  }
  if(on("R")){
  console.log("== R: the rest renders as the base");
  {const bad=[];const M12C=/<details class="mxc"[^>]*>[\s\S]*?<\/details>/g;
    for(const [lab,ls] of [["Drawings US500",{sfpExSym:"US500",sfpExRTab:"drw"}],["Layers US500",{sfpExSym:"US500",sfpExRTab:"lay"}],["Drawings EURUSD",{sfpExSym:"EURUSD",sfpExRTab:"drw"}],["Layers EURUSD 5m",{sfpExSym:"EURUSD",sfpExRTab:"lay",sfpExTf:"m5"}],
        ["Context US500 (cards cut)",{sfpExSym:"US500"}],["Context XAUUSD 1H, left and bottom collapsed (cards cut)",{sfpExSym:"XAUUSD",sfpExTf:"h1",sfpExL:"1",sfpExB:"1"}]]){
      const X=await open({ls}),Y=await open({html:BHTML,ls});const m13=/<details class="mxc" data-exsec="tf"/.test(X.$("#main").innerHTML),a=m13?Y.$("#main").innerHTML.replace(/<details data-exsec="(ses|ba)"[^>]*>[\s\S]*?<\/details>/g,""):Y.$("#main").innerHTML,b=NBTN(X.$("#main").innerHTML).replace(M12C,"");/* M13: the Session rules / Be active blocks became cards (m13_sessions_focus.js checks them) */
      if(a!==b)bad.push(lab+" "+firstDiff(a,b));if(X.errs.length||Y.errs.length)bad.push(lab+" errors "+X.errs.concat(Y.errs).join(";"));done(X);done(Y)}
    ok(bad.length===0,"6 pages: the main page (toolbar, chart, Drawings tab, Layers tab, Context tab below the cards) = the base's byte for byte once the two cards are cut"+(bad.length?"; BAD: "+bad.join(" | "):""))}
  {const X=await open({ls:{sfpExSym:"US500"}});const k=X.$$("#exrpb > *").slice(0,3).map(e=>e.tagName+"."+e.className+"["+(e.dataset.exsec||"")+"]");
    ok(k[0]==="DETAILS.mxc[mc]"&&k[1]==="DETAILS.mxc[ict]"&&k[2]&&/\[ses\]$/.test(k[2]),"Context tab order: Market Context, ICT Everything, then the existing Session rules card: "+k.join(", "));
    ok(X.ls("sfpExCards")===null&&X.$('.mxc[data-exsec="mc"]').open&&X.$('.mxc[data-exsec="ict"]').open,"first launch: both cards open, nothing written (sfpExCards "+X.ls("sfpExCards")+")");
    const tog=async(k,v)=>{const e=X.$('.mxc[data-exsec="'+k+'"]');e.open=v;e.dispatchEvent(new X.w.Event("toggle"));await X.settle()},st=Y=>[Y.$('.mxc[data-exsec="mc"]').open,Y.$('.mxc[data-exsec="ict"]').open].join("/");
    await tog("mc",false);const v1=X.ls("sfpExCards");await X.click('.exrt [data-exrt="drw"]');await X.click('.exrt [data-exrt="ctx"]');const s1=st(X);X.ev("(render(),1)");await X.settle();const s1b=st(X);
    ok(v1==='{"mc":false,"ict":true}'&&s1==="false/true"&&s1b==="false/true","Market Context closed: sfpExCards "+v1+"; still closed after a tab switch and a re-render ("+s1+", "+s1b+")");
    const Y1=await open({ls:{sfpExSym:"EURUSD",sfpExCards:v1}});const r1=st(Y1);done(Y1);
    await tog("ict",false);await tog("mc",true);const v2=X.ls("sfpExCards");const Y2=await open({ls:{sfpExSym:"US500",sfpExCards:v2}});const r2=st(Y2);
    const tg2=async(Y,k,v)=>{const e=Y.$('.mxc[data-exsec="'+k+'"]');e.open=v;e.dispatchEvent(new Y.w.Event("toggle"));await Y.settle()};await tg2(Y2,"ict",true);const v3=Y2.ls("sfpExCards");done(Y2);
    const Y3=await open({ls:{sfpExSym:"US500",sfpExCards:"x{"}});const r3=st(Y3),e3=Y3.errs.length;done(Y3);
    ok(r1==="false/true"&&v2==='{"mc":true,"ict":false}'&&r2==="true/false"&&v3==='{"mc":true,"ict":true}'&&r3==="true/true"&&e3===0,"remembered across launches: reload with "+v1+" → "+r1+"; ICT closed, Market Context opened → "+v2+", reload → "+r2+"; opened again → "+v3+"; a broken value → both open, no error");
    done(X)}
  }
  ok(ALLERR.length===0,"0 page errors across all pages"+(ALLERR.length?": "+ALLERR.slice(0,5).join(" | "):""));
  console.log((fails?"FAIL":"PASS")+": "+(n-fails)+"/"+n+" passed");process.exit(fails?1:0);
})().catch(e=>{console.error(e);process.exit(1)});

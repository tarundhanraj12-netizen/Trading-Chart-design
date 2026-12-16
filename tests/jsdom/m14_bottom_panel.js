// m14_bottom_panel.js <candidate.html> <base.html>: M14 checks (F0 §5 row M14, F7). Base = main after PR 9 (2e8f3642...), commit 3a755bd.
//  S  source: one M14 CSS block, every rule rooted at .exw2 .exbp (or .exw2.exbc .exbp), tokens only; the only new storage key is sfpExBt
//  D  the tabs against the fixture data: Positions (open positions, empty state), Trades (this week, newest first), this week R and $ (with
//     the R x risk fallback for a trade with no $), Journal (review / notes), Plan (this week per asset, chart asset first), News (this week,
//     medium / high, USD + the asset currencies)
//  C  collapse: the M6 chevron still collapses to the tab bar; a tab click while collapsed expands it; tab and state kept across reload
//  N  the Journal / Week / Calendar buttons open those tabs
//  R  the page outside the bottom panel = the base byte for byte; 0 page errors
"use strict";
const fs=require("fs"),path=require("path");
const {JSDOM,VirtualConsole}=require("jsdom");
const prices=require("./prices.js");
const [APP,BASE]=process.argv.slice(2);
if(!APP||!BASE){console.error("usage: node m14_bottom_panel.js <candidate.html> <base.html>");process.exit(2)}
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

const on=x=>!process.env.M13_ONLY||process.env.M13_ONLY.includes(x);
// Inter advance widths from the embedded WOFF2 files (hmtx + cmap; WOFF2 = brotli, which Node has)
let n=0,fails=0;const ALLERR=[];const ok=(c,m)=>{n++;if(!c)fails++;console.log((c?"ok   ":"FAIL ")+m)};
const done=X=>{ALLERR.push(...X.errs);X.close()};
const rows=X=>X.$$(".exbp .ebb .ebtb tbody tr").map(r=>[...r.cells].map(c=>c.textContent.trim()));
(async()=>{
  console.log("== S: source");
  const blk=(HTML.match(/\/\* MARKET DESK M14[\s\S]*?\/\* END MARKET DESK M14 \*\//g)||[]);
  const rules=blk.length===1?blk[0].replace(/\/\*[\s\S]*?\*\//g,"").split("}").map(r=>r.trim()).filter(Boolean):[];
  const badRoot=rules.filter(r=>r.split("{")[0].split(",").some(s=>!/^\.exw2(\.exbc)? \.exbp\b/.test(s.trim())));
  const hex=rules.filter(r=>/#[0-9a-f]{3,8}\b|rgba?\(/i.test(r.split("{")[1]||""));
  const keysB=new Set(BHTML.match(/"sfp[A-Za-z]+"/g)),keysN=[...new Set(HTML.match(/"sfp[A-Za-z]+"/g))].filter(k=>!keysB.has(k));
  ok(blk.length===1&&rules.length>20&&!badRoot.length&&!hex.length,"one M14 CSS block, "+rules.length+" rules, all rooted at .exw2 .exbp, tokens only"+(badRoot.length?"; BAD root: "+badRoot.slice(0,3).join(" | "):"")+(hex.length?"; colour literal: "+hex[0]:""));
  ok(keysN.join()==='"sfpExBt"',"the only new storage key: "+keysN.join());

  console.log("== D: tabs against the data");
  const X=await open({});
  const tabs=X.$$(".exbp .ebt button").map(b=>b.textContent+(b.getAttribute("aria-selected")==="true"?"*":""));
  ok(tabs.join("|")==="Positions1*|Trades2|Journal|Plan|News","tab bar: "+tabs.join(" | ")+" (Positions selected by default, counts beside Positions and Trades)");
  const sum=X.$(".exbp .ebs").textContent.replace(/\s+/g," ");
  ok(sum==="This week +1.50R+$375","this week from the journal (t3 −0.5R −$125, t4 +2R +$500): "+sum);
  const pr=rows(X)[0]||[];
  ok(rows(X).length===1&&pr[0]==="US100"&&pr[1]==="Long"&&/^\d+\.\d\d lots$/.test(pr[2])&&pr[3]==="20990.00"&&pr[4]==="20950.00"&&pr[5]==="21070.00"&&/^[+−]\d+\.\d\dR$/.test(pr[6])&&pr[7]==="Open","Positions: the fixture's open US100 long: "+JSON.stringify(pr));
  await X.click('.exbp [data-exbt="trd"]');
  const tr=rows(X);
  ok(JSON.stringify(tr)===JSON.stringify([["Tue 15","02:10","XAUUSD","Short","2655","2662","2641","+2.00R","+$500","London sweep"],["Mon 14","10:05","US100","Long","20980","20940","20960","−0.50R","−$125","Early entry"]])&&X.ls("sfpExBt")==="trd","Trades: this week's 2 journal trades, newest first; last week's t1 / t2 left out; tab stored");
  await X.click('.exbp [data-exbt="jnl"]');
  const jt=X.$(".exbp .ebb").textContent;
  ok(/No review written for this week yet/.test(jt)&&rows(X).map(r=>r.join("/")).join(",")==="Tue 15/XAUUSD/London sweep,Mon 14/US100/Early entry","Journal: no review this week (said so), this week's trade notes listed");
  done(X);
  const X2=await open({ls:{sfpExSym:"XAUUSD",sfpExBt:"pln"}});
  const pl=rows(X2),sym="XAUUSD",P=FIX.db["weeks/2026-12-14"].plans,fr=a=>pl.find(r=>r[0].replace("★ ","")===a)||[];
  const want=FIX.db["settings/app"].assets.filter(a=>P[a]&&(P[a].bias||P[a].plan||P[a].star||P[a].wprof)).sort((a,b)=>a===sym?-1:b===sym?1:0);
  ok(pl.map(r=>r[0].replace("★ ","")).join()===want.join()&&X2.$(".exbp .ebtb tbody tr.on").cells[0].textContent===sym&&fr("US100")[0]==="★ US100"&&fr("US100")[1]==="Long"&&fr("US100")[3]==="Low formed"&&fr("US30")[2]==="Disagrees"&&fr("XAUUSD")[3]==="High formed","Plan: "+pl.length+" assets with a plan this week, the chart's (XAUUSD) first and marked; bias, daily, profile read from the Week tab");
  done(X2);
  const Y=await open({ls:{sfpExSym:"EURUSD",sfpExBt:"nws"}});
  const nw=rows(Y),cur=new Set(["USD","EUR"]);
  const exp=FIX.calendar.map(l=>l.split(",")).filter(c=>c[0]>="2026-12-14"&&c[0]<="2026-12-18"&&(c[3]==="High"||c[3]==="Medium")&&cur.has(c[2])).sort((a,b)=>a[0]+a[1]<b[0]+b[1]?-1:1);
  ok(nw.length===exp.length&&exp.length>0&&nw.every((r,i)=>r[1]===exp[i][1]&&r[2]===exp[i][2]&&r[4]===exp[i][4])&&Y.$$(".exbp .ebtb tbody tr.on").every(r=>/today/.test(r.textContent)),"News (EURUSD): "+nw.length+" medium / high USD + EUR releases this week, in time order, today's marked");
  done(Y);
  const Z=await open({mutDb:s=>{delete s["positions/p1"];s["trades/t5"]={date:"2026-12-15",week:"2026-12-14",asset:"EURUSD",side:"long",time:"08:00",entry:"1.08",stop:"1.07",exit:"1.09",r:"1",usd:"",note:""}}});
  ok(/No open positions/.test(Z.$(".exbp .ebb").textContent)&&Z.$(".exbp .ebe svg")&&Z.$(".exbp .ebs").textContent.replace(/\s+/g," ")==="This week +2.50R+$625","no positions: the icon and 'No open positions'; a trade with R and no $ counts R × the risk in $ (1R × $250)");
  done(Z);

  console.log("== C: collapse");
  const C=await open({ls:{sfpExB:"1",sfpExBt:"pln"}});
  const c0=!C.$(".exbp .ebb")&&!!C.$(".exbp .ebh")&&C.$(".exw2").classList.contains("exbc");
  await C.click('.exbp [data-exbt="trd"]');
  const c1=!!C.$(".exbp .ebb")&&!C.$(".exw2").classList.contains("exbc")&&C.ls("sfpExB")===""&&C.ls("sfpExBt")==="trd";
  await C.click(".exbp .exbx");const c2=!C.$(".exbp .ebb")&&C.ls("sfpExB")==="1";done(C);
  const C2=await open({ls:{sfpExB:"1",sfpExBt:"trd"}});const c3=!C2.$(".exbp .ebb")&&C2.$('.exbp [data-exbt="trd"]').getAttribute("aria-selected")==="true";done(C2);
  ok(c0&&c1&&c2&&c3,"collapsed: tab bar only; a tab click expands it and stores the tab; the chevron collapses again; both kept across reload");

  console.log("== N: buttons");
  const nav=[];for(const [t,v] of [["jnl","week"],["pln","plan"],["nws","cal"]]){const N=await open({ls:{sfpExBt:t}});await N.click(".exbp .ebgo");const sv=N.ls("sfpView");ok(sv===v&&!N.$(".exbp"),"the "+t+" button opens "+v+" ("+sv+")");done(N)}

  console.log("== R: the rest renders as the base");
  const bad=[];const CUT=/(<section class="exbp" aria-label="Bottom panel">)[\s\S]*?(<button type="button" class="exbx")/;
  for(const [lab,ls] of [["US100",{}],["XAUUSD 1H, left and bottom collapsed",{sfpExSym:"XAUUSD",sfpExTf:"h1",sfpExL:"1",sfpExB:"1"}],["Drawings",{sfpExRTab:"drw"}],["right panel collapsed",{sfpExSide:"0"}],["Week tab",{sfpView:"plan"}]]){
    const A=await open({ls,view:ls.sfpView}),B=await open({html:BHTML,ls,view:ls.sfpView});const a=B.$("#main").innerHTML,b=A.$("#main").innerHTML.replace(CUT,"$1$2");
    if(a!==b){let i=0;while(a[i]===b[i])i++;bad.push(lab+" @"+i+": "+a.slice(i-40,i+60)+" ≠ "+b.slice(i-40,i+60))}done(A);done(B)}
  ok(bad.length===0,"5 pages: the main page outside the bottom panel = the base's byte for byte"+(bad.length?"; BAD: "+bad.join(" | "):""));
  ok(ALLERR.length===0,"0 page errors across all pages"+(ALLERR.length?": "+ALLERR.slice(0,5).join(" | "):""));
  console.log((fails?"FAIL":"PASS")+": "+(n-fails)+"/"+n+" passed");process.exit(fails?1:0);
})().catch(e=>{console.error(e);process.exit(1)});

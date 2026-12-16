// m13_sessions_focus.js <candidate.html> <base.html>: M13 checks (F0 §5 row M13). Base = the M12 build on week-match (65399da1...), commit 6e5827f.
//  S  source: one M13 CSS block, tokens only, right-panel rules rooted at .exw2 .exrpn and MARKETS rules at .mkl .mkr; every class M13 adds
//     is absent from the base; the session-rule, Be active and watchlist functions byte-identical to the base; execHtml = the base's with only
//     the Session rules / Be active lines replaced; no new localStorage key
//  M  MARKETS rows (Chart tab left column): icon | name + bias arrow | price | % as separate grid cells, min-width:0 each, the name clipped with an
//     ellipsis, the computed font sizes = the base's, the left column's HTML = the base's byte for byte; width budget at the 212 px column from the
//     embedded Inter fonts (app/fonts): the name + arrow fit beside the price and % columns for every row's own text
//  D  Sessions card: the rule rows (icon, label, detail), the header and legend text = the base panel's, for 6 assets on 4 dates (Mon, Tue, Thu,
//     Saturday); the highlighted session = the app's exSugg on the base panel's rows (New York when a rule hits)
//  F  Today's Focus = today's column of the base's Be active grid (asset head and today's cell, byte for byte), the chart's asset first; a note when
//     the chart's asset is not starred; the weekend line; Be active this week = the base's grid byte for byte, in a card closed at first
//  C  cards' open / closed state in "sfpExCards" (M12's key): first launch defaults (ses / tf open, ba closed), nothing written; toggles kept across
//     re-render and reload; M12's own writes unchanged; a broken value -> defaults
//  P  Replay: the rows stay today's, a line says so while Replay is on, gone after Replay stops
//  R  the page outside the Context tab's cards = the base's byte for byte; 0 page errors
"use strict";
const fs=require("fs"),path=require("path");
const {JSDOM,VirtualConsole}=require("jsdom");
const prices=require("./prices.js");
const [APP,BASE]=process.argv.slice(2);
if(!APP||!BASE){console.error("usage: node m13_sessions_focus.js <candidate.html> <base.html>");process.exit(2)}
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
function fontW(file){const zlib=require("zlib"),b=fs.readFileSync(file);let o=48;const nT=b.readUInt16BE(12);
  const TG=["cmap","head","hhea","hmtx","maxp","name","OS/2","post","cvt ","fpgm","glyf","loca","prep","CFF ","VORG","EBDT","EBLC","gasp","hdmx","kern","LTSH","PCLT","VDMX","vhea","vmtx","BASE","GDEF","GPOS","GSUB","EBSC","JSTF","MATH","CBDT","CBLC","COLR","CPAL","SVG ","sbix","acnt","avar","bdat","bloc","bsln","cvar","fdsc","feat","fmtx","fvar","gvar","hsty","just","lcar","mort","morx","opbd","prop","trak","Zapf","Silf","Glat","Gloc","Feat","Sill"];
  const u=()=>{let v=0;for(let i=0;i<5;i++){const c=b[o++];v=(v<<7)|(c&127);if(!(c&128))return v}};const L=[];
  for(let i=0;i<nT;i++){const f=b[o++];let tag;if((f&63)===63){tag=b.toString("latin1",o,o+4);o+=4}else tag=TG[f&63];const tv=(f>>6)&3,len=u();let tl=len;if((tag==="glyf"||tag==="loca")?tv===0:tv!==0)tl=u();L.push({tag,tl,tv})}
  const data=zlib.brotliDecompressSync(b.slice(o,o+b.readUInt32BE(20)));let p=0;const t={};for(const x of L){t[x.tag]={d:data.slice(p,p+x.tl),tv:x.tv};p+=x.tl}
  if(t.hmtx.tv!==0)throw new Error("hmtx transformed");const upm=t.head.d.readUInt16BE(18),nh=t.hhea.d.readUInt16BE(34),hm=t.hmtx.d,adv=g=>hm.readUInt16BE(4*Math.min(g,nh-1));
  const c=t.cmap.d,map=new Map();for(let i=0;i<c.readUInt16BE(2);i++){const off=c.readUInt32BE(4+8*i+4);if(c.readUInt16BE(off)!==4)continue;const sc=c.readUInt16BE(off+6)/2,E=off+14,S=E+2*sc+2,D=S+2*sc,R=D+2*sc;
    for(let k=0;k<sc;k++){const e=c.readUInt16BE(E+2*k),s=c.readUInt16BE(S+2*k),dd=c.readInt16BE(D+2*k),r=c.readUInt16BE(R+2*k);for(let ch=s;ch<=e&&ch!==0xFFFF;ch++){let g;if(!r)g=(ch+dd)&65535;else{const gi=c.readUInt16BE(R+2*k+r+2*(ch-s));g=gi?(gi+dd)&65535:0}if(!map.has(ch))map.set(ch,g)}}}
  const aw=ch=>adv(map.get(ch.codePointAt(0))||0)/upm,dig=Math.max(..."0123456789".split("").map(aw));
  // tabular figures (the row sets font-variant-numeric:tabular-nums): every digit as wide as the widest digit
  return (txt,px,ls)=>[...txt].reduce((s,ch)=>s+(/\d/.test(ch)?dig:aw(ch))*px+(ls||0),0)}
let fails=0,n=0;const ok=(c,m)=>{n++;if(c)console.log("  ok  ",m);else{fails++;console.log("  FAIL",m)}};
const firstDiff=(a,b)=>{let i=0;while(i<a.length&&i<b.length&&a[i]===b[i])i++;return "at "+i+": "+JSON.stringify(a.slice(Math.max(0,i-60),i+80))+" vs "+JSON.stringify(b.slice(Math.max(0,i-60),i+80))};
const fnSrc=(h,name)=>{let i=h.indexOf("function "+name+"(");if(i<0)i=h.indexOf("const "+name+"=");if(i<0)return null;let j=h.indexOf("\n",i);while(j>=0&&/^\s/.test(h[j+1]))j=h.indexOf("\n",j+1);return h.slice(i,j<0?undefined:j)};
const ALLERR=[];const done=X=>{ALLERR.push(...X.errs);X.close()};
const DATES=[["Tue 15 Dec 08:10",Date.parse("2026-12-15T13:10:00Z")],["Mon 14 Dec 03:00",Date.parse("2026-12-14T08:00:00Z")],["Thu 17 Dec 09:00",Date.parse("2026-12-17T14:00:00Z")],["Sat 19 Dec 10:00",Date.parse("2026-12-19T15:00:00Z")]];
const ASSETS=["US100","EURUSD","XAUUSD","US500","US30","USOIL"];
const M13CARDS=/<details class="mxc" data-exsec="(ses|tf|ba)"[^>]*>[\s\S]*?<\/details>/g;
// the base panel's Session rules rows / header / legend, and the candidate's Sessions card
const baseSes=X=>{const e=X.$('#exrpb details[data-exsec="ses"]');if(!e)return null;const r=e.querySelector(".exrules");if(!r)return{rows:null,note:(e.querySelector("p")||{}).textContent};
  const ms=[...r.children].filter(x=>x.classList.contains("m"));return{rows:[...r.querySelectorAll(".exr")].map(x=>[x.children[0].className,x.children[0].textContent,x.children[1].textContent,x.children[2].textContent]),head:ms[0].textContent,leg:ms[1].textContent}};
const candSes=X=>{const e=X.$('#exrpb details.mxc[data-exsec="ses"]');if(!e)return null;if(!e.querySelector(".mzl"))return{rows:null,note:(e.querySelector(".mzk")||{}).textContent};
  return{rows:[...e.querySelectorAll(".mzr")].map(x=>[x.children[0].className,x.children[0].textContent,x.querySelector("span").textContent,x.querySelector("small").textContent]),head:e.querySelector(".mzhl").textContent,leg:e.querySelector(".mzk").textContent,
    on:[...e.querySelectorAll(".mzw")].map(w=>w.classList.contains("on")?w.querySelector("b").textContent:"").filter(Boolean),sym:(e.querySelector(".mzsy")||{}).textContent}};
// today's column of the base's Be active grid: [asset head HTML, today's cell HTML, out?] per starred asset, the chart's asset first
const baseToday=(X,sym)=>{const g=X.$('#exrpb details[data-exsec="ba"] > section .bag');if(!g)return{none:(X.$('#exrpb details[data-exsec="ba"] > section p')||{}).innerHTML};const rows=[];let nm=null;
  for(const el of g.children){if(el.classList.contains("ban"))nm=el;else if(nm&&el.classList.contains("bc")&&el.classList.contains("td")){rows.push([nm.innerHTML,el.innerHTML,el.classList.contains("out"),nm.querySelector("b").textContent]);nm=null}}
  const mine=rows.filter(r=>r[3]===sym);return{rows:mine.concat(rows.filter(r=>r[3]!==sym)),mine:mine.length>0}};
const candToday=X=>[...X.$$('#exrpb details.mxc[data-exsec="tf"] .mzf')].map(f=>[f.querySelector(".mzfa").innerHTML,f.querySelector(".mzfc").innerHTML,f.classList.contains("mzo")]);

(async()=>{
  if(on("S")){
  console.log("== S: source");
  const ci=HTML.indexOf("/* MARKET DESK M13:"),cj=HTML.indexOf("/* END MARKET DESK M13 */"),css=ci>0&&cj>ci?HTML.slice(ci,cj).replace(/\/\*[\s\S]*?\*\//g,""):"";
  const sels=[...css.matchAll(/([^{}]+)\{/g)].map(m=>m[1].trim());
  ok(HTML.split("/* END MARKET DESK M13 */").length===2&&!BHTML.includes("MARKET DESK M13")&&sels.length>=40&&!/#[0-9a-fA-F]{3,8}\b|rgba?\(|hsla?\(/.test(css),"one M13 CSS block ("+sels.length+" rules), no colour literals (tokens only)");
  ok(sels.every(s=>s.split(",").every(x=>/^\.exw2 \.exrpn(?![\w-])/.test(x.trim())||/^\.mkl \.mkr(?![\w-])/.test(x.trim())||/^\.side \.mkl$/.test(x.trim())||/^\.side \.mdlc:has\(\.mkc\)(::-webkit-scrollbar)?$/.test(x.trim()))),"every M13 rule rooted at the right panel (.exw2 .exrpn), the MARKETS rows (.mkl .mkr), the MARKETS list padding (.side .mkl) or the Chart tab's left column scrollbar (.side .mdlc:has(.mkc))");
  const ji=HTML.indexOf("/* MARKET DESK M13 (F0"),jj=HTML.indexOf("setInterval(exSfLive,1000);"),js=ji>0&&jj>ji?HTML.slice(ji,jj):"";
  {const C=new Set();for(const s of sels)for(const c of s.matchAll(/\.(-?[_a-zA-Z][\w-]*)/g))C.add(c[1]);for(const m of js.matchAll(/class="([^"']*)/g))for(const c of m[1].split(/\s+/))if(c)C.add(c);
    const inBase=c=>new RegExp("(?<![\\w-])"+c+"(?![\\w-])").test(BHTML.replace(/base64,[A-Za-z0-9+/=]+/g,""));const nw=[...C].filter(c=>/^mz/.test(c)),old=[...C].filter(c=>!/^mz/.test(c));
    ok(nw.length>=12&&nw.every(c=>!inBase(c)),"every class M13 adds is absent from the base ("+nw.length+": "+nw.sort().join(" ")+")");
    ok(old.every(inBase),"classes M13 reuses are the base's own: "+old.sort().join(" "))}
  {const PROT=["exRules","exRulesFor","exSugg","beActive","slActiveHtml","ecNear","exData","mdWlRow","mdWlCard","mdWlStrip","mdWlLive","mdWlFill","exMcHtml","exIcHtml","exMcBody","exRpHtml","exRsHtml","mxChev","exCtxLive"];
    const bad=PROT.filter(f=>{const a=fnSrc(BHTML,f),b=fnSrc(HTML,f);return!a||a!==b});ok(bad.length===0,PROT.length+" functions byte-identical to the base ("+PROT.join(", ")+")"+(bad.length?"; differ: "+bad.join(" "):""))}
  {const a=fnSrc(BHTML,"execHtml"),b=fnSrc(HTML,"execHtml"),i=a.indexOf("    sd='<details data-exsec=\"ses\""),e="'<section class=\"bact slact ba2 exba\"')+'</details>'+\n",j=a.indexOf(e,i)+e.length;
    const exp=a.slice(0,i)+"    const ba=slActiveHtml(wk);/* MARKET DESK M13: Sessions card (the rules below, same rows), Today's Focus (today's column of this Be active grid), Be active this week (this grid, unchanged) */\n    sd=exSsHtml(cur)+exTfHtml(ba)+exBaHtml(ba)+\n"+a.slice(j);
    ok(i>0&&j>i&&b===exp,"execHtml = the base's with only the Session rules and Be active this week lines replaced by the three cards (cur.R and slActiveHtml(wk) as before)")}
  {const keys=h=>new Set([...h.matchAll(/localStorage\.(?:set|get)Item\("([^"]+)"/g)].map(m=>m[1]));const kb=keys(BHTML),kc=keys(HTML);
    ok([...kc].every(k=>kb.has(k))&&kc.size===kb.size,"no new localStorage key (the cards' state stays in M12's \"sfpExCards\")")}
  ok(/sd=exSsHtml\(cur\)/.test(HTML)&&/R\.map\(r=>'<div class="mzr"><i class="'\+r\[0\]\+'">'\+EXSR\(r\)/.test(js)&&/ny=!!\(R&&cur\.g&&cur\.g\.ny\)/.test(js)&&!/exRules\(|exRulesFor\(|DK\.data|EC\.news/.test(js),"the cards compute nothing: rows from cur.R, the session from cur.g (exSugg), Today's Focus from slActiveHtml's HTML (no exRules / price / news reads)");
  }
  if(on("M")){
  console.log("== M: MARKETS rows");
  const X=await open({}),Y=await open({html:BHTML});
  // the watchlist prices the other assets in the background (mdWlFill): wait until both pages have priced every row they can, then compare
  const fill=async Z=>{const t0=Date.now();while(Date.now()-t0<40000&&Z.$$("#side .mkp.na").length)await sleep(500);await Z.settle()};await fill(X);await fill(Y);
  const rowsC=X.$$("#side .mkl .mkr"),rowsB=Y.$$("#side .mkl .mkr"),cs=(W,e)=>W.w.getComputedStyle(e);
  ok(rowsC.length>=11&&rowsC.length===rowsB.length&&X.$("#side").innerHTML===Y.$("#side").innerHTML,"left column HTML = the base's byte for byte ("+rowsC.length+" MARKETS rows); the fix is CSS only"+(X.$("#side").innerHTML===Y.$("#side").innerHTML?"":"; "+firstDiff(X.$("#side").innerHTML,Y.$("#side").innerHTML)));
  const bad=[];rowsC.forEach((r,i)=>{const k=[...r.children],cl=k.map(e=>e.className.baseVal!=null?"svg":e.className.split(" ")[0]);
    if(k.length!==4||cl.slice(1).join()!=="mkn,mkp,mkq")bad.push(r.dataset.mk+" children "+cl.join());const s=cs(X,r);
    if(s.display!=="grid")bad.push(r.dataset.mk+" display "+s.display);
    for(const c of k.slice(1)){const z=cs(X,c),zb=cs(Y,rowsB[i].querySelector("."+c.className.split(" ")[0]));if(c.className.split(" ")[0]!=="mkn"&&z.minWidth!=="0px"&&z.minWidth!=="0")bad.push(r.dataset.mk+" ."+c.className+" min-width "+z.minWidth);if(z.fontSize!==zb.fontSize||!z.fontSize)bad.push(r.dataset.mk+" ."+c.className+" font "+zb.fontSize+" -> "+z.fontSize)}
    const nm=cs(X,k[1]),pm=cs(X,k[2]);if(nm.overflow==="hidden"||nm.textOverflow==="ellipsis")bad.push(r.dataset.mk+" name clipped "+nm.overflow+"/"+nm.textOverflow);if(pm.overflow!=="hidden"||pm.textOverflow!=="ellipsis"||pm.whiteSpace!=="nowrap")bad.push(r.dataset.mk+" price overflow "+pm.overflow+"/"+pm.textOverflow+"/"+pm.whiteSpace)});
  const f=s=>cs(X,rowsC[0].querySelector(s)).fontSize;
  ok(bad.length===0,"every row: icon | .mkn | .mkp | .mkq as separate grid cells, price and % min-width:0, the name never clipped (its own max-content column), a too-long price clipped with an ellipsis, font sizes = the base's (name "+f(".mkn")+", price "+f(".mkp")+", % "+f(".mkq")+")"+(bad.length?"; BAD: "+bad.join(" | "):""));
  const gt=cs(X,rowsC[0]).gridTemplateColumns.replace(/\s+/g," "),pd=cs(X,rowsC[0]).paddingLeft;
  ok(/^auto max-content minmax\(0(px)?,? ?1fr\) auto$/.test(gt)&&cs(X,rowsC[0]).fontVariantNumeric!=="normal","row columns: "+gt+" (the name takes its full width first, the % its own width, the price what is left, right-aligned); padding "+pd+"; tabular figures");
  // width budget at the 212 px column: the card is 212 px with a 1 px border, the list pads 2 px, the row 2 px, the icon is 16 px, 3 gaps of 2 px
  const FD=path.join(__dirname,"..","..","app","fonts")/* the Inter files embedded in the app (repo copy) */,W6=fontW(path.join(FD,"Inter-SemiBold.woff2")),W4=fontW(path.join(FD,"Inter-Regular.woff2")),W5=fontW(path.join(FD,"Inter-Medium.woff2"));
  const inner=212-2-4-4,out=[];let worst=1e9;
  for(const r of rowsC){const nmT=r.querySelector(".mkn").firstChild.textContent,arr=r.querySelector(".mkb"),pT=r.querySelector(".mkp").textContent,qT=r.querySelector(".mkq").textContent;
    const pw=W4(pT,12),qw=W5(qT,11,-0.11),nw=W6(nmT,12)+(arr?3+W4(arr.textContent,7.5):0),room=inner-16-6-nw-qw;worst=Math.min(worst,room-pw);out.push(nmT+" "+pw.toFixed(1)+"/"+room.toFixed(1));
    if(pw>room)bad.push(pT+" needs "+pw.toFixed(1)+" px, has "+room.toFixed(1))}
  ok(bad.length===0,"width budget from the embedded Inter fonts (tabular digits): every row's price fits beside its full name and % (price/room px: "+out.join(", ")+"; least spare "+worst.toFixed(1)+" px)");
  // for the record: at a 2-figure % move the % column grows and the longest names are clipped with an ellipsis (they never overlap: grid cells, min-width:0)
  const tight=rowsC.map(r=>{const nmT=r.querySelector(".mkn").firstChild.textContent,arr=r.querySelector(".mkb"),pT=r.querySelector(".mkp").textContent,pw=W4(pT,12),nw=W6(nmT,12)+(arr?3+W4(arr.textContent,7.5):0),room=inner-16-6-nw-W5("−10.00%",11,-0.11);return pw>room?pT+" "+(pw-room).toFixed(1)+" px":""}).filter(Boolean);
  console.log("  info  with a −10.00% move the price ellipsis would clip: "+(tight.join(", ")||"none"));
  console.log("  info  the base row: name column "+(212-2-12-10-16-12-54-40)+" px beside a fixed 54 px price and 40 px %: US100 21,000.00 needs "+W4("21,000.00",12).toFixed(1)+" px and −0.24% needs "+W5("−0.24%",11,-0.11).toFixed(1)+" px, so they ran over (the 1440 screenshot)");
  done(X);done(Y)}
  if(on("D")){
  console.log("== D: Sessions card rows = the base panel's Session rules");
  const res=[],bad=[];
  for(const [lab,now] of DATES){const X=await open({now}),Y=await open({html:BHTML,now});
    for(const a of ASSETS){if(X.$("#side [data-exsym=\""+a+"\"]")){await X.click("#side [data-exsym=\""+a+"\"]");await Y.click("#side [data-exsym=\""+a+"\"]")}
      const b=baseSes(Y),c=candSes(X),ny=b&&b.rows?(Y.ev("exSugg("+JSON.stringify(b.rows.map(r=>[r[0],r[2],r[3]]))+").ny")?"New York":"London"):null;/* the app's own exSugg on the base panel's rows */
      if(!b||!c){bad.push(lab+" "+a+" missing "+(!b?"base":"cand"));continue}
      if(!b.rows){if(c.rows||c.note!==b.note)bad.push(lab+" "+a+" note "+b.note+" vs "+c.note);continue}
      const eq=JSON.stringify(b.rows)===JSON.stringify(c.rows);if(!eq)bad.push(lab+" "+a+" rows "+firstDiff(JSON.stringify(b.rows),JSON.stringify(c.rows)));
      if(b.head!==c.head)bad.push(lab+" "+a+" head");if(b.leg!==c.leg)bad.push(lab+" "+a+" legend");if(c.on.join()!==ny)bad.push(lab+" "+a+" session "+c.on.join()+" vs "+ny);if(c.sym!==a)bad.push(lab+" "+a+" sym "+c.sym);
      res.push(lab.slice(0,3)+" "+a+": "+b.rows.length+" rows ("+b.rows.filter(r=>r[0]==="h").length+" ✗ "+b.rows.filter(r=>r[0]==="w").length+" ! "+b.rows.filter(r=>r[0]==="n").length+" –) "+c.on.join())}
    done(X);done(Y)}
  ok(bad.length===0&&res.length===DATES.length*ASSETS.length,"rule rows (icon class, icon, label, detail), header and legend = the base panel's; highlighted session = the app's exSugg on the base panel's rows: "+res.join("; ")+(bad.length?"; BAD: "+bad.join(" | "):""));
  const hits=res.filter(r=>/New York$/.test(r)).length;ok(hits>0&&hits<res.length,"both sessions occur in these cases (New York "+hits+" of "+res.length+")");
  }
  if(on("F")){
  console.log("== F: Today's Focus = today's column of the base's Be active grid");
  const res=[],bad=[];
  for(const [lab,now] of DATES){const X=await open({now}),Y=await open({html:BHTML,now});
    for(const a of ["US100","EURUSD","XAUUSD"]){await X.click("#side [data-exsym=\""+a+"\"]");await Y.click("#side [data-exsym=\""+a+"\"]");
      const bs=Y.$('#exrpb details[data-exsec="ba"] > section'),cs=X.$('#exrpb details.mxc[data-exsec="ba"] > .mxb > section');
      if(!bs||!cs||bs.outerHTML!==cs.outerHTML)bad.push(lab+" "+a+" Be active grid differs");
      const B=baseToday(Y,a),C=candToday(X),notes=X.$$('#exrpb details.mxc[data-exsec="tf"] .mzn:not(.mzrp)').map(p=>p.textContent);
      if(B.none!=null){if(C.length||notes[0]!==Y.$('#exrpb details[data-exsec="ba"] > section p').textContent)bad.push(lab+" "+a+" no-grid note");res.push(lab.slice(0,3)+" "+a+": note");continue}
      const exp=B.rows.map(r=>[r[0],r[1],r[2]]);if(JSON.stringify(exp)!==JSON.stringify(C))bad.push(lab+" "+a+" rows "+firstDiff(JSON.stringify(exp),JSON.stringify(C)));
      if(B.rows.length&&!B.mine&&!notes.some(t=>t===a+" is not starred this week: star it on the Week tab to see it here."))bad.push(lab+" "+a+" not-starred note missing");
      if(B.rows.length&&B.mine&&notes.length)bad.push(lab+" "+a+" unexpected note "+notes.join("/"));
      if(!B.rows.length&&!notes.includes("No session today: the next windows are in Be active this week."))bad.push(lab+" "+a+" weekend line missing");
      res.push(lab.slice(0,3)+" "+a+": "+(B.rows.length?B.rows.map(r=>r[3]+(r[2]?" out":"")+" "+(r[1].match(/<li>/g)||[]).length+"w").join(", "):"no day")+(B.rows.length&&!B.mine?" + note":""))}
    done(X);done(Y)}
  ok(bad.length===0,"Today's Focus rows = today's cells of the base's Be active grid (asset head and cell byte for byte, the chart's asset first); Be active this week = the base's grid byte for byte: "+res.join("; ")+(bad.length?"; BAD: "+bad.join(" | "):""));
  {const X=await open({mutDb:st=>{for(const k in st["weeks/2026-12-14"].plans)delete st["weeks/2026-12-14"].plans[k].star}}),Y=await open({html:BHTML,mutDb:st=>{for(const k in st["weeks/2026-12-14"].plans)delete st["weeks/2026-12-14"].plans[k].star}});
    const t=(X.$('#exrpb details.mxc[data-exsec="tf"] .mzn:not(.mzrp)')||{}).innerHTML,b=(Y.$('#exrpb details[data-exsec="ba"] > section p')||{}).innerHTML;ok(!!b&&t===b&&!X.$$(".mzf").length,"no starred asset: Today's Focus shows the Be active grid's own line: "+JSON.stringify((X.$('#exrpb details.mxc[data-exsec="tf"] .mzn:not(.mzrp)')||{}).textContent));done(X);done(Y)}
  }
  if(on("C")){
  console.log("== C: cards' open / closed state");
  const st=Y=>["ses","tf","ba","mc","ict"].map(k=>{const e=Y.$('#exrpb details.mxc[data-exsec="'+k+'"]');return e?(e.open?"1":"0"):"?"}).join("");
  const tog=async(Y,k,v)=>{const e=Y.$('#exrpb details.mxc[data-exsec="'+k+'"]');e.open=v;e.dispatchEvent(new Y.w.Event("toggle"));await Y.settle()};
  const X=await open({});const k=X.$$("#exrpb > *").map(e=>e.tagName+(e.dataset.exsec?"["+e.dataset.exsec+"]":"")).join(" ");
  ok(/^DETAILS\[mc\] DETAILS\[ict\] DETAILS\[ses\] DETAILS\[tf\] DETAILS\[ba\] DETAILS\[zn\]/.test(k),"Context tab order: Market Context, ICT Everything, Sessions, Today's Focus, Be active this week, Zones: "+k);
  ok(st(X)==="11011"&&X.ls("sfpExCards")===null,"first launch: Sessions and Today's Focus open, Be active this week closed, nothing written ("+st(X)+")");
  await tog(X,"tf",false);const v1=X.ls("sfpExCards");X.ev("(render(),1)");await X.settle();const s1=st(X);
  await tog(X,"ba",true);const v2=X.ls("sfpExCards");await X.click('.exrt [data-exrt="drw"]');await X.click('.exrt [data-exrt="ctx"]');const s2=st(X);
  ok(v1==='{"mc":true,"ict":true,"tf":false}'&&s1==="10011"&&v2==='{"mc":true,"ict":true,"tf":false,"ba":true}'&&s2==="10111","Today's Focus closed → "+v1+", kept after a re-render ("+s1+"); Be active opened → "+v2+", kept across a tab switch ("+s2+")");
  const Y1=await open({ls:{sfpExCards:v2}});const r1=st(Y1);await tog(Y1,"ses",false);await tog(Y1,"mc",false);const v3=Y1.ls("sfpExCards");done(Y1);
  const Y2=await open({ls:{sfpExCards:v3}});const r2=st(Y2);done(Y2);const Y3=await open({ls:{sfpExCards:"x{"}});const r3=st(Y3),e3=Y3.errs.length;done(Y3);
  ok(r1==="10111"&&v3==='{"mc":false,"ict":true,"ses":false,"tf":false,"ba":true}'&&r2==="00101"&&r3==="11011"&&e3===0,"reload → "+r1+"; Sessions and Market Context closed → "+v3+", reload → "+r2+"; a broken value → defaults ("+r3+"), no error");
  const Z=await open({});await tog(Z,"mc",false);const z1=Z.ls("sfpExCards");await tog(Z,"ict",false);await tog(Z,"mc",true);const z2=Z.ls("sfpExCards");done(Z);
  ok(z1==='{"mc":false,"ict":true}'&&z2==='{"mc":true,"ict":false}',"M12's own writes unchanged while no M13 card was toggled ("+z1+", "+z2+")");
  done(X)}
  if(on("P")){
  console.log("== P: Replay");
  const X=await open({});const before=JSON.stringify(candSes(X).rows)+JSON.stringify(candToday(X));const vis=()=>X.$$("#exrpb .mzrp").map(p=>(p.hidden?"hidden":"shown")+":"+p.textContent);
  const v0=vis();X.ev("(exRp('pick'),1)");(X.w.__clk||[]).filter(([el])=>el&&el.closest&&el.closest(".exbox")).forEach(([,f])=>f({time:Date.UTC(2026,11,14,3)/1000}));await sleep(1300);await X.settle();
  const v1=vis(),rp=!!X.$(".exbox .exrp"),after=JSON.stringify(candSes(X).rows)+JSON.stringify(candToday(X));
  X.ev("(exRp('exit'),1)");await sleep(1300);await X.settle();const v2=vis();
  ok(v0.join()==="hidden:,hidden:"&&rp&&v1[0]==="shown:Replay on Mon 12-14: these are today’s rules (Tue 12-15), not the replay day’s"&&v1[1]==="shown:Replay on Mon 12-14: this is today (Tue 12-15), not the replay day"&&after===before&&v2.join()==="hidden:,hidden:",
    "Replay on Mon 12-14: rows and Today's Focus unchanged (today's), the line shown in both cards ("+v1.join(" | ")+"); after Replay: hidden");
  done(X)}
  if(on("R")){
  console.log("== R: the rest renders as the base");
  const bad=[];const OLD=/<details data-exsec="(ses|ba)"[^>]*>[\s\S]*?<\/details>/g;
  for(const [lab,ls] of [["Context US100",{}],["Context XAUUSD 1H, left and bottom collapsed",{sfpExSym:"XAUUSD",sfpExTf:"h1",sfpExL:"1",sfpExB:"1"}],["Drawings",{sfpExRTab:"drw"}],["Layers",{sfpExRTab:"lay"}],["right panel collapsed",{sfpExSide:"0"}]]){
    const X=await open({ls}),Y=await open({html:BHTML,ls});const a=Y.$("#main").innerHTML.replace(OLD,""),b=X.$("#main").innerHTML.replace(M13CARDS,"");
    if(a!==b)bad.push(lab+" "+firstDiff(a,b));done(X);done(Y)}
  ok(bad.length===0,"5 pages: the main page (toolbar, chart, right panel) = the base's byte for byte once the old Session rules / Be active blocks and the three M13 cards are cut"+(bad.length?"; BAD: "+bad.join(" | "):""));
  }
  ok(ALLERR.length===0,"0 page errors across all pages"+(ALLERR.length?": "+ALLERR.slice(0,5).join(" | "):""));
  console.log((fails?"FAIL":"PASS")+": "+(n-fails)+"/"+n+" passed");process.exit(fails?1:0);
})().catch(e=>{console.error(e);process.exit(1)});

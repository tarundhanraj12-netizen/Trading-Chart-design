// m11_right_panel.js <candidate.html> <base.html>: M11 checks (F0 §5 row M11). Base = the M10d build (e3d1835b...), commit bb30643.
// Same fake world as m10d_tabs.js (fixed clock 2026-12-15 08:10 New York, synthetic prices, fixture db) plus synthetic stored drawings:
// US500 trend (red, label), rectangle (no colour), text (ink #131722), one of an unknown type; EURUSD horizontal line; US100 fib; a US500 position.
// Nothing real is read or written.
//  S  source: no "Panels" label left; exLayHtml is the base function with its one text change; the Context tab is built from the base code;
//     every class M11 introduces is absent from the base file (the panel is .exrpn: .exrp is the Replay bar's); no pop-up Layers left
//  L  Layers tab = the base's toolbar Layers menu: same controls (markup equal but for the wrapper and that text), and every control changes
//     the same state, localStorage and db values as the base's toolbar menu, in the same sequence, with the tab opened by the toolbar Layers
//     icon (F0 §5 "Layers moved"); the icon opens the right panel at Layers from every state (open, collapsed, menu open), one live copy
//  D  Drawings tab = the stored drawings of the chart's asset (DK.drw / "drawings"), in stored order, on every timeframe; swatch = u4(stored colour);
//     row = jump + select (drwSel: same selection and drawing bar as selecting on the chart; timeframe switched through exSetTf only when the
//     chart's timeframe has no candles at the drawing; time scale scrolled to the drawing only when it is out of view; stored drawings
//     byte-identical); delete = select + drwDelete (same store as the base path), Cmd+Z restores it byte for byte; hidden drawings: no row
//     actions, the Layers switch shows them; live refresh (only on a signature change); stored drawings unchanged
//  C  collapse: first launch open on Context; chevron / `]` / strip items; sfpExSide and sfpExRTab remembered across reloads; the left and
//     bottom keys untouched; the strip's Drawings count; all 8 left/right/bottom states x 3 tabs render with 0 errors and the expected
//     classes; Focus from each state and back restores it
"use strict";
const fs=require("fs"),path=require("path");
const {JSDOM,VirtualConsole}=require("jsdom");
const prices=require("./prices.js");
const [APP,BASE]=process.argv.slice(2);
if(!APP||!BASE){console.error("usage: node m11_right_panel.js <candidate.html> <base.html>");process.exit(2)}
const HTML=fs.readFileSync(APP,"utf8"),BHTML=fs.readFileSync(BASE,"utf8");
const FIX=JSON.parse(fs.readFileSync(path.join(__dirname,"fixture.json"),"utf8"));
const NOW=Date.parse(FIX.now);
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
let CUR=null;process.on("unhandledRejection",e=>{if(CUR)CUR("unhandledrejection",e)});process.on("uncaughtException",e=>{if(CUR)CUR("uncaught",e)});
const T0=Date.parse("2026-12-14T14:00:00Z")/1000;
const DRW0={
  "drawings/dA":{sym:"US500",type:"trend",t1:T0,p1:6040,t2:T0+7200,p2:6060,color:"#f23645",text:"PDH sweep"},
  "drawings/dB":{sym:"US500",type:"rect",t1:T0,p1:6030,t2:T0+3600,p2:6050},
  "drawings/dC":{sym:"US500",type:"text",t1:T0+1800,p1:6045,color:"#131722",text:"Note"},
  "drawings/dD":{sym:"EURUSD",type:"hline",t1:T0,p1:1.05,color:"#2962ff"},
  "drawings/dE":{sym:"US500",type:"bogus",t1:T0,p1:6000},
  "drawings/dF":{sym:"US100",type:"fib",t1:T0,p1:21000,t2:T0+3600,p2:21100}};
function seed(store){Object.assign(store,JSON.parse(JSON.stringify(DRW0)));
  store["positions/p1"]={sym:"US500",dir:-1,t:T0,entry:6050,sl:6060,tp:6030,week:"2026-12-14"}}

function makeClaude(win,o){
  const clone=v=>v===undefined?undefined:JSON.parse(JSON.stringify(v));
  const store=clone(FIX.db),subs=[],files=Object.assign({},prices.files("~/TradingCharts/data_live")),writes=[];
  files["~/TradingCharts/forexfactory_calendar_ET.csv"]=FIX.calendarHeader+"\n"+FIX.calendar.join("\n")+"\n";
  files["~/TradingCharts/earnings_calendar_ET.csv"]=FIX.earningsHeader+"\n"+FIX.earnings.join("\n")+"\n";
  if(o.seed!==false)seed(store);if(o.extra)Object.assign(store,JSON.parse(JSON.stringify(o.extra)));
  const later=f=>Promise.resolve().then(f),fire=()=>subs.slice().forEach(([sk,f])=>{try{f()}catch(e){}});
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
  return {use:n=>Promise.resolve(n==="db"?db:n==="desktop"?desktop:null),store,writes,files,fire};
}

async function open(o){o=o||{};const errs=[];const log=(k,e)=>errs.push(k+": "+(e&&e.message?e.message:String(e)).slice(0,200));CUR=log;
  const vc=new VirtualConsole();vc.on("jsdomError",e=>log("jsdomError",e&&e.detail&&e.detail.message?e.detail:e));vc.on("error",(...a)=>log("console.error",a.map(String).join(" ")));
  let claude=null;
  const dom=new JSDOM(o.html||HTML,{url:"https://app.local/market-desk.html",runScripts:"dangerously",pretendToBeVisual:true,virtualConsole:vc,beforeParse(w){
    const RD=w.Date;function FD(...a){if(!new.target)return new RD(NOW).toString();return a.length?new RD(...a):new RD(NOW)}FD.prototype=RD.prototype;FD.now=()=>NOW;FD.UTC=RD.UTC;FD.parse=RD.parse;w.Date=FD;
    w.localStorage.clear();w.localStorage.setItem("sfpView",o.view||"exec");for(const k in (o.ls||{}))w.localStorage.setItem(k,o.ls[k]);
    const noop=()=>{},px=b=>new Proxy(b,{get(t,k){if(k in t)return t[k];if(typeof k==="symbol")return undefined;return noop}});
    const CH=w.__charts=[];
    const ser=()=>{let d=[];return px({setData:x=>{d=x||[]},update:b=>{d.push(b)},data:()=>d,createPriceLine:()=>px({}),coordinateToPrice:()=>null,priceToCoordinate:()=>null,priceScale:()=>px({options:()=>({autoScale:true}),width:()=>60}),options:()=>({})})};
    // o.lr: the time scale keeps the logical range it is given and records every setVisibleLogicalRange (otherwise: null and a no-op, as before)
    const ts=()=>{const st={lr:null,calls:[]};const T=px({getVisibleLogicalRange:()=>o.lr&&st.lr?{from:st.lr.from,to:st.lr.to}:null,setVisibleLogicalRange:r=>{if(o.lr&&r){st.lr={from:r.from,to:r.to};st.calls.push(st.lr)}},getVisibleRange:()=>null,coordinateToLogical:()=>null,logicalToCoordinate:()=>null,timeToCoordinate:()=>null,coordinateToTime:()=>null,scrollPosition:()=>0,options:()=>({barSpacing:6,rightOffset:4}),width:()=>800,height:()=>28});T.__st=st;return T};
    w.LightweightCharts={createChart:(el,op)=>{const T=ts(),PS=px({options:()=>({autoScale:true}),width:()=>60}),rec={st:T.__st,cs:null};CH.push(rec);return px({addCandlestickSeries:()=>rec.cs=ser(),addLineSeries:ser,addHistogramSeries:ser,addAreaSeries:ser,addBarSeries:ser,addBaselineSeries:ser,timeScale:()=>T,priceScale:()=>PS,options:()=>Object.assign({layout:{textColor:"#ccc"}},op||{}),paneSize:()=>({width:800,height:400}),chartElement:()=>el,autoSizeActive:()=>true})},
      CrosshairMode:{Normal:0,Magnet:1},LineStyle:{Solid:0,Dotted:1,Dashed:2},PriceScaleMode:{Normal:0},ColorType:{Solid:"solid"},version:()=>"stub"};
    w.fetch=()=>Promise.resolve({ok:false,status:404,json:async()=>({}),text:async()=>""});
    w.ResizeObserver=class{observe(){}unobserve(){}disconnect(){}};w.IntersectionObserver=class{observe(){}unobserve(){}disconnect(){}takeRecords(){return[]}};
    w.matchMedia=q=>({matches:false,media:q,addEventListener(){},removeEventListener(){},addListener(){},removeListener(){}});
    w.Element.prototype.scrollIntoView=function(){};w.scrollTo=()=>{};w.HTMLElement.prototype.scrollTo=function(){};
    let rafN=0;w.requestAnimationFrame=cb=>++rafN>200?rafN:w.setTimeout(()=>cb(NOW),16);w.cancelAnimationFrame=()=>{};
    // a 2d context that keeps a hex fillStyle (as a canvas does), so the app's u4Rgb() can read colours; anything else is ignored
    const ctx=new Proxy({_f:"#000000",measureText:t=>({width:String(t).length*6}),createLinearGradient:()=>({addColorStop(){}}),getImageData:()=>({data:new Uint8ClampedArray(4)}),getLineDash:()=>[]},
      {get(t,k){if(k==="fillStyle")return t._f;return k in t?t[k]:()=>{}},set(t,k,v){if(k==="fillStyle"&&/^#[0-9a-f]{6}$/i.test(String(v).trim()))t._f=String(v).trim().toLowerCase();return true}});
    w.HTMLCanvasElement.prototype.getContext=function(){return ctx};w.HTMLCanvasElement.prototype.toDataURL=function(){return"data:image/png;base64,"};w.URL.createObjectURL=()=>"blob:t/1";w.URL.revokeObjectURL=()=>{};
    w.claude=claude=makeClaude(w,o)}});
  const w=dom.window,d=w.document,snap=()=>(d.getElementById("main")||{}).innerHTML+"\u0001"+(d.getElementById("side")||{}).innerHTML;
  const settle=async()=>{const t0=Date.now();let last=snap(),st=Date.now();while(Date.now()-t0<15000){await sleep(100);const c=snap();if(c!==last){last=c;st=Date.now()}else if(Date.now()-st>=900)return}};
  await settle();
  const ev=x=>{const sc=d.createElement("script");sc.textContent="window.__ev=(function(){return ("+x+")})()";d.head.appendChild(sc);sc.remove();const v=w.__ev;w.__ev=undefined;return v};
  const key=async(k,o2)=>{d.dispatchEvent(new w.KeyboardEvent("keydown",Object.assign({key:k,bubbles:true},o2||{})));await settle()};
  return {w,d,errs,claude,settle,ev,key,$:s=>d.querySelector(s),$$:s=>[...d.querySelectorAll(s)],ls:k=>w.localStorage.getItem(k),
    click:async s=>{const el=typeof s==="string"?d.querySelector(s):s;if(!el)throw new Error("not found: "+s);el.click();await settle()},
    close:()=>{CUR=null;w.close()}};
}

let fails=0,n=0;const ok=(c,m)=>{n++;if(c)console.log("  ok  ",m);else{fails++;console.log("  FAIL",m)}};
const firstDiff=(a,b)=>{let i=0;while(i<a.length&&i<b.length&&a[i]===b[i])i++;return "at "+i+": "+JSON.stringify(a.slice(Math.max(0,i-60),i+80))+" vs "+JSON.stringify(b.slice(Math.max(0,i-60),i+80))};
const fnSrc=(h,name)=>{const i=h.indexOf("function "+name+"(");if(i<0)return null;let j=h.indexOf("\n",i);while(j>=0&&/^\s/.test(h[j+1]))j=h.indexOf("\n",j+1);return h.slice(i,j<0?undefined:j)};
const ZTXT=["Every zone, listed in Panels › Zones","Every zone, listed in Context › Zones"];
const lsDump=P=>{const o={};for(let i=0;i<P.w.localStorage.length;i++){const k=P.w.localStorage.key(i);if(k!=="sfpExRTab")o[k]=P.w.localStorage.getItem(k)}return JSON.stringify(Object.keys(o).sort().map(k=>[k,o[k]]))};
// the app's EXLAY / ICTO / EXWL / CHS / S are block-scoped (unreachable from a test script); their values show in the controls they render
// (switch states, ticked boxes, select and slider values, % labels, the settings block) and in localStorage / the db, so those are compared
const ctlDump=(X,root)=>JSON.stringify(X.$$(root+" button,"+root+" input,"+root+" select,"+root+" [data-exopv]").map(e=>[e.tagName,[...e.attributes].filter(a=>/^(data-|aria-|role$|type$)/.test(a.name)).map(a=>a.name+"="+a.value).join(" "),e.checked===true,e.value||"",e.textContent.trim().split(ZTXT[0]).join(ZTXT[1])]));
const dbDump=P=>JSON.stringify(Object.keys(P.claude.store).filter(k=>!/^(drawings|positions)\//.test(k)).sort().map(k=>[k,P.claude.store[k]]));
const drwDump=P=>JSON.stringify(Object.keys(P.claude.store).filter(k=>/^(drawings|positions)\//.test(k)).sort().map(k=>[k,P.claude.store[k]]));
const rows=P=>P.$$("#exDrwL .exdr").map(li=>{const b=li.querySelector("[data-exdsel]");return{id:b?b.dataset.exdsel:null,name:(li.querySelector(".exdnm")||{}).firstChild?li.querySelector(".exdnm").firstChild.textContent:"",
  label:(li.querySelector(".exdnm small")||{}).textContent||"",sw:(li.querySelector(".exdsw")||{style:{}}).getAttribute("style"),on:li.classList.contains("on"),del:!!li.querySelector("[data-exddel]")}});

(async()=>{
  let P,B;
  console.log("== S: source");
  ok(!/aria-label="Panels/.test(HTML)&&/aria-label="Panels"/.test(BHTML)&&!/listed in Panels/.test(HTML),"no \"Panels\" label or text left (base had them)");
  const la=fnSrc(BHTML,"exLayHtml"),lb=fnSrc(HTML,"exLayHtml");
  ok(la&&lb&&la.split(ZTXT[0]).join(ZTXT[1])===lb,"exLayHtml = the base function except \"Panels › Zones\" → \"Context › Zones\""+(la&&lb&&la.split(ZTXT[0]).join(ZTXT[1])!==lb?" "+firstDiff(la,lb):""));
  ok((/sd='<details data-exsec="ses"'/.test(HTML)||/\n    sd=exSsHtml\(cur\)\+exTfHtml\(ba\)\+exBaHtml\(ba\)\+/.test(HTML))&&/;sd=exRpHtml\(sd\)/.test(HTML)&&/sd=exRsHtml\(\)/.test(HTML),"the Context tab's content is built by the base panel code (exRpHtml wraps it; from M13 its Session rules / Be active blocks are the Sessions, Today's Focus and Be active this week cards, checked by m13_sessions_focus.js); the strip by exRsHtml");
  ok(HTML.split("/* MARKET DESK M11: right panel shell (Context").length===2&&!/#[0-9a-fA-F]{3,8}\b/.test(HTML.slice(HTML.indexOf("/* MARKET DESK M11: right panel shell (Context"),HTML.indexOf("/* END MARKET DESK M11 */"))),"one M11 CSS block, no colour literals in it");

  // every class M11 introduces (its CSS block's selectors and the class attributes its JS writes) must be new to the file: a class the base
  // already styles (as .exrp, the Replay bar: absolute, centred at the bottom) would restyle the panel. Classes M11 reuses on purpose are listed.
  {const i=HTML.indexOf("/* MARKET DESK M11: right panel shell (Context"),j=HTML.indexOf("/* END MARKET DESK M11 */"),css=HTML.slice(i,j).replace(/\/\*[\s\S]*?\*\//g,"");
    const ji=HTML.indexOf("/* MARKET DESK M11: right panel shell. Tabs"),jj=HTML.indexOf("setInterval(()=>exDrwLive(false),1000);"),js=HTML.slice(ji,jj);
    const C=new Set();for(const m of css.matchAll(/([^{}]+)\{/g))for(const c of m[1].matchAll(/\.(-?[_a-zA-Z][\w-]*)/g))C.add(c[1]);
    for(const m of js.matchAll(/class="([^"']*)/g))for(const c of m[1].split(/\s+/))if(c)C.add(c);
    const REUSED=["exw2","exside","exstrip","exsx","exlr","sw","m","exlayp","on"],inBase=c=>new RegExp("(?<![\\w-])"+c+"(?![\\w-])").test(BHTML);
    const nw=[...C].filter(c=>!REUSED.includes(c)),clash=nw.filter(inBase),reusedNotBase=[...C].filter(c=>REUSED.includes(c)&&!inBase(c));
    ok(i>0&&ji>0&&nw.length>=15&&clash.length===0,"every class M11 introduces is absent from the base file ("+nw.length+": "+nw.join(" ")+")"+(clash.length?"; CLASH: "+clash.join(" "):""));
    ok(reusedNotBase.length===0&&[...C].filter(c=>REUSED.includes(c)).length>0,"classes M11 reuses on purpose are the base's own: "+[...C].filter(c=>REUSED.includes(c)).join(" "));
    ok(/<aside class="exside exrpn" aria-label="Right panel">/.test(HTML)&&!/class="exside exrp"/.test(HTML)&&/[}\n]\.exrp\{position:absolute;left:50%;bottom:36px/.test(HTML)&&/[}\n]\.exrp\{position:absolute;left:50%;bottom:36px/.test(BHTML),"the panel is aside.exside.exrpn; .exrp stays the Replay bar's own (absolute, bottom 36px), as in the base")}
  {const lay=[...HTML.matchAll(/exLayHtml\(\)/g)].length,asg=[...HTML.matchAll(/S\.exLay=(?!=)([^;]*)/g)].map(m=>m[1]),tb=(HTML.split("\n").find(l=>l.includes('class="exlayw tblay"'))||"");
    ok(lay===1&&/body=exLayHtml\(\)\.replace/.test(HTML)&&!/S\.exLay===true/.test(HTML)&&asg.every(v=>/^(false|S\.exLay==="(ict|zn)"\?false:"(ict|zn)"|S\.exSc=S\.exMore=S\.exAs=false)$/.test(v))&&tb&&!/exLayHtml/.test(tb)&&!/\.tblay \.exlayp/.test(HTML)&&/\.tblay \.exlayp/.test(BHTML),
      "no path opens the old Layers pop-up: exLayHtml() is called once (the Layers tab), S.exLay is only ever false / \"ict\" / \"zn\" ("+asg.length+" assignments), the toolbar wrapper holds no menu, its CSS rule is gone")}

  console.log("== L: Layers tab = the base's toolbar Layers menu (opened by the toolbar Layers icon)");
  B=await open({html:BHTML,ls:{sfpExSym:"US500"}});await B.click('[data-act="exlay"]');
  P=await open({ls:{sfpExSym:"US500"}});await P.click('.tblay [data-act="exlay"]');
  const bm=(B.$(".tblay .exlayp")||{}).outerHTML||"",pm=(P.$(".exrpb .exlayt")||{}).outerHTML||"";
  const norm=h=>h.replace('<div class="exlayp exlayt" role="group" aria-label="Layers">','<div class="exlayp" role="dialog" aria-label="Layers">').split(ZTXT[0]).join(ZTXT[1]);
  ok(bm&&pm&&norm(bm)===norm(pm),"Layers tab markup = the base toolbar menu (wrapper role and the one text aside), "+P.$$(".exrpb .exlayt button,.exrpb .exlayt input,.exrpb .exlayt select").length+" controls"+(norm(bm)!==norm(pm)?" "+firstDiff(norm(bm),norm(pm)):""));
  ok(P.$('.exrt [data-exrt="lay"]').getAttribute("aria-selected")==="true"&&P.$("#exrpb").getAttribute("aria-labelledby")==="exrt-lay","Layers tab selected, tab panel labelled by it");
  // the same sequence of control changes in both; after each one: state, localStorage (sfpExRTab aside) and db equal
  const steps=[["ICT off",'[data-exlay="ict"]'],["ICT on",'[data-exlay="ict"]'],["ICT settings open",'[data-act="exset"]'],
    ["Session highlighting on",{chk:'[data-ictk="fill"]',v:true}],["SD lines on",{chk:'[data-ictk="sd"]',v:true}],["CBDR box off",{chk:'[data-ictk="cbdr"]',v:false}],["SD count 3",{sel:"[data-ictn]",v:"3"}],
    ["ICT strength 40%",{rng:'[data-exop="ict"]',v:"40"}],["Defaults",'[data-act="exdef"]'],["Zones off",'[data-exlay="zones"]'],["Zones on",'[data-exlay="zones"]'],["All zones on",'[data-act="exwl"]'],
    ["Zones strength 25%",{rng:'[data-exop="zones"]',v:"25"}],["All zones off",'[data-act="exwl"]'],["Drawings hidden",'[data-exlay="drw"]'],["Drawings shown",'[data-exlay="drw"]'],
    ["Positions fill 0%",{rng:'[data-exop="posFill"]',v:"0"}],["Positions off",'[data-exlay="pos"]'],["Positions on",'[data-exlay="pos"]'],["ICT settings closed",'[data-act="exset"]']];
  const doStep=async(X,root,s)=>{if(typeof s==="string"){const el=X.$(root+" "+s);if(!el)return false;await X.click(el);return true}
    const sel=s.chk||s.sel||s.rng,el=X.$(root+" "+sel);if(!el)return false;
    if(s.chk){el.checked=s.v;el.dispatchEvent(new X.w.Event("change",{bubbles:true}))}else if(s.sel){el.value=s.v;el.dispatchEvent(new X.w.Event("change",{bubbles:true}))}
    else{el.value=s.v;el.dispatchEvent(new X.w.Event("input",{bubbles:true}));el.dispatchEvent(new X.w.Event("change",{bubbles:true}))}await X.settle();return true};
  const BR=".tblay .exlayp",PR=".exrpb .exlayt",nC=B.$$(BR+" button,"+BR+" input,"+BR+" select").length;
  ok(nC>0&&ctlDump(B,BR)===ctlDump(P,PR)&&lsDump(B)===lsDump(P)&&dbDump(B)===dbDump(P),"start: same controls and states ("+nC+"), storage and db");
  let lbad=[];
  for(const [lab,s] of steps){const fb=await doStep(B,".tblay .exlayp",s),fp=await doStep(P,".exrpb .exlayt",s);
    const same=fb&&fp&&ctlDump(B,BR)===ctlDump(P,PR)&&lsDump(B)===lsDump(P)&&dbDump(B)===dbDump(P);if(!same)lbad.push(lab+(fb&&fp?"":" (control missing: base "+fb+", tab "+fp+")"));
    const pv=typeof s==="object"&&s.rng?[(B.$('.tblay [data-exopv="'+s.rng.slice(12,-2)+'"]')||{}).textContent,(P.$('.exlayt [data-exopv="'+s.rng.slice(12,-2)+'"]')||{}).textContent]:null;
    if(pv&&pv[0]!==pv[1])lbad.push(lab+" % label "+pv.join(" vs "))}
  ok(lbad.length===0,steps.length+" Layers changes, each one: same controls and states (switches, boxes, values, % labels, settings block), same localStorage, same db as the base toolbar menu"+(lbad.length?"; differ: "+lbad.join(" | "):""));
  const KEYS=["sfpExLay","sfpIct","sfpDrwHide","sfpExWl2"];ok(KEYS.every(k=>B.ls(k)===P.ls(k))&&KEYS.every(k=>B.ls(k)!==null),"stored layer keys written and equal at the end: "+KEYS.map(k=>k+"="+P.ls(k)).join(" ")+"; settings/chart "+JSON.stringify(P.claude.store["settings/chart"]||null));
  ok(P.$('.exrt [data-exrt="lay"]').getAttribute("aria-selected")==="true"&&!P.$(".tblay .exlayp")&&P.$$('[data-exlay="pos"]').length===1&&P.$$('[data-exlay="drw"]').length===1,"the Layers tab stays open through every change; one live copy of the Layers controls (no pop-up)");
  // the toolbar Layers icon: the same button, keyboard-reachable; it opens the right panel at Layers from each state, as the strip's Layers item
  const tbOk=X=>{const b=X.$('.tblay [data-act="exlay"]');return!!b&&b.tagName==="BUTTON"&&b.type==="button"&&!b.disabled&&!b.hasAttribute("tabindex")&&b.getAttribute("aria-label")==="Layers"&&!b.hasAttribute("aria-haspopup")};
  const tbRes=[];
  for(const [lab,ls,pre] of [["all open, Context",{sfpExSym:"US500"},null],["all open, Drawings",{sfpExSym:"US500",sfpExRTab:"drw"},null],["right collapsed",{sfpExSym:"US500",sfpExSide:""},null],
      ["right collapsed, left and bottom collapsed",{sfpExSym:"US500",sfpExSide:"",sfpExL:"1",sfpExB:"1"},null],["ICT menu open",{sfpExSym:"US500"},'[data-act="exict"]'],["right collapsed, Zones menu open",{sfpExSym:"US500",sfpExSide:""},'[data-act="exzn"]']]){
    const X=await open({ls});if(pre)await X.click(pre);const L0=X.ls("sfpExL"),B0=X.ls("sfpExB"),b=X.$('.tblay [data-act="exlay"]');const kb=tbOk(X);b.focus();const foc=X.d.activeElement===b;await X.click(b);
    const r=!!X.$("aside.exside.exrpn")&&X.ls("sfpExSide")===(ls.sfpExSide===""?"1":null)&&X.ls("sfpExRTab")==="lay"&&X.$('.exrt [data-exrt="lay"]').getAttribute("aria-selected")==="true"&&!!X.$(".exrpb .exlayt")&&!X.$(".tblay .exlayp")&&!X.$('.exlayw .exlayp[role="dialog"]')&&
      X.ls("sfpExL")===L0&&X.ls("sfpExB")===B0&&X.$('.tblay [data-act="exlay"]').classList.contains("on")&&kb&&foc&&X.errs.length===0;
    await X.click('.tblay [data-act="exlay"]');const again=!!X.$("aside.exside.exrpn")&&X.ls("sfpExRTab")==="lay";
    // the same path as the strip's Layers item: same panel markup either way
    const Y=await open({ls});if(pre)await Y.click(pre);if(Y.$('[data-exrs="lay"]'))await Y.click('[data-exrs="lay"]');else await Y.click('.exrt [data-exrt="lay"]');
    const same=(X.$("aside.exside")||{}).outerHTML===(Y.$("aside.exside")||{}).outerHTML;
    if(!r||!again||!same)tbRes.push(lab+(r?"":" (not at Layers)")+(again?"":" (second press closed it)")+(same?"":" (panel differs from the strip / tab path)")+(X.errs.length?" errors: "+X.errs.join(";"):""));X.close();Y.close()}
  ok(tbRes.length===0,"toolbar Layers icon (a focusable button, aria-label Layers, no pop-up) opens the right panel at the Layers tab from 6 states (all open on Context / Drawings, right collapsed, all collapsed, ICT menu open, Zones menu open): panel expanded when collapsed (sfpExSide 1), sfpExRTab lay, menus closed, left / bottom keys untouched, icon marked on, a second press keeps it there, same panel as the strip's / tab's path"+(tbRes.length?"; bad: "+tbRes.join(" | "):""));
  // the ICT menu and the Layers tab open together: one slider move updates both % labels
  const P2=await open({ls:{sfpExSym:"US500"}});await P2.click('.tblay [data-act="exlay"]');await P2.click('[data-act="exict"]');
  const r0=P2.$('.exlayw [data-exop="ict"]');if(r0){r0.value="55";r0.dispatchEvent(new P2.w.Event("input",{bubbles:true}))}
  ok(!!r0&&P2.$$('[data-exopv="ict"]').length===2&&P2.$$('[data-exopv="ict"]').every(e=>e.textContent==="55%"),"ICT menu and Layers tab open together: the slider's % label reads 55% in both");
  ok(B.errs.length+P.errs.length+P2.errs.length===0,"no page errors"+(B.errs.concat(P.errs,P2.errs).length?" "+B.errs.concat(P.errs,P2.errs).join(" | "):""));B.close();P.close();P2.close();

  console.log("== D: Drawings tab = the stored drawings");
  P=await open({ls:{sfpExSym:"US500",sfpExRTab:"drw"}});const before=drwDump(P);
  let R=rows(P);
  ok(JSON.stringify(R.map(r=>r.id))==='["dA","dB","dC"]',"US500: rows dA, dB, dC in stored order (EURUSD / US100 drawings, the unknown type and the position left out): "+R.map(r=>r.id).join(","));
  ok(JSON.stringify(R.map(r=>[r.name,r.label]))===JSON.stringify([["Trend line","PDH sweep"],["Rectangle",""],["Text","Note"]]),"names from DT and the stored label text: "+R.map(r=>r.name+(r.label?" / "+r.label:"")).join(", "));
  const RECT=(/const DT_COL=\{[^}]*rect:"(#[0-9a-fA-F]{6})"/.exec(HTML)||[])[1];
  const sw=["#f23645",RECT,"#131722"].map(c=>"background:"+P.ev('u4("'+c+'")')).join("|"),swr=R.map(r=>(r.sw||"").replace(/\s/g,"")).join("|");
  ok(swr===sw.replace(/\s/g,""),"swatches = u4(stored colour or the tool default), the chart's paint rule: "+swr);
  ok((P.$("#exDrwL .exdlc")||{}).textContent==="3 drawings on US500","count line: "+(P.$("#exDrwL .exdlc")||{}).textContent);
  ok(R.every(r=>r.del)&&P.$$("#exDrwL [data-exdsel]").length===3,"each row: select and delete, nothing else ("+P.$$("#exDrwL button").length+" buttons)");
  for(const tf of ["m1","m5","h1","h4","d1","w1"]){const Q=await open({ls:{sfpExSym:"US500",sfpExRTab:"drw",sfpExTf:tf}});ok(JSON.stringify(rows(Q).map(r=>r.id))==='["dA","dB","dC"]'&&Q.errs.length===0,"timeframe "+tf+": same list (drawings are stored per asset)");Q.close()}
  await P.click('[data-exsym="EURUSD"]').catch(()=>{});if(!P.$("#exDrwL")||rows(P)[0]&&rows(P)[0].id!=="dD"){await P.click('[data-act="exas"]');await P.click('.exas [data-exsym="EURUSD"]')}
  ok(JSON.stringify(rows(P).map(r=>r.id))==='["dD"]'&&(P.$("#exDrwL .exdlc")||{}).textContent==="1 drawing on EURUSD","switch to EURUSD: list = dD only");
  P.close();
  // select: same as selecting on the chart
  // Q = the base app, where a drawing is selected / deleted on the chart (drwSel, drwDelete: the paths the list reuses)
  P=await open({ls:{sfpExSym:"US500",sfpExRTab:"drw"}});const Q=await open({html:BHTML,ls:{sfpExSym:"US500"}});
  await P.click('#exDrwL [data-exdsel="dA"]');Q.ev('(drwSel(drwActive(),"dA"),0)');await Q.settle();
  const barP=P.ev("drwActive().bar.hidden+'|'+drwActive().bar.innerHTML"),barQ=Q.ev("drwActive().bar.hidden+'|'+drwActive().bar.innerHTML");
  /* CI4 (T-56): the floating toolbar replaces the old selection bar for drawings on the Chart tab, so the bar is no longer byte-equal to the base's: same selection, bar shown, and it is the toolbar (the old bar's controls are mapped in tests/jsdom/ci4_drawing_select.js T28) */
  ok(P.ev("drwActive().sel")==="dA"&&Q.ev("drwActive().sel")==="dA"&&/Trend line/.test(barQ)&&barP.startsWith("false")&&(/\bmdftb\b/.test(P.ev("drwActive().bar.className"))===/MARKET DESK CI4/.test(HTML))&&(/MARKET DESK CI4/.test(HTML)||barP===barQ),"row click selects dA as drwSel on the base chart does (selection; the drawing bar is shown: from CI4 as the floating toolbar, before it with the same controls as the base)");
  R=rows(P);ok(R[0].on&&!R[1].on&&P.$('#exDrwL [data-exdsel="dA"]').getAttribute("aria-pressed")==="true","the selected row is marked (class on, aria-pressed)");
  P.ev('(drwSel(drwActive(),"dC"),0)');await sleep(1300);R=rows(P);ok(!R[0].on&&R[2].on,"a selection made on the chart (dC) reaches the list within the 1 s check");
  ok(drwDump(P)===before,"selecting writes nothing (stored drawings unchanged)");
  // delete: same as select + Del (drwDelete), then Cmd+Z restores it
  await P.click('#exDrwL [data-exddel="dB"]');Q.ev('(drwSel(drwActive(),"dB"),drwDelete(drwActive()),0)');await Q.settle();
  ok(!("drawings/dB" in P.claude.store)&&drwDump(P)===drwDump(Q)&&JSON.stringify(rows(P).map(r=>r.id))==='["dA","dC"]',"bin on dB: deleted from the store exactly as select + Del on the base chart (stores equal), list now dA, dC");
  ok((P.$(".toast,#toast")||{textContent:""}).textContent.includes("deleted")||P.d.body.innerHTML.includes("Drawing deleted"),"toast \"Drawing deleted\" (with undo), as the existing path");
  await P.key("z",{metaKey:true});await Q.key("z",{metaKey:true});await sleep(1300);await P.settle();
  const rb=JSON.parse(drwDump(P)).find(x=>x[0]==="drawings/dB"),rB0=JSON.parse(before).find(x=>x[0]==="drawings/dB");
  ok(drwDump(P)===drwDump(Q)&&rb&&JSON.stringify(Object.assign({id:"dB"},rB0[1]))===JSON.stringify(Object.assign({id:"dB"},rb[1]))&&JSON.stringify(rows(P).map(r=>r.id))==='["dA","dB","dC"]',
    "Cmd+Z: dB back with its geometry and fields, stores equal to the base's delete + undo (the existing undo writes the doc with its id field"+(rb&&!("id" in rB0[1])&&("id" in rb[1])?", as it does on the base":"")+"), list dA, dB, dC again");
  ok(P.errs.length+Q.errs.length===0,"no page errors");
  P.close();Q.close();
  // hidden drawings: rows without actions, the Layers switch shows them
  P=await open({ls:{sfpExSym:"US500",sfpExRTab:"drw",sfpDrwHide:"1"}});
  ok(P.$$("#exDrwL .exdr").length===3&&P.$$("#exDrwL [data-exdsel],#exDrwL [data-exddel]").length===0&&!!P.$('#exDrwL [data-exlay="drw"][aria-checked="false"]'),"hidden: 3 rows, no select / delete, the Drawings switch (data-exlay=drw) offered");
  await P.click('#exDrwL [data-exlay="drw"]');
  ok(P.ls("sfpDrwHide")===""&&P.$$("#exDrwL [data-exdsel]").length===3,"the switch shows the drawings (sfpDrwHide cleared) and the rows get their actions");
  P.$('.exrail [data-dr="hide"]').click();await sleep(1300);
  ok(P.$$("#exDrwL [data-exdsel]").length===0,"hiding from the rail's eye (DRW.hide + drwAll, no render) reaches the list within the 1 s check (sfpDrwHide "+P.ls("sfpDrwHide")+")");
  P.close();
  // live: a new drawing appears in the list and the strip count; empty asset
  P=await open({ls:{sfpExSym:"US500",sfpExRTab:"drw"}});
  P.ev('(dkPut({id:"dZ",sym:"US500",type:"hline",t1:'+T0+',p1:6055}),0)');await sleep(1300);
  ok(JSON.stringify(rows(P).map(r=>r.id))==='["dA","dB","dC","dZ"]',"a drawing added on the chart appears within the 1 s check");
  P.close();
  P=await open({ls:{sfpExSym:"XAUUSD",sfpExRTab:"drw"}});
  ok(P.$$("#exDrwL .exdr").length===0&&/No drawings on XAUUSD/.test((P.$("#exDrwL")||{}).textContent||""),"an asset with no drawings: one line, no controls");
  ok(P.errs.length===0,"no page errors");P.close();

  console.log("== J: jump to a drawing (row click): timeframe via exSetTf only when needed, time scale scrolled only when out of view, then drwSel");
  {const EXTRA={"drawings/dG":{sym:"US500",type:"trend",t1:T0-4*86400,p1:6000,t2:T0-4*86400+3600,p2:6010,color:"#089981"},
      "drawings/dH":{sym:"US500",type:"rect",t1:T0-40*86400,p1:5900,t2:T0-40*86400+4*3600,p2:5950},"drawings/dI":{sym:"US500",type:"hline",p:6020,color:"#ff9800"}};
    const chartOf=X=>X.w.__charts.filter(c=>c.cs&&c.cs.data().some(b=>b.open!=null)).pop(),barsOf=X=>{const c=chartOf(X);return c?c.cs.data().filter(b=>b.open!=null):[]},stOf=X=>(chartOf(X)||{st:{lr:null,calls:[]}}).st;
    const idx=(b,t)=>{let i=-1;for(let k=0;k<b.length;k++)if(b[k].time<=t)i=k;return i},tfNow=X=>(X.$('.tbtf [aria-pressed="true"]')||{dataset:{}}).dataset.extf;
    const inR=(r,b,d)=>!!r&&[d.t1,d.t2].filter(t=>t!=null).every(t=>{const i=idx(b,t);return i>=0&&i>=r.from&&i<=r.to});
    const sel=X=>X.ev("drwActive()&&drwActive().sel"),barOn=X=>X.ev("drwActive()&&drwActive().bar.hidden===false");
    const dw=X=>X.claude.writes.filter(k=>/^(drawings|positions)\//.test(k)).length;
    const D_=k=>Object.assign({},DRW0["drawings/"+k]||EXTRA["drawings/"+k]);
    P=await open({ls:{sfpExSym:"US500",sfpExRTab:"drw"},extra:EXTRA,lr:true});const before=drwDump(P),w0=dw(P);
    ok(JSON.stringify(rows(P).map(r=>r.id))==='["dA","dB","dC","dG","dH","dI"]'&&tfNow(P)==="m15","setup: US500 on 15m lists dA, dB, dC, dG (4 days back), dH (40 days back, older than the 15m candles), dI (horizontal line)");
    let st=stOf(P),b=barsOf(P),r0=st.lr,c0=st.calls.length;
    ok(inR(r0,b,D_("dA"))&&!inR(r0,b,D_("dG"))&&idx(b,D_("dG").t1)>=0&&idx(b,D_("dH").t2)<0,"preconditions: dA in the 15m view, dG in the 15m candles but out of view, dH before the first 15m candle");
    await P.click('#exDrwL [data-exdsel="dA"]');
    ok(sel(P)==="dA"&&barOn(P)&&tfNow(P)==="m15"&&st.calls.length===c0,"dA (in view): selected, drawing bar shown, timeframe kept, time scale not moved");
    await P.click('#exDrwL [data-exdsel="dG"]');st=stOf(P);b=barsOf(P);
    ok(sel(P)==="dG"&&barOn(P)&&tfNow(P)==="m15"&&st.calls.length===c0+1&&inR(st.lr,b,D_("dG"))&&Math.abs((st.lr.to-st.lr.from)-(r0.to-r0.from))<1e-9,"dG (out of view): timeframe kept (its candles are on 15m), time scale scrolled so dG's bars "+idx(b,D_("dG").t1)+"-"+idx(b,D_("dG").t2)+" are in view ("+(st.lr?st.lr.from.toFixed(1)+" to "+st.lr.to.toFixed(1):"none")+"), zoom kept; selected");
    await P.click('#exDrwL [data-exdsel="dH"]');st=stOf(P);b=barsOf(P);const step=b.length>1?b[1].time-b[0].time:0;
    ok(sel(P)==="dH"&&barOn(P)&&tfNow(P)==="h4"&&P.ls("sfpExTf")==="h4"&&step>=14400&&inR(st.lr,b,D_("dH")),"dH (no 15m / 1H / 5m candles at it): timeframe switched to 4H through exSetTf (button pressed, sfpExTf h4), 4H candles shown, time scale on dH (bar "+idx(b,D_("dH").t1)+"), selected");
    const c1=st.calls.length;await P.click('#exDrwL [data-exdsel="dI"]');st=stOf(P);
    ok(sel(P)==="dI"&&tfNow(P)==="h4"&&st.calls.length===c1,"dI (horizontal line, no time): selected only, timeframe and view kept");
    await P.click('#exDrwL [data-exdsel="dA"]');st=stOf(P);b=barsOf(P);
    ok(sel(P)==="dA"&&tfNow(P)==="h4"&&inR(st.lr,b,D_("dA")),"back to dA from 4H: 4H has candles there, so the timeframe stays 4H; scrolled to it; selected");
    ok(drwDump(P)===before&&dw(P)===w0,"stored drawings and positions byte-identical after 5 jumps (0 writes to drawings / positions)");
    ok(P.errs.length===0,"no page errors"+(P.errs.length?" "+P.errs.join(" | "):""));P.close();
    P=await open({ls:{sfpExSym:"US500",sfpExRTab:"drw",sfpExTf:"m1"},extra:EXTRA,lr:true});const before1=drwDump(P);
    ok(tfNow(P)==="m1"&&!(chartOf(P)&&barsOf(P).length),"1m with no 1-minute candles (test world has no 1m file)");
    await P.click('#exDrwL [data-exdsel="dA"]');st=stOf(P);b=barsOf(P);
    ok(sel(P)==="dA"&&tfNow(P)==="m5"&&inR(st.lr,b,D_("dA"))&&drwDump(P)===before1&&P.errs.length===0,"from 1m: the nearest timeframe with candles at dA (5m) through exSetTf; dA in view and selected; stored drawings unchanged");P.close();
    ok(/function exDrwLive\(force\)\{if\(S\.view!=="exec"\)return;const H=DRW\.hosts\.ex,sig=\[DRW\.ver,H&&H\.sel,DRW\.hide,EX\.sym,EX\.tf\]\.join\("\|"\);if\(!force&&sig===EXDS\)return;/.test(HTML),"the 1 s check rebuilds nothing unless the signature (drawings version, selection, hide flag, asset, timeframe) changed")}

  console.log("== C: collapse, tabs, strip, 8 states");
  P=await open({ls:{sfpExSym:"US500"}});
  ok(!!P.$("aside.exside.exrpn")&&P.$('.exrt [data-exrt="ctx"]').getAttribute("aria-selected")==="true"&&P.$$(".exrt [role=tab]").map(b=>b.textContent).join("|")==="Context|Drawings|Layers","first launch: panel open on Context; tabs Context | Drawings | Layers");
  ok(P.$$('[data-act="exside"]').length===1&&!!P.$('.exrt [data-act="exside"][aria-expanded="true"]'),"one collapse control, the chevron at the end of the tab bar");
  await P.click('.exrt [data-exrt="drw"]');
  ok(P.ls("sfpExRTab")==="drw"&&!!P.$("#exDrwL"),"Drawings tab: sfpExRTab = drw");
  await P.click('.exrt [data-act="exside"]');
  ok(!!P.$("aside.exside.exstrip")&&P.ls("sfpExSide")===""&&P.$(".exw2").classList.contains("exsc"),"chevron: collapsed to the strip (sfpExSide \"\", grid exsc)");
  const S=P.$$("aside.exstrip button").map(b=>(b.dataset.act||b.dataset.exrs)+":"+b.getAttribute("aria-label"));
  ok(JSON.stringify(S)===JSON.stringify(["exside:Expand the right panel","ctx:Context","drw:Drawings · 3 on US500","lay:Layers"]),"strip: expand, Context, Drawings (count), Layers: "+S.join(" | "));
  ok((P.$('[data-exrs="drw"] [data-exdn]')||{}).textContent==="3"&&!P.$('[data-exrs="drw"] [data-exdn]').hidden,"strip Drawings badge = 3");
  const L0=P.ls("sfpExL"),B0=P.ls("sfpExB");P.close();
  P=await open({ls:{sfpExSym:"US500",sfpExSide:"",sfpExRTab:"drw"}});
  ok(!!P.$("aside.exstrip"),"reload: still collapsed");
  for(const k of ["ctx","drw","lay"]){const Q2=await open({ls:{sfpExSym:"US500",sfpExSide:"",sfpExRTab:"ctx"}});await Q2.click('[data-exrs="'+k+'"]');
    ok(!!Q2.$("aside.exrpn")&&Q2.ls("sfpExSide")==="1"&&Q2.ls("sfpExRTab")===k&&Q2.$('.exrt [data-exrt="'+k+'"]').getAttribute("aria-selected")==="true"&&Q2.errs.length===0,"strip "+k+": opens the panel at that tab (sfpExSide 1, sfpExRTab "+k+")");Q2.close()}
  await P.key("]");
  ok(!!P.$("aside.exrpn")&&P.ls("sfpExSide")==="1"&&P.$('.exrt [data-exrt="drw"]').getAttribute("aria-selected")==="true","`]` expands, on the remembered tab (Drawings)");
  await P.key("]");ok(!!P.$("aside.exstrip")&&P.ls("sfpExSide")==="","`]` collapses again");
  await P.click('aside.exstrip [data-act="exside"]');ok(!!P.$("aside.exrpn")&&P.ls("sfpExSide")==="1","strip expand button opens it");
  ok(P.ls("sfpExL")===L0&&P.ls("sfpExB")===B0,"left and bottom keys untouched by the right panel");
  ok(P.errs.length===0,"no page errors");P.close();
  P=await open({ls:{sfpExSym:"US500",sfpExRTab:"lay"}});P.close();P=await open({ls:{sfpExSym:"US500",sfpExRTab:"bogus"}});
  ok(P.$('.exrt [data-exrt="ctx"]').getAttribute("aria-selected")==="true","an unknown stored tab falls back to Context");P.close();
  // the 8 states x 3 tabs, and Focus from each
  const bad8=[];let n8=0;
  for(const L of [0,1])for(const Rr of [0,1])for(const Bb of [0,1])for(const t of (Rr?["ctx"]:["ctx","drw","lay"])){
    const Q3=await open({ls:{sfpExSym:"US500",sfpExL:L?"1":"",sfpExSide:Rr?"":"1",sfpExB:Bb?"1":"",sfpExRTab:t}});n8++;const g=Q3.$(".exw2"),lab=""+L+Rr+Bb+" "+t;
    const exp=g&&g.classList.contains(Rr?"exsc":"exsb")&&g.classList.contains("exbc")===!!Bb&&Q3.d.getElementById("shell").classList.contains("exl")===!!L&&!!Q3.$(Rr?"aside.exside.exstrip":"aside.exside.exrpn")&&(Rr||Q3.$('.exrt [data-exrt="'+t+'"]').getAttribute("aria-selected")==="true");
    if(!exp||Q3.errs.length)bad8.push(lab+(Q3.errs.length?" errors: "+Q3.errs.join(";"):" classes"));
    const cls=g.className,side=Q3.$("aside.exside").outerHTML;await Q3.key("f");const inF=Q3.$(".exw2").classList.contains("focus");await Q3.key("f");
    if(!inF||Q3.$(".exw2").className!==cls||Q3.$("aside.exside").outerHTML!==side||Q3.ls("sfpExSide")!==(Rr?"":"1")||Q3.errs.length)bad8.push(lab+" Focus round trip");Q3.close()}
  ok(bad8.length===0&&n8===16,"8 left/right/bottom states (open right panel x 3 tabs): 16 pages, 0 errors, expected grid / shell classes and panel; Focus and back restores classes, panel and keys"+(bad8.length?"; bad: "+bad8.join(" | "):""));
  // base and candidate agree on the grid in all 8 states (the panel's box is unchanged)
  const gbad=[];
  for(const L of [0,1])for(const Rr of [0,1])for(const Bb of [0,1]){const ls={sfpExSym:"US500",sfpExL:L?"1":"",sfpExSide:Rr?"":"1",sfpExB:Bb?"1":""};
    const X=await open({html:BHTML,ls}),Y=await open({ls});const cx=X.$(".exw2").className+"|"+X.d.getElementById("shell").className,cy=Y.$(".exw2").className+"|"+Y.d.getElementById("shell").className;
    const sig=Z=>JSON.stringify([...Z.d.querySelectorAll("#side *")].map(e=>e.tagName+[...e.attributes].filter(a=>/^(data-|class$|role$)/.test(a.name)).map(a=>a.name+"="+(a.name==="class"?a.value.replace(/^(mkp|mkq)( .*)?$/,"$1"):a.value)).join(" ")));
    if(cx!==cy||sig(X)!==sig(Y))gbad.push(""+L+Rr+Bb);X.close();Y.close()}
  ok(gbad.length===0,"all 8 states: same grid and shell classes and the same left-column elements / hooks as the base (watchlist prices load in the background, so their text and up / down / n/a state are left to run_all's byte check); the right column keeps its box"+(gbad.length?"; differ: "+gbad.join(" "):""));
  const PRESS=/\.exw2 \.exside\{grid-column:2;grid-row:2;width:auto;min-height:0\}/,STRIP=/\.exw2 \.exside\.exstrip\{grid-column:2;grid-row:2\/4\}/,COL=/\.exw2\.exsb\{grid-template-columns:minmax\(0,1fr\) 290px\}/,COL40=/\.exw2\.exsc\{grid-template-columns:minmax\(0,1fr\) 40px\}/;
  ok([PRESS,STRIP,COL,COL40].every(re=>re.test(HTML)&&re.test(BHTML)),"the column's grid rules (290 px open, 40 px strip, rows) are the base's, unchanged");

  console.log("\n"+(n-fails)+" passed, "+fails+" failed");process.exit(fails?1:0);
})().catch(e=>{console.error("CRASH",e&&e.message,e&&e.stack);process.exit(1)});

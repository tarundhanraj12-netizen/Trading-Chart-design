// calendar_list.js <app.html> <base.html>: focused checks of the Calendar tab (view "cal"), the reading-list design (no chart).
// <base.html> is the app before the redesign (claude/week-timeline); its ecHtml output is the reference for the rows and the Be active windows.
// Same fake world as render.js / week_timeline.js (fixed clock 2026-12-15 08:10 New York, fixture db and calendar files), plus per-open clocks,
// window widths, Inter's real advance widths for measureText (inter-metrics.json), and a list width for the overflow estimates.
// Checks: rows field by field against the old ecHtml for All and every asset, Low off and on (USOIL's Crude Oil Inventories is the one approved addition);
// Be active windows against the old activeHtml; day sections, section collapse, Focus and the strips persisting in mdCalUi; week navigation; the now line
// at Tue 08:00, the weekend, Friday after close, a past week and the next week; earnings inline, holidays, the sync and error notes; no "undefined" / "NaN" /
// "null" text; text of 11 px or more; nothing overflows at 574, 828 and 1000 px of list width; no page errors.
"use strict";
const fs=require("fs"),path=require("path");
const {JSDOM,VirtualConsole}=require("jsdom");
const APP=process.argv[2],BASE=process.argv[3];
if(!APP||!BASE){console.error("usage: node calendar_list.js <app.html> <base.html>");process.exit(2)}
const HTML=fs.readFileSync(APP,"utf8"),BHTML=fs.readFileSync(BASE,"utf8");
const FIX=JSON.parse(fs.readFileSync(path.join(__dirname,"fixture.json"),"utf8"));
const M=JSON.parse(fs.readFileSync(path.join(__dirname,"inter-metrics.json"),"utf8"));
const textW=(s,px,wt)=>{const m=M[wt>=700?700:wt>=600?600:wt>=500?500:400];let w=0;for(const ch of String(s))w+=(m[ch]!=null?m[ch]:m["0"]);return w*px};
const NOW=Date.parse(FIX.now);
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
const CALF="~/TradingCharts/forexfactory_calendar_ET.csv",EARNF="~/TradingCharts/earnings_calendar_ET.csv";
let CUR=null;process.on("unhandledRejection",e=>{if(CUR)CUR("unhandledrejection",e)});process.on("uncaughtException",e=>{if(CUR)CUR("uncaught",e)});

function makeClaude(win,o){
  const clone=v=>v===undefined?undefined:JSON.parse(JSON.stringify(v));
  const store=clone(FIX.db),subs=[],files={},writes=[];
  files[CALF]=FIX.calendarHeader+"\n"+FIX.calendar.join("\n")+"\n";files[EARNF]=FIX.earningsHeader+"\n"+FIX.earnings.join("\n")+"\n";
  if(o.db)o.db(store);if(o.files)o.files(files);
  const later=f=>Promise.resolve().then(f),fire=()=>subs.slice().forEach(f=>{try{f()}catch(e){}});
  const colDocs=c=>Object.keys(store).filter(k=>k.slice(0,k.indexOf("/"))===c).sort().map(k=>({id:k.slice(k.indexOf("/")+1),exists:true,data:()=>clone(store[k])}));
  const sub=f=>{later(()=>{subs.push(f);f()});return()=>{}};
  const db={doc:p=>({onSnapshot:cb=>sub(()=>cb({id:p.split("/")[1],exists:p in store,data:()=>clone(store[p])})),get:()=>later(()=>({id:p.split("/")[1],exists:p in store,data:()=>clone(store[p])})),
      set:v=>later(()=>{writes.push(p);store[p]=clone(v);fire()}),update:v=>later(()=>{writes.push(p);store[p]=Object.assign(store[p]||{},clone(v));fire()}),delete:()=>later(()=>{writes.push(p);delete store[p];fire()})}),
    collection:c=>({onSnapshot:cb=>sub(()=>cb({docs:colDocs(c),size:colDocs(c).length}))})};
  const nf=p=>{const e=new win.Error("not_found: "+p);e.code="not_found";return e};
  const desktop={fs:{readFile:(p,enc)=>later(()=>{const v=files[p];if(v===undefined)throw nf(p);return v}),writeFile:(p,d)=>later(()=>{files[p]=d}),exists:p=>later(()=>p in files),mkdir:()=>later(()=>{})},
    permissions:{state:async()=>"granted",request:async()=>({"full-access":"granted"})},app:{dock:{setIcon:async()=>{}}},window:{setOptions:async()=>{}}};
  return {use:n=>Promise.resolve(n==="db"?db:n==="desktop"?(o.noDesk?null:desktop):null),store,writes,files};
}
async function open(o){o=o||{};const errs=[];const log=(k,e)=>errs.push(k+": "+(e&&e.message?e.message:String(e)).slice(0,200));CUR=log;
  const vc=new VirtualConsole();vc.on("jsdomError",e=>log("jsdomError",e&&e.detail&&e.detail.message?e.detail:e));vc.on("error",(...a)=>log("console.error",a.map(String).join(" ")));
  const clk={t:o.now?Date.parse(o.now):NOW},ticks=[],vw=o.vw||1440,scrolls=[];let LW=o.lw||0;
  const dom=new JSDOM(o.base?BHTML:HTML,{url:"https://app.local/market-desk.html",runScripts:"dangerously",pretendToBeVisual:true,virtualConsole:vc,beforeParse(w){
    const RD=w.Date;function FD(...a){if(!new.target)return new RD(clk.t).toString();return a.length?new RD(...a):new RD(clk.t)}FD.prototype=RD.prototype;FD.now=()=>clk.t;FD.UTC=RD.UTC;FD.parse=RD.parse;w.Date=FD;
    Object.defineProperty(w,"innerWidth",{value:vw,configurable:true});Object.defineProperty(w,"innerHeight",{value:o.vh||900,configurable:true});
    w.localStorage.clear();w.localStorage.setItem("sfpView","cal");for(const k in (o.ls||{}))w.localStorage.setItem(k,o.ls[k]);if(process.env.MD_M22!=="strict"&&!(o.ls&&"sfpSideCal" in o.ls))w.localStorage.setItem("sfpSideCal","1");/* M22: the left column open, as wide as before */
    const SI=w.setInterval.bind(w);w.setInterval=(f,ms,...x)=>{if(ms===60000){ticks.push(f);return 0}return SI(f,ms,...x)};
    w.LightweightCharts={createChart:()=>new Proxy({},{get:()=>()=>({})})};
    w.fetch=()=>Promise.resolve({ok:false,status:404,json:async()=>({}),text:async()=>""});
    w.ResizeObserver=class{observe(){}unobserve(){}disconnect(){}};w.IntersectionObserver=class{observe(){}unobserve(){}disconnect(){}takeRecords(){return[]}};
    w.matchMedia=q=>({matches:false,media:q,addEventListener(){},removeEventListener(){},addListener(){},removeListener(){}});
    w.Element.prototype.scrollIntoView=function(){};w.scrollTo=o2=>{scrolls.push(["window",o2&&o2.top])};w.HTMLElement.prototype.scrollTo=function(o2){scrolls.push([this.id||this.className,o2&&o2.top])};
    w.requestAnimationFrame=cb=>w.setTimeout(()=>cb(clk.t),16);w.cancelAnimationFrame=()=>{};
    const ctx=new Proxy({measureText:t=>({width:String(t).length*6}),createLinearGradient:()=>({addColorStop(){}}),getImageData:()=>({data:new Uint8ClampedArray(4)}),getLineDash:()=>[]},{get(t,k){return k in t?t[k]:()=>{}},set(){return true}});
    w.HTMLCanvasElement.prototype.getContext=function(){return ctx};w.HTMLCanvasElement.prototype.toDataURL=function(){return"data:image/png;base64,"};
    /* Inter's real advance widths for the app's text measure (wtTw) */
    w.OffscreenCanvas=function(){return{getContext:()=>{const c={font:"",measureText(s){const m=/^(\d+) ([\d.]+)px/.exec(c.font)||[0,400,13];return{width:textW(s,+m[2],+m[1])}}};return c}}};
    /* the list's own width (jsdom has no layout): only .el-lsec reports one */
    Object.defineProperty(w.HTMLElement.prototype,"clientWidth",{configurable:true,get(){return LW&&this.classList&&this.classList.contains("el-lsec")?LW:0}});
    w.claude=makeClaude(w,o)}});
  const w=dom.window,d=w.document,main=()=>d.getElementById("main");
  const settle=async()=>{const t0=Date.now();let last=main()?main().innerHTML:"",st=Date.now();while(Date.now()-t0<15000){await sleep(60);const c=main()?main().innerHTML:"";if(c!==last){last=c;st=Date.now()}else if(Date.now()-st>=500)return}};
  await settle();
  return {w,d,errs,settle,$:s=>d.querySelector(s),$$:s=>[...d.querySelectorAll(s)],
    click:async s=>{const el=typeof s==="string"?d.querySelector(s):s;if(!el)throw new Error("not found: "+s);el.click();await settle()},
    clickNow:s=>{const el=typeof s==="string"?d.querySelector(s):s;if(!el)throw new Error("not found: "+s);el.click()},
    tick:async()=>{for(const f of ticks)f();await settle()},setLW:v=>{LW=v},setNow:iso=>{clk.t=Date.parse(iso)},scrolls,
    /* evaluate inside the page (a script element sees the app's top-level const bindings; window.eval does not) */
    ev:x=>{const sc=d.createElement("script");sc.textContent="document.documentElement.setAttribute('data-ev',JSON.stringify((function(){return ("+x+")})()))";d.body.appendChild(sc);sc.remove();const r=d.documentElement.getAttribute("data-ev");d.documentElement.removeAttribute("data-ev");return r==null||r==="undefined"?undefined:JSON.parse(r)},
    ui:()=>JSON.parse(w.localStorage.getItem("mdCalUi")||"null"),close:()=>{CUR=null;w.close()}};
}
let fails=0,n=0;const ok=(c,m)=>{n++;if(c)console.log("  ok  ",m);else{fails++;console.log("  FAIL",m)}};
const T=e=>e?e.textContent.replace(/\s+/g," ").trim():"";
function bad(P){const m=P.d.getElementById("main"),t=m.textContent,at=[...m.querySelectorAll("*")].flatMap(e=>["title","aria-label","data-a","data-d","data-k"].map(k=>e.getAttribute(k)||"")).join(" ");
  return [/\bundefined\b/,/\bNaN\b/,/\bnull\b/,/\bInfinity\b/,/\[object/].filter(r=>r.test(t)||r.test(at)).map(String)}
const to24=t=>{const m=/^(\d+):(\d\d)(am|pm)$/.exec(t);if(!m)return t;const h=+m[1]%12+(m[3]==="pm"?12:0);return String(h).padStart(2,"0")+":"+m[2]};
const auc=s=>s.replace(/^([\d.]+)\|([\d.]+)$/,"$1%·$2×");
/* the old table, as rows */
function oldRows(P){const out=[];let date="",last="";
  for(const tr of P.$$(".ec-tb tbody tr")){if(tr.classList.contains("ec-dh")){date=tr.id.slice(3);last="";continue}if(!tr.classList.contains("ec-r"))continue;
    const td=[...tr.children],tm=T(td[0]);if(tm)last=tm;const ev=td[3].cloneNode(true);ev.querySelectorAll(".ec-tag").forEach(x=>x.remove());
    out.push({date,time:to24(last),cc:T(td[1]),imp:td[2].getAttribute("title"),ev:T(ev),auct:!!td[3].querySelector(".ec-tag"),ac:auc(T(td[4])),fc:auc(T(td[5])),pv:auc(T(td[6]))})}
  return out}
/* the new list, read back into the old row's fields */
function newRows(P){const out=[];let last="";
  for(const tb of P.$$(".el-et tbody.el-day")){const date=tb.id.slice(3);last="";
    for(const tr of tb.querySelectorAll("tr.el-r")){const tm=tr.querySelector("td.tm");if(tm){const s=tm.cloneNode(true);s.querySelectorAll(".el-tw2").forEach(x=>x.textContent=" "+x.textContent);last=T(s).replace(/^All day$/,"All Day")}
      const im=tr.querySelector("td.im").getAttribute("title"),earn=tr.classList.contains("earn"),ev=tr.querySelector("td.ev").cloneNode(true),ix=ev.querySelector(".el-ix");
      const tags=[...ev.querySelectorAll(".el-tag")].map(T);ev.querySelectorAll(".el-tag,.el-ix").forEach(x=>x.remove());
      const cc=T(tr.querySelector("td.cc"));
      if(earn){const cap=tr.querySelector("td.el-cap b");out.push({date,time:last,cc:T(ix).split(" · ").join(""),imp:"Earnings",ev:T(ev).replace(/ earnings$/,"")+" ("+cc+") earnings",auct:false,ac:"",fc:cap?"cap "+T(cap):"",pv:"",low:false})}
      else out.push({date,time:last,cc,imp:im.replace(/ impact$/,""),ev:T(ev),auct:tags.includes("auction"),ac:T(tr.querySelector("td.ac")),fc:T(tr.querySelector("td.fc")),pv:T(tr.querySelector("td.pv")),low:tags.includes("Low")})}}
  return out}
const rowKey=r=>[r.date,r.time,r.cc,r.imp,r.ev,r.auct,r.ac,r.fc,r.pv].join(" | ");
const oldWins=P=>P.$$(".bact li").map(li=>{const s=li.cloneNode(true),sm=s.querySelector("small");const ev=T(sm);sm.remove();return T(s).replace(/\s+/g," ")+" | "+ev});
const newWins=P=>P.$$(".el-bal li").map(li=>{const s=li.cloneNode(true),sm=s.querySelector("small");const ev=T(sm);sm.remove();const d=s.querySelector(".d");const dd=T(d);d.remove();return (dd+" "+T(s)).replace(/\s+/g," ")+" | "+ev});
const ASSETS=["EURUSD","GBPUSD","USDJPY","AUDUSD","USDCHF","NZDUSD","XAUUSD","USOIL","US100","US500","US30","DXY"];
const LS=(o)=>Object.assign({sfpAiHide:"1"},o||{});

(async()=>{
  /* 1. rows and Be active windows against the old ecHtml / activeHtml, for All and every asset, Low off and on, three weeks */
  console.log("== rows and windows against the old Calendar ("+path.basename(BASE)+")");
  let A=await open({vw:1920,ls:LS({mdCalUi:JSON.stringify({lc:true,rc:true})})}),B=await open({base:true,vw:1920});
  ok(A.$("section.ec.el"),"the tab root keeps class ec");ok(!A.$(".el-main canvas, .el-main .wt-tl, .el-main svg polyline"),"no chart in the tab");
  ok(A.$$(".el-wl").length===13&&A.$$(".el-wl").every((b,i)=>i===0||b.querySelector("svg.wt-bdg use")),"Markets lists All + 12 assets, each with its badge ("+A.$$(".el-wl").length+")");
  const assetsShown=A.$$(".el-wl").map(b=>b.dataset.a).slice(1).sort().join(),oldAs=B.$$('[data-cx="asset"]').map(b=>b.dataset.a).filter(a=>a!=="All").sort().join();ok(assetsShown===oldAs,"the same assets as the old asset filter");
  let rowFails=[],winFails=[],combos=0,nRows=0,nWins=0;
  for(const wk of [0,-7,7]){
    if(wk){await A.click('[data-cx="wk"][data-n="'+wk+'"]');await B.click('[data-cx="wk"][data-n="'+wk+'"]')}
    for(const low of [0,1]){
      if(low!==(A.$('[data-cx="imp"][data-k="Low"]').getAttribute("aria-pressed")==="true"?1:0))await A.click('[data-cx="imp"][data-k="Low"]');
      if(low!==(B.$('[data-cx="imp"][data-k="Low"]').getAttribute("aria-pressed")==="true"?1:0))await B.click('[data-cx="imp"][data-k="Low"]');
      for(const a of ["All"].concat(ASSETS)){combos++;A.clickNow('[data-cx="asset"][data-a="'+a+'"]');B.clickNow('[data-cx="asset"][data-a="'+a+'"]');
        const o=oldRows(B),nw=newRows(A),extra=nw.filter(r=>r.low),keep=nw.filter(r=>!r.low);
        nRows+=o.length;const ko=o.map(rowKey).join("\n"),kn=keep.map(rowKey).join("\n");
        if(ko!==kn){const ol=ko.split("\n"),nl=kn.split("\n");let i=0;while(ol[i]===nl[i])i++;rowFails.push("wk"+wk+" low"+low+" "+a+": old "+ol.length+" new "+nl.length+" first diff #"+i+"\n      old: "+ol[i]+"\n      new: "+nl[i])}
        const wantExtra=a==="USOIL"&&!low&&wk===0;
        if(wantExtra!==(extra.length>0)||(wantExtra&&!(extra.length===1&&/Crude Oil Inventories/.test(extra[0].ev)&&extra[0].time==="10:30"&&extra[0].imp==="Low")))rowFails.push("wk"+wk+" low"+low+" "+a+": tagged Low rows "+JSON.stringify(extra.map(r=>r.ev)));
        if(a!=="All"){nWins+=oldWins(B).length;const ow=oldWins(B).join("\n"),nwn=newWins(A).join("\n");if(ow!==nwn)winFails.push("wk"+wk+" low"+low+" "+a+"\n      old: "+ow.split("\n").slice(0,3).join(" // ")+"\n      new: "+nwn.split("\n").slice(0,3).join(" // "));
          const on=T(B.$(".ec-note")),nn=T(A.$(".el-notes .el-an"));if(on!==nn)rowFails.push("note "+a+": old "+on+" | new "+nn)}
        else if(A.$(".el-bal"))winFails.push("All shows windows")}}
    if(wk)await A.click('[data-cx="wk"][data-n="0"]'),await B.click('[data-cx="wk"][data-n="0"]')}
  ok(!rowFails.length,"rows match the old ecHtml field by field ("+nRows+" rows) in "+combos+" views (All + 12 assets × Low off/on × this, last and next week; USOIL Crude Oil Inventories is the one addition)"+(rowFails.length?"\n    "+rowFails.slice(0,4).join("\n    "):""));
  ok(!winFails.length&&nWins>0,"Be active windows ("+nWins+") (day, times, Now / Next, events) match the old activeHtml for every asset and week"+(winFails.length?"\n    "+winFails.slice(0,3).join("\n    "):""));
  ok(!A.errs.length&&!B.errs.length,"no page errors ("+A.errs.concat(B.errs).slice(0,2).join(" | ")+")");
  /* USOIL detail, auctions, earnings, holidays */
  await A.click('[data-cx="imp"][data-k="Low"]');if(A.$('[data-cx="imp"][data-k="Low"]').getAttribute("aria-pressed")==="true")await A.click('[data-cx="imp"][data-k="Low"]');
  await A.click('[data-cx="asset"][data-a="USOIL"]');
  const crude=A.$$("tr.el-r").find(tr=>/Crude Oil Inventories/.test(T(tr)));ok(crude&&T(crude.querySelector(".el-wtag"))==="Low"&&crude.classList.contains("lo"),"USOIL, Low off: Crude Oil Inventories shows, tagged Low");
  ok(!A.$$("tr.el-r").some(tr=>/NAHB|Business Inventories/.test(T(tr))),"USOIL, Low off: other low-impact releases stay hidden");
  await A.click('[data-cx="asset"][data-a="US100"]');
  const au=A.$$("tr.el-r").find(tr=>/Bond Auction/.test(T(tr)));ok(au&&T(au.querySelector("td.pv"))==="4.69%·2.4×"&&au.querySelector(".el-auc")&&T(au.querySelector(".el-tag"))==="auction","US100, Low off: the auction shows as 4.69% · 2.4× with its tag");
  const tue=A.$("#ec-2026-12-15"),len=A.$$("#ec-2026-12-15 tr.el-r.earn");ok(len.length===0,"US100: Lennar (US500 only) is not listed");
  await A.click('[data-cx="asset"][data-a="All"]');
  const wed=[...A.$("#ec-2026-12-16").querySelectorAll("tr.el-r")];ok(wed.some(tr=>tr.classList.contains("earn")&&T(tr.querySelector(".el-tk"))==="ORCL"&&/cap\s*\$450B/.test(T(tr)))&&wed.findIndex(tr=>/ORCL/.test(T(tr)))>wed.findIndex(tr=>/FOMC Press/.test(T(tr))),"earnings sit inline in their day, in time order (Oracle after the FOMC, cap $450B)");
  ok(A.$$("#ec-2026-12-16 tr.el-r.earn").length===2&&A.$("#ec-2026-12-16 tr.el-r.earn td.tm")&&/After\s*close/.test(T(A.$("#ec-2026-12-16 tr.el-r.earn td.tm"))),"one After close time for the two Wednesday reports");
  const hol=wed[0];ok(hol&&hol.classList.contains("hol")&&T(hol.querySelector("td.tm"))==="All day"&&/ZAR/.test(T(hol))&&/Day of Reconciliation/.test(T(hol)),"the holiday is an All day row (ZAR, Day of Reconciliation)");
  ok(T(A.$("#ec-2026-12-17 tr.el-r td.tm"))==="Tentative","BOJ reads Tentative on the time rail");
  const times=A.$$("#ec-2026-12-15 td.tm").map(T);ok(times.length===new Set(times).size,"the time rail shows each time once per day ("+times.join(", ")+")");
  ok(A.$("thead th.tm")&&A.$$(".el-et thead th").map(T).slice(0,7).join("|")==="Time||Cur.|Event|Actual|Forecast|Previous","the column heads: Time · impact · Cur. · Event · Actual · Forecast · Previous");
  A.close();B.close();

  /* 2. layout state: day sections, section collapse, the strips, Focus; persisted in mdCalUi */
  console.log("== layout state and persistence");
  let P=await open({vw:1440,ls:LS()});
  ok(P.ui()===null,"nothing saved before the first change");
  ok(P.$("#ec-2026-12-14").classList.contains("fold")&&P.$("#ec-2026-12-13").classList.contains("fold")&&!P.$("#ec-2026-12-15").classList.contains("fold"),"past days of this week start folded, today open");
  ok(/Empire State 4\.5 \(fc 3\.2\)/.test(T(P.$("#ec-2026-12-14 .el-ds"))),"a folded day reads as its results with forecasts ("+T(P.$("#ec-2026-12-14 .el-ds"))+")");
  ok(P.$("section.ec.el").classList.contains("el-rc-off")&&!P.$("section.ec.el").classList.contains("el-lc-off"),"first visit at 1440: Markets open, Be active as its strip");
  await P.click('[data-cx="day"][data-d="2026-12-14"]');ok(!P.$("#ec-2026-12-14").classList.contains("fold")&&P.ui().days["2026-12-14"]===false,"opening a past day saves it");
  await P.click('[data-cx="day"][data-d="2026-12-16"]');ok(P.$("#ec-2026-12-16").classList.contains("fold")&&P.ui().days["2026-12-16"]===true,"folding a coming day saves it");
  ok(P.$('[data-cx="day"][data-d="2026-12-16"]').getAttribute("aria-expanded")==="false","the day button reports aria-expanded");
  await P.click('[data-cx="jump"][data-d="2026-12-16"]');ok(!P.$("#ec-2026-12-16").classList.contains("fold"),"the day strip opens a folded day it jumps to");
  ok(P.$$(".el-djb").length===7&&/1\s*$|1/.test(T(P.$('[data-cx="jump"][data-d="2026-12-13"]'))),"the day strip has 7 days with counts");
  await P.click('[data-cx="tog"][data-s="mkts"]');ok(P.$("#el-s-mkts").classList.contains("off")&&P.ui().off.mkts===true,"Markets folds to its header line, saved");
  await P.click('[data-cx="col"][data-c="lc"][data-o="0"]');ok(P.$("section.ec.el").classList.contains("el-lc-off")&&P.ui().lc===false&&P.$('.el-lc [data-cx="col"][data-o="1"]'),"Markets folds to its strip, saved");
  await P.click('[data-cx="open"][data-s="act"]');ok(!P.$("section.ec.el").classList.contains("el-rc-off")&&P.ui().rc===true&&P.$("#el-s-act"),"the Be active strip opens its column");
  /* Focus (T-20): folds both columns and hides Claude on the Calendar only; never writes sfpAiHide; not saved */
  const shellAi=Q=>Q.$("#shell").classList.contains("aihide"),aiLS=Q=>Q.w.localStorage.getItem("sfpAiHide"),fon=Q=>Q.$('[data-cx="focus"]').getAttribute("aria-pressed")==="true";
  await P.click('[data-cx="focus"]');let u=P.ui();
  ok(P.$("section.ec.el").classList.contains("el-lc-off")&&P.$("section.ec.el").classList.contains("el-rc-off")&&fon(P)&&shellAi(P),"Focus folds both columns and the Claude panel is hidden");
  ok(u.focus===undefined&&u.pre===undefined&&u.lc===false&&u.rc===true,"Focus is not saved: mdCalUi keeps the columns as they were before it "+JSON.stringify({lc:u.lc,rc:u.rc,focus:u.focus}));
  P.close();
  P=await open({vw:1440,ls:LS({mdCalUi:JSON.stringify(u)})});
  ok(!fon(P)&&P.$("section.ec.el").classList.contains("el-lc-off")&&!P.$("section.ec.el").classList.contains("el-rc-off"),"a reload starts with Focus off and the columns as they were before it");
  ok(!P.$("#ec-2026-12-14").classList.contains("fold")&&!P.$("#ec-2026-12-16").classList.contains("fold"),"day choices survive a reload");
  await P.click('[data-cx="focus"]');await P.click('[data-cx="focus"]');u=P.ui();ok(!fon(P)&&u.lc===false&&u.rc===true&&!P.$("section.ec.el").classList.contains("el-rc-off")&&P.$("#el-s-act"),"Focus off brings back the columns as they were");
  ok(aiLS(P)==="1"&&shellAi(P),"Focus off leaves the app-wide Claude setting as it was (hidden)");
  P.close();
  P=await open({vw:1440,ls:{mdCalUi:JSON.stringify({lc:true,rc:false})}});
  ok(!shellAi(P)&&!fon(P),"Claude shown before Focus");
  await P.click('[data-cx="focus"]');ok(shellAi(P)&&aiLS(P)===null,"Focus hides a shown Claude panel without writing sfpAiHide");
  await P.click('.mdnav [data-view-go="review"]');ok(P.w.localStorage.getItem("sfpView")==="review"&&!shellAi(P)&&aiLS(P)===null,"on Review the Claude panel shows (Focus belongs to the Calendar)");
  await P.click('.mdnav [data-view-go="cal"]');ok(P.$("section.ec.el")&&!shellAi(P)&&!fon(P),"back on the Calendar: Focus ended when the tab was left (T-20), Claude shown");
  ok(P.ui().lc===true&&P.ui().rc===false,"and the columns are as they were before Focus "+JSON.stringify(P.ui()));
  await P.click('[data-cx="focus"]');ok(shellAi(P)&&fon(P),"Focus on");
  /* the Calendar shows no Show Claude button; the app's aihide action is driven by an injected one */
  const sc=P.d.createElement("button");sc.type="button";sc.dataset.act="aihide";P.d.body.appendChild(sc);await P.click(sc);ok(!shellAi(P)&&!fon(P)&&!aiLS(P)&&P.ui().focus===undefined,"Show Claude during Focus ends Focus and shows the panel (the aihide action is guarded)");
  await P.click('[data-cx="focus"]');ok(shellAi(P)&&fon(P),"Focus on again");
  await P.click('.el-lc [data-cx="col"][data-o="1"]');ok(!shellAi(P)&&!fon(P)&&aiLS(P)===null,"Expand on a folded strip during Focus ends Focus and brings Claude back as it was before Focus");
  P.close();
  P=await open({vw:1440,ls:LS({mdCalUi:JSON.stringify({lc:true,rc:false})})});
  await P.click('[data-cx="focus"]');await P.click('.el-rc [data-cx="col"][data-o="1"]');ok(!fon(P)&&shellAi(P)&&aiLS(P)==="1"&&!P.$("section.ec.el").classList.contains("el-rc-off"),"Expand during Focus with Claude hidden before it: Claude stays hidden, the column opens");
  P.close();
  P=await open({vw:1440,ls:{mdCalUi:JSON.stringify({lc:true,rc:true,focus:true,pre:{lc:true,rc:true,ai:false}})}});
  ok(!fon(P)&&!shellAi(P),"a Focus saved by an earlier build is ignored");P.close();
  P=await open({vw:1440,ls:LS({mdCalUi:'{"lc":"x","days":{"bad":1,"2026-12-14":"y"},"off":[]}'})});ok(P.$("section.ec.el")&&!P.errs.length,"bad saved state is ignored");P.close();
  /* auto-fold: the centre would be under 560 px */
  const sx=Q=>Q.$("section.ec.el").classList,cwN=Q=>Q.ev("elLayout().cw");
  P=await open({vw:1440,ls:{mdCalUi:JSON.stringify({lc:true,rc:true})}});
  ok(sx(P).contains("el-lc-off")&&sx(P).contains("el-rc-off")&&cwN(P)>=560,"1440 with the Claude panel: both columns fold to strips (list "+cwN(P)+" px)");
  await P.click('.el-lc [data-cx="col"][data-o="1"]');ok(sx(P).contains("el-lc-ovl")&&P.$(".el-lc.el-ovl .el-full")&&sx(P).contains("el-rc-off")&&!P.$(".el-rc .el-full")&&cwN(P)>=560,"1440 with Claude: Markets opened by hand lays over the list, Be active stays folded, the list keeps "+cwN(P)+" px");
  await P.click('.el-rc [data-cx="col"][data-o="1"]');ok(sx(P).contains("el-rc-ovl")&&P.$(".el-rc.el-ovl .el-full")&&!P.$(".el-lc .el-full")&&cwN(P)>=560,"then Be active opened: Markets folds for room, Be active lays over, the list keeps "+cwN(P)+" px");
  P.close();
  P=await open({vw:1300,ls:LS({mdCalUi:JSON.stringify({lc:true,rc:false})})});
  ok(!sx(P).contains("el-lc-off")&&sx(P).contains("el-rc-off")&&cwN(P)>=560,"1300, Claude hidden: Markets open, Be active folded (list "+cwN(P)+" px)");
  await P.click('.el-rc [data-cx="col"][data-o="1"]');ok(!sx(P).contains("el-rc-off")&&!sx(P).contains("el-rc-ovl")&&sx(P).contains("el-lc-off")&&!sx(P).contains("el-lc-ovl")&&cwN(P)>=560&&P.ui().lc===true,"opening Be active folds Markets for room (no overlay; Markets' own choice kept), list "+cwN(P)+" px");
  await P.click('.el-lc [data-cx="col"][data-o="1"]');ok(!sx(P).contains("el-lc-off")&&sx(P).contains("el-rc-off")&&cwN(P)>=560,"opening Markets again folds Be active (one hand-opened column at a time)");
  P.close();
  P=await open({vw:800,ls:{mdCalUi:JSON.stringify({lc:false,rc:false})}});ok(P.$("section.ec.el.el-narrow")&&P.$("#el-s-mkts")&&P.$("#el-s-act")&&!P.$('[data-cx="col"]'),"under 900 px both columns show below the list, with no fold buttons");P.close();

  /* 3. week navigation */
  console.log("== week navigation");
  P=await open({vw:1440,ls:LS()});
  ok(T(P.$(".el-wkl"))==="13–19 Dec 2026ET"&&P.$('[data-cx="wk"][data-n="0"]').getAttribute("aria-pressed")==="true","this week: 13–19 Dec 2026, This week pressed");
  await P.click('[data-cx="wk"][data-n="7"]');ok(T(P.$(".el-wkl"))==="20–26 Dec 2026ET"&&P.$('[data-cx="wk"][data-n="0"]').getAttribute("aria-pressed")==="false","next week: 20–26 Dec");
  ok(P.$$("tr.el-r").length===3&&/Christmas Day/.test(T(P.$("#ec-2026-12-25"))),"next week lists its releases (GDP, Durable Goods, Christmas)");
  await P.click('[data-cx="wk"][data-n="-7"]');await P.click('[data-cx="wk"][data-n="-7"]');ok(T(P.$(".el-wkl"))==="6–12 Dec 2026ET"&&P.$$("tr.el-r").length===4,"last week: 6–12 Dec, 4 releases");
  ok(!P.$$(".el-day.fold").length&&P.$$(".el-day.past").length===7,"a past week is all past days, none folded");
  await P.click('[data-cx="wk"][data-n="0"]');ok(T(P.$(".el-wkl"))==="13–19 Dec 2026ET","This week comes back");
  ok(!bad(P).length,"no undefined / NaN / null text "+bad(P).join(" "));P.close();

  /* 4. the now line, by clock */
  console.log("== the now line");
  const nowCase=async(now,ls,wk)=>{const Q=await open({now,vw:1440,ls:LS(ls)});if(wk)await Q.click('[data-cx="wk"][data-n="'+wk+'"]');return Q};
  P=await nowCase("2026-12-15T13:00:00Z",{sfpCal:JSON.stringify({asset:"US100",imp:{High:1,Medium:1,Low:0,Holiday:1,Earn:1}})});
  let nw=P.$(".el-nowr");ok(nw&&T(nw)==="Now 08:00US100 window open 08:00–08:30 · next release in 30 min","Tue 08:00, US100: "+T(nw));
  ok(nw&&nw.closest("tbody").id==="ec-2026-12-15"&&nw.previousElementSibling.classList.contains("el-dh")&&/08:30/.test(T(nw.nextElementSibling.querySelector("td.tm"))),"US100: the now line opens today, before 08:30 (no US100 release earlier today)");
  ok(P.$("td.tm.nx")&&T(P.$("td.tm.nx"))==="08:30","the next release's time is marked");
  ok(T(P.$(".el-rc .el-v"))==="Open 08:00–08:30"&&P.$(".el-rc .el-v.acc"),"the Be active strip says the window is open (Open 08:00–08:30)");
  P.close();
  P=await nowCase("2026-12-15T13:00:00Z",{});nw=P.$(".el-nowr");ok(nw&&T(nw)==="Now 08:00Next release in 30 min","Tue 08:00, All: "+T(nw));
  ok(nw&&nw.closest("tbody").id==="ec-2026-12-15"&&/^05:00/.test(T([...nw.closest("tbody").querySelectorAll("td.tm")].filter(t=>t.compareDocumentPosition(nw)&4).pop()))&&/08:30/.test(T(nw.nextElementSibling.querySelector("td.tm"))),"All: the now line sits inside today, between 05:00 and 08:30");P.close();
  P=await nowCase("2026-12-15T13:10:00Z",{sfpCal:JSON.stringify({asset:"EURUSD",imp:{High:1,Medium:1,Low:0,Holiday:1,Earn:1}})});nw=P.$(".el-nowr");ok(nw&&T(nw)==="Now 08:10EURUSD window open 08:00–08:30 · next release in 20 min","Tue 08:10, EURUSD: "+T(nw));
  const tick0=T(nw);P.tick&&await P.tick();ok(T(P.$(".el-nowr"))===tick0,"the minute tick re-renders without changing a fixed clock");P.close();
  P=await nowCase("2026-12-19T17:00:00Z",{sfpCal:JSON.stringify({asset:"US100",imp:{High:1,Medium:1,Low:0,Holiday:1,Earn:1}})});nw=P.$(".el-nowr");
  ok(nw&&nw.closest("tbody").id==="ec-2026-12-19"&&T(nw)==="Now 12:00US100 has no windows left this week · no more releases this week with these filters","the weekend (Sat 12:00): "+T(nw));
  ok(P.$$(".el-day.fold").length===5&&P.$$(".el-day.fold").every(t=>t.id<"ec-2026-12-19")&&P.$$(".el-day:not(.none)").filter(t=>t.id<"ec-2026-12-19").length===5,"on Saturday every earlier US100 day with releases is folded ("+P.$$(".el-day.fold").length+" of 5)");P.close();
  P=await nowCase("2026-12-20T17:00:00Z",{});nw=P.$(".el-nowr");ok(nw&&nw.closest("tbody").id==="ec-2026-12-20"&&/^Now 12:00Next release Tue 08:30, in 1 d 20 h/.test(T(nw)),"Sunday of a new week: "+T(nw));P.close();
  P=await nowCase("2026-12-18T22:30:00Z",{sfpCal:JSON.stringify({asset:"US100",imp:{High:1,Medium:1,Low:0,Holiday:1,Earn:1}})});nw=P.$(".el-nowr");
  ok(nw&&nw.closest("tbody").id==="ec-2026-12-18"&&!nw.nextElementSibling&&T(nw)==="Now 17:30US100 has no windows left this week · no more releases this week with these filters","Friday after the close: "+T(nw));P.close();
  P=await nowCase("2026-12-15T13:00:00Z",{},-7);ok(!P.$(".el-nowr")&&!P.$("td.tm.nx"),"a past week has no now line");P.close();
  P=await nowCase("2026-12-15T13:00:00Z",{},7);ok(!P.$(".el-nowr")&&!P.$("td.tm.nx"),"the next week has no now line");P.close();
  P=await nowCase("2026-12-16T15:00:00Z",{sfpCal:JSON.stringify({asset:"USOIL",imp:{High:1,Medium:1,Low:0,Holiday:1,Earn:1}})});nw=P.$(".el-nowr");
  ok(nw&&T(nw)==="Now 10:00USOIL window open 10:00–10:30 · next release in 30 min","USOIL Wed 10:00 (Crude, Low off): "+T(nw));P.close();

  /* 5. the notes: the app's words, in the centre */
  console.log("== notes");
  P=await open({vw:1440,ls:LS(),files:f=>{delete f[CALF]}});
  ok(T(P.$(".el-notes .el-ne"))==="Couldn't read the economic calendar file (~/TradingCharts/forexfactory_calendar_ET.csv).","the error line, word for word");
  ok(P.$(".el-main .el-ne")&&!P.$(".el-side .el-ne"),"the notes sit in the centre");P.close();
  const cw=store=>{const inW=(l,a)=>{const d=l.slice(0,10);return d>=a&&d<=add(a,6)};store["calweeks/2026-12-13"]={news:FIX.calendar.filter(l=>inW(l,"2026-12-13")),earn:FIX.earnings.filter(l=>inW(l,"2026-12-13")),at:"2026-12-15T12:55:00.000Z"}};
  function add(s,k){const d=new Date(s+"T00:00:00Z");d.setUTCDate(d.getUTCDate()+k);return d.toISOString().slice(0,10)}
  P=await open({vw:1440,ls:LS({mdCalUi:JSON.stringify({lc:true,rc:true})}),noDesk:true,db:cw});
  ok(/^Copied from your Mac .+\. It updates whenever the SFP Journal app is open on your Mac\.$/.test(T(P.$(".el-notes .el-ns"))),"another device: "+T(P.$(".el-notes .el-ns")));
  ok(P.$$("tr.el-r").length>20,"another device lists the week from the copy");
  await P.click('[data-cx="wk"][data-n="7"]');ok(T(P.$(".el-notes .el-ns"))==="This week isn't on this device yet. Open the SFP Journal app on your Mac once and it will appear here."&&T(P.$(".el-lmsg"))==="No calendar for this week here yet.","another device, a week not copied: the app's words");
  await P.click('[data-cx="asset"][data-a="EURUSD"]');ok(T(P.$("#el-s-act .el-evr"))==="Open the SFP Journal app on your Mac once to load this week’s calendar.","Be active without a calendar: the app's words");
  ok(!bad(P).length&&!P.errs.length,"no bad text or errors on another device");P.close();

  /* 5b. the M10c fixes (T-20 review) */
  console.log("== M10c fixes");
  const calA=(a,low)=>JSON.stringify({asset:a,imp:{High:1,Medium:1,Low:low?1:0,Holiday:1,Earn:1}});
  /* fix 2: the day strip scrolls the main area when it scrolls, else the page (860 px and narrower: main is overflow visible) */
  P=await open({vw:1440,ls:LS()});let mn=P.d.getElementById("main");Object.defineProperty(mn,"scrollHeight",{value:5000,configurable:true});P.scrolls.length=0;
  await P.click('[data-cx="jump"][data-d="2026-12-17"]');ok(P.scrolls.length===1&&P.scrolls[0][0]==="main","1440: the day strip scrolls the main area "+JSON.stringify(P.scrolls));P.close();
  P=await open({vw:800,ls:LS()});mn=P.d.getElementById("main");Object.defineProperty(mn,"scrollHeight",{value:5000,configurable:true});mn.style.overflow="visible";P.scrolls.length=0;
  await P.click('[data-cx="jump"][data-d="2026-12-17"]');ok(P.scrolls.length===1&&P.scrolls[0][0]==="window","800 (main does not scroll there): the day strip scrolls the page "+JSON.stringify(P.scrolls));
  ok(/@media\(max-width:860px\)\{body\{overflow:auto\}[^\n]*\.main\{height:auto;overflow:visible/.test(HTML),"the shell's 860 px rule makes the main area overflow visible (the case above)");P.close();
  /* fix 3: an earnings report has no exact time: no countdown from the 09:29 sort key */
  P=await open({now:"2026-12-17T14:00:00Z",vw:1440,ls:LS({sfpCal:calA("US500")})});nw=P.$(".el-nowr");
  ok(nw&&/next release ACN before the open$/.test(T(nw))&&!/ in \d/.test(T(nw).split("next release")[1]||"x"),"Thu 09:00, US500: "+T(nw));P.close();
  /* fix 8: the minute tick rewrites the now line in place, the tab alone when a release passed, nothing off the Calendar */
  P=await open({now:"2026-12-15T13:10:00Z",vw:1440,ls:LS({sfpCal:calA("EURUSD")})});/* render() redraws the top bar and the side nav; the tab alone (elPaint) and the now line do not: count their replacements (the app's const
     bindings sit in a block, so render() cannot be wrapped from outside) */
  let rn=0,rk=[P.$("#mdtop").firstElementChild,P.$("#side").firstElementChild];const RN=()=>{const c=[P.$("#mdtop").firstElementChild,P.$("#side").firstElementChild],k=c[0]!==rk[0]||c[1]!==rk[1];rk=c;return k?1:0};
  await P.click('[data-cx="tog"][data-s="mkts"]');await P.click('[data-cx="tog"][data-s="mkts"]');rn=RN();ok(rn===1,"(a click goes through render(): the top bar is redrawn)");
  const sec0=P.$("section.ec.el"),nl0=P.$(".el-nwl"),tb0=P.$("#ec-2026-12-15");P.setNow("2026-12-15T13:11:00Z");await P.tick();rn=RN();
  ok(rn===0&&P.$("section.ec.el")===sec0&&P.$(".el-nwl")===nl0&&P.$("#ec-2026-12-15")===tb0&&/^Now 08:11.*in 19 min$/.test(T(P.$(".el-nowr"))),"a minute later: only the now line's words change, no render() ("+T(P.$(".el-nowr"))+")");
  P.setNow("2026-12-15T13:31:00Z");await P.tick();rn=RN();
  ok(rn===0&&P.$("section.ec.el")!==sec0&&/^Now 08:31/.test(T(P.$(".el-nowr"))),"past the 08:30 release: the tab alone is drawn again, no render() ("+T(P.$(".el-nowr"))+")");
  await P.click('.mdnav [data-view-go="review"]');RN();const m0=P.d.getElementById("main").innerHTML;P.setNow("2026-12-15T13:45:00Z");await P.tick();rn=RN();
  ok(rn===0&&P.d.getElementById("main").innerHTML===m0,"on Review the minute tick does nothing");ok(!P.errs.length,"no errors through the ticks "+P.errs.slice(0,1));P.close();
  /* fix 9: a folded day lists USOIL's tagged Crude row and shows a name with no result once */
  P=await open({now:"2026-12-17T16:00:00Z",vw:1440,ls:LS({sfpCal:calA("USOIL")})});let fs9=T(P.$("#ec-2026-12-16 .el-ds"));
  ok(P.$("#ec-2026-12-16").classList.contains("fold")&&/Crude/.test(fs9)&&(fs9.match(/FOMC/g)||[]).length===1,"USOIL, Wednesday folded on Thursday: "+fs9);P.close();
  P=await open({now:"2026-12-17T16:00:00Z",vw:1440,ls:LS()});fs9=T(P.$("#ec-2026-12-16 .el-ds"));ok((fs9.match(/FOMC/g)||[]).length===1,"All, Wednesday folded: FOMC once ("+fs9+")");
  ok(P.$$(".el-day.fold .el-ds").every(x=>{const q=T(x).split(" · ");return q.length===new Set(q).size}),"no folded line repeats an item");P.close();
  /* fix 10: the folded Be active strip describes the viewed week */
  P=await open({vw:1440,ls:{sfpCal:calA("EURUSD"),mdCalUi:JSON.stringify({lc:true,rc:false})}});ok(T(P.$(".el-rc .el-v"))==="Open 08:00–08:30","EURUSD this week: the strip reads Open 08:00–08:30");
  await P.click('[data-cx="wk"][data-n="7"]');ok(T(P.$(".el-rc .el-v"))==="Out that week"&&/Out that week/.test(P.$('.el-rc [data-cx="open"]').title),"EURUSD next week: "+T(P.$(".el-rc .el-v")));P.close();
  P=await open({vw:1440,ls:{sfpCal:calA("USOIL"),mdCalUi:JSON.stringify({lc:true,rc:false})}});await P.click('[data-cx="wk"][data-n="7"]');
  ok(T(P.$(".el-rc .el-v"))==="2 windows"&&/20–26 Dec 2026\): Tue 08:00–08:30, Wed 08:00–08:30/.test(P.$('.el-rc [data-cx="open"]').title),"USOIL next week: 2 windows, listed in the tooltip");
  await P.click('.el-rc [data-cx="col"][data-o="1"]');ok(P.$$(".el-bal li").length===2,"and the opened column lists those 2 windows");P.close();
  /* fix 11: a past day with only a holiday names it in its folded line */
  P=await open({vw:1440,ls:LS({sfpCal:calA("USDCHF")}),files:f=>{f[CALF]+="2026-12-13,All Day,CHF,Non-Economic,Test Bank Holiday,,,\n"}});
  ok(P.$("#ec-2026-12-13").classList.contains("fold")&&T(P.$("#ec-2026-12-13 .el-ds"))==="CHF Test Bank Holiday","USDCHF, Sunday with a holiday only: the folded line reads "+T(P.$("#ec-2026-12-13 .el-ds")));P.close();
  /* fix 13: an earnings report with no company name */
  P=await open({vw:1440,ls:LS({sfpCal:calA("US500")}),files:f=>{f[EARNF]=f[EARNF].replace("ACN,Accenture,","ACN,,")}});const er=P.$$("#ec-2026-12-17 tr.el-r.earn").find(tr=>/ACN/.test(T(tr)));
  ok(er&&/ACN earnings/.test(T(er.querySelector("td.ev")))&&!/earnings earnings|\(ACN\)|undefined/.test(T(er)),"no company name: the row reads "+T(er&&er.querySelector("td.ev")));P.close();

  /* 6. text: no undefined / NaN / null in any asset view, and 11 px or more */
  console.log("== text");
  P=await open({vw:1920,ls:LS({mdCalUi:JSON.stringify({lc:true,rc:true})})});let badAll=[];
  for(const a of ["All"].concat(ASSETS)){await P.click('[data-cx="asset"][data-a="'+a+'"]');const b=bad(P);if(b.length)badAll.push(a+": "+b.join(","))}
  ok(!badAll.length,"no undefined / NaN / null / Infinity text in any asset view "+badAll.join(" "));P.close();
  const css=HTML.slice(HTML.indexOf("/* MARKET DESK CALENDAR LIST"),HTML.indexOf("/* END MARKET DESK CALENDAR LIST */"));
  const mul={"--ef":1,"--e11":.846,"--e12":.923,"--e15":1.154};let small=[];
  for(const m of css.matchAll(/font-size:([^;}]+)/g)){const v=m[1].trim();if(v==="inherit")continue;const k=/^var\((--e\w+)\)$/.exec(v);if(k&&mul[k[1]]!=null){if(13*mul[k[1]]<10.99)small.push(v)}else{const px=/^([\d.]+)px$/.exec(v);if(!px||+px[1]<11)small.push(v)}}
  ok(!small.length&&/--e11:calc\(var\(--ef\)\*\.846\)/.test(css),"every font size in the block is 11 px or more at 13 px "+small.join(" "));
  ok(!/https?:\/\//.test(css.replace(/http:\/\/www\.w3\.org\/2000\/svg/g,""))&&!/#[0-9a-f]{3,8}\b|rgba?\(/i.test(css),"the block has no colour literals or external URLs");

  /* 7. widths: nothing overflows at 574, 828 and 1000 px of list width (Inter's real advance widths) */
  console.log("== widths");
  const tw=(s,px,wt)=>textW(s,px,wt||400);
  for(const [vw,lw,ai] of [[1440,574],[1440,828],[1920,1000],[1920,654,1]]){
    for(const a of ["All","US100","USOIL","EURUSD","XAUUSD","US500"]){for(const wk of [0,7,-7]){
      const days={"2026-12-13":false,"2026-12-14":false};
      P=await open({vw,lw,ls:(ai?(x=>x):LS)({mdCalUi:JSON.stringify({lc:true,rc:true,days}),sfpCal:JSON.stringify({asset:a,imp:a==="All"&&!wk?{High:1,Medium:1,Low:1,Holiday:1,Earn:1}:{High:1,Medium:1,Low:0,Holiday:1,Earn:1}})})});
      if(wk)await P.click('[data-cx="wk"][data-n="'+wk+'"]');
      const d=P.d,W=P.w,f=vw>=1800?15:13,sm=f*.846,s12=f*.923,pad=f>=15?16:12,tag=lw+(ai?" (1920, Claude shown)":"")+" "+a+" wk"+wk;
      const sec=d.querySelector(".el-lsec"),cg=[...d.querySelectorAll(".el-et colgroup col")].map(c=>parseFloat(c.style.width)||0);
      const C={tm:cg[0],im:cg[1],cc:cg[2],nm:cg[4],pv:cg[6],sp:cg[7]};C.ev=lw-C.tm-C.im-C.cc-2*C.nm-C.pv-C.sp;const stack=d.querySelector(".el-et.stk"),cwid=lw+2;
      ok(sec&&sec.classList.contains("tall")===(lw<700)&&C.ev>=f*11&&C.nm<=Math.round(f*7.5)&&C.ev<=Math.round(f*40)+.5,tag+" list sized to its width (event "+C.ev+" px, numbers "+C.nm+", spacer "+C.sp+")");
      const over=[];const chk=(w,max,what)=>{if(w>max+.5)over.push(what+" "+w.toFixed(1)+">"+max.toFixed(1))};
      /* header (one row from 860 px of centre, else the toggles take a row) */
      const hdr=tw("Calendar",f*1.154,700)+(26+tw("This week",f,500)+12+26+2)+tw(T(d.querySelector(".el-wkl")).replace(/ET$/,""),f,600)+4+tw("ET",s12,500)+(12+14+5+tw("Refresh",s12))+(tw("Focus",s12,500)+16+14+6+2)+5*8;
      const imps=[...d.querySelectorAll('[data-cx="imp"]')].reduce((s,bn)=>s+12+12+5+tw(T(bn),s12,500)+2,0)-2;
      const two=d.querySelector(".el-ch").classList.contains("two"),hw=P.ev("elHeadW(elCtx())");if(two!==(hw>lw))over.push("header rows: two="+two+" estimate "+Math.round(hw));
      if(!two)chk(hdr+imps+8,cwid-8,"header one row");else{chk(hdr,cwid-8,"header row 1");chk(imps,cwid-8,"impact row")}
      for(const p of d.querySelectorAll(".el-notes p")){const words=T(p).split(" ");chk(Math.max(...words.map(x=>tw(x,s12))),cwid-8,"note word")}
      /* day strip */
      const bw=(lw-8-12)/7-12;for(const bn of d.querySelectorAll(".el-djb")){const dn=bn.querySelector(".el-dn");chk(tw(T(dn.firstChild),s12,600)+4+tw(T(dn.querySelector("small")),s12,500),bw,"day strip label");
        const sp=[...bn.querySelectorAll(".el-dc > span")].map(x=>(x.querySelector("svg")?9+(T(x)?3:0):0)+tw(T(x),sm));
        if(lw<700){let lines=1,cur=0;for(const w of sp){chk(w,bw,"day strip count");if(cur&&cur+7+w>bw){lines++;cur=w}else cur+=(cur?7:0)+w}if(lines>2)over.push("day strip counts on "+lines+" lines")}
        else chk(sp.reduce((s,w)=>s+w+7,0)-7,bw,"day strip counts "+T(bn))}
      /* column heads */
      const heads=[...d.querySelectorAll(".el-et thead th")].map(T),lim=[C.tm-pad-6,C.im,C.cc-12,C.ev-12,C.nm-12,C.nm-12,C.pv-pad-6,C.sp];heads.forEach((h,i)=>{if(h)chk(tw(h,sm,600),lim[i],"head "+h)});
      /* day headers */
      for(const bn of d.querySelectorAll(".el-dhb")){const dd=bn.querySelector(".el-dd"),none=bn.closest(".el-day").classList.contains("none"),sz=none?f:f*1.154;
        let w=4+16+8+tw(T(dd.firstChild),sz,none?600:700)+5+tw(T(dd.querySelector("small")),sz,500)+(bn.querySelector(".el-tdt")?8+tw("TODAY",sm,600)*1.06:0)+8;
        const de=bn.querySelector(".el-de");if(de)w+=tw(T(de),s12);chk(w+pad,lw,"day header "+T(dd));
        const ds=bn.querySelector(".el-ds");if(ds&&lw>=800)chk(w+tw(T(ds),s12),lw-pad,"fold summary in full "+T(ds))}
      /* rows */
      for(const tr of d.querySelectorAll("tr.el-r")){const tm=tr.querySelector("td.tm");
        if(tm){const big=tm.firstChild&&tm.firstChild.nodeType===3;if(big)chk(tw(tm.firstChild.textContent,f,600),C.tm-pad-4,"time "+T(tm));const s=tm.querySelector(".el-tw2");if(s)chk(tw(T(s),sm,500),C.tm-pad-4,"time "+T(s))}
        const cc=tr.querySelector("td.cc");chk(tr.classList.contains("earn")?tw(T(cc),f,700):(cc.querySelector("svg")?16+6:0)+tw(T(cc),f,600),C.cc-4-6,"currency "+T(cc));
        const ev=tr.querySelector("td.ev"),hi=tr.classList.contains("hi");for(const word of (ev.firstChild.textContent||"").split(" "))chk(tw(word,f,hi?600:400),C.ev-12,"event word "+word);
        for(const x of ev.querySelectorAll(".el-ix,.el-tag"))chk(tw(T(x),x.classList.contains("el-ix")?s12:sm,x.classList.contains("el-ix")?400:500)+(x.classList.contains("el-tag")?14:0),C.ev-12,"event tag "+T(x));
        if(tr.classList.contains("earn")){const b=tr.querySelector("td.el-cap b");if(b)chk(tw("cap",f)+4+tw(T(b),f,600),2*C.nm+C.pv-6-pad,"cap")}
        else [...tr.querySelectorAll("td.n")].forEach((c,i)=>{const L=(i===2?C.pv-pad-6:C.nm-12),au=c.querySelector(".el-auc");
          if(au){if(stack){chk(tw(T(au.firstChild),f),L,"auction");chk(tw(T(au.querySelector("small")),sm),L,"auction cover")}else chk(tw(T(au).replace("·"," · "),f),L,"auction one line")}
          else chk(tw(T(c),f,i===0?700:500),L,"number "+T(c))})}
      /* the now line must read in full */
      const nl=d.querySelector(".el-nwl");if(nl&&nl.firstChild){const np=nl.querySelector(".el-np"),nt=nl.querySelector(".el-nt");const ntw=[...nt.childNodes].reduce((s,x)=>s+tw(x.textContent,s12,x.nodeType===3?400:600),0);{const A=lw-pad-(pad-4)-tw(T(np),s12,700)-16-10-16;let lines=1,cur=0;for(const wd of T(nt).split(" ")){const ww=tw(wd,s12,600);chk(ww,A,"now line word");if(cur&&cur+tw(" ",s12)+ww>A){lines++;cur=ww}else cur+=(cur?tw(" ",s12):0)+ww}if(lines>2)over.push("now line on "+lines+" lines")}}
      /* watchlist and Be active (open columns) */
      for(const bn of d.querySelectorAll(".el-full .el-wl"))chk(18+6+tw(T(bn.querySelector(".el-sym")),f,bn.classList.contains("sel")?700:500)+(bn.querySelector(".el-bm")?5+8:0)+(bn.querySelector(".el-star")?5+12:0),(vw>=1800?280:236)-2-(pad-4)-pad,"watchlist "+T(bn.querySelector(".el-sym")));
      for(const li of d.querySelectorAll(".el-bal li"))chk(f*2.2+6+tw(T(li.querySelector(".el-w1")).replace(/^\w{3}/,"").replace(/(Now|Next)$/,""),f,600)+(li.querySelector(".el-tg2")?6+tw(T(li.querySelector(".el-tg2")),sm,600)+12:0),(vw>=1800?300:256)-2-2*pad,"Be active "+T(li.querySelector(".el-w1")));
      ok(!over.length&&!P.errs.length,tag+" nothing overflows"+(over.length?": "+over.slice(0,4).join(" | "):"")+(P.errs.length?" errors: "+P.errs[0]:""));
      P.close()}}}

  console.log("\n"+(n-fails)+" passed, "+fails+" failed");process.exit(fails?1:0)
})().catch(e=>{console.log("CRASH",e&&e.stack||e);process.exit(1)});

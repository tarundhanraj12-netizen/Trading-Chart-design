// week_timeline.js <app.html>: focused checks of the Week tab (view "plan"), the week timeline design.
// Same fake world as render.js (fixed clock 2026-12-15 08:10 New York, synthetic prices, fixture db), plus a record of db writes.
// Checks: 12 assets in Markets, lanes draw once prices load, news diamonds, now line, week high/low/50%, trade marks,
// collapse / column strips / Focus and their persistence in localStorage mdWeekUi, the 4H chart collapsed by default,
// asset switching, bias / daily / star / profile edits reaching savePlan, week switching (a past week has no now),
// no folder access (message + Allow folder access, then the grant draws the lanes), no "undefined" / "NaN" / "null" text, no page errors.
// Review fixes: one check per finding (M1-M4, F1, F2, S1, S2, S4, S5, N5, the chart pack refresh, the closed week), with per-open clocks,
// db / file mutators, file-read counts and a manual 60 s tick.
"use strict";
const fs=require("fs"),path=require("path");
const {JSDOM,VirtualConsole}=require("jsdom");
const prices=require("./prices.js");
const APP=process.argv[2];
if(!APP){console.error("usage: node week_timeline.js <app.html>");process.exit(2)}
const HTML=fs.readFileSync(APP,"utf8");
const FIX=JSON.parse(fs.readFileSync(path.join(__dirname,"fixture.json"),"utf8"));
const NOW=Date.parse(FIX.now),WS="2026-12-14";
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
let CUR=null;process.on("unhandledRejection",e=>{if(CUR)CUR("unhandledrejection",e)});process.on("uncaughtException",e=>{if(CUR)CUR("uncaught",e)});

function makeClaude(win,o){
  const clone=v=>v===undefined?undefined:JSON.parse(JSON.stringify(v));
  const store=clone(FIX.db),subs=[],files=Object.assign({},prices.files("~/TradingCharts/data_live")),writes=[],reads={};
  files["~/TradingCharts/forexfactory_calendar_ET.csv"]=FIX.calendarHeader+"\n"+FIX.calendar.join("\n")+"\n";
  files["~/TradingCharts/earnings_calendar_ET.csv"]=FIX.earningsHeader+"\n"+FIX.earnings.join("\n")+"\n";
  if(o.db)o.db(store);if(o.files)o.files(files);
  const later=f=>Promise.resolve().then(f),fire=k=>subs.slice().forEach(([sk,f])=>{if(k&&sk!==k)return;try{f()}catch(e){}});
  const colDocs=c=>Object.keys(store).filter(k=>k.slice(0,k.indexOf("/"))===c).sort().map(k=>({id:k.slice(k.indexOf("/")+1),exists:true,data:()=>clone(store[k])}));
  const sub=(k,f)=>{later(()=>{subs.push([k,f]);f()});return()=>{}};
  const db={doc:p=>({onSnapshot:cb=>sub(p,()=>cb({id:p.split("/")[1],exists:p in store,data:()=>clone(store[p])})),
      get:()=>later(()=>({id:p.split("/")[1],exists:p in store,data:()=>clone(store[p])})),
      set:v=>later(()=>{writes.push(p);store[p]=clone(v);fire()}),update:v=>later(()=>{writes.push(p);store[p]=Object.assign(store[p]||{},clone(v));fire()}),
      delete:()=>later(()=>{writes.push(p);delete store[p];fire()})}),
    collection:c=>({onSnapshot:cb=>sub(c,()=>cb({docs:colDocs(c),size:colDocs(c).length}))})};
  const nf=p=>{const e=new win.Error("not_found: "+p);e.code="not_found";return e};
  let perm=o.perm||"granted";
  const desktop={fs:{readFile:(p,enc)=>later(()=>{reads[p]=(reads[p]||0)+1;const v=files[p];if(v===undefined)throw nf(p);if(enc==="base64")return typeof v==="string"?Buffer.from(v).toString("base64"):v.b64;return typeof v==="string"?v:Buffer.from(v.b64,"base64").toString("latin1")}),
      writeFile:(p,d)=>later(()=>{files[p]=typeof d==="string"?d:{b64:Buffer.from(d).toString("base64")}}),exists:p=>later(()=>p in files),mkdir:()=>later(()=>{})},
    permissions:{state:async()=>perm,request:async()=>{if(process.env.WT_DEBUG)console.log("REQUEST",new Error().stack.split("\n").slice(1,6).join(" / "));perm="granted";return{"full-access":"granted"}}},app:{dock:{setIcon:async()=>{}}},window:{setOptions:async()=>{}}};
  return {use:n=>Promise.resolve(n==="db"?db:n==="desktop"?(o.noDesk?null:desktop):null),store,writes,files,reads,fire};
}

async function open(o){o=o||{};const errs=[];const log=(k,e)=>errs.push(k+": "+(e&&e.message?e.message:String(e)).slice(0,200));CUR=log;
  const vc=new VirtualConsole();vc.on("jsdomError",e=>log("jsdomError",e&&e.detail&&e.detail.message?e.detail:e));vc.on("error",(...a)=>log("console.error",a.map(String).join(" ")));
  let claude=null;const now=o.now?Date.parse(o.now):NOW,ticks=[];
  const dom=new JSDOM(HTML,{url:"https://app.local/market-desk.html",runScripts:"dangerously",pretendToBeVisual:true,virtualConsole:vc,beforeParse(w){
    const RD=w.Date;function FD(...a){if(!new.target)return new RD(now).toString();return a.length?new RD(...a):new RD(now)}FD.prototype=RD.prototype;FD.now=()=>now;FD.UTC=RD.UTC;FD.parse=RD.parse;w.Date=FD;
    w.localStorage.clear();w.localStorage.setItem("sfpView","plan");for(const k in (o.ls||{}))w.localStorage.setItem(k,o.ls[k]);
    const SI=w.setInterval.bind(w);w.setInterval=(f,ms,...x)=>{if(ms===60000){ticks.push(f);return 0}return SI(f,ms,...x)};
    w.LightweightCharts={createChart:()=>new Proxy({},{get:()=>()=>({})})};
    w.fetch=()=>Promise.resolve({ok:false,status:404,json:async()=>({}),text:async()=>""});
    w.ResizeObserver=class{observe(){}unobserve(){}disconnect(){}};w.IntersectionObserver=class{observe(){}unobserve(){}disconnect(){}takeRecords(){return[]}};
    w.matchMedia=q=>({matches:false,media:q,addEventListener(){},removeEventListener(){},addListener(){},removeListener(){}});
    w.Element.prototype.scrollIntoView=function(){};w.scrollTo=()=>{};w.HTMLElement.prototype.scrollTo=function(){};
    let rafN=0;w.requestAnimationFrame=cb=>++rafN>200?rafN:w.setTimeout(()=>cb(now),16);w.cancelAnimationFrame=()=>{};
    const ctx=new Proxy({measureText:t=>({width:String(t).length*6}),createLinearGradient:()=>({addColorStop(){}}),getImageData:()=>({data:new Uint8ClampedArray(4)}),getLineDash:()=>[]},{get(t,k){return k in t?t[k]:()=>{}},set(){return true}});
    w.HTMLCanvasElement.prototype.getContext=function(){return ctx};w.HTMLCanvasElement.prototype.toDataURL=function(){return"data:image/png;base64,"};w.URL.createObjectURL=()=>"blob:t/1";w.URL.revokeObjectURL=()=>{};
    w.claude=claude=makeClaude(w,o)}});
  const w=dom.window,d=w.document,main=()=>d.getElementById("main");
  const settle=async()=>{const t0=Date.now();let last=main()?main().innerHTML:"",st=Date.now();while(Date.now()-t0<15000){await sleep(100);const c=main()?main().innerHTML:"";if(c!==last){last=c;st=Date.now()}else if(Date.now()-st>=800)return}};
  await settle();
  return {w,d,errs,claude,settle,$:s=>d.querySelector(s),$$:s=>[...d.querySelectorAll(s)],click:async s=>{const el=typeof s==="string"?d.querySelector(s):s;if(!el)throw new Error("not found: "+s);el.click();await settle()},
    tick:async()=>{for(const f of ticks)f();await sleep(300);await settle()},
    ui:()=>JSON.parse(w.localStorage.getItem("mdWeekUi")||"null"),plan:a=>((claude.store["weeks/"+WS]||{}).plans||{})[a]||{},close:()=>{CUR=null;w.close()}};
}

let fails=0,n=0;const ok=(c,m)=>{n++;if(c)console.log("  ok  ",m);else{fails++;console.log("  FAIL",m)}};
function bad(P){const m=P.d.getElementById("main"),t=m.textContent,at=[...m.querySelectorAll("*")].flatMap(e=>["title","aria-label","data-wsel","data-star","data-wa"].map(k=>e.getAttribute(k)||"")).join(" ")+" "+[...m.querySelectorAll("title")].map(e=>e.textContent).join(" ");
  return [/\bundefined\b/,/\bNaN\b/,/\bnull\b/,/\bInfinity\b/].filter(r=>r.test(t)||r.test(at)).map(String)}

(async()=>{
  if(process.env.WT_PROBE){const pr=require(process.env.WT_PROBE);const P=await open(pr.o);const f=pr.f;console.log(await f(P));P.close();process.exit(0)}
  console.log("== full folder access");
  let P=await open();
  ok(P.$(".wk2.wt"),"the tab root keeps class wk2");
  const rows=P.$$(".wt-wl");ok(rows.length===12,"Markets lists all 12 assets ("+rows.length+")");
  ok(rows.every(r=>r.querySelector("svg.wt-bdg use, svg.wt-bdg circle")),"every Markets row has its badge");
  ok(P.$$(".wt-wl .wt-px").every(e=>/\d/.test(e.textContent)),"every Markets row shows a last price once prices load");
  const prim=P.$(".wt-prim");ok(prim&&prim.dataset.wlane==="US100","the primary lane is the selected asset (US100)");
  ok(prim&&prim.querySelector("polyline")&&!prim.querySelector(".wt-msg"),"the primary lane draws its price line");
  ok(P.$$(".wt-mini").length>=1&&P.$$(".wt-mini").every(r=>r.querySelector("polyline")),"the smaller lanes draw ("+P.$$(".wt-mini").map(r=>r.dataset.wlane).join(",")+")");
  ok(P.$(".wt-mini.pk2")&&P.$(".wt-mini.pk2").dataset.wlane==="XAUUSD","the other pick has the first smaller lane");
  const dia=P.$$("#wtTl path").filter(p=>/^M[-\d.]+ [-\d.]+L/.test(p.getAttribute("d")||"")&&/Z$/.test(p.getAttribute("d")));
  ok(dia.length>=10,"news diamonds are drawn ("+dia.length+")");
  ok(P.$$("#wtTl title").some(t=>/be active \d\d:\d\d.\d\d:\d\d ET/.test(t.textContent)),"each window has its tooltip");
  ok(P.$$(".wt-nowl").some(t=>t.textContent==="08:10"),"the now line is at 08:10 ET");
  const pt=[...prim.querySelectorAll("text")].map(t=>t.textContent);
  ok(["Week high","Week low","50%"].every(k=>pt.indexOf(k)>=0),"week high, low and 50% are on the primary lane");
  ok(pt.some(t=>/^Open [+\u2212]/.test(t)),"the open position is marked on its lane");
  ok(P.$$('.wt-mini[data-wlane="XAUUSD"] text').some(t=>t.textContent==="+2.00R"),"this week's XAUUSD trade is marked with its R");
  ok(P.$('#wt-s-chart.off')&&!P.$("#wtChart svg"),"the 4H chart starts collapsed and undrawn");
  ok(P.$('[data-act="grant"]')==null,"no folder access button when access is granted");
  ok(bad(P).length===0,"no undefined / NaN / null text ("+bad(P).join(",")+")");

  console.log("== collapse, column strips, Focus");
  await P.click('[data-wtog="timeline"]');
  ok(P.$("#wt-s-timeline.off")&&!P.$("#wtTl"),"the timeline collapses to its header line");
  ok(P.ui()&&P.ui().off.timeline===true,"collapse is saved in mdWeekUi");
  await P.click('[data-wtog="timeline"]');
  ok(!P.$("#wt-s-timeline.off")&&P.$("#wtTl polyline"),"it opens again and redraws");
  ok(!("timeline" in P.ui().off),"back to the default leaves no entry");
  await P.click('[data-wtog="chart"]');
  ok(P.$("#wtChart svg rect")&&P.ui().off.chart===false,"opening the 4H chart draws its candles and is saved");
  await P.click('[data-wcol="lc"]');
  ok(P.$(".wk2.wt.wt-lc-off")&&P.$$(".wt-lc .wt-ra[data-wsel]").length===12&&!P.$(".wt-wl"),"the Markets column collapses to a strip with 12 badges");
  ok(P.ui().lc===false,"the strip state is saved");
  await P.click('.wt-lc [data-wcol="lc"]');
  ok(!P.$(".wt-lc-off")&&P.$$(".wt-wl").length===12,"the Markets column opens again");
  const rc0=P.ui().rc;
  await P.click("[data-wfocus]");
  ok(P.$(".wt-lc-off.wt-rc-off.wt-focus-on")&&P.ui().focus===true&&P.ui().pre&&P.ui().pre.lc===true,"Focus collapses both side columns and remembers them");
  ok(P.$('[data-wfocus][aria-pressed="true"]'),"Focus shows as pressed");
  await P.click("[data-wfocus]");
  ok(!P.$(".wt-lc-off")&&P.ui().focus===false&&P.ui().rc===rc0,"Focus again restores the columns");
  await P.click('[data-wtopen="week"]');
  ok(P.$(".wt-rc #wt-s-week")&&P.ui().rc===true,"a right strip icon opens its section");
  const saved=P.w.localStorage.getItem("mdWeekUi");

  console.log("== asset switching and edits");
  await P.click('.wt-wlb[data-wsel="XAUUSD"]');
  ok(P.$(".wt-prim").dataset.wlane==="XAUUSD"&&/XAUUSD/.test(P.$("#wt-s-plan .wt-pln").textContent),"picking XAUUSD in Markets moves it to the main lane and the plan");
  ok(P.$('.wt-wl.sel .wt-wlb[data-wsel="XAUUSD"]'),"the Markets row shows it as selected");
  await P.click('.wt-mini button.wt-g[data-wsel="US100"]');
  ok(P.$(".wt-prim").dataset.wlane==="US100","a smaller lane's label switches the main lane");
  let w0=P.claude.writes.length;
  await P.click('[data-wbias="USOIL"]');
  ok(P.plan("USOIL").bias==="long"&&P.claude.writes.length>w0,"the Markets bias chip cycles wait to long and saves the plan");
  await P.click('[data-wg="gDaily"][data-wa="AUDUSD"]');
  ok(P.plan("AUDUSD").gDaily===true,"the daily pip cycles not read to yes and saves");
  await P.click('.wt-wl [data-star="XAUUSD"]');
  ok(P.plan("XAUUSD").star===true,"the star button stars XAUUSD");
  await P.click('[data-wsel="GBPUSD"]');
  await P.click('#wt-s-inputs [data-bias="long"]');
  ok(P.plan("GBPUSD").bias==="long","the plan's bias control saves the selected asset");
  await P.click('#wt-s-inputs [data-wday="1"]');
  ok(P.plan("GBPUSD").gDaily===true,"the plan's daily control saves yes");
  await P.click('#wt-s-inputs [data-wday="1"]');
  ok(P.plan("GBPUSD").gDaily===null,"pressing yes again clears the daily read");
  await P.click('#wt-s-inputs [data-wprof="high"]');
  ok(P.plan("GBPUSD").wprof==="high","the weekly profile saves");
  const ta=P.$('#wt-s-notes textarea[data-pf="plan"]');ta.value="Test note";ta.dispatchEvent(new P.w.Event("change",{bubbles:true}));await P.settle();
  ok(P.plan("GBPUSD").plan==="Test note","the plan notes save");
  await P.click('[data-act="wkstar"]');
  const R=["US100","XAUUSD"];ok(R.every(a=>P.plan(a).star===true)&&!P.plan("EURUSD").star,"Star the picks stars only the picks");
  ok(P.$('#wt-s-plan [data-wgo="exec"][data-exsym]')&&P.$('#wt-s-plan [data-wgo="journal"]'),"Open in Chart and Open in Journal are in the plan");
  ok(P.$$("#wt-s-pack [data-view], #wt-s-pack .wt-ph").length===4,"the chart pack has its 4 images or placeholders");
  ok(bad(P).length===0,"still no undefined / NaN / null text");

  console.log("== week switching");
  await P.click('[data-act="prev"]');
  ok(/Week of 7.11 Dec/.test(P.$(".wt-wkh h1").textContent),"the previous week opens");
  ok(!P.$(".wt-nowl")&&P.$$(".wt-lab").some(e=>/past week/.test(e.textContent)),"a past week has no now line");
  ok(P.$("#wtTl polyline"),"the past week's lanes draw");
  await P.click('[data-act="wktoday"]');
  ok(/Week of 14.18 Dec/.test(P.$(".wt-wkh h1").textContent)&&P.$(".wt-nowl"),"This week comes back with now");
  ok(P.d.getElementById("main").querySelector(".wk2.wt"),"This week stays on the Week tab");
  ok(P.errs.length===0,"no page errors ("+P.errs.join(" | ")+")");
  P.close();

  console.log("== layout persists after a reload");
  P=await open({ls:{mdWeekUi:saved}});
  ok(P.$("#wt-s-chart:not(.off) #wtChart svg"),"the opened 4H chart is still open");
  ok(P.$(".wt-rc #wt-s-week"),"the right column is still open");
  P.close();
  P=await open({ls:{mdWeekUi:'{"lc":false,"rc":"x","off":{"plan":true,"bogus":true},"pre":5}'}});
  ok(P.$(".wt-lc-off")&&P.$("#wt-s-plan.off")&&P.errs.length===0,"a damaged mdWeekUi keeps the good parts and drops the rest");
  P.close();

  console.log("== folder access not granted yet");
  P=await open({perm:"prompt"});
  ok(P.$$(".wt-wl").length===12&&P.$$(".wt-wl [data-wbias]").length===12,"Markets and grading work from the db");
  ok(P.$(".wt-prim .wt-msg [data-act=\"grant\"]")&&!P.$(".wt-prim polyline"),"the main lane shows Allow folder access instead of prices");
  ok(P.$$("#wtTl path").length>=10,"the news diamonds still show");
  await P.click('[data-wbias="USDCHF"]');
  ok(P.plan("USDCHF").bias==="long","editing still saves");
  ok(bad(P).length===0,"no undefined / NaN / null text");
  await P.click('.wt-prim [data-act="grant"]');await sleep(500);await P.settle();
  ok(P.$(".wt-prim polyline")&&!P.$(".wt-prim .wt-msg"),"granting access draws the lanes");
  ok(P.errs.length===0,"no page errors ("+P.errs.join(" | ")+")");
  P.close();

  console.log("== web app (no desktop folder)");
  P=await open({noDesk:true});
  ok(P.$$(".wt-wl").length===12,"Markets lists all 12 assets");
  ok(P.$(".wt-prim .wt-msg")&&/installed SFP Journal app/.test(P.$(".wt-prim .wt-msg").textContent)&&!P.$("[data-act=\"grant\"]"),"the lanes say they draw in the installed app");
  await P.click('[data-wg="gDaily"][data-wa="AUDUSD"]');
  ok(P.plan("AUDUSD").gDaily===true,"grading still saves");
  ok(bad(P).length===0,"no undefined / NaN / null text");
  ok(P.errs.length===0,"no page errors ("+P.errs.join(" | ")+")");
  P.close();

  console.log("== review fixes");
  const pcFmt=v=>(v>=0?"+":"−")+Math.abs(v).toFixed(2)+"%",rowPc=(P,a)=>{const b=P.$('.wt-wlb[data-wsel="'+a+'"]');const r=b&&b.closest(".wt-wl");return r?r.querySelector(".wt-pc").textContent:""};
  const csvRows=(P,f)=>P.claude.files["~/TradingCharts/data_live/"+f].trim().split("\n").slice(1).map(l=>l.split(","));
  const primTxt=P=>[...P.$(".wt-prim").querySelectorAll("text")].map(t=>t.textContent);
  // M1: a swing position opened last week still shows this week
  P=await open({db:st=>{st["positions/p2"]={sym:"US500",dir:1,t:Date.UTC(2026,11,10,10,0)/1000,entry:5990,sl:5000,tp:7000,note:"Test swing"}}});
  ok(/US500 long/.test(P.$("#wt-s-today").textContent),"M1: Today lists a position opened last week (US500)");
  ok(P.$$("#wt-s-today [title]").some(e=>/opened Thu 10 Dec 10:00 ET/.test(e.getAttribute("title"))),"M1: its tooltip says when it opened");
  await P.click('.wt-wlb[data-wsel="US500"]');
  ok(primTxt(P).some(t=>/^Open [+−].*since Thu 10 Dec/.test(t)),"M1: the lane marks it as open since Thu 10 Dec");
  // S4: no price file is read twice on the first open
  const twice=Object.entries(P.claude.reads).filter(([k,v])=>/data_live\/.*_ET\.csv$/.test(k)&&v>1).map(([k])=>k);
  ok(twice.length===0,"S4: no price file read twice on first open ("+twice.join(",")+")");
  // S1: the plan's week high / low / last are the lane's
  const pt0=primTxt(P),lv=P.$(".wt-lv").textContent;
  const hiL=pt0[pt0.indexOf("Week high")-1]||"";
  ok(/Week high so far ([\d.]+)/.exec(lv)&&pt0.indexOf(/Week high so far ([\d.]+)/.exec(lv)[1])>=0&&pt0.indexOf(/Week low so far ([\d.]+)/.exec(lv)[1])>=0,"S1: the plan's week high and low are values on the lane");
  ok(P.errs.length===0,"no page errors ("+P.errs.join(" | ")+")");
  P.close();
  // M2: the last-price dot stays at the last candle; a gap to now gets "last HH:MM ET"
  P=await open();const dot0=P.$('.wt-prim circle[r="3.4"]').getAttribute("cx");ok(!primTxt(P).some(t=>/^last /.test(t)),"M2: no 'last' label when the price is 10 minutes old");P.close();
  P=await open({now:"2026-12-15T16:00:00Z",ls:{mdWeekUi:'{"off":{"chart":false}}'}});
  ok(P.$('.wt-prim circle[r="3.4"]').getAttribute("cx")===dot0&&P.$$(".wt-nowl").some(t=>t.textContent==="11:00"),"M2: at 11:00 the dot stays at the 08:00 candle");
  ok(primTxt(P).indexOf("last 08:00 ET")>=0,"M2: the lane says last 08:00 ET");
  ok(P.$$("#wtChart text.wt-lst").some(t=>/last .*08:00 ET/.test(t.textContent)),"M2: the 4H chart says last 08:00 ET too");
  P.close();
  // M3: % today is against the close before the current trading day, even when the daily file lacks today's bar
  P=await open({files:f=>{const k="~/TradingCharts/data_live/NQ_D1_ET.csv";f[k]=f[k].split("\n").filter(l=>!/^2026-12-15,/.test(l)).join("\n")}});
  {const d=csvRows(P,"NQ_D1_ET.csv"),mon=+d[d.length-1][4],m=csvRows(P,"NQ_15m_ET.csv"),px=+m[m.length-1][4];
   ok(d[d.length-1][0]==="2026-12-14"&&rowPc(P,"US100")===pcFmt((px-mon)/mon*100),"M3: US100 % today is the last price against the Mon close ("+rowPc(P,"US100")+")")}
  // M4: a Sunday window sits in Monday's column, labelled Sun
  await P.click('.wt-wlb[data-wsel="USDJPY"]');
  {const c=P.$$(".wt-tgr>div");ok(c.length===5&&/^Mon 14.*Sun 18:20.18:50/.test(c[0].textContent)&&!/Sun/.test(c.slice(1).map(x=>x.textContent).join("")),"M4: Tankan's Sunday window is under Mon, labelled Sun")}
  P.close();
  // F2: the collapsed timeline names the release time
  P=await open({now:"2026-12-15T13:40:00Z",ls:{mdWeekUi:'{"off":{"timeline":true}}'}});
  ok(/next Tue 09:45 Flash PMI/.test(P.$("#wt-s-timeline").textContent),"F2: collapsed timeline says next Tue 09:45 Flash PMI");
  P.close();
  // F1 / fix 8: after the Friday close the week reads as closed
  P=await open({now:"2026-12-18T22:30:00Z"});
  ok(P.$$(".wt-lab").some(e=>/week closed/.test(e.textContent))&&!P.$$(".wt-lab").some(e=>/upcoming/.test(e.textContent)),"F1: Friday 17:30 the axis says week closed");
  {const t=P.$("#wt-s-today").textContent;ok(!/Trade allowed/.test(t)&&/Week closed/.test(t),"Today says Week closed, not Trade allowed")}
  ok(!P.$('[data-act="wkstar"]'),"no Star the picks button once the week has closed");
  ok(P.errs.length===0,"no page errors ("+P.errs.join(" | ")+")");
  P.close();
  // Saturday: the market is closed
  P=await open({now:"2026-12-19T17:00:00Z"});
  {const t=P.$("#wt-s-today").textContent;ok(/Week of 21.25 Dec/.test(P.$(".wt-wkh h1").textContent)&&/Market closed/.test(t)&&/Opens Sun 17:00 ET/.test(t)&&!/Trade allowed/.test(t),"Saturday: the coming week's Today says Market closed, opens Sun 17:00 ET")}
  P.close();
  // past week: no Star prompt; S2: older weeks use 4H closes, then say where the history ends
  P=await open();await P.click('[data-act="prev"]');
  ok(!P.$('[data-act="wkstar"]'),"a past week has no Star the picks button");
  await P.click('[data-act="prev"]');
  ok(P.$(".wt-prim polyline")&&primTxt(P).indexOf("4H closes")>=0,"S2: two weeks back (before the 15m file) draws from 4H closes");
  for(let i=0;i<12;i++)await P.click('[data-act="prev"]');
  ok(P.$(".wt-prim .wt-msg")&&/price history starts Tue 6 Oct/.test(P.$(".wt-prim .wt-msg").textContent),"S2: a week older than every file says where the history starts ("+(P.$(".wt-prim .wt-msg")||{textContent:""}).textContent+")");
  ok(bad(P).length===0&&P.errs.length===0,"no undefined / NaN text or page errors on old weeks ("+bad(P).join(",")+P.errs.join(" | ")+")");
  P.close();
  // N5: a journal time written H:MM still gets its marker
  P=await open({db:st=>{st["trades/t3"].time="9:05"}});
  ok(primTxt(P).indexOf("−0.50R")>=0,"N5: a trade at 9:05 is marked on the lane");
  // fix 8: the chart pack appears when the daily job builds it, and redrawn images are swapped in
  ok(P.$$('#wt-s-pack img[src^="data:"]').length===0,"pack: no images before the pack is built");
  const PNG1=Buffer.from("png-one").toString("base64"),PNG2=Buffer.from("png-two").toString("base64"),dir="~/SFP Journal/2026/W2026-12-14/US100/";
  P.claude.files["~/SFP Journal/2026/M2026-12/US100-monthly.png"]={b64:PNG1};for(const n of ["chartpack-1-bias.png","chartpack-2-exec-1H.png","chartpack-3-exec-4H.png"])P.claude.files[dir+n]={b64:PNG1};
  await P.tick();await sleep(300);await P.settle();
  ok(P.$$('#wt-s-pack img[src$="'+PNG1+'"]').length===4,"pack: the next minute's check shows its 4 images ("+P.$$('#wt-s-pack img[src^="data:"]').length+")");
  for(const n of ["chartpack-1-bias.png","chartpack-2-exec-1H.png","chartpack-3-exec-4H.png"])P.claude.files[dir+n]={b64:PNG2};
  for(let i=0;i<5;i++)await P.tick();await sleep(300);
  ok(P.$$('#wt-s-pack img[src$="'+PNG2+'"]').length===3,"pack: redrawn images are swapped in within 5 minutes");
  ok(P.errs.length===0,"no page errors ("+P.errs.join(" | ")+")");
  P.close();
  // S5: in the web app a calendar sync does not wipe a focused plan-notes edit
  P=await open({noDesk:true});
  {const ta=P.$('#wt-s-notes textarea[data-pf="plan"]');ta.focus();ta.value="Typing";P.claude.fire("calweeks");await sleep(300);await P.settle();
   ok(ta.isConnected&&P.d.activeElement===ta&&ta.value==="Typing","S5: a calendar sync keeps the focused plan notes");
   ta.dispatchEvent(new P.w.Event("change",{bubbles:true}));await P.settle();ok(P.plan("US100").plan==="Typing","S5: the edit then saves");
   ta.blur();P.claude.fire("calweeks");await sleep(300);await P.settle();ok(!ta.isConnected,"S5: without focus the same sync re-renders (the check above is live)")}
  ok(P.errs.length===0,"no page errors ("+P.errs.join(" | ")+")");
  P.close();
  // N6: This week leaves the event editor
  P=await open();await P.click('[data-act="prev"]');await P.click('[data-act="wktoday"]');ok(P.$(".wt-nowl")&&P.errs.length===0,"N6: This week returns cleanly");P.close();

  console.log("week_timeline: "+(fails?"FAIL":"PASS")+" ("+(n-fails)+"/"+n+")");
  process.exit(fails?1:0);
})().catch(e=>{console.error(e);process.exit(1)});

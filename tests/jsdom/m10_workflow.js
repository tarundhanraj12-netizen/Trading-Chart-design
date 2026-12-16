// m10_workflow.js <candidate.html> <base.html>: M10 checks of the Chart-tab left column (WORKFLOW, QUICK LINKS, calendar fold, footer, strip).
// Same fake world as render.js / week_timeline.js (fixed clock 2026-12-15 08:10 New York, synthetic prices, fixture db), with extra CHK ticks,
// grades and one closed desk position so every workflow state occurs. Nothing real is read or written: the "folder" is an in-memory map.
//  D  workflow states == the Journal's "My process" ticks (the only place the CHK ticks are shown and set) and the Week tab's trade list (wtCtx().tw)
//  L  every quick link / workflow row reaches the same state as the top bar path (view, week, asset, form, rendered page)
//  S  the strip shows FLOW / LINKS only when collapsed, with the same states; no dead controls in the column
//  F  the calendar fold is remembered across re-render and reload, as before
//  B  "Back up now" writes byte-identical files to the base app's
//  G  wtCentreW() / wtHeights() give the base app's numbers, with and without the desk class
//  C  CSS: M10's own rules (the MARKET DESK M10 block, to the end of the sheet) are all added against the base, all on the new M10 classes,
//     no colour literals, no :root; no base rule in M10's scopes removed or changed. Later milestones' own CSS (the M10c Calendar block, the
//     M10d Charts removal) is judged by csslint.js in run_all.sh, not here.
"use strict";
const fs=require("fs"),path=require("path"),cp=require("child_process");
const {JSDOM,VirtualConsole}=require("jsdom");
const prices=require("./prices.js");
const [APP,BASE]=process.argv.slice(2);
if(!APP||!BASE){console.error("usage: node m10_workflow.js <candidate.html> <base.html>");process.exit(2)}
const HTML=fs.readFileSync(APP,"utf8"),BHTML=fs.readFileSync(BASE,"utf8");
const FIX=JSON.parse(fs.readFileSync(path.join(__dirname,"fixture.json"),"utf8"));
const NOW=Date.parse(FIX.now),WS="2026-12-14";
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
let CUR=null;process.on("unhandledRejection",e=>{if(CUR)CUR("unhandledrejection",e)});process.on("uncaughtException",e=>{if(CUR)CUR("uncaught",e)});

// extra test data: ticks in every combination, a graded trade, a closed desk position (graded)
function seed(store){const P=store["weeks/"+WS].plans;
  P.EURUSD=Object.assign({},P.EURUSD,{chk:{bias:true,profile:true},wprof:"high"});
  P.US100=Object.assign({},P.US100,{chk:{bias:true,profile:true,news:true}});
  P.XAUUSD=Object.assign({},P.XAUUSD,{chk:{bias:true}});
  P.GBPUSD=Object.assign({},P.GBPUSD,{chk:{news:true}});
  P.US500=Object.assign({},P.US500,{chk:{bias:false,profile:true},wprof:"low"});
  store["trades/t3"]=Object.assign({},store["trades/t3"],{process:"A"});
  store["positions/p2"]={sym:"XAUUSD",dir:-1,t:Date.parse("2026-12-14T14:00:00Z")/1000,entry:2660,sl:2668,tp:2644,res:{kind:"target",R:2},grade:"B",week:WS,note:"Fixture closed position"}}

function makeClaude(win,o){
  const clone=v=>v===undefined?undefined:JSON.parse(JSON.stringify(v));
  const store=clone(FIX.db),subs=[],files=Object.assign({},prices.files("~/TradingCharts/data_live")),writes=[],fw=[];
  files["~/TradingCharts/forexfactory_calendar_ET.csv"]=FIX.calendarHeader+"\n"+FIX.calendar.join("\n")+"\n";
  files["~/TradingCharts/earnings_calendar_ET.csv"]=FIX.earningsHeader+"\n"+FIX.earnings.join("\n")+"\n";
  if(o.seed!==false)seed(store);if(o.db)o.db(store);
  const later=f=>Promise.resolve().then(f),fire=k=>subs.slice().forEach(([sk,f])=>{if(k&&sk!==k)return;try{f()}catch(e){}});
  const colDocs=c=>Object.keys(store).filter(k=>k.slice(0,k.indexOf("/"))===c).sort().map(k=>({id:k.slice(k.indexOf("/")+1),exists:true,data:()=>clone(store[k])}));
  const sub=(k,f)=>{later(()=>{subs.push([k,f]);f()});return()=>{}};
  const db={doc:p=>({onSnapshot:cb=>sub(p,()=>cb({id:p.split("/")[1],exists:p in store,data:()=>clone(store[p])})),
      get:()=>later(()=>({id:p.split("/")[1],exists:p in store,data:()=>clone(store[p])})),
      set:v=>later(()=>{writes.push(p);store[p]=clone(v);fire()}),update:v=>later(()=>{writes.push(p);store[p]=Object.assign(store[p]||{},clone(v));fire()}),
      delete:()=>later(()=>{writes.push(p);delete store[p];fire()})}),
    collection:c=>({onSnapshot:cb=>sub(c,()=>cb({docs:colDocs(c),size:colDocs(c).length}))})};
  const nf=p=>{const e=new win.Error("not_found: "+p);e.code="not_found";return e};
  const desktop={fs:{readFile:(p,enc)=>later(()=>{const v=files[p];if(v===undefined)throw nf(p);if(enc==="base64")return typeof v==="string"?Buffer.from(v).toString("base64"):v.b64;return typeof v==="string"?v:Buffer.from(v.b64,"base64").toString("latin1")}),
      writeFile:(p,d,enc)=>later(()=>{fw.push({p,enc:enc||"",bytes:typeof d==="string"?d:Buffer.from(d).toString("base64")});files[p]=typeof d==="string"?d:{b64:Buffer.from(d).toString("base64")}}),
      exists:p=>later(()=>p in files),mkdir:(p,op)=>later(()=>{fw.push({p,mkdir:JSON.stringify(op||null)})})},
    permissions:{state:async()=>"granted",request:async()=>({"full-access":"granted"})},app:{dock:{setIcon:async()=>{}}},window:{setOptions:async()=>{}}};
  return {use:n=>Promise.resolve(n==="db"?db:n==="desktop"?desktop:null),store,writes,files,fw,fire};
}

async function open(o){o=o||{};const errs=[];const log=(k,e)=>errs.push(k+": "+(e&&e.message?e.message:String(e)).slice(0,200));CUR=log;
  const vc=new VirtualConsole();vc.on("jsdomError",e=>log("jsdomError",e&&e.detail&&e.detail.message?e.detail:e));vc.on("error",(...a)=>log("console.error",a.map(String).join(" ")));
  let claude=null;
  const dom=new JSDOM(o.html||HTML,{url:"https://app.local/market-desk.html",runScripts:"dangerously",pretendToBeVisual:true,virtualConsole:vc,beforeParse(w){
    const RD=w.Date;function FD(...a){if(!new.target)return new RD(NOW).toString();return a.length?new RD(...a):new RD(NOW)}FD.prototype=RD.prototype;FD.now=()=>NOW;FD.UTC=RD.UTC;FD.parse=RD.parse;w.Date=FD;
    w.localStorage.clear();w.localStorage.setItem("sfpView",o.view||"exec");for(const k in (o.ls||{}))w.localStorage.setItem(k,o.ls[k]);
    if(o.size){Object.defineProperty(w,"innerWidth",{value:o.size[0],configurable:true});Object.defineProperty(w,"innerHeight",{value:o.size[1],configurable:true})}
    const noop=()=>{},px=b=>new Proxy(b,{get(t,k){if(k in t)return t[k];if(typeof k==="symbol")return undefined;return noop}});
    const ser=()=>{let d=[];return px({setData:x=>{d=x||[]},update:b=>{d.push(b)},data:()=>d,createPriceLine:()=>px({}),coordinateToPrice:()=>null,priceToCoordinate:()=>null,priceScale:()=>px({options:()=>({autoScale:true}),width:()=>60}),options:()=>({})})};
    const ts=()=>px({getVisibleLogicalRange:()=>null,getVisibleRange:()=>null,coordinateToLogical:()=>null,logicalToCoordinate:()=>null,timeToCoordinate:()=>null,coordinateToTime:()=>null,scrollPosition:()=>0,options:()=>({barSpacing:6,rightOffset:4}),width:()=>800,height:()=>28});
    w.LightweightCharts={createChart:(el,op)=>{const T=ts(),PS=px({options:()=>({autoScale:true}),width:()=>60});return px({addCandlestickSeries:ser,addLineSeries:ser,addHistogramSeries:ser,addAreaSeries:ser,addBarSeries:ser,addBaselineSeries:ser,timeScale:()=>T,priceScale:()=>PS,options:()=>Object.assign({layout:{textColor:"#ccc"}},op||{}),paneSize:()=>({width:800,height:400}),chartElement:()=>el,autoSizeActive:()=>true})},
      CrosshairMode:{Normal:0,Magnet:1},LineStyle:{Solid:0,Dotted:1,Dashed:2},PriceScaleMode:{Normal:0},ColorType:{Solid:"solid"},version:()=>"stub"};
    w.fetch=()=>Promise.resolve({ok:false,status:404,json:async()=>({}),text:async()=>""});
    w.ResizeObserver=class{observe(){}unobserve(){}disconnect(){}};w.IntersectionObserver=class{observe(){}unobserve(){}disconnect(){}takeRecords(){return[]}};
    w.matchMedia=q=>({matches:false,media:q,addEventListener(){},removeEventListener(){},addListener(){},removeListener(){}});
    w.Element.prototype.scrollIntoView=function(){};w.scrollTo=()=>{};w.HTMLElement.prototype.scrollTo=function(){};
    let rafN=0;w.requestAnimationFrame=cb=>++rafN>200?rafN:w.setTimeout(()=>cb(NOW),16);w.cancelAnimationFrame=()=>{};
    const ctx=new Proxy({measureText:t=>({width:String(t).length*6}),createLinearGradient:()=>({addColorStop(){}}),getImageData:()=>({data:new Uint8ClampedArray(4)}),getLineDash:()=>[]},{get(t,k){return k in t?t[k]:()=>{}},set(){return true}});
    w.HTMLCanvasElement.prototype.getContext=function(){return ctx};w.HTMLCanvasElement.prototype.toDataURL=function(){return"data:image/png;base64,"};w.URL.createObjectURL=()=>"blob:t/1";w.URL.revokeObjectURL=()=>{};
    w.claude=claude=makeClaude(w,o)}});
  const w=dom.window,d=w.document,snap=()=>(d.getElementById("main")||{}).innerHTML+"\u0001"+(d.getElementById("side")||{}).innerHTML;
  const settle=async()=>{const t0=Date.now();let last=snap(),st=Date.now();while(Date.now()-t0<15000){await sleep(100);const c=snap();if(c!==last){last=c;st=Date.now()}else if(Date.now()-st>=900)return}};
  await settle();
  const ev=x=>{const sc=d.createElement("script");sc.textContent="window.__ev=(function(){return ("+x+")})()";d.head.appendChild(sc);sc.remove();const v=w.__ev;w.__ev=undefined;return v};
  return {w,d,errs,claude,settle,ev,$:s=>d.querySelector(s),$$:s=>[...d.querySelectorAll(s)],
    click:async s=>{const el=typeof s==="string"?d.querySelector(s):s;if(!el)throw new Error("not found: "+s);el.click();await settle()},
    state:()=>{const m=d.getElementById("main"),h=m.querySelector("h1"),dt=m.querySelector(".card.detail");return {view:w.localStorage.getItem("sfpView"),tab:(d.querySelector('.mdnav [aria-current="page"]')||{dataset:{}}).dataset.viewGo,
      week:h?h.textContent:"",sel:dt?dt.getAttribute("aria-label"):"",form:!!m.querySelector('[data-act="savetrade"]'),exsym:w.localStorage.getItem("sfpExSym")}},
    sym:()=>{const e=d.querySelector("#side .mkr.on, #side .lsm.on");return e?e.dataset.exsym:""},
    main:()=>d.getElementById("main").innerHTML,close:()=>{CUR=null;w.close()}};
}

let fails=0,n=0;const ok=(c,m)=>{n++;if(c)console.log("  ok  ",m);else{fails++;console.log("  FAIL",m)}};
const WEEK_H="Week of 14\u201318 Dec 2026";
const flowOf=(P,sel)=>P.$$(sel).map(b=>["done","cur","open"].find(c=>b.classList.contains(c)));

(async()=>{
  const assets=FIX.db["settings/app"].assets;
  console.log("== D: workflow states vs the Journal's ticks and the Week tab's trades (every asset, this week "+WS+")");
  let P=await open();
  ok(P.$("#side .mdwf .mdwl")&&P.$$("#side .mdwr").length===5,"the Chart tab's left column has WORKFLOW with 5 rows");
  ok(/^WORKFLOW · [A-Z0-9]+$/.test(P.$(".mdwh span").textContent),"header reads WORKFLOW · <asset> ("+P.$(".mdwh span").textContent+")");
  ok(P.$$(".mdwr .mdwt b").map(b=>b.textContent).join("|")==="Weekly bias|Weekly profile|News trigger|Execution|Review","step names as the spec");
  const exp={},got={};
  for(const a of assets){
    await P.click('.mkr[data-exsym="'+a+'"]');
    ok(P.sym()===a&&P.$(".mdwh span").textContent==="WORKFLOW · "+a,a+": the watchlist row switches the workflow asset");
    got[a]=flowOf(P,"#side .mdwr");
    const tw=JSON.parse(P.ev('JSON.stringify(wtCtx("'+WS+'","2026-12-15",wkGrade("'+WS+'"),"").tw.filter(t=>t.asset==="'+a+'").map(t=>({p:t.process||""})))'));
    const st=P.claude.store,own=Object.keys(st).filter(k=>/^trades\//.test(k)&&st[k].week===WS&&st[k].asset===a).length+Object.keys(st).filter(k=>/^positions\//.test(k)&&st[k].sym===a&&st[k].week===WS&&st[k].res).length;
    ok(tw.length===own,a+": the Week tab's trade list has the trades in the db ("+tw.length+")");
    exp[a]={tw};
  }
  P.close();
  // the Journal: the only place the CHK ticks are shown; reached through the workflow row (fresh page per asset, the Journal state is page-wide)
  for(const a of assets){
    P=await open({ls:{sfpExSym:a}});
    ok(P.sym()===a,a+": chart asset from sfpExSym");
    const g=got[a],sub=P.$$("#side .mdwr small").map(x=>x.textContent);
    await P.click('#side .mdwr[data-mdstep="1"]');
    const s=P.state();ok(s.view==="week"&&s.tab==="week"&&s.week===WEEK_H&&s.sel===a,a+": the row opens the Journal on this week with "+a+" selected");
    const ck=k=>{const b=P.$('.ck[data-chk="'+k+'"]');return b?b.getAttribute("aria-pressed")==="true":null};
    const J=[ck("bias"),ck("profile"),ck("news")];
    ok(J.every(x=>x!==null),a+": the Journal shows the three process ticks");
    const tw=exp[a].tw,graded=tw.length>0&&tw.every(t=>t.p);
    const want=[J[0],J[1],J[2],tw.length>0,graded],cur=want.indexOf(false),wantSt=want.map((x,i)=>x?"done":i===cur?"cur":"open");
    ok(JSON.stringify(g)===JSON.stringify(wantSt),a+": workflow "+g.join(",")+" == Journal ticks "+J.map(x=>x?"✓":"·").join("")+" + Week-tab trades "+tw.length+(tw.length?" (grades "+tw.map(t=>t.p||"-").join("")+")":""));
    const pl=(P.claude.store["weeks/"+WS].plans||{})[a]||{};
    ok(sub[0]===({long:"Long",short:"Short",wait:"Wait"}[pl.bias]||"Bias not set"),a+": bias sub-line is the stored plan bias ("+sub[0]+")");
    ok(sub[1]===({low:"Low formed",high:"High formed"}[pl.wprof]||"High / low not formed yet"),a+": profile sub-line is the Week tab's weekly profile ("+sub[1]+")");
    ok(!/undefined|NaN|null/.test(sub.join(" ")),a+": no undefined / NaN / null in the sub-lines");
    ok(P.errs.length===0,a+": no page errors"+(P.errs.length?" "+P.errs.join(" | "):""));
    P.close();
  }
  console.log("== D: a tick set in the Journal reaches the workflow; positions arriving while the Chart tab is open refresh it in place");
  P=await open({ls:{sfpExSym:"GBPUSD"}});
  const g0=flowOf(P,"#side .mdwr");
  await P.click('#side .mdwr[data-mdstep="1"]');await P.click('.ck[data-chk="bias"]');
  ok(P.claude.store["weeks/"+WS].plans.GBPUSD.chk.bias===true,"ticking bias in the Journal saves the plan");
  await P.click('.mdnav [data-view-go="exec"]');
  const g1=flowOf(P,"#side .mdwr");
  ok(g0[0]==="cur"&&g1[0]==="done"&&g1[1]==="cur","GBPUSD: step 1 goes from current to done, step 2 becomes current ("+g0.join(",")+" -> "+g1.join(",")+")");
  P.claude.store["positions/p3"]={sym:"GBPUSD",dir:-1,t:Date.parse("2026-12-15T13:00:00Z")/1000,entry:1.27,sl:1.272,tp:1.266,res:{kind:"stop",R:-1},week:WS};
  const side0=P.$("#side .mdwf").outerHTML;P.claude.fire("positions");await sleep(1700);
  const g2=flowOf(P,"#side .mdwr");
  ok(g2[3]==="done"&&g2[4]==="open"&&/1 trade this week/.test(P.$('#side .mdwr[data-mdstep="4"] small').textContent),"a closed desk position arriving on the Chart tab marks Execution done within 1.5 s ("+g2.join(",")+")");
  ok(P.$("#side .mdwf").outerHTML!==side0&&P.$("#side .mkc"),"only the workflow rows were rebuilt (MARKETS still there)");
  ok(P.errs.length===0,"no page errors");P.close();

  console.log("== L: quick links and rows reach the same place as the top bar");
  const cmpNav=async(label,viaLink,viaTop)=>{const A=await open();await viaLink(A);const B=await open();await viaTop(B);
    const sa=A.state(),sb=B.state();ok(JSON.stringify(sa)===JSON.stringify(sb),label+": same state ("+JSON.stringify(sa)+")");
    ok(A.main()===B.main(),label+": same rendered page ("+A.main().length+" b)");ok(A.errs.length===0&&B.errs.length===0,label+": no page errors");A.close();B.close()};
  for(const [v,t] of [["plan","Weekly plan"],["cal","News calendar"],["study","Study library"]]){
    await cmpNav(t+" (expanded)",async A=>{const b=A.$$(".mdqr").find(x=>x.textContent===t);ok(b&&b.dataset.viewGo===v,t+" carries data-view-go="+v);await A.click(b)},async B=>B.click('.mdnav [data-view-go="'+v+'"]'));
    await cmpNav(t+" (strip)",async A=>{await A.click('[data-act="exl"]');await A.click(A.$$(".lsq").find(x=>x.getAttribute("aria-label").indexOf(t)===0))},async B=>{await B.click('[data-act="exl"]');await B.click('.mdnav [data-view-go="'+v+'"]')});
  }
  const toJournal=async(B,a)=>{await B.click('.mdnav [data-view-go="week"]');await B.click('[data-act="today"]');if(B.state().sel!==a)await B.click('.tile[data-asset="'+a+'"]')};
  await cmpNav("New journal entry",async A=>A.click(A.$$(".mdqr").find(x=>x.textContent==="New journal entry")),async B=>{const a=B.sym();await toJournal(B,a);await B.click('[data-act="newtrade"]')});
  await cmpNav("New journal entry (strip)",async A=>{await A.click('[data-act="exl"]');await A.click('.lsq[data-mdnew="1"]')},async B=>{const a=B.sym();await B.click('[data-act="exl"]');await toJournal(B,a);await B.click('[data-act="newtrade"]')});
  for(const k of [1,3,5])await cmpNav("Workflow row "+k,async A=>A.click('.mdwr[data-mdstep="'+k+'"]'),async B=>toJournal(B,B.sym()));
  await cmpNav("FLOW circle 4 (strip)",async A=>{await A.click('[data-act="exl"]');await A.click('.lsf[data-mdstep="4"]')},async B=>{await B.click('[data-act="exl"]');await toJournal(B,B.sym())});
  P=await open();const w0=P.claude.writes.length,a0=P.sym();await P.click(P.$$(".mdqr").find(x=>x.textContent==="New journal entry"));const f1=P.state();
  ok(f1.form&&f1.sel===a0&&f1.week===WEEK_H,"New journal entry opens the Journal on this week with the trade form for the chart's asset ("+a0+")");
  ok(P.claude.writes.length===w0,"no db writes from navigating ("+(P.claude.writes.length-w0)+"; "+w0+" during load, as the base)");P.close();

  console.log("== S: strip FLOW / LINKS only when collapsed; no dead controls");
  P=await open();const wl=P.claude.writes.length;
  ok(!P.$(".lstrip")&&!P.$(".lsfl")&&!P.$(".lsql")&&P.$(".mdwf")&&P.$(".mdql"),"expanded: no strip groups; WORKFLOW and QUICK LINKS shown");
  const card=flowOf(P,"#side .mdwr");
  await P.click('[data-act="exl"]');
  ok(P.$(".lstrip .lsfl")&&P.$$(".lsfl .lsf").length===5&&P.$$(".lsql .lsq").length===4&&!P.$(".mdwf")&&!P.$(".mdql"),"collapsed: FLOW has 5 circles, LINKS has 4 icons, the card sections are gone");
  ok(P.$$(".lstrip .lslab").map(x=>x.textContent).join(",")==="MARKETS,FLOW,LINKS","strip captions MARKETS, FLOW, LINKS");
  ok(JSON.stringify(flowOf(P,".lsf"))===JSON.stringify(card),"strip circles have the card's states ("+card.join(",")+")");
  ok(P.$$(".lsf i").map((x,i)=>x.querySelector("svg")?"v":x.textContent).every((t,i)=>t==="v"?card[i]==="done":t===String(i+1)),"done circles show a check, the others their number");
  ok(P.$$(".lstrip button").every(b=>b.title&&b.getAttribute("aria-label")),"every strip button has a tooltip and a label");
  const order=[...P.$(".lstrip").children].map(e=>e.className.split(" ")[0]);
  ok(order.join(",")==="lsb,lslab,lsmk,lsdv,lslab,lsfl,lsdv,lslab,lsql,lfill,lsb,lsb","strip order: expand, MARKETS, FLOW, LINKS, filler, calendar, Back up now ("+order.join(",")+")");
  const live=b=>["act","exsym","viewGo","mdgo","day","mon"].some(k=>b.dataset[k]!=null);
  ok(P.$$("#side button").every(live),"collapsed: every button in the column has a handler attribute");
  await P.click('.lstrip [data-act="exl"]');
  ok(P.$$("#side button").every(live),"expanded: every button in the column has a handler attribute ("+P.$$("#side button").length+")");
  ok(P.$$("#side summary").length===1&&P.$(".mdfold>summary.mdsum"),"the only other control is the fold's summary");
  ok(P.$$('input[type="checkbox"],[role="checkbox"]').filter(x=>P.$("#side").contains(x)).length===0,"no checkboxes in the column (read-only workflow)");
  ok(P.claude.writes.length===wl,"no db writes from collapsing / expanding the column");
  P.close();
  // the other tabs of the top bar; a view the top bar no longer has (M10d: desk, charts) must open the Chart tab, with its left column, from a saved sfpView
  const TABS=JSON.parse((/const MD_TABS=(\[\[[^;]*\]\]);/.exec(HTML)||[,"[]"])[1]).map(t=>t[0]);
  for(const v of ["plan","charts","cal","study","desk","week","review","insights"]){P=await open({view:v});
    if(TABS.includes(v))ok(!P.$("#side .mdwf,#side .mdql,#side .mdfold,#side .lsfl"),v+": no M10 sections in its left column");
    else ok(P.$('.mdnav [aria-current="page"][data-view-go="exec"]')&&P.w.localStorage.getItem("sfpView")===v&&P.$("#side .mdwf")&&P.$("#side .mdql"),v+" (no longer a tab): a saved sfpView opens the Chart tab, with WORKFLOW and QUICK LINKS");
    ok(P.errs.length===0,v+": no page errors");P.close()}

  console.log("== F: calendar fold, remembered as before");
  P=await open();
  const fold=()=>P.$("#side details.sidecal.mdfold");
  ok(fold()&&!fold().open&&P.w.localStorage.getItem("sfpSideCal")===null,"folded by default (first launch)");
  ok(fold().querySelector(".cal.box .g")&&fold().querySelector(".mstat")&&fold().querySelector(".mdnote"),"the fold holds the month calendar, month stats and the green / red note");
  ok(P.$(".mdft")&&!P.$(".mdft").contains(fold())&&/^Charts: ~\/SFP Journal$/.test(P.$(".mdft span").textContent)&&P.$('.mdft [data-act="backup"]'),"footer outside the fold: Charts folder and Back up now");
  fold().open=true;fold().dispatchEvent(new P.w.Event("toggle"));
  ok(P.w.localStorage.getItem("sfpSideCal")==="1","opening it saves sfpSideCal=1");
  P.ev("render()");ok(fold().open,"still open after a re-render");
  await P.click('.mkr[data-exsym="US100"]');ok(fold().open,"still open after switching the asset");
  const ls=P.w.localStorage.getItem("sfpSideCal");P.close();
  P=await open({ls:{sfpSideCal:ls}});ok(fold().open,"still open after a reload");
  fold().open=false;fold().dispatchEvent(new P.w.Event("toggle"));ok(P.w.localStorage.getItem("sfpSideCal")==="","closing saves it folded");
  await P.click(fold().querySelector('[data-mon="1"]'));ok(fold()&&!fold().open&&/January 2027/.test(P.$("#side .cal .ch b").textContent),"month navigation inside the fold works");
  await P.click('[data-act="exl"]');await P.click('.lstrip [data-act="excal"]');
  ok(!P.$(".lstrip")&&fold().open&&P.w.localStorage.getItem("sfpSideCal")==="1","the strip's calendar button opens the column with the fold open (as M6)");
  P.close();
  P=await open({ls:{sfpSideCal:"1"}});await P.click('#side .mdfold [data-day="2026-12-14"]');
  const Bq=await open({html:BHTML,ls:{sfpSideCal:"1"}});await Bq.click('#side .sidecal [data-day="2026-12-14"]');
  ok(P.state().tab==="week"&&Bq.state().tab==="week"&&P.main()===Bq.main(),"a day click in the fold opens that day in the Journal, same page as the base app");P.close();Bq.close();

  console.log("== B: Back up now writes the same bytes as the base app");
  const bk=async html=>{const Q=await open({html});const n0=Q.claude.fw.length;await Q.click('#side [data-act="backup"]');await sleep(300);await Q.settle();
    const out=Q.claude.fw.slice(n0);const t=Q.$("#side .mdft, #side .sfoot").textContent;Q.close();return {out,t}};
  const A=await bk(BHTML),B=await bk(HTML);
  ok(A.out.length>=3&&A.out.some(x=>/backups\/sfp-journal-2026-12-15\.json$/.test(x.p))&&A.out.some(x=>/sfp-journal-trades-2026-12-15\.csv$/.test(x.p)),"base: the backup wrote mkdir + json + csv ("+A.out.map(x=>x.p.replace(/^.*\//,"")).join(", ")+")");
  ok(JSON.stringify(A.out)===JSON.stringify(B.out),"candidate wrote byte-identical files to the same paths ("+B.out.filter(x=>x.bytes).map(x=>x.bytes.length+" b").join(", ")+")");
  ok(B.out.every(x=>/^~\/SFP Journal\/backups/.test(x.p)),"only the in-memory test folder was written");
  ok(/last 2026-12-15/.test(B.t),"the footer shows the new last-backup date ("+B.t.trim()+")");

  // M11W (T-24): the Week tab no longer has the shell's 224 px side column beside it, so wtCentreW() is the base's + 224 by design; the
  // stored layouts carry v:2 so M11W's one-time migration (which opens a folded right column once) leaves the 4 lc / rc cases as given
  console.log("== G: wtHeights equal the base app's, wtCentreW = the base's + 224 (M11W: no side column on the Week tab), with and without the desk class");
  for(const size of [[1440,900],[1920,1080],[1280,800]]){
    const vals=async html=>{const r=[];let e=0;for(const [lc,rc] of [[true,true],[false,true],[true,false],[false,false]]){const Q=await open({html,view:"plan",size,ls:{mdWeekUi:JSON.stringify({v:2,lc,rc})}});
      for(const desk of [true,false]){Q.d.documentElement.classList.toggle("desk",desk);r.push([desk,lc,rc,Q.ev("wtCentreW()"),Q.ev("JSON.stringify(wtHeights(2,5))"),Q.ev("JSON.stringify(wtHeights(1,0))"),Q.ev("wtCentreW()-2-Math.round((window.innerWidth>=1800?15:13)*6.6)-1<(window.innerWidth>=1800?842:730)")])}
      e+=Q.errs.length;Q.close()}return {r,e}};
    const a=await vals(BHTML),b=await vals(HTML);
    // heights: identical while the Today strip wraps the same way in both (wtTd2, a const the injected script cannot reach, so its test is
    // repeated here on wtCentreW()); where the base's narrower centre
    // wrapped it to two rows and the wider M11W centre does not, the lanes get that row back: H grows by at most the two-row minus one-row
    // height (clamped by wtHeights' own limits), hPk / hOth / AH unchanged
    const f=size[0]>=1800?15:13,dT=Math.round(f*7.4)-Math.round(f*3.8),hOk=(p,q,x,y)=>{if(x[6]===y[6])return p===q;const P=JSON.parse(p),Q=JSON.parse(q);
      return x[6]===true&&y[6]===false&&P.hPk===Q.hPk&&P.hOth===Q.hOth&&P.AH===Q.AH&&Q.H>=P.H&&Q.H-P.H<=dT};
    let unwrap=0;const same=a.r.length===8&&b.r.length===8&&a.r.every((x,i)=>{const y=b.r[i];if(x[6]!==y[6])unwrap++;return x[0]===y[0]&&x[1]===y[1]&&x[2]===y[2]&&hOk(x[4],y[4],x,y)&&hOk(x[5],y[5],x,y)&&Math.abs(y[3]-(x[3]+224))<1e-9});
    ok(same&&a.e===0&&b.e===0,size.join("x")+": 8 cases, centre = base + 224, heights identical"+(unwrap?" except "+unwrap+" where the base's Today strip wrapped and M11W's does not (H "+a.r.find((x,i)=>x[6]!==b.r[i][6])[4]+" -> "+b.r.find((y,i)=>y[6]!==a.r[i][6])[4]+")":"")+" (e.g. centre "+a.r[0][3]+" -> "+b.r[0][3]+", heights "+b.r[0][4]+" desk / "+b.r[1][4]+" no desk)");
  }

  console.log("== C: CSS: M10's own rules (the MARKET DESK M10 block), csslint vs base");
  const lint=cp.spawnSync(process.execPath,[path.join(__dirname,"csslint.js"),BASE,APP],{encoding:"utf8"}).stdout;
  const head=(lint.match(/added (\d+), removed (\d+), changed (\d+)/)||[]).slice(1).map(Number);
  // M10's rules as csslint prints them: lint an empty sheet against the M10 block alone (same parser, same printed form)
  const i10=HTML.indexOf("/* MARKET DESK M10 */"),j10=HTML.indexOf("</style>",i10),blk=i10>=0&&j10>i10?HTML.slice(i10,j10):"";
  const tmp=path.join(require("os").tmpdir(),"m10_css_"+process.pid);fs.mkdirSync(tmp,{recursive:true});
  fs.writeFileSync(path.join(tmp,"empty.html"),"<style></style>");fs.writeFileSync(path.join(tmp,"m10.html"),"<style>"+blk+"</style>");
  const own=cp.spawnSync(process.execPath,[path.join(__dirname,"csslint.js"),path.join(tmp,"empty.html"),path.join(tmp,"m10.html")],{encoding:"utf8"}).stdout;
  fs.rmSync(tmp,{recursive:true,force:true});
  const plus=t=>t.split("\n").filter(l=>/^  \+ /.test(l)),m10=plus(own),addedAll=plus(lint);
  const pool=addedAll.slice(),missing=m10.filter(l=>{const k=pool.indexOf(l);if(k<0)return true;pool.splice(k,1);return false});
  ok(blk&&m10.length>0&&missing.length===0,"every rule of M10's block is an added rule against the base, none replaces or changes one ("+m10.length+" rules"+(missing.length?"; not added: "+missing.slice(0,3).join(" | "):"")+")");
  const SC=/(^|[\s,>+~])(\.side \.(md|sfoot\.mdft)|\.lstrip \.ls(dv|fl|ql|f|q)\b)/;
  const gone=lint.split("\n").filter(l=>/^  [-~] /.test(l)&&SC.test(l.replace(/^  [-~]\s+/,"").replace(/ \{.*$/,"")));
  ok(head.length===3&&gone.length===0,"no base rule in M10's scopes removed or changed (whole sheet: added "+head[0]+", removed "+head[1]+", changed "+head[2]+" by other milestones, judged by csslint)");
  const added=m10.map(l=>l.replace(/^  \+\s+/,"").replace(/ \{.*$/,""));
  const sels=added.map(l=>l.slice(l.indexOf(" || ")+4)).flatMap(x=>x.split(/,(?![^(]*\))/).map(y=>y.trim()));
  const baseCss=BHTML;const isNew=c=>!new RegExp("\\."+c+"(?![\\w-])").test(baseCss);
  ok(sels.length>0&&sels.every(x=>/^(\.side \.(md|sfoot\.mdft)|\.lstrip \.ls(dv|fl|ql|f|q)\b)/.test(x)),"every selector of M10's rules starts at .side .md* / .side .sfoot.mdft / .lstrip .ls{dv,fl,ql,f,q} ("+sels.length+")");
  const cls=[...new Set(sels.flatMap(x=>(x.match(/\.[\w-]+/g)||[]).map(c=>c.slice(1))).filter(c=>!["side","lstrip","sfoot","mkc","cur","done","open"].includes(c)))];
  ok(cls.every(isNew),"each class those rules introduce is new in this build ("+cls.join(" ")+")");
  const lits=blk.replace(/\/\*[\s\S]*?\*\//g," ").match(/#[0-9a-fA-F]{3,8}\b|\b(?:rgba?|hsla?)\([^)]*\)/g)||[];
  ok(lits.length===0&&/0 new colour literals/.test(lint),"0 colour literals in M10's rules, 0 new in the whole sheet"+(lits.length?" ("+lits.join(" ")+")":""));
  ok(!/:root/.test(added.join("\n")),"no :root change");

  console.log((fails?"FAIL":"PASS")+" "+(n-fails)+"/"+n);process.exit(fails?1:0);
})().catch(e=>{console.error(e);process.exit(1)});

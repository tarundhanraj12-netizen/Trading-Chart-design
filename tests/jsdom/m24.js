// m24.js <candidate.html>: M24 (T-33) the Studies tab: B plan board, N notes, V week vs plan.
const fs=require("fs"),path=require("path");
const {JSDOM,VirtualConsole}=require("jsdom");
const prices=require("./prices.js");
const [APP]=process.argv.slice(2);
if(!APP){console.error("usage: node m24.js <candidate.html>");process.exit(2)}
const HTML=fs.readFileSync(APP,"utf8");
if(/MARKET DESK M34/.test(HTML)){console.log("SKIP: the M24 Studies views (plan board, notes, week vs plan) are no longer shown (M34, T-48); see m34_board.js");process.exit(0)}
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
const W1="weeks/2026-12-14";
/* M30 (T-43): in the Mac app notes live in <folder>/studies/studies.json; without file access, in the journal's studynotes records */
const SN=X=>{const f=Object.keys(X.claude.files).find(k=>/\/studies\/studies\.json$/.test(k));if(f&&typeof X.claude.files[f]==="string"){const m={};for(const [k,v] of Object.entries(JSON.parse(X.claude.files[f]).notes||{}))m["studynotes/"+k]=v;return m}
  const m={};for(const k of Object.keys(X.claude.store))if(k.startsWith("studynotes/"))m[k]=X.claude.store[k];return m};
const notes=X=>Object.keys(SN(X));
const img=async X=>{const e=new X.w.Event("paste",{bubbles:true,cancelable:true}),f={type:"image/png",arrayBuffer:async()=>new ArrayBuffer(4)};Object.defineProperty(e,"clipboardData",{value:{items:[{kind:"file",type:"image/png",getAsFile:()=>f}]}});X.d.body.dispatchEvent(e);await sleep(300)};
const setv=async(X,sel,v,type)=>{const el=X.$(sel);if(!el)throw new Error("not found: "+sel);el.focus();el.value=v;await X.fire(el,type||"change")};
(async()=>{
  console.log("== B: plan board");
  let X=await open({view:"study"});
  ok(!!X.$("#main .stdy")&&!X.$("#main").hidden&&X.$("#studyEl").hidden&&!X.$("#studyEl iframe"),"Studies renders in the main column; the old frame is hidden and not loaded");
  ok(/Studies \u00b7 week of 14\u201318 Dec 2026/.test(X.$("#main h1").textContent),"header names the week: "+X.$("#main h1").textContent);
  ok(X.$$("#main .stc").length===12,"one card per market ("+X.$$("#main .stc").length+")");
  const c=a=>X.$('#main .stc[aria-label="'+a+'"]');
  ok(/Long/.test(c("US100").querySelector(".tag").textContent)&&c("US100").classList.contains("star")&&c("US100").querySelector('[data-st=bias][data-v=long]').classList.contains("on"),"US100 shows the Week tab's plan: Long, shortlisted");
  ok(/Buy after the week/.test(c("US100").querySelector('[data-stp="US100|plan"]').value),"the plan text is the Week tab's");
  await X.click(c("US100").querySelector('[data-st=bias][data-v=short]'));
  ok(X.claude.store[W1].plans.US100.bias==="short"&&X.claude.store[W1].plans.US100.plan.startsWith("Buy after"),"tapping Short saves his bias in the same week plan, other fields kept");
  await X.click(c("US100").querySelector('[data-st=bias][data-v=short]'));
  ok(X.claude.store[W1].plans.US100.bias==="","tapping it again clears it");
  await setv(X,'[data-stp="EURUSD|levels"]',"1.0900 weekly high\n1.0800 low");
  ok(X.claude.store[W1].plans.EURUSD.levels==="1.0900 weekly high\n1.0800 low","levels typed on the board are saved to the plan");
  await X.click(c("EURUSD").querySelector('[data-st=paste]'));ok(!!c("EURUSD").querySelector(".stadd.on[data-t=\"st:EURUSD\"]"),"Add chart waits for a paste");
  await img(X);await X.settle();const ch=(X.claude.store[W1].plans.EURUSD.charts||[]);
  ok(ch.length===1&&/^2026\/W2026-12-14\/EURUSD\/plan-\d{8}-\d{6}\.png$/.test(ch[0])&&Object.keys(X.claude.files).some(k=>k.endsWith(ch[0])),"a pasted chart is saved in the EURUSD plan folder: "+ch[0]);
  await X.click(c("EURUSD").querySelector('[data-st=rmplan]'));ok((X.claude.store[W1].plans.EURUSD.charts||[]).length===0,"the x removes it from the plan");
  await X.click(c("XAUUSD").querySelector('[data-st=week]'));ok(X.ls("sfpView")==="plan"&&!!X.$("#main .wk2")&&/XAUUSD/.test((X.$("#wtTl .wt-prim")||{}).textContent||""),"Open in Week opens the Week tab on that market");
  done(X);
  console.log("== N: notes");
  X=await open({view:"study",ls:{sfpStTab:"notes"}});
  ok(/No notes yet/.test(X.$("#main .stempty").textContent),"empty notes say what they are for");
  await X.click("#main [data-st=new]");let ids=notes(X);const id=ids[0]&&ids[0].split("/")[1];
  ok(ids.length===1&&SN(X)[ids[0]].ws==="2026-12-14"&&X.d.activeElement.dataset.stn==="title","New note is saved, linked to the week shown, and the title is focused");
  await setv(X,'[data-stn=title]',"Patience at the London open");
  await setv(X,'[data-stn=tags]',"london, patience, london ,");
  await setv(X,'[data-stn=body]',"Waited for the 15m close inside my zone.");
  let N=SN(X)["studynotes/"+id];
  ok(N.title==="Patience at the London open"&&JSON.stringify(N.tags)==='["london","patience"]'&&/15m close/.test(N.body),"title, tags (trimmed, no repeats) and text are saved");
  await setv(X,'[data-stn=asset]',"US100");
  const chips=X.$$('#main [data-st=trade]').map(b=>b.dataset.tid);
  ok(SN(X)["studynotes/"+id].asset==="US100"&&chips.join()==="t3","linking US100 lists that week's US100 trades ("+chips+")");
  await X.click('#main [data-st=trade][data-tid=t3]');ok(JSON.stringify(SN(X)["studynotes/"+id].trades)==='["t3"]'&&X.$('#main [data-tid=t3]').getAttribute("aria-pressed")==="true","a trade can be linked");
  await setv(X,'[data-stn=ws]',"2026-12-07");const ch2=X.$$('#main [data-st=trade]').map(b=>b.dataset.tid).sort().join();
  ok(SN(X)["studynotes/"+id].ws==="2026-12-07"&&ch2==="t1,t3","moving it to last week lists last week's US100 trade and keeps the linked one ("+ch2+")");
  await X.click('#main [data-st=paste][data-t=stnote]');await img(X);await X.settle();N=SN(X)["studynotes/"+id];
  ok((N.shots||[]).length===1&&new RegExp("^studies/"+id+"/shot-\\d{8}-\\d{6}\\.png$").test(N.shots[0])&&!!X.$("#main .sted .shot"),"a pasted screenshot is saved under studies/<note>/ and shown");
  await X.click("#main [data-st=new]");await setv(X,'[data-stn=title]',"Second");
  const q=X.$('#main [data-stk=q]');q.focus();q.value="pati";await X.fire(q,"input");
  ok(X.$$("#main .stit").length===1&&/Patience/.test(X.$("#main .stit").textContent)&&X.d.activeElement.dataset.stk==="q"&&X.$('#main [data-stk=q]').value==="pati","search finds by tag and keeps the cursor in the box");
  const q2=X.$('#main [data-stk=q]');q2.value="zzz";await X.fire(q2,"input");ok(/No notes match/.test(X.$("#main .stli").textContent),"no match says so");
  const q3=X.$('#main [data-stk=q]');q3.value="";await X.fire(q3,"input");
  await X.click('#main [data-st=tag][data-v=london]');ok(X.$$("#main .stit").length===1,"a tag chip filters the list");
  await X.click('#main [data-st=open][data-id="'+id+'"]');await X.click("#main [data-st=del]");ok(!!X.$("#main [data-st=delyes]")&&!!SN(X)["studynotes/"+id],"Delete asks first");
  await X.click("#main [data-st=delyes]");ok(!SN(X)["studynotes/"+id]&&notes(X).length===1,"then removes only that note");
  done(X);
  X=await open({view:"study"});await X.click('#main .stc[aria-label="XAUUSD"] [data-st=notesfor]');
  const nx=notes(X).map(k=>SN(X)[k]);ok(X.ls("sfpStTab")==="notes"&&nx.length===1&&nx[0].asset==="XAUUSD"&&nx[0].ws==="2026-12-14"&&(X.$("#main .stit.on")||{dataset:{}}).dataset.id===nx[0].id,"Write a note on a market opens a new note for that market and week");done(X);
  console.log("== V: week vs plan");
  X=await open({view:"study"});await X.click('#main [data-st=tab][data-v=rv]');await sleep(500);await X.settle();
  ok(/week of 7\u201311 Dec 2026/.test(X.$("#main h1").textContent)&&/week of 7\u201311 Dec 2026/.test(X.$("#main .stlead").textContent),"opening it from this week shows last week");
  const rows=X.$$("#main .stt tbody tr").map(r=>r.querySelector("th").textContent);
  ok(rows.join()==="XAUUSD,US100","rows are the markets he planned or traded ("+rows+")");
  const us=X.$$("#main .stt tbody tr").find(r=>r.querySelector("th").textContent==="US100"),tds=us?[...us.querySelectorAll("td")].map(t=>t.textContent):[];
  ok(/Long/.test(tds[0]||"")&&tds.slice(2,6).length===4&&tds.slice(2,6).every(t=>/^\d+\.\d\d/.test(t))&&/^(Up|Down|Flat) [+\u2212]?\d+\.\d\d%/.test(tds[6]||""),"US100: his bias, the week's open, high, low, close and move ("+tds.slice(2,7).join(" | ")+")");
  ok(/1 trade \u00b7 \+\$500/.test(tds[7]||""),"and his trade ("+tds[7]+")");
  ok(/(in your bias\u2019s direction|against your bias)/.test(tds[6]||"")&&!/suggest|you should|go long|go short/i.test(X.$("#main").textContent),"it compares with his own bias and suggests none");
  await X.click('#main [data-st=newfor][data-a=US100]');const nr=notes(X).map(k=>SN(X)[k])[0];
  ok(!!nr&&nr.ws==="2026-12-07"&&nr.asset==="US100"&&/Week of 7\u201311 Dec 2026/.test(nr.title)&&X.ls("sfpStTab")==="notes"&&!!X.$("#main .sted"),"Write a review note opens a note for that week and market");done(X);
  X=await open({view:"study",ls:{sfpStTab:"rv"}});ok(/still open/.test(X.$("#main .stlead").textContent),"this week shown directly says it is still open");
  await X.click("#main [data-st=lastwk]");ok(/week of 7\u201311 Dec 2026/.test(X.$("#main h1").textContent),"Show last week goes to it");done(X);
  ok(ALLERR.length===0,"0 page errors"+(ALLERR.length?": "+ALLERR.slice(0,5).join(" | "):""));
  console.log((fails?"FAIL":"PASS")+": "+(n-fails)+"/"+n+" passed");process.exit(fails?1:0);
})().catch(e=>{console.error(e);process.exit(1)});

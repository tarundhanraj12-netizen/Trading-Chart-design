#!/usr/bin/env node
// chart_bench.js: a repeatable lag benchmark of the Chart tab in real Chrome (puppeteer-core + the system Chrome, headless, 1440 x 900).
//   node tests/perf/chart_bench.js <app.html> [--label x] [--runs 5] [--out file.json] [--lwc lightweight-charts-4.1.3.js]
//   --extra position (RR2): one long / short position is selected (handles, labels, axis highlights, toolbar) for the crosshair, pan and zoom
//   scenarios, plus a sixth scenario, posdrag (drag its body, then its target handle); the other scenarios run as before
//   --extra position-nobar (a control): the same with the selection's toolbar hidden in both builds, so both get the same pointer moves on the chart
//   --extra alerts: also store 5 chart alerts and a locked vertical cursor line (CI2) in the page
//   node tests/perf/chart_bench.js --compare base.json candidate.json      exit 1 on a regression (see below)
// The page is the app file served from a fake origin, with the same fake world as the jsdom harness (tests/jsdom/fixture.json, prices.js: an in-memory
// db and file system, a fixed clock of 15 Dec 2026 08:10 New York) but 6,000 synthetic 15m candles for EURUSD and 60 seeded synthetic drawings
// (rectangles, trend lines, horizontal / vertical lines, fibs, channels, text, ranges, rays, arrows, and 6 long / short positions). Nothing real is read
// or written: no server, no folder, no network (the chart library is read from a local copy; --lwc or $MD_LWC, version 4.1.3, the one the app loads).
// Scenarios, each timed with requestAnimationFrame intervals (p50 / p95 / max), PerformanceObserver "longtask" entries (count, total ms) and the
// scripting / task time from CDP Performance.getMetrics:
//   1 crosshair sweep (300 mouse moves)   2 drag-pan (2 s)   3 wheel-zoom (40 steps)   4 drag a rectangle body and a handle   5 idle (3 s)
//   (CI4) seldrag: with that rectangle SELECTED (handles, axis highlights and the floating toolbar showing) drag its body and then an edge midpoint (a corner on builds without edge handles)
// --vs base.html [--out-base f.json]: alternate base and candidate on every run (drift of the machine hits both alike); recommended for the --compare numbers.
// --runs N (default 5) fresh page loads; the result is the median of each number. --compare fails when, in any scenario, the p95 frame interval or the
// scripting time is worse than the base by more than 10 % AND more than 2 ms (the noise floor), or the candidate has more long tasks (> 50 ms) than the base.
"use strict";
const fs=require("fs"),path=require("path"),crypto=require("crypto");
const A=process.argv.slice(2);
const flag=(n,d)=>{const i=A.indexOf(n);return i<0?d:A[i+1]};
const CHROME=process.env.MD_CHROME||"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome";
const SC=["crosshair","pan","zoom","drag","seldrag","posdrag","idle"];/* posdrag runs only with --extra position */
const FIELDS=["p50","p95","max","frames","lt_n","lt_ms","lt_max","script_ms","task_ms"];

function median(a){const s=a.slice().sort((x,y)=>x-y),n=s.length;return n?(n%2?s[(n-1)/2]:(s[n/2-1]+s[n/2])/2):0}
function table(res){const L=["scenario    p50    p95    max  frames  longtasks(n/ms)  script ms  task ms"];
  for(const k of SC){const m=res.median[k];if(!m)continue;L.push(k.padEnd(10)+[m.p50.toFixed(1),m.p95.toFixed(1),m.max.toFixed(1)].map(x=>x.padStart(6)).join(" ")+String(m.frames).padStart(8)+(m.lt_n+"/"+m.lt_ms.toFixed(0)).padStart(14)+m.script_ms.toFixed(1).padStart(12)+m.task_ms.toFixed(1).padStart(10))}
  return L.join("\n")}

/* ---------- compare ---------- */
if(A[0]==="--compare"){
  const [a,b]=[JSON.parse(fs.readFileSync(A[1],"utf8")),JSON.parse(fs.readFileSync(A[2],"utf8"))];let bad=0;
  console.log("base: "+a.label+" ("+a.sha.slice(0,8)+")   candidate: "+b.label+" ("+b.sha.slice(0,8)+")   noise floor 2 ms, 10 %");
  console.log("scenario   metric       base   cand   delta   verdict");
  for(const k of SC){const x=a.median[k],y=b.median[k];if(k==="posdrag"&&!x&&!y)continue;if(!x||!y){console.log(k+": missing");bad++;continue}
    for(const [m,lab] of [["p95","p95 frame"],["script_ms","script ms"]]){const d=y[m]-x[m],worse=d>x[m]*0.10&&d>2;if(worse)bad++;
      console.log(k.padEnd(10)+" "+lab.padEnd(10)+x[m].toFixed(1).padStart(7)+y[m].toFixed(1).padStart(7)+(d>=0?"+":"")+d.toFixed(1).padStart(7)+"   "+(worse?"FAIL (worse by >10% and >2 ms)":"ok"))}
    const nl=y.lt_n>x.lt_n;if(nl)bad++;console.log(k.padEnd(10)+" "+"long tasks".padEnd(10)+String(x.lt_n).padStart(7)+String(y.lt_n).padStart(7)+"        "+"   "+(nl?"FAIL (new long task > 50 ms)":"ok"))}
  console.log(bad?"COMPARE: FAIL ("+bad+")":"COMPARE: PASS");process.exit(bad?1:0)}

/* ---------- the data ---------- */
const JD=path.join(__dirname,"..","jsdom");
const FIX=JSON.parse(fs.readFileSync(path.join(JD,"fixture.json"),"utf8")),prices=require(path.join(JD,"prices.js"));
const NOW0=Date.parse(FIX.now),pad=n=>String(n).padStart(2,"0");
const fmtT=ms=>{const d=new Date(ms);return d.getUTCFullYear()+"-"+pad(d.getUTCMonth()+1)+"-"+pad(d.getUTCDate())+" "+pad(d.getUTCHours())+":"+pad(d.getUTCMinutes())};
function rng(seed){let a=seed>>>0;return()=>{a=(a+0x6D2B79F5)>>>0;let t=a;t=Math.imul(t^t>>>15,t|1);t^=t+Math.imul(t^t>>>7,t|61);return((t^t>>>14)>>>0)/4294967296}}
const isOpen=ms=>{const d=new Date(ms),w=d.getUTCDay(),h=d.getUTCHours();if(w===6)return false;if(w===5&&h>=17)return false;if(w===0&&h<18)return false;return h!==17};
function bigBars(n){const r=rng(12345),step=15*60e3,day=Date.UTC(2026,11,15);let t=day+Math.floor((Date.UTC(2026,11,15,8,0)-day)/step)*step;const T=[];while(T.length<n){if(isOpen(t))T.push(t);t-=step}T.reverse();
  let p=1.085;const C=[];for(let i=0;i<n;i++){C.push(p);p=p*(1+(r()-0.5)*0.0012)}C.reverse();let prev=C[0];
  return T.map((t,i)=>{const o=prev,c=C[i],h=Math.max(o,c)*(1+r()*0.0005),l=Math.min(o,c)*(1-r()*0.0005);prev=c;return{t:t/1000,o,h,l,c}})}
function world(nBars,extra){const bars=bigBars(nBars),files=Object.assign({},prices.files("~/TradingCharts/data_live"));
  files["~/TradingCharts/data_live/EURUSD_15m_ET.csv"]="time_et,open,high,low,close\n"+bars.map(b=>[fmtT(b.t*1000),b.o.toFixed(5),b.h.toFixed(5),b.l.toFixed(5),b.c.toFixed(5)].join(",")).join("\n")+"\n";
  files["~/TradingCharts/forexfactory_calendar_ET.csv"]=FIX.calendarHeader+"\n"+FIX.calendar.join("\n")+"\n";
  files["~/TradingCharts/earnings_calendar_ET.csv"]=FIX.earningsHeader+"\n"+FIX.earnings.join("\n")+"\n";
  const db=JSON.parse(JSON.stringify(FIX.db));db["settings/app"]=Object.assign({},db["settings/app"],{folder:"/tmp/md-bench-scratch"});/* a folder that is not real; the file system here is in memory anyway */
  const n=bars.length,at=i=>bars[Math.max(0,Math.min(n-1,i))],r=rng(777),dr={};let k=0;const id=()=>"b"+(k++);
  const mk=(type,i1,i2,x)=>{const a=at(i1),b=at(i2),m=(a.c+b.c)/2;dr["drawings/"+id()]=Object.assign({sym:"EURUSD",type,t1:a.t,p1:a.c+0.0009*(r()-.3),t2:b.t,p2:b.c-0.0009*(r()-.3),color:["#2962ff","#f23645","#089981","#ff9800"][k%4],text:x&&k%3===0?"note "+k:""},x||{})};
  /* the last 160 candles are the default view: most drawings sit there, some are older */
  for(let j=0;j<12;j++)mk("rect",n-150+j*9,n-143+j*9,{p1:at(n-150+j*9).c+0.0007,p2:at(n-150+j*9).c-0.0007});
  for(let j=0;j<8;j++)mk("trend",n-155+j*18,n-140+j*18);
  for(let j=0;j<6;j++)dr["drawings/"+id()]={sym:"EURUSD",type:"hline",t1:at(n-100).t,p:at(n-120+j*20).c,color:"#2962ff",text:""};
  for(let j=0;j<4;j++)dr["drawings/"+id()]={sym:"EURUSD",type:"vline",t1:at(n-140+j*35).t,color:"#787b86",text:""};
  for(let j=0;j<5;j++)mk("fib",n-150+j*28,n-120+j*28);
  for(let j=0;j<3;j++)mk("channel",n-150+j*45,n-110+j*45,{off:0.0012});
  for(let j=0;j<4;j++)dr["drawings/"+id()]={sym:"EURUSD",type:"text",t1:at(n-130+j*30).t,p1:at(n-130+j*30).h+0.0012,color:"#d1d4dc",text:"Note "+j};
  for(let j=0;j<3;j++)mk("prange",n-148+j*40,n-130+j*40);
  for(let j=0;j<3;j++)mk("drange",n-148+j*40,n-125+j*40);
  mk("ray",n-120,n-100);mk("ray",n-60,n-40);mk("arrow",n-90,n-80);mk("arrow",n-40,n-30);dr["drawings/"+id()]={sym:"EURUSD",type:"hray",t1:at(n-70).t,p1:at(n-70).c,color:"#ff9800",text:""};dr["drawings/"+id()]={sym:"EURUSD",type:"hray",t1:at(n-30).t,p1:at(n-30).c,color:"#ff9800",text:""};
  for(let j=0;j<6;j++){const b=at(n-140+j*22),dir=j%2?1:-1;dr["positions/p"+j]={sym:"EURUSD",dir,t:b.t,entry:+b.c.toFixed(5),sl:+(b.c-dir*0.0015).toFixed(5),tp:+(b.c+dir*0.003).toFixed(5),week:"2026-12-14"}}
  Object.assign(db,dr);
  /* --extra alerts (CI2, T-58): 5 chart alerts and a locked vertical cursor line on EURUSD, stored the way the chart menu stores them (settings/chart "alerts", localStorage mdVLock); a build without them ignores both */
  const ls={};if(extra==="alerts"){const c=at(n-1).c;db["settings/chart"]=Object.assign({},db["settings/chart"],{alerts:[-.002,-.001,.0005,.0015,.0025].map((d,i)=>({id:"al"+i,sym:"EURUSD",price:+(c*(1+d)).toFixed(5),label:i%2?"alert "+i:"",did:null,at:NOW0}))});ls.mdVLock=JSON.stringify({EURUSD:at(n-40).t})}
  return{db,files,bars:n,drawings:Object.keys(dr).length,ls}}

/* ---------- in the page ---------- */
function installWorld(W){/* runs before the app: the fake db / file system as in tests/jsdom/lite.js, a fixed clock, and the frame recorder */
  const clone=v=>v===undefined?undefined:JSON.parse(JSON.stringify(v)),store=clone(W.db),files=W.files,subs=[];
  const later=f=>Promise.resolve().then(f),fire=()=>subs.slice().forEach(([k,f])=>{try{f()}catch(e){}});
  const colDocs=c=>Object.keys(store).filter(k=>k.slice(0,k.indexOf("/"))===c).sort().map(k=>({id:k.slice(k.indexOf("/")+1),exists:true,data:()=>clone(store[k])}));
  const sub=(k,f)=>{later(()=>{subs.push([k,f]);f()});return()=>{}};
  const db={doc:p=>({onSnapshot:cb=>sub(p,()=>cb({id:p.split("/")[1],exists:p in store,data:()=>clone(store[p])})),get:()=>later(()=>({id:p.split("/")[1],exists:p in store,data:()=>clone(store[p])})),
      set:v=>later(()=>{store[p]=clone(v);fire()}),update:v=>later(()=>{store[p]=Object.assign(store[p]||{},clone(v));fire()}),delete:()=>later(()=>{delete store[p];fire()})}),
    collection:c=>({onSnapshot:cb=>sub(c,()=>cb({docs:colDocs(c),size:colDocs(c).length}))})};
  const nf=p=>{const e=new Error("not_found: "+p);e.code="not_found";return e};
  const desktop={fs:{readFile:(p,enc)=>later(()=>{const v=files[p];if(v===undefined)throw nf(p);return typeof v==="string"?v:""}),writeFile:(p,d)=>later(()=>{files[p]=String(d)}),exists:p=>later(()=>p in files),mkdir:()=>later(()=>{})},
    permissions:{state:async()=>"granted",request:async()=>({"full-access":"granted"})},app:{dock:{setIcon:async()=>{}}},window:{setOptions:async()=>{}}};
  window.claude={use:n=>Promise.resolve(n==="db"?db:n==="desktop"?desktop:null)};
  const RD=Date,NOW=W.now;function FD(...a){if(!new.target)return new RD(NOW).toString();return a.length?new RD(...a):new RD(NOW)}FD.prototype=RD.prototype;FD.now=()=>NOW;FD.UTC=RD.UTC;FD.parse=RD.parse;window.Date=FD;
  try{localStorage.clear();localStorage.setItem("sfpView","exec");localStorage.setItem("sfpExSym","EURUSD");localStorage.setItem("sfpExTf","m15");for(const k in (W.ls||{}))localStorage.setItem(k,W.ls[k])}catch(e){}
  const B=window.__B={cur:null,lt:[]};let last=0;
  (function loop(t){if(B.cur){if(last)B.cur.f.push(t-last);last=t}else last=0;requestAnimationFrame(loop)})(0);
  try{const po=new PerformanceObserver(l=>{for(const e of l.getEntries())B.lt.push([e.startTime,e.duration])});po.observe({type:"longtask"});B.po=po}catch(e){}
  B.start=()=>{B.po&&B.po.takeRecords().forEach(e=>B.lt.push([e.startTime,e.duration]));B.cur={f:[],t0:performance.now()}};
  B.stop=()=>{B.po&&B.po.takeRecords().forEach(e=>B.lt.push([e.startTime,e.duration]));const c=B.cur,t1=performance.now();B.cur=null;return{f:c.f,lt:B.lt.filter(x=>x[0]+x[1]>=c.t0&&x[0]<=t1).map(x=>x[1])}}}

/* ---------- one run ---------- */
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
async function runOnce(puppeteer,html,lwc,W){
  const POS=!!W.selpos;
  const br=await puppeteer.launch({executablePath:CHROME,headless:true,args:["--no-first-run","--no-default-browser-check","--disable-background-timer-throttling","--disable-renderer-backgrounding","--disable-backgrounding-occluded-windows","--window-size=1440,900","--hide-scrollbars"],defaultViewport:{width:1440,height:900,deviceScaleFactor:1}});
  const out={},errs=[];
  try{const page=await br.newPage();await page.setRequestInterception(true);
    page.on("request",rq=>{const u=rq.url();if(u==="https://app.local/market-desk.html")rq.respond({status:200,contentType:"text/html",body:html});else if(/lightweight-charts@4\.1\.3/.test(u))rq.respond({status:200,contentType:"application/javascript",body:lwc});else if(/^https:\/\/app\.local\//.test(u))rq.respond({status:404,body:""});else rq.abort()});
    page.on("pageerror",e=>errs.push(String(e&&e.message||e).slice(0,200)));
    const cdp=await page.createCDPSession();await cdp.send("Performance.enable");
    await page.evaluateOnNewDocument(installWorld,Object.assign({now:NOW0},W));
    await page.goto("https://app.local/market-desk.html");
    /* the app's state is block-scoped (the base build has no probe), so everything here goes through the DOM and the mouse */
    await page.waitForFunction(()=>document.querySelectorAll("svg.drw [data-did]").length>20&&!!document.querySelector(".exbox .exch canvas"),{timeout:60000});
    await sleep(1500);
    const geo=await page.evaluate(()=>{const r=document.querySelector(".exbox").getBoundingClientRect();return{x:r.left,y:r.top,w:r.width-60,h:r.height-28}});
    const metrics=async()=>{const m=(await cdp.send("Performance.getMetrics")).metrics,g=n=>(m.find(x=>x.name===n)||{}).value||0;return{s:g("ScriptDuration")*1000,t:g("TaskDuration")*1000}};
    const measure=async(name,fn)=>{await page.evaluate(()=>__B.start());const m0=await metrics();await fn();await sleep(120);const m1=await metrics();const r=await page.evaluate(()=>__B.stop());
      const f=r.f.slice().sort((a,b)=>a-b),q=p=>f.length?f[Math.min(f.length-1,Math.floor(p*f.length))]:0;
      out[name]={p50:q(.5),p95:q(.95),max:f.length?f[f.length-1]:0,frames:f.length,lt_n:r.lt.length,lt_ms:r.lt.reduce((a,b)=>a+b,0),lt_max:r.lt.length?Math.max(...r.lt):0,script_ms:m1.s-m0.s,task_ms:m1.t-m0.t}};
    /* a point on the bare chart (no drawing under it): a press or a wheel over a drawing goes to the drawing, not to the chart */
    const empty=async()=>page.evaluate(g=>{let best=null;for(let y=g.y+70;y<g.y+g.h-70;y+=18)for(let x=g.x+90;x<g.x+g.w-90;x+=18){const e=document.elementFromPoint(x,y);if(!e||e.closest("svg.drw")||!e.closest(".exch"))continue;const d=Math.hypot(x-(g.x+g.w/2),y-(g.y+g.h/2));if(!best||d<best.d)best={x,y,d}}return best},geo);
    const E=await empty();if(!E)throw new Error("no bare chart point");let cx=E.x,cy=E.y;
    /* RR2: select the biggest position in view (its fill, at a point where it is the top element) */
    const pickPos=()=>page.evaluate(g=>{let best=null;for(const e of document.querySelectorAll('svg.drw rect.fill[data-did^="p"]')){const b=e.getBoundingClientRect(),id=e.dataset.did;if(!/^p\d$/.test(id)||b.height<8||b.left<g.x+40||b.right>g.x+g.w-60||b.top<g.y+80||b.bottom>g.y+g.h-60)continue;
        for(const [fx,fy] of [[.5,.5],[.3,.3],[.7,.3],[.3,.7],[.7,.7],[.15,.5],[.85,.5]]){const x=b.left+b.width*fx,y=b.top+b.height*fy;if(document.elementFromPoint(x,y)===e){if(!best||b.width*b.height>best.a)best={x,y,id,a:b.width*b.height};break}}}return best},geo);
    const selPos=async()=>{const p=await pickPos();if(!p){errs.push("no position to select");return null}await page.mouse.click(p.x,p.y);await sleep(300);if(!await page.evaluate(()=>!!document.querySelector("svg.drw circle.pt[data-k=tp]")))errs.push("position not selected");return p};
    if(POS){await selPos();if(W.nobar)await page.addStyleTag({content:".drwbar{visibility:hidden!important}"});const e=await empty();if(e){cx=e.x;cy=e.y}}/* the toolbar and labels of the selection may cover the first point */
    await page.mouse.move(cx,cy);await sleep(300);
    await measure("crosshair",async()=>{for(let i=0;i<300;i++){await page.mouse.move(geo.x+40+(geo.w-80)*(0.5+0.45*Math.sin(i/19)),geo.y+40+(geo.h-80)*(0.5+0.4*Math.sin(i/7+1)));await sleep(14)}});
    await measure("pan",async()=>{await page.mouse.move(cx,cy);await page.mouse.down();const t0=Date.now();let i=0;while(Date.now()-t0<2000){i++;await page.mouse.move(cx+170*Math.sin(i/14),cy+25*Math.sin(i/9));await sleep(10)}await page.mouse.up()});
    const E2=await empty()||E;await measure("zoom",async()=>{await page.mouse.move(E2.x,E2.y);for(let i=0;i<40;i++){await page.mouse.wheel({deltaY:i<20?-120:120});await sleep(40)}});
    await page.keyboard.down("Alt");await page.keyboard.press("KeyR");await page.keyboard.up("Alt");await sleep(800);/* Option+R: price scale back to Auto */
    /* the rectangle to drag: the biggest one in view by geometry only (so both builds pick the same one even when alert lines or a locked vertical line cover parts of the chart), pressed at its centre or, if something covers that, at another free point of it */
    const T=await page.evaluate(g=>{const R=[];for(const e of document.querySelectorAll('svg.drw rect.fill[data-k="move"]')){const b=e.getBoundingClientRect(),id=e.dataset.did;if(!/^b\d/.test(id)||b.width<=20||b.height<=8)continue;const cx=b.left+b.width/2,cy=b.top+b.height/2;if(!(cx>g.x+80&&cx<g.x+g.w-160&&cy>g.y+40&&cy<g.y+g.h-80))continue;
        let pt=null;for(const [fx,fy] of [[.5,.5],[.5,.25],[.5,.75],[.25,.5],[.75,.5],[.25,.25],[.75,.75],[.25,.75],[.75,.25]]){const px=b.left+b.width*fx,py=b.top+b.height*fy,t=(document.elementFromPoint(px,py)||{dataset:{}}).dataset.did;if(t===id){pt={x:px,y:py};break}}
        R.push({x:pt?pt.x:cx,y:pt?pt.y:cy,w:b.width,h:b.height,id,free:!!pt})}
      R.sort((a,b)=>b.w*b.h-a.w*a.h);return R.find(r=>r.free)||null},geo);
    if(!T)throw new Error("no rectangle in view to drag");
    await measure("drag",async()=>{await page.mouse.move(T.x,T.y);await page.mouse.down();for(let i=1;i<=60;i++){await page.mouse.move(T.x+i*1.2,T.y-i*0.5);await sleep(14)}await page.mouse.up();await sleep(150);
      const h=await page.evaluate(id=>{const e=document.querySelector('svg.drw circle.pt[data-did="'+id+'"][data-k="b"]');if(!e)return null;const b=e.getBoundingClientRect();return{x:b.left+b.width/2,y:b.top+b.height/2}},T.id);
      if(h){await page.mouse.move(h.x,h.y);await page.mouse.down();for(let i=1;i<=60;i++){await page.mouse.move(h.x-i*0.8,h.y+i*0.6);await sleep(14)}await page.mouse.up()}else errs.push("no handle found")});
    /* CI4: the rectangle is still selected: drag its body and an edge midpoint (ep1; d on builds before CI4) with everything a selection shows */
    await measure("seldrag",async()=>{/* the 12 seeded rectangles are b0..b11: take the biggest one that has a point where it is the top element and press on it */
      const q=await page.evaluate(()=>{let best=null;for(let k=0;k<12;k++){const e=document.querySelector('svg.drw rect.fill[data-did="b'+k+'"]');if(!e)continue;const b=e.getBoundingClientRect();if(b.width<20||b.height<10||b.left<290||b.right>1060||b.top<150||b.bottom>650)continue;let n=0,pt=null;for(let fy=.2;fy<.85;fy+=.15)for(let fx=.2;fx<.85;fx+=.15){const x=b.left+b.width*fx,y=b.top+b.height*fy;if(document.elementFromPoint(x,y)===e){n++;if(!pt)pt={x,y}}}const ar=b.width*b.height;if(pt&&(!best||ar>best.n))best={x:pt.x,y:pt.y,n:ar,id:"b"+k}/* the biggest by geometry, not the one with most free room: alert lines must not change which rectangle both builds drag */}return best});
      if(!q){errs.push("seldrag: no free rectangle");return}await page.mouse.move(q.x,q.y);await page.mouse.down();for(let i=1;i<=60;i++){await page.mouse.move(q.x-i*1.0,q.y+i*0.4);await sleep(14)}await page.mouse.up();await sleep(150);
      const h=await page.evaluate(id=>{const e=document.querySelector('svg.drw circle.pt[data-did="'+id+'"][data-k="ep1"]')||document.querySelector('svg.drw circle.pt[data-did="'+id+'"][data-k="d"]');if(!e)return null;const b=e.getBoundingClientRect();return{x:b.left+b.width/2,y:b.top+b.height/2}},q.id);
      if(h){await page.mouse.move(h.x,h.y);await page.mouse.down();for(let i=1;i<=60;i++){await page.mouse.move(h.x+i*0.5,h.y-i*0.7);await sleep(14)}await page.mouse.up()}else errs.push("seldrag: no handle")});
    if(POS){const p=await selPos();if(p){await measure("posdrag",async()=>{const q=await pickPos()||p;await page.mouse.move(q.x,q.y);await page.mouse.down();for(let i=1;i<=60;i++){await page.mouse.move(q.x-i*1.0,q.y+i*0.3);await sleep(14)}await page.mouse.up();await sleep(150);
      const h=await page.evaluate(id=>{const all=[...document.querySelectorAll('svg.drw circle.pt[data-did="'+id+'"][data-k="tp"]')],e=all[all.length-1];if(!e)return null;const b=e.getBoundingClientRect();return{x:b.left+b.width/2,y:b.top+b.height/2}},q.id);
      if(h){await page.mouse.move(h.x,h.y);await page.mouse.down();for(let i=1;i<=60;i++){await page.mouse.move(h.x,h.y+(i%30)*1.5*(q.y>h.y?-1:1));await sleep(14)}await page.mouse.up()}else errs.push("posdrag: no handle")})}}
    await page.mouse.move(cx,cy+200);
    await measure("idle",async()=>{await sleep(3000)});
    if(errs.length)out._errors=errs;return out}finally{await br.close()}}

module.exports={world,installWorld,NOW0,CHROME,sleep};
if(require.main===module)(async()=>{
  const app=A.find(x=>!x.startsWith("--")&&fs.existsSync(x));if(!app){console.error("usage: node chart_bench.js <app.html> [--label x] [--runs 5] [--out f.json]  |  --compare a.json b.json");process.exit(2)}
  const lwcPath=flag("--lwc",process.env.MD_LWC);if(!lwcPath||!fs.existsSync(lwcPath)){console.error("need the chart library 4.1.3: --lwc <file> or $MD_LWC (https://unpkg.com/lightweight-charts@4.1.3/dist/lightweight-charts.standalone.production.js)");process.exit(2)}
  const puppeteer=require("puppeteer-core"),html=fs.readFileSync(app,"utf8"),lwc=fs.readFileSync(lwcPath,"utf8"),sha=crypto.createHash("sha256").update(fs.readFileSync(app)).digest("hex");
  const label=flag("--label",path.basename(app,".html")),runs=+flag("--runs",5),W=world(6000,flag("--extra",""));if(/^position/.test(flag("--extra","")))W.selpos=1;if(flag("--extra","")==="position-nobar")W.nobar=1;
  console.log("bench "+label+" "+sha.slice(0,8)+": "+runs+" runs, "+W.bars+" bars, "+W.drawings+" drawings/positions");
  /* --vs base.html: alternate base / candidate on every run (order swapped each time), so a slow drift of the machine hits both alike; the base is written to --out-base */
  const vs=flag("--vs",null),vsHtml=vs?fs.readFileSync(vs,"utf8"):null,vsSha=vs?crypto.createHash("sha256").update(fs.readFileSync(vs)).digest("hex"):null;
  const all=[],allB=[];const show=(t,r)=>console.log("  run "+(all.length+1)+" "+t+": "+SC.filter(k=>r[k]).map(k=>k+" p95 "+r[k].p95.toFixed(1)+"/script "+r[k].script_ms.toFixed(0)+"ms").join("  ")+(r._errors?"  ERRORS "+r._errors.join("|"):""));
  for(let i=0;i<runs;i++){if(vs&&i%2===0){const b=await runOnce(puppeteer,vsHtml,lwc,W);allB.push(b);show("base",b)}const r=await runOnce(puppeteer,html,lwc,W);all.push(r);show("cand",r);if(vs&&i%2===1){const b=await runOnce(puppeteer,vsHtml,lwc,W);allB.push(b);show("base",b)}}
  const mk=(lab,ap,sh,L)=>{const med={};for(const k of SC){if(!L.some(r=>r[k]))continue;med[k]={};for(const f of FIELDS)med[k][f]=median(L.filter(r=>r[k]).map(r=>r[k][f]))}return{label:lab,app:ap,sha:sh,when:new Date().toISOString(),chrome:CHROME.replace(/^.*\/Applications\//,"/Applications/"),viewport:"1440x900",runs,bars:W.bars,drawings:W.drawings,median:med,perRun:L,alternating:!!vs}};
  const res=mk(label,path.basename(app),sha,all);const o=flag("--out","bench-"+label+".json");fs.writeFileSync(o,JSON.stringify(res,null,1));console.log("\nmedian of "+runs+":\n"+table(res)+"\nwritten "+o);
  if(vs){const rb=mk(flag("--base-label","base"),path.basename(vs),vsSha,allB),ob=flag("--out-base","bench-base.json");fs.writeFileSync(ob,JSON.stringify(rb,null,1));console.log("\nbase median:\n"+table(rb)+"\nwritten "+ob)}})().catch(e=>{console.error("bench failed:",e&&e.stack||e);process.exit(1)});

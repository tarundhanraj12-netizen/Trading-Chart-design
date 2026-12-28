#!/usr/bin/env node
// rr2_browser.js <app.html> <outdir> [--shots-only]: RR2, the long / short position tool in real Chrome (puppeteer-core + system Chrome,
// headless, 1440 x 900), real mouse events, chart_bench.js's fake world (6,000 synthetic candles, in-memory db; no network, no server) with
// one long and one short position and no drawings. Screenshots go to <outdir>; --shots-only takes them and stops (used on the base build).
"use strict";
const fs=require("fs"),path=require("path");
const B=require("./chart_bench.js"),puppeteer=require("puppeteer-core");
const [APP,OUT,MODE]=process.argv.slice(2);if(!APP||!OUT){console.error("usage: node rr2_browser.js <app.html> <outdir> [--shots-only]");process.exit(2)}
fs.mkdirSync(OUT,{recursive:true});
const html=fs.readFileSync(APP,"utf8"),lwc=fs.readFileSync(process.env.MD_LWC,"utf8");
let n=0,f=0;const ok=(c,m,x)=>{n++;if(c)console.log("  ok   "+m);else{f++;console.log("  FAIL "+m+(x!==undefined?"  -> "+JSON.stringify(x).slice(0,400):""))}};
const sleep=B.sleep;
function world(){const W=B.world(6000);for(const k of Object.keys(W.db))if(/^(drawings|positions)\//.test(k))delete W.db[k];
  const csv=W.files["~/TradingCharts/data_live/EURUSD_15m_ET.csv"].trim().split("\n").slice(1).map(l=>l.split(",")),at=i=>csv[csv.length-i];
  const pos=(id,back,dir,rk)=>{const r=at(back),t=Date.parse(r[0].replace(" ","T")+":00Z")/1000,e=+(+r[4]).toFixed(5);W.db["positions/"+id]={sym:"EURUSD",dir,t,entry:e,sl:+(e-dir*rk).toFixed(5),tp:+(e+dir*2*rk).toFixed(5),week:"2026-12-14",rp:"",exitMode:"auto",exitPrice:"",setup:"",grade:"",mist:[],note:""}};
  pos("L1",105,1,0.0016);pos("S1",45,-1,0.0014);return W}
(async()=>{
  const br=await puppeteer.launch({executablePath:B.CHROME,headless:true,args:["--window-size=1440,900","--hide-scrollbars"],defaultViewport:{width:1440,height:900,deviceScaleFactor:1}});
  try{const page=await br.newPage();await page.setRequestInterception(true);
    page.on("request",rq=>{const u=rq.url();if(u==="https://app.local/market-desk.html")rq.respond({status:200,contentType:"text/html",body:html});else if(/lightweight-charts@4\.1\.3/.test(u))rq.respond({status:200,contentType:"application/javascript",body:lwc});else if(/^https:\/\/app\.local\//.test(u))rq.respond({status:404,body:""});else rq.abort()});
    const errs=[];page.on("pageerror",e=>errs.push(String(e.message).slice(0,200)));page.on("console",m=>{if(m.type()==="error"&&!/Failed to load resource/.test(m.text()))errs.push("console: "+m.text().slice(0,200))});
    await page.evaluateOnNewDocument(B.installWorld,Object.assign({now:B.NOW0},world()));await page.goto("https://app.local/market-desk.html");
    await page.waitForFunction(()=>document.querySelectorAll("svg.drw [data-did]").length>2&&!!document.querySelector(".exbox .exch canvas"),{timeout:60000});await sleep(2000);
    await page.evaluate(()=>{const p=mdProbe();for(const k of Object.keys(p))window[k]=p[k]});
    const ev=(fn,...a)=>page.evaluate(fn,...a),shot=nm=>page.screenshot({path:path.join(OUT,nm+".png")});
    /* client coordinates of a position's points, through the chart's own mapping */
    const pts=id=>ev(i=>{const H=DRW.hosts.ex,G=drwGeo(H),d=DK.pos[i],r=H.svg.getBoundingClientRect(),o=dkOutcome(d),x1=G.X(d.t),xe=o.t!=null?G.X(o.t):null;
      const x2=d.te!=null&&G.X(d.te)!=null?Math.max(G.X(d.te),x1+16):Math.max(xe??x1,x1+110);
      return{x1:r.left+x1,x2:r.left+x2,ye:r.top+G.Y(d.entry),ys:r.top+G.Y(d.sl),yt:r.top+G.Y(d.tp),l:r.left,t:r.top,W:G.W,H:G.H}},id);
    const inside=p=>({x:p.x1+(p.x2-p.x1)*0.3,y:p.ye+(p.yt-p.ye)*0.5});
    const state=()=>ev(()=>{const H=DRW.hosts.ex,s=H.svg;return{sel:H.sel,hov:H.hov||null,labels:s.querySelectorAll("rect.rr2l").length,handles:s.querySelectorAll('circle.pt[r="12"]').length,ax:[...document.querySelectorAll(".rr2ax")].filter(x=>x.style.display!=="none").length,bar:!H.bar.hidden}});
    const away=()=>page.mouse.move(300,860);
    await away();await sleep(300);await shot("unselected");
    let L=await pts("L1"),S=await pts("S1");
    await page.mouse.click(inside(L).x,inside(L).y);await sleep(400);await away();await sleep(200);await shot("long-selected");
    await ev(()=>drwSel(DRW.hosts.ex,null));await sleep(200);
    S=await pts("S1");await page.mouse.click(inside(S).x,inside(S).y);await sleep(400);await away();await sleep(200);await shot("short-selected");
    await ev(()=>drwSel(DRW.hosts.ex,null));await sleep(200);
    if(MODE==="--shots-only"){ok(!errs.length,"screenshots, no page errors",errs);return}
    L=await pts("L1");
    let s=await state();ok(s.labels===0&&s.handles===0,"R0 nothing selected or hovered: no labels, no handles",s);
    await page.mouse.move(inside(L).x,inside(L).y);await sleep(300);s=await state();ok(s.labels===3&&s.handles===4&&!s.sel&&s.ax===0,"R1 real hover: three labels and four handles, not selected",s);await shot("long-hover");
    await away();await sleep(300);s=await state();ok(s.labels===0&&s.handles===0&&!s.hov,"R2 leaving hides them",s);
    await page.mouse.click(inside(L).x,inside(L).y);await sleep(400);s=await state();ok(s.sel==="L1"&&s.labels===3&&s.handles===4&&s.ax===3&&s.bar,"R3 a click selects: labels, handles, three price-axis labels, toolbar",s);
    const stored=id=>ev(i=>JSON.parse(JSON.stringify(DK.pos[i])),id);
    const off=await ev(i=>{const H=DRW.hosts.ex,G=drwGeo(H),d=DK.pos[i],r=H.svg.getBoundingClientRect(),o={};
      const want={tp:[G.X(d.t),G.Y(d.tp)],en:[G.X(d.t),G.Y(d.entry)],sl:[G.X(d.t),G.Y(d.sl)]};
      for(const k in want){const e=H.svg.querySelector('circle.pt[data-did="'+i+'"][data-k="'+k+'"][r="5"]');o[k]=[+e.getAttribute("cx")-want[k][0],+e.getAttribute("cy")-want[k][1]]}
      const lr=G.ts.getVisibleLogicalRange(),yl=G.Y(G.b[Math.max(0,Math.min(G.b.length-1,Math.floor(lr.to)))].close);/* one next to the last-price label is nudged beside it */
      o.ax=[d.tp,d.entry,d.sl].map(v=>{const l=[...document.querySelectorAll(".rr2ax")].find(x=>x.textContent===exPxFmt(v)),b=l.getBoundingClientRect(),y=G.Y(v),want=Math.abs(y-yl)<18?(y<yl?yl-18:yl+18):y;return[b.top+9-(r.top+want),b.left-(r.left+G.W)]});return o},"L1");
    ok(["tp","en","sl"].every(k=>off[k][0]===0&&off[k][1]===0),"R4 placement oracle: each handle is at G.X(t) / G.Y(price), 0.00 px",off);
    ok(off.ax.every(a=>Math.abs(a[0])<=0.05&&Math.abs(a[1])<=0.05),"R4b the axis labels are centred on their price, on the price axis (layout units)",off.ax);
    const lay=await ev(()=>{const H=DRW.hosts.ex,b=H.bar.getBoundingClientRect(),x=EX.box.getBoundingClientRect(),ls=[...H.svg.querySelectorAll("rect.rr2l")].map(e=>e.getBoundingClientRect());
      const hit=ls.map(l=>!(l.right<b.left||l.left>b.right||l.bottom<b.top||l.top>b.bottom));return{bar:[b.left-x.left,b.top-x.top,b.width,b.height],box:[x.width,x.height],hit}});
    ok(lay.bar[0]>=0&&lay.bar[1]>=0&&lay.bar[0]+lay.bar[2]<=lay.box[0]-59&&lay.bar[1]+lay.bar[3]<=lay.box[1]-27&&!lay.hit.some(Boolean),"R5 the toolbar is inside the chart and covers no label",lay);
    /* ---- real drags ---- */
    const at=(x,y)=>ev((x,y)=>{const e=document.elementFromPoint(x,y);return e&&e.dataset?e.dataset.k:null},x,y);
    const dragK=async(k,dx,dy)=>{const h=await ev((k)=>{const e=DRW.hosts.ex.svg.querySelector('circle.pt[data-did="L1"][data-k="'+k+'"][r="12"]'),b=e.getBoundingClientRect();return{x:b.left+b.width/2,y:b.top+b.height/2}},k);
      const top=await at(h.x,h.y);await page.mouse.move(h.x,h.y);await page.mouse.down();for(let i=1;i<=10;i++){await page.mouse.move(h.x+dx*i/10,h.y+dy*i/10);await sleep(20)}await page.mouse.up();await sleep(300);return{top,x:h.x+dx,y:h.y+dy}};
    const want=(x,y)=>ev((x,y)=>{const G=drwGeo(DRW.hosts.ex),r=DRW.hosts.ex.svg.getBoundingClientRect();return{p:+G.P(y-r.top).toFixed(G.dec),t:G.T(x-r.left,true)}},x,y);
    let o0=await stored("L1"),g=await dragK("tp",0,-30),o=await stored("L1"),w=await want(g.x,g.y);
    ok(g.top==="tp"&&o.tp===w.p&&o.entry===o0.entry&&o.sl===o0.sl&&o.t===o0.t,"R6 target handle: the target is the release price, nothing else moves",{g,o:[o.tp,o.entry],w});
    o0=o;g=await dragK("sl",0,25);o=await stored("L1");w=await want(g.x,g.y);ok(g.top==="sl"&&o.sl===w.p&&o.entry===o0.entry&&o.tp===o0.tp,"R7 stop handle",{o:o.sl,w});
    o0=o;g=await dragK("en",-48,-6);o=await stored("L1");
    ok(g.top==="en"&&o.t<o0.t&&o.entry>o0.entry&&o.sl===o0.sl&&o.tp===o0.tp,"R8 entry handle: earlier and higher; stop and target stay",[o0.t,o.t,o0.entry,o.entry]);
    const kv=()=>ev(()=>JSON.stringify([dkOutcome(DK.pos.L1),DRW.hosts.ex.svg.querySelector("rect.rr2l")&&[...DRW.hosts.ex.svg.querySelectorAll("text")].map(t=>t.textContent).filter(t=>/^(Target|Stop|Qty|Risk)/.test(t))]));
    o0=o;const k0=await kv();g=await dragK("te",90,20);o=await stored("L1");let p=await pts("L1");
    ok(g.top==="te"&&o.te>o0.t&&o.t===o0.t&&o.entry===o0.entry&&Math.abs(p.x2-g.x)<=(await ev(()=>EX.chart.timeScale().options().barSpacing))&&await kv()===k0,"R9 width handle: the end follows the pointer to the nearest bar; outcome and labels unchanged",{te:o.te,x2:p.x2,g});
    /* the box's PnL is the outcome's R times the risk; the width drag leaves the stored result alone, with and without candles */
    const agree=await ev(()=>{const t=DK.pos.L1,o=dkOutcome(t),tx=[...DRW.hosts.ex.svg.querySelectorAll("text")].map(e=>e.textContent),risk=+/Amount: −\$([\d,]+)/.exec(tx.find(x=>/^Stop:/.test(x)))[1].replace(/,/g,""),v=risk*o.R;/* the risk in $ as the stop label states it */return{kind:o.kind,want:(o.kind==="open"?"Open":"Closed")+" PnL: "+(v<0?"−$":"$")+Math.round(Math.abs(v)).toLocaleString("en-US"),tx}});
    ok(agree.tx.some(x=>x.startsWith(agree.want+",")),"R9b the centre box PnL is dkOutcome's R times the risk",agree);
    for(const nodata of [false,true]){const r0=await ev(nd=>{const t=DK.pos.L1;if(nd){window.__D=DK.data[t.sym];delete DK.data[t.sym]}t.res={kind:"target",R:2,t:123};DRW.ver++;drwRender(DRW.hosts.ex,true);return JSON.stringify(t.res)},nodata);await sleep(200);
      const before=(await stored("L1")).te;await dragK("te",-40,0);const a=await stored("L1");
      ok(a.te<before&&JSON.stringify(a.res)===r0,"R9c width drag "+(nodata?"with no candles loaded":"with candles loaded")+": stored result byte-unchanged",[r0,a.res,before,a.te]);
      await ev(nd=>{if(nd)DK.data[DK.pos.L1.sym]=window.__D;DRW.ver++;drwRender(DRW.hosts.ex,true)},nodata)}
    await ev(()=>{DRW.mag=true});o0=await stored("L1");await dragK("en",-40,0);o=await stored("L1");ok(o.t<o0.t&&o.entry===o0.entry,"R9d magnet on, sideways entry drag: time moves, price untouched",[o0.t,o.t,o0.entry,o.entry]);await ev(()=>{DRW.mag=false});
    o0=o;p=await pts("L1");const c={x:p.x1+(p.x2-p.x1)*0.3,y:p.ye+(p.ys-p.ye)*0.5};await page.mouse.move(c.x,c.y);await page.mouse.down();for(let i=1;i<=10;i++){await page.mouse.move(c.x-4*i,c.y-2*i);await sleep(20)}await page.mouse.up();await sleep(300);o=await stored("L1");
    ok(o.t<o0.t&&o.te<o0.te&&o.entry>o0.entry&&Math.abs((o.tp-o.entry)-(o0.tp-o0.entry))<2e-5,"R10 the body moves the whole tool, width included",[o0,o].map(x=>[x.t,x.te,x.entry]));
    /* ---- fill colour, zoom, timeframe ---- */
    await page.click('.drwbar [data-mdt="tfill"]');await sleep(200);await shot("long-fill-popover");await page.click('.drwbar [data-rr2c="tfc:#2962ff"]');await sleep(300);
    ok((await stored("L1")).tfc==="#2962ff"&&await ev(()=>DRW.hosts.ex.svg.querySelector('rect.fill[data-did="L1"]').getAttribute("fill"))==="#2962ff","R11 the target fill colour from the toolbar");
    await page.mouse.move(600,400);await page.mouse.wheel({deltaY:-240});await sleep(600);
    const stick=()=>ev(()=>{const H=DRW.hosts.ex,G=drwGeo(H),d=DK.pos.L1,e=H.svg.querySelector('circle.pt[data-did="L1"][data-k="te"][r="5"]');return e?[+e.getAttribute("cx")-Math.max(G.X(d.te),G.X(d.t)+16),+e.getAttribute("cy")-G.Y(d.entry)]:null});
    let st=await stick();ok(st&&st[0]===0&&st[1]===0,"R12 after a zoom the width handle is still on its end time and entry price (0.00 px)",st);
    await ev(()=>{const b=document.querySelector('[data-extf="h1"]');if(b)b.click()});await sleep(1500);st=await stick();ok(st&&st[0]===0&&st[1]===0,"R13 on 1H the same stored points, 0.00 px",st);
    ok(!errs.length,"R14 no page errors",errs)}
  catch(e){f++;n++;console.log("  FAIL crashed: "+(e&&e.stack||e))}
  finally{await br.close();console.log("rr2_browser: "+(f?"FAIL":"PASS")+" ("+(n-f)+"/"+n+")");process.exit(f?1:0)}})().catch(e=>{console.error(e);process.exit(1)});

#!/usr/bin/env node
// ci3_browser.js <app.html> <outdir>: CI3 (T-58) the symbol search in real Chrome (puppeteer-core + system Chrome, headless, 1440 x 900), same fake world as chart_bench.js
// (synthetic candles and drawings, in-memory db, no network). The perps list is stubbed with made-up rows (the server's own format: groups, names, search words) (/api/perps/markets answered by the test).
//  B1 real typing "e" then "u" over the chart (no input focused) opens the dialog with "eu"; rows for the EU pairs, the typed letters marked; screenshot
//  B2 chips = All + the categories present; Arrow Down + Enter switches the chart to another symbol (EX.sym, stored sfpExSym, chart bars re-loaded)
//  B3 the symbol name in the legend is clickable; Esc closes and focus is not stuck in the chart (a later plain letter opens search again)
//  B4 Crypto chip with stubbed perps rows (BTC-PERP ...), perp icon, kind "Perp"; Indices chip with perps, "nq"; screenshots
//  B5 a drawing tool key (Option+H) and the page's f / l / s keys do not open it; typing in a text field never opens it
//  B6 typing speed: 8 keystrokes in the box with 300 rows in the table: every list redraw is under one frame's budget (long task none)
"use strict";
const fs=require("fs"),path=require("path");
const B=require("./chart_bench.js"),puppeteer=require("puppeteer-core");
const [APP,OUT]=process.argv.slice(2);if(!APP||!OUT){console.error("usage: node ci3_browser.js <app.html> <outdir>");process.exit(2)}
fs.mkdirSync(OUT,{recursive:true});
const html=fs.readFileSync(APP,"utf8"),lwc=fs.readFileSync(process.env.MD_LWC,"utf8");
let n=0,f=0;const ok=(c,m,x)=>{n++;if(c)console.log("  ok   "+m);else{f++;console.log("  FAIL "+m+(x!==undefined?"  -> "+JSON.stringify(x).slice(0,300):""))}};
const COINS=["BTC","ETH","SOL","DOGE","HYPE","kPEPE","XRP","AVAX","LINK","SUI"];
/* the perps list as the server sends it (T-51 on main: groups, plain names, short codes, search words, the prop firm's place); made-up prices */
const MK2=(coin,o)=>Object.assign({id:"HL:"+coin,coin,px:100,prev:99,chg:1,vol:1e8,dec:2,lev:20,dex:coin.indexOf(":")>0?coin.split(":")[0]:"",group:"Crypto",name:coin.split(":").pop(),short:coin.split(":").pop(),find:coin.toLowerCase()},o);
const PERPS={source:"test",markets:COINS.map((c,i)=>MK2(c,{px:100+i,prev:99+i,vol:1e9-i*1e7})).concat([
  MK2("xyz:XYZ100",{px:25460,prev:25300,dec:1,name:"Nasdaq 100",short:"NQ",group:"Indices",tgroup:"Indices",tradeify:1,find:"xyz100 xyz:xyz100 xyz nasdaq 100 nq us100 ndx tradeify"}),
  MK2("xyz:SP500",{px:6900,prev:6880,name:"S&P 500",short:"ES",group:"Indices",tgroup:"Indices",tradeify:0,find:"sp500 xyz:sp500 xyz s&p 500 es us500 spx tradeify"}),
  MK2("xyz:JP225",{px:39000,prev:38800,name:"Japan 225",short:"NK",group:"Indices",find:"jp225 xyz japan 225 nk nikkei"}),
  MK2("xyz:GOLD",{px:4301.5,prev:4290,name:"Gold",short:"GC",group:"Commodities",tgroup:"Commodities",tradeify:2,find:"gold xyz:gold xyz gc xau xauusd tradeify"}),
  MK2("xyz:EUR",{px:1.085,prev:1.084,dec:4,name:"Euro",short:"EUR",group:"FX",tgroup:"FX",find:"eur xyz:eur eurusd"}),
  MK2("xyz:TSLA",{px:450,prev:445,name:"Tesla",group:"Stocks and more",tgroup:"Stocks and more",tradeify:26,find:"tsla xyz:tsla tesla tradeify"})])};
(async()=>{
  const W=B.world(6000),br=await puppeteer.launch({executablePath:B.CHROME,headless:true,args:["--window-size=1440,900","--hide-scrollbars"],defaultViewport:{width:1440,height:900,deviceScaleFactor:1}});
  try{const page=await br.newPage();await page.setRequestInterception(true);
    page.on("request",rq=>{const u=rq.url();if(u==="https://app.local/market-desk.html")rq.respond({status:200,contentType:"text/html",body:html});else if(/lightweight-charts@4\.1\.3/.test(u))rq.respond({status:200,contentType:"application/javascript",body:lwc});
      else if(u==="https://app.local/api/perps/markets")rq.respond({status:200,contentType:"application/json",body:JSON.stringify(PERPS)});else if(/^https:\/\/app\.local\//.test(u))rq.respond({status:404,contentType:"application/json",body:"{}"});else rq.abort()});
    const errs=[];page.on("pageerror",e=>errs.push(String(e.message).slice(0,200)));page.on("console",m=>{if(m.type()==="error"&&!/Failed to load resource/.test(m.text()))errs.push("console: "+m.text().slice(0,200))});
    await page.evaluateOnNewDocument(B.installWorld,Object.assign({now:B.NOW0},W));await page.goto("https://app.local/market-desk.html");
    await page.waitForFunction(()=>document.querySelectorAll("svg.drw [data-did]").length>20&&!!document.querySelector(".exbox .exch canvas"),{timeout:60000});await B.sleep(1500);
    await page.evaluate(()=>{const p=mdProbe();for(const k of Object.keys(p))window[k]=p[k]});
    const q=()=>page.evaluate(()=>{const e=document.querySelector(".mddlg .ssq");return e?e.value:null}),rows=()=>page.evaluate(()=>[...document.querySelectorAll(".mddlg .ssr")].map(r=>[r.querySelector(".sst").textContent,r.querySelector(".ssnm").textContent,r.querySelector(".ssbd").textContent,r.querySelector(".sss").textContent]));
    const chips=()=>page.evaluate(()=>[...document.querySelectorAll(".mddlg .ssch")].map(b=>b.textContent));
    /* B1 */
    await page.evaluate(()=>{document.activeElement&&document.activeElement.blur&&document.activeElement.blur()});
    const c=await page.evaluate(()=>{const r=EX.box.getBoundingClientRect();return{x:r.left+r.width/2,y:r.top+r.height/2}});await page.mouse.move(c.x,c.y);
    await page.keyboard.press("KeyE");await B.sleep(100);await page.keyboard.press("KeyU");await B.sleep(250);
    ok((await q())==="eu","B1 typing e, u over the chart opens search with \"eu\" in the box (the first letter was not lost or doubled)",await q());
    const r=await rows();ok(r.length>0&&r.every(x=>/eu/i.test(x[0]+x[1]))&&r[0][0]==="EURUSD"&&r[0][2]==="FOREX"&&r[0][3]==="CFD","B1b EU rows: EURUSD first, FOREX badge, kind CFD (T-51: no company name)",r.slice(0,3));
    const hl=await page.evaluate(()=>document.querySelector(".mddlg .ssr .sst").innerHTML);ok(hl==="<mark>EU</mark>RUSD","B1c typed letters are marked",hl);
    const inB=await page.evaluate(()=>{const d=document.querySelector(".mddlg").getBoundingClientRect();return[d.left,d.top,d.right,d.bottom]});ok(inB[0]>=0&&inB[1]>=0&&inB[2]<=1440&&inB[3]<=900&&(inB[2]-inB[0])>=600,"B1d the dialog is 640 wide and inside the window",inB);
    await page.screenshot({path:path.join(OUT,"search-eu.png")});
    /* B2 */
    ok(["All,Indices,Commodities,Crypto,Stocks,Forex","All,Indices,Commodities,Crypto,Forex","All,Indices,Commodities,Forex"].indexOf((await chips()).join())>=0,"B2 chips = All + the Markets card's groups that have rows, in its order (T-52; the perps list's groups once it has loaded)",await chips());
    await page.keyboard.press("Backspace");await page.keyboard.press("Backspace");await B.sleep(150);
    await page.keyboard.type("gbp");await B.sleep(200);await page.screenshot({path:path.join(OUT,"search-gbp.png")});
    const before=await page.evaluate(()=>({sym:EX.sym,bars:EX.bars.length}));
    await page.keyboard.press("Enter");await page.waitForFunction(()=>EX.sym==="GBPUSD"&&EX.bars.length>100,{timeout:30000});await B.sleep(600);
    const after=await page.evaluate(()=>({sym:EX.sym,stored:localStorage.getItem("sfpExSym"),open:mdDlg.isOpen(),leg:document.querySelector(".exlg").textContent.slice(0,14),rec:localStorage.getItem("mdSymRecent")}));
    ok(before.sym==="EURUSD"&&after.sym==="GBPUSD"&&after.stored==="GBPUSD"&&!after.open&&/^GBPUSD/.test(after.leg)&&/GBPUSD/.test(after.rec),"B2b Enter on GBPUSD switches the chart (state, storage, legend, Recent) and closes the dialog",after);
    await page.keyboard.press("KeyU");await B.sleep(200);await page.keyboard.press("Escape");await B.sleep(100);
    /* B3 */
    const nb=await page.evaluate(()=>{const b=document.querySelector(".exlg [data-mdss]");const r=b.getBoundingClientRect();return{x:r.left+r.width/2,y:r.top+r.height/2,t:b.textContent,top:document.elementFromPoint(r.left+r.width/2,r.top+r.height/2)===b}});
    ok(nb.top&&/^GBPUSD/.test(nb.t),"B3 the symbol name in the legend is on top and hit-testable (pointer events reach it)",nb);
    /* a live tick re-makes the legend between pointerdown and pointerup: the press still opens it, and the dialog stays open after the release */
    await page.mouse.move(nb.x,nb.y);await page.mouse.down();await page.evaluate(()=>{const l=document.querySelector(".exlg");EX.lgH="";l.innerHTML=l.innerHTML});await B.sleep(60);await page.mouse.up();await B.sleep(300);
    const e3a=await page.evaluate(()=>({open:mdDlg.isOpen(),v:document.querySelector(".mddlg .ssq")&&document.querySelector(".mddlg .ssq").value}));
    ok(e3a.open&&e3a.v==="","B3a pointerdown on the name opens search even when the legend is re-made before the release (and the release does not close it)",e3a);
    await page.keyboard.press("Escape");await B.sleep(100);
    await page.mouse.click(nb.x,nb.y);await B.sleep(250);const e3=await page.evaluate(()=>({open:mdDlg.isOpen(),v:document.querySelector(".mddlg .ssq").value,focus:document.activeElement.className}));
    ok(e3.open&&e3.v===""&&e3.focus==="ssq","B3b clicking the symbol name opens search, empty box, input focused",e3);
    await page.screenshot({path:path.join(OUT,"search-recent.png")});
    const rec=await rows();ok(rec.length>=1&&rec[0][0]==="GBPUSD","B3c the empty box lists Recent, newest first",rec.slice(0,3));
    await page.keyboard.press("Escape");await B.sleep(150);ok(!(await page.evaluate(()=>mdDlg.isOpen())),"B3d Esc closes");
    await page.keyboard.press("KeyX");await B.sleep(150);ok(await page.evaluate(()=>mdDlg.isOpen()&&document.querySelector(".mddlg .ssq").value==="x"),"B3e focus is not stuck: a plain letter opens it again");await page.keyboard.press("Escape");await B.sleep(100);
    /* B4 perps */
    await page.evaluate(()=>{PV.list=null;PV.busy=false;PV.at=Date.now()});/* the dialog asks the perps code for the list again (stubbed answer) */
    await page.keyboard.press("KeyB");await B.sleep(200);await page.keyboard.press("Backspace");await B.sleep(100);
    const cs=await chips();ok(cs.indexOf("Crypto")>0,"B4 with the perps list loaded the Crypto chip appears",cs);
    await page.evaluate(()=>{[...document.querySelectorAll(".mddlg .ssch")].find(b=>b.textContent==="Crypto").click()});await B.sleep(250);
    const pr=await rows();ok(pr.length===COINS.length+0&&pr[0][0]==="BTC-PERP"&&pr[0][1]==="BTC perpetual"&&pr[0][2]==="CRYPTO"&&pr[0][3]==="Perp"&&pr.every(x=>x[3]==="Perp"),"B4b the Crypto chip lists the perps in the list's order",pr.slice(0,3));
    await page.screenshot({path:path.join(OUT,"search-crypto.png")});
    /* B4d T-51: the perps list's own groups; the Indices chip = the cTrader indices then the prop firm's Nasdaq 100 / S&P 500 perps (its order), then the others */
    await page.evaluate(()=>{document.querySelector(".mddlg .ssq").value="";document.querySelector(".mddlg .ssq").dispatchEvent(new Event("input",{bubbles:true}));[...document.querySelectorAll(".mddlg .ssch")].find(b=>b.textContent==="Indices").click()});await B.sleep(250);
    const ir=await rows();ok(JSON.stringify(ir.map(x=>x[0]))==='["US100","US500","US30","DXY","Japan 225"]'&&ir.slice(0,4).every(x=>x[3]==="CFD")&&ir.slice(4).every(x=>x[3]==="Perp"&&x[2]==="INDEX"),"B4d the Indices chip: his indices (CFD), then the perps of that group by mkName (Perp); the Nasdaq 100 and S&P 500 perps are his US100 / US500 already (T-55)",ir);
    await page.screenshot({path:path.join(OUT,"search-indices.png")});
    const cs2=await chips();ok(JSON.stringify(cs2)==='["All","Indices","Commodities","Crypto","Stocks","Forex"]',"B4e chips: All + the categories with rows, in the Markets card's order (FX perp joins Forex, a listed stock is Stocks)",cs2);
    await page.evaluate(()=>{[...document.querySelectorAll(".mddlg .ssch")][0].click()});await B.sleep(100);
    await page.keyboard.type("nk");await B.sleep(250);const nq=await rows();ok(nq.length>=1&&nq[0][0]==="Japan 225","B4f the list's search word NK finds \"Japan 225\"",nq.slice(0,3));
    await page.evaluate(()=>{const q=document.querySelector(".mddlg .ssq");q.value="nq";q.dispatchEvent(new Event("input",{bubbles:true}))});await B.sleep(250);const nq2=await rows();ok(nq2.length===0,"B4h NQ finds nothing: the Nasdaq 100 perp is his US100 (T-55), shown once",nq2.slice(0,3));
    const txt=await page.evaluate(()=>document.querySelector(".mddlg").textContent+" "+[...document.querySelectorAll(".mddlg [title],.mddlg [aria-label]")].map(e=>e.title+" "+e.getAttribute("aria-label")).join(" "));ok(!/ctrader|hyperliquid|tradeify|trade\.xyz|felix|\bxyz\b/i.test(txt),"B4g no exchange or firm name in the dialog (T-51)");
    await page.evaluate(()=>{const q=document.querySelector(".mddlg .ssq");q.value="";q.dispatchEvent(new Event("input",{bubbles:true}));[...document.querySelectorAll(".mddlg .ssch")].find(b=>b.textContent==="Crypto").click()});await B.sleep(200);
    await page.keyboard.type("pep");await B.sleep(200);const pp=await rows();ok(pp.length>=1&&pp[0][0]==="kPEPE-PERP","B4c typing inside the Crypto chip: \"pep\" -> kPEPE-PERP first (k-prefix aside)",pp);
    await page.keyboard.press("Escape");await B.sleep(100);
    /* B5 */
    await page.keyboard.press("KeyF");await page.keyboard.press("KeyL");await page.keyboard.press("KeyS");await B.sleep(150);
    ok(!(await page.evaluate(()=>mdDlg.isOpen())),"B5 f, l, s keep the page's own tools (search stays closed)");
    await page.keyboard.down("Alt");await page.keyboard.press("KeyH");await page.keyboard.up("Alt");await B.sleep(150);
    ok(!(await page.evaluate(()=>mdDlg.isOpen())),"B5b Option+H (a drawing tool) does not open it");
    await page.keyboard.press("Escape");await page.keyboard.press("Escape");
    await page.evaluate(()=>{const i=document.createElement("input");i.id="__t";i.style.cssText="position:fixed;left:10px;top:10px;z-index:99";document.body.appendChild(i);i.focus()});await page.keyboard.type("hello");await B.sleep(150);
    const t5=await page.evaluate(()=>({o:mdDlg.isOpen(),v:document.getElementById("__t").value}));ok(!t5.o&&t5.v==="hello","B5c typing in another field never opens it",t5);await page.evaluate(()=>document.getElementById("__t").remove());
    /* B6 */
    await page.evaluate(()=>{MDX.symSources.push(()=>Array.from({length:300},(_,i)=>({id:"ZZ:S"+i,sym:"S"+i+"X",cat:"Stocks",name:"Synthetic stock "+i,src:"Test"})))});
    await page.evaluate(()=>{window.__lt=[];new PerformanceObserver(l=>{for(const e of l.getEntries())__lt.push(e.duration)}).observe({entryTypes:["longtask"]})});
    await page.evaluate(()=>{document.activeElement&&document.activeElement.blur&&document.activeElement.blur()});
    await page.keyboard.press("KeyY");await B.sleep(10);
    const t6=await page.evaluate(async()=>{const el=document.querySelector(".mddlg .ssq");const T=[];for(const v of ["s","sy","syn","synt","synth","synthe","synthet","synthetic"]){const t0=performance.now();el.value=v;el.dispatchEvent(new Event("input",{bubbles:true}));await new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)));T.push(performance.now()-t0)}return{T,rows:document.querySelectorAll(".mddlg .ssr").length,lt:__lt.slice()}});
    ok(t6.rows===60&&Math.max(...t6.T)<50&&t6.lt.length===0,"B6 8 keystrokes against 300+ rows: list capped at 60 rows, each keystroke visible in < 50 ms (two frames), no long task",{max:Math.max(...t6.T),rows:t6.rows,lt:t6.lt});
    await page.screenshot({path:path.join(OUT,"search-many.png")});await page.keyboard.press("Escape");
    ok(errs.length===0,"B7 no page errors or console errors",errs);
  }finally{await br.close()}
  console.log("ci3_browser: "+(f?"FAIL":"PASS")+" ("+(n-f)+"/"+n+")");process.exit(f?1:0)})().catch(e=>{console.error("CRASH",e&&e.stack||e);process.exit(1)});

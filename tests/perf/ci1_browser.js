#!/usr/bin/env node
// ci1_browser.js <app.html> <outdir>: CI1 checks that need a real browser (puppeteer-core + system Chrome, headless, 1440 x 900), same fake world as chart_bench.js
// (synthetic candles and drawings, in-memory db, no network, no server). Writes screenshots of the Chart tab with demo pieces open into <outdir>.
//  B1 exPxFmt = the price scale's own formatter (series.priceFormatter().format) and = toFixed(decimals) for EURUSD (5), USDJPY (3), US500 (2), XAUUSD (2)
//  B2 a menu opened near the right / bottom edge stays inside the 1440 x 900 window; a submenu flips to the left; Esc closes only the menu (the selected drawing stays selected)
//  B3 exAt on the real chart: price under the cursor is the price scale's label for that y; time is a candle time
//  B4 drwPatch on a real drawing: line width / style reach the SVG; Cmd+Z restores the stored object
//  B5 the right-click on the plot with no handlers is the browser's own (not prevented)
// The demo menu text only imitates the screenshot's layout; it is not the product's menu (CI2).
"use strict";
const fs=require("fs"),path=require("path");
const B=require("./chart_bench.js"),puppeteer=require("puppeteer-core");
const [APP,OUT]=process.argv.slice(2);if(!APP||!OUT){console.error("usage: node ci1_browser.js <app.html> <outdir>");process.exit(2)}
fs.mkdirSync(OUT,{recursive:true});
const html=fs.readFileSync(APP,"utf8"),lwc=fs.readFileSync(process.env.MD_LWC,"utf8");
let n=0,f=0;const ok=(c,m,x)=>{n++;if(c)console.log("  ok   "+m);else{f++;console.log("  FAIL "+m+(x!==undefined?"  -> "+JSON.stringify(x).slice(0,300):""))}};
const DEMO=`(function(){const p=mdProbe(),px=exPxFmt(1.085),sy="EURUSD";return[
  {label:"Reset chart view",icon:"reset",key:"\\u2325 R"},{label:"Copy price "+px,icon:"copy"},{label:"Paste",icon:"paste",key:"\\u2318 V",disabled:true},{sep:true},
  {label:"Add alert on "+sy+" at "+px+"...",icon:"bell",key:"\\u2325 A"},{sep:true},
  {label:"Sell 1 "+sy+" @ "+px+" limit",icon:"sell",key:"\\u2325 \\u21e7 S"},{label:"Buy 1 "+sy+" @ "+px+" stop",icon:"buy"},{label:"Add order on "+sy+" at "+px+"...",icon:"plus",key:"\\u21e7 T"},{sep:true},
  {label:"Lock vertical cursor line by time",icon:"lock",checked:false},{label:"Table view",icon:"table"},{label:"Object tree",icon:"tree"},
  {label:"Chart template",icon:"template",sub:[{label:"Save as...",icon:"plus"},{label:"Load",sub:[{label:"Default"}]},{sep:true},{label:"Delete",danger:true,icon:"trash"}]},
  {label:"Remove 2 indicators",icon:"trash",danger:true},{sep:true},{label:"Settings...",icon:"gear"}]})()`;
(async()=>{
  const W=B.world(6000),br=await puppeteer.launch({executablePath:B.CHROME,headless:true,args:["--window-size=1440,900","--hide-scrollbars"],defaultViewport:{width:1440,height:900,deviceScaleFactor:1}});
  try{const page=await br.newPage();await page.setRequestInterception(true);
    page.on("request",rq=>{const u=rq.url();if(u==="https://app.local/market-desk.html")rq.respond({status:200,contentType:"text/html",body:html});else if(/lightweight-charts@4\.1\.3/.test(u))rq.respond({status:200,contentType:"application/javascript",body:lwc});else if(/^https:\/\/app\.local\//.test(u))rq.respond({status:404,body:""});else rq.abort()});
    const errs=[];page.on("pageerror",e=>errs.push(String(e.message).slice(0,200)));page.on("console",m=>{if(m.type()==="error"&&!/Failed to load resource/.test(m.text()))errs.push("console: "+m.text().slice(0,200))});
    await page.evaluateOnNewDocument(B.installWorld,Object.assign({now:B.NOW0},W));await page.goto("https://app.local/market-desk.html");
    await page.waitForFunction(()=>document.querySelectorAll("svg.drw [data-did]").length>20&&!!document.querySelector(".exbox .exch canvas"),{timeout:60000});await B.sleep(1500);
    await page.evaluate(()=>{const p=mdProbe();for(const k of Object.keys(p))window[k]=p[k]});
    /* B1 */
    for(const [sym,dec] of [["EURUSD",5],["USDJPY",3],["US500",2],["XAUUSD",2]]){
      await page.evaluate(s=>{const b=document.querySelector('[data-exsym="'+s+'"]');b.click()},sym);await page.waitForFunction(s=>EX.sym===s&&EX.bars.length>50&&(DK.data[s]||{}).dec!=null,{timeout:30000},sym);await B.sleep(600);
      const r=await page.evaluate(()=>{const last=exLastPx(),samples=[last,last*1.00123,last*0.99877,12345.678901,0.000049],dec=(DK.data[EX.sym]||{}).dec||2;return{sym:EX.sym,dec,out:samples.map(p=>[exPxFmt(p),EX.series.priceFormatter().format(p),p.toFixed(dec)])}});
      ok(r.sym===sym&&r.out.every(o=>o[0]===o[1]&&o[0]===o[2]),"B1 "+sym+" ("+r.dec+" decimals): exPxFmt = the price scale's formatter = toFixed("+dec+")",r.out)}
    await page.evaluate(()=>document.querySelector('[data-exsym="EURUSD"]').click());await page.waitForFunction(()=>EX.sym==="EURUSD"&&EX.bars.length>5000,{timeout:30000});await B.sleep(800);
    /* B3 */
    const g=await page.evaluate(()=>{const r=EX.box.getBoundingClientRect();return{x:r.left,y:r.top,w:EX.w,h:EX.h}});
    const E=await page.evaluate(gg=>{let best=null;for(let y=gg.y+70;y<gg.y+gg.h-70;y+=18)for(let x=gg.x+90;x<gg.x+gg.w-90;x+=18){const e=document.elementFromPoint(x,y);if(!e||e.closest("svg.drw")||!e.closest(".exch"))continue;const d=Math.hypot(x-(gg.x+gg.w/2),y-(gg.y+gg.h/2));if(!best||d<best.d)best={x,y,d}}return best},g);
    const at=await page.evaluate((x,y)=>{const a=exAt(x,y),ps=EX.series;return{a,fromScale:ps.coordinateToPrice(y-DRW.hosts.ex.svg.getBoundingClientRect().top),isBar:EX.bars.some(b=>b.time===a.time),label:exPxFmt(a.price)}},E.x,E.y);
    ok(at.a.inPlot&&Math.abs(at.a.price-at.fromScale)<=0.5*Math.pow(10,-5)&&at.isBar,"B3 exAt on the real chart: price = the scale's price at that y measured from the drawing layer (as drwLocal / the crosshair do; integration fix: it was the box border, 1 px off), to the tick; time = a candle's time; inPlot",at);
    const ax=await page.evaluate(gg=>{const a=exAt(gg.x+gg.w+20,gg.y+100),b=exAt(gg.x+100,gg.y+gg.h+10);return[a.inPlot,b.inPlot]},g);ok(ax[0]===false&&ax[1]===false,"B3b the price axis and the time axis are not the plot",ax);
    /* B5 */
    /* integration: the final build has the CI2 / CI4 handlers; this check is about the shared code with none, so they are taken off for it */
    await page.evaluate(()=>{window.__cm0=MDX.chartMenu;window.__dm0=MDX.drawingMenu;MDX.chartMenu=undefined;MDX.drawingMenu=undefined});
    const prev=await page.evaluate((x,y)=>new Promise(res=>{const el=document.elementFromPoint(x,y);const h=e=>{window.removeEventListener("contextmenu",h);res(e.defaultPrevented)};window.addEventListener("contextmenu",h);el.dispatchEvent(new MouseEvent("contextmenu",{bubbles:true,cancelable:true,clientX:x,clientY:y,button:2}))}),E.x,E.y);
    ok(prev===false,"B5 right-click on the plot with no CI2 handler: not prevented (the browser's own menu, as before)");await page.evaluate(()=>{MDX.chartMenu=window.__cm0;MDX.drawingMenu=window.__dm0});
    /* B2 */
    await page.mouse.move(E.x,E.y);await page.screenshot({path:path.join(OUT,"chart-before.png")});
    const open=async(x,y,hoverLabel)=>{await page.evaluate((x,y,src)=>{mdMenu.open({x,y,items:eval(src)})},x,y,DEMO);await B.sleep(150);if(hoverLabel)await page.evaluate(l=>{const r=[...document.querySelectorAll("#mdLayer .mdpop:last-of-type .mdi")].find(e=>e.textContent.indexOf(l)===0);r&&r.dispatchEvent(new PointerEvent("pointerover",{bubbles:true}))},hoverLabel);await B.sleep(150)};
    await open(E.x,E.y-60,"Chart template");await page.screenshot({path:path.join(OUT,"menu-at-cursor.png")});
    const box1=await page.evaluate(()=>[...document.querySelectorAll("#mdLayer .mdpop")].map(e=>{const r=e.getBoundingClientRect();return[Math.round(r.left),Math.round(r.top),Math.round(r.right),Math.round(r.bottom)]}));
    ok(box1.length===2&&box1.every(r=>r[0]>=0&&r[1]>=0&&r[2]<=1440&&r[3]<=900),"B2 menu + submenu are inside the window at the cursor",box1);
    await page.evaluate(()=>mdMenu.close());
    await open(1430,890,"Chart template");await page.screenshot({path:path.join(OUT,"menu-flip-bottom-right.png")});
    const box2=await page.evaluate(()=>[...document.querySelectorAll("#mdLayer .mdpop")].map(e=>{const r=e.getBoundingClientRect();return[Math.round(r.left),Math.round(r.top),Math.round(r.right),Math.round(r.bottom)]}));
    ok(box2.length===2&&box2.every(r=>r[0]>=0&&r[1]>=0&&r[2]<=1440&&r[3]<=900)&&box2[0][2]<=1431&&box2[0][3]<=891&&box2[1][2]<=box2[0][0]+8,"B2b opened at the bottom-right corner: flips left and up, the submenu opens to the left of it",box2);
    await page.evaluate(()=>mdMenu.close());
    /* Esc: menu only, a selected drawing stays selected */
    const did=await page.evaluate(()=>{const e=[...document.querySelectorAll('svg.drw rect.fill[data-k="move"]')].find(e=>/^b\d/.test(e.dataset.did));return e&&e.dataset.did});
    await page.evaluate(id=>{drwSel(DRW.hosts.ex,id)},did);await open(300,300);await page.keyboard.press("Escape");await B.sleep(100);
    const st=await page.evaluate(()=>({menu:mdMenu.isOpen(),sel:DRW.hosts.ex.sel}));ok(!st.menu&&st.sel===did,"B2c Esc closes the menu and leaves the selected drawing selected",st);
    await page.keyboard.press("Escape");await B.sleep(100);ok((await page.evaluate(()=>DRW.hosts.ex.sel))===null,"B2d a second Esc (no menu) deselects, as before");
    /* arrows */
    await open(300,300);await page.keyboard.press("ArrowDown");await page.keyboard.press("ArrowDown");await page.keyboard.press("ArrowDown");const cur=await page.evaluate(()=>document.querySelector("#mdLayer .mdi.mdon").textContent);ok(/Add alert on EURUSD/.test(cur),"B2e ArrowDown x3 skips the disabled Paste and the separator",cur);await page.evaluate(()=>mdMenu.close());
    /* B4 */
    await page.evaluate(id=>{drwSel(DRW.hosts.ex,id)},did);
    const r4=await page.evaluate(id=>{const H=DRW.hosts.ex,before=JSON.stringify(DK.drw[id]);drwPatch(H,id,o=>{o.lw=4;o.ls=1},"Line 4 px, dashed");const s=H.svg.innerHTML,hit=new RegExp('data-did="'+id+'"[^>]*stroke-width="4"').test(s)||s.indexOf('stroke-width="4"')>=0;return{before,after:JSON.stringify(DK.drw[id]),hit,dash:s.indexOf('stroke-dasharray="6 4"')>=0}},did);
    ok(r4.hit&&r4.dash,"B4 lw 4 and a dashed style reach the real SVG",r4);
    await page.screenshot({path:path.join(OUT,"drawing-lw4-dashed.png")});
    await page.keyboard.down("Meta");await page.keyboard.press("KeyZ");await page.keyboard.up("Meta");await B.sleep(200);
    const r4b=await page.evaluate(id=>JSON.stringify(DK.drw[id]),did);ok(r4b===r4.before,"B4b Cmd+Z restores the exact object",[r4b,r4.before]);
    /* a dialog and a floating toolbar shell, for the picture */
    await page.evaluate(()=>{const box=EX.box,ft=document.createElement("div");ft.className="mdftb";ft.style.left="300px";ft.style.top="300px";ft.innerHTML=mdFtb.grip+'<span style="padding:0 8px">Template</span><span style="padding:0 8px">Line</span><span style="padding:0 8px">Fill</span><span style="padding:0 8px">1px</span>';box.appendChild(ft);mdFtb.drag(ft.querySelector(".mdgrip"),ft,{bounds:box});
      window.__demoDlg=()=>mdDlg.open({title:"Table view (demo)",w:520,body:'<div style="color:var(--ink2)">Shell for the search, table, settings and alert dialogs.</div><input placeholder="Search" style="margin-top:10px;width:100%;box-sizing:border-box;padding:8px 10px;background:var(--bg);border:1px solid var(--line2);border-radius:6px;color:var(--ink);font:inherit">'})});
    await B.sleep(200);await page.screenshot({path:path.join(OUT,"floating-toolbar-shell.png")});await page.evaluate(()=>{__demoDlg()});await B.sleep(200);await page.screenshot({path:path.join(OUT,"dialog-shell.png")});
    await page.keyboard.press("Escape");await B.sleep(100);ok(!(await page.evaluate(()=>mdDlg.isOpen())),"B6 Esc closes the dialog");
    ok(errs.length===0,"B7 no page errors or console errors",errs);
  }finally{await br.close()}
  console.log("ci1_browser: "+(f?"FAIL":"PASS")+" ("+(n-f)+"/"+n+")");process.exit(f?1:0)})().catch(e=>{console.error("CRASH",e&&e.stack||e);process.exit(1)});

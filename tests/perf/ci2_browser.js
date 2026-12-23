#!/usr/bin/env node
// ci2_browser.js <app.html> <outdir>: CI2 (T-58) the Chart tab's right-click menu in real Chrome (puppeteer-core + system Chrome, headless, 1440 x 900), same fake world as
// chart_bench.js (6,000 synthetic EURUSD candles, 60 synthetic drawings, 6 positions, in-memory db, no network, no server). Real mouse and keyboard events.
//  R  a real right-click on the plot opens the menu at the cursor, inside the window; labels carry the price under the pointer as the scale writes it; no browser menu
//  K  keyboard in the menu (arrows, Enter, Esc); Copy price reaches the clipboard
//  O  Sell / Buy from the menu and \u2325\u21e7S / \u2325\u21e7B / \u21e7T from the keyboard place planned positions at the cursor price; the entry line sits on the scale (0.00 px)
//  A  \u2325A opens the alert dialog with the cursor price; the alert line sits on the scale (0.00 px) and follows pan / zoom; click it for Edit / Remove
//  V  the locked vertical line tracks its candle after a pan (0.00 px)
//  T  table view, object tree, templates, Remove indicators + \u2318Z, Settings
// Screenshots go to <outdir>: menu above / below the last price, alert line, table view, object tree, add order, templates.
"use strict";
const fs=require("fs"),path=require("path");
const B=require("./chart_bench.js"),puppeteer=require("puppeteer-core");
const [APP,OUT]=process.argv.slice(2);if(!APP||!OUT){console.error("usage: node ci2_browser.js <app.html> <outdir>");process.exit(2)}
fs.mkdirSync(OUT,{recursive:true});
const html=fs.readFileSync(APP,"utf8"),lwc=fs.readFileSync(process.env.MD_LWC,"utf8");
let n=0,f=0;const ok=(c,m,x)=>{n++;if(c)console.log("  ok   "+m);else{f++;console.log("  FAIL "+m+(x!==undefined?"  -> "+JSON.stringify(x).slice(0,400):""))}};
const near=(a,b,t)=>Math.abs(a-b)<=(t==null?0.005:t);
(async()=>{
  const W=B.world(6000),br=await puppeteer.launch({executablePath:B.CHROME,headless:true,args:["--window-size=1440,900","--hide-scrollbars"],defaultViewport:{width:1440,height:900,deviceScaleFactor:1}});
  try{const ctx=br.defaultBrowserContext();try{await ctx.overridePermissions("https://app.local",["clipboard-read","clipboard-write"])}catch(e){}
    const page=await br.newPage();await page.setRequestInterception(true);const net=[];
    page.on("request",rq=>{const u=rq.url();if(u==="https://app.local/market-desk.html")rq.respond({status:200,contentType:"text/html",body:html});else if(/lightweight-charts@4\.1\.3/.test(u))rq.respond({status:200,contentType:"application/javascript",body:lwc});else if(/^https:\/\/app\.local\//.test(u)){net.push(u);rq.respond({status:404,body:""})}else if(/^data:/.test(u))rq.continue();else{net.push(u);rq.abort()}});
    const errs=[];page.on("pageerror",e=>errs.push(String(e.message).slice(0,200)));page.on("console",m=>{if(m.type()==="error"&&!/Failed to load resource/.test(m.text()))errs.push("console: "+m.text().slice(0,200))});
    await page.evaluateOnNewDocument(B.installWorld,Object.assign({now:B.NOW0},W));await page.goto("https://app.local/market-desk.html");
    await page.waitForFunction(()=>document.querySelectorAll("svg.drw [data-did]").length>20&&!!document.querySelector(".exbox .exch canvas"),{timeout:60000});await B.sleep(1500);
    await page.evaluate(()=>{const p=mdProbe();for(const k of Object.keys(p))window[k]=p[k]});
    const net0=net.length;/* the page's own start-up requests (calendar, perps list, icon) are answered locally; nothing after this point may add one */
    const shot=async(name)=>page.screenshot({path:path.join(OUT,name)});
    const g=await page.evaluate(()=>{const r=EX.box.getBoundingClientRect();return{x:r.left,y:r.top,w:EX.w,h:EX.h}});
    /* a bare chart point near (fx, fy) in the plot's own fractions, with no drawing under it */
    const bare=async(fx,fy)=>page.evaluate((g,fx,fy)=>{let best=null;const tx=g.x+g.w*fx,ty=g.y+g.h*fy;for(let y=g.y+50;y<g.y+g.h-50;y+=10)for(let x=g.x+60;x<g.x+g.w-170;x+=10){const e=document.elementFromPoint(x,y);if(!e||e.closest("svg.drw")||e.closest(".mdov")||!e.closest(".exch"))continue;const d=Math.hypot(x-tx,y-ty);if(!best||d<best.d)best={x,y,d}}return best},g,fx,fy);
    const lastY=await page.evaluate(()=>EX.series.priceToCoordinate(exLastPx())+EX.box.getBoundingClientRect().top);
    const above=await bare(.3,(lastY-g.y-110)/g.h),below=await bare(.3,(lastY-g.y+110)/g.h);
    ok(above&&below&&above.y<lastY&&below.y>lastY,"setup: a bare point above and one below the last price",{above,below,lastY});
    const items=()=>page.evaluate(()=>[...document.querySelectorAll("#mdLayer .mdpop:last-of-type .mdi")].map(r=>r.querySelector(".mdlb").textContent));
    const rclick=async(p)=>{await page.mouse.move(p.x,p.y);await B.sleep(80);await page.mouse.click(p.x,p.y,{button:"right"});await B.sleep(200)};
    const row=async(txt)=>page.evaluate(t=>{const pops=[...document.querySelectorAll("#mdLayer .mdpop")],pop=pops[pops.length-1],r=[...pop.querySelectorAll(".mdi")].find(r=>r.querySelector(".mdlb").textContent.indexOf(t)===0);if(!r)return null;const b=r.getBoundingClientRect();return{x:b.left+40,y:b.top+b.height/2}},txt);
    const clickRow=async(txt)=>{const p=await row(txt);if(!p)throw new Error("no row "+txt);await page.mouse.move(p.x,p.y);await B.sleep(60);await page.mouse.click(p.x,p.y);await B.sleep(200)};
    /* the price the crosshair shows at the pointer: the scale's price at the pointer's y in the drawing layer (the svg sits inside the box border); exAt (CI1) measures from the same layer since the integration fix (it used the box's border edge and was 1 px off), so exAtPrice must equal price */
    const atP=p=>page.evaluate((x,y)=>{const r=DRW.hosts.ex.svg.getBoundingClientRect(),v=EX.series.coordinateToPrice(y-r.top),price=+(+v).toFixed((DK.data[EX.sym]||{}).dec||2),e=exAt(x,y);return{price,fmt:exPxFmt(price),exAtPrice:e.price}},p.x,p.y);
    /* R */
    let np=await page.evaluate(()=>new Promise(res=>{window.__cm=0;window.addEventListener("contextmenu",e=>{window.__cm=e.defaultPrevented?1:2},{once:true,passive:false});res(1)}));
    await rclick(above);const a1=await atP(above),it1=await items(),box1=await page.evaluate(()=>{const e=document.querySelector("#mdLayer .mdpop"),r=e.getBoundingClientRect();return[r.left,r.top,r.right,r.bottom]});
    const nm="EURUSD";
    ok(JSON.stringify(it1)===JSON.stringify(["Reset chart view","Copy price "+a1.fmt,"Paste","Add alert on "+nm+" at "+a1.fmt+"\u2026","Sell 1 "+nm+" @ "+a1.fmt+" limit","Buy 1 "+nm+" @ "+a1.fmt+" stop","Add order on "+nm+" at "+a1.fmt+"\u2026","Lock vertical cursor line by time","Table view","Object tree","Chart template","Remove 2 indicators","Settings\u2026"]),"R1 real right-click above the last price: every label, price = the scale's price under the pointer, Sell limit / Buy stop",it1);
    ok(box1[0]>=0&&box1[1]>=0&&box1[2]<=1440&&box1[3]<=900&&near(box1[0],above.x,4),"R2 the menu opens at the pointer and stays inside the window",box1);
    ok(await page.evaluate(()=>window.__cm)===1,"R3 the browser's own menu was prevented");
    ok(a1.exAtPrice===a1.price,"R3b exAt's price = the price the crosshair shows at the pointer (integration fix: measured from the drawing layer)",a1);
    await shot("menu-above-last-price.png");
    /* K keyboard */
    await page.keyboard.press("ArrowDown");await page.keyboard.press("ArrowDown");const cur=await page.evaluate(()=>document.querySelector("#mdLayer .mdi.mdon .mdlb").textContent);
    ok(cur==="Copy price "+a1.fmt,"K1 ArrowDown twice lands on Copy price (the disabled Paste and separators are skipped)",cur);
    await page.keyboard.press("Enter");await B.sleep(200);
    const clip=await page.evaluate(async()=>{try{return await navigator.clipboard.readText()}catch(e){return"ERR "+e.message}});ok(clip===a1.fmt,"K2 Enter copies the formatted price to the clipboard",clip);
    ok(!(await page.evaluate(()=>mdMenu.isOpen())),"K3 the menu closed after the action");
    await rclick(above);await page.keyboard.press("Escape");await B.sleep(100);ok(!(await page.evaluate(()=>mdMenu.isOpen())),"K4 Esc closes the menu");
    /* below the last price */
    await rclick(below);const a2=await atP(below),it2=await items();ok(it2.includes("Sell 1 "+nm+" @ "+a2.fmt+" stop")&&it2.includes("Buy 1 "+nm+" @ "+a2.fmt+" limit"),"R4 below the last price: Sell stop, Buy limit (both listed)",it2);
    await shot("menu-below-last-price.png");await page.keyboard.press("Escape");
    /* O orders */
    const nPos=()=>page.evaluate(()=>Object.keys(DK.pos).length),n0=await nPos();
    await rclick(above);await clickRow("Sell 1");await B.sleep(300);
    const p1=await page.evaluate(()=>{const H=DRW.hosts.ex,o=DK.pos[H.sel];return o&&{id:o.id,dir:o.dir,entry:o.entry,sl:o.sl,tp:o.tp,y:EX.series.priceToCoordinate(o.entry),bar:!document.querySelector(".drwbar").hidden}});
    ok((await nPos())===n0+1&&p1&&p1.dir===-1&&p1.entry===a1.price&&p1.bar,"O1 Sell from the menu: one planned short, entry = the price in the label, selected with the M28 bar",p1);
    const yLine=await page.evaluate(id=>{const hs=[...document.querySelectorAll('svg.drw [data-did="'+id+'"]')];const L=[...document.querySelectorAll('svg.drw line')].filter(l=>l.getAttribute("y1")===l.getAttribute("y2"));const y=EX.series.priceToCoordinate(DK.pos[id].entry);const hit=L.find(l=>Math.abs(+l.getAttribute("y1")-y)<0.006);return hit?+hit.getAttribute("y1")-y:null},p1.id);
    ok(yLine!==null&&Math.abs(yLine)<0.005,"O2 placement oracle: the drawn entry line is on the price scale's coordinate for the entry (0.00 px)",yLine);
    await shot("sell-placed.png");
    await page.keyboard.down("Meta");await page.keyboard.press("KeyZ");await page.keyboard.up("Meta");await B.sleep(200);ok((await nPos())===n0,"O3 \u2318Z removes it");
    /* keys with the pointer on the plot */
    await page.mouse.move(above.x,above.y);await B.sleep(200);
    await page.keyboard.down("Alt");await page.keyboard.down("Shift");await page.keyboard.press("KeyS");await page.keyboard.up("Shift");await page.keyboard.up("Alt");await B.sleep(300);
    const p2=await page.evaluate(()=>{const o=DK.pos[DRW.hosts.ex.sel];return o&&{dir:o.dir,entry:o.entry}});ok(p2&&p2.dir===-1&&p2.entry===a1.price,"O4 \u2325\u21e7S with the real pointer on the plot: a planned short at the price under the pointer (crosshair point = exAt, 0.00)",[p2,a1.price]);
    await page.keyboard.down("Meta");await page.keyboard.press("KeyZ");await page.keyboard.up("Meta");await B.sleep(150);
    await page.keyboard.down("Alt");await page.keyboard.down("Shift");await page.keyboard.press("KeyB");await page.keyboard.up("Shift");await page.keyboard.up("Alt");await B.sleep(300);
    const p3=await page.evaluate(()=>{const o=DK.pos[DRW.hosts.ex.sel];return o&&{dir:o.dir,entry:o.entry}});ok(p3&&p3.dir===1&&p3.entry===a1.price,"O5 \u2325\u21e7B: a planned long at that price",p3);
    await page.keyboard.down("Meta");await page.keyboard.press("KeyZ");await page.keyboard.up("Meta");await B.sleep(150);
    await page.keyboard.down("Shift");await page.keyboard.press("KeyT");await page.keyboard.up("Shift");await B.sleep(300);
    const d1=await page.evaluate(()=>({open:mdDlg.isOpen(),entry:(document.querySelector('.mddlg [data-mdf="entry"]')||{}).value,ok:(document.querySelector('.mddlg [data-mdf="ok"]')||{}).disabled,buy:(document.querySelector('.mddlg [data-mdf="buy"]')||{}).getAttribute&&document.querySelector('.mddlg [data-mdf="buy"]').getAttribute("aria-pressed")}));
    ok(d1.open&&d1.entry===a1.fmt&&d1.ok===true&&d1.buy==="false","D1 \u21e7T: Add order dialog, entry = the price under the pointer, no side picked, Place disabled",d1);await shot("add-order-dialog.png");
    await page.click('.mddlg [data-mdf="buy"]');await B.sleep(100);
    const d2=await page.evaluate(()=>({sl:document.querySelector('.mddlg [data-mdf="sl"]').value,tp:document.querySelector('.mddlg [data-mdf="tp"]').value}));
    await page.click('.mddlg [data-mdr="3"]');await B.sleep(100);const tp3=await page.evaluate(()=>document.querySelector('.mddlg [data-mdf="tp"]').value);
    ok(near(+tp3,+a1.fmt+3*(+a1.fmt-+d2.sl),2e-5),"D2 picking Buy fills the tool's defaults; 3R sets the target 3 x the stop distance",[d2,tp3]);
    await page.click('.mddlg [data-mdf="ok"]');await B.sleep(300);const p4=await page.evaluate(()=>{const o=DK.pos[DRW.hosts.ex.sel];return o&&{dir:o.dir,entry:o.entry,sl:o.sl,tp:o.tp}});ok(p4&&p4.dir===1&&p4.entry===a1.price,"D3 Place puts a planned long with the dialog's values",p4);
    await page.keyboard.down("Meta");await page.keyboard.press("KeyZ");await page.keyboard.up("Meta");await B.sleep(150);
    /* A alerts */
    await page.mouse.move(below.x,below.y);await B.sleep(200);await page.keyboard.down("Alt");await page.keyboard.press("KeyA");await page.keyboard.up("Alt");await B.sleep(300);
    const dA=await page.evaluate(()=>({open:mdDlg.isOpen(),price:(document.querySelector('.mddlg [data-mdf="price"]')||{}).value,title:(document.querySelector(".mddt")||{}).textContent}));
    ok(dA.open&&dA.price===a2.fmt&&/Add alert on EURUSD/.test(dA.title),"A1 \u2325A: the dialog with the price under the pointer",dA);await shot("alert-dialog.png");
    await page.type('.mddlg [data-mdf="label"]',"London low");await page.keyboard.press("Enter");await B.sleep(400);
    const al=await page.evaluate(()=>{const a=(mdProbe().MDX.ci2.CHS.alerts||[])[0];const ln=document.querySelector(".mdov .mdal line");return{a,y:ln&&(+/translate\(0 ([-\d.e]+)\)/.exec(ln.parentNode.getAttribute("transform")||"")[1]+ +ln.getAttribute("y1")),want:a&&EX.series.priceToCoordinate(a.price),cnt:document.querySelectorAll(".mdov .mdal").length,txt:(document.querySelector(".mdov .mdal")||{}).textContent}});
    ok(al.a&&al.a.price===a2.price&&al.a.label==="London low"&&al.cnt===1,"A2 Enter creates the alert (stored in settings/chart)",al);
    ok(al.y!=null&&near(al.y,al.want,0.005),"A3 placement oracle: the alert line is at the scale's coordinate for its price (0.00 px)",[al.y,al.want]);
    ok(/London low/.test(al.txt)&&new RegExp(a2.fmt.replace(".","\\.")).test(al.txt),"A4 the bell label carries the label and the price");
    await shot("alert-line.png");
    /* pan: the alert follows */
    await page.mouse.move(g.x+g.w*.6,g.y+g.h*.15);await page.mouse.down();await page.mouse.move(g.x+g.w*.6+90,g.y+g.h*.15+40,{steps:8});await page.mouse.up();await B.sleep(500);
    const al2=await page.evaluate(()=>{const a=mdProbe().MDX.ci2.CHS.alerts[0],ln=document.querySelector(".mdov .mdal line");return{y:ln&&(+/translate\(0 ([-\d.e]+)\)/.exec(ln.parentNode.getAttribute("transform")||"")[1]+ +ln.getAttribute("y1")),want:EX.series.priceToCoordinate(a.price)}});
    ok(al2.y!=null&&near(al2.y,al2.want,0.005),"A5 after dragging the chart (price scale moved) the alert line is still on its price (0.00 px)",al2);
    /* click the line */
    const lp=await page.evaluate(()=>{const ln=document.querySelector(".mdov .mdal line[data-aid]"),b=ln.getBoundingClientRect();return{x:b.left+b.width*.3,y:b.top+b.height/2}});
    await page.mouse.move(lp.x,lp.y);await page.mouse.click(lp.x,lp.y);await B.sleep(200);const it3=await items();ok(it3.join("|")==="Edit alert\u2026|Remove alert","A6 clicking the line: Edit alert\u2026 / Remove alert",it3);await shot("alert-menu.png");
    await clickRow("Remove alert");await B.sleep(300);ok((await page.evaluate(()=>mdProbe().MDX.ci2.CHS.alerts.length))===0&&(await page.evaluate(()=>document.querySelectorAll(".mdov .mdal").length))===0,"A7 Remove deletes the alert and its line");
    await page.keyboard.down("Meta");await page.keyboard.press("KeyZ");await page.keyboard.up("Meta");await B.sleep(300);ok((await page.evaluate(()=>mdProbe().MDX.ci2.CHS.alerts.length))===1&&(await page.evaluate(()=>document.querySelectorAll(".mdov .mdal").length))===1,"A8 \u2318Z restores it");
    /* V vertical line */
    await rclick(above);await clickRow("Lock vertical");await B.sleep(300);
    const v1=await page.evaluate(()=>{const t=Object.values(mdProbe().MDX.ci2.vlock())[0],ln=document.querySelector(".mdov .mdvl line"),H=DRW.hosts.ex,G=drwGeo(H);return{t,x:ln&&+ln.getAttribute("x1"),want:G.X(t)}});
    ok(v1.x!=null&&near(v1.x,v1.want,0.005),"V1 the locked line is at its candle's x (0.00 px)",v1);await shot("vertical-lock.png");
    await page.mouse.move(g.x+g.w*.5,g.y+g.h*.12);await page.mouse.down();await page.mouse.move(g.x+g.w*.5-140,g.y+g.h*.12,{steps:8});await page.mouse.up();await B.sleep(500);
    const v2=await page.evaluate(()=>{const t=Object.values(mdProbe().MDX.ci2.vlock())[0],ln=document.querySelector(".mdov .mdvl line"),G=drwGeo(DRW.hosts.ex);return{x:ln&&+ln.getAttribute("x1"),want:G.X(t)}});
    ok(v2.x!=null&&near(v2.x,v2.want,0.005)&&Math.abs(v2.x-v1.x)>50,"V2 after a pan the line moved with its candle and is still on it (0.00 px)",[v1.x,v2]);
    await page.keyboard.down("Alt");await page.keyboard.press("KeyR");await page.keyboard.up("Alt");await B.sleep(600);
    const v3=await page.evaluate(()=>{const t=Object.values(mdProbe().MDX.ci2.vlock())[0],ln=document.querySelector(".mdov .mdvl line"),G=drwGeo(DRW.hosts.ex);return{x:ln&&+ln.getAttribute("x1"),want:G.X(t)}});ok(v3.x==null||near(v3.x,v3.want,0.005),"V3 after Option+R (reset view) still on its candle (or out of view)",v3);
    await rclick(above);const it4=await items();ok(it4.includes("Unlock vertical cursor line"),"V4 locked: the item reads 'Unlock vertical cursor line'");await clickRow("Unlock");await B.sleep(200);ok(!(await page.evaluate(()=>!!document.querySelector(".mdov .mdvl"))),"V5 unlocked: line gone");
    /* T table view */
    await rclick(above);await clickRow("Table view");await B.sleep(300);
    const tv=await page.evaluate(()=>{const r=EX.chart.timeScale().getVisibleLogicalRange(),n=EX.bars.length,lo=Math.max(0,Math.ceil(r.from)),hi=Math.min(n-1,Math.floor(r.to));const d=document.querySelector(".mddlg .mdtv"),rows=[...document.querySelectorAll(".mddlg .mdtw .mdtr")].map(x=>[...x.children].map(c=>c.textContent));return{N:+d.dataset.n,want:hi-lo+1,inPage:rows.length,first:rows[0],bar:EX.bars[hi],fmt:exPxFmt(EX.bars[hi].close),time:exCrossTime(EX.bars[hi].time)}});
    ok(tv.N===tv.want&&tv.inPage>0&&tv.inPage<=60&&tv.first[4]===tv.fmt&&tv.first[0]===tv.time,"T1 table view: as many rows as visible candles, newest first, <= 60 in the page",tv);await shot("table-view.png");
    await page.evaluate(()=>{document.querySelector(".mddlg .mdts").scrollTop=24*30});await B.sleep(200);const sc=await page.evaluate(()=>document.querySelectorAll(".mddlg .mdtw .mdtr").length);ok(sc>0&&sc<=60,"T2 scrolling keeps the window small",sc);
    await page.keyboard.press("Escape");await B.sleep(100);
    /* object tree */
    await rclick(above);await clickRow("Object tree");await B.sleep(500);
    const ot=await page.evaluate(()=>({tab:S.exRTab,rows:document.querySelectorAll("#exDrwL ul:not(.mdalu) li").length,btns:document.querySelectorAll('#exDrwL [data-mdot^="hid"]').length,al:document.querySelectorAll("#exDrwL .mdalu li").length}));
    ok(ot.tab==="drw"&&ot.rows>20&&ot.btns===ot.rows&&ot.al===1,"R5 Object tree: Drawings tab, a row per drawing with show/hide, and the Alerts group",ot);await shot("object-tree.png");
    const hid=await page.evaluate(()=>{const b=document.querySelector('#exDrwL [data-mdot^="hid"]'),id=b.dataset.mdot.split(":")[1];b.click();return id});await B.sleep(300);
    ok(await page.evaluate(id=>DK.drw[id].hid===true&&!!document.querySelector("#exDrwL .mdhid")&&!document.querySelector('svg.drw [data-did="'+id+'"]'),hid),"R6 hide: drawing gone from the chart, still listed, dimmed");
    await page.keyboard.down("Meta");await page.keyboard.press("KeyZ");await page.keyboard.up("Meta");await B.sleep(300);ok(await page.evaluate(id=>!DK.drw[id].hid&&!!document.querySelector('svg.drw [data-did="'+id+'"]'),hid),"R7 \u2318Z shows it again");
    /* Settings */
    await rclick(above);await clickRow("Settings");await B.sleep(400);ok(await page.evaluate(()=>S.exRTab==="lay"&&!!document.querySelector(".exlayt")),"R8 Settings\u2026 opens the Layers tab (the chart's settings)");
    /* Remove indicators + undo */
    await rclick(above);await clickRow("Remove 2");await B.sleep(400);const e1=await page.evaluate(()=>[mdProbe().MDX.ci2.EXLAY.ict,mdProbe().MDX.ci2.EXLAY.zones]);
    ok(e1[0]===false&&e1[1]===false,"R9 Remove 2 indicators",e1);await rclick(above);ok(!(await items()).some(x=>/^Remove/.test(x)),"R10 the item is gone once none are on");await page.keyboard.press("Escape");
    await page.keyboard.down("Meta");await page.keyboard.press("KeyZ");await page.keyboard.up("Meta");await B.sleep(400);const e2=await page.evaluate(()=>[mdProbe().MDX.ci2.EXLAY.ict,mdProbe().MDX.ci2.EXLAY.zones]);ok(e2[0]===true&&e2[1]===true,"R11 \u2318Z restores both",e2);
    /* templates */
    await rclick(above);await page.evaluate(()=>{});const tp=await row("Chart template");await page.mouse.move(tp.x,tp.y);await B.sleep(300);await shot("template-submenu.png");await clickRow("Save chart template");await B.sleep(200);
    await page.type('.mddlg [data-mdf="name"]',"Clean");await shot("template-save.png");await page.keyboard.press("Enter");await B.sleep(300);
    ok(await page.evaluate(()=>!!mdProbe().MDX.ci2.CHS.chartTpl&&!!mdProbe().MDX.ci2.CHS.chartTpl.Clean),"R12 template saved");
    await page.evaluate(()=>{const L=mdProbe().MDX.ci2.EXLAY;L.ict=false;L.zones=false});
    await rclick(above);const tp2=await row("Chart template");await page.mouse.move(tp2.x,tp2.y);await B.sleep(300);ok((await items()).join("|")==="Save chart template\u2026|Clean","R13 the template is listed",await items());await clickRow("Clean");await B.sleep(500);
    ok(await page.evaluate(()=>mdProbe().MDX.ci2.EXLAY.ict===true&&mdProbe().MDX.ci2.EXLAY.zones===true),"R14 click loads it (layers back)");
    /* perf sanity: the menu opens fast */
    const t0=await page.evaluate(()=>{const t=performance.now();const e=new MouseEvent("contextmenu",{bubbles:true,cancelable:true,clientX:500,clientY:300,button:2});(document.querySelector(".exch")).dispatchEvent(e);return performance.now()-t});
    ok(t0<60,"P1 the menu opens in "+t0.toFixed(1)+" ms (< 60)",t0);await page.keyboard.press("Escape");
    ok(net.length===net0,"N1 no request at all during the whole session (no order, no broker, no network)",net.slice(net0));
    ok(errs.length===0,"E1 no page errors or console errors",errs);
  }finally{await br.close()}
  console.log("ci2_browser: "+(f?"FAIL":"PASS")+" ("+(n-f)+"/"+n+")");process.exit(f?1:0)})().catch(e=>{console.error("CRASH",e&&e.stack||e);process.exit(1)});

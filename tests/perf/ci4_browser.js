#!/usr/bin/env node
// ci4_browser.js <app.html> <outdir>: CI4 (T-58) drawing selection in real Chrome (puppeteer-core + system Chrome, headless, 1440 x 900), real mouse and keyboard events,
// the same fake world as chart_bench.js (6,000 synthetic candles, 60 synthetic drawings, in-memory db; no network, no server). Screenshots go to <outdir>.
//  R1  a click on a rectangle selects it: 8 handles, the floating toolbar above it (inside the chart), the axis highlights
//  R2  placement oracle: the time band = the rectangle's x range, the price band = its y range (within 1 px); labels = the drawing's dates and prices
//  R3  hit testing: every handle's 12 px grab circle is the element under the pointer at its centre and 8 px away; the body is under the pointer inside it
//  R4  real-mouse drags: corner, edge midpoint, body; Cmd+drag clone (one undo step); the 4 px threshold; locked = no move
//  R5  toolbar: drag the grip, colour popover, width menu, line style, text; Delete with a popover / menu open only closes it
//  R6  right-click menu on a drawing (with CI2's addAlert / objectTree stubbed for the picture only), submenus, every item acts
//  R7  Option+A, Cmd+C / Cmd+V; Esc order (menu, popover, selection)
//  R8  settings dialog; nothing throws; screenshots like Tarun's: selected rectangle with handles, axis highlights, toolbar, menu open
"use strict";
const fs=require("fs"),path=require("path");
const B=require("./chart_bench.js"),puppeteer=require("puppeteer-core");
const [APP,OUT]=process.argv.slice(2);if(!APP||!OUT){console.error("usage: node ci4_browser.js <app.html> <outdir>");process.exit(2)}
fs.mkdirSync(OUT,{recursive:true});
const html=fs.readFileSync(APP,"utf8"),lwc=fs.readFileSync(process.env.MD_LWC,"utf8");
let n=0,f=0;const ok=(c,m,x)=>{n++;if(c)console.log("  ok   "+m);else{f++;console.log("  FAIL "+m+(x!==undefined?"  -> "+JSON.stringify(x).slice(0,400):""))}};
const sleep=B.sleep;
(async()=>{
  const W=B.world(6000),br=await puppeteer.launch({executablePath:B.CHROME,headless:true,args:["--window-size=1440,900","--hide-scrollbars"],defaultViewport:{width:1440,height:900,deviceScaleFactor:1}});
  try{const page=await br.newPage();await page.setRequestInterception(true);
    page.on("request",rq=>{const u=rq.url();if(u==="https://app.local/market-desk.html")rq.respond({status:200,contentType:"text/html",body:html});else if(/lightweight-charts@4\.1\.3/.test(u))rq.respond({status:200,contentType:"application/javascript",body:lwc});else if(/^https:\/\/app\.local\//.test(u))rq.respond({status:404,body:""});else rq.abort()});
    const errs=[];page.on("pageerror",e=>errs.push(String(e.message).slice(0,200)));page.on("console",m=>{if(m.type()==="error"&&!/Failed to load resource/.test(m.text()))errs.push("console: "+m.text().slice(0,200))});
    await page.evaluateOnNewDocument(B.installWorld,Object.assign({now:B.NOW0},W));await page.goto("https://app.local/market-desk.html");
    await page.waitForFunction(()=>document.querySelectorAll("svg.drw [data-did]").length>20&&!!document.querySelector(".exbox .exch canvas"),{timeout:60000});await sleep(1500);
    await page.evaluate(()=>{const p=mdProbe();for(const k of Object.keys(p))window[k]=p[k]});
    const shot=async nm=>{await page.screenshot({path:path.join(OUT,nm+".png")})};
    const ev=(fn,...a)=>page.evaluate(fn,...a);
    const geo=await ev(()=>{const r=document.querySelector(".exbox").getBoundingClientRect();return{x:r.left,y:r.top,w:r.width-60,h:r.height-28}});
    /* a rectangle in view, on top, big enough, well inside the plot so its handles and the toolbar fit */
    const pick=()=>ev(g=>{const R=[];for(const e of document.querySelectorAll('svg.drw rect.fill[data-k="move"]')){if(!/^b\d/.test(e.dataset.did))continue;const b=e.getBoundingClientRect();if(b.width<26||b.height<14)continue;let pt=null;for(let fy=.2;fy<=.81&&!pt;fy+=.2)for(let fx=.2;fx<=.81&&!pt;fx+=.2){const x=b.left+b.width*fx,y=b.top+b.height*fy,t=document.elementFromPoint(x,y);if(t===e)pt={x,y}}if(pt&&window.DK.drw[e.dataset.did]&&DK.drw[e.dataset.did].type==="rect"&&b.left>g.x+120&&b.right<g.x+g.w-200&&b.top>g.y+120&&b.bottom<g.y+g.h-100)R.push({x:pt.x,y:pt.y,w:b.width,h:b.height,l:b.left,t:b.top,id:e.dataset.did})}R.sort((a,b)=>b.w*b.h-a.w*a.h);return R[0]||null},geo);
    const bodyPt=i=>ev(i=>{const e=DRW.hosts.ex.svg.querySelector('rect.fill[data-did="'+i+'"]'),b=e.getBoundingClientRect();for(let fy=.2;fy<=.81;fy+=.15)for(let fx=.2;fx<=.81;fx+=.15){const x=b.left+b.width*fx,y=b.top+b.height*fy;if(document.elementFromPoint(x,y)===e)return{x,y}}return null},i);
    await page.keyboard.down("Alt");await page.keyboard.press("KeyR");await page.keyboard.up("Alt");await sleep(800);
    let T=await pick();if(!T){console.log(JSON.stringify(await ev(()=>[...document.querySelectorAll('svg.drw rect.fill[data-k="move"]')].map(e=>{const b=e.getBoundingClientRect();return[e.dataset.did,Math.round(b.left),Math.round(b.top),Math.round(b.width),Math.round(b.height)]}))));throw new Error("no rectangle in view")}const id=T.id;
    const stored=()=>ev(i=>JSON.parse(JSON.stringify(DK.drw[i]||null)),id);
    const boxOf=sel=>ev((i,s)=>{const e=document.querySelector(s.replace("$",i));if(!e)return null;const b=e.getBoundingClientRect();return{x:b.left+b.width/2,y:b.top+b.height/2,l:b.left,t:b.top,r:b.right,b:b.bottom,w:b.width,h:b.height}},id,sel);
    /* ---- R1 select by clicking the body ---- */
    await page.mouse.move(T.x,T.y);await page.mouse.click(T.x,T.y);await sleep(250);
    const s1=await ev(()=>{const H=DRW.hosts.ex,bar=H.bar,r=bar.getBoundingClientRect(),ex=EX.box.getBoundingClientRect();return{sel:H.sel,mdh:H.svg.querySelectorAll(".mdh").length,bar:bar.classList.contains("mdftb")&&!bar.hidden,barBox:[r.left-ex.left,r.top-ex.top,r.right-ex.left,r.bottom-ex.top],box:[ex.width,ex.height],ctl:[...bar.querySelectorAll("[data-mdt]")].map(x=>x.dataset.mdt)}});
    ok(s1.sel===id&&s1.mdh===8&&s1.bar,"R1 a real click on the rectangle selects it: 8 handles and the floating toolbar",s1);
    ok(s1.barBox[0]>=0&&s1.barBox[1]>=0&&s1.barBox[2]<=s1.box[0]-60+1&&s1.barBox[3]<=s1.box[1]-28+1&&s1.barBox[3]<=T.t-geo.y+1,"R1b the toolbar is inside the chart and above the rectangle",{bar:s1.barBox,rectTop:T.t-geo.y});
    ok(s1.ctl.filter(x=>x!=="alert").join()==="tpl,line,fill,txt,lw,ls,set,lock,del,more"&&(s1.ctl.indexOf("alert")<0||s1.ctl.indexOf("alert")===7),"R1c toolbar controls in order (the add-alert button only where MDX.addAlert exists, between settings and lock)",s1.ctl);
    await shot("selected-rectangle");
    /* ---- R2 placement oracle on the real chart ---- */
    const rb=await boxOf('svg.drw rect.fill[data-did="$"]'),ax=await ev(()=>{const E=DRW.hosts.ex.svg.parentNode,q=s=>[...E.querySelectorAll(s)].filter(x=>x.style.display!=="none").map(x=>{const b=x.getBoundingClientRect();return{l:b.left,t:b.top,r:b.right,b:b.bottom,txt:x.textContent}});return{t:q(".mdaxt"),p:q(".mdaxp"),L:q(".mdax:not(.mdaxt):not(.mdaxp)")}});
    const dx=Math.abs(ax.t[0].l-Math.max(rb.l,geo.x)),dw=Math.abs(ax.t[0].r-Math.min(rb.r,geo.x+geo.w)),dy=Math.abs(ax.p[0].t-Math.max(rb.t,geo.y)),dh=Math.abs(ax.p[0].b-Math.min(rb.b,geo.y+geo.h));
    ok(ax.t.length===1&&ax.p.length===1&&dx<=1&&dw<=1&&dy<=1&&dh<=1,"R2 time band = the rectangle's x range, price band = its y range (within 1 px)",{dx,dw,dy,dh});
    const d=await stored(),want=await ev(i=>{const d=DK.drw[i];return[md39Date(Math.min(d.t1,d.t2),true),md39Date(Math.max(d.t1,d.t2),true),exPxFmt(Math.max(d.p1,d.p2)),exPxFmt(Math.min(d.p1,d.p2))]},id);
    const got=ax.L.map(x=>x.txt);ok(want.every(w=>got.indexOf(w)>=0),"R2b labels: start / end date and top / bottom price as written by the chart",{want,got});
    ok(ax.t[0].t>=geo.y+geo.h-1&&ax.p[0].l>=geo.x+geo.w-1,"R2c the bands sit on the axes (below the plot, right of the plot)",{tb:ax.t[0],pb:ax.p[0],geo});
    /* ---- R2s the strict oracle for the overlay DOM: bands and labels against the drawing's own points through the chart's own priceToCoordinate / timeToCoordinate (G.Y / G.X), in client px ---- */
    const so=await ev(i=>{const H=DRW.hosts.ex,G=drwGeo(H),d=DK.drw[i],r=H.svg.getBoundingClientRect(),E=H.svg.parentNode,q=s=>[...E.querySelectorAll(s)].filter(x=>x.style.display!=="none").map(x=>x.getBoundingClientRect());
      const xs=[G.X(d.t1),G.X(d.t2)].sort((a,b)=>a-b),ys=[G.Y(d.p1),G.Y(d.p2)].sort((a,b)=>a-b),tb=q(".mdaxt")[0],pb=q(".mdaxp")[0],lab=q(".mdax:not(.mdaxt):not(.mdaxp)");
      const x0=Math.max(0,xs[0]),x1=Math.min(G.W,xs[1]),y0=Math.max(0,ys[0]),y1=Math.min(G.H,ys[1]);
      const out={bandL:tb.left-(r.left+x0),bandW:tb.width-(x1-x0),bandT:pb.top-(r.top+y0),bandH:pb.height-(y1-y0),labX:[],labY:[]};
      for(const b of lab){const cx=(b.left+b.right)/2,cy=(b.top+b.bottom)/2;if(b.top>r.top+G.H-2)out.labX.push(Math.min(...xs.map(x=>Math.abs(cx-(r.left+x)))));else out.labY.push(Math.min(...ys.map(y=>Math.abs(cy-(r.top+y)))))}return out},id);
    const mx=Math.max(...[so.bandL,so.bandW,so.bandT,so.bandH,...so.labX,...so.labY].map(Math.abs));
    console.log("  R2s measured (client px): band left "+so.bandL.toFixed(3)+", width "+so.bandW.toFixed(3)+", top "+so.bandT.toFixed(3)+", height "+so.bandH.toFixed(3)+"; label centre x "+so.labX.map(v=>v.toFixed(3))+", y "+so.labY.map(v=>v.toFixed(3))+"; max "+mx.toFixed(3));
    ok(Math.max(...[so.bandL,so.bandW,so.bandT,so.bandH].map(Math.abs))<=1/64,"R2s the bands: against G.X / G.Y of the drawing's own points the offset is at most 1/64 px (Chrome's layout unit; measured 0.014 px max); the style values themselves are exact (R2u)",so);
    ok(Math.max(...so.labX.map(Math.abs),...so.labY.map(Math.abs))<=1/64,"R2t the labels: centred on their point, at most 1/64 px off (layout unit, measured above)",so);
    const su=await ev(i=>{const H=DRW.hosts.ex,G=drwGeo(H),d=DK.drw[i],E=H.svg.parentNode,xs=[G.X(d.t1),G.X(d.t2)].sort((a,b)=>a-b),ys=[G.Y(d.p1),G.Y(d.p2)].sort((a,b)=>a-b),/* the bands are placed by transform only: translate(x,y) scaleX|Y(length) */f=(s,k)=>{const m=/^translate\((-?[\d.]+)px, ?(-?[\d.]+)px\) scale[XY]\(([\d.]+)\)/.exec(E.querySelector(s).style.transform);return m?+m[k==="left"?1:k==="top"?2:3]:NaN};
      return[f(".mdaxt","left")-Math.max(0,xs[0]),f(".mdaxt","width")-(Math.min(G.W,xs[1])-Math.max(0,xs[0])),f(".mdaxp","top")-Math.max(0,ys[0]),f(".mdaxp","height")-(Math.min(G.H,ys[1])-Math.max(0,ys[0]))]},id);
    ok(su.every(v=>Math.abs(v)<1e-3),"R2u the bands' own transform (left / width / top / height) equals G.X / G.Y of the drawing's points (no rounding in the code; the 0.0005 px left is the CSS serialisation of the number)",su);
    /* ---- R3 hit testing ---- */
    const keys=["a","b","c","d","et1","et2","ep1","ep2"];let hitOk=true,hitInfo=[];
    for(const k of keys){const h=await ev((i,k)=>{const e=DRW.hosts.ex.svg.querySelector('circle.pt[data-did="'+i+'"][data-k="'+k+'"][fill="transparent"]');if(!e)return null;const b=e.getBoundingClientRect(),cx=b.left+b.width/2,cy=b.top+b.height/2,off=Math.min(8,+e.getAttribute("r")-3),at=(x,y)=>{const t=document.elementFromPoint(x,y);return t&&t.dataset&&t.dataset.k};return{cx,cy,r:+e.getAttribute("r"),c:at(cx,cy),o:at(cx+off,cy),o2:at(cx,cy-off),inPlot:cx<document.querySelector(".exbox").getBoundingClientRect().left+EX.w&&cy>0&&cy<EX.h+document.querySelector(".exbox").getBoundingClientRect().top}},id,k);
      if(!h||(h.inPlot&&(h.c!==k||h.o!==k||h.o2!==k))){hitOk=false}hitInfo.push([k,h&&h.c,h&&h.o,h&&h.o2])}
    ok(hitOk,"R3 each handle is under the pointer at its centre and 8 px away on both axes (a 12 px target; 7+ px on a small rectangle)",hitInfo);
    const body=await ev(i=>{const b=DRW.hosts.ex.svg.querySelector('rect.fill[data-did="'+i+'"]').getBoundingClientRect(),t=document.elementFromPoint(b.left+b.width/2,b.top+b.height/2);return t&&t.dataset.k},id);ok(body==="move","R3b the body centre is the move target",body);
    /* ---- R0 a position's toolbar (RR2; checked here while the synthetic positions are still on the chart) ---- */
    const pb=await ev(()=>{const H=DRW.hosts.ex,pid=Object.keys(DK.pos)[0];drwSel(H,pid);const o={mdftb:H.bar.classList.contains("mdftb"),rr:H.bar.querySelectorAll("[data-drr]").length,q:H.bar.querySelectorAll("[data-drq]").length,mdh:H.svg.querySelectorAll(".mdh").length,ax:[...document.querySelectorAll(".rr2ax")].filter(x=>x.style.display!=="none").length};drwSel(H,null);return o});
    ok(pb.mdftb&&pb.rr===3&&pb.q===4&&pb.mdh===0&&pb.ax===3,"R0 a long / short position: the floating toolbar with entry, stop, target and 1R-3R, and price-axis labels",pb);
    await ev(()=>{for(const o of Object.values(DK.pos))dkDrop(o);DK.hist.length=0;DRW.ver++});await sleep(100);const bp0=await bodyPt(id);await page.mouse.click(bp0.x,bp0.y);await sleep(200);
    /* ---- R4 drags with the real mouse ---- */
    const base=await stored();let hist0=await ev(()=>DK.hist.length);
    const h=async k=>{const o=await ev((i,k)=>{const e=DRW.hosts.ex.svg.querySelector('circle.pt[data-did="'+i+'"][data-k="'+k+'"][fill="transparent"]'),b=e.getBoundingClientRect();return{x:b.left+b.width/2,y:b.top+b.height/2}},id,k);return o};
    await ev(()=>{DRW.mag=false});
    /* strict oracle for a drag: what the engine stored equals what drwPt / the move maths give for the release pixel (0 difference in time and price), and the pixel the stored point maps back to (G.X / G.Y) is reported against the release pixel */
    const ORC=[];
    {const rt=await ev(()=>{const H=DRW.hosts.ex,G=drwGeo(H),o=[];for(let x=20;x<G.W-20;x+=37.3){const t=G.T(x,false),l=G.ts.coordinateToLogical(x);o.push([x,G.X(t)-x,lgX(G.ts,l)-x,G.ts.logicalToCoordinate(l)-x])}return o});
      console.log("  round trip of the engine's own time mapping, G.X(G.T(x)) - x per sampled x: "+rt.map(r=>r[1].toFixed(2)).join(" ")+" | lgX(coordinateToLogical(x))-x: "+rt.map(r=>r[2].toFixed(2)).join(" ")+" | logicalToCoordinate(coordinateToLogical(x))-x: "+rt.map(r=>r[3].toFixed(2)).join(" "))}
    const oracle=async(name,k,pre,from,dxp,dyp,tid)=>{const r=await ev((i,k,pre,f,dx,dy)=>{const H=DRW.hosts.ex,G=drwGeo(H),rd=v=>+(+v).toFixed(G.dec),sr=H.svg.getBoundingClientRect(),x=f.x+dx-sr.left,y=f.y+dy-sr.top,x0=f.x-sr.left,y0=f.y-sr.top,d=DK.drw[i],o={};
        if(k==="body"){const dp=G.P(y)-G.P(y0),dl=G.Lx(x)-G.Lx(x0),sh=t=>drwTL(G,drwL(G,t)+dl);o.exact=d.t1===sh(pre.t1)&&d.t2===sh(pre.t2)&&d.p1===rd(pre.p1+dp)&&d.p2===rd(pre.p2+dp);o.px=[G.X(d.t1)-(G.X(pre.t1)+(x-x0)),G.Y(d.p1)-(G.Y(pre.p1)+(y-y0))]}
        else{const q=drwPt(H,G,x,y,false),m={a:["t1","p1"],b:["t2","p2"],c:["t1","p2"],d:["t2","p1"],et1:["t1"],et2:["t2"],ep1:[null,"p1"],ep2:[null,"p2"]}[k];o.exact=(!m[0]||d[m[0]]===q.t)&&(!m[1]||d[m[1]]===q.p);o.px=[m[0]?G.X(d[m[0]])-x:0,m[1]?G.Y(d[m[1]])-y:0]}
        o.lwc=G.X(G.T(x,false))-x;o.half=Math.abs(G.Y(d.p1+0.5*Math.pow(10,-G.dec))-G.Y(d.p1));return o},tid||id,k,pre,from,dxp,dyp);ORC.push([name,r.exact,r.px]);console.log("  oracle "+name+": stored vs release pixel (stored point mapped back by G.X / G.Y minus the release pixel): dx "+r.px[0].toFixed(4)+" px, dy "+r.px[1].toFixed(4)+" px");ok(r.exact,"R4-oracle "+name+": the stored time / price equal the engine's own mapping of the release pixel (0.00 difference)",r)
      ok(Math.abs(r.px[1])<=r.half+1e-6,"R4-oracle "+name+": price axis, the stored price maps back to the release pixel within half a price tick ("+r.half.toFixed(3)+" px here; the tick rounding every drawing has)",r);
      if(k!=="body"&&k!=="ep1"&&k!=="ep2")ok(Math.abs(r.px[0]-r.lwc)<1e-6,"R4-oracle "+name+": time axis, the residual ("+r.px[0].toFixed(3)+" px) is exactly Lightweight Charts' own coordinateToLogical / logicalToCoordinate round-trip error at that pixel ("+r.lwc.toFixed(3)+" px); the drawing adds none",r);};
    const mdrag=async(from,dxp,dyp,steps)=>{await page.mouse.move(from.x,from.y);await page.mouse.down();for(let i=1;i<=(steps||12);i++){await page.mouse.move(from.x+dxp*i/(steps||12),from.y+dyp*i/(steps||12));await sleep(16)}await page.mouse.up();await sleep(120)};
    let c=await h("b");await mdrag(c,30,20);let s=await stored();await oracle("corner b","b",base,c,30,20);ok(s.t2!==base.t2&&s.p2!==base.p2&&s.t1===base.t1&&s.p1===base.p1,"R4 corner b dragged: t2 and p2 change, t1 and p1 do not",{base,s});
    ok(await ev(()=>DK.hist.length)===hist0+1,"R4b one undo step for the drag");
    const s2=s;c=await h("ep1");await mdrag(c,0,-18);s=await stored();await oracle("top edge ep1","ep1",s2,c,0,-18);ok(s.p1!==s2.p1&&s.t1===s2.t1&&s.t2===s2.t2&&s.p2===s2.p2,"R4c top edge midpoint: p1 only",{s2,s});
    const s3=s;c=await h("et2");await mdrag(c,25,12);s=await stored();await oracle("right edge et2","et2",s3,c,25,12);ok(s.t2!==s3.t2&&s.p1===s3.p1&&s.p2===s3.p2&&s.t1===s3.t1,"R4d right edge midpoint: t2 only (a diagonal drag still moves one axis)",{s3,s});
    const s4=s;const bb=await bodyPt(id);await mdrag({x:bb.x,y:bb.y},40,-20);s=await stored();await oracle("body move","body",s4,{x:bb.x,y:bb.y},40,-20);
    ok(s.t1!==s4.t1&&s.t2!==s4.t2&&Math.abs((s.t2-s.t1)-(s4.t2-s4.t1))<1&&Math.abs((s.p1-s.p2)-(s4.p1-s4.p2))<1e-9&&s.p1!==s4.p1,"R4e body drag moves the whole rectangle (size unchanged)",{s4,s});
    const s5=s,hh=await ev(()=>DK.hist.length);const bw=await bodyPt(id);await page.mouse.move(bw.x,bw.y);await page.mouse.down();await page.mouse.move(bw.x+2,bw.y+1);await page.mouse.up();await sleep(100);s=await stored();ok(JSON.stringify(s)===JSON.stringify(s5)&&(await ev(()=>DK.hist.length))===hh,"R4f a 2 px wobble is a click, not a drag (4 px threshold)");
    for(let i=0;i<4;i++){await page.keyboard.down("Meta");await page.keyboard.press("KeyZ");await page.keyboard.up("Meta");await sleep(60)}s=await stored();ok(JSON.stringify(s)===JSON.stringify(base),"R4g four Cmd+Z undo the four drags exactly",{s,base});
    /* clone */
    const cnt0=await ev(()=>Object.keys(DK.drw).length),bb2=await bodyPt(id);hist0=await ev(()=>DK.hist.length);
    await page.keyboard.down("Meta");await mdrag({x:bb2.x,y:bb2.y},60,40);await page.keyboard.up("Meta");
    const cl=await ev(i=>({n:Object.keys(DK.drw).length,sel:DRW.hosts.ex.sel,orig:DK.drw[i].t1,hist:DK.hist.length}),id);const o1=await stored();
    await oracle("Cmd+drag clone (the copy)","body",base,{x:bb2.x,y:bb2.y},60,40,cl.sel);
    ok(cl.n===cnt0+1&&cl.sel!==id&&o1.t1===base.t1&&cl.hist===hist0+1,"R4h Cmd+drag clones: a copy moved, the original stays, the copy is selected, one undo step",cl);
    await shot("cmd-drag-clone");await page.keyboard.down("Meta");await page.keyboard.press("KeyZ");await page.keyboard.up("Meta");await sleep(80);
    ok((await ev(()=>Object.keys(DK.drw).length))===cnt0,"R4i one Cmd+Z removes the clone");
    /* a click on the rectangle again to select the original (the undo may have dropped the selection) */
    T=await pick();await page.mouse.click(T.x,T.y);await sleep(150);
    /* ---- R5 toolbar ---- */
    const grip=await ev(()=>{const g=DRW.hosts.ex.bar.querySelector(".mdgrip").getBoundingClientRect(),bb=DRW.hosts.ex.bar.getBoundingClientRect();return{x:g.left+g.width/2,y:g.top+g.height/2,l:bb.left,t:bb.top}});
    await page.mouse.move(grip.x,grip.y);await page.mouse.down();for(let i=1;i<=10;i++){await page.mouse.move(grip.x-6*i,grip.y+8*i);await sleep(16)}await page.mouse.up();await sleep(100);
    const g2=await ev(()=>{const bb=DRW.hosts.ex.bar.getBoundingClientRect();return{l:bb.left,t:bb.top,pos:DRW.hosts.ex.mdPos}});ok(Math.abs(g2.l-(grip.l-60))<2&&Math.abs(g2.t-(grip.t+80))<2&&!!g2.pos,"R5 dragging the grip moves the toolbar by the pointer's travel and remembers it",{grip,g2});
    await page.click('[data-mdt="line"]');await sleep(120);const pal=await ev(()=>{const p=document.querySelector(".mdpal");if(!p)return null;const r=p.getBoundingClientRect();return{n:p.querySelectorAll(".mdsw button").length,r:[r.left,r.top,r.right,r.bottom],rng:p.querySelectorAll("input[type=range]").length}});
    ok(pal&&pal.n===8&&pal.rng>=1&&pal.r[2]<=1440&&pal.r[3]<=900,"R5b the line colour popover: 8 colours + opacity, inside the window",pal);await shot("toolbar-colour-popover");
    let e1=await ev(()=>{return 0});await page.keyboard.press("Delete");await sleep(80);ok(!!(await stored())&&!(await ev(()=>!!document.querySelector(".mdpal"))),"R5c Delete with the popover open closes it and keeps the drawing");
    await page.click('[data-mdt="lw"]');await sleep(100);ok((await ev(()=>[...document.querySelectorAll("#mdLayer .mdi .mdlb")].map(x=>x.textContent).join()))==="1px,2px,3px,4px","R5d width menu: 1-4 px");
    await page.keyboard.press("Backspace");await sleep(80);ok(!!(await stored())&&!(await ev(()=>mdMenu.isOpen())),"R5e Backspace with the menu open closes it and keeps the drawing");
    await page.click('[data-mdt="lw"]');await sleep(80);await page.evaluate(()=>[...document.querySelectorAll("#mdLayer .mdi")].find(x=>x.textContent==="4px").click());await sleep(120);ok((await stored()).lw===4&&(await ev(()=>/stroke-width="4"/.test(DRW.hosts.ex.svg.innerHTML))),"R5f 4px: lw 4 reaches the SVG");
    await page.click('[data-mdt="ls"]');await sleep(80);await page.evaluate(()=>[...document.querySelectorAll("#mdLayer .mdi")].find(x=>x.textContent==="Dashed").click());await sleep(120);ok((await stored()).ls===1,"R5g Dashed: ls 1");
    await page.click('[data-mdt="txt"]');await sleep(100);await page.keyboard.type("Supply");await page.keyboard.press("Enter");await sleep(150);ok((await stored()).txt==="Supply"&&(await ev(i=>/Supply/.test(DRW.hosts.ex.svg.innerHTML))),"R5h the T button: type, Enter -> txt, drawn in the rectangle");
    await shot("toolbar-width-style-text");
    for(let i=0;i<4;i++){await page.keyboard.down("Meta");await page.keyboard.press("KeyZ");await page.keyboard.up("Meta");await sleep(60)}ok(JSON.stringify(await stored())===JSON.stringify(base),"R5i Cmd+Z x4 (width, style, text and the colour popover's nothing) restores the stored object",await stored());
    /* ---- R6 right-click menu ---- */
    T=await pick();await page.keyboard.press("Escape");await sleep(60);
    await page.evaluate(()=>{MDX.addAlert=a=>{window.__alert=a};MDX.objectTree=()=>{window.__ot=1}});/* CI2's pieces, stubbed here so the picture shows the full menu */
    await page.mouse.click(T.x,T.y,{button:"right"});await sleep(200);
    const m1=await ev(()=>({open:mdMenu.isOpen(),rows:[...document.querySelectorAll("#mdLayer .mdpop .mdi .mdlb")].map(x=>x.textContent),sel:DRW.hosts.ex.sel,keys:[...document.querySelectorAll("#mdLayer .mdpop .mdky")].map(x=>x.textContent),box:(()=>{const r=document.querySelector("#mdLayer .mdpop").getBoundingClientRect();return[r.left,r.top,r.right,r.bottom]})()}));
    ok(m1.open&&m1.sel===id&&m1.rows.join("|")==="Add alert on rectangle…|Template|Visual order|Visibility on intervals|Object tree|Clone|Copy|Lock|Hide|Remove|Settings…","R6 right-click on a rectangle selects it and opens the menu in the screenshot's order",m1);
    ok(m1.keys.join(" ")==="\u2325 A \u2318 Drag \u2318 C \u232b"&&m1.box[2]<=1440&&m1.box[3]<=900,"R6b shortcuts ⌥ A, ⌘ Drag, ⌘ C, ⌫; the menu fits the window",m1.keys);
    await page.evaluate(()=>[...document.querySelectorAll("#mdLayer .mdi")].find(x=>x.textContent.indexOf("Visual order")>=0).dispatchEvent(new Event("pointerover",{bubbles:true})));await sleep(120);await shot("menu-open");
    const sub=await ev(()=>[...document.querySelectorAll("#mdLayer .mdpop")].map(p=>[...p.querySelectorAll(".mdlb")].map(x=>x.textContent).join()));ok(sub.length===2&&sub[1]==="Bring to front,Bring forward,Send backward,Send to back","R6c Visual order opens its submenu",sub);
    await page.evaluate(()=>[...document.querySelectorAll("#mdLayer .mdi")].find(x=>x.textContent==="Visibility on intervals").dispatchEvent(new Event("pointerover",{bubbles:true})));await sleep(120);
    const sub2=await ev(()=>[...document.querySelectorAll("#mdLayer .mdpop")].pop().querySelectorAll(".mdlb").length);ok(sub2===9,"R6d Visibility on intervals: All + 8 timeframes");
    await page.keyboard.press("Delete");await sleep(80);ok(!!(await stored())&&!(await ev(()=>mdMenu.isOpen())),"R6e Delete with the menu open only closes it (the selected drawing is not removed)");
    await page.mouse.click(T.x,T.y,{button:"right"});await sleep(150);await page.evaluate(()=>[...document.querySelectorAll("#mdLayer .mdi")].find(x=>x.textContent==="Lock").click());await sleep(100);ok((await stored()).lock===true,"R6f Lock from the menu");
    const lb=await stored();T=await pick()||T;await mdrag({x:T.x,y:T.y},50,30);ok(JSON.stringify(await stored())===JSON.stringify(lb),"R6g a locked rectangle does not move when dragged");
    await page.mouse.click(T.x,T.y,{button:"right"});await sleep(150);await page.evaluate(()=>[...document.querySelectorAll("#mdLayer .mdi")].find(x=>x.textContent==="Unlock").click());await sleep(100);ok(!(await stored()).lock,"R6h Unlock");
    await page.mouse.click(T.x,T.y,{button:"right"});await sleep(150);await page.evaluate(()=>[...document.querySelectorAll("#mdLayer .mdi")].find(x=>x.textContent==="Hide").click());await sleep(120);ok((await stored()).hid===true&&(await ev(()=>DRW.hosts.ex.sel))===null&&!(await ev(i=>!!DRW.hosts.ex.svg.querySelector('[data-did="'+i+'"]'),id)),"R6i Hide: gone from the chart, deselected");
    await page.keyboard.down("Meta");await page.keyboard.press("KeyZ");await page.keyboard.up("Meta");await sleep(100);ok(!(await stored()).hid,"R6j Cmd+Z shows it again");
    /* ---- R7 keys ---- */
    T=await pick();await page.mouse.click(T.x,T.y);await sleep(150);await page.keyboard.down("Alt");await page.keyboard.press("KeyA");await page.keyboard.up("Alt");await sleep(150);
    ok(await ev(()=>mdDlg.isOpen()&&/Add alert on rectangle/.test(document.querySelector(".mddt").textContent)),"R7 Option+A on a selected rectangle asks for the price (top / bottom)");await page.keyboard.press("Escape");await sleep(80);ok(!(await ev(()=>mdDlg.isOpen()))&&(await ev(()=>DRW.hosts.ex.sel))===id,"R7b Esc closes the dialog only");
    await page.keyboard.down("Meta");await page.keyboard.press("KeyC");await page.keyboard.up("Meta");await sleep(80);const cn=await ev(()=>Object.keys(DK.drw).length);await page.keyboard.down("Meta");await page.keyboard.press("KeyV");await page.keyboard.up("Meta");await sleep(150);
    ok((await ev(()=>Object.keys(DK.drw).length))===cn+1&&(await ev(()=>DRW.hosts.ex.sel))!==id,"R7c Cmd+C then Cmd+V pastes a new rectangle on the same symbol and selects it");
    await page.keyboard.down("Meta");await page.keyboard.press("KeyZ");await page.keyboard.up("Meta");await sleep(80);ok((await ev(()=>Object.keys(DK.drw).length))===cn,"R7d Cmd+Z removes the paste");
    await page.mouse.click(T.x,T.y);await sleep(100);await page.keyboard.press("Escape");await sleep(80);ok((await ev(()=>DRW.hosts.ex.sel))===null&&(await ev(()=>DRW.hosts.ex.bar.hidden))&&(await ev(()=>[...document.querySelectorAll(".mdax")].every(x=>x.style.display==="none"))),"R7e Esc deselects: toolbar and axis highlights gone");
    /* ---- R8 settings ---- */
    T=await pick();await page.mouse.click(T.x,T.y);await sleep(150);await page.click('[data-mdt="set"]');await sleep(150);const dl=await ev(()=>({t:document.querySelector(".mddt").textContent,tabs:[...document.querySelectorAll(".ci4tb")].map(x=>x.textContent).join()}));
    ok(/Rectangle settings/.test(dl.t)&&dl.tabs==="Style,Coordinates,Visibility","R8 the settings dialog opens from the toolbar",dl);await shot("settings-style");
    await page.evaluate(()=>document.querySelectorAll(".ci4tb")[1].click());await sleep(80);await shot("settings-coordinates");await page.keyboard.press("Escape");await sleep(80);
    /* pictures like Tarun's: the same rectangle with the other 59 drawings hidden (in memory only), so the handles, bands, toolbar and menu read clearly */
    await page.keyboard.press("Escape");await sleep(60);await page.keyboard.press("Escape");await sleep(60);
    await sleep(3600);await ev(i=>{for(const d of Object.values(DK.drw))if(d.id!==i)d.hid=true;const d=DK.drw[i];d.hid=false;delete d.lock;d.t2+=45*900;d.p2-=0.0011;DRW.ver++;DRW.hosts.ex.key=""},id);await sleep(200);
    const cp=await bodyPt(id);await page.mouse.click(cp.x,cp.y);await sleep(250);await shot("clean-selected-rectangle");
    await page.mouse.click(cp.x,cp.y,{button:"right"});await sleep(200);await page.evaluate(()=>[...document.querySelectorAll("#mdLayer .mdi")].find(x=>x.textContent.indexOf("Visual order")>=0).dispatchEvent(new Event("pointerover",{bubbles:true})));await sleep(120);await shot("clean-menu-open");
    await page.keyboard.press("Escape");await sleep(60);await page.click('[data-mdt="fill"]');await sleep(150);await shot("clean-fill-popover");await page.keyboard.press("Escape");await sleep(60);
    await ev(()=>{for(const d of Object.values(DK.drw))d.hid=false;DRW.ver++});
    /* every other type: selection, toolbar, menu (smoke) */
    const types=await ev(()=>{const o={};for(const d of Object.values(DK.drw))if(d.sym==="EURUSD"&&!o[d.type])o[d.type]=d.id;return o});let smoke=[];
    for(const [t,did] of Object.entries(types)){const r=await ev(did=>{try{const H=DRW.hosts.ex;drwSel(H,did);const ok1=H.bar.classList.contains("mdftb"),ctl=H.bar.querySelectorAll("[data-mdt]").length;mdMenu.close();MDX.drawingMenu({clientX:500,clientY:300},did,null);const rows=document.querySelectorAll("#mdLayer .mdpop .mdi").length;mdMenu.close();drwSel(H,null);return[ok1,ctl,rows]}catch(e){return["ERR "+e.message]}},did);smoke.push([t,r])}
    ok(smoke.every(x=>x[1][0]===true&&x[1][1]>=8&&x[1][2]>=9),"R8b every drawing type gets the toolbar and the menu",smoke);
    ok(errs.length===0,"R9 no page errors or console errors",errs);
  }finally{await br.close()}
  console.log("ci4_browser: "+(f?"FAIL":"PASS")+" ("+(n-f)+"/"+n+")");process.exit(f?1:0)})().catch(e=>{console.error("CRASH",e&&e.stack||e);process.exit(1)});

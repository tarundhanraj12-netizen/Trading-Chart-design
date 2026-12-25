#!/usr/bin/env node
// pn1_browser.js <app.html> <outdir>: PN1 in real Chrome (headless, 1440 x 900), real mouse, the fake world of chart_bench.js. Screenshots go to <outdir>.
"use strict";
const fs=require("fs"),path=require("path");const B=require("./chart_bench.js"),puppeteer=require("puppeteer-core");
const [APP,OUT]=process.argv.slice(2);fs.mkdirSync(OUT,{recursive:true});
const html=fs.readFileSync(APP,"utf8"),lwc=fs.readFileSync(process.env.MD_LWC,"utf8"),sleep=B.sleep;let n=0,f=0;
const ok=(c,m,x)=>{n++;if(!c)f++;console.log("  "+(c?"ok   ":"FAIL ")+m+"  "+JSON.stringify(x===undefined?"":x))};
(async()=>{const br=await puppeteer.launch({executablePath:B.CHROME,headless:true,args:["--window-size=1440,900","--hide-scrollbars"],defaultViewport:{width:1440,height:900}});
  try{const page=await br.newPage();await page.setRequestInterception(true);
    page.on("request",rq=>{const u=rq.url();if(u==="https://app.local/market-desk.html")rq.respond({status:200,contentType:"text/html",body:html});else if(/lightweight-charts@4\.1\.3/.test(u))rq.respond({status:200,contentType:"application/javascript",body:lwc});else rq.abort()});
    const errs=[];page.on("pageerror",e=>errs.push(e.message));
    await page.evaluateOnNewDocument(B.installWorld,Object.assign({now:B.NOW0},B.world(6000)));await page.goto("https://app.local/market-desk.html");
    await page.waitForFunction(()=>!!document.querySelector(".exbox .exch canvas"),{timeout:60000});await sleep(2500);
    const st=()=>page.evaluate(()=>{const v=document.documentElement.getAttribute("data-pnr"),q=s=>document.querySelector(s),r=e=>e?e.getBoundingClientRect():null,
      rp=r(q(v==="exec"?".exw2 .exside":v==="plan"?".wk2.wt .wt-rc":".ec.el .el-rc")),bp=r(q(".exw2 .exbp")),m=r(q(v==="exec"?".exbox":v==="plan"?".wt-main":".el-main")),slot=r(q(".exslot")),cv=r(q(".exbox .exch table")),
      hr=r(document.getElementById("pn1r")),hb=r(document.getElementById("pn1b")),R=Math.round;
      return{v,rw:R(rp.width),bh:bp?R(bp.height):null,main:R(m.width),slot:slot?R(slot.height):null,chartW:cv?R(cv.width):null,chartH:cv?R(cv.height):null,boxH:v==="exec"?R(m.height):null,
        rx:R(hr.left+3),ry:R(hr.top+hr.height/2),bx:hb.width?R(hb.left+hb.width/2):null,by:hb.width?R(hb.top+3):null,over:document.documentElement.scrollWidth>innerWidth}});
    const fit=s=>s.chartW===null||(Math.abs(s.chartW-s.main)<=14&&Math.abs(s.chartH-s.boxH)<=40);
    const drag=async(x0,y0,x1,y1)=>{await page.mouse.move(x0,y0);await page.mouse.down();await page.mouse.move(x1,y1,{steps:15});await page.mouse.up();await sleep(700);return st()};
    const toW=async w=>{const s=await st();return drag(s.rx,s.ry,s.rx-(w-s.rw),s.ry)},toH=async h=>{const s=await st();return drag(s.bx,s.by,s.bx,s.by-(h-s.bh))};
    const dbl=async id=>{await page.evaluate(i=>document.getElementById(i).dispatchEvent(new MouseEvent("dblclick")),id);await sleep(700)};
    const shot=nm=>page.screenshot({path:path.join(OUT,nm+".png")});
    await page.mouse.move(700,5);let s=await st();ok(s.rw===290&&s.bh===190,"chart default sizes",s);await shot("chart-default");
    s=await toW(500);ok(Math.abs(s.rw-500)<=2&&!s.over&&fit(s),"chart right to 500",s);
    s=await toW(1300);ok(s.main>=478&&s.main<=484&&!s.over&&fit(s),"chart right clamped, chart 480",s);
    s=await toW(520);s=await toH(100);ok(Math.abs(s.bh-100)<=2&&fit(s),"bottom to 100",s);await shot("chart-wide-right-short-bottom");
    s=await toH(800);ok(s.slot>=238&&!s.over&&fit(s),"bottom clamped, chart 240",s);
    s=await toW(10);s=await toH(10);ok(s.rw===0&&s.bh===0&&!s.over&&fit(s),"chart right and bottom hidden",s);await shot("chart-hidden-right-bottom");
    await dbl("pn1r");await dbl("pn1b");s=await st();ok(s.rw>300&&s.bh>200&&fit(s),"double-click restores both",s);
    await dbl("pn1r");await dbl("pn1b");s=await st();ok(s.rw===290&&s.bh===190&&fit(s),"double-click again resets both",s);
    for(const view of ["plan","cal"]){const nm=view==="plan"?"week":"calendar",min=view==="plan"?480:560;
      await page.evaluate(v=>document.querySelector('[data-view-go="'+v+'"]').click(),view);await sleep(1800);await page.mouse.move(700,5);s=await st();
      if(view==="cal"){await dbl("pn1r");s=await st()} /* the width is shared: back to the default before the Calendar's own checks */
      if(s.rw<100){await page.evaluate(v=>document.querySelector(v==="plan"?'.wt-rx[data-wcol="rc"]':'.el-rx[data-c="rc"]').click(),view);await sleep(800);s=await st()}
      ok(s.v===view&&s.rw===256,nm+" default right width",s);
      const w=view==="plan"?420:290;s=await toW(w);ok(Math.abs(s.rw-w)<=2&&!s.over&&s.main>=min-2,nm+" right to "+w,s);await shot(nm+"-resized");
      s=await toW(1200);ok(s.main>=min-2&&!s.over,nm+" right clamped",s);
      s=await toW(10);ok(s.rw===0&&!s.over,nm+" right hidden",s);
      s=await toW(280);ok(Math.abs(s.rw-280)<=4,nm+" dragged back out",s);
      const kept=await page.evaluate(()=>localStorage.getItem("sfpRpW"));ok(Math.abs(+kept-280)<=4,nm+" width stored",kept)}
    ok(errs.length===0,"no page errors",errs.slice(0,3));console.log("pn1_browser: "+(f?"FAIL":"PASS")+" ("+(n-f)+"/"+n+")")}finally{await br.close()}process.exit(f?1:0)})();

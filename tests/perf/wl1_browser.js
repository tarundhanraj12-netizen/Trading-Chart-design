#!/usr/bin/env node
// wl1_browser.js <app.html> <outdir>: WL1 in real Chrome (headless, 1440 x 900), real mouse, the fake world of chart_bench.js. Screenshots go to <outdir>.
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
    const st=()=>page.evaluate(()=>{const v=document.documentElement.getAttribute("data-wl1"),c=v==="exec"?document.getElementById("side"):document.querySelector(v==="plan"?".wk2.wt .wt-lc":".ec.el .el-lc"),
      m=document.querySelector(v==="exec"?".exbox":v==="plan"?".wt-main":".el-main"),cv=document.querySelector(".exbox .exch table"),h=document.getElementById("wl1h").getBoundingClientRect(),box=c.getBoundingClientRect();
      return{v,col:Math.round(box.width),main:Math.round(m.getBoundingClientRect().width),chart:cv?Math.round(cv.getBoundingClientRect().width):null,hx:Math.round(h.left+3),hy:Math.round(h.top+h.height/2),over:document.documentElement.scrollWidth>innerWidth}});
    const dragTo=async w=>{const s=await st();const from=s.hx;await page.mouse.move(from,s.hy);await page.mouse.down();await page.mouse.move(from+(w-s.col),s.hy,{steps:15});await page.mouse.up();await sleep(600);return st()};
    const shot=nm=>page.screenshot({path:path.join(OUT,nm+".png")});
    for(const view of ["exec","plan","cal"]){const nm={exec:"chart",plan:"week",cal:"calendar"}[view];
      if(view!=="exec"){await page.evaluate(v=>document.querySelector('[data-view-go="'+v+'"]').click(),view);await sleep(1500);const b=await st();await page.mouse.click(b.hx,b.hy,{clickCount:2});await sleep(100)}
      await page.mouse.move(700,5);let s=await st();if(view!=="exec"){await page.evaluate(()=>{const h=document.getElementById("wl1h");h.dispatchEvent(new MouseEvent("dblclick"))});await sleep(600);s=await st()}
      ok(s.v===view&&s.col===(view==="exec"?212:236),nm+" default width",s);await shot(nm+"-default");
      for(const w of [400,700]){s=await dragTo(w);ok(s.col<=w+1&&s.col>236&&!s.over&&s.main>=(view==="cal"?560:480)-2&&(s.chart===null||Math.abs(s.chart-s.main)<=14),nm+" drag to "+w,s);await shot(nm+"-"+w)}
      s=await dragTo(90);ok(Math.abs(s.col-90)<=1,nm+" narrow 90",s);await shot(nm+"-90");
      s=await dragTo(10);ok(s.col===0&&!s.over,nm+" hidden",s);await shot(nm+"-hidden");
      s=await dragTo(300);ok(Math.abs(s.col-300)<=4,nm+" dragged back out",s)}
    ok(errs.length===0,"no page errors",errs.slice(0,3));console.log("wl1_browser: "+(f?"FAIL":"PASS")+" ("+(n-f)+"/"+n+")")}finally{await br.close()}process.exit(f?1:0)})();

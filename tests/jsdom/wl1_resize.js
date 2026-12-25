// wl1_resize.js <candidate.html> <base.html>: WL1, the Markets column resizes by drag and hides completely (Chart, Week, Calendar).
"use strict";
const fs=require("fs");const {open,suite,sleep}=require("./lite.js");
const [APP,BASE]=process.argv.slice(2);if(!APP||!BASE){console.error("usage: node wl1_resize.js <candidate.html> <base.html>");process.exit(2)}
const HTML=fs.readFileSync(APP,"utf8"),OLD=fs.readFileSync(BASE,"utf8");const {ok,end}=suite("wl1_resize");
const wide=w=>{Object.defineProperty(w,"innerWidth",{value:1440,configurable:true,writable:true})};
const page=async(view,ls,html)=>{const P=await open(html||HTML,{view,ls:Object.assign({sfpExSym:"EURUSD",sfpExTf:"m15"},ls||{}),before:wide});await sleep(1500);await P.settle();return P};
const R=P=>P.d.documentElement,H=P=>P.d.getElementById("wl1h"),W=P=>R(P).style.getPropertyValue("--wl1w"),L=(P,k)=>P.w.localStorage.getItem(k);
const has=(P,c)=>R(P).classList.contains(c);
const ev=(P,el,type,x)=>el.dispatchEvent(new P.w.MouseEvent(type,{bubbles:true,clientX:x,button:0}));
// jsdom measures nothing, so a drag starts from the column's current width (stored, or the tab's default)
async function drag(P,dx,moves){ev(P,H(P),"pointerdown",500);for(let i=1;i<=(moves||1);i++)ev(P,P.d.body,"pointermove",500+dx*i/(moves||1));await sleep(80);ev(P,P.d.body,"pointerup",500+dx);await sleep(100);await P.settle()}
(async()=>{
  for(const view of ["exec","plan","cal"]){
    const B=await page(view,{},OLD);
    // (the Week price chart's gradient x1/x2 differ between two loads of the base itself, so they are left out)
    const s=P=>(P.d.getElementById("main").innerHTML+P.d.getElementById("side").innerHTML).replace(/ (x1|x2)="-?[\d.]+"/g,"").replace(/(Long|Short) position \([LS]\)/g,"$1 position");/* KS1 removed the L / S hints */
    const sb=s(B);B.close();const C=await page(view);
    ok(sb===s(C),view+": default render identical to base");
    ok(!has(C,"wl1s")&&!has(C,"wl1h")&&!W(C)&&L(C,"sfpWlW")===null,view+": nothing applied by default");
    ok(!!H(C)&&H(C).classList.contains("on"),view+": the divider is there");
    const def=view==="exec"?212:236;
    await drag(C,100);ok(W(C)===(def+100)+"px"&&L(C,"sfpWlW")===String(def+100),view+": drag +100 widens and is stored",[W(C),L(C,"sfpWlW")]);
    await drag(C,-(def+100-90));ok(W(C)==="90px"&&has(C,"wl1n2"),view+": no minimum, 90 px",W(C));
    await drag(C,-40);ok(has(C,"wl1h")&&L(C,"sfpWlW")==="0"&&L(C,"sfpWlLast")==="90",view+": below 60 px hides completely",[L(C,"sfpWlW"),L(C,"sfpWlLast")]);
    ok(H(C).classList.contains("on")&&H(C).classList.contains("hid")&&H(C).style.left==="0px",view+": only the grab edge stays");
    await drag(C,300);ok(!has(C,"wl1h")&&W(C)==="300px",view+": dragged back out",W(C));
    await drag(C,-290);ev(C,H(C),"dblclick",0);await C.settle();ok(W(C)==="300px"&&!has(C,"wl1h"),view+": double-click on a hidden column restores the last width",[W(C),L(C,"sfpWlW")]);
    ev(C,H(C),"dblclick",0);await C.settle();ok(!W(C)&&L(C,"sfpWlW")===null&&!has(C,"wl1s"),view+": double-click resets to the default");
    await drag(C,2000);ok(parseInt(W(C))<=720,view+": never wider than half the window",W(C));
        ok(C.errs.length===0,view+": no page errors",C.errs.slice(0,3));C.close();
  }
  // one width for all tabs, clamped on load
  let P=await page("plan",{sfpWlW:"400"});ok(W(P)==="400px","a stored width is used on Week",W(P));P.close();
  P=await page("exec",{sfpWlW:"5000"});ok(W(P)==="720px","a too-large stored width is clamped",W(P));
  ok(P.$("#side .wlc .mkr.mkx .mka")!==null,"wide rows add the absolute change");
  const row=P.$('#side .wlc .mkr[data-exsym="EURUSD"]'),px=+row.querySelector(".mkp").textContent.replace(/,/g,""),abs=+row.querySelector(".mka").textContent.replace("\u2212","-"),pc=+row.querySelector(".mkq").textContent.replace("\u2212","-").replace("%","");
  ok(!isNaN(abs)&&Math.sign(abs)*Math.sign(pc)>=0&&Math.abs(abs/(px-abs)*100-pc)<0.02,"absolute change agrees with price and percentage",[px,abs,pc]);P.close();
  P=await page("exec",{sfpWlW:"30"});ok(has(P,"wl1h"),"a stored width under 60 px loads hidden");P.close();
  P=await page("exec",{sfpWlW:"abc"});ok(!has(P,"wl1s")&&!has(P,"wl1h"),"a broken stored value is ignored");
  // the width is written at most once per animation frame
  const q=[];const raf=P.w.requestAnimationFrame;P.w.requestAnimationFrame=cb=>{q.push(cb);return q.length};let n=0;const set=R(P).style.setProperty.bind(R(P).style);R(P).style.setProperty=(a,b)=>{if(a==="--wl1w")n++;set(a,b)};
  ev(P,H(P),"pointerdown",500);for(let i=1;i<=20;i++)ev(P,P.d.body,"pointermove",500+i*5);const queued=q.length,before=n;q.splice(0).forEach(f=>f(0));
  ok(queued===1&&before===0&&n===1,"20 moves in one frame resize once",[queued,before,n]);ev(P,P.d.body,"pointerup",600);P.w.requestAnimationFrame=raf;P.close();
  // dragging out of the folded strip opens it (the existing collapse)
  P=await page("exec",{sfpExL:"1"});ok(!!P.$("#side .lstrip"),"the folded strip loads");await drag(P,200);ok(!P.$("#side .lstrip")&&!!P.$("#side .wlc")&&W(P)==="256px"&&L(P,"sfpExL")==="","dragging the strip's edge opens the column",[W(P),L(P,"sfpExL")]);P.close();
  P=await page("review",{sfpWlW:"400"});ok(!has(P,"wl1s")&&!H(P).classList.contains("on"),"tabs without a Markets column are untouched");P.close();
  end()})();

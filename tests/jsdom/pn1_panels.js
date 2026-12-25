// pn1_panels.js <candidate.html> <base.html>: PN1, the right panel (Chart, Week, Calendar) and the Chart bottom panel resize by drag and hide completely.
"use strict";
const fs=require("fs");const {open,suite,sleep}=require("./lite.js");
const [APP,BASE]=process.argv.slice(2);if(!APP||!BASE){console.error("usage: node pn1_panels.js <candidate.html> <base.html>");process.exit(2)}
const HTML=fs.readFileSync(APP,"utf8"),OLD=fs.readFileSync(BASE,"utf8");const {ok,end}=suite("pn1_panels");
const wide=w=>{Object.defineProperty(w,"innerWidth",{value:1440,configurable:true,writable:true})};
const page=async(view,ls,html)=>{const P=await open(html||HTML,{view,ls:Object.assign({sfpExSym:"EURUSD",sfpExTf:"m15"},ls||{}),before:wide});await sleep(1500);await P.settle();return P};
const R=P=>P.d.documentElement,H=(P,id)=>P.d.getElementById(id),V=(P,n)=>R(P).style.getPropertyValue(n),L=(P,k)=>P.w.localStorage.getItem(k),has=(P,c)=>R(P).classList.contains(c);
const ev=(P,el,type,x,y)=>el.dispatchEvent(new P.w.MouseEvent(type,{bubbles:true,clientX:x,clientY:y,button:0}));
// jsdom measures nothing, so a drag starts from the panel's current size (stored, or the default). grow > 0 makes the panel bigger (pointer left / up)
async function drag(P,id,grow){const y=id==="pn1b";ev(P,H(P,id),"pointerdown",500,500);ev(P,P.d.body,"pointermove",y?500:500-grow,y?500-grow:500);await sleep(80);ev(P,P.d.body,"pointerup",y?500:500-grow,y?500-grow:500);await sleep(100);await P.settle()}
async function cycle(P,tag,id,key,lk,name,c,def){
  ok(!!H(P,id)&&H(P,id).classList.contains("on"),tag+": the divider is there");
  await drag(P,id,100);ok(V(P,name)===(def+100)+"px"&&L(P,key)===String(def+100)&&has(P,c+"s"),tag+": drag +100 grows and is stored",[V(P,name),L(P,key)]);
  await drag(P,id,-(def+100-90));ok(V(P,name)==="90px",tag+": no minimum, 90 px",V(P,name));
  await drag(P,id,-40);ok(has(P,c+"h")&&L(P,key)==="0"&&L(P,lk)==="90"&&H(P,id).classList.contains("hid"),tag+": below 60 px hides, only the grab edge stays",[L(P,key),L(P,lk)]);
  await drag(P,id,300);ok(!has(P,c+"h")&&V(P,name)==="300px",tag+": dragged back out",V(P,name));
  await drag(P,id,-290);ev(P,H(P,id),"dblclick",0,0);await P.settle();ok(V(P,name)==="90px"||V(P,name)==="300px",tag+": double-click on a hidden panel restores the last size",[V(P,name),L(P,key)]);
  ev(P,H(P,id),"dblclick",0,0);await P.settle();ok(!V(P,name)&&L(P,key)===null&&!has(P,c+"s"),tag+": double-click on a shown panel resets to the default")}
(async()=>{
  for(const view of ["exec","plan","cal"]){
    const s=P=>(P.d.getElementById("main").innerHTML+P.d.getElementById("side").innerHTML).replace(/ (x1|x2)="-?[\d.]+"/g,"").replace(/(Long|Short) position \([LS]\)/g,"$1 position");/* KS1 removed the L / S hints */
    const B=await page(view,{},OLD),sb=s(B);B.close();const C=await page(view);
    ok(sb===s(C),view+": default render identical to base");
    ok(!["pnrs","pnrh","pnbs","pnbh"].some(c=>has(C,c))&&L(C,"sfpRpW")===null&&L(C,"sfpBpH")===null,view+": nothing applied by default");
    const def=view==="exec"?290:256;
    await cycle(C,view+" right",'pn1r',"sfpRpW","sfpRpLast","--pnrw","pnr",def);
    if(view==="exec")await cycle(C,"exec bottom",'pn1b',"sfpBpH","sfpBpLast","--pnbh","pnb",190);
    else ok(!H(C,"pn1b").classList.contains("on"),view+": no bottom divider");
    ok(C.errs.length===0,view+": no page errors",C.errs.slice(0,3));C.close()}
  {const P=await page("exec");const tf=()=>!!P.$("#main .exftf");const had=tf();await drag(P,"pn1b",-200);const gone=!tf()&&!!P.$("#main .exrpn");await drag(P,"pn1b",200);ok(had&&gone&&tf(),"Today's Focus moves into the right panel while the bottom panel is hidden, and back",[had,gone,tf()]);P.close()}
  // one right width for the three tabs, the bottom height its own
  for(const view of ["exec","plan","cal"]){const P=await page(view,{sfpRpW:"420",sfpBpH:"120"});ok(V(P,"--pnrw")==="420px"&&V(P,"--pnbh")==="120px",view+": stored sizes are used",[V(P,"--pnrw"),V(P,"--pnbh")]);P.close()}
  let P=await page("exec",{sfpRpW:"30",sfpBpH:"abc"});ok(has(P,"pnrh")&&!has(P,"pnbs")&&!has(P,"pnbh"),"under 60 loads hidden; a broken value is ignored");P.close();
  // dragging from a collapsed state uses the existing collapse button
  P=await page("exec",{sfpExSide:"",sfpRpW:"300"});const stripped=!!P.$("#main .exstrip");if(stripped){await drag(P,"pn1r",250);ok(!P.$("#main .exstrip")&&!!P.$("#main .exrpn"),"dragging the collapsed strip's edge opens the right panel",V(P,"--pnrw"))}else ok(true,"(right panel not collapsed in this world)");P.close();
  P=await page("exec",{sfpExB:"1"});if(P.$("#main .exw2.exbc")){await drag(P,"pn1b",150);ok(!P.$("#main .exw2.exbc"),"dragging the collapsed bottom panel's edge opens it",V(P,"--pnbh"))}else ok(false,"bottom panel did not load collapsed");P.close();
  P=await page("review",{sfpRpW:"400"});ok(!has(P,"pnrs")||R(P).getAttribute("data-pnr")==="","tabs without the panels are untouched");ok(!H(P,"pn1r").classList.contains("on"),"no divider on Review");P.close();
  end()})();

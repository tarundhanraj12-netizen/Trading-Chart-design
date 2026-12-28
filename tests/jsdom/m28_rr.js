// m28_rr.js <candidate.html>: M28 (T-41) the long / short tool. A test host is attached with drwAttach() to a fake chart
// (logical = x/8 + 100, price = 1.11 - y/20000, EURUSD 15m bars), then driven with pointer events like a mouse.
//  P place: click = default stop/target; press + drag = stop where you let go, target 2R; no position nudged on a select
//  M magnet: entry pulled from 10 px, not from 14 px; stop/target drags clamp one tick short of the entry
//  B selection bar: Entry / Stop / Target boxes and 1R..3R buttons; wrong-side price refused; locked = disabled
//  G grab areas: 12 px handle circles, 16 px line bands, box at least 110 px wide; 0 page errors
"use strict";
const fs=require("fs");const {open,suite}=require("./lite.js");
const APP=process.argv[2];if(!APP){console.error("usage: node m28_rr.js <candidate.html>");process.exit(2)}
const HTML=fs.readFileSync(APP,"utf8");const {ok,end}=suite("m28_rr");
const SETUP=`(function(){const el=document.createElement("div");document.body.appendChild(el);const bars=[],t0=Date.UTC(2026,11,10,0,0)/1000;
  for(let i=0;i<200;i++){const o=+(1.08+i*0.0001).toFixed(5);bars.push({time:t0+i*900,open:o,high:+(o+0.0008).toFixed(5),low:+(o-0.0008).toFixed(5),close:+(o+0.0002).toFixed(5)})}
  const ts={coordinateToLogical:x=>x/8+100,logicalToCoordinate:l=>(l-100)*8,getVisibleLogicalRange:()=>({from:100,to:200})};
  const se={priceToCoordinate:p=>(1.11-p)*20000,coordinateToPrice:y=>1.11-y/20000};const T={locked:false,toasts:[]};
  const a={ok:()=>true,sym:()=>"EURUSD",bars:()=>bars,fut:()=>[],step:()=>900,ts:()=>ts,series:()=>se,lock:on=>{T.locked=on},toast:m=>T.toasts.push(m)};
  const H=drwAttach("t",a,el,0,0,null);H.w=1000;H.h=640;T.H=H;T.bars=bars;window.__T=T;return 1})()`;
async function page(ls){const P=await open(HTML,{view:"exec",ls:Object.assign({sfpExSym:"EURUSD",sfpExTf:"m15"},ls||{})});P.ev(SETUP);
  const pe=async(type,x,y,tgt)=>{const e=new P.w.MouseEvent(type,{bubbles:true,clientX:x,clientY:y,button:0});(tgt||(type==="pointerdown"?P.ev("__T.H.svg"):P.w)).dispatchEvent(e);await new Promise(r=>setTimeout(r,25))};
  const pos=()=>P.ev("(function(){const id=__T.H.sel;const o=id&&drwList(__T.H,'EURUSD').find(x=>x.id===id);return o?JSON.parse(JSON.stringify(o)):null})()");
  return Object.assign(P,{pe,pos})}
(async()=>{
  // P1 click places the default
  {const P=await page();P.ev('drwTool(__T.H,"long")');await P.pe("pointerdown",400,303);await P.pe("pointerup",400,303);const o=P.pos();
    ok(o&&o.dir===1&&Math.abs(o.entry-1.09485)<1e-9,"P1 click: a long at the clicked price (magnet off)",o);
    const atr=P.ev("drwAtr(drwGeo(__T.H))");ok(o&&Math.abs((o.entry-o.sl)-1.5*atr)<2e-5&&Math.abs((o.tp-o.entry)-2*(o.entry-o.sl))<2e-5,"P1 default stop 1.5 x candle size, target 2R",[o&&o.sl,o&&o.tp,atr]);
    ok(!P.ev("__T.locked"),"P1 chart scroll unlocked after the click");
    const st=P.claude.store["positions/"+o.id];ok(st&&st.entry===o.entry&&st.sl===o.sl,"P1 saved in positions");P.close()}
  // P2 press and drag to the stop
  {const P=await page();P.ev('drwTool(__T.H,"short")');await P.pe("pointerdown",400,303);ok(P.ev("__T.locked"),"P2 chart scroll locked while placing");
    await P.pe("pointermove",402,304);let o=P.pos();const s0=o.sl;ok(Math.abs(o.sl-s0)<1e-12,"P2 a 1-2 px wobble changes nothing");
    await P.pe("pointermove",404,243);await P.pe("pointerup",404,243);o=P.pos();
    ok(Math.abs(o.sl-1.09785)<1e-9&&Math.abs(o.tp-(o.entry-2*(1.09785-o.entry)))<1e-9,"P2 short: stop where the drag ended (above), target 2R below",o);
    const st=P.claude.store["positions/"+o.id];ok(st&&Math.abs(st.sl-1.09785)<1e-9,"P2 the dragged stop is saved",st);
    // dragged to the wrong side: the stop still goes on the right side
    P.ev('drwTool(__T.H,"long")');await P.pe("pointerdown",500,303);await P.pe("pointermove",500,263);await P.pe("pointerup",500,263);const q=P.pos();
    ok(q.dir===1&&q.sl<q.entry&&q.tp>q.entry&&Math.abs((q.entry-q.sl)-0.002)<1e-9,"P2 a long dragged upward still gets its stop below, same distance",q);P.close()}
  // P3 select without nudging; then a real move
  {const P=await page();P.ev('drwTool(__T.H,"long")');await P.pe("pointerdown",400,303);await P.pe("pointerup",400,303);const o=P.pos();P.ev("drwSel(__T.H,null)");P.ev("drwRender(__T.H,true)");
    const body=P.ev('__T.H.svg.querySelector(\'.fill[data-did="'+o.id+'"]\')');ok(!!body,"P3 the box is there");
    const yb=(1.11-(o.entry+o.tp)/2)*20000;await P.pe("pointerdown",420,yb,body);await P.pe("pointermove",422,yb+2);await P.pe("pointerup",422,yb+2);
    const a=P.pos();ok(a&&a.id===o.id&&a.entry===o.entry&&a.sl===o.sl&&a.t===o.t,"P3 a press with 2-3 px of wobble selects and moves nothing",a);
    const body2=P.ev('__T.H.svg.querySelector(\'.fill[data-did="'+o.id+'"]\')');
    await P.pe("pointerdown",420,yb,body2);await P.pe("pointermove",420,yb+40);await P.pe("pointerup",420,yb+40);const b=P.pos();
    ok(Math.abs((o.entry-b.entry)-0.002)<1e-9&&Math.abs((o.sl-b.sl)-0.002)<1e-9,"P3 a 40 px drag moves the whole position by 40 px of price",[o.entry,b.entry]);P.close()}
  // M magnet radius
  {const P=await page({sfpDrwMag:"1"});P.ev('drwTool(__T.H,"long")');await P.pe("pointerdown",400,293);await P.pe("pointerup",400,293);let o=P.pos();
    ok(Math.abs(o.entry-1.0952)<1e-9,"M1 magnet on: 3 px from the close -> the close",o.entry);
    P.ev('drwTool(__T.H,"long")');await P.pe("pointerdown",400,270);await P.pe("pointerup",400,270);o=P.pos();
    ok(Math.abs(o.entry-1.0965)<1e-9,"M1 magnet on: 14 px from the high -> your price, not pulled",o.entry);
    // stop drag past the entry clamps
    P.ev("drwRender(__T.H,true)");const h=P.ev('__T.H.svg.querySelector(\'.pt[data-did="'+o.id+'"][data-k="sl"]\')');ok(!!h,"M2 the stop handle is there");
    const ys=(1.11-o.sl)*20000;await P.pe("pointerdown",455,ys,h);await P.pe("pointermove",455,ys-200);await P.pe("pointerup",455,ys-200);const c=P.pos();
    ok(Math.abs(c.sl-(c.entry-0.00001))<1e-9,"M2 stop dragged past the entry stops one tick below it",[c.entry,c.sl]);P.close()}
  // B selection bar
  {const P=await page();P.ev('drwTool(__T.H,"long")');await P.pe("pointerdown",400,303);await P.pe("pointerup",400,303);let o=P.pos();const bar=P.ev("__T.H.bar");
    const inp=k=>bar.querySelector('[data-drr="'+k+'"]');ok(inp("entry")&&inp("sl")&&inp("tp"),"B1 Entry, Stop and Target boxes");ok(inp("entry").value==="1.09485","B1 entry shows 5 decimals",inp("entry").value);
    ok([...bar.querySelectorAll("[data-drq]")].map(b=>b.textContent).join(",")==="1R,1.5R,2R,3R","B1 R buttons");ok(bar.querySelector('[data-drq="2"]').classList.contains("on"),"B1 2R marked");
    const tpB=o.tp;inp("sl").value="1.0940";await P.fire(inp("sl"),"change",1);o=P.pos();ok(o.sl===1.094,"B2 typed stop taken",o.sl);ok(o.tp===tpB,"B2 the target stays where it was",[tpB,o.tp]);
    const tp0=o.tp;inp("tp").value="1.0900";await P.fire(inp("tp"),"change",1);o=P.pos();ok(o.tp===tp0,"B3 a target below a long's entry is refused",o.tp);ok(P.ev("__T.toasts.slice(-1)[0]")==="The target has to be above the entry on a long","B3 message says why",P.ev("__T.toasts"));
    ok(inp("tp").value===String(tp0.toFixed(5)),"B3 the box goes back to the saved value",inp("tp").value);
    await P.click(bar.querySelector('[data-drq="3"]'),1);o=P.pos();ok(Math.abs(o.tp-(o.entry+3*(o.entry-o.sl)))<1e-9,"B4 3R puts the target at 3x the risk",o);
    ok(bar.querySelector('[data-drq="3"]').classList.contains("on"),"B4 3R marked");
    const st=P.claude.store["positions/"+o.id];ok(st&&st.tp===o.tp,"B4 saved");
    await P.click(bar.querySelector("[data-dbl]"),1);ok(bar.querySelector('[data-drr="entry"]').disabled,"B5 a locked position's boxes are disabled");P.close()}
  // G grab areas
  {const P=await page();P.ev('drwTool(__T.H,"long")');await P.pe("pointerdown",400,303);await P.pe("pointerup",400,303);const o=P.pos();P.ev("drwRender(__T.H,true)");
    const svg=P.ev("__T.H.svg.innerHTML");ok(/r="12" fill="transparent"[^>]*>/.test(svg)&&(svg.match(/r="12" fill="transparent"/g)||[]).length===4,"G1 four 12 px grab circles when selected (RR2: target, stop, entry, width)");
    ok((svg.match(/class="ns"[^>]*stroke-width="16"/g)||[]).length===3,"G1 three 16 px line bands");
    const r=/<rect class="fill" data-did="[^"]+" data-k="move" x="([\d.]+)" y="[\d.]+" width="([\d.]+)"/.exec(svg);ok(r&&+r[2]>=110,"G2 box at least 110 px wide",r&&r[2]);
    ok(!P.errs.length,"no page errors",P.errs);P.close()}
  end()})().catch(e=>{console.log("CRASH "+e.stack);process.exit(1)});

// ci4_drawing_select.js <candidate.html> <base.html>: CI4 (T-58) drawing selection on the Chart tab. Base = the build WITHOUT CI4 (the CI1 build 1be6129e... alone, or CI1 + CI2 + CI3 on the final stack).
//  S  source: slot code, anchors (7 reviewed line edits), CSS rooted, tokens only, all classes new, stored keys, no new timer / listener at load
//  H  rectangle handles: 8 handles at the right places, 12 px grab areas, cursors, no handles when locked or unselected; every handle's resize math; body move;
//     the 4 px threshold; a locked rectangle can be selected but not moved or resized; one undo step per drag
//  A  axis highlights: time band + start / end dates, price band + top / bottom prices (exPxFmt); hidden when deselected / off-screen / not drawn / Replay
//  T  floating toolbar: controls, placement above the drawing, clamped, grip drag remembered until the selection changes, each control patches the right field
//     and undoes with one Cmd+Z; the old bar's controls all exist in the new one; positions keep the M28 bar
//  M  right-click menu: items, submenus, shortcuts, Add alert / Object tree only when defined, Delete / Backspace only close a menu or popover
//  O  visual order, visibility on intervals, hide, lock, remove, clone (menu and Cmd+drag = one undo step), copy / paste (same symbol only), keys
//  D  settings dialog: style, coordinates (validated), visibility; Apply = one undo step
//  U  unselected drawings byte-identical to the CI1 build (13 types, older optional fields); selected non-rect = the CI1 SVG plus the grab circle; positions identical
//  R  persistence: stored fields survive a reload (z order, tfs, hid, lw, ls, txt, tpl, templates)
"use strict";
const fs=require("fs");const {open,suite}=require("./lite.js");
const [APP,BASE]=process.argv.slice(2);if(!APP||!BASE){console.error("usage: node ci4_drawing_select.js <candidate.html> <base.html>");process.exit(2)}
const HTML=fs.readFileSync(APP,"utf8"),BHTML=fs.readFileSync(BASE,"utf8");const {ok,end}=suite("ci4_drawing_select");
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
const kd=(P,o,tgt)=>{const e=new P.w.KeyboardEvent("keydown",Object.assign({bubbles:true,cancelable:true},o));(tgt||P.d.body).dispatchEvent(e);return e};
const SETUP=id=>`(function(){const el=document.createElement("div");document.body.appendChild(el);const bars=[],t0=Date.UTC(2026,11,10,0,0)/1000;
  for(let i=0;i<200;i++){const o=+(1.08+i*0.0001).toFixed(5);bars.push({time:t0+i*900,open:o,high:+(o+0.0008).toFixed(5),low:+(o-0.0008).toFixed(5),close:+(o+0.0002).toFixed(5)})}
  const ts={coordinateToLogical:x=>x/8+100,logicalToCoordinate:l=>(l-100)*8,getVisibleLogicalRange:()=>({from:100,to:200}),coordinateToTime:x=>null};
  const se={priceToCoordinate:p=>(1.11-p)*20000,coordinateToPrice:y=>1.11-y/20000};const T={locked:false,toasts:[]};
  const a={ok:()=>true,sym:()=>"EURUSD",bars:()=>bars,fut:()=>[],step:()=>900,ts:()=>ts,series:()=>se,lock:on=>{T.locked=on},toast:(m,u)=>T.toasts.push([m,u])};
  const H=drwAttach(${JSON.stringify(id)},a,el,0,0,null);H.w=1000;H.h=640;T.H=H;T.bars=bars;T.ts=ts;T.se=se;window.__T=T;return 1})()`;
const EXPOSE="(function(){const p=mdProbe();for(const k of Object.keys(p))window[k]=p[k];return 1})()";
/* the page re-reads drawings from the (in-memory) db on every write, so a direct change to DK.drw / DK.pos is copied into the db at once (jsdom only) */
const syncStore=P=>{const m=JSON.parse(P.w.eval("JSON.stringify({d:DK.drw,p:DK.pos})")),st=P.claude.store;for(const [col,key] of [["drawings","d"],["positions","p"]]){for(const k of Object.keys(st))if(k.indexOf(col+"/")===0&&!(k.slice(col.length+1) in m[key]))delete st[k];for(const id of Object.keys(m[key]))st[col+"/"+id]=m[key][id]}};
const page=async(o)=>{o=o||{};const P=await open(o.html||HTML,Object.assign({view:"exec",ls:{sfpExSym:"EURUSD",sfpExTf:"m15"}},o.open||{}));const raw=c=>P.w.eval(c);P.ev=c=>{const r=raw(c);if(!o.html&&/DK\.(drw|pos)/.test(c)&&P.w.eval("typeof DK")==="object"&&!P.noSync)syncStore(P);return r};if(!o.html)P.ev(EXPOSE);return P};
const stub=P=>{const w=P.w;Object.defineProperty(w,"innerWidth",{value:1000,configurable:true});Object.defineProperty(w,"innerHeight",{value:700,configurable:true});
  Object.defineProperty(w.HTMLElement.prototype,"offsetWidth",{get(){return this.classList&&this.classList.contains("mdpop")?200:0},configurable:true});
  Object.defineProperty(w.HTMLElement.prototype,"offsetHeight",{get(){return this.classList&&this.classList.contains("mdpop")?300:0},configurable:true})};
/* a world with a rectangle, a trend line, a horizontal line, a fib, a text, a channel and a long position */
const SEED=`(function(){const T=__T,b=T.bars;DK.drw.a={id:'a',type:'rect',sym:'EURUSD',t1:b[100].time,p1:1.0990,t2:b[120].time,p2:1.0950,text:''};
  DK.drw.b={id:'b',type:'trend',sym:'EURUSD',t1:b[110].time,p1:1.0990,t2:b[150].time,p2:1.0930,text:''};DK.drw.c={id:'c',type:'hline',sym:'EURUSD',p:1.0970,text:''};
  DK.drw.f={id:'f',type:'fib',sym:'EURUSD',t1:b[105].time,p1:1.0990,t2:b[140].time,p2:1.0930,text:''};DK.drw.x={id:'x',type:'text',sym:'EURUSD',t1:b[160].time,p1:1.0960,text:'Note'};
  DK.drw.h={id:'h',type:'channel',sym:'EURUSD',t1:b[100].time,p1:1.0990,t2:b[130].time,p2:1.0980,off:-0.002,text:''};DK.drw.v={id:'v',type:'vline',sym:'EURUSD',t1:b[130].time,text:''};
  DK.pos.q1={id:'q1',sym:'EURUSD',dir:1,t:b[150].time,entry:1.0950,sl:1.0930,tp:1.0990,week:'2026-12-07'};DRW.ver++;drwRender(DRW.hosts.ex,true)})()`;
/* on a build that also has CI2 (stacked), MDX.addAlert / objectTree exist: these tests are about CI4 alone, so they start without them and install fakes where they need them */
const world=async(o)=>{const P=await page(o);P.ev("MDX.addAlert=null;MDX.objectTree=null");P.ev(SETUP("ex"));P.ev("EX.tf='m15'");P.ev(SEED);P.ev("DK.hist.length=0");stub(P);return P};
const sel=(P,id)=>P.ev("drwSel(DRW.hosts.ex,"+JSON.stringify(id)+")");
const svq=(P,q)=>P.w.eval("DRW.hosts.ex.svg").querySelector(q),svqa=(P,q)=>[...P.w.eval("DRW.hosts.ex.svg").querySelectorAll(q)];
/* a drag through the engine's own handlers: down on the element, one move, up (the page's rAF coalescing is covered by the browser test) */
const drag=(P,q,x0,y0,x1,y1,x)=>{P.w.__el=svq(P,q);P.w.__x=x||{};return P.ev("(function(){const H=DRW.hosts.ex,el=__el,mk=(x,y)=>Object.assign({clientX:x,clientY:y,target:el,button:0,preventDefault(){},stopPropagation(){}},__x);drwDown(H,mk("+x0+","+y0+"));"+(x1==null?"":"drwMove(H,mk("+x1+","+y1+"));")+"drwUp(H,mk("+(x1==null?x0:x1)+","+(x1==null?y0:y1)+"));drwRender(H,true);return 1})()")};
const O=(P,id)=>JSON.parse(P.ev("JSON.stringify(DK.drw["+JSON.stringify(id)+"]||DK.pos["+JSON.stringify(id)+"]||null)"));
const px=y=>+(1.11-y/20000).toFixed(5),hist=P=>P.ev("DK.hist.length");
const bt=(P,i)=>P.ev("__T.bars["+i+"].time");
const bar=P=>P.w.eval("DRW.hosts.ex.bar"),btn=(P,a)=>bar(P).querySelector('[data-mdt="'+a+'"]');
const clickEl=async(P,el)=>{el.dispatchEvent(new P.w.MouseEvent("click",{bubbles:true,cancelable:true}));await sleep(5)};
const mrows=P=>P.$$("#mdLayer .mdpop:last-of-type .mdi").map(r=>r.querySelector(".mdlb").textContent);
const mall=P=>P.$$("#mdLayer .mdpop").map(p=>[...p.querySelectorAll(".mdi")].map(r=>r.querySelector(".mdlb").textContent));
const mrow=(P,label,lv)=>[...P.$$("#mdLayer .mdpop")[lv==null?P.$$("#mdLayer .mdpop").length-1:lv].querySelectorAll(".mdi")].find(r=>r.querySelector(".mdlb").textContent===label);
const mclick=async(P,label,lv)=>{const r=mrow(P,label,lv);if(!r)throw new Error("no menu row "+label);r.dispatchEvent(new P.w.Event("pointerover",{bubbles:true}));await clickEl(P,r)};
const undo=async P=>{kd(P,{key:"z",code:"KeyZ",metaKey:true});await sleep(5)};
const dvu=P=>P.ev("(function(){const H=DRW.hosts.ex;return JSON.stringify(drwList(H,'EURUSD').filter(d=>d.type).map(d=>d.id))})()");const dvu0=P=>P.ev("(function(){const H=DRW.hosts.ex;return JSON.stringify(drwList(H,'EURUSD').map(d=>d.id))})()");
const ctx=(P,id,x,y)=>P.ev("MDX.drawingMenu({clientX:"+(x||300)+",clientY:"+(y||300)+",preventDefault(){}},"+JSON.stringify(id)+",null)");
(async()=>{
  /* ---------- S source ---------- */
  {const M=/\/\* MARKET DESK CI4 JS \*\/\n[\s\S]*?\/\* END MARKET DESK CI4 JS \*\//.exec(HTML);ok(!!M&&HTML.split("/* MARKET DESK CI4 JS */").length===2,"S1 one CI4 JS block");const js=M?M[0]:"";
    const css=/\/\* MARKET DESK CI4 \(T-58\)[\s\S]*?(?=\n\/\* END MARKET DESK CI1 \*\/)/.exec(HTML);ok(!!css,"S2 one CI4 CSS block inside the CI1 block");const c=css?css[0].replace(/\/\*[\s\S]*?\*\//g,""):"";
    const rules=c.split("}").map(x=>x.trim()).filter(Boolean).map(x=>x.split("{")[0].trim());
    ok(rules.length>20&&rules.every(sel=>sel.split(",").every(s=>/^(#mdLayer|\.mdpop|\.mddbk|\.mddlg|\.mdftb)(?![\w-])/.test(s.trim()))),"S3 every CI4 CSS rule is rooted at the CI1 shells ("+rules.length+")",rules.filter(sel=>!sel.split(",").every(s=>/^(#mdLayer|\.mdpop|\.mddbk|\.mddlg|\.mdftb)(?![\w-])/.test(s.trim()))));
    ok(!/#[0-9a-fA-F]{3,8}\b|rgba?\(|hsla?\(/.test(c),"S4 no colour literal in the CI4 CSS");
    const used=new Set([...c.matchAll(/\.([a-z][\w-]*)/g)].map(m=>m[1]));const old=[...used].filter(k=>!["mdftb","mddlg","mdpop"].includes(k)).filter(k=>new RegExp("\\."+k+"(?![\\w-])").test(BHTML));ok(used.size>=10&&!old.length,"S5 every class the CI4 CSS uses is new ("+used.size+")",old);
    ok(!/#[0-9a-fA-F]{3,8}\b/.test(js)&&!/rgba?\(|hsla?\(/.test(js),"S6 no colour literal in the CI4 JS (palette and the default colour come from DT_PAL / DT_COL)");
    ok(!/localStorage\.(set|get)Item/.test(js)&&!/setInterval|setTimeout|requestAnimationFrame/.test(js),"S7 no new localStorage key, timer or rAF in the CI4 JS");
    ok(!/(addEventListener\(["']pointermove|addEventListener\(["']wheel|addEventListener\(["']scroll|addEventListener\(["']resize)/.test(js),"S8 no pointermove / wheel / scroll / resize listener");
    ok(HTML.split("/* MD SLOT CI4 JS */").length===1&&HTML.split("/* MD SLOT CI4 CSS */").length===1&&HTML.split("/* MD SLOT CI2 JS */").length>=1,"S9 the CI4 slots are used up; CI2 / CI3 slots untouched");
    ok(!/["']wsTicks|api\.hyperliquid|placeOrder|sendOrder|\/trade\b/i.test(js),"S10 no order / broker code");
    const E=['function drwHd(H,d,k,x,y,c){return(d.type?mdHit(d,k,x,y):"")+\'<circle class="pt"','mdRectHd(H,d,sel&&!lk,x1,y1,x2,y2,c)/* MARKET DESK CI4 */}','if(o.lock||e.button===2||(e.ctrlKey&&!e.metaKey))return;/* MARKET DESK CI4 */','if(g.clone)mdCloneStart(H,g);/* MARKET DESK CI4 */','/* MARKET DESK CI4 */}','if(H.sel||H.mdAx)mdAx(H,G)/* MARKET DESK CI4 */}','mdBarOn(H,el,o);return}mdBarOff(H,el);/* MARKET DESK CI4 */','if(H.bar.classList.contains("mdftb")&&mdBarEvt(H,o,e,b))return;/* MARKET DESK CI4 */'];
    ok(E.every(x=>HTML.split(x).length===2||x==="/* MARKET DESK CI4 */}"),"S11 the reviewed anchor edits are all there",E.filter(x=>HTML.split(x).length!==2));
    ok(!/MARKET DESK CI4/.test(BHTML),"S12 the base has no CI4")}
  /* ---------- H handles ---------- */
  {const P=await world();const H0=P.ev("DRW.hosts.ex.svg.innerHTML");ok(!/class="mdh"/.test(H0)&&!/data-k="et1"/.test(H0),"H0 nothing selected: no handle in the SVG");
    sel(P,"a");const mdh=svqa(P,".mdh"),pts=svqa(P,"circle.pt[data-k]").filter(e=>e.getAttribute("r")==="12");
    ok(mdh.length===8&&pts.length===8,"H1 a selected rectangle has 8 handles (4 corners + 4 edge midpoints), each with a 12 px grab circle",[mdh.length,pts.length]);
    const at=k=>{const e=pts.find(x=>x.dataset.k===k);return e&&[+e.getAttribute("cx"),+e.getAttribute("cy")].map(Math.round)};
    ok(JSON.stringify(at("a"))==="[0,220]"&&JSON.stringify(at("b"))==="[160,300]"&&JSON.stringify(at("c"))==="[0,300]"&&JSON.stringify(at("d"))==="[160,220]","H2 corners at (t1,p1) (t2,p2) (t1,p2) (t2,p1)",["a","b","c","d"].map(at));
    ok(JSON.stringify(at("et1"))==="[0,260]"&&JSON.stringify(at("et2"))==="[160,260]"&&JSON.stringify(at("ep1"))==="[80,220]"&&JSON.stringify(at("ep2"))==="[80,300]","H3 edge midpoints on the four edges",["et1","et2","ep1","ep2"].map(at));
    ok(mdh.filter(e=>e.tagName==="circle").length===4&&mdh.filter(e=>e.tagName==="rect").length===4&&mdh.every(e=>/fill:var\(--plot\);stroke:var\(--acc\)/.test(e.getAttribute("style"))),"H4 hollow handles in the selection token: circles on the corners, rounded squares on the edges");
    const cur=k=>pts.find(x=>x.dataset.k===k).style.cursor;ok(cur("a")==="nwse-resize"&&cur("b")==="nwse-resize"&&cur("c")==="nesw-resize"&&cur("d")==="nesw-resize"&&cur("et1")==="ew-resize"&&cur("ep2")==="ns-resize","H5 cursors: nwse / nesw / ew / ns");
    ok(svqa(P,'line.hit[data-k^="e"]').length===4&&svqa(P,'line.hit[data-k^="e"]').every(e=>e.getAttribute("stroke-width")==="12"),"H6 the four edges are 12 px bands that resize one axis");
    ok(svq(P,'rect.fill[data-k="move"]')&&svq(P,'rect.fill').style.cursor==="","H7 the body is the filled rectangle (class fill, data-k=move, the existing move cursor)");
    /* resize math: one corner at a time; the opposite side stays */
    const base=O(P,"a"),chk=(id,exp,m)=>{const o=O(P,id);ok(Object.keys(exp).every(k=>Math.abs(o[k]-exp[k])<1e-9)&&["t1","p1","t2","p2"].filter(k=>!(k in exp)).every(k=>o[k]===base[k]),m,[o,exp])};
    const h0=hist(P);drag(P,'circle.pt[data-k="a"]',0,220,40,200);chk("a",{t1:bt(P,105),p1:px(200)},"H8 corner a: t1 and p1 follow the pointer, t2 / p2 stay");ok(hist(P)===h0+1,"H8b one undo step for the drag",[h0,hist(P)]);
    drag(P,'circle.pt[data-k="b"]',160,300,200,320);ok(O(P,"a").t2===bt(P,125)&&O(P,"a").p2===px(320)&&O(P,"a").t1===bt(P,105),"H9 corner b: t2 and p2");
    drag(P,'circle.pt[data-k="c"]',40,320,56,340);ok(O(P,"a").t1===bt(P,107)&&O(P,"a").p2===px(340)&&O(P,"a").t2===bt(P,125)&&O(P,"a").p1===px(200),"H10 corner c: t1 and p2");
    drag(P,'circle.pt[data-k="d"]',200,200,216,180);ok(O(P,"a").t2===bt(P,127)&&O(P,"a").p1===px(180),"H11 corner d: t2 and p1");
    const s1=O(P,"a");drag(P,'circle.pt[data-k="et1"]',56,260,80,260);ok(O(P,"a").t1===bt(P,110)&&["p1","p2","t2"].every(k=>O(P,"a")[k]===s1[k]),"H12 left edge midpoint: t1 only");
    const s2=O(P,"a");drag(P,'circle.pt[data-k="et2"]',216,260,240,250);ok(O(P,"a").t2===bt(P,130)&&["p1","p2","t1"].every(k=>O(P,"a")[k]===s2[k]),"H13 right edge midpoint: t2 only (a vertical move changes nothing)");
    const s3=O(P,"a");drag(P,'circle.pt[data-k="ep1"]',100,180,120,160);ok(O(P,"a").p1===px(160)&&["t1","t2","p2"].every(k=>O(P,"a")[k]===s3[k]),"H14 top edge midpoint: p1 only");
    const s4=O(P,"a");drag(P,'circle.pt[data-k="ep2"]',100,340,130,360);ok(O(P,"a").p2===px(360)&&["t1","t2","p1"].every(k=>O(P,"a")[k]===s4[k]),"H15 bottom edge midpoint: p2 only");
    P.ev("DK.drw.a.t1=__T.bars[100].time;DK.drw.a.p1=1.0990;DK.drw.a.t2=__T.bars[120].time;DK.drw.a.p2=1.0950;DRW.ver++");P.ev("drwRender(DRW.hosts.ex,true)");
    const s5=O(P,"a");drag(P,'line.hit[data-k="et2"]',160,250,176,250);ok(O(P,"a").t2===bt(P,122)&&O(P,"a").t1===s5.t1,"H16 dragging an edge band resizes that edge");
    P.ev("DK.drw.a.t2=__T.bars[120].time;DRW.ver++");
    const m0=O(P,"a"),h1=hist(P);drag(P,'rect.fill[data-k="move"]',80,260,160,240);const m1=O(P,"a");
    ok(m1.t1===bt(P,110)&&m1.t2===bt(P,130)&&Math.abs(m1.p1-(m0.p1+0.001))<1e-9&&Math.abs(m1.p2-(m0.p2+0.001))<1e-9,"H17 dragging the body moves it: +10 bars, +0.001",[m0,m1]);ok(hist(P)===h1+1,"H17b one undo step");
    const h2=hist(P);drag(P,'rect.fill[data-k="move"]',80,260,82,262);ok(JSON.stringify(O(P,"a"))===JSON.stringify(m1)&&hist(P)===h2,"H18 a 2 px wobble is not a drag (4 px threshold): nothing changes, no undo step");
    drag(P,'rect.fill[data-k="move"]',80,260);ok(hist(P)===h2&&P.ev("DRW.hosts.ex.sel")==="a","H18b a click only selects: no undo step");
    P.ev("DRW.mag=true");const mg=O(P,"a");drag(P,'rect.fill[data-k="move"]',80,260,163,260);ok(O(P,"a").t1===mg.t1+10*900,"H19 the magnet still snaps a move to whole bars (10.375 bars of pointer travel -> exactly 10)",[O(P,"a").t1-mg.t1]);P.ev("DRW.mag=false");
    await undo(P);await undo(P);
    /* locked */
    P.ev("DK.drw.a.lock=true;DRW.ver++");P.ev("drwRender(DRW.hosts.ex,true)");const L0=JSON.stringify(O(P,"a")),h3=hist(P);
    ok(svqa(P,".mdh").length===0&&svqa(P,"circle.pt").length===0,"H20 a locked rectangle shows no handles");
    drag(P,'rect.fill[data-k="move"]',80,260,160,240);ok(JSON.stringify(O(P,"a"))===L0&&hist(P)===h3&&P.ev("DRW.hosts.ex.sel")==="a","H21 a locked rectangle can be selected but not moved");
    sel(P,null);P.ev("DRW.hosts.ex.sel=null");drag(P,'rect.fill[data-k="move"]',80,260,160,240);ok(JSON.stringify(O(P,"a"))===L0&&P.ev("DRW.hosts.ex.sel")==="a","H22 clicking a locked rectangle selects it and does not move it");
    P.ev("DK.drw.a.lock=false;DRW.ver++");
    /* right click: selects, never drags */
    sel(P,null);drag(P,'rect.fill[data-k="move"]',80,260,160,240,{button:2});ok(P.ev("DRW.hosts.ex.sel")==="a"&&P.ev("!DRW.hosts.ex.drag"),"H23 a right-click selects the drawing and starts no drag (so the menu can open)");
    sel(P,null);P.w.__x={ctrlKey:true};drag(P,'rect.fill[data-k="move"]',80,260,160,240,{ctrlKey:true});ok(P.ev("DRW.hosts.ex.sel")==="a"&&P.ev("!DRW.hosts.ex.drag"),"H23b ctrl-click (a right-click on a Mac) too");
    /* other types keep their own handles, now with a 12 px grab area */
    sel(P,"b");ok(svqa(P,'circle.pt[data-k]').filter(e=>e.getAttribute("r")==="12").length===2&&svqa(P,"circle.pt").length===4,"H24 a trend line keeps its two handles (a, b) and gains a 12 px grab circle on each");
    sel(P,"q1");ok(svqa(P,'circle.pt[r="12"]').length===4&&svqa(P,".mdh").length===0,"H25 a position has its own four handles (RR2), none of the rectangle's");
    ok(!P.errs.length,"H26 no page errors",P.errs);P.close()}
  /* ---------- A axis highlights ---------- */
  {const P=await world(),ax=()=>P.$$(".mdax"),vis=e=>e.style.display!=="none";
    ok(ax().length===0,"A0 nothing is created before the first selection");sel(P,"a");const e=ax();
    const t=e.find(x=>x.className==="mdax mdaxt"),p=e.find(x=>x.className==="mdax mdaxp"),L=e.filter(x=>x.className==="mdax");
    /* the bands are placed by transform only (CI perf): left / top / length are read from translate(...) scaleX|Y(...), the other side is the fixed size */
    const geom=e=>{const m=/^translate\((-?[\d.]+)px, ?(-?[\d.]+)px\)(?: scale[XY]\(([\d.]+)\))?/.exec(e.style.transform)||[];return{x:+m[1],y:+m[2],n:+m[3]}},G1=t&&geom(t),G2=p&&geom(p);
    ok(t&&vis(t)&&G1.x===0&&G1.n===160&&t.style.width==="1px"&&G1.y===640&&t.style.height==="28px","A1 time band over the time axis: x 0..160, the 28 px strip under the plot",[t&&t.style.cssText]);
    ok(p&&vis(p)&&G2.x===1000&&p.style.width==="60px"&&Math.round(G2.y)===220&&Math.round(G2.n)===80&&p.style.height==="1px","A2 price band over the price axis: y 220..300, the 60 px strip right of the plot",[p&&p.style.cssText]);
    const txt=L.filter(vis).map(x=>x.textContent);ok(txt.length===4&&txt[0]==="Fri 11 Dec '26 01:00"&&txt[1]==="Fri 11 Dec '26 06:00","A3 start and end dates as the chart writes them (weekday, 2-digit day, month, '2-digit year, intraday time)",txt);
    ok(txt[2]===P.ev("exPxFmt(1.0990)")&&txt[3]===P.ev("exPxFmt(1.0950)"),"A4 top and bottom prices via exPxFmt",txt);
    ok(P.ev("md39Date(Date.UTC(2026,1,9)/1000,false)")==="Mon 09 Feb '26","A5 a daily date is 'Mon 09 Feb \\'26' (the screenshot's format)");
    const lab=L.find(x=>x.textContent==="Fri 11 Dec '26 01:00");ok(/background:\s*var\(--accf\)/.test(lab.style.cssText)&&/color:\s*var\(--onacc\)/.test(lab.style.cssText)&&/color-mix\(in srgb,\s*var\(--acc\)/.test(t.style.cssText),"A6 filled labels (--accf) and translucent bands (--acc), tokens only");
    P.ev("drwSel(DRW.hosts.ex,null)");ok(ax().every(x=>!vis(x)),"A7 deselected: all hidden");
    sel(P,"c");ok(!vis(P.$$(".mdaxt")[0])&&vis(P.$$(".mdaxp")[0]),"A8 a horizontal line lights only the price axis");sel(P,"v");ok(vis(P.$$(".mdaxt")[0])&&!vis(P.$$(".mdaxp")[0]),"A9 a vertical line lights only the time axis");
    P.ev("DK.drw.a.t1=__T.bars[10].time;DK.drw.a.t2=__T.bars[20].time;DRW.ver++");sel(P,"a");ok(!vis(P.$$(".mdaxt")[0])&&P.$$(".mdax").filter(x=>vis(x)&&/\d{2}:\d{2}$/.test(x.textContent)).length===0&&vis(P.$$(".mdaxp")[0]),"A10 a rectangle left of the screen: no time band or dates, the price band stays");
    P.ev("DK.drw.a.t1=__T.bars[100].time;DK.drw.a.t2=__T.bars[120].time;DRW.ver++");sel(P,"a");ok(vis(P.$$(".mdaxt")[0]),"A11 back on screen: shown again");
    P.ev("DK.drw.a.tfs=['h1'];DRW.ver++;drwRender(DRW.hosts.ex,true)");ok(!vis(P.$$(".mdaxt")[0])&&!vis(P.$$(".mdaxp")[0])&&P.ev("DRW.hosts.ex.bar.hidden"),"A12 a drawing that is not drawn on this timeframe: bands and toolbar hidden");
    P.ev("DK.drw.a.tfs=['m15'];DRW.ver++;drwRender(DRW.hosts.ex,true)");ok(vis(P.$$(".mdaxt")[0])&&!P.ev("DRW.hosts.ex.bar.hidden"),"A13 and shown again when the timeframe matches");
    P.ev("delete DK.drw.a.tfs;DK.drw.a.t1=__T.bars[199].time+3600;DK.drw.a.t2=__T.bars[199].time+7200;EX.rp={t:__T.bars[100].time};DRW.ver++;drwRender(DRW.hosts.ex,true)");ok(!vis(P.$$(".mdaxt")[0]),"A14 Replay on and the drawing is after the replay candle: hidden");
    P.ev("EX.rp=null;DK.drw.a.t1=__T.bars[100].time;DK.drw.a.t2=__T.bars[120].time;DRW.ver++;drwRender(DRW.hosts.ex,true)");
    P.ev("DRW.hide=true;drwRender(DRW.hosts.ex,true)");ok(!vis(P.$$(".mdaxt")[0]),"A15 'hide all drawings' hides the highlight");P.ev("DRW.hide=false;drwRender(DRW.hosts.ex,true)");
    sel(P,"q1");ok(P.$$(".rr2ax").filter(vis).length===3&&vis(P.$$(".mdaxt")[0])&&vis(P.$$(".mdaxp")[0]),"A16 a position lights both axes, with a price label for target, entry and stop (RR2)");
    ok(!P.errs.length,"A17 no page errors",P.errs);P.close()}
  /* ---------- T toolbar ---------- */
  {const P=await world();sel(P,"a");const B=bar(P);
    ok(B.classList.contains("mdftb")&&B.getAttribute("role")==="toolbar"&&!B.hidden,"T1 the selected rectangle shows the floating toolbar (the .mdftb look)");
    const ctl=[...B.querySelectorAll("[data-mdt]")].map(x=>x.dataset.mdt);ok(JSON.stringify(ctl)==='["tpl","line","fill","txt","lw","ls","set","lock","del","more"]',"T2 controls in the screenshot's order: template, line colour, fill colour, text, width, style, settings, (alert), lock, delete, more",ctl);
    ok(B.querySelector(".mdgrip")&&B.querySelector('[data-mdt="lw"]').textContent.trim()==="1px","T3 grip first; the width button shows the width ('1px')");
    ok(parseFloat(B.style.top)===172&&B.style.left!==""&&parseFloat(B.style.left)>=8,"T4 placed above the drawing (top 172 = 220 - 36 - 12) and horizontally centred on it, clamped inside the chart",[B.style.left,B.style.top]);
    sel(P,"c");const hl=bar(P);ok(parseFloat(hl.style.left)>=8&&parseFloat(hl.style.left)+430<=1000,"T4b a full-width line: the toolbar is clamped inside the chart",hl.style.left);
    P.ev("DK.drw.a.p1=1.1090;DK.drw.a.p2=1.1050;DRW.ver++");sel(P,"a");ok(parseFloat(bar(P).style.top)>=8,"T4c a drawing at the top edge: the toolbar stays inside (top >= 8)",bar(P).style.top);P.ev("DK.drw.a.p1=1.0990;DK.drw.a.p2=1.0950;DRW.ver++");sel(P,"a");
    /* each control patches its field and undoes with one step */
    const step=async(m,fn,chk)=>{const h=hist(P),before=JSON.stringify(O(P,"a"));await fn();ok(chk(O(P,"a"))&&hist(P)===h+1,m,[O(P,"a"),hist(P)-h]);await undo(P);ok(JSON.stringify(O(P,"a"))===before,m+" -> undo restores the exact object")};
    await clickEl(P,btn(P,"line"));ok(bar(P).querySelector(".mdpal")&&bar(P).querySelectorAll(".mdpal .mdsw button").length===8&&bar(P).querySelector('.mdpal [data-dbr="lo"]'),"T5 the line colour opens a popover: the 8 palette colours and line opacity");
    await step("T6 a palette colour sets color",async()=>clickEl(P,bar(P).querySelector('.mdpal [data-dbc="#f23645"]')),o=>o.color==="#f23645");
    await clickEl(P,btn(P,"line"));await clickEl(P,btn(P,"fill"));ok(bar(P).querySelector('.mdpal [data-dbr="fo"]')&&!bar(P).querySelector('.mdpal [data-dbr="lo"]')&&P.$$(".mdpal").length===1,"T7 the fill colour opens its own popover (palette + fill opacity), one popover at a time");
    await step("T8 fill opacity sets fo",async()=>{const i=bar(P).querySelector('.mdpal [data-dbr="fo"]');i.value="55";i.dispatchEvent(new P.w.Event("input",{bubbles:true}));i.dispatchEvent(new P.w.Event("change",{bubbles:true}));await sleep(5)},o=>o.fo===0.55);
    sel(P,null);sel(P,"a");await clickEl(P,btn(P,"line"));await step("T9 line opacity sets lo",async()=>{const i=bar(P).querySelector('.mdpal [data-dbr="lo"]');i.value="40";i.dispatchEvent(new P.w.Event("input",{bubbles:true}));i.dispatchEvent(new P.w.Event("change",{bubbles:true}));await sleep(5)},o=>o.lo===0.4);
    ok(bar(P).querySelector('.mdpal [data-dbod]')&&bar(P).querySelector('.mdpal [data-dbor]'),"T9b 'use as default for new rectangles' and 'back to the default' are in the popover");
    sel(P,null);sel(P,"a");await clickEl(P,btn(P,"fill"));ok(bar(P).querySelectorAll(".mdpal [data-ci4fc]").length===9&&!bar(P).querySelector(".mdpal [data-dbc]")&&bar(P).querySelector('.mdpal [data-ci4fc=""]').getAttribute("aria-pressed")==="true","T9c the fill colour popover: 8 palette colours plus 'same as the line' (pressed while no fc), its own swatches (not the line colour's)");
    const fcA=bar(P).querySelectorAll(".mdpal [data-ci4fc]")[1].dataset.ci4fc,colA=O(P,"a").color;
    await step("T9d a fill swatch sets fc and leaves the line colour alone",async()=>clickEl(P,bar(P).querySelectorAll(".mdpal [data-ci4fc]")[1]),o=>o.fc===fcA&&o.color===colA);
    await clickEl(P,bar(P).querySelectorAll(".mdpal [data-ci4fc]")[1]);{const sv=P.ev("(function(){drwRender(DRW.hosts.ex,true);return DRW.hosts.ex.svg.innerHTML})()"),m=/<rect class="fill" data-did="a"[^>]*fill="([^"]*)"[^>]*stroke="([^"]*)"/.exec(sv);ok(m&&m[1]===P.ev("u4("+JSON.stringify(fcA)+")")&&m[2]!==m[1],"T9e the rectangle's fill uses fc and its stroke keeps the line colour",m&&m.slice(1))}
    ok(bar(P).querySelector(".mdpal [data-ci4fc]:not([data-ci4fc=''])[aria-pressed=true]")&&!!bar(P).querySelector(".mdpal [data-dbr='fo']"),"T9f the chosen fill colour shows pressed, the fill opacity slider stays");
    await step("T9g 'same as the line' removes fc (one undo step; the next fill follows the line colour again)",async()=>{await clickEl(P,bar(P).querySelector('.mdpal [data-ci4fc=""]'))},o=>o.fc===undefined);
    await undo(P);ok(O(P,"a").fc===undefined,"T9h undoing the fill colour restores the object with no fc");P.ev("mdMenu.close()");sel(P,null);sel(P,"a");
    sel(P,null);sel(P,"a");await clickEl(P,btn(P,"txt"));const ti=bar(P).querySelector("[data-mdtx]");ok(!!ti&&P.d.activeElement===ti,"T10 the T button opens an inline text input and focuses it");
    await step("T11 the text commits to txt (and not to text)",async()=>{ti.value="Supply";ti.dispatchEvent(new P.w.Event("input",{bubbles:true}));ok(O(P,"a").txt===undefined,"T11a typing alone changes nothing yet");ti.dispatchEvent(new P.w.Event("change",{bubbles:true}));await sleep(5)},o=>o.txt==="Supply"&&o.text==="");
    ok(/Supply/.test(P.ev("(function(){DK.drw.a.txt='Supply';DRW.ver++;drwRender(DRW.hosts.ex,true);return DRW.hosts.ex.svg.innerHTML})()"))&&/>Supply</.test(P.ev("DRW.hosts.ex.svg.innerHTML")),"T11b the text is drawn in the rectangle");P.ev("delete DK.drw.a.txt;DRW.ver++");sel(P,null);sel(P,"a");
    await clickEl(P,btn(P,"lw"));ok(mrows(P).join()==="1px,2px,3px,4px","T12 line width menu: 1-4 px",mrows(P));
    await step("T13 4px sets lw",async()=>mclick(P,"4px"),o=>o.lw===4);
    await clickEl(P,btn(P,"lw"));await mclick(P,"3px");ok(btn(P,"lw").textContent.trim()==="3px"&&/stroke-width="3"/.test(P.ev("DRW.hosts.ex.svg.innerHTML")),"T13b the button shows '3px' and the SVG strokes at 3 px");await undo(P);
    await clickEl(P,btn(P,"ls"));ok(mrows(P).join()==="Solid,Dashed,Dotted","T14 line style menu",mrows(P));
    await step("T15 Dashed sets ls 1",async()=>mclick(P,"Dashed"),o=>o.ls===1);await clickEl(P,btn(P,"ls"));await mclick(P,"Dotted");ok(O(P,"a").ls===2&&/stroke-dasharray="1.5 3.5"/.test(P.ev("DRW.hosts.ex.svg.innerHTML")),"T15b Dotted sets ls 2 and reaches the SVG");await undo(P);
    await step("T16 lock toggles lock",async()=>clickEl(P,btn(P,"lock")),o=>o.lock===true);await clickEl(P,btn(P,"lock"));ok(btn(P,"lock").getAttribute("aria-pressed")==="true","T16b the lock button shows pressed when locked");await clickEl(P,btn(P,"lock"));
    await clickEl(P,btn(P,"set"));ok(P.ev("mdDlg.isOpen()")&&/Rectangle settings/.test(P.$(".mddt").textContent),"T17 the settings button opens the settings dialog");P.ev("mdDlg.close()");
    const hd=hist(P);await clickEl(P,btn(P,"del"));ok(!O(P,"a")&&P.ev("DRW.hosts.ex.sel")===null&&hist(P)===hd+1&&bar(P).hidden,"T18 delete removes it, deselects, hides the toolbar, one undo step");await undo(P);ok(!!O(P,"a"),"T18b Cmd+Z brings it back");sel(P,"a");
    ok(!btn(P,"alert"),"T19 no add-alert button while MDX.addAlert is not defined (no dead control)");
    P.w.__al=[];P.ev("MDX.addAlert=a=>__al.push(a)");sel(P,null);sel(P,"a");ok(!!btn(P,"alert"),"T19b with MDX.addAlert the button is there");
    /* more menu */
    await clickEl(P,btn(P,"more"));ok(mrows(P).join()==="Clone,Copy,Visual order,Visibility on intervals,Hide","T20 the ... menu: Clone, Copy, Visual order, Visibility on intervals, Hide (+ Object tree when it exists)",mrows(P));P.ev("mdMenu.close()");
    P.ev("MDX.objectTree=()=>{window.__ot=(window.__ot||0)+1}");await clickEl(P,btn(P,"more"));ok(mrows(P).pop()==="Object tree","T20b Object tree is listed when MDX.objectTree exists");await mclick(P,"Object tree");ok(P.ev("window.__ot")===1,"T20c and calls it");P.ev("MDX.objectTree=null");
    /* template */
    await clickEl(P,btn(P,"tpl"));ok(mrows(P).join()==="Save as…,Default look","T21 template menu with no saved template: Save as…, Default look",mrows(P));
    P.ev("DK.drw.a.color='#f23645';DK.drw.a.lw=3;DK.drw.a.ls=1;DK.drw.a.fo=.4;DRW.ver++");await mclick(P,"Save as…");ok(P.ev("mdDlg.isOpen()"),"T22 Save as… opens a name dialog");
    const inp=P.$(".mddlg .ci4i");inp.value="Supply";P.$(".mddlg [data-ci4=ok]").dispatchEvent(new P.w.MouseEvent("click",{bubbles:true}));await P.settle(1);
    const tp=P.ev("JSON.stringify(md39Tpls('rect'))");ok(JSON.parse(tp).Supply&&JSON.parse(tp).Supply.color==="#f23645"&&JSON.parse(tp).Supply.lw===3&&JSON.parse(tp).Supply.ls===1&&JSON.parse(tp).Supply.fo===.4,"T23 the look is saved by name under its drawing type in settings/chart drwTpl",tp);
    ok(JSON.stringify(P.claude.store["settings/chart"].drwTpl.rect)===JSON.stringify(JSON.parse(tp)),"T23b and written to settings/chart");
    P.ev("DK.drw.q2={id:'q2',type:'rect',sym:'EURUSD',t1:__T.bars[130].time,p1:1.097,t2:__T.bars[150].time,p2:1.094,text:''};DRW.ver++");sel(P,"q2");await clickEl(P,btn(P,"tpl"));ok(mrows(P).indexOf("Supply")>=0&&mrows(P).indexOf("Delete template")>=0,"T24 the saved template is listed for another rectangle",mrows(P));
    await mclick(P,"Supply");const q2=O(P,"q2");ok(q2.color==="#f23645"&&q2.lw===3&&q2.ls===1&&q2.fo===.4&&q2.tpl==="Supply","T25 applying it sets color, lw, ls, fo (and the template name)",q2);await undo(P);ok(O(P,"q2").color===undefined&&O(P,"q2").tpl===undefined,"T25b one Cmd+Z undoes the apply");
    sel(P,"b");await clickEl(P,btn(P,"tpl"));ok(mrows(P).indexOf("Supply")<0,"T26 templates are per drawing type (a trend line does not list the rectangle's)");P.ev("mdMenu.close()");
    sel(P,"q2");await clickEl(P,btn(P,"tpl"));await mclick(P,"Delete template");await mclick(P,"Supply",1);await P.settle(1);ok(!JSON.parse(P.ev("JSON.stringify(md39Tpls('rect'))")).Supply&&!(P.claude.store["settings/chart"].drwTpl.rect||{}).Supply,"T27 a template can be deleted");
    /* old selection bar: control mapping */
    const old=['data-dbc (8 colour swatches)','data-dbt (label / text input)','data-dbr lo','data-dbr fo','data-dbod (use as default)','data-dbor','data-dbl (lock)','data-dbd (delete)','data-wzt (Watch)'];
    sel(P,"a");await clickEl(P,btn(P,"line"));const has1=[bar(P).querySelectorAll("[data-dbc]").length===8,!!bar(P).querySelector('[data-dbr="lo"]'),!!bar(P).querySelector("[data-dbod]"),!!bar(P).querySelector("[data-dbor]")];
    await clickEl(P,btn(P,"fill"));const has2=[!!bar(P).querySelector('[data-dbr="fo"]')];await clickEl(P,btn(P,"fill"));
    ok(has1.concat(has2).every(Boolean)&&!!btn(P,"txt")&&!!btn(P,"lock")&&!!btn(P,"del")&&!!bar(P).querySelector("[data-wzt]"),"T28 every control of the old bar exists in the new toolbar: colour swatches, label (T), opacity (line, fill, defaults), lock, delete, Watch zone (rectangle)",[has1,has2]);
    sel(P,"f");ok(!!bar(P).querySelector('[data-dbf="f705"]')&&!!bar(P).querySelector('[data-dbf="fext"]')&&!btn(P,"fill")===false,"T29 a fib keeps its 0.705 and Extensions chips and has a fill control");
    await step2(P,"f");
    sel(P,"x");ok(!!bar(P).querySelector("[data-mdtx][data-dbt]")&&P.d.activeElement!==null,"T30 a text drawing shows its text input straight away");
    sel(P,"b");ok(!btn(P,"fill")&&!bar(P).querySelector("[data-wzt]"),"T31 a trend line has no fill control and no Watch");
    /* grip drag */
    sel(P,"a");const par=P.w.eval("DRW.hosts.ex.svg.parentNode"),bb=bar(P);const rect=(el,r)=>{el.getBoundingClientRect=()=>({left:r[0],top:r[1],width:r[2],height:r[3],right:r[0]+r[2],bottom:r[1]+r[3],x:r[0],y:r[1]})};
    rect(par,[0,0,1000,700]);const bl=parseFloat(bb.style.left),bt0=parseFloat(bb.style.top);rect(bb,[bl,bt0,430,36]);const gr=bb.querySelector(".mdgrip"),pe=(t,x,y,tg)=>(tg||P.w).dispatchEvent(new P.w.MouseEvent(t,{bubbles:true,clientX:x,clientY:y,button:0}));
    pe("pointerdown",bl+5,bt0+5,gr);pe("pointermove",bl+105,bt0+55);await sleep(60);pe("pointerup",bl+105,bt0+55);
    ok(Math.abs(parseFloat(bb.style.left)-(bl+100))<1&&Math.abs(parseFloat(bb.style.top)-(bt0+50))<1&&P.ev("!!DRW.hosts.ex.mdPos"),"T32 dragging the grip moves the toolbar (clamped to the chart) and remembers it",[bb.style.left,bb.style.top]);
    const kept=bb.style.left;await clickEl(P,btn(P,"lock"));await clickEl(P,btn(P,"lock"));ok(bar(P).style.left===kept,"T33 a change does not move the dragged toolbar");
    sel(P,"b");sel(P,"a");ok(bar(P).style.left!==kept||P.ev("DRW.hosts.ex.mdPos")===null,"T34 selecting something else forgets the dragged position");
    /* Delete / Backspace / Esc with a popover or menu open */
    sel(P,"a");await clickEl(P,btn(P,"line"));let e=kd(P,{key:"Delete",code:"Delete"});ok(e.defaultPrevented&&!!O(P,"a")&&!bar(P).querySelector(".mdpal"),"T35 Delete with a popover open only closes the popover (the drawing stays)");
    await clickEl(P,btn(P,"lw"));e=kd(P,{key:"Backspace",code:"Backspace"});ok(!!O(P,"a")&&!P.ev("mdMenu.isOpen()")&&P.ev("DRW.hosts.ex.sel")==="a","T36 Backspace with a menu open only closes the menu (the drawing stays selected)");
    await clickEl(P,btn(P,"line"));e=kd(P,{key:"Escape"});ok(!bar(P).querySelector(".mdpal")&&P.ev("DRW.hosts.ex.sel")==="a","T37 Esc closes the popover first, the drawing stays selected");e=kd(P,{key:"Escape"});ok(P.ev("DRW.hosts.ex.sel")===null,"T37b a second Esc deselects (as before)");
    sel(P,"a");await clickEl(P,btn(P,"txt"));const ti2=bar(P).querySelector("[data-mdtx]");e=kd(P,{key:"Backspace",code:"Backspace"},ti2);ok(!!O(P,"a"),"T38 Backspace inside the text input edits the text, never deletes the drawing");
    kd(P,{key:"Escape"},ti2);ok(P.ev("DRW.hosts.ex.sel")==="a"&&!bar(P).querySelector("[data-mdtx]"),"T38b Esc in the text input closes it, the drawing stays");
    P.d.body.dispatchEvent(new P.w.Event("pointerdown",{bubbles:true}));await clickEl(P,btn(P,"line"));P.d.body.dispatchEvent(new P.w.Event("pointerdown",{bubbles:true}));ok(!bar(P).querySelector(".mdpal"),"T39 a click outside closes the popover");
    sel(P,"a");kd(P,{key:"Delete",code:"Delete"});ok(!O(P,"a"),"T40 Delete with nothing open still removes the selected drawing (as before)");await undo(P);
    /* RR2: positions use the floating toolbar, with M28's price boxes, R buttons, lock and delete */
    sel(P,"q1");const pb=bar(P);ok(pb.classList.contains("mdftb")&&pb.classList.contains("rr2tb")&&pb.querySelector("[data-drr]")&&pb.querySelector("[data-drq]")&&pb.querySelector("[data-dbl]")&&pb.querySelector("[data-dbd]"),"T41 a position's floating toolbar keeps entry / stop / target, 1R-3R, lock and delete (RR2)");
    sel(P,"a");ok(bar(P).classList.contains("mdftb"),"T42 and back to a drawing: the toolbar again");sel(P,null);ok(!bar(P).classList.contains("mdftb")&&bar(P).hidden,"T43 nothing selected: the bar is hidden and unstyled");
    ok(!P.errs.length,"T44 no page errors",P.errs);P.close()}
  async function step2(P,id){/* the fib chips patch with the engine's own undo step */const h=hist(P);const b=bar(P).querySelector('[data-dbf="f705"]');await clickEl(P,b);ok(O(P,id).f705===true&&hist(P)===h+1,"T29b the 0.705 chip toggles f705, one undo step");await undo(P)}
  /* ---------- M menu ---------- */
  {const P=await world();ok(P.ev("typeof MDX.drawingMenu")==="function","M0 MDX.drawingMenu is defined");
    ctx(P,"a");ok(P.ev("DRW.hosts.ex.sel")==="a","M1 the right-click selects the drawing first");
    ok(mrows(P).join("|")==="Template|Visual order|Visibility on intervals|Clone|Copy|Lock|Hide|Remove|Settings…","M2 the rectangle's menu (no Add alert / Object tree while those features are not defined)",mrows(P));
    const rows=[...P.$$("#mdLayer .mdpop .mdi")],key=l=>{const r=rows.find(x=>x.querySelector(".mdlb").textContent===l);return r&&r.querySelector(".mdky")&&r.querySelector(".mdky").textContent};
    ok(key("Clone")==="\u2318 Drag"&&key("Copy")==="\u2318 C"&&key("Remove")==="\u232b"&&P.$$("#mdLayer .mdsep").length===3,"M3 shortcuts: Clone ⌘ Drag, Copy ⌘ C, Remove ⌫; three separators",[key("Clone"),key("Copy"),key("Remove"),P.$$("#mdLayer .mdsep").length]);
    ok(rows.filter(r=>r.getAttribute("aria-haspopup")==="true").map(r=>r.querySelector(".mdlb").textContent).join()==="Template,Visual order,Visibility on intervals","M4 submenus: Template, Visual order, Visibility on intervals");
    await mclick(P,"Visual order");ok(mall(P)[1].join()==="Bring to front,Bring forward,Send backward,Send to back","M5 Visual order: Bring to front, Bring forward, Send backward, Send to back",mall(P));P.ev("mdMenu.close()");
    ctx(P,"a");await mclick(P,"Visibility on intervals");ok(mall(P)[1].join()==="All,1m,5m,15m,1H,4H,D,W,M","M6 Visibility on intervals: All and the 8 timeframes",mall(P));ok(P.$$("#mdLayer .mdpop")[1].querySelectorAll('[aria-checked="true"]').length===9,"M6b a drawing with no restriction shows All and every interval checked");P.ev("mdMenu.close()");
    P.w.__al=[];P.ev("MDX.addAlert=a=>__al.push(a);MDX.objectTree=()=>{window.__ot=(window.__ot||0)+1}");ctx(P,"a");
    ok(mrows(P)[0]==="Add alert on rectangle…"&&mrows(P).indexOf("Object tree")===4&&mrows(P).length===11,"M7 with CI2's pieces defined the menu gains 'Add alert on rectangle…' (first, ⌥ A) and 'Object tree'",mrows(P));
    ok(P.$$("#mdLayer .mdpop .mdky")[0].textContent==="\u2325 A","M7b the alert row shows ⌥ A");
    await mclick(P,"Add alert on rectangle…");ok(P.ev("mdDlg.isOpen()")&&/Add alert on rectangle/.test(P.$(".mddt").textContent)&&P.$$(".mddlg .ci4r").length===2,"M8 a rectangle asks: top or bottom price",P.$$(".mddlg .ci4r").map(x=>x.textContent));
    P.$$(".mddlg input[type=radio]")[1].checked=true;P.$(".mddlg [data-ci4=ok]").dispatchEvent(new P.w.MouseEvent("click",{bubbles:true}));await sleep(5);const al=P.ev("JSON.stringify(__al)");ok(JSON.parse(al).length===1&&JSON.parse(al)[0].price===1.095&&JSON.parse(al)[0].sym==="EURUSD"&&JSON.parse(al)[0].did==="a","M9 the chosen price goes to MDX.addAlert({sym, price, label, did})",al);
    ctx(P,"c");await mclick(P,"Add alert on horizontal line…");ok(JSON.parse(P.ev("JSON.stringify(__al)")).length===2&&JSON.parse(P.ev("JSON.stringify(__al)"))[1].price===1.097,"M10 a horizontal line alerts at its price with no question");
    ctx(P,"v");ok(mrows(P).indexOf("Add alert on vertical line…")<0,"M11 a vertical line has no price: no alert row");P.ev("mdMenu.close()");
    ctx(P,"a");await mclick(P,"Object tree");ok(P.ev("window.__ot")===1,"M12 Object tree calls MDX.objectTree");
    /* Delete / Backspace with the menu open */
    ctx(P,"a");let e=kd(P,{key:"Delete",code:"Delete"});ok(e.defaultPrevented&&!P.ev("mdMenu.isOpen()")&&!!O(P,"a")&&P.ev("DRW.hosts.ex.sel")==="a","M13 Delete with the menu open only closes the menu (not the drawing)");
    ctx(P,"a");e=kd(P,{key:"Backspace",code:"Backspace"});ok(!P.ev("mdMenu.isOpen()")&&!!O(P,"a"),"M13b Backspace too");
    ctx(P,"a");await mclick(P,"Remove");ok(!O(P,"a")&&P.ev("DRW.hosts.ex.sel")===null,"M14 Remove deletes it (undoable)");await undo(P);ok(!!O(P,"a"),"M14b Cmd+Z brings it back");
    /* position menu */
    ctx(P,"q1");ok(mrows(P).join("|")==="Add alert on long position…|Object tree|Lock|Remove","M15 a position's menu: alert (entry / stop / target), Object tree, Lock, Remove; no Clone / Copy / Hide / template / order",mrows(P));
    await mclick(P,"Add alert on long position…");ok(P.$$(".mddlg .ci4r").length===3,"M15b the alert asks entry, stop or target",P.$$(".mddlg .ci4r").map(x=>x.textContent));P.ev("mdDlg.close()");
    ok(!P.errs.length,"M16 no page errors",P.errs);P.close()}
  /* ---------- O order, intervals, hide, lock, clone, copy, paste ---------- */
  {const P=await world();const z=id=>O(P,id).z;
    ctx(P,"a");await mclick(P,"Visual order");await mclick(P,"Bring to front",1);const order=Object.values(JSON.parse(P.ev("JSON.stringify(DK.drw)"))).sort((a,b)=>(a.z||0)-(b.z||0)).map(d=>d.id);ok(order[order.length-1]==="a"&&z("a")===7&&hist(P)===1,"O1 Bring to front: last in z order, renumbered 1..7, one undo step",[order,z("a"),hist(P)]);
    ok(JSON.parse(dvu(P)).pop()==="a"&&P.ev("!!DRW.hosts.ex.svg.querySelector('[data-did=a]')"),"O1b and drawn last (on top of the other drawings)",dvu(P));
    await undo(P);ok(z("a")===undefined&&z("b")===undefined,"O1c Cmd+Z restores every z (they were not set before)");
    ctx(P,"b");await mclick(P,"Visual order");await mclick(P,"Send to back",1);ok(z("b")===1&&z("a")===2&&JSON.parse(dvu(P))[0]==="b","O2 Send to back: first",[z("b"),z("a"),dvu(P)]);
    ctx(P,"b");await mclick(P,"Visual order");await mclick(P,"Bring forward",1);ok(z("b")===2&&z("a")===1,"O3 Bring forward: swaps with the next one",[z("b"),z("a")]);
    ctx(P,"b");await mclick(P,"Visual order");await mclick(P,"Send backward",1);ok(z("b")===1&&z("a")===2,"O4 Send backward: swaps back");
    const hz=hist(P);ctx(P,"b");await mclick(P,"Visual order");await mclick(P,"Send to back",1);ok(hist(P)===hz,"O5 already at the back: nothing changes, no undo step",[hz,hist(P)]);
    P.ev("DK.hist.length=0");P.ev("for(const d of Object.values(DK.drw))delete d.z;DRW.ver++");
    /* intervals */
    ctx(P,"a");await mclick(P,"Visibility on intervals");await mclick(P,"15m",1);ok(JSON.stringify(O(P,"a").tfs)==='["m1","m5","h1","h4","d1","w1","mo1"]',"O6 unchecking 15m on a drawing with no restriction: it now shows on the other 7 intervals",O(P,"a").tfs);
    ok(dvu(P).indexOf('"a"')<0&&P.ev("DRW.hosts.ex.sel")===null,"O6b it disappears on 15m (tfs hides it) and is deselected");
    P.ev("EX.tf='h1';DRW.ver++");ok(dvu(P).indexOf('"a"')>=0,"O6c it shows on 1H");P.ev("EX.tf='m15';DRW.ver++");await undo(P);ok(O(P,"a").tfs===undefined&&dvu(P).indexOf('"a"')>=0,"O6d Cmd+Z: back to all intervals");
    ctx(P,"a");await mclick(P,"Visibility on intervals");await mclick(P,"1H",1);ctx(P,"a");await mclick(P,"Visibility on intervals");ok(P.$$("#mdLayer .mdpop")[1]&&P.$$("#mdLayer .mdpop")[1].querySelectorAll('[aria-checked="true"]').length===7,"O7 the submenu shows the current restriction (7 of 9 checked: 1H off, All off)");
    await mclick(P,"All",1);ok(O(P,"a").tfs===undefined,"O8 All removes the restriction");
    /* hide */
    ctx(P,"a");await mclick(P,"Hide");ok(O(P,"a").hid===true&&dvu(P).indexOf('"a"')<0&&P.ev("DRW.hosts.ex.sel")===null&&hist(P)>0,"O9 Hide: hid:true, not drawn, deselected",O(P,"a"));await undo(P);ok(!O(P,"a").hid&&dvu(P).indexOf('"a"')>=0,"O9b Cmd+Z shows it again");
    /* lock */
    ctx(P,"a");await mclick(P,"Lock");ok(O(P,"a").lock===true,"O10 Lock");ctx(P,"a");ok(mrows(P).indexOf("Unlock")>=0,"O10b the item now reads Unlock");await mclick(P,"Unlock");ok(!O(P,"a").lock,"O10c Unlock");
    /* clone via the menu */
    const n0=Object.keys(JSON.parse(P.ev("JSON.stringify(DK.drw)"))).length,h0=hist(P);ctx(P,"a");await mclick(P,"Clone");const ids=Object.keys(JSON.parse(P.ev("JSON.stringify(DK.drw)")));const nid=ids.find(i=>!"abcfxhv".includes(i)&&i!=="q2");const cl=O(P,nid);
    ok(ids.length===n0+1&&cl&&cl.type==="rect"&&cl.t1===bt(P,103)&&cl.t2===bt(P,123)&&cl.p1===1.099&&hist(P)===h0+1&&P.ev("DRW.hosts.ex.sel")===nid&&O(P,"a").t1===bt(P,100),"O11 Clone from the menu: a copy 3 bars to the right, selected, original untouched, one undo step",[cl,hist(P)-h0]);
    await undo(P);ok(!O(P,nid)&&!!O(P,"a"),"O11b Cmd+Z removes the copy");
    /* Cmd-drag clone */
    sel(P,"a");const h1=hist(P);drag(P,'rect.fill[data-k="move"]',80,260,160,240,{metaKey:true});const ids2=Object.keys(JSON.parse(P.ev("JSON.stringify(DK.drw)")));const cid=ids2.find(i=>!"abcfxhvq2".includes(i)||(i.length>2));const c2=O(P,cid);
    ok(ids2.length===n0+1&&c2&&c2.t1===bt(P,110)&&c2.t2===bt(P,130)&&O(P,"a").t1===bt(P,100)&&O(P,"a").t2===bt(P,120),"O12 Cmd+drag: the copy moves (+10 bars), the original stays",[c2&&c2.t1,O(P,"a").t1]);
    ok(hist(P)===h1+1&&P.ev("DRW.hosts.ex.sel")===cid,"O12b one undo step for the whole clone-and-move, the copy is selected",[hist(P)-h1]);await undo(P);ok(!O(P,cid)&&JSON.stringify(O(P,"a")).indexOf('"t1":'+bt(P,100))>0,"O12c Cmd+Z removes the copy and nothing else");
    sel(P,"a");const h2=hist(P),k0=Object.keys(JSON.parse(P.ev("JSON.stringify(DK.drw)"))).length;drag(P,'rect.fill[data-k="move"]',80,260,82,261,{metaKey:true});ok(Object.keys(JSON.parse(P.ev("JSON.stringify(DK.drw)"))).length===k0&&hist(P)===h2,"O12d Cmd+click without a drag makes no copy and no undo step");
    P.ev("DK.drw.a.lock=true;DRW.ver++");sel(P,null);sel(P,"a");drag(P,'rect.fill[data-k="move"]',80,260,160,240,{metaKey:true});ok(Object.keys(JSON.parse(P.ev("JSON.stringify(DK.drw)"))).length===k0,"O12e a locked drawing is not cloned by Cmd+drag");P.ev("DK.drw.a.lock=false;DRW.ver++");
    /* copy / paste */
    ok(P.ev("MDX.clip")===null,"O13 MDX.clip starts empty");sel(P,"a");kd(P,{key:"c",code:"KeyC",metaKey:true});const clip=JSON.parse(P.ev("JSON.stringify(MDX.clip)"));ok(clip&&clip.kind==="drawing"&&clip.obj.id==="a"&&clip.obj.type==="rect","O14 Cmd+C copies the selected drawing into MDX.clip {kind:'drawing', obj}",clip);
    P.ev("DK.drw.a.p1=1.1;DRW.ver++");ok(JSON.parse(P.ev("JSON.stringify(MDX.clip)")).obj.p1===1.099,"O14b the clip is a deep copy");P.ev("DK.drw.a.p1=1.099;DRW.ver++");
    const k1=Object.keys(JSON.parse(P.ev("JSON.stringify(DK.drw)"))).length,h3=hist(P);const e=kd(P,{key:"v",code:"KeyV",metaKey:true});const k2=Object.keys(JSON.parse(P.ev("JSON.stringify(DK.drw)")));
    const pid=P.ev("DRW.hosts.ex.sel");ok(e.defaultPrevented&&k2.length===k1+1&&pid!=="a"&&O(P,pid).t1===bt(P,100)&&O(P,pid).p1===1.099&&hist(P)===h3+1,"O15 Cmd+V pastes a new drawing (new id, same prices and times), selects it, one undo step",[pid,hist(P)-h3]);
    await undo(P);ok(!O(P,pid),"O15b Cmd+Z removes the paste");
    const at=P.ev("MDX.paste({time:__T.bars[150].time,price:1.09})");ok(O(P,at).t1===bt(P,150)&&O(P,at).t2===bt(P,170)&&O(P,at).p1===1.099,"O16 MDX.paste(at) shifts the times so the drawing starts at the cursor time (prices as copied)");
    P.ev("MDX.clip.obj.sym='GBPUSD'");const kk=Object.keys(JSON.parse(P.ev("JSON.stringify(DK.drw)"))).length;ok(P.ev("MDX.paste()")===null&&Object.keys(JSON.parse(P.ev("JSON.stringify(DK.drw)"))).length===kk,"O17 a drawing copied on another symbol is not pasted here (toast says so)");
    P.ev("MDX.clip=null");const kv=kd(P,{key:"v",code:"KeyV",metaKey:true});ok(!kv.defaultPrevented,"O18 Cmd+V with nothing copied is left to the page");
    sel(P,"q1");P.ev("MDX.clip=null");kd(P,{key:"c",code:"KeyC",metaKey:true});ok(P.ev("MDX.clip")===null,"O19 a position is never copied");
    sel(P,"a");const inp=P.d.createElement("input");P.d.body.appendChild(inp);P.ev("MDX.clip=null");kd(P,{key:"c",code:"KeyC",metaKey:true},inp);ok(P.ev("MDX.clip")===null,"O20 Cmd+C inside an input is the browser's own copy");
    /* alt+A */
    P.w.__al=[];P.ev("MDX.addAlert=a=>__al.push(a)");sel(P,"c");const ea=kd(P,{key:"å",code:"KeyA",altKey:true});ok(ea.defaultPrevented&&JSON.parse(P.ev("JSON.stringify(__al)")).length===1&&JSON.parse(P.ev("JSON.stringify(__al)"))[0].did==="c","O21 Option+A with a drawing selected adds an alert on it");
    P.ev("DRW.hosts.ex.sel=null;drwBar(DRW.hosts.ex)");const eb=kd(P,{key:"å",code:"KeyA",altKey:true});ok((!eb.defaultPrevented||/MARKET DESK CI2/.test(HTML))&&JSON.parse(P.ev("JSON.stringify(__al)")).length===1,"O22 with nothing selected CI4's Option+A does nothing (on a build with CI2, CI2's own runs: it may take the key but never adds CI4's alert)");
    P.ev("MDX.addAlert=null");sel(P,"c");const ec=kd(P,{key:"å",code:"KeyA",altKey:true});ok(!ec.defaultPrevented,"O23 without MDX.addAlert the key is not taken");
    ok(P.ev("mdKeys.has('ci4.alert')&&mdKeys.has('ci4.copy')&&mdKeys.has('ci4.paste')&&mdKeys.glyph('ci4.alert')")==="\u2325 A","O24 the keys are in the mdKeys registry (⌥ A glyph)");
    ok(!P.errs.length,"O25 no page errors",P.errs);P.close()}
  /* ---------- D settings dialog ---------- */
  {const P=await world();sel(P,"a");P.ev("MDX.drawingSettings('a')");const d=()=>P.$(".mddlg");
    ok(d()&&/Rectangle settings/.test(P.$(".mddt").textContent)&&P.$$(".ci4tb").map(x=>x.textContent).join()==="Style,Coordinates,Visibility","D1 the dialog has Style, Coordinates, Visibility tabs");
    const f=k=>P.$('.mddlg [data-ci4f="'+k+'"]'),pt=k=>P.$('.mddlg [data-ci4p="'+k+'"]');
    ok(f("lo")&&f("fo")&&f("lw")&&f("ls")&&f("txt")&&P.$$(".mddlg [data-ci4c]").length===8,"D2 Style: colour, line and fill opacity, width, style, text");
    ok(pt("p1").value==="1.09900"&&pt("t1").value==="2026-12-11 01:00"&&pt("p2").value==="1.09500"&&pt("t2").value==="2026-12-11 06:00","D3 Coordinates: the points' prices and ET times",["p1","t1","p2","t2"].map(k=>pt(k).value));
    ok(P.$$(".mddlg [data-ci4v]").length===9&&P.$('.mddlg [data-ci4v="all"]').checked,"D4 Visibility: All + 8 intervals");
    const h0=hist(P);pt("p1").value="abc";P.$(".mddlg [data-ci4=apply]").dispatchEvent(new P.w.MouseEvent("click",{bubbles:true}));ok(P.ev("mdDlg.isOpen()")&&!P.$(".ci4e").hidden&&/Price 1/.test(P.$(".ci4e").textContent)&&hist(P)===h0&&O(P,"a").p1===1.099,"D5 a bad price is refused with a message; the dialog stays and nothing changes",P.$(".ci4e").textContent);
    pt("p1").value="1.1";pt("t1").value="2026-13-40 99:00";P.$(".mddlg [data-ci4=apply]").dispatchEvent(new P.w.MouseEvent("click",{bubbles:true}));ok(P.ev("mdDlg.isOpen()")&&/Time 1/.test(P.$(".ci4e").textContent)&&hist(P)===h0,"D6 an impossible time is refused",P.$(".ci4e").textContent);
    pt("p1").value="-1";pt("t1").value="2026-12-11 01:00";P.$(".mddlg [data-ci4=apply]").dispatchEvent(new P.w.MouseEvent("click",{bubbles:true}));ok(P.ev("mdDlg.isOpen()")&&hist(P)===h0,"D6b a price of 0 or less is refused");
    pt("p1").value="1.1";P.$$(".mddlg [data-ci4v]").forEach(x=>x.checked=false);P.$(".mddlg [data-ci4=apply]").dispatchEvent(new P.w.MouseEvent("click",{bubbles:true}));ok(P.ev("mdDlg.isOpen()")&&hist(P)===h0&&/interval/.test(P.$(".ci4e").textContent),"D7 no interval ticked is refused");
    /* a valid change, in all three tabs: ONE undo step */
    pt("p1").value="1.1000";pt("t1").value="2026-12-11 02:00";P.$$('.mddlg [data-ci4c]')[1].dispatchEvent(new P.w.MouseEvent("click",{bubbles:true}));
    f("lw").value="3";f("ls").value="1";f("txt").value="Zone";const lo=f("lo");lo.value="50";f("fo").value="30";
    P.$$(".mddlg [data-ci4v]").forEach(x=>{x.checked=x.dataset.ci4v==="m15"||x.dataset.ci4v==="h1"});P.$('.mddlg [data-ci4v="all"]').checked=false;
    P.$(".mddlg [data-ci4=apply]").dispatchEvent(new P.w.MouseEvent("click",{bubbles:true}));const o=O(P,"a");
    ok(!P.ev("mdDlg.isOpen()")&&o.p1===1.1&&o.t1===bt(P,104)&&o.color==="#f23645"&&o.lw===3&&o.ls===1&&o.txt==="Zone"&&o.lo===.5&&o.fo===.3&&JSON.stringify(o.tfs)==='["m15","h1"]'&&o.t2===bt(P,120),"D8 Apply writes colour, opacity, width, style, text, prices, times and intervals",o);
    ok(hist(P)===h0+1,"D9 Apply is one undo step",hist(P)-h0);await undo(P);const u=O(P,"a");ok(u.p1===1.099&&u.t1===bt(P,100)&&u.color===undefined&&u.lw===undefined&&u.tfs===undefined&&u.txt===undefined&&u.lo===undefined,"D9b Cmd+Z restores everything at once",u);
    P.ev("MDX.drawingSettings('a')");{const sw=P.$$('.mddlg [data-ci4fc]');ok(sw.length===9,"D9c the settings dialog has a fill colour row (8 colours + same as the line)");const fcv=sw[2].dataset.ci4fc;sw[2].dispatchEvent(new P.w.MouseEvent("click",{bubbles:true}));const h1=hist(P);P.$(".mddlg [data-ci4=apply]").dispatchEvent(new P.w.MouseEvent("click",{bubbles:true}));ok(O(P,"a").fc===fcv&&O(P,"a").color===undefined&&hist(P)===h1+1,"D9d Apply writes fc only (the line colour untouched), one undo step",O(P,"a"));await undo(P);ok(O(P,"a").fc===undefined,"D9e undo removes it");
      P.ev("MDX.drawingSettings('a')");const un=P.$('.mddlg [data-ci4fc=""]');ok(un.getAttribute("aria-pressed")==="true","D9f 'same as the line' is pressed while there is no fc");P.ev("mdDlg.close()")}
    P.ev("MDX.drawingSettings('c')");ok(P.$$("[data-ci4p]").length===1&&P.$("[data-ci4p]").dataset.ci4p==="p"&&!P.$('.mddlg [data-ci4f="fo"]'),"D10 a horizontal line: one price field, no fill opacity");P.ev("mdDlg.close()");
    P.ev("MDX.drawingSettings('v')");ok(P.$$("[data-ci4p]").length===1&&P.$("[data-ci4p]").dataset.ci4p==="t1","D10b a vertical line: one time field");P.ev("mdDlg.close()");
    P.ev("MDX.drawingSettings('h')");ok(P.$$("[data-ci4p]").map(x=>x.dataset.ci4p).join()==="p1,t1,p2,t2,off","D10c a channel also has its width");P.ev("mdDlg.close()");
    P.ev("MDX.drawingSettings('a')");P.$$(".ci4tb")[2].dispatchEvent(new P.w.MouseEvent("click",{bubbles:true}));ok(P.$('.ci4s[data-s="vis"]').hidden===false&&P.$('.ci4s[data-s="style"]').hidden===true,"D11 the tabs switch the panels");
    kd(P,{key:"Escape"},P.$(".mddlg"));ok(!P.ev("mdDlg.isOpen()"),"D12 Esc closes the dialog without applying");
    const cx=P.ev("(function(){const H=DRW.hosts.ex;MDX.drawingSettings('q1');return mdDlg.isOpen()})()");ok(!cx,"D13 positions have no drawing-settings dialog (their M28 bar edits them)");
    ok(!P.errs.length,"D14 no page errors",P.errs);P.close()}
  /* ---------- Z no raw market code on screen (T-53: every market printed as text goes through mkName) ---------- */
  {const P=await world();P.ev("PV.by['HL:xyz:XYZ100']={id:'HL:xyz:XYZ100',coin:'xyz:XYZ100',name:'Nasdaq 100',short:'NQ',group:'Indices',dex:'xyz'};EX.sym='HL:xyz:XYZ100';DK.drw.a.sym='HL:xyz:XYZ100';DRW.ver++;drwRender(DRW.hosts.ex,true)");
    const bad=[];const scan=tag=>{for(const el of P.$$("body *")){if(el.tagName==="SCRIPT"||el.tagName==="STYLE")continue;for(const at of ["title","aria-label","placeholder","value"]){const v=el.getAttribute&&el.getAttribute(at);if(v&&/HL:/.test(v))bad.push(tag+" ["+at+"] "+v.slice(0,80))}
      for(const n of el.childNodes)if(n.nodeType===3&&/HL:/.test(n.textContent))bad.push(tag+" text "+n.textContent.trim().slice(0,80));if(el.value&&/HL:/.test(el.value))bad.push(tag+" value "+el.value.slice(0,60))}};
    sel(P,"a");scan("selected: toolbar, handles, axis labels");ctx(P,"a");scan("drawing menu");P.ev("mdMenu.close()");
    P.ev("MDX.copy('a')");scan("copy toast");P.ev("EX.sym='EURUSD'");P.ev("MDX.paste(null)");scan("paste refused toast");P.ev("EX.sym='HL:xyz:XYZ100'");
    P.ev("MDX.drawingSettings('a')");scan("settings dialog");P.ev("mdDlg.close()");
    ok(bad.length===0,"Z1 a drawing on a perp: no HL:... code in the toolbar, the drawing menu, the settings dialog or the copy / paste toasts",bad.slice(0,4));
    ok(P.errs.length===0,"Z2 0 page errors",P.errs);P.close()}
  /* ---------- U unselected byte-identical ---------- */
  {const PB=await page({html:BHTML}),PC=await page();for(const P of [PB,PC])P.ev(SETUP("t"));
    const types=[...(/const DT=\{([\s\S]*?)\};\n/.exec(BHTML)[1].matchAll(/(\w+):\[/g))].map(m=>m[1]).filter(k=>k!=="long"&&k!=="short");
    const sv=(P,sl,extra)=>P.ev("(function(){const H=__T.H,T=__T;(window.__ids||[]).forEach(o=>dkDrop(o));window.__ids=[];"+JSON.stringify(types)+".forEach((t,i)=>{const o=Object.assign({id:'d'+i,type:t,sym:'EURUSD',t1:T.bars[110+i*3].time,p1:1.0990-i*0.0004,t2:T.bars[140+i*3].time,p2:1.0930-i*0.0004,p:1.0960,color:i%2?'#f23645':undefined,text:i%3?'':'label '+i,off:0.002},"+JSON.stringify(extra||{})+");dkPut(o);__ids.push(o)});H.sel="+JSON.stringify(sl||null)+";drwRender(H,true);return H.svg.innerHTML})()");
    const strip=s=>s.replace(/<circle class="pt" data-did="[^"]*" data-k="[^"]*" cx="[^"]*" cy="[^"]*" r="12" fill="transparent" stroke="none"><\/circle>/g,""),rm=s=>s.replace(/<circle class="pt"[^>]*><\/circle>|<circle class="mdh"[^>]*><\/circle>|<rect class="mdh"[^>]*><\/rect>|<line class="hit"[^>]*data-k="e[tp][12]"[^>]*><\/line>/g,"");
    {const a=sv(PB,null),b=sv(PC,null);ok(a.length>2000&&a===b,"U1 all "+types.length+" types, nothing selected: SVG byte-identical to the CI1 build ("+a.length+" chars)")}
    for(const [sl,why] of [["d0","trend"],["d3","hline"],["d6","arrow"],["d7","fib"],["d9","channel"],["d10","text"],["d11","prange"],["d12","drange"]]){const a=sv(PB,sl),b=strip(sv(PC,sl));ok(a===b,"U2 "+why+" selected: the CI1 SVG plus only the 12 px grab circles",a===b?"":[a.length,b.length])}
    {const a=sv(PB,"d8"),b=sv(PC,"d8");ok(a!==b&&b.indexOf('class="mdh"')>0&&rm(a)===rm(b),"U3 the rectangle selected differs only by its handles and edge bands (the same SVG without them)",[rm(a).length,rm(b).length])}
    for(const extra of [{lo:0.5,fo:0.3},{lw:3,ls:1,txt:"t"},{lo:0.5,fo:0.3,lock:true}]){const a=sv(PB,"d8",extra),b=sv(PC,"d8",extra);if(extra.lock)ok(a===b,"U4 locked rectangle selected: identical to the CI1 build (no handles either way)");else ok(rm(a)===rm(b),"U4 rectangle with "+JSON.stringify(extra)+" selected: only the handles differ",[rm(a).length,rm(b).length])}
    for(const x of [{lo:0.5,fo:0.3},{lo:0.5,lock:true},{lw:2,ls:2,txt:"zz"},{hid:false},{z:3}]){const a=sv(PB,null,x),b=sv(PC,null,x);ok(a===b,"U5 unselected with "+JSON.stringify(x)+": identical to the CI1 build")}
    for(const P of [PB,PC])P.ev("(function(){const H=__T.H;__ids.forEach(o=>dkDrop(o));__ids=[];dkPut({id:'p1',sym:'EURUSD',dir:1,t:__T.bars[150].time,entry:1.0950,sl:1.0930,tp:1.0990,week:'2026-12-07'});dkPut({id:'p2',sym:'EURUSD',dir:-1,t:__T.bars[160].time,entry:1.0980,sl:1.1000,tp:1.0940,week:'2026-12-07'});H.sel='p1';drwRender(H,true)})()");
    for(const P of [PB,PC])P.ev("__T.H.sel=null;drwRender(__T.H,true)");
    {const a=PB.ev("__T.H.svg.innerHTML"),b=PC.ev("__T.H.svg.innerHTML");ok(a.length>500&&a===b,"U6 long and short position, neither selected: SVG byte-identical (RR2 changes a selected or hovered one)",[a.length,b.length])}
    ok(!PC.errs.length&&!PB.errs.length,"U7 no page errors");PB.close();PC.close()}
  /* ---------- R persistence ---------- */
  {const P=await world();sel(P,"a");
    ctx(P,"a");await mclick(P,"Visual order");await mclick(P,"Bring to front",1);P.ev("drwPatch(DRW.hosts.ex,'b',o=>{o.lw=3;o.ls=2;o.txt='Trend';o.tfs=['m15','h1']},'x')");P.ev("drwPatch(DRW.hosts.ex,'c',o=>{o.hid=true},'x')");
    P.ev("DK.drw.a.color='#089981';DK.drw.a.fc='#f23645';DK.drw.a.lw=2;md39TplSave(DRW.hosts.ex,DK.drw.a,'Z')");await P.settle(1);
    const saved={};for(const k of Object.keys(P.claude.store))if(/^(drawings|positions)\//.test(k)||k==="settings/chart")saved[k]=JSON.parse(JSON.stringify(P.claude.store[k]));
    ok(saved["drawings/a"]&&saved["drawings/a"].z===7&&saved["drawings/b"].lw===3&&saved["drawings/b"].ls===2&&saved["drawings/b"].txt==="Trend"&&saved["drawings/c"].hid===true&&saved["drawings/a"].fc==="#f23645"&&saved["settings/chart"].drwTpl.rect.Z.lw===2&&saved["settings/chart"].drwTpl.rect.Z.fc==="#f23645"&&saved["settings/chart"].drwTpl.rect.Z.color==="#089981","R1 z, lw, ls, txt, tfs, hid and the templates are in the store",Object.keys(saved));
    const w0=P.claude.writes.length;P.close();
    const Q=await page({open:{mutDb:st=>{for(const k of Object.keys(saved))st[k]=JSON.parse(JSON.stringify(saved[k]))}}});Q.ev(SETUP("ex"));Q.ev("EX.tf='m15'");stub(Q);
    ok(Q.ev("JSON.stringify([DK.drw.a.z,DK.drw.b.lw,DK.drw.b.ls,DK.drw.b.txt,DK.drw.b.tfs,DK.drw.c.hid])")==='[7,3,2,"Trend",["m15","h1"],true]',"R2 after a reload the stored fields are in memory exactly as saved");
    ok(Q.ev("JSON.stringify(md39Tpls('rect'))")==='{"Z":{"color":"#089981","fc":"#f23645","lw":2}}'&&Q.ev("DK.drw.a.fc")==="#f23645","R3 and the templates (the fill colour fc included); fc is back in memory after a reload");
    const L=JSON.parse(Q.ev("JSON.stringify(drwList(DRW.hosts.ex,'EURUSD').map(d=>d.id))"));ok(L.filter(i=>i!=="q1").pop()==="a"&&L.indexOf("c")<0,"R4 the loaded drawings are in z order (a on top), the hidden one is not drawn",L);
    Q.ev("DRW.hosts.ex.sel='b';drwRender(DRW.hosts.ex,true)");ok(/stroke-width="3"/.test(Q.ev("DRW.hosts.ex.svg.innerHTML"))&&/stroke-dasharray="1.5 3.5"/.test(Q.ev("DRW.hosts.ex.svg.innerHTML"))&&/>Trend</.test(Q.ev("DRW.hosts.ex.svg.innerHTML")),"R5 lw, ls and txt are drawn after the reload");
    ok(Q.claude.writes.filter(x=>/^drawings\//.test(x)).length===0,"R6 loading and drawing write nothing back (stored drawings are never rewritten on load)",Q.claude.writes);
    ok(!Q.errs.length,"R7 no page errors",Q.errs);Q.close()}
  end()
})().catch(e=>{console.error("CRASH",e&&e.stack||e);process.exit(1)});

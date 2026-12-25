// ci1_shared.js <candidate.html> <base.html>: CI1 (T-58) the shared pieces for the Chart tab's interactions. Base = main 81b89a8 (77e941c5...). On the final stacked build pass the CI1-only build as a 4th argument (see tests/jsdom/README.md).
//  S  source: the build = the base + the CI1 CSS / JS blocks + 5 reviewed line edits (undoing them gives the base byte for byte); one CI1 CSS block, tokens only,
//     rooted at #mdLayer / .mdpop / .mddlg / .mdftb / .mdgrip, every class new; slots CI2 / CI3 / CI4 (JS and CSS) once each; stored keys unchanged
//  M  mdMenu: items (icon, label, shortcut, separator, chevron, disabled, checked, danger), one element at body level, act after close, onClose reasons,
//     arrows / Home / End / Enter / Right / Left, Esc closes only the menu, any other key closes and passes, outside pointerdown / wheel / resize / view change,
//     hover opens a submenu (lazy function), viewport flip (menu and submenu), listeners balanced (none left after close)
//  D  mdDlg: shell, close button, Esc, backdrop, focus restore, body node or html; mdFtb.drag: one move per frame
//  K  mdKeys: e.code match with Option, glyphs, typing guard, defaultPrevented, other tab, page-owned keys never run, onLetter (f, modifiers, typing, tool never reach it)
//  X  exAt / exPxFmt / exLastPx; contextmenu with no MDX handlers = as before; chartMenu / drawingMenu called with the right arguments (plot only, not on an axis, not while a tool is on)
//  W  drawings: every type, selected and not, with the old optional fields, renders byte-identical to the base; hid / tfs / z / lw / ls / txt effects;
//     drwPatch + dkUndo restores the exact stored object; loading and rendering write nothing; positions as before
//  P  perf: no new timers, rAF or pointer listeners at load; only one new document listener (keydown)
"use strict";
const fs=require("fs");const {open,suite}=require("./lite.js");
const [APP,BASE]=process.argv.slice(2);if(!APP||!BASE){console.error("usage: node ci1_shared.js <candidate.html> <base.html>");process.exit(2)}
const HTML=fs.readFileSync(APP,"utf8"),BHTML=fs.readFileSync(BASE,"utf8");
/* STACKED (integration, T-58): on the final build the three siblings have used their slots and made their own reviewed edits. The CI1-only build is then the 4th argument; S8 is checked on it, and the sibling edits are covered byte for byte by ci2 S2 (build minus CI2 = build without CI2), ci3 and ci4 S11/U */
const STACKED=/MARKET DESK M(39|40|41)/.test(HTML),ALONE=process.argv[4]?fs.readFileSync(process.argv[4],"utf8"):null;if(STACKED&&!ALONE){console.error("stacked build: pass the CI1-only build as the 4th argument");process.exit(2)}const {ok,end}=suite("ci1_shared");
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
const kd=(P,o,tgt)=>{const e=new P.w.KeyboardEvent("keydown",Object.assign({bubbles:true,cancelable:true},o));(tgt||P.d.body).dispatchEvent(e);return e};
const SETUP=id=>`(function(){const el=document.createElement("div");document.body.appendChild(el);const bars=[],t0=Date.UTC(2026,11,10,0,0)/1000;
  for(let i=0;i<200;i++){const o=+(1.08+i*0.0001).toFixed(5);bars.push({time:t0+i*900,open:o,high:+(o+0.0008).toFixed(5),low:+(o-0.0008).toFixed(5),close:+(o+0.0002).toFixed(5)})}
  const ts={coordinateToLogical:x=>x/8+100,logicalToCoordinate:l=>(l-100)*8,getVisibleLogicalRange:()=>({from:100,to:200}),coordinateToTime:x=>null};
  const se={priceToCoordinate:p=>(1.11-p)*20000,coordinateToPrice:y=>1.11-y/20000};const T={locked:false,toasts:[]};
  const a={ok:()=>true,sym:()=>"EURUSD",bars:()=>bars,fut:()=>[],step:()=>900,ts:()=>ts,series:()=>se,lock:on=>{T.locked=on},toast:(m,u)=>T.toasts.push([m,u])};
  const H=drwAttach(${JSON.stringify(id)},a,el,0,0,null);H.w=1000;H.h=640;T.H=H;T.bars=bars;T.ts=ts;T.se=se;window.__T=T;return 1})()`;
const EXPOSE="(function(){const p=mdProbe();for(const k of Object.keys(p))window[k]=p[k];return 1})()";
const page=async(o)=>{o=o||{};const P=await open(o.html||HTML,Object.assign({view:"exec",ls:{sfpExSym:"EURUSD",sfpExTf:"m15"}},o.open||{}));P.ev=c=>P.w.eval(c);if(!o.html){P.ev(EXPOSE);/* STACKED: CI3 (symbol search) owns every plain letter; these checks are about the shared registry's own hook, so search is switched off in the page */if(P.ev("typeof MDX.openSearch")==="function")P.ev("MDX.openSearch=()=>false")}return P};
const stub=P=>{/* jsdom has no layout: fixed sizes for the menus, a 1000 x 700 window, rows 30 px apart */
  const w=P.w;Object.defineProperty(w,"innerWidth",{value:1000,configurable:true});Object.defineProperty(w,"innerHeight",{value:700,configurable:true});
  Object.defineProperty(w.HTMLElement.prototype,"offsetWidth",{get(){return this.classList&&this.classList.contains("mdpop")?200:0},configurable:true});
  Object.defineProperty(w.HTMLElement.prototype,"offsetHeight",{get(){return this.classList&&this.classList.contains("mdpop")?300:0},configurable:true});
  const g=w.Element.prototype.getBoundingClientRect;w.Element.prototype.getBoundingClientRect=function(){if(this.classList&&this.classList.contains("mdi")){const i=+this.dataset.i,pop=this.closest(".mdpop"),L=parseFloat(pop.style.left)||0;return{left:L,right:L+200,top:100+30*i,bottom:130+30*i,width:200,height:30,x:L,y:100+30*i}}return g.call(this)}};
(async()=>{
  /* ---------- S source ---------- */
  {const M=/\/\* MARKET DESK CI1 \(T-58\): shared popover shells[\s\S]*?\/\* END MARKET DESK CI1 \*\/\n/.exec(HTML);ok(!!M,"S1 one CI1 CSS block");
    const css=M?M[0]:"";const rules=css.replace(/\/\*[\s\S]*?\*\//g,"").split("}").map(x=>x.trim()).filter(Boolean).map(x=>x.split("{")[0].trim());
    ok(rules.length>20&&rules.every(sel=>sel.split(",").every(s=>/^(#mdLayer|\.mdpop|\.mddbk|\.mddlg|\.mdftb)(?![\w-])/.test(s.trim()))),"S2 every rule rooted at #mdLayer / .mdpop / .mddbk / .mddlg / .mdftb ("+rules.length+")",rules.filter(sel=>!sel.split(",").every(s=>/^(#mdLayer|\.mdpop|\.mddbk|\.mddlg|\.mdftb)(?![\w-])/.test(s.trim()))));
    ok(!/#[0-9a-fA-F]{3,8}\b|rgba?\(|hsla?\(/.test(css.replace(/\/\*[\s\S]*?\*\//g,"")),"S3 no colour literal in the CI1 CSS (tokens and color-mix only)");
    const cls=[...css.matchAll(/\.([a-z][\w-]*)/g)].map(m=>m[1]);const used=new Set(cls);const old=[...used].filter(c=>new RegExp("\\."+c+"(?![\\w-])").test(BHTML.replace(css,"")));
    ok(used.size>=18&&!old.length,"S4 every class the block uses is new (absent from the base)",old);
    ok(!/MARKET DESK CI1/.test(BHTML),"S5 the base has no CI1");
    const slots=["CI2","CI3","CI4"].flatMap(m=>[`/* MD SLOT ${m} JS */`,`/* MD SLOT ${m} CSS */`]);ok(slots.every(s=>{const n=HTML.split(s).length-1,used=new RegExp("MARKET DESK "+s.match(/CI\d+/)[0]).test(HTML);return used?n<=1:n===1}),"S6 slots CI2 / CI3 / CI4, JS and CSS, once each (a milestone that is applied may keep or use up its slot comment, never repeat it)",slots.map(s=>HTML.split(s).length-1));
    /* undo the build: take out both blocks, put the 5 edits back, and the base must come out */
    const jm=/\n\/\* MARKET DESK CI1 \(T-58\): shared pieces for the Chart tab's interactions[\s\S]*?\/\* END MARKET DESK CI1 JS \*\/\n(?=\n\(async\(\)=>\{\n  fetch\("calendar\.json"\))/.exec(HTML);ok(!!jm,"S7 one CI1 JS block before the boot code");
    const H8=STACKED?ALONE:HTML;let u=STACKED?H8.replace(/\/\* MARKET DESK CI1 \(T-58\): shared popover shells[\s\S]*?\/\* END MARKET DESK CI1 \*\/\n/,"").replace(/\n\/\* MARKET DESK CI1 \(T-58\): shared pieces for the Chart tab's interactions[\s\S]*?\/\* END MARKET DESK CI1 JS \*\/\n(?=\n\(async\(\)=>\{\n  fetch\("calendar\.json"\))/,""):HTML.replace(css,"").replace(jm?jm[0]:"@@","");
    const E=[['function drwList(H,sym){const L=[];if(DRW.hide)return L;let zz=false;for(const d of Object.values(DK.drw))if(d.sym===sym&&DT[d.type]){/* MARKET DESK CI1: hid, tfs, z */if(d.hid||(H.id==="ex"&&Array.isArray(d.tfs)&&d.tfs.length&&d.tfs.indexOf(EX.tf)<0))continue;if(d.z!=null)zz=true;L.push(d)}if(zz)L.sort((a,b)=>(+a.z||0)-(+b.z||0));',
        'function drwList(H,sym){const L=[];if(DRW.hide)return L;for(const d of Object.values(DK.drw))if(d.sym===sym&&DT[d.type])L.push(d);'],
      ['function drwOne(H,G,d,draft){let s=drwOne0(H,G,d.txt!=null&&!draft?Object.assign({},d,{text:d.txt}):d,draft);const lo=drwLo(d);if(s&&!draft&&(d.lw!=null||d.ls!=null))s=drwStroke(s,d.lw,d.ls);/* MARKET DESK CI1: txt, lw, ls */return s&&lo<1?',
        'function drwOne(H,G,d,draft){const s=drwOne0(H,G,d,draft),lo=drwLo(d);return s&&lo<1?'],
      ['if(!S.loaded)return;mdMenu.sync();/* MARKET DESK CI1 */\n','if(!S.loaded)return;\n'],
      ['exAttachDrw();/* MARKET DESK CI1 */EX.box.addEventListener("contextmenu",exCtx);new ResizeObserver','exAttachDrw();new ResizeObserver']];
    let n=0;for(const [a,b] of E){if(u.split(a).length===2){u=u.replace(a,b);n++}}
    ok(n===4&&u===BHTML,"S8 the build minus the CI1 blocks and 4 line edits is the base, byte for byte"+(STACKED?" (checked on the CI1-only build)":""),[n,u.length,BHTML.length]);
    ok(!/localStorage\.(set|get)Item\(["']sfpMd/.test(jm?jm[0]:""),"S9 no new localStorage key")}
  /* ---------- M mdMenu ---------- */
  {const P=await page();stub(P);const cnt={add:0,rem:0};const wa=P.w.addEventListener.bind(P.w),wr=P.w.removeEventListener.bind(P.w);P.w.addEventListener=(...a)=>{cnt.add++;return wa(...a)};P.w.removeEventListener=(...a)=>{cnt.rem++;return wr(...a)};
    ok(P.ev("typeof mdMenu==='object'&&typeof mdMenu.open==='function'&&mdMenu.isOpen()===false&&!document.getElementById('mdLayer')"),"M1 mdMenu exists, closed, no layer in the page until first use");
    P.ev("window.__log=[]");
    const OPEN=()=>P.w.eval("mdMenu.open({x:100,y:100,owner:'o1',onClose:r=>__log.push('close:'+r),items:[{id:'a',label:'Reset chart view',icon:'reset',key:'\\u2325 R',act:()=>__log.push('a')},{sep:true},{id:'b',label:'Disabled one',disabled:true,act:()=>__log.push('b')},{id:'c',label:'Checked',checked:true,act:()=>__log.push('c')},{id:'d',label:'Delete',danger:true,icon:'trash',act:()=>__log.push('d')},{id:'e',label:'More',sub:()=>{__log.push('sub-built');return[{id:'e1',label:'Inner 1',act:()=>__log.push('e1')},{id:'e2',label:'Inner 2',act:()=>__log.push('e2')}]}}]})");
    const LOG=()=>P.ev("__log.join(',')");const q=s=>P.$(s),qa=s=>P.$$(s);
    ok(OPEN()===true&&P.ev("mdMenu.isOpen()")&&P.ev("mdMenu.owner()")==="o1","M2 open() returns true, isOpen, owner");
    ok(P.$("#mdLayer").parentNode===P.d.body&&qa("#mdLayer .mdpop").length===1,"M3 one .mdpop in #mdLayer, which is a child of body");
    const rows=qa("#mdLayer .mdpop .mdi");ok(rows.length===5&&qa("#mdLayer .mdsep").length===1,"M4 5 rows and 1 separator",[rows.length]);
    ok(rows[0].querySelector(".mdky").textContent==="\u2325 R"&&rows[0].querySelector(".mdic svg")&&rows[0].querySelector(".mdlb").textContent==="Reset chart view","M4b icon, label and shortcut cells");
    ok(rows[1].classList.contains("dis")&&rows[1].getAttribute("aria-disabled")==="true","M4c disabled row");ok(rows[2].getAttribute("role")==="menuitemcheckbox"&&rows[2].getAttribute("aria-checked")==="true"&&rows[2].querySelector(".mdic svg"),"M4d checked row has a check mark");
    ok(rows[3].classList.contains("dng"),"M4e danger row");ok(rows[4].querySelector(".mdch svg")&&rows[4].getAttribute("aria-haspopup")==="true","M4f submenu chevron");
    ok(q("#mdLayer .mdpop").getAttribute("role")==="menu","M4g role=menu");
    /* viewport: opened at 100,100 -> left 100 top 100; flips */
    P.ev("mdMenu.close()");P.w.eval("mdMenu.open({x:900,y:600,items:[{label:'x'}]})");let pp=q("#mdLayer .mdpop");ok(pp.style.left==="700px"&&pp.style.top==="300px","M5 near the right / bottom edge: flips left and up (700, 300)",[pp.style.left,pp.style.top]);
    P.ev("mdMenu.close()");P.w.eval("mdMenu.open({x:5,y:5,items:[{label:'x'}]})");pp=q("#mdLayer .mdpop");ok(pp.style.left==="5px"&&pp.style.top==="5px","M5b near the top-left: stays",[pp.style.left,pp.style.top]);
    P.ev("mdMenu.close()");P.w.eval("mdMenu.open({x:990,y:5,items:[{label:'x'}]})");pp=q("#mdLayer .mdpop");ok(parseFloat(pp.style.left)+200<=996,"M5c at x=990 the menu is moved fully inside the window",pp.style.left);P.ev("mdMenu.close()");
    /* mouse */
    OPEN();P.ev("__log.length=0");await P.click(qa("#mdLayer .mdi")[3],1);ok(LOG()==="close:act,d","M6 click runs act AFTER the menu closed (onClose first, then act)",LOG());ok(!P.ev("mdMenu.isOpen()")&&!q("#mdLayer .mdpop"),"M6b menu gone");
    OPEN();P.ev("__log.length=0");await P.click(qa("#mdLayer .mdi")[1],1);ok(P.ev("mdMenu.isOpen()")&&LOG()==="","M7 a disabled row does nothing, menu stays",LOG());P.ev("mdMenu.close()");
    /* keyboard */
    OPEN();P.ev("__log.length=0");let e=kd(P,{key:"ArrowDown"});ok(e.defaultPrevented&&qa("#mdLayer .mdi.mdon").length===1&&qa("#mdLayer .mdi.mdon")[0].dataset.i==="0","M8 ArrowDown highlights the first row, key not passed on");
    kd(P,{key:"ArrowDown"});ok(qa("#mdLayer .mdi.mdon")[0].dataset.i==="3","M8b the next ArrowDown skips the separator and the disabled row",qa("#mdLayer .mdi.mdon").map(x=>x.dataset.i));
    kd(P,{key:"ArrowUp"});kd(P,{key:"ArrowUp"});ok(qa("#mdLayer .mdi.mdon")[0].dataset.i==="5","M8c ArrowUp wraps to the last row");
    kd(P,{key:"Home"});ok(qa("#mdLayer .mdi.mdon")[0].dataset.i==="0","M8d Home");kd(P,{key:"End"});ok(qa("#mdLayer .mdi.mdon")[0].dataset.i==="5","M8e End");
    kd(P,{key:"ArrowRight"});ok(qa("#mdLayer .mdpop").length===2&&LOG().indexOf("sub-built")>=0&&qa("#mdLayer .mdpop")[1].querySelector(".mdi.mdon"),"M9 ArrowRight opens the submenu (built then) and highlights its first row",LOG());
    kd(P,{key:"ArrowDown"});kd(P,{key:"ArrowLeft"});ok(qa("#mdLayer .mdpop").length===1&&P.ev("mdMenu.isOpen()"),"M9b ArrowLeft closes only the submenu");
    kd(P,{key:"ArrowRight"});kd(P,{key:"ArrowDown"});e=kd(P,{key:"Enter"});ok(LOG().endsWith("e2")&&!P.ev("mdMenu.isOpen()")&&LOG().indexOf("close:act")>0&&LOG().indexOf("close:act")<LOG().indexOf("e2"),"M9c Enter runs the submenu row (e2) after closing",LOG());
    /* Esc closes only the menu, the chart's Esc does not run */
    P.ev("__log.length=0");OPEN();let spy=0;const sp=()=>spy++;P.d.addEventListener("keydown",sp);e=kd(P,{key:"Escape"});P.d.removeEventListener("keydown",sp);
    ok(!P.ev("mdMenu.isOpen()")&&e.defaultPrevented&&spy===0&&LOG()==="close:esc","M10 Esc closes the menu and goes no further (no document keydown saw it)",[spy,LOG()]);
    OPEN();spy=0;P.d.addEventListener("keydown",sp);e=kd(P,{key:"x",code:"KeyX"});P.d.removeEventListener("keydown",sp);ok(!P.ev("mdMenu.isOpen()")&&spy===1&&!e.defaultPrevented,"M10b any other key closes the menu and still reaches the page (a shortcut works)",[spy]);
    OPEN();kd(P,{key:"Shift",code:"ShiftLeft"});ok(P.ev("mdMenu.isOpen()"),"M10c a bare modifier key does not close it");P.ev("mdMenu.close()");
    /* outside */
    P.ev("__log.length=0");OPEN();P.$("#mdLayer .mdpop").dispatchEvent(new P.w.Event("pointerdown",{bubbles:true}));ok(P.ev("mdMenu.isOpen()"),"M11 pointerdown inside keeps it open");
    P.d.body.dispatchEvent(new P.w.Event("pointerdown",{bubbles:true}));ok(!P.ev("mdMenu.isOpen()")&&LOG()==="close:outside","M11b pointerdown outside closes it",LOG());
    for(const [ev,why] of [["wheel","wheel"],["resize","resize"],["blur","blur"]]){P.ev("__log.length=0");OPEN();(ev==="wheel"?P.d.body:P.w).dispatchEvent(new P.w.Event(ev,{bubbles:true}));ok(!P.ev("mdMenu.isOpen()")&&LOG()==="close:"+why,"M12 "+ev+" closes it",LOG())}
    P.ev("__log.length=0");OPEN();P.ev('S.view="plan";render()');ok(!P.ev("mdMenu.isOpen()")&&LOG()==="close:view","M13 a view change closes it",LOG());P.ev('S.view="exec";render()');await P.settle();
    OPEN();P.ev("render()");ok(P.ev("mdMenu.isOpen()"),"M13b a re-render of the same view keeps it");P.ev("mdMenu.close()");
    /* replace */
    P.ev("__log.length=0");OPEN();P.w.eval("mdMenu.open({x:1,y:1,items:[{label:'n'}]})");ok(LOG()==="close:replace"&&qa("#mdLayer .mdpop").length===1,"M14 opening a second menu closes the first with 'replace'",LOG());P.ev("mdMenu.close()");
    /* hover */
    P.ev("__log.length=0");OPEN();const row5=qa("#mdLayer .mdi")[4];row5.dispatchEvent(new P.w.Event("pointerover",{bubbles:true}));ok(qa("#mdLayer .mdpop").length===2&&row5.classList.contains("mdon"),"M15 hover on a row with a submenu opens it");
    qa("#mdLayer .mdi")[0].dispatchEvent(new P.w.Event("pointerover",{bubbles:true}));ok(qa("#mdLayer .mdpop").length===1,"M15b hover on another row closes the submenu");
    P.ev("mdMenu.close()");P.w.eval("mdMenu.open({x:700,y:100,items:[{label:'a'},{label:'b',sub:[{label:'s'}]}]})");const r1=qa("#mdLayer .mdi")[1];r1.dispatchEvent(new P.w.Event("pointerover",{bubbles:true}));const sub=qa("#mdLayer .mdpop")[1];
    ok(sub&&parseFloat(sub.style.left)===504,"M16 the submenu flips to the left of its parent when it would overflow (504)",sub&&sub.style.left);P.ev("mdMenu.close()");
    /* listeners balanced */
    const a0=cnt.add,r0=cnt.rem;OPEN();OPEN();P.ev("mdMenu.close()");ok(cnt.add-a0===cnt.rem-r0,"M17 window listeners added while open = removed on close",[cnt.add-a0,cnt.rem-r0]);
    ok(!P.errs.length,"M18 no page errors",P.errs);P.close()}
  /* ---------- D dialog and floating toolbar ---------- */
  {const P=await page();stub(P);P.ev("window.__log=[]");const btn=P.d.createElement("button");P.d.body.appendChild(btn);btn.focus();
    P.w.eval("mdDlg.open({title:'Symbol search',w:560,body:'<input id=\"q\" autofocus><p>hi</p>',owner:'s',onClose:r=>__log.push('dc:'+r)})");const dl=P.$("#mdLayer .mddlg");
    ok(dl&&dl.getAttribute("role")==="dialog"&&dl.style.width==="560px"&&dl.querySelector(".mddt").textContent==="Symbol search"&&dl.querySelector(".mddb input#q")&&P.ev("mdDlg.isOpen()&&mdDlg.owner()")==="s","D1 dialog shell: title, width, body, owner");
    ok(P.d.activeElement===dl.querySelector("#q"),"D2 focus goes to the first input");
    let spy=0;const sp=()=>spy++;P.d.addEventListener("keydown",sp);let e=kd(P,{key:"Escape"},dl.querySelector("#q"));P.d.removeEventListener("keydown",sp);ok(!P.ev("mdDlg.isOpen()")&&e.defaultPrevented&&P.ev("__log.join()")==="dc:esc"&&spy===0,"D3 Esc closes the dialog only",[spy,P.ev("__log.join()")]);
    ok(P.d.activeElement===btn,"D4 focus goes back to what had it");
    P.ev("__log.length=0");P.w.eval("mdDlg.open({title:'T',body:'x',onClose:r=>__log.push('dc:'+r)})");await P.click(P.$("#mdLayer .mddx"),1);ok(!P.ev("mdDlg.isOpen()")&&P.ev("__log.join()")==="dc:x","D5 the close button closes it",P.ev("__log.join()"));
    P.ev("__log.length=0");P.w.eval("mdDlg.open({title:'T',body:'x',onClose:r=>__log.push('dc:'+r)})");await P.click(P.$("#mdLayer .mddbk"),1);ok(!P.ev("mdDlg.isOpen()")&&P.ev("__log.join()")==="dc:outside","D6 a click on the backdrop closes it",P.ev("__log.join()"));
    const n=P.d.createElement("div");n.id="nodebody";P.w.__n=n;P.w.eval("mdDlg.open({title:'T',body:__n})");ok(P.$("#mdLayer .mddb #nodebody"),"D7 body may be a node");
    P.ev("__log.length=0");P.w.eval("mdDlg.open({title:'B',body:'b',onClose:r=>__log.push('dc:'+r)})");ok(P.$$("#mdLayer .mddlg").length===1&&P.ev("__log.join()")==="","D8 opening a dialog replaces the previous one (one at a time)");
    P.w.eval("mdMenu.open({x:1,y:1,items:[{label:'m'}]})");ok(P.ev("mdMenu.isOpen()"),"D9 a menu can open over a dialog");kd(P,{key:"Escape"});ok(!P.ev("mdMenu.isOpen()")&&P.ev("mdDlg.isOpen()"),"D9b Esc closes the menu first, the dialog stays");P.ev("mdDlg.close()");
    P.w.eval("mdDlg.open({title:'T',body:'x'});mdMenu.open({x:1,y:1,items:[{label:'m'}]})");
    /* floating toolbar grip */
    P.ev("mdDlg.close();mdMenu.close()");const par=P.d.createElement("div"),ft=P.d.createElement("div"),gr=P.d.createElement("span");ft.className="mdftb";ft.appendChild(gr);par.appendChild(ft);P.d.body.appendChild(par);
    const rect=(el,r)=>{el.getBoundingClientRect=()=>({left:r[0],top:r[1],width:r[2],height:r[3],right:r[0]+r[2],bottom:r[1]+r[3],x:r[0],y:r[1]})};rect(par,[0,0,1000,600]);rect(ft,[100,50,300,36]);Object.defineProperty(ft,"offsetParent",{value:par});
    const mv=[],end=[];P.w.__g=gr;P.w.__f=ft;P.w.__mv=mv;P.w.__end=end;P.w.eval("mdFtb.drag(__g,__f,{onMove:(x,y)=>__mv.push([x,y]),onEnd:(x,y)=>__end.push([x,y])})");
    const pe=(t,x,y,tg)=>{const ev=new P.w.MouseEvent(t,{bubbles:true,clientX:x,clientY:y,button:0});(tg||P.w).dispatchEvent(ev)};
    pe("pointerdown",110,60,gr);for(let i=1;i<=10;i++)pe("pointermove",110+i*10,60+i*2);await sleep(80);
    ok(mv.length>=1&&mv.length<=2,"D10 10 pointer moves in one frame move the toolbar once (coalesced)",mv.length);ok(ft.style.left==="200px"&&ft.style.top==="70px","D10b it follows the pointer by the grab offset (200, 70)",[ft.style.left,ft.style.top]);
    pe("pointermove",5000,5000);pe("pointerup",5000,5000);await sleep(40);ok(end.length===1&&end[0][0]===700&&end[0][1]===564,"D11 clamped inside the bounds, onEnd(x,y) once (700, 564)",end);
    const m0=mv.length;pe("pointermove",300,300);await sleep(40);ok(mv.length===m0,"D12 after the drag no listener is left on the window");
    ok(!P.errs.length,"D13 no page errors",P.errs);P.close()}
  /* ---------- K mdKeys ---------- */
  {const P=await page();stub(P);P.ev("window.__r=[];window.__L=[]");
    P.w.eval("mdKeys.add('alta',{code:'KeyA',alt:true,label:'Add alert',run:()=>__r.push('alta')});mdKeys.add('sells',{code:'KeyS',alt:true,shift:true,run:()=>__r.push('sells')});mdKeys.add('paste',{code:'KeyV',meta:true,run:()=>__r.push('paste')});mdKeys.add('ord',{code:'KeyT',shift:true,run:()=>__r.push('ord')});mdKeys.add('del',{code:'Backspace',meta:true,run:()=>__r.push('del')});mdKeys.add('reset',{code:'KeyR',alt:true,run:()=>__r.push('reset')});mdKeys.add('plainx',{code:'KeyX',run:()=>__r.push('plainx')});mdKeys.add('gate',{code:'KeyG',alt:true,when:()=>false,run:()=>__r.push('gate')});mdKeys.onLetter((e,ch)=>__L.push(ch))");
    const R=()=>P.ev("__r.join()"),L=()=>P.ev("__L.join()"),clr=()=>P.ev("__r.length=0;__L.length=0");
    ok(P.ev("mdKeys.glyph('alta')")==="\u2325 A"&&P.ev("mdKeys.glyph('sells')")==="\u2325 \u21e7 S"&&P.ev("mdKeys.glyph('paste')")==="\u2318 V"&&P.ev("mdKeys.glyph('ord')")==="\u21e7 T"&&P.ev("mdKeys.glyph('del')")==="\u2318 \u232b"&&P.ev("mdKeys.glyph('nope')")==="","K1 glyphs: \u2325 A, \u2325 \u21e7 S, \u2318 V, \u21e7 T, \u2318 \u232b; unknown id is empty");
    let e=kd(P,{key:"\u00e5",code:"KeyA",altKey:true});ok(R()==="alta"&&e.defaultPrevented,"K2 Option+A matches by e.code although e.key is an odd character",R());clr();
    kd(P,{key:"S",code:"KeyS",altKey:true,shiftKey:true});ok(R()==="sells","K2b Option+Shift+S",R());clr();kd(P,{key:"v",code:"KeyV",metaKey:true});ok(R()==="paste","K2c Cmd+V",R());clr();kd(P,{key:"T",code:"KeyT",shiftKey:true});ok(R()==="ord"&&L()==="","K2d Shift+T runs 'ord' and is not a loose letter",[R(),L()]);clr();
    kd(P,{key:"a",code:"KeyA"});ok(R()===""&&L()==="a","K3 plain A is not Option+A (goes to the letter hook)",[R(),L()]);clr();kd(P,{key:"\u00e5",code:"KeyA",altKey:true,shiftKey:true});ok(R()==="","K3b extra Shift does not match Option+A",R());clr();
    kd(P,{key:"\u00e5",code:"KeyA",altKey:true,metaKey:true});ok(R()==="","K3c extra Cmd does not match",R());clr();kd(P,{key:"\u00e5",code:"KeyA",altKey:true,ctrlKey:true});ok(R()==="","K3d extra Ctrl does not match",R());clr();
    kd(P,{key:"\u00e5",code:"KeyG",altKey:true});ok(R()==="","K4 'when' false: not run",R());clr();
    const inp=P.d.createElement("input");P.d.body.appendChild(inp);kd(P,{key:"\u00e5",code:"KeyA",altKey:true},inp);kd(P,{key:"q",code:"KeyQ"},inp);const ta=P.d.createElement("textarea"),se=P.d.createElement("select"),ce=P.d.createElement("div");ce.setAttribute("contenteditable","true");Object.defineProperty(ce,"isContentEditable",{value:true});[ta,se,ce].forEach(x=>{P.d.body.appendChild(x);kd(P,{key:"\u00e5",code:"KeyA",altKey:true},x);kd(P,{key:"q",code:"KeyQ"},x)});
    ok(R()===""&&L()==="","K5 typing in INPUT / TEXTAREA / SELECT / contenteditable: neither the registry nor the letter hook",[R(),L()]);clr();
    {const pre=ev=>ev.preventDefault();P.w.addEventListener("keydown",pre,true);kd(P,{key:"\u00e5",code:"KeyA",altKey:true});kd(P,{key:"q",code:"KeyQ"});P.w.removeEventListener("keydown",pre,true);ok(R()===""&&L()==="","K6 defaultPrevented: skipped",[R(),L()])}clr();
    kd(P,{key:"\u00e5",code:"KeyA",altKey:true,repeat:true});ok(R()==="","K6b key repeat is ignored",R());clr();
    /* page-owned keys: display only */
    kd(P,{key:"\u00ae",code:"KeyR",altKey:true});ok(R()==="","K7 Option+R is the page's own (it resets the view): the registry entry never runs",R());clr();
    kd(P,{key:"\u2020",code:"KeyT",altKey:true});kd(P,{key:"z",code:"KeyZ",metaKey:true});kd(P,{key:"Backspace",code:"Backspace"});kd(P,{key:"Escape",code:"Escape"});kd(P,{key:"f",code:"KeyF"});kd(P,{key:"]",code:"BracketRight"});
    ok(R()===""&&L()==="","K7b Option+tool keys, Cmd+Z, Backspace, Esc, f, ] never reach the registry or the letter hook",[R(),L()]);clr();
    ok(P.ev("mdKeys.glyph('reset')")==="\u2325 R","K7c an entry for an owned key still has its glyph (for the menu)");
    e=kd(P,{key:"x",code:"KeyX"});ok(R()==="plainx"&&L()==="","K8 a registered plain key runs and is not given to the letter hook",[R(),L()]);clr();
    /* letter hook */
    for(const ch of ["a","B","z","Q"])kd(P,{key:ch,code:"Key"+ch.toUpperCase(),shiftKey:ch===ch.toUpperCase()});ok(L()==="a,B,z,Q","K9 plain letters (and shifted ones) reach the hook",L());clr();
    /* KS1: l and s are ordinary letters now (type-to-search), only f stays the page's own */for(const ch of ["F"])kd(P,{key:ch,code:"Key"+ch,shiftKey:true});ok(L()==="","K9b shifted f still never reaches it",L());clr();
    kd(P,{key:"1",code:"Digit1"});kd(P,{key:" ",code:"Space"});kd(P,{key:"ArrowLeft",code:"ArrowLeft"});kd(P,{key:"a",code:"KeyA",metaKey:true});kd(P,{key:"a",code:"KeyA",ctrlKey:true});kd(P,{key:"a",code:"KeyA",altKey:true,shiftKey:true});
    ok(L()==="","K9c digits, space, arrows and Cmd / Ctrl / Option + letter do not reach it",L());clr();
    P.ev('S.view="plan"');kd(P,{key:"\u00e5",code:"KeyA",altKey:true});kd(P,{key:"q",code:"KeyQ"});ok(R()===""&&L()==="","K10 outside the Chart tab nothing runs",[R(),L()]);P.ev('S.view="exec"');clr();
    P.ev("__T=null");P.ev(SETUP("ex"));P.ev("DRW.hosts.ex.tool='rect'");kd(P,{key:"q",code:"KeyQ"});ok(L()==="","K11 a drawing tool is on: no letter hook",L());P.ev("DRW.hosts.ex.tool=''");kd(P,{key:"q",code:"KeyQ"});ok(L()==="q","K11b tool off: it fires",L());clr();
    P.w.eval("mdDlg.open({title:'T',body:'x'})");kd(P,{key:"\u00e5",code:"KeyA",altKey:true});kd(P,{key:"q",code:"KeyQ"});ok(R()===""&&L()==="","K12 a dialog is open: nothing runs behind it",[R(),L()]);P.ev("mdDlg.close()");clr();
    P.ev("mdKeys.remove('alta')");kd(P,{key:"\u00e5",code:"KeyA",altKey:true});ok(R()==="","K13 remove()",R());
    ok(!P.errs.length,"K14 no page errors",P.errs);P.close()}
  /* ---------- X helpers and the right-click ---------- */
  {const P=await page({open:{}});P.ev("window.__c=[]");
    const FAKE=`(function(){const bars=[],t0=Date.UTC(2026,11,10,0,0)/1000;for(let i=0;i<200;i++){const o=+(1.08+i*0.0001).toFixed(5);bars.push({time:t0+i*900,open:o,high:+(o+0.0008).toFixed(5),low:+(o-0.0008).toFixed(5),close:+(o+0.0002).toFixed(5)})}
      const ts={coordinateToLogical:x=>x/8+100,logicalToCoordinate:l=>(l-100)*8,getVisibleLogicalRange:()=>({from:100,to:200}),coordinateToTime:x=>null,subscribeVisibleLogicalRangeChange(){},applyOptions(){},options:()=>({}),scrollToPosition(){},setVisibleLogicalRange(){}};
      const fmt=dec=>({format:p=>{const s=p<0?"\\u2212":"";return s+Math.abs(p).toFixed(dec)}});
      const se={priceToCoordinate:p=>(1.11-p)*20000,coordinateToPrice:y=>1.11-y/20000,priceFormatter:()=>fmt((DK.data[EX.sym]||{}).dec||2),applyOptions(){},setData(){},update(){},options:()=>({}),priceScale:()=>({options:()=>({autoScale:true}),applyOptions(){},width:()=>60}),createPriceLine:()=>({})};
      EX.chart={timeScale:()=>ts,priceScale:()=>se.priceScale(),applyOptions(){},options:()=>({}),subscribeCrosshairMove(){},subscribeClick(){},resize(){}};EX.series=se;EX.bars=bars;EX.all=bars;EX.w=1000;EX.h=640;
      const r={left:100,top:50,right:1160,bottom:718,width:1060,height:668,x:100,y:50};EX.box.getBoundingClientRect=()=>r;return 1})()`;
    ok(P.ev("typeof exAt==='function'&&typeof exPxFmt==='function'&&typeof exLastPx==='function'&&typeof MDX==='object'"),"X1 exAt, exPxFmt, exLastPx, MDX exist");
    P.ev(FAKE);const H=()=>P.ev("DRW.hosts.ex");ok(H(),"X2 the Chart tab's drawing host is there");
    const at=P.ev("exAt(500,250)");ok(at&&at.x===400&&at.y===200&&at.inPlot===true&&Math.abs(at.price-(1.11-200/20000))<1e-9&&at.time===P.ev("EX.bars[150].time"),"X3 exAt(500,250): x, y in the chart box, price at that y (rounded to the tick), time of the candle at that x",at);
    ok(P.ev("exAt(1100,250).inPlot")===false&&P.ev("exAt(500,700).inPlot")===false&&P.ev("exAt(50,250).inPlot")===false,"X3b on the price axis, the time axis or left of the chart: inPlot false");
    ok(P.ev("exAt(500,251).price")===+(1.11-201/20000).toFixed(5),"X3c price is rounded like a drawing's (5 decimals)");
    /* X3d integration fix: exAt measures from the drawing layer (the svg sits inside the box border), as drwLocal does; the box only when the layer has no size */
    {const q0=P.ev("exAt(500,250)");P.ev("(function(){const sv=DRW.hosts.ex.svg;window.__sr=sv.getBoundingClientRect;sv.getBoundingClientRect=()=>({left:101,top:51,right:1001,bottom:651,width:900,height:600,x:101,y:51});return 1})()");
      const q1=P.ev("exAt(500,250)");P.ev("delete DRW.hosts.ex.svg.getBoundingClientRect");
      ok(q0.x===400&&q1.x===399&&q1.y===q0.y-1&&Math.abs(q1.price-(1.11-199/20000))<1e-5,"X3d the layer's rect is used when it has a size (x 400 -> 399, y 200 -> 199, price follows y), the box's when it has none",[q0.x,q1.x,q0.y,q1.y,q1.price])}
    ok(P.ev("exLastPx()")===P.ev("EX.bars[199].close"),"X4 exLastPx = the last candle's close");P.ev("EX.bars=[]");ok(P.ev("exLastPx()")===null,"X4b no candles: null");P.ev(FAKE);
    for(const [sym,dec,px] of [["EURUSD",5,1.0850123],["USDJPY",3,151.20449],["US500",2,6012.345],["XAUUSD",2,2650.005],["HL:BTC",1,67123.456],["HL:PEPE",8,0.000012345678]]){P.ev("EX.sym="+JSON.stringify(sym));P.ev("DK.data["+JSON.stringify(sym)+"]=Object.assign(DK.data["+JSON.stringify(sym)+"]||{},{dec:"+dec+"})");
      ok(P.ev("exPxFmt("+px+")")===px.toFixed(dec)&&P.ev("exPxFmt("+px+")")===P.ev("EX.series.priceFormatter().format("+px+")"),"X5 "+sym+": "+px+" -> "+px.toFixed(dec)+" like the price scale ("+dec+" decimals)",P.ev("exPxFmt("+px+")"))}
    P.ev("EX.sym='HL:BTC'");P.ev(FAKE);P.ev("EX.sym='HL:BTC';DK.data['HL:BTC']=Object.assign(DK.data['HL:BTC']||{},{dec:1})");{const q=P.ev("exAt(500,250)");ok(q&&q.inPlot&&q.price===+(1.11-200/20000).toFixed(1)&&q.time===P.ev("EX.bars[150].time"),"X5e exAt on a perp (HL:BTC, 1 decimal): price rounded to the perp's tick, time and inPlot as for forex",q)}
    P.ev("EX.sym='EURUSD'");P.ev(FAKE);
    ok(/^[\u2212-]1\.5\d*$/.test(P.ev("exPxFmt(-1.5)")),"X5b a negative price keeps the scale's minus",P.ev("exPxFmt(-1.5)"));ok(P.ev("exPxFmt(null)")===""&&P.ev("exPxFmt(NaN)")==="","X5c null / NaN -> empty");
    P.ev("EX.series.priceFormatter=undefined;EX.sym='EURUSD'");ok(P.ev("exPxFmt(1.0850123)")==="1.08501","X5d without a series formatter it falls back to the symbol's decimals (5)");P.ev(FAKE);
    /* contextmenu */
    const tgt=P.$(".exch")||P.$(".exbox");const cm=(x,y,t)=>{const ev=new P.w.MouseEvent("contextmenu",{bubbles:true,cancelable:true,clientX:x,clientY:y,button:2});(t||tgt).dispatchEvent(ev);return ev};
    P.w.eval("MDX.chartMenu=undefined;MDX.drawingMenu=undefined");/* CI2 / CI4 define them: this check is about the shared code when neither exists */let ev=cm(500,250);ok(!ev.defaultPrevented,"X6 no MDX handlers: the right-click is left alone (as before)");
    P.w.eval("MDX.chartMenu=(e,at)=>__c.push(['chart',at.inPlot,at.price,at.time,e.type]);MDX.drawingMenu=(e,id,at)=>__c.push(['draw',id,at&&at.inPlot])");
    ev=cm(500,250);const c=P.ev("JSON.stringify(__c)");ok(ev.defaultPrevented&&JSON.parse(c).length===1&&JSON.parse(c)[0][0]==="chart"&&JSON.parse(c)[0][1]===true&&JSON.parse(c)[0][4]==="contextmenu","X7 chartMenu(e,at) called on the plot, default menu suppressed",c);P.ev("__c.length=0");
    ev=cm(1130,250);ok(P.ev("__c.length")===0&&!ev.defaultPrevented,"X7b right-click on the price axis: not ours");ev=cm(500,700);ok(P.ev("__c.length")===0,"X7c right-click on the time axis: not ours");
    P.ev("DRW.hosts.ex.tool='rect'");cm(500,250);ok(P.ev("__c.length")===0,"X7d a drawing tool is on: not ours");P.ev("DRW.hosts.ex.tool=''");
    P.ev('DK.drw.dZ={id:"dZ",type:"rect",sym:"EURUSD",t1:EX.bars[120].time,p1:1.0950,t2:EX.bars[140].time,p2:1.0900,text:""};DRW.ver++;drwRender(DRW.hosts.ex,true)');
    const el=P.$('svg.drw [data-did="dZ"]');ok(!!el,"X8 a drawing is rendered with data-did");ev=cm(300,300,el);const c2=JSON.parse(P.ev("JSON.stringify(__c)"));ok(c2.length===1&&c2[0][0]==="draw"&&c2[0][1]==="dZ"&&ev.defaultPrevented,"X8b right-click on a drawing: drawingMenu(e,id,at), not chartMenu",c2);
    P.ev("__c.length=0;MDX.drawingMenu=null");ev=cm(300,300,el);ok(P.ev("__c.length")===0&&!ev.defaultPrevented,"X8c on a drawing with no drawingMenu: left alone");
    P.ev("MDX.chartMenu=null");ev=cm(500,250);ok(!ev.defaultPrevented,"X9 handlers removed: left alone again");
    ok(!P.errs.length,"X10 no page errors",P.errs);P.close()}
  /* ---------- W drawings ---------- */
  {const PB=await page({html:BHTML}),PC=await page();
    for(const P of [PB,PC])P.ev(SETUP("t"));
    const types=[...(/const DT=\{([\s\S]*?)\};\n/.exec(BHTML)[1].matchAll(/(\w+):\[/g))].map(m=>m[1]).filter(k=>k!=="long"&&k!=="short");
    ok(types.length===13,"W0 13 drawing types in the base: "+types.join(","));
    /* only the app's function API is used here (the base has no probe): dkPut / dkDrop / drwRender; the same world drives both builds */
    const sv=(P,sel,extra)=>P.ev("(function(){const H=__T.H,T=__T;(window.__ids||[]).forEach(o=>dkDrop(o));window.__ids=[];"+JSON.stringify(types)+".forEach((t,i)=>{const o=Object.assign({id:'d'+i,type:t,sym:'EURUSD',t1:T.bars[110+i*3].time,p1:1.0990-i*0.0004,t2:T.bars[140+i*3].time,p2:1.0930-i*0.0004,p:1.0960,color:i%2?'#f23645':undefined,text:i%3?'':'label '+i,off:0.002},"+JSON.stringify(extra||{})+");dkPut(o);__ids.push(o)});H.sel="+JSON.stringify(sel||null)+";drwRender(H,true);return H.svg.innerHTML})()");
    for(const sel of [null,"d0","d3","d6","d9","d11"]){const a=sv(PB,sel),b0=sv(PC,sel),b=STACKED&&sel?b0.replace(/<circle class="pt" data-did="[^"]*" data-k="[^"]*" cx="[^"]*" cy="[^"]*" r="12" fill="transparent" stroke="none"(?: style="[^"]*")?(?:\/>|><\/circle>)/g,""):b0;/* STACKED: CI4 adds a 12 px transparent grab circle to a SELECTED drawing (its own test U checks it); everything else is identical */ok(a.length>2000&&a===b,"W1 all "+types.length+" types, "+(sel?"selected "+sel:"nothing selected")+": SVG byte-identical to the base ("+a.length+" chars)",a===b?"":[a.length,b.length])}
    {const x={lo:0.5,fo:0.3,lock:true},a=sv(PB,"d1",x),b=sv(PC,"d1",x);ok(a===b&&a.length>2000,"W1b the older optional fields (lo, fo, lock) on every type: identical",[a.length,b.length])}
    for(const P of [PB,PC])P.ev("(function(){const H=__T.H;__ids.forEach(o=>dkDrop(o));__ids=[];dkPut({id:'p1',sym:'EURUSD',dir:1,t:__T.bars[150].time,entry:1.0950,sl:1.0930,tp:1.0990,week:'2026-12-07'});dkPut({id:'p2',sym:'EURUSD',dir:-1,t:__T.bars[160].time,entry:1.0980,sl:1.1000,tp:1.0940,week:'2026-12-07'});H.sel='p1';drwRender(H,true)})()");
    {const a=PB.ev("__T.H.svg.innerHTML"),b=PC.ev("__T.H.svg.innerHTML");ok(a.length>500&&a===b,"W2 a long and a short position (selected): byte-identical to the base",[a.length,b.length])}
    /* new fields */
    const host=async()=>{const P=await page();P.ev(SETUP("ex"));P.ev("EX.tf='m15'");P.ev("(function(){const T=__T;DK.drw.a={id:'a',type:'rect',sym:'EURUSD',t1:T.bars[100].time,p1:1.0990,t2:T.bars[120].time,p2:1.0950,text:''};DK.drw.b={id:'b',type:'trend',sym:'EURUSD',t1:T.bars[110].time,p1:1.0990,t2:T.bars[150].time,p2:1.0930,text:''};DK.drw.c={id:'c',type:'hline',sym:'EURUSD',p:1.0970,text:''};DRW.ver++})()");return P};
    const ids=P=>P.ev("(function(){const H=DRW.hosts.ex;H.sel=null;drwRender(H,true);return [...H.svg.querySelectorAll('[data-did]')].map(e=>e.dataset.did).filter((v,i,a)=>a.indexOf(v)===i).join()})()");
    {const P=await host();ok(ids(P)==="a,b,c","W3 three drawings in order");P.ev("DK.drw.b.hid=true;DRW.ver++");ok(ids(P)==="a,c","W3b hid:true -> not drawn (and so not hit)",ids(P));P.ev("DK.drw.b.hid=false;DRW.ver++");ok(ids(P)==="a,b,c","W3c hid:false -> drawn");
      P.ev("DK.drw.a.tfs=['m5','h1'];DRW.ver++");ok(ids(P)==="b,c","W4 tfs without the chart's timeframe -> hidden on m15",ids(P));P.ev("EX.tf='h1'");ok(ids(P)==="a,b,c","W4b on h1 it shows",ids(P));P.ev("EX.tf='m15';DK.drw.a.tfs=['m15']");ok(ids(P)==="a,b,c","W4c tfs holding m15 shows on m15");P.ev("DK.drw.a.tfs=[]");ok(ids(P)==="a,b,c","W4d empty tfs = all");P.ev("delete DK.drw.a.tfs");
      P.ev("DK.drw.a.z=5;DK.drw.b.z=1;DK.drw.c.z=3;DRW.ver++");ok(ids(P)==="b,c,a","W5 z orders the drawing: lowest first, highest on top",ids(P));P.ev("DK.drw.a.z=-1;delete DK.drw.b.z;delete DK.drw.c.z;DRW.ver++");ok(ids(P)==="a,b,c","W5b a drawing without z counts as 0; z -1 goes behind",ids(P));
      P.ev("for(const k in DK.drw){delete DK.drw[k].z}DRW.ver++");
      P.ev("DK.drw.b.lw=3;DRW.ver++");let s=P.ev("(function(){const H=DRW.hosts.ex;drwRender(H,true);return H.svg.innerHTML})()");const bm=/<line x1[^>]*stroke="#[0-9a-f]+" stroke-width="3"[^>]*>/.test(s)||/stroke-width="3"/.test(s);
      ok(bm&&/class="hit"[^>]*stroke-width="12"/.test(s),"W6 lw:3 -> the trend line is 3 px; its hit band stays 12",s.match(/stroke-width="[\d.]+"/g));
      P.ev("DK.drw.b.lw=9;DRW.ver++");s=P.ev("(function(){const H=DRW.hosts.ex;drwRender(H,true);return H.svg.innerHTML})()");ok(/stroke-width="4"/.test(s)&&!/stroke-width="9"/.test(s),"W6b lw is kept to 1-4");
      P.ev("DK.drw.b.lw=2;DK.drw.b.ls=1;DRW.ver++");s=P.ev("(function(){const H=DRW.hosts.ex;drwRender(H,true);return H.svg.innerHTML})()");ok(/stroke-width="2"[^>]*stroke-dasharray="6 4"|stroke-dasharray="6 4"[^>]*stroke-width="2"/.test(s),"W7 ls:1 -> dashed",(s.match(/<line[^>]*>/g)||[])[0]);
      P.ev("DK.drw.b.ls=2;DRW.ver++");s=P.ev("(function(){const H=DRW.hosts.ex;drwRender(H,true);return H.svg.innerHTML})()");ok(/stroke-dasharray="1.5 3.5"/.test(s),"W7b ls:2 -> dotted");
      P.ev("DK.drw.a.txt='My zone'");s=P.ev("(function(){const H=DRW.hosts.ex;DRW.ver++;drwRender(H,true);return H.svg.innerHTML})()");ok(/My zone/.test(s),"W8 txt shows as the drawing's text");P.ev("DK.drw.a.text='old';DRW.ver++");s=P.ev("(function(){const H=DRW.hosts.ex;drwRender(H,true);return H.svg.innerHTML})()");ok(/My zone/.test(s)&&!/>old</.test(s),"W8b txt wins over text when both are set");
      P.ev("DK.drw.b.tpl='My template'");ok(JSON.stringify(P.ev("DK.drw.b.tpl"))==='"My template"',"W9 tpl is kept (a name only: no look of its own)");
      ok(!P.errs.length,"W10 no page errors",P.errs);P.close()}
    /* drwPatch and undo */
    {const P=await page({open:{mutDb:st=>{st["drawings/dP"]={sym:"EURUSD",type:"rect",t1:1765400000,p1:1.0990,t2:1765405000,p2:1.0950,color:"#2962ff",text:"keep"}}}});P.ev(SETUP("ex"));
      const w0=P.claude.writes.filter(x=>/^(drawings|positions)\//.test(x)).length;ok(w0===0,"W11 loading the page and drawing it wrote nothing to drawings / positions",P.claude.writes);
      const before=P.ev("JSON.stringify(DK.drw.dP)"),hist0=P.ev("DK.hist.length");const r=P.ev("(function(){const o=drwPatch(DRW.hosts.ex,'dP',o=>{o.lw=3;o.hid=false},'Line width 3');return o&&o.lw})()");await P.settle(1);
      ok(r===3&&P.ev("DK.drw.dP.lw")===3&&P.claude.store["drawings/dP"].lw===3,"W12 drwPatch changes the object and saves it through the usual path",P.claude.store["drawings/dP"]);ok(P.ev("DK.hist.length")===hist0+1,"W12b one undo step");ok(P.ev("__T.toasts.slice(-1)[0]")&&P.ev("__T.toasts.slice(-1)[0][0]")==="Line width 3"&&P.ev("__T.toasts.slice(-1)[0][1]")===true,"W12c the message is toasted with the undo hint",P.ev("__T.toasts"));
      kd(P,{key:"z",code:"KeyZ",metaKey:true});await P.settle(1);ok(JSON.stringify(P.claude.store["drawings/dP"])===before.replace(/^/,"")||JSON.stringify(JSON.parse(JSON.stringify(P.claude.store["drawings/dP"])))===before,"W13 Cmd+Z restores the exact stored object (every field, as before the patch)",[JSON.stringify(P.claude.store["drawings/dP"]),before]);
      ok(P.ev("DK.drw.dP.lw")===undefined,"W13b and in memory");
      P.ev("DRW.hosts.ex.sel='dP'");P.ev("drwPatch(DRW.hosts.ex,'dP',o=>{o.hid=true})");ok(P.ev("DRW.hosts.ex.sel")===null,"W14 a drawing patched to hidden is deselected");
      const h1=P.ev("DK.hist.length");ok(P.ev("drwPatch(DRW.hosts.ex,'nope',o=>{o.lw=1})")===null&&P.ev("DK.hist.length")===h1,"W15 unknown id: null, no undo step");
      P.ev("DK.pos.q1={id:'q1',sym:'EURUSD',dir:1,t:1765400000,entry:1.095,sl:1.093,tp:1.099,week:'2026-12-07'}");P.ev("drwPatch(DRW.hosts.ex,'q1',o=>{o.sl=1.094})");await P.settle(1);ok(P.claude.store["positions/q1"]&&P.claude.store["positions/q1"].sl===1.094,"W16 works on a position too (positions collection)");
      ok(!P.errs.length,"W17 no page errors",P.errs)}
    PB.close();PC.close()}
  /* ---------- P perf ---------- */
  {const probe=async html=>{const rec={timers:0,intervals:0,raf:0,listeners:{}};const P=await open(html,{view:"exec",ls:{sfpExSym:"EURUSD",sfpExTf:"m15"},before:w=>{const si=w.setInterval,st=w.setTimeout,rf=w.requestAnimationFrame;w.setInterval=(...a)=>{rec.intervals++;return si.apply(w,a)};w.setTimeout=(...a)=>{rec.timers++;return st.apply(w,a)};w.requestAnimationFrame=(...a)=>{rec.raf++;return rf.apply(w,a)};
        for(const o of [w,w.document]){const ae=o.addEventListener;o.addEventListener=function(t,...r){const k=(o===w?"w:":"d:")+t;rec.listeners[k]=(rec.listeners[k]||0)+1;return ae.call(this,t,...r)}}}});
      await P.settle();const a=rec.raf;await sleep(600);const idle=rec.raf-a;const out={intervals:rec.intervals,listeners:rec.listeners,idleRaf:idle};P.close();return out};
    const b=await probe(BHTML),c=await probe(HTML);ok(b.intervals===c.intervals,"P1 no new setInterval at load (base "+b.intervals+", build "+c.intervals+")");
    const dl={};for(const k of new Set([...Object.keys(b.listeners),...Object.keys(c.listeners)]))if((b.listeners[k]||0)!==(c.listeners[k]||0))dl[k]=(c.listeners[k]||0)-(b.listeners[k]||0);
    ok(JSON.stringify(dl)==='{"d:keydown":1}',"P2 the only new window / document listener is one keydown (no pointermove, wheel, resize, scroll)",dl);
    ok(c.idleRaf<=b.idleRaf+2,"P3 idle: no extra requestAnimationFrame callbacks (base "+b.idleRaf+", build "+c.idleRaf+" in 0.6 s)")}
  end()})().catch(e=>{console.error("CRASH",e);process.exit(1)});

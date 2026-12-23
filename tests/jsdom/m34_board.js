// m34_board.js <candidate.html>: M34 (T-48) the Studies tab is a freeform board and nothing else.
//  V  view: Studies shows the board in #studyEl, main is hidden, no Plan board / Notes / Week vs plan / Playbook, one toolbar of tools
//  E  editing: double-click sticky, typing, tool keys, delete, undo/redo, duplicate, colour, move, arrow that follows its card, pen
//  F  file: autosave to <folder>/studies/boards.json, daily backup, reload, broken file left alone, pictures under studies/board/,
//     studies/studies.json and the journal's records never touched
//  D  the week drawer lays out his own plan and charts; M  several boards; W no file access
"use strict";
const fs=require("fs");const {open,suite,sleep}=require("./lite.js");
const APP=process.argv[2];if(!APP){console.error("usage: node m34_board.js <candidate.html>");process.exit(2)}
const HTML=fs.readFileSync(APP,"utf8");const {ok,end}=suite("m34_board");
const FOLD="~/SFP Journal",BP=FOLD+"/studies/boards.json",SP=FOLD+"/studies/studies.json";
const OLD=JSON.stringify({app:"Market Desk",kind:"studies",v:1,notes:{n1:{title:"Asia sweep"}},playbook:{p1:{name:"London sweep"}}});
const pe=(P,el,type,x,y,o)=>el.dispatchEvent(new P.w.MouseEvent(type,Object.assign({bubbles:true,cancelable:true,clientX:x,clientY:y,button:0},o||{})));
const kd=(P,key,o)=>P.d.body.dispatchEvent(new P.w.KeyboardEvent("keydown",Object.assign({key,bubbles:true,cancelable:true},o||{})));
const Q=P=>P.ev("__mdSB._q");const items=P=>P.ev("__mdSB._q.boards[__mdSB._q.cur].items");
(async()=>{
  let saved;
  // V + E + F in the Mac app, with an old studies.json beside it
  {const P=await open(HTML,{view:"study",ls:{sfpStTab:"pb"},mutFiles:f=>{f[SP]=OLD}});await sleep(300);
    const st=P.$("#studyEl"),R=P.$("#studyEl .sfb");
    ok(st&&!st.hidden&&R,"V1 Studies shows the board in its own area");ok(P.$("#main").hidden,"V1 the main column is hidden on Studies");
    ok(!P.$(".stdy")&&!/Playbook|Plan board|Week vs plan/.test(st.textContent+P.$("#main").innerHTML),"V2 no Plan board, Notes, Week vs plan or Playbook",st.textContent.slice(0,200));
    ok(P.$$("#studyEl .bar [data-tool]").length===8&&P.$$("#studyEl .bar").length===1,"V3 one toolbar with select, hand, sticky, text, rect, ellipse, arrow, pen");
    ok(!P.$('#studyEl [data-sb="hint"]').hidden,"V4 an empty board says how to start");
    ok(/studies\/boards\.json/.test(P.$('#studyEl [data-sb="note"]').textContent),"V5 it says where it saves",P.$('#studyEl [data-sb="note"]').textContent);
    const vp=P.$('#studyEl [data-sb="vp"]');
    // E1 double-click: sticky, type, blur
    vp.dispatchEvent(new P.w.MouseEvent("dblclick",{bubbles:true,clientX:600,clientY:380}));await sleep(80);
    let I=items(P);ok(I.length===1&&I[0].type==="sticky","E1 double-click adds a sticky note",I);
    const tx=P.$("#studyEl .it.sticky .tx");ok(tx&&tx.getAttribute("contenteditable")==="true","E1 and opens it for typing");
    tx.textContent="Wait for the 14:00 release";tx.dispatchEvent(new P.w.FocusEvent("blur"));await sleep(700);
    I=items(P);ok(I[0].text==="Wait for the 14:00 release","E1 the text is kept",I[0]);
    let f=P.claude.files[BP];ok(typeof f==="string"&&JSON.parse(f).boards[Q(P).cur].items[0].text==="Wait for the 14:00 release","F1 saved by itself to studies/boards.json");
    ok(P.claude.files[SP]===OLD&&!P.claude.fsw.includes(SP),"F2 studies.json is left exactly as it was");
    ok(!P.claude.writes.some(k=>/^(studynotes|playbook)\//.test(k)),"F2 and the journal's study notes and plays aren't touched",P.claude.writes);
    ok(!Object.keys(P.claude.files).some(k=>k.includes("/backups/boards-")),"F3 no backup when there was no file before");
    // E2 tool keys and creating with a tool
    kd(P,"s");ok(Q(P).tool==="sticky","E2 S picks the sticky tool");kd(P,"v");ok(Q(P).tool==="select","E2 V back to select");
    kd(P,"r");pe(P,vp,"pointerdown",900,380);pe(P,vp,"pointerup",900,380);await sleep(60);const shp=P.$("#studyEl .it.shape .tx");if(shp)shp.dispatchEvent(new P.w.FocusEvent("blur"));
    I=items(P);ok(I.length===2&&I[1].type==="shape"&&I[1].shape==="rect"&&Q(P).tool==="select","E2 R then a click adds a rectangle and goes back to select",I.map(i=>i.type));
    // E3 delete, undo, redo, duplicate
    kd(P,"Delete");await sleep(30);ok(items(P).length===1,"E3 Delete removes the selection");
    kd(P,"z",{metaKey:true});await sleep(30);ok(items(P).length===2,"E3 Cmd+Z brings it back");
    kd(P,"z",{metaKey:true,shiftKey:true});await sleep(30);ok(items(P).length===1,"E3 Shift+Cmd+Z redoes");
    kd(P,"z",{metaKey:true});await sleep(30);
    const sEl=P.$("#studyEl .it.sticky");pe(P,sEl,"pointerdown",600,380);pe(P,vp,"pointerup",600,380);kd(P,"d",{metaKey:true});await sleep(30);
    I=items(P);ok(I.length===3&&I[2].type==="sticky"&&I[2].x===I[0].x+30,"E3 Cmd+D duplicates",I.map(i=>[i.type,i.x]));
    // E4 colour from the selection bar
    const sw=P.$$('#studyEl .ctx .sw')[1];ok(sw,"E4 the selection bar offers colours");if(sw)sw.dispatchEvent(new P.w.MouseEvent("click",{bubbles:true}));
    ok(items(P)[2].color==="#bbf7d0","E4 a colour changes the sticky",items(P)[2].color);
    // E5 move a sticky by dragging; arrow from it follows
    const id0=I[0].id,x0=I[0].x;kd(P,"a");const a0=P.$('#studyEl .it[data-id="'+id0+'"]');pe(P,a0,"pointerdown",600,380);pe(P,vp,"pointermove",600,700);await sleep(40);pe(P,vp,"pointerup",600,700);await sleep(30);
    I=items(P);const ar=I.find(i=>i.type==="arrow");ok(ar&&ar.from===id0,"E5 an arrow drawn from a sticky is joined to it",ar);
    const p1=P.ev("(function(){var a=__mdSB._q.boards[__mdSB._q.cur].items.find(function(i){return i.type==='arrow'});return a&&a.pts[0]})()");
    const e0=P.$('#studyEl .it[data-id="'+id0+'"]');pe(P,e0,"pointerdown",600,380);pe(P,vp,"pointermove",800,380);await sleep(40);pe(P,vp,"pointerup",800,380);await sleep(30);
    I=items(P);ok(I[0].x===x0+200,"E5 dragging moves the sticky",[x0,I[0].x]);
    const ln=P.$$("#studyEl svg.ink line:not(.hit)")[0];ok(ln&&+ln.getAttribute("x1")>x0+200,"E5 and the arrow's end moves with it",ln&&ln.getAttribute("x1"));
    // E6 pen
    kd(P,"p");pe(P,vp,"pointerdown",100,100);for(let i=1;i<8;i++){pe(P,vp,"pointermove",100+i*10,100+i*5);await sleep(20)}pe(P,vp,"pointerup",170,135);await sleep(30);
    ok(items(P).some(i=>i.type==="pen"&&i.pts.length>3),"E6 the pen draws a line");
    // E7 a pasted picture goes to studies/board/
    await P.ev("__mdSB.paste(new Blob([new Uint8Array([137,80,78,71])],{type:'image/png'}))");await sleep(700);
    const im=items(P).find(i=>i.type==="img");ok(im&&/^fs:studies\/board\/.+\.png$/.test(im.src),"E7 a pasted chart is saved under studies/board",im);
    ok(im&&(FOLD+"/"+im.src.slice(3)) in P.claude.files,"E7 the picture file is written");
    // V6 leaving and coming back keeps the same board
    await P.click(P.$('[data-view-go="plan"]'));await sleep(50);ok(P.$("#studyEl").hidden&&!P.$("#main").hidden,"V6 other tabs hide the board");
    await P.click(P.$('[data-view-go="study"]'));await sleep(50);ok(P.$("#studyEl .sfb")===R&&P.$$("#studyEl .it").length===items(P).filter(i=>i.type!=="pen"&&i.type!=="arrow").length,"V6 and Studies comes back as it was");
    await sleep(600);saved=P.claude.files[BP];ok(!P.errs.length,"no page errors",P.errs);P.close()}
  // F4 reload; F5 backup before the day's first change
  {const P=await open(HTML,{view:"study",mutFiles:f=>{f[BP]=saved;f[SP]=OLD}});await sleep(300);
    ok(items(P).length===JSON.parse(saved).boards[JSON.parse(saved).cur].items.length&&P.$$("#studyEl .it").length>0,"F4 the board is read back on the next start");
    P.ev("__mdSB._create('sticky',300,300)");await sleep(60);const t=P.$("#studyEl .it.sticky .tx[contenteditable=true]");if(t){t.textContent="x";t.dispatchEvent(new P.w.FocusEvent("blur"))}await sleep(700);
    const bk=Object.keys(P.claude.files).filter(k=>k.includes("/studies/backups/boards-"));ok(bk.length===1&&/boards-2026-12-15\.json$/.test(bk[0])&&P.claude.files[bk[0]]===saved,"F5 the file as it was is copied to backups before the day's first change",bk);
    ok(P.claude.files[SP]===OLD,"F5 studies.json still untouched");ok(!P.errs.length,"no page errors",P.errs);P.close()}
  // F6 a broken file is left alone
  {const P=await open(HTML,{view:"study",mutFiles:f=>{f[BP]="{broken"}});await sleep(300);
    const n=P.$('#studyEl [data-sb="note"]');ok(n&&n.classList.contains("err")&&/couldn.t be read/.test(n.textContent),"F6 the board says the file couldn't be read",n&&n.textContent);
    P.ev("__mdSB._create('sticky',300,300)");await sleep(600);ok(P.claude.files[BP]==="{broken"&&!P.claude.fsw.some(k=>k.includes("boards")),"F6 and nothing is written over it",P.claude.fsw);P.close()}
  // D the week drawer, M boards
  {const P=await open(HTML,{view:"study"});await sleep(300);
    P.$('#studyEl [data-sb="drawer"]').dispatchEvent(new P.w.MouseEvent("click",{bubbles:true}));await sleep(100);
    const d=P.$('#studyEl [data-sb="drw"]');ok(d.classList.contains("on")&&/Week of/.test(d.textContent),"D1 Week opens his week's plan and charts",d.textContent.slice(0,120));
    ok(/\u00b7 (LONG|SHORT)/.test(d.textContent),"D1 the plan of a market with a bias shows",d.textContent.slice(0,300));
    d.querySelector('[data-dw="lay"]').dispatchEvent(new P.w.MouseEvent("click",{bubbles:true}));await sleep(300);
    const I=items(P);ok(I[0].type==="text"&&/^Week of/.test(I[0].text)&&I.filter(i=>i.type==="sticky").length>=3,"D2 Lay out adds the week's title and a sticky per planned market",I.map(i=>i.type));
    ok(I.filter(i=>i.type==="sticky")[0].text.startsWith("US100")||I.filter(i=>i.type==="sticky")[0].text.indexOf("LONG")>0||/SHORT/.test(I.filter(i=>i.type==="sticky")[0].text),"D2 markets with a bias come first");
    const sel=P.$('#studyEl [data-sb="boards"]');sel.value="__new";sel.dispatchEvent(new P.w.Event("change",{bubbles:true}));await sleep(50);
    ok(Object.keys(Q(P).boards).length===2&&items(P).length===0,"M1 + New board opens an empty second board");
    sel.value="__ren";sel.dispatchEvent(new P.w.Event("change",{bubbles:true}));const inp=P.$("#studyEl .tl input");inp.value="Gold study";inp.dispatchEvent(new P.w.KeyboardEvent("keydown",{key:"Enter",bubbles:true}));await sleep(30);
    ok(P.ev("__mdSB._q.boards[__mdSB._q.cur].name")==="Gold study","M2 Rename names the board");
    sel.value="__del";sel.dispatchEvent(new P.w.Event("change",{bubbles:true}));const y=P.$('#studyEl [data-sb="delyes"]');ok(y&&/Gold study/.test(P.$("#studyEl .ask").textContent),"M3 Delete asks first");
    y.dispatchEvent(new P.w.MouseEvent("click",{bubbles:true}));await sleep(30);ok(Object.keys(Q(P).boards).length===1&&items(P).length>0,"M3 and goes back to the other board");
    ok(!P.errs.length,"no page errors",P.errs);P.close()}
  // W no file access
  {const P=await open(HTML,{view:"study",noDesk:true});await sleep(300);
    ok(P.$("#studyEl .sfb")&&/isn.t saved here|in this browser/.test(P.$('#studyEl [data-sb="note"]').textContent),"W1 without file access the board still works and says how it's kept",P.$('#studyEl [data-sb="note"]').textContent);
    P.ev("__mdSB._create('sticky',300,300)");await sleep(60);ok(items(P).length===1,"W1 a sticky can be added");ok(!P.errs.length,"no page errors",P.errs);P.close()}
  end()})().catch(e=>{console.log("CRASH",e&&e.stack||e);process.exit(1)});

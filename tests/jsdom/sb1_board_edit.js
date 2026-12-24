// sb1_board_edit.js <candidate.html>: SB1, Studies board. E double-click edits; C copy/cut/paste; G groups; A Arrange; P picture bar
// and crop; O an old board file loads unchanged; undo and persistence.
"use strict";
const fs=require("fs");const {open,suite,sleep}=require("./lite.js");
const APP=process.argv[2];if(!APP){console.error("usage: node sb1_board_edit.js <candidate.html>");process.exit(2)}
const HTML=fs.readFileSync(APP,"utf8");const {ok,end}=suite("sb1_board_edit");
const BP="~/SFP Journal/studies/boards.json";
// world = client - (600,380) with this view
const ITEMS=[{id:"s1",type:"sticky",x:0,y:0,w:100,h:80,text:"one",color:"#fde68a"},{id:"t1",type:"text",x:200,y:20,w:120,h:40,text:"two",color:""},
  {id:"r1",type:"shape",shape:"rect",x:420,y:100,w:60,h:60,text:"box",color:"#3aa8ff"},{id:"e1",type:"shape",shape:"ellipse",x:0,y:200,w:80,h:50,text:"",color:""},
  {id:"a1",type:"arrow",pts:[[50,40],[260,40]],from:"s1",to:"t1",color:""},{id:"p1",type:"pen",pts:[[300,300],[320,330],[360,340]],color:"",wd:3},
  {id:"i1",type:"img",x:100,y:-300,w:400,h:200,src:"fs:studies/board/a.png",cap:"chart"}];
const FILE=JSON.stringify({app:"Market Desk",kind:"studies-boards",v:1,cur:"b1",boards:{b1:{id:"b1",name:"Board 1",items:ITEMS,view:{x:600,y:380,z:1}},b2:{id:"b2",name:"Two",items:[],view:{x:600,y:380,z:1}}}});
const files=f=>{f[BP]=FILE;f["~/SFP Journal/studies/board/a.png"]={b64:"iVBORw0KGgo="}};
const me=(P,el,type,x,y,o)=>el.dispatchEvent(new P.w.MouseEvent(type,Object.assign({bubbles:true,cancelable:true,clientX:x,clientY:y,button:0},o||{})));
const kd=(P,key,o)=>P.d.body.dispatchEvent(new P.w.KeyboardEvent("keydown",Object.assign({key,bubbles:true,cancelable:true},o||{})));
const Q=P=>P.ev("__mdSB._q");const items=P=>P.ev("__mdSB._q.boards[__mdSB._q.cur].items");
const one=(P,id)=>items(P).find(i=>i.id===id),el=(P,id)=>P.$('#studyEl .it[data-id="'+id+'"]')||P.$('#studyEl .hit[data-id="'+id+'"]'),J=x=>JSON.stringify(x);
const vpx=P=>P.$('#studyEl [data-sb="vp"]');
const press=(P,id,o)=>{const t=id?el(P,id):vpx(P);me(P,t,"pointerdown",600,380,o);me(P,vpx(P),"pointerup",600,380,o)};
const pick=(P,ids)=>{press(P,null);ids.forEach((id,n)=>press(P,id,n?{shiftKey:true}:{}))};
const sel=P=>[...Q(P).sel].sort().join();
const clipEv=(P,type,store)=>{const e=new P.w.Event(type,{bubbles:true,cancelable:true});Object.defineProperty(e,"clipboardData",{value:{items:store.img?[{kind:"file",type:"image/png",getAsFile:()=>null}]:[],get types(){return Object.keys(store.d)},setData:(k,v)=>{store.d[k]=v},getData:k=>store.d[k]||""}});P.d.body.dispatchEvent(e);return e};
const click=(P,n)=>n.dispatchEvent(new P.w.MouseEvent("click",{bubbles:true,cancelable:true}));
const ar=(P,k)=>P.$('#studyEl .apop [data-ar="'+k+'"]');
const drag=async(P,t,x1,y1,x2,y2)=>{me(P,t,"pointerdown",x1,y1);me(P,P.d.body,"pointermove",x2,y2);await sleep(30);me(P,P.d.body,"pointerup",x2,y2);await sleep(30)};
const run=async(fn)=>{const P=await open(HTML,{view:"study",mutFiles:files});await sleep(300);await fn(P);ok(!P.errs.length,"no page errors",P.errs);P.close()};
(async()=>{
  await run(async P=>{ok(J(items(P))===J(ITEMS),"O1 an old board loads unchanged");await sleep(600);ok(P.claude.files[BP]===FILE,"O1 and is not rewritten by loading")});
  // E double-click
  await run(async P=>{for(const id of ["s1","t1","r1","e1"]){const n=items(P).length;me(P,el(P,id),"dblclick",600,380);await sleep(60);const tx=el(P,id).querySelector(".tx");
      ok(items(P).length===n&&tx.getAttribute("contenteditable")==="true","E1 double-click edits "+id+" and adds nothing");tx.textContent="new "+id;tx.dispatchEvent(new P.w.FocusEvent("blur"));ok(one(P,id).text==="new "+id,"E1 the edit of "+id+" is kept")}
    const n=items(P).length;for(const t of [el(P,"i1"),P.$('#studyEl .hit[data-id="a1"]'),P.$('#studyEl .hit[data-id="p1"]')])me(P,t,"dblclick",600,380);await sleep(60);
    ok(items(P).length===n&&!P.$('#studyEl [contenteditable="true"]'),"E2 double-click on a picture, arrow or pen stroke does nothing");
    me(P,vpx(P),"dblclick",900,600);await sleep(60);ok(items(P).length===n+1&&items(P)[n].type==="sticky","E3 double-click on empty canvas still makes a sticky");
    kd(P,"z",{metaKey:true});await sleep(30);P.d.activeElement&&P.d.activeElement.blur&&P.d.activeElement.blur();await sleep(600);ok(JSON.parse(P.claude.files[BP]).boards.b1.items.find(i=>i.id==="s1").text==="new s1","E4 edits are saved")});
  // C copy, cut, paste
  await run(async P=>{const st={d:{}};pick(P,["s1","t1","a1"]);clipEv(P,"copy",st);ok(st.d["text/plain"]==="one\n\ntwo"&&st.d["application/x-md-board-items"],"C1 copy writes the text and a marker to the system clipboard",st.d);
    clipEv(P,"paste",st);let I=items(P),n=I.slice(ITEMS.length);const s=n.find(i=>i.type==="sticky"),t=n.find(i=>i.type==="text"),a=n.find(i=>i.type==="arrow");
    ok(n.length===3&&s.x===20&&s.y===20&&sel(P)===n.map(i=>i.id).sort().join(),"C2 paste offsets by 20 and selects the copies",n);ok(a.from===s.id&&a.to===t.id,"C3 an arrow keeps its joins when both ends are copied");
    clipEv(P,"paste",st);ok(items(P).slice(-3)[0].x===40,"C4 a repeated paste keeps offsetting");
    kd(P,"z",{metaKey:true});ok(items(P).length===ITEMS.length+3,"C5 one paste is one undo step");kd(P,"z",{metaKey:true,shiftKey:true});ok(items(P).length===ITEMS.length+6,"C5 and redo");
    pick(P,["a1","s1"]);clipEv(P,"copy",st);clipEv(P,"paste",st);const f=items(P).slice(-2).find(i=>i.type==="arrow");ok(f&&!f.from&&!f.to,"C6 an arrow with one end not copied becomes a free arrow",f);
    pick(P,["p1","i1"]);kd(P,"c",{metaKey:true});me(P,vpx(P),"pointermove",700,500);clipEv(P,"paste",{d:{}});const im=items(P).slice(-1)[0],pn=items(P).slice(-2)[0];
    ok(im.type==="img"&&im.src===ITEMS[6].src&&pn.type==="pen","C7 Cmd+C then paste copies pictures and pen strokes",[pn.type,im.type]);
    const xs=[...pn.pts.map(p=>p[0]),im.x,im.x+im.w],ys=[...pn.pts.map(p=>p[1]),im.y,im.y+im.h];ok(Math.abs((Math.min(...xs)+Math.max(...xs))/2-100)<1.5&&Math.abs((Math.min(...ys)+Math.max(...ys))/2-120)<1.5,"C8 paste lands at the pointer",[im.x,im.y]);
    me(P,vpx(P),"pointerleave",0,0);let m=items(P).length;clipEv(P,"paste",{d:{"text/plain":"outside"}});ok(items(P).length===m,"C9 outside text does nothing, as before");
    pick(P,["s1"]);kd(P,"x",{metaKey:true});ok(!one(P,"s1"),"C10 Cmd+X cuts");const sb=P.$('#studyEl [data-sb="boards"]');sb.value="b2";sb.dispatchEvent(new P.w.Event("change",{bubbles:true}));await sleep(30);
    clipEv(P,"paste",{d:{}});ok(items(P).length===1&&items(P)[0].text==="one","C11 paste works on another board");await sleep(700);ok(JSON.parse(P.claude.files[BP]).boards.b2.items.length===1,"C12 the paste is saved");
    me(P,el(P,items(P)[0].id),"dblclick",600,380);await sleep(60);m=items(P).length;kd(P,"c",{metaKey:true});const e=new P.w.Event("paste",{bubbles:true,cancelable:true});Object.defineProperty(e,"clipboardData",{value:{items:[],types:[],getData:()=>""}});P.$('#studyEl [contenteditable="true"]').dispatchEvent(e);
    ok(!e.defaultPrevented&&items(P).length===m,"C13 while editing, copy and paste are left to the text")});
  // G groups
  await run(async P=>{pick(P,["s1","t1"]);kd(P,"g",{metaKey:true});const g=one(P,"s1").g;ok(g&&one(P,"t1").g===g,"G1 Cmd+G groups");
    press(P,null);press(P,"s1");ok(sel(P)==="s1,t1","G2 a group selects as one",sel(P));
    const x=one(P,"t1").x;me(P,el(P,"s1"),"pointerdown",600,380);me(P,vpx(P),"pointermove",630,380);await sleep(30);me(P,vpx(P),"pointerup",630,380);ok(one(P,"s1").x===30&&one(P,"t1").x===x+30,"G3 and moves as one");
    ok(one(P,"a1").from==="s1"&&one(P,"a1").to==="t1","G3 arrows joined to members stay joined");
    me(P,el(P,"t1"),"dblclick",600,380);await sleep(60);const tx=el(P,"t1").querySelector(".tx");ok(tx.getAttribute("contenteditable")==="true","G4 double-click edits an item inside a group");tx.dispatchEvent(new P.w.FocusEvent("blur"));
    press(P,null);press(P,"s1");const gh=P.$("#studyEl .gbox .gh"),before=J(items(P));ok(gh&&P.$("#studyEl .gbox").style.display==="block","G5 a selected group has one resize frame");
    await drag(P,gh,500,500,820,580);const s=one(P,"s1"),t=one(P,"t1");ok(s.w===200&&t.w===240&&s.x===30&&t.x===30+2*(x+30-30),"G5 resizing scales the members proportionally",[s,t]);
    kd(P,"z",{metaKey:true});ok(J(items(P))===before,"G5 one undo step");
    press(P,null);press(P,"s1");kd(P,"d",{metaKey:true});const d=items(P).slice(-2);ok(d[0].g&&d[0].g===d[1].g&&d[0].g!==g,"G6 a duplicated group is a new group",d.map(i=>i.g));
    const st={d:{}};press(P,null);press(P,"s1");clipEv(P,"copy",st);clipEv(P,"paste",st);const p=items(P).slice(-2);ok(p.length===2&&p[0].g&&p[0].g===p[1].g&&p[0].g!==g,"G7 and so is a pasted group");
    press(P,null);press(P,"s1");click(P,P.$('#studyEl .ctx [data-cx="front"]'));ok(items(P).slice(-2).map(i=>i.id).join()==="s1,t1","G8 a group layers as one");
    kd(P,"Delete");ok(!one(P,"s1")&&!one(P,"t1"),"G9 and deletes as one");kd(P,"z",{metaKey:true});
    await sleep(700);ok(JSON.parse(P.claude.files[BP]).boards.b1.items.find(i=>i.id==="s1").g===g,"G10 the group is saved");
    press(P,null);press(P,"s1");kd(P,"g",{metaKey:true,shiftKey:true});ok(!one(P,"s1").g&&!one(P,"t1").g,"G11 Shift+Cmd+G ungroups");kd(P,"z",{metaKey:true});ok(one(P,"s1").g===g,"G11 and undo brings the group back")});
  // A Arrange
  await run(async P=>{const btn=P.$("#studyEl .abtn");pick(P,["s1"]);ok(btn.style.display==="none","A1 no Arrange button for one item");pick(P,["s1","t1"]);ok(btn.style.display==="grid","A1 it shows for two or more");
    click(P,btn);ok(P.$("#studyEl .apop").style.display==="flex"&&P.$$("#studyEl .apop [data-ar]").length===10,"A2 the popover has align, distribute and group");
    ok(ar(P,"dh").disabled&&!ar(P,"l").disabled&&ar(P,"ungroup").disabled&&!ar(P,"group").disabled,"A3 distribute needs three, ungroup needs a group");
    const same=(k,f,ids)=>{pick(P,ids);click(P,btn);const before=J(items(P));click(P,ar(P,k));const v=ids.map(id=>f(one(P,id)));ok(Math.max(...v)-Math.min(...v)<=1,"A4 align "+k,v);kd(P,"z",{metaKey:true});ok(J(items(P))===before,"A4 one undo step ("+k+")")};
    const ids=["s1","t1","r1"];same("l",i=>i.x,ids);same("c",i=>i.x+i.w/2,ids);same("r",i=>i.x+i.w,ids);same("t",i=>i.y,ids);same("m",i=>i.y+i.h/2,ids);same("b",i=>i.y+i.h,ids);
    for(const [k,p,s] of [["dh","x","w"],["dv","y","h"]]){pick(P,["s1","t1","r1","e1"]);click(P,btn);click(P,ar(P,k));const U=["s1","t1","r1","e1"].map(id=>one(P,id)).sort((a,b)=>a[p]+a[s]/2-b[p]-b[s]/2);const g=U.slice(1).map((u,n)=>u[p]-U[n][p]-U[n][s]);ok(Math.max(...g)-Math.min(...g)<=2,"A5 distribute "+k+" leaves equal gaps",g);kd(P,"z",{metaKey:true})}
    pick(P,["s1","t1"]);click(P,btn);click(P,ar(P,"group"));ok(one(P,"s1").g&&!ar(P,"ungroup").disabled&&ar(P,"l").disabled,"A6 Group from the popover; one unit has nothing to align");
    const dx=one(P,"t1").x-one(P,"s1").x;press(P,"r1",{shiftKey:true});click(P,btn);click(P,ar(P,"r"));ok(one(P,"t1").x-one(P,"s1").x===dx&&one(P,"t1").x+120===one(P,"r1").x+60,"A7 a group aligns as one unit",[one(P,"s1").x,one(P,"t1").x,one(P,"r1").x]);
    press(P,null);press(P,"s1");click(P,btn);click(P,ar(P,"ungroup"));ok(!one(P,"s1").g,"A8 Ungroup from the popover");kd(P,"Escape");ok(P.$("#studyEl .apop").style.display==="none","A9 Esc closes the popover")});
  // P picture bar and crop
  await run(async P=>{const bar=P.$("#studyEl .pbar"),pb=k=>bar.querySelector('[data-pic="'+k+'"]');pick(P,["i1"]);ok(bar.style.display==="flex"&&pb("replace")&&pb("crop")&&pb("preview"),"P1 one picture has Replace, Crop, Preview");
    pick(P,["s1"]);ok(bar.style.display==="none","P1 other items don't");pick(P,["i1"]);
    click(P,pb("preview"));ok(P.$("#studyEl .pv img"),"P2 Preview opens full view");kd(P,"Delete");ok(one(P,"i1"),"P2 keys don't act on the board behind it");kd(P,"Escape");ok(!P.$("#studyEl .pv"),"P2 Esc closes it");
    click(P,pb("preview"));click(P,P.$("#studyEl .pv"));ok(!P.$("#studyEl .pv"),"P2 so does a click");
    const h=k=>P.$('#studyEl .crop [data-h="'+k+'"]');click(P,pb("crop"));ok(h("se")&&pb("reset"),"P3 crop mode has handles and Reset crop");
    await drag(P,h("e"),500,200,400,200);kd(P,"Escape");ok(!P.$("#studyEl .crop")&&!one(P,"i1").crop&&one(P,"i1").w===400,"P4 Esc cancels");
    click(P,pb("crop"));await drag(P,h("e"),500,200,400,200);await drag(P,h("n"),500,200,500,250);kd(P,"Enter");let i=one(P,"i1");
    ok(i.w===300&&i.h===150&&i.y===-250&&J(i.crop)===J({x:0,y:.25,w:.75,h:.75}),"P5 Enter applies; the crop is stored as fractions",i);
    ok(el(P,"i1").querySelector("img").getAttribute("style").includes("width:133.3"),"P5 the board shows the cropped part");
    await sleep(700);ok(JSON.parse(P.claude.files[BP]).boards.b1.items.find(x=>x.id==="i1").crop.w===.75,"P6 saved");
    kd(P,"z",{metaKey:true});ok(!one(P,"i1").crop&&one(P,"i1").w===400&&!el(P,"i1").querySelector("img").getAttribute("style"),"P7 undo");kd(P,"z",{metaKey:true,shiftKey:true});
    pick(P,["i1"]);click(P,pb("crop"));click(P,pb("reset"));me(P,vpx(P),"pointerdown",900,700);i=one(P,"i1");ok(!i.crop&&i.w===400&&i.h===200&&i.y===-300,"P8 Reset crop, then a click elsewhere applies",i);
    pick(P,["i1"]);click(P,pb("replace"));const f=P.$('#studyEl [data-sb="rfile"]');Object.defineProperty(f,"files",{configurable:true,value:[new P.w.Blob([new Uint8Array([137,80,78,71])],{type:"image/png"})]});
    const n=items(P).length,src=one(P,"i1").src;f.dispatchEvent(new P.w.Event("change"));await sleep(700);i=one(P,"i1");ok(items(P).length===n&&i.src!==src&&i.x===100&&i.y===-300&&i.w===400,"P9 Replace keeps the position and width",i);
    kd(P,"z",{metaKey:true});ok(one(P,"i1").src===src,"P9 undo")});
  end()})().catch(e=>{console.log("CRASH",e&&e.stack||e);process.exit(1)});

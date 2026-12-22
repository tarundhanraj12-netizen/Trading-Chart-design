// m30_studies.js <candidate.html>: M30 (T-43) Studies' own file and the Playbook; M29 (T-42) the Calendar's end-of-file line.
//  F  file mode: first run copies the journal's studynotes into <folder>/studies/studies.json (journal untouched); edits go to the file,
//     not the db; a daily backup copy before the day's first change; reload reads the file; a broken file is never overwritten
//  W  no file access: notes and plays stay in the db ("studynotes", "playbook")
//  P  Playbook: new play, name, status, markets, sessions, written parts, checklist + ticks, linked trades and tag-matched trades,
//     stats, duplicate, delete with a question; never writes a trade
//  C  Calendar: the end-of-file line when the file stops before the week's end, none when it covers it
"use strict";
const fs=require("fs");const {open,suite,FIX}=require("./lite.js");
const APP=process.argv[2];if(!APP){console.error("usage: node m30_studies.js <candidate.html>");process.exit(2)}
const HTML=fs.readFileSync(APP,"utf8");const {ok,end}=suite("m30_studies");
const NOTE={title:"Asia sweep",body:"Swept Asia low then ran",tags:["sweep"],ws:"2026-12-14",asset:"EURUSD",trades:[],shots:[],created:"2026-12-14T10:00:00.000Z",updated:"2026-12-14T10:00:00.000Z"};
const fold=s=>((s.settings&&s.settings.folder)||(s["settings/app"]&&s["settings/app"].folder)||"~/SFP Journal").replace(/\/+$/,"");
(async()=>{
  let F0,saved;
  if(/MARKET DESK M34/.test(HTML))console.log("  skip F, W, P: Studies no longer shows notes or plays (M34, T-48); their data is checked in m34_board.js");else{
  // F1 first run in the Mac app
  {const P=await open(HTML,{view:"study",ls:{sfpStTab:"notes"},mutDb:s=>{s["studynotes/n1"]=NOTE}});const st=P.claude.store,folder=fold(st),path=folder+"/studies/studies.json";F0=folder;
    await P.settle();const f=P.claude.files[path];ok(typeof f==="string","F1 studies.json written on first run at "+path,Object.keys(P.claude.files).filter(k=>k.includes("studies")));
    const j=f&&JSON.parse(f);ok(j&&j.kind==="studies"&&j.v===1&&j.notes.n1&&j.notes.n1.title==="Asia sweep","F1 the journal's note copied into the file",j&&Object.keys(j.notes));
    ok(st["studynotes/n1"]&&st["studynotes/n1"].title==="Asia sweep","F1 the journal keeps its copy");
    ok(P.$(".stdy .stsrc")&&/studies\/studies\.json/.test(P.$(".stdy .stsrc").textContent),"F1 the tab says where notes are kept",P.$(".stdy .stsrc")&&P.$(".stdy .stsrc").textContent);
    ok([...P.d.querySelectorAll('.stdy [data-st="open"]')].length===1,"F1 the note is listed");
    // edit the note: goes to the file only
    await P.click(P.$('.stdy [data-st="open"]'));const ti=P.$('.stdy [data-stn="title"]');ti.value="Asia sweep, London";const w0=P.claude.writes.length;await P.fire(ti,"change");await new Promise(r=>setTimeout(r,700));
    const j2=JSON.parse(P.claude.files[path]);ok(j2.notes.n1.title==="Asia sweep, London","F2 an edit lands in the file");ok(!P.claude.writes.slice(w0).some(k=>k.startsWith("studynotes/")),"F2 and not in the journal's records",P.claude.writes.slice(w0));
    const bk=Object.keys(P.claude.files).filter(k=>k.includes("/studies/backups/"));ok(bk.length===1&&/studies-2026-12-15\.json$/.test(bk[0]),"F2 one backup for the day before the first change",bk);
    ok(JSON.parse(P.claude.files[bk[0]]).notes.n1.title==="Asia sweep","F2 the backup holds the file as it was");
    // new note + second change same day: still one backup
    await P.click(P.$('.stdy [data-st="new"]'));await new Promise(r=>setTimeout(r,700));const j3=JSON.parse(P.claude.files[path]);ok(Object.keys(j3.notes).length===2,"F3 a new note is saved in the file");
    ok(Object.keys(P.claude.files).filter(k=>k.includes("/studies/backups/")).length===1,"F3 still one backup that day");
    saved=P.claude.files[path];ok(!P.errs.length,"F no page errors",P.errs);P.close()}
  // F4 reload reads the file (journal has a different, stale copy)
  {const P=await open(HTML,{view:"study",ls:{sfpStTab:"notes"},mutDb:s=>{s["studynotes/n1"]=NOTE},mutFiles:f=>{f[F0+"/studies/studies.json"]=saved}});
    const t=[...P.d.querySelectorAll('.stdy [data-st="open"] b')].map(b=>b.textContent);ok(t.length===2&&t.includes("Asia sweep, London"),"F4 next start reads the file, not the journal",t);P.close()}
  // F5 a broken file is left alone
  {const P=await open(HTML,{view:"study",ls:{sfpStTab:"notes"},mutDb:s=>{s["studynotes/n1"]=NOTE},mutFiles:f=>{f[F0+"/studies/studies.json"]="{not json"}});
    ok(P.$(".stdy .sterr")&&/couldn.t be read/.test(P.$(".stdy .sterr").textContent),"F5 the tab says the file couldn't be read",P.$(".stdy .sterr")&&P.$(".stdy .sterr").textContent);
    const b=P.$('.stdy [data-st="new"]');if(b)await P.click(b);await new Promise(r=>setTimeout(r,700));ok(P.claude.files[F0+"/studies/studies.json"]==="{not json"&&!P.claude.fsw.some(k=>k.includes("studies/")),"F5 nothing is written over it",P.claude.fsw);P.close()}
  // W web app: no file access
  {const P=await open(HTML,{view:"study",noDesk:true,ls:{sfpStTab:"pb"}});await P.click(P.$('.stdy [data-st="pbnew"]'));const nm=P.$('.stdy [data-stq="name"]');nm.value="London sweep";await P.fire(nm,"change");
    const k=Object.keys(P.claude.store).filter(x=>x.startsWith("playbook/"));ok(k.length===1&&P.claude.store[k[0]].name==="London sweep","W without file access a play goes to the journal's playbook records",k);
    ok(/kept in your journal here/.test((P.$(".stdy .stsrc")||{}).textContent||""),"W the tab says so");P.close()}
  // P Playbook in the Mac app
  {const P=await open(HTML,{view:"study",ls:{sfpStTab:"pb",sfpUnit:"r"},mutDb:s=>{s["trades/tx2"]={date:"2026-12-10",week:"2026-12-08",asset:"EURUSD",side:"short",time:"08:15",entry:"1.08",stop:"",exit:"",r:"2",usd:"",note:"",tags:[]}}});const path=F0+"/studies/studies.json";
    ok(P.$(".stdy .sttabs")&&[...P.d.querySelectorAll(".stdy .sttabs [role=tab]")].map(b=>b.textContent).join("|")==="Plan board|Notes|Playbook|Week vs plan","P1 four Studies views");
    ok(/No plays yet/.test(P.$(".stdy .stempty").textContent),"P1 empty state");
    await P.click(P.$('.stdy [data-st="pbnew"]'));const nm=P.$('.stdy [data-stq="name"]');ok(!!nm,"P2 a new play opens its editor");nm.value="London sweep";await P.fire(nm,"change");
    for(const [sel,lab] of [['[data-st="pbst"][data-v="testing"]',"status"],['[data-st="pbmk"][data-v="EURUSD"]',"market"],['[data-st="pbses"][data-v="London"]',"session"]])await P.click(P.$(".stdy "+sel));
    const tr=P.$('.stdy [data-stq="trig"]');tr.value="1m close back inside the range";await P.fire(tr,"change");
    const ck=P.$('.stdy [data-stq="check"]');ck.value="Weekly bias agrees\n\nNews clear for 30 minutes \n";await P.fire(ck,"change");
    await new Promise(r=>setTimeout(r,700));let j=JSON.parse(P.claude.files[path]),p=Object.values(j.playbook)[0];
    ok(p&&p.name==="London sweep"&&p.status==="testing"&&p.markets.join()==="EURUSD"&&p.sessions.join()==="London"&&p.trig==="1m close back inside the range","P2 name, status, market, session, trigger saved",p);
    ok(p&&JSON.stringify(p.check)==='["Weekly bias agrees","News clear for 30 minutes"]',"P2 checklist: one line each, blanks dropped",p&&p.check);
    ok(!Object.keys(P.claude.store).some(k=>k.startsWith("playbook/")),"P2 nothing in the journal's records in the Mac app");
    const boxes=[...P.d.querySelectorAll('.stdy [data-st="pbtick"]')];ok(boxes.length===2,"P3 the checklist shows as ticks");await P.click(boxes[0]);
    ok(P.$('.stdy [data-st="pbtick"][data-i="0"]').checked&&P.$('.stdy .pbchk .done'),"P3 a tick shows");j=JSON.parse(P.claude.files[path]);ok(!("tick" in Object.values(j.playbook)[0])&&!JSON.stringify(j).includes("pbTick"),"P3 ticks are not saved");
    // trades: link one by hand; a trade tagged with the name joins by itself
    const cand=[...P.d.querySelectorAll('.stdy [data-st="pbtrade"]')];ok(cand.length>0,"P4 recent EURUSD trades offered",cand.length);
    const tradesBefore=JSON.stringify(Object.keys(P.claude.store).filter(k=>k.startsWith("trades/")).map(k=>P.claude.store[k]));
    if(cand[0]){const tid=cand[0].dataset.tid;await P.click(cand[0]);await new Promise(r=>setTimeout(r,700));j=JSON.parse(P.claude.files[path]);p=Object.values(j.playbook)[0];ok(p.trades.includes(tid),"P4 a tapped trade is linked",p.trades)}
    ok(/1<\/b> trade/.test(P.$(".stdy .pbsum").innerHTML),"P4 stats count it",P.$(".stdy .pbsum").textContent);
    ok(JSON.stringify(Object.keys(P.claude.store).filter(k=>k.startsWith("trades/")).map(k=>P.claude.store[k]))===tradesBefore,"P4 no trade record is changed");
    // duplicate and delete
    await P.click(P.$('.stdy [data-st="pbdup"]'));await new Promise(r=>setTimeout(r,700));j=JSON.parse(P.claude.files[path]);const L=Object.values(j.playbook);
    ok(L.length===2&&L.some(x=>x.name==="London sweep (copy)"&&x.status==="draft"&&x.trades.length===0),"P5 duplicate: a draft copy with no trades",L.map(x=>x.name));
    await P.click(P.$('.stdy [data-st="pbdel"]'));ok(/Delete this play/.test(P.$(".stdy .stfoot").textContent),"P5 delete asks first");await P.click(P.$('.stdy [data-st="pbdelyes"]'));await new Promise(r=>setTimeout(r,700));
    j=JSON.parse(P.claude.files[path]);ok(Object.keys(j.playbook).length===1,"P5 deleted after yes");ok(!P.errs.length,"P no page errors",P.errs);P.close()}
  // P6 tag match
  {const P=await open(HTML,{view:"study",ls:{sfpStTab:"pb"},mutDb:s=>{s["trades/tx1"]={date:"2026-12-09",week:"2026-12-08",asset:"GBPUSD",side:"long",time:"08:00",entry:"1",stop:"",exit:"",r:"1.5",usd:"",note:"",tags:["London Sweep"]}},
      mutFiles:f=>{f[F0+"/studies/studies.json"]=JSON.stringify({app:"Market Desk",kind:"studies",v:1,notes:{},playbook:{pbA:{name:"London sweep",status:"live",markets:[],sessions:[],check:[],shots:[],trades:[]}}})}});
    await P.click(P.$('.stdy [data-st="pbopen"]'));ok(P.$('.stdy [data-st="pbtrade"][data-tid="tx1"]')&&P.$('.stdy [data-st="pbtrade"][data-tid="tx1"]').disabled,"P6 a trade tagged with the play's name is counted (case aside)",P.$(".stdy .pbsum").textContent);P.close()}
  }
  // C calendar end-of-file line
  {const last=FIX.calendar.map(l=>l.slice(0,10)).sort().pop();const P=await open(HTML,{view:"cal"});const t=()=>[...P.d.querySelectorAll(".ec .el-notes .el-ne")].map(x=>x.textContent).join(" | ");
    const nx=P.$('.ec [data-cx="wk"][data-n="7"]');for(let i=0;i<3;i++){await P.click(nx)}
    ok(/The news calendar file ends on /.test(t()),"C1 three weeks ahead: the line says the file ends ("+last+")",t());
    await P.click(P.$('.ec [data-cx="wk"][data-n="0"]'));ok(!(last>="2026-12-20")||!/ends on/.test(t()),"C2 a week the file covers: no line",t());P.close()}
  end()})().catch(e=>{console.log("CRASH "+e.stack);process.exit(1)});

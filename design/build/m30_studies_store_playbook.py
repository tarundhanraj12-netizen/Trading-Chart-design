#!/usr/bin/env python3
"""MARKET DESK M30 (DECISIONS T-43): Studies keeps its own file, and gets a Playbook.
- Tarun (20 Dec): "we will be also adding a playbook section, in studies or journal tab, but we need studies tab its own storage".
- Storage: in the Mac app (file access on), Studies keeps its notes and playbook in one file of its own,
  <journal folder>/studies/studies.json, next to the studies/ screenshots, instead of the journal's "studynotes" records. Before the first
  change of each New York day the file as it was is copied to studies/backups/studies-<date>.json (once a day). The first time, the notes
  already in the journal are copied in (the journal keeps its copy; nothing is deleted). A file that can't be read is left untouched and
  the tab says so; nothing is written over it. Without file access (Claude's web app) Studies keeps using the journal's records
  ("studynotes", and "playbook" for plays), as before.
- Playbook: a fourth Studies view. Each play (setup) has a name, a status (In use, Testing, Draft, Retired), markets, sessions (London
  02:00-05:00, New York 07:00-10:00), timeframes, five written parts (when it's on, entry trigger, stop, targets and management, don't take
  it when), a checklist (one line each, ticked before a trade and cleared on leaving), example charts (pasted, saved under
  studies/playbook/<id>/), and the trades that used it: trades he links by hand, plus journal trades tagged with the play's name and chart
  positions whose setup has that name. The play shows their count, wins and net (R or $, as the app's unit). The app writes nothing of its
  own into a play and never suggests a rule, a bias or a signal.
Run from the repo root after M29: python3 design/build/m30_studies_store_playbook.py
"""
import hashlib, sys

P = 'app/market-desk.html'
BASE = '8c19b2b5b1840206654463437d76a01f1258752c61b84a556d1019661d88f055'
raw = open(P, 'rb').read(); s = raw.decode('utf-8')
if 'MARKET DESK M30' in s: sys.exit('M30 already applied')
if hashlib.sha256(raw).hexdigest() != BASE: sys.exit('base SHA mismatch: found ' + hashlib.sha256(raw).hexdigest())


def R(a, b, n=1):
    global s
    c = s.count(a)
    if c != n: sys.exit('expected %d match(es), found %d for: %s' % (n, c, a[:100]))
    s = s.replace(a, b)


# ---------- CSS ----------
R('.stdy .stempty{padding:18px;color:var(--mut);font-size:13.5px;display:flex;flex-direction:column;gap:10px;align-items:flex-start}\n',
  '.stdy .stempty{padding:18px;color:var(--mut);font-size:13.5px;display:flex;flex-direction:column;gap:10px;align-items:flex-start}\n'
  '/* MARKET DESK M30 (T-43): Studies storage line and the Playbook view */\n'
  '.stdy .sterr{margin:0;color:var(--dn);font-size:13px;font-weight:500}\n'
  '.stdy .stsrc{margin:0;color:var(--faint);font-size:12px}\n'
  '.stdy .pbst{font-size:11px;font-weight:600;border-radius:999px;padding:1px 7px;margin-left:6px;background:var(--soft);color:var(--ink2);vertical-align:1px}\n'
  '.stdy .pbst.live{background:var(--pros);color:var(--pro)}\n'
  '.stdy .pbst.retired{background:none;color:var(--faint)}\n'
  '.stdy .pbgrid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px}\n'
  '.stdy .pbgrid label{display:flex;flex-direction:column;gap:4px}\n'
  '.stdy .pbsum{display:flex;gap:14px;flex-wrap:wrap;font-size:13px;color:var(--ink2)}\n'
  '.stdy .pbsum b{color:var(--ink);font-variant-numeric:tabular-nums}\n'
  '.stdy .pbchk{display:flex;flex-direction:column;gap:4px}\n'
  '.stdy .pbchk label{display:flex;gap:8px;align-items:flex-start;font-size:13.5px;cursor:pointer}\n'
  '.stdy .pbchk input{margin-top:3px}\n'
  '.stdy .pbchk .done{color:var(--mut);text-decoration:line-through}\n'
  '@media(max-width:860px){.stdy .pbgrid{grid-template-columns:minmax(0,1fr)}}\n'
  '/* END MARKET DESK M30 */\n')

# ---------- state, storage ----------
R('const ST={d:{},subs:false,ld:0,ask:"",dl:{}};', 'const ST={d:{},pb:{},subs:false,ld:0,ask:"",dl:{}};')
R('S.stTab=v==="notes"||v==="rv"?v:"board"', 'S.stTab=v==="notes"||v==="rv"||v==="pb"?v:"board"')
R('const stTyping=()=>{const a=document.activeElement;return!!(a&&a.dataset&&(a.dataset.stn||a.dataset.stp)&&main.contains(a))};',
  'const stTyping=()=>{const a=document.activeElement;return!!(a&&a.dataset&&(a.dataset.stn||a.dataset.stp||a.dataset.stq)&&main.contains(a))};')
R('function stSave(n){n.updated=new Date().toISOString();ST.d[n.id]=n;if(db)write(',
  'function stSave(n){n.updated=new Date().toISOString();ST.d[n.id]=n;if(STF.mode==="file"){stPersist();return}if(db)write(')
R('function stDel(id){delete ST.d[id];if(db)write(',
  'function stDel(id){delete ST.d[id];if(STF.mode==="file"){stPersist();return}if(db)write(')
R('function stNew(ws,a,title){',
  '''/* MARKET DESK M30 (T-43): Studies' own file. Mac app: <folder>/studies/studies.json {app, kind, v, updated, notes:{id:note}, playbook:{id:play}},
   a copy of the file as it was in studies/backups/studies-<NY date>.json before the day's first change; first run copies the journal's
   "studynotes" in (the journal keeps them). Without file access: the journal's "studynotes" and "playbook" records, as before. */
const STF={mode:"",raw:null,bk:"",t:0,err:"",busy:false,again:false,fail:0,mig:0};
const stPath=()=>full("studies/studies.json");
const stIds=o=>{const m={};if(o&&typeof o==="object")for(const [k,v] of Object.entries(o))if(v&&typeof v==="object")m[k]=Object.assign({},v,{id:k});return m};
function stInit(){if(STF.mode)return;if(desk&&desk.fs&&fsOn){STF.mode="file";stFileLoad();return}if(db){STF.mode="db";stSubscribe();stPbSubscribe()}}
async function stFileLoad(){const p=stPath(),re=()=>{if(S.view==="study"&&!stTyping())render()};let txt=null;
  try{if(await desk.fs.exists(p))txt=await desk.fs.readFile(p,"utf8")}catch(e){STF.err="Couldn\\u2019t read your studies file ("+p+"): "+(e&&e.message||e)+". Nothing was changed, and changes made now aren\\u2019t saved.";ST.ld=1;re();return}
  if(txt!=null){let j=null;try{j=JSON.parse(txt)}catch(e){}
    if(!j||typeof j!=="object"||!j.notes||typeof j.notes!=="object"){STF.err="Your studies file ("+p+") couldn\\u2019t be read, so it was left as it is. Changes made now aren\\u2019t saved.";ST.ld=1;re();return}
    STF.raw=txt;ST.d=stIds(j.notes);ST.pb=stIds(j.playbook);ST.ld=1;re();return}
  if(!db){ST.ld=1;re();return}
  let off=null;off=db.collection("studynotes").onSnapshot(s=>{if(STF.mig)return;STF.mig=1;const m={};s.docs.forEach(x=>{m[x.id]=Object.assign({id:x.id},x.data())});
    ST.d=Object.assign(m,ST.d);ST.ld=1;stPersist(true);const n=Object.keys(m).length;if(n)toast("Copied "+n+" study note"+(n>1?"s":"")+" into Studies\\u2019 own file. Your journal keeps its copy.");re();if(off)setTimeout(()=>{try{off()}catch(e){}},0)},
    e=>{if(STF.mig)return;STF.mig=1;ST.ld=1;re()})}
function stPersist(now){if(STF.mode!=="file"||STF.err)return;clearTimeout(STF.t);STF.t=setTimeout(stWrite,now?0:400)}
async function stWrite(){STF.t=0;if(STF.err)return;if(STF.busy){STF.again=true;return}STF.busy=true;
  try{const day=nyToday();if(STF.raw&&STF.bk!==day){const bp=full("studies/backups/studies-"+day+".json");if(!(await desk.fs.exists(bp))){await desk.fs.mkdir(full("studies/backups"),{recursive:true});await desk.fs.writeFile(bp,STF.raw)}STF.bk=day}
    const doc={app:"Market Desk",kind:"studies",v:1,updated:new Date().toISOString(),notes:ST.d,playbook:ST.pb||{}},txt=JSON.stringify(doc,null,1);
    await desk.fs.mkdir(full("studies"),{recursive:true});await desk.fs.writeFile(stPath(),txt);STF.raw=txt;STF.fail=0}
  catch(e){if(!STF.fail++)toast("Couldn\\u2019t save Studies ("+(e&&e.message||e)+"). Trying again.");setTimeout(()=>stPersist(true),5000)}
  STF.busy=false;if(STF.again){STF.again=false;stPersist(true)}}
addEventListener("visibilitychange",()=>{if(document.visibilityState==="hidden"&&STF.t){clearTimeout(STF.t);stWrite()}});
function stPbSubscribe(){if(ST.pbs||!db)return;ST.pbs=true;db.collection("playbook").onSnapshot(s=>{const m={};s.docs.forEach(x=>{m[x.id]=Object.assign({id:x.id},x.data())});ST.pb=m;if(S.view==="study"&&!stTyping())render()},e=>toast("Couldn\\u2019t load the playbook ("+e.code+")"))}
function pbSave(p){p.updated=new Date().toISOString();ST.pb[p.id]=p;if(STF.mode==="file"){stPersist();return}if(db)write("playbook/"+p.id,()=>db.doc("playbook/"+p.id).set(JSON.parse(JSON.stringify(p))))}
function pbDel(id){delete ST.pb[id];if(STF.mode==="file"){stPersist();return}if(db)write("playbook/"+id,()=>db.doc("playbook/"+id).delete())}
const PB_ST=["live","testing","draft","retired"],PB_STL={live:"In use",testing:"Testing",draft:"Draft",retired:"Retired"},PB_SES=[["London","London 02:00\\u201305:00"],["New York","New York 07:00\\u201310:00"]];
const PB_TX=[["ctx","When it\\u2019s on","The context you need first"],["trig","Entry trigger","What makes you press buy or sell"],["stop","Stop","Where the stop goes"],["tgt","Targets and management","Where you take profit, and how you manage it"],["avoid","Don\\u2019t take it when","What rules the trade out"]];
function pbNew(from){const t=new Date().toISOString(),p=Object.assign({name:"",status:"draft",markets:[],sessions:[],tf:"",ctx:"",trig:"",stop:"",tgt:"",avoid:"",check:[],shots:[],trades:[]},from||{},{id:"pb"+Date.now().toString(36)+Math.random().toString(36).slice(2,6),created:t,updated:t});pbSave(p);return p}
function pbTrades(p){const ids=new Set(p.trades||[]),nm=String(p.name||"").trim().toLowerCase();
  return S.trades.concat(deskTrades()).filter(t=>ids.has(t.id)||(nm&&Array.isArray(t.tags)&&t.tags.some(x=>String(x).trim().toLowerCase()===nm))).sort((x,y)=>String(y.date+(y.time||"")).localeCompare(String(x.date+(x.time||""))))}
function pbStats(p){const T=pbTrades(p),v=T.map(val).filter(x=>x!==null);return{n:T.length,k:v.length,w:v.filter(x=>x>0).length,net:v.length?v.reduce((a,b)=>a+b,0):null}}
function pbList(){const f=S.stPbF||"";return Object.values(ST.pb||{}).filter(p=>!f||p.status===f).sort((a,b)=>(PB_ST.indexOf(a.status)-PB_ST.indexOf(b.status))||String(a.name||"").localeCompare(String(b.name||"")))}
function stPbHtml(){const L=pbList(),all=Object.values(ST.pb||{}),open=ST.pb[S.stPb];
  let h='<p class="stlead">Your setups, written the way you trade them, with the trades that used each one.</p><div class="stbar"><div class="rvchips" role="group" aria-label="Show">'+[["","All"]].concat(PB_ST.map(k=>[k,PB_STL[k]])).map(([k,t])=>'<button type="button" class="rvchip'+((S.stPbF||"")===k?" on":"")+'" data-st="pbf" data-v="'+k+'" aria-pressed="'+((S.stPbF||"")===k)+'">'+t+'</button>').join("")+'</div><button type="button" class="btn sm" data-st="pbnew">New play</button></div>';
  if(!all.length&&!open)return h+'<div class="card stempty">No plays yet. Write down a setup you trade: when it\\u2019s on, the trigger, the stop, the targets and when to stay out, then link the trades that used it.<button type="button" class="btn sm" data-st="pbnew">New play</button></div>';
  h+='<div class="stnotes"><div class="stli">'+(L.length?L.map(p=>{const c=pbStats(p);return'<button type="button" class="stit'+(p.id===S.stPb?" on":"")+'" data-st="pbopen" data-id="'+esc(p.id)+'" aria-current="'+(p.id===S.stPb)+'"><b>'+esc(p.name||"Untitled play")+'<span class="pbst '+esc(p.status||"draft")+'">'+esc(PB_STL[p.status]||"Draft")+'</span></b><small>'+esc([(p.markets||[]).join(" "),(p.sessions||[]).join(" + "),p.tf].filter(Boolean).join(" \\u00b7 ")||"Any market")+'</small><span>'+(c.n?c.n+(c.n>1?" trades":" trade")+(c.k?" \\u00b7 "+c.w+" won \\u00b7 "+fmt(c.net):""):"No trades linked yet")+'</span></button>'}).join(""):'<p class="m">No plays match.</p>')+'</div>';
  h+=open?stPbEdit(open):'<div class="card stempty">Pick a play, or start a new one.</div>';
  return h+'</div>'}
function stPbEdit(p){const A=assets(),mk=new Set(p.markets||[]),se=new Set(p.sessions||[]),c=pbStats(p),T=pbTrades(p),ids=new Set(p.trades||[]),tick=S.pbTick&&S.pbTick.id===p.id?S.pbTick.on:{};
  const from=add(weekOf(nyToday()),-7*12),cand=S.trades.concat(deskTrades()).filter(t=>t.week>=from&&(!mk.size||mk.has(t.asset))&&T.indexOf(t)<0).sort((x,y)=>String(y.date+(y.time||"")).localeCompare(String(x.date+(x.time||"")))).slice(0,40);
  const chip=t=>{const on=ids.has(t.id),v=val(t),auto=!on&&T.indexOf(t)>=0;return'<button type="button" class="rvchip'+(on||auto?" on":"")+'" data-st="pbtrade" data-tid="'+esc(t.id)+'" aria-pressed="'+(on||auto)+'"'+(auto?' disabled title="Linked by its tag"':"")+'>'+esc(stDay(t.date)+" \\u00b7 "+t.asset+" "+(t.side==="short"?"short":"long")+" \\u00b7 ")+'<span class="'+cls(v)+'">'+esc(fmt(v))+'</span></button>'};
  let h='<article class="card sted" aria-label="Play"><input type="text" class="sttitle" data-stq="name" value="'+esc(p.name||"")+'" placeholder="Name of the setup" aria-label="Name">'+
    '<div class="lab">Status</div><div class="rvchips" role="group" aria-label="Status">'+PB_ST.map(k=>'<button type="button" class="rvchip'+(p.status===k?" on":"")+'" data-st="pbst" data-v="'+k+'" aria-pressed="'+(p.status===k)+'">'+PB_STL[k]+'</button>').join("")+'</div>'+
    '<div class="lab">Markets</div><div class="rvchips" role="group" aria-label="Markets">'+A.concat((p.markets||[]).filter(a=>A.indexOf(a)<0)).map(a=>'<button type="button" class="rvchip'+(mk.has(a)?" on":"")+'" data-st="pbmk" data-v="'+esc(a)+'" aria-pressed="'+mk.has(a)+'">'+esc(a)+'</button>').join("")+'</div>'+
    '<div class="pbgrid"><div><div class="lab">Sessions</div><div class="rvchips" role="group" aria-label="Sessions">'+PB_SES.map(([k,t])=>'<button type="button" class="rvchip'+(se.has(k)?" on":"")+'" data-st="pbses" data-v="'+k+'" aria-pressed="'+se.has(k)+'">'+t+'</button>').join("")+'</div></div>'+
    '<label class="lab">Timeframes<input type="text" data-stq="tf" value="'+esc(p.tf||"")+'" placeholder="For example 15m context, 1m entry"></label></div>'+
    '<div class="pbgrid">'+PB_TX.map(([k,l,ph])=>'<label class="lab">'+l+'<textarea data-stq="'+k+'" rows="3" placeholder="'+esc(ph)+'">'+esc(p[k]||"")+'</textarea></label>').join("")+
    '<label class="lab">Checklist<textarea data-stq="check" rows="3" placeholder="One check per line">'+esc((p.check||[]).join("\\n"))+'</textarea></label></div>';
  if((p.check||[]).length)h+='<div class="lab">Before a trade</div><div class="pbchk">'+p.check.map((x,i)=>'<label><input type="checkbox" data-st="pbtick" data-i="'+i+'"'+(tick[i]?" checked":"")+'><span class="'+(tick[i]?"done":"")+'">'+esc(x)+'</span></label>').join("")+'</div>';
  h+='<div class="lab">Example charts</div><div class="stshots">'+stShots(p.shots||[],"pbrmshot")+stAddBtn("stpb","+ Add example chart")+'</div>'+
    '<div class="lab">Trades with this setup</div><div class="pbsum"><span><b>'+c.n+'</b> trade'+(c.n===1?"":"s")+'</span>'+(c.k?'<span><b>'+c.w+'</b> won ('+Math.round(c.w/c.k*100)+'%)</span><span>Net <b class="'+cls(c.net)+'">'+esc(fmt(c.net))+'</b></span>':"")+'</div>'+
    '<div class="sttr">'+(T.length?T.map(chip).join(""):'<span class="m">None linked. Tap a trade below, or tag a trade with \\u201c'+esc(p.name||"the play\\u2019s name")+'\\u201d.</span>')+'</div>'+
    (cand.length?'<div class="lab">Recent trades'+(mk.size?" on "+esc([...mk].join(", ")):"")+'</div><div class="sttr">'+cand.map(chip).join("")+'</div>':"")+
    '<div class="stfoot">'+(ST.ask==="pb:"+p.id?'<span class="m">Delete this play? Its example charts stay in your folder, and your trades are not changed.</span><button type="button" class="btn sm" data-st="pbdelyes">Delete</button><button type="button" class="btn sm" data-st="delno">Keep</button>':'<button type="button" class="btn sm" data-st="pbdup">Duplicate</button><button type="button" class="btn sm" data-st="pbdel">Delete play</button>')+'</div></article>';
  return h}
function stNew(ws,a,title){''')

# ---------- tab + view ----------
R('function stHtml(){if(db){stSubscribe();dkSubscribe()}const ws=S.ws,tab=S.stTab||"board";',
  'function stHtml(){if(db)dkSubscribe();stInit();const ws=S.ws,tab=S.stTab||"board";')
R('''[["board","Plan board"],["notes","Notes"],["rv","Week vs plan"]].map(''', '''[["board","Plan board"],["notes","Notes"],["pb","Playbook"],["rv","Week vs plan"]].map(''')
R('''  h+=tab==="notes"?stNotesHtml():tab==="rv"?stRvHtml():stBoardHtml();
  return h+'</div>'}''',
  '''  if(STF.err)h+='<p class="sterr" role="alert">'+esc(STF.err)+'</p>';
  h+=tab==="notes"?stNotesHtml():tab==="pb"?stPbHtml():tab==="rv"?stRvHtml():stBoardHtml();
  if((tab==="notes"||tab==="pb")&&STF.mode)h+='<p class="stsrc">'+(STF.mode==="file"?"Notes and plays are kept in their own file, "+esc(stPath())+", with a daily copy in studies/backups.":"Notes and plays are kept in your journal here. In the Mac app they go to their own file.")+'</p>';
  return h+'</div>'}''')
R('(db&&!ST.ld?"Loading your notes\\u2026":', '(!ST.ld?"Loading your notes\\u2026":')

# ---------- paste ----------
R('''    if(t.slice(0,3)==="st:"){''',
  '''    if(t==="stpb"){const p=ST.pb[S.stPb];if(!p){toast("Open a play first, then paste.");return}const rel=await saveImage(blob,"studies/playbook/"+p.id,"ex-"+stamp());if(rel){pbSave(Object.assign({},p,{shots:(p.shots||[]).concat(rel)}));render();toast("Example chart added to the play")}return}/* MARKET DESK M30 */
    if(t.slice(0,3)==="st:"){''')

# ---------- clicks ----------
R('''  if(k==="delyes"&&n){stDel(n.id);ST.ask="";S.stOpen="";render();toast("Note deleted");return}}''',
  '''  if(k==="delyes"&&n){stDel(n.id);ST.ask="";S.stOpen="";render();toast("Note deleted");return}
  /* MARKET DESK M30: Playbook */
  const pb=ST.pb[S.stPb],tog=(L,v)=>{L=(L||[]).slice();const i=L.indexOf(v);i>=0?L.splice(i,1):L.push(v);return L};
  if(k==="pbf"){S.stPbF=r.dataset.v||"";render();return}
  if(k==="pbnew"){S.stPb=pbNew().id;S.stPbF="";ST.ask="";S.target=null;render();const i=main.querySelector('[data-stq="name"]');i&&i.focus();return}
  if(k==="pbopen"){S.stPb=r.dataset.id;ST.ask="";S.target=null;S.pbTick=null;render();return}
  if(!pb)return;
  if(k==="pbst"){pbSave(Object.assign({},pb,{status:r.dataset.v}));render();return}
  if(k==="pbmk"){pbSave(Object.assign({},pb,{markets:tog(pb.markets,r.dataset.v)}));render();return}
  if(k==="pbses"){pbSave(Object.assign({},pb,{sessions:tog(pb.sessions,r.dataset.v)}));render();return}
  if(k==="pbtrade"){pbSave(Object.assign({},pb,{trades:tog(pb.trades,r.dataset.tid)}));render();return}
  if(k==="pbtick"){if(!S.pbTick||S.pbTick.id!==pb.id)S.pbTick={id:pb.id,on:{}};S.pbTick.on[r.dataset.i]=!S.pbTick.on[r.dataset.i];render();return}
  if(k==="pbrmshot"){pbSave(Object.assign({},pb,{shots:(pb.shots||[]).filter(x=>x!==r.dataset.rel)}));render();toast("Removed from the play. The file stays in your folder.");return}
  if(k==="pbdup"){const c=JSON.parse(JSON.stringify(pb));delete c.id;c.name=(pb.name||"Untitled play")+" (copy)";c.status="draft";c.trades=[];S.stPb=pbNew(c).id;render();return}
  if(k==="pbdel"){ST.ask="pb:"+pb.id;render();return}
  if(k==="pbdelyes"){pbDel(pb.id);ST.ask="";S.stPb="";render();toast("Play deleted");return}}''')
R('if(k==="tab"){S.stTab=r.dataset.v;S.target=null;', 'if(k==="tab"){S.stTab=r.dataset.v;S.target=null;S.pbTick=null;')

# checkboxes fire click on the input; keep the same delegation
# ---------- typing ----------
R('''  if(d.stk==="a"){S.stA=t.value;render()}});''',
  '''  if(d.stq){const p=ST.pb[S.stPb];if(!p)return;let v=t.value;if(d.stq==="check")v=v.split("\\n").map(x=>x.trim()).filter(Boolean);if(JSON.stringify(p[d.stq]==null?"":p[d.stq])===JSON.stringify(v))return;
    pbSave(Object.assign({},p,{[d.stq]:v}));if(d.stq==="check"||d.stq==="name")render();return}/* MARKET DESK M30 */
  if(d.stk==="a"){S.stA=t.value;render()}});''')
R('a.dataset.stn?"stn":a.dataset.stp?"stp":null;/* MARKET DESK M24 */', 'a.dataset.stn?"stn":a.dataset.stp?"stp":a.dataset.stq?"stq":null;/* MARKET DESK M24, M30 */')

open(P, 'wb').write(s.encode('utf-8'))
print('M30 applied:', hashlib.sha256(s.encode('utf-8')).hexdigest())

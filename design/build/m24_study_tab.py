#!/usr/bin/env python3
"""MARKET DESK M24 (DECISIONS T-33): the Studies tab, built for planning.
- Tarun (16-17 Dec): the Study tab was blank (it loaded board.html, which is not part of the app); "i want you put some thought into
  that tab, cause i am going to use for planning purposes". He approved this plan: "Yes, build Study".
- Three views, all inside the main column (the old #studyEl frame stays hidden and is no longer loaded):
  1. Plan board: one card per market for the week shown, from the same plan data as the Week tab (weeks/<monday>.plans[asset]).
     His bias (Long / Short / No bias, tap again to clear), shortlist star, levels and plan text, the Week tab's Pick / Backup / Out
     result, the chart pack's bias chart and his own plan charts (paste one with Add chart), and how many study notes he has on it.
  2. Notes: searchable write-ups. Each note has a title, text, tags, screenshots (pasted, saved under studies/<note id>/ in his
     journal folder) and is linked to a week, a market and any of that week's trades. Stored in their own collection, "studynotes",
     so no existing record changes shape.
  3. Week vs plan: for the week shown (opening it from this week jumps to last week), each market he planned or traded: his bias and
     levels next to the week's open, high, low and close (Sun 17:00 to Fri 17:00 New York, 15m candles, else 4H) and his trades.
     It states what price did and whether the week closed in the direction of his own bias. It never suggests a bias.
Run from the repo root after M23: python3 design/build/m24_study_tab.py
"""
import hashlib, sys

P = 'app/market-desk.html'
BASE = 'b0b22e9ca58a48a14de105b5fafdcc97c42b1e526ea8e169ff44eaee33f7dda7'
raw = open(P, 'rb').read(); s = raw.decode('utf-8')
if 'MARKET DESK M24' in s: sys.exit('M24 already applied')
if hashlib.sha256(raw).hexdigest() != BASE: sys.exit('base SHA mismatch: found ' + hashlib.sha256(raw).hexdigest())


def R(a, b, n=1):
    global s
    c = s.count(a)
    if c != n: sys.exit('expected %d match(es), found %d for: %s' % (n, c, a[:90]))
    s = s.replace(a, b)


# ---------- CSS ----------
CSS = r'''
/* MARKET DESK M24 (T-33): the Studies tab in the main column. Every rule is rooted at .stdy; shared parts (.card, .rvchip, .shot, .pill) keep their own rules. */
.stdy{display:flex;flex-direction:column;gap:12px;min-width:0}
.stdy .sttabs{align-self:flex-start}
.stdy .stlead{margin:0;color:var(--mut);font-size:13px}
.stdy .stgrid{display:grid;grid-template-columns:repeat(auto-fill,minmax(280px,1fr));gap:10px}
.stdy .stc{padding:12px 14px;display:flex;flex-direction:column;gap:8px;min-width:0}
.stdy .stc.star{border-color:var(--star)}
.stdy .stch{display:flex;align-items:center;gap:8px;min-height:32px}
.stdy .stch b{font-size:16px}
.stdy .stg{font-size:11.5px;font-weight:500;border-radius:999px;padding:2px 8px;background:var(--soft);color:var(--ink2)}
.stdy .stg.pick{background:var(--pros);color:var(--pro)}
.stdy .stg.out{background:none;color:var(--faint)}
.stdy .stst{margin-left:auto;border:0;background:none;color:var(--faint);font-size:18px;min-width:32px;min-height:32px;cursor:pointer;border-radius:8px}
.stdy .stst.on{color:var(--star)}
.stdy .stbias{display:flex;gap:5px;flex-wrap:wrap}
.stdy textarea,.stdy input[type=text],.stdy input[type=search],.stdy select{width:100%;box-sizing:border-box;border:1px solid var(--line);border-radius:10px;background:var(--card);color:var(--ink);font:inherit;font-size:13.5px;padding:7px 10px}
.stdy textarea{resize:vertical;min-height:52px;line-height:1.45}
.stdy .stshots{display:flex;gap:6px;flex-wrap:wrap;align-items:flex-start}
.stdy .stshots .shot{width:132px}
.stdy .stsh{position:relative;display:inline-flex}
.stdy .stx{position:absolute;top:4px;right:4px;width:26px;height:26px;border-radius:999px;border:1px solid var(--line);background:var(--card);color:var(--ink2);font-size:15px;line-height:1;cursor:pointer}
.stdy .stadd{border:1px dashed var(--line2);background:none;border-radius:12px;color:var(--ink2);font:inherit;font-size:12.5px;padding:0 12px;min-height:36px;cursor:pointer}
.stdy .stadd.on{border-color:var(--acc);color:var(--acc);background:var(--accs)}
.stdy .stfoot{display:flex;gap:8px;flex-wrap:wrap;align-items:center;margin-top:auto}
.stdy .stnotes{display:grid;grid-template-columns:minmax(220px,300px) minmax(0,1fr);gap:10px;align-items:start}
.stdy .stbar{display:flex;gap:8px;flex-wrap:wrap;align-items:center}
.stdy .stbar input[type=search]{flex:1 1 220px;width:auto}
.stdy .stbar select{width:auto}
.stdy .stli{display:flex;flex-direction:column;gap:5px;min-width:0}
.stdy .stit{display:block;width:100%;text-align:left;border:1px solid var(--line);background:var(--card);border-radius:12px;padding:9px 11px;color:var(--ink);cursor:pointer;font:inherit}
.stdy .stit.on{border-color:var(--acc);background:var(--accs)}
.stdy .stit b{display:block;font-size:14px;font-weight:600}
.stdy .stit small{display:block;color:var(--mut);font-size:12px;margin-top:2px}
.stdy .stit span{display:block;color:var(--ink2);font-size:12.5px;margin-top:4px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.stdy .sted{padding:12px 14px;display:flex;flex-direction:column;gap:8px;min-width:0}
.stdy .sted .sttitle{font-size:16px;font-weight:600}
.stdy .strow{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:8px}
.stdy .strow label{display:flex;flex-direction:column;gap:4px}
.stdy .sttr{display:flex;flex-wrap:wrap;gap:5px}
.stdy .stempty{padding:18px;color:var(--mut);font-size:13.5px;display:flex;flex-direction:column;gap:10px;align-items:flex-start}
.stdy .stwrap{overflow-x:auto}
.stdy .stt{width:100%;border-collapse:collapse;font-size:13px}
.stdy .stt th{text-align:left;color:var(--mut);font-weight:500;padding:6px 8px;border-bottom:1px solid var(--line);white-space:nowrap}
.stdy .stt td{padding:8px;border-bottom:1px solid var(--line);vertical-align:top}
.stdy .stt td.mono{font-variant-numeric:tabular-nums;white-space:nowrap}
.stdy .stt .stlv{max-width:260px;white-space:pre-wrap;color:var(--ink2)}
.stdy .stok{color:var(--pro)}
.stdy .stno{color:var(--los)}
@media(max-width:860px){.stdy .stnotes{grid-template-columns:1fr}.stdy .strow{grid-template-columns:1fr}}
/* END MARKET DESK M24 */
'''
R('/* END MARKET DESK M22 */', '/* END MARKET DESK M22 */' + CSS)

# ---------- JS ----------
JS = r'''/* MARKET DESK M24 (T-33): the Studies tab. Plan board (weeks/<monday>.plans, as on the Week tab), study notes (own collection
   "studynotes": {title, body, tags[], ws, asset, trades[], shots[], created, updated}; screenshots under studies/<id>/) and the week
   against its plan (his bias and levels next to the week's open, high, low and close; never a suggested bias). */
const ST={d:{},subs:false,ld:0,ask:"",dl:{}};
try{const v=localStorage.getItem("sfpStTab");S.stTab=v==="notes"||v==="rv"?v:"board"}catch(e){S.stTab="board"}
function stSubscribe(){if(ST.subs||!db)return;ST.subs=true;
  db.collection("studynotes").onSnapshot(s=>{const m={};s.docs.forEach(x=>{m[x.id]=Object.assign({id:x.id},x.data())});ST.d=m;ST.ld=1;if(S.view==="study"&&!stTyping())render()},e=>toast("Couldn't load study notes ("+e.code+")"))}
const stTyping=()=>{const a=document.activeElement;return!!(a&&a.dataset&&(a.dataset.stn||a.dataset.stp)&&main.contains(a))};
function stSave(n){n.updated=new Date().toISOString();ST.d[n.id]=n;if(db)write("studynotes/"+n.id,()=>db.doc("studynotes/"+n.id).set(JSON.parse(JSON.stringify(n))))}
function stDel(id){delete ST.d[id];if(db)write("studynotes/"+id,()=>db.doc("studynotes/"+id).delete())}
function stNew(ws,a,title){const t=new Date().toISOString(),n={id:"n"+Date.now().toString(36)+Math.random().toString(36).slice(2,6),title:title||"",body:"",tags:[],ws:ws||S.ws,asset:a||"",trades:[],shots:[],created:t,updated:t};stSave(n);return n}
const stTags=n=>(Array.isArray(n.tags)?n.tags:[]).filter(Boolean);
const stDay=d=>d?(+d.slice(8,10))+" "+MON[+d.slice(5,7)-1]:"";
function stList(){const q=(S.stQ||"").trim().toLowerCase(),tg=S.stTag||"",a=S.stA||"";
  return Object.values(ST.d).filter(n=>(!tg||stTags(n).indexOf(tg)>=0)&&(!a||n.asset===a)&&(!q||[n.title,n.body,n.asset,stTags(n).join(" "),n.ws?label(n.ws):""].join(" ").toLowerCase().indexOf(q)>=0))
    .sort((x,y)=>String(y.updated||"").localeCompare(String(x.updated||"")))}
const stTrades=(ws,a)=>S.trades.concat(deskTrades()).filter(t=>t.week===ws&&(!a||t.asset===a)).sort((x,y)=>String(x.date+(x.time||"")).localeCompare(String(y.date+(y.time||""))));
/* the week's candles from Sunday 17:00 to Friday 17:00 New York (data times are New York wall clock), 15m first, else 4H */
function stWeekBars(a,mon){const D=DK.data[a];if(!D)return null;const base=dt(add(mon,-1)).getTime()/1000,w0=base+17*3600,w1=base+(5*1440+17*60)*60;
  for(const k of["m15","h4"]){const X=(D[k]||[]).filter(x=>x[0]>=w0&&x[0]<w1);if(!X.length)continue;let h=-Infinity,l=Infinity;X.forEach(x=>{if(x[2]>h)h=x[2];if(x[3]<l)l=x[3]});
    const last=X[X.length-1][0];return{o:X[0][1],h,l,c:X[X.length-1][4],dec:D.dec||2,src:k==="m15"?"15m":"4H",done:last>=w1-(k==="m15"?3600:5*3600)}}
  return{none:true}}
function stLoad(list){if(!(desk&&desk.fs))return;list.forEach(a=>{if(DK.data[a]||ST.dl[a])return;ST.dl[a]=1;dkLoadData(a).then(()=>{if(S.view==="study"&&S.stTab==="rv"&&!stTyping())render()}).catch(()=>{ST.dl[a]=2;if(S.view==="study"&&S.stTab==="rv")render()})})}
function stShots(list,rm){return list.map(rel=>'<span class="stsh">'+shot(rel)+(rm?'<button type="button" class="stx" data-st="'+rm+'" data-rel="'+esc(rel)+'" aria-label="Remove this chart">\u00d7</button>':"")+'</span>').join("")}
function stAddBtn(tgt,txt){const on=S.target===tgt;return'<button type="button" class="stadd'+(on?" on":"")+'" data-st="paste" data-t="'+esc(tgt)+'" aria-pressed="'+on+'">'+(on?"Paste now (\u2318V or Ctrl+V)":esc(txt))+'</button>'}
function stHtml(){if(db){stSubscribe();dkSubscribe()}const ws=S.ws,tab=S.stTab||"board";
  let h='<div class="stdy"><div class="top"><div><div class="sub">Plan the week and keep what you learn</div><h1>Studies \u00b7 week of '+esc(label(ws))+'</h1></div>'+toolsHtml(true)+'</div>';
  h+='<div class="pill sttabs" role="tablist" aria-label="Studies">'+[["board","Plan board"],["notes","Notes"],["rv","Week vs plan"]].map(([k,t])=>'<button type="button" role="tab" aria-selected="'+(tab===k)+'" class="'+(tab===k?"on":"")+'" data-st="tab" data-v="'+k+'">'+t+'</button>').join("")+'</div>';
  h+=tab==="notes"?stNotesHtml():tab==="rv"?stRvHtml():stBoardHtml();
  return h+'</div>'}
function stBoardHtml(){const ws=S.ws,P=plans(ws);let G;try{G=wkGrade(ws).G}catch(e){G=assets().map(a=>({a,p:P[a]||{}}))}
  if(fsOn)packScan(ws);
  const nn=a=>Object.values(ST.d).filter(n=>n.asset===a&&n.ws===ws).length;
  let h='<p class="stlead">Your plan for each market this week. It is the same plan as on the Week tab, so a change here shows there too.</p><div class="stgrid">';
  for(const g of G){const a=g.a,p=P[a]||{},res=g.res||null,n=nn(a),pk=PACK[ws]&&PACK[ws][a],ch=(p.charts||[]).slice(-3),id=a.replace(/[^\w-]/g,"_");
    h+='<article class="card stc'+(p.star?" star":"")+'" aria-label="'+esc(a)+'"><header class="stch"><b>'+esc(a)+'</b>'+biasTag(p.bias)+(res?'<span class="stg '+esc(res[2])+'" title="'+esc(res[0]+" \u00b7 "+res[1])+'">'+esc(res[0])+'</span>':"")+
      '<button type="button" class="stst'+(p.star?" on":"")+'" data-star="'+esc(a)+'" aria-pressed="'+!!p.star+'" aria-label="Shortlist '+esc(a)+'">\u2605</button></header>'+
      '<div class="stbias" role="group" aria-label="Your bias for '+esc(a)+'">'+[["long","Long"],["short","Short"],["wait","No bias"]].map(([v,t])=>'<button type="button" class="rvchip'+(p.bias===v?" on":"")+'" data-st="bias" data-a="'+esc(a)+'" data-v="'+v+'" aria-pressed="'+(p.bias===v)+'">'+t+'</button>').join("")+'</div>'+
      '<label class="lab" for="stl-'+id+'">Levels</label><textarea id="stl-'+id+'" data-stp="'+esc(a)+'|levels" rows="2" placeholder="Your levels for the week">'+esc(p.levels||"")+'</textarea>'+
      '<label class="lab" for="stp-'+id+'">Plan</label><textarea id="stp-'+id+'" data-stp="'+esc(a)+'|plan" rows="3" placeholder="What you want to see before you act">'+esc(p.plan||"")+'</textarea>'+
      '<div class="stshots">'+(pk?shot(packOf(ws,a)[1][1]):"")+stShots(ch,"rmplan")+stAddBtn("st:"+a,"+ Add chart")+'</div>'+
      '<div class="stfoot"><button type="button" class="btn sm" data-st="notesfor" data-a="'+esc(a)+'">'+(n?n+(n>1?" notes":" note"):"Write a note")+'</button><button type="button" class="btn sm" data-st="week" data-a="'+esc(a)+'">Open in Week</button></div></article>'}
  return h+'</div>'}
function stNotesHtml(){const L=stList(),all=Object.values(ST.d),tags=[...new Set(all.flatMap(stTags))].sort((x,y)=>x.localeCompare(y)),open=ST.d[S.stOpen];
  let h='<div class="stbar"><input type="search" data-stk="q" value="'+esc(S.stQ||"")+'" placeholder="Search notes" aria-label="Search notes"><select data-stk="a" aria-label="Market"><option value="">All markets</option>'+assets().map(a=>'<option'+(S.stA===a?" selected":"")+'>'+esc(a)+'</option>').join("")+'</select><button type="button" class="btn sm" data-st="new">New note</button></div>';
  if(tags.length)h+='<div class="rvchips" role="group" aria-label="Tags">'+tags.map(t=>'<button type="button" class="rvchip'+(S.stTag===t?" on":"")+'" data-st="tag" data-v="'+esc(t)+'" aria-pressed="'+(S.stTag===t)+'">'+esc(t)+'</button>').join("")+'</div>';
  if(!all.length&&!open)return h+'<div class="card stempty">'+(db&&!ST.ld?"Loading your notes\u2026":"No notes yet. Write up a setup, a mistake or a lesson, paste screenshots, and link it to its week, market and trades.")+'<button type="button" class="btn sm" data-st="new">New note</button></div>';
  h+='<div class="stnotes"><div class="stli">'+(L.length?L.map(n=>'<button type="button" class="stit'+(n.id===S.stOpen?" on":"")+'" data-st="open" data-id="'+esc(n.id)+'" aria-current="'+(n.id===S.stOpen)+'"><b>'+esc(n.title||"Untitled")+'</b><small>'+esc([n.asset,n.ws?"week of "+label(n.ws):"",stTags(n).join(", ")].filter(Boolean).join(" \u00b7 "))+'</small>'+(n.body?'<span>'+esc(String(n.body).slice(0,140))+'</span>':"")+'</button>').join(""):'<p class="m">No notes match.</p>')+'</div>';
  h+=open?stEditHtml(open):'<div class="card stempty">Pick a note, or start a new one.</div>';
  return h+'</div>'}
function stEditHtml(n){const wks=[...new Set(Object.keys(S.weeks||{}).concat([S.ws,weekOf(nyToday()),n.ws]).filter(Boolean))].sort().reverse().slice(0,52);if(n.ws&&wks.indexOf(n.ws)<0)wks.push(n.ws);
  const T=stTrades(n.ws,n.asset),ids=new Set(n.trades||[]),extra=S.trades.concat(deskTrades()).filter(t=>ids.has(t.id)&&T.indexOf(t)<0),TT=T.concat(extra);
  let h='<article class="card sted" aria-label="Note"><input type="text" class="sttitle" data-stn="title" value="'+esc(n.title||"")+'" placeholder="Title" aria-label="Title">'+
    '<div class="strow"><label class="lab">Market<select data-stn="asset"><option value="">Any market</option>'+assets().concat(n.asset&&assets().indexOf(n.asset)<0?[n.asset]:[]).map(a=>'<option'+(n.asset===a?" selected":"")+'>'+esc(a)+'</option>').join("")+'</select></label>'+
    '<label class="lab">Week<select data-stn="ws">'+wks.map(w=>'<option value="'+w+'"'+(n.ws===w?" selected":"")+'>'+esc(label(w))+'</option>').join("")+'</select></label>'+
    '<label class="lab">Tags<input type="text" data-stn="tags" value="'+esc(stTags(n).join(", "))+'" placeholder="Comma separated"></label></div>'+
    '<textarea data-stn="body" rows="10" placeholder="What you saw, what you did, what you will do next time" aria-label="Note">'+esc(n.body||"")+'</textarea>'+
    '<div class="lab">Screenshots</div><div class="stshots">'+stShots(n.shots||[],"rmshot")+stAddBtn("stnote","+ Add screenshot")+'</div>'+
    '<div class="lab">Trades in this week'+(n.asset?" on "+esc(n.asset):"")+'</div><div class="sttr">'+(TT.length?TT.map(t=>{const on=ids.has(t.id),v=val(t);return'<button type="button" class="rvchip'+(on?" on":"")+'" data-st="trade" data-tid="'+esc(t.id)+'" aria-pressed="'+on+'">'+esc(stDay(t.date)+" \u00b7 "+t.asset+" "+(t.side==="short"?"short":"long")+" \u00b7 ")+'<span class="'+cls(v)+'">'+esc(fmt(v))+'</span></button>'}).join(""):'<span class="m">No trades in this week'+(n.asset?" on "+esc(n.asset):"")+'.</span>')+'</div>'+
    '<div class="stfoot">'+(ST.ask===n.id?'<span class="m">Delete this note? Its screenshots stay in your folder.</span><button type="button" class="btn sm" data-st="delyes">Delete</button><button type="button" class="btn sm" data-st="delno">Keep</button>':'<button type="button" class="btn sm" data-st="del">Delete note</button>')+'</div></article>';
  return h}
function stRvHtml(){const ws=S.ws,P=plans(ws),A=assets(),cur=weekOf(nyToday())===ws,T=S.trades.concat(deskTrades()).filter(t=>t.week===ws);
  const list=A.filter(a=>hasEntry(P[a])||T.some(t=>t.asset===a));stLoad(list);
  let h='<p class="stlead">Your plan for the week of '+esc(label(ws))+' beside what price did and the trades you took. '+(cur?'This week is still open. <button type="button" class="link" data-st="lastwk">Show last week</button>':"")+'</p>';
  if(!list.length)return h+'<div class="card stempty">No plan or trades for this week.</div>';
  const f=(x,d)=>x==null||!isFinite(x)?"\u2014":(+x).toFixed(d);
  h+='<div class="card stwrap"><table class="stt"><thead><tr><th scope="col">Market</th><th scope="col">Your bias</th><th scope="col">Your levels</th><th scope="col">Open</th><th scope="col">High</th><th scope="col">Low</th><th scope="col">Close</th><th scope="col">Week</th><th scope="col">Trades</th></tr></thead><tbody>';
  for(const a of list){const p=P[a]||{},W=stWeekBars(a,ws),tr=T.filter(t=>t.asset===a),vs=tr.map(val).filter(v=>v!==null),net=vs.length?vs.reduce((x,y)=>x+y,0):null;
    let px='<td class="mono" colspan="5">'+(W&&W.none?"No candles for this week":!(desk&&desk.fs)?"Prices are read in the Mac app":ST.dl[a]===2?"Couldn't read the prices":"Loading\u2026")+'</td>';
    if(W&&!W.none){const ch=(W.c-W.o)/W.o*100,b=p.bias==="long"||p.bias==="short"?p.bias:"",up=W.c>W.o,dn=W.c<W.o;
      const vs2=!b||(!up&&!dn)?"":(b==="long")===up?'<div class="stok">'+(W.done?"Closed":"So far")+' in your bias\u2019s direction</div>':'<div class="stno">'+(W.done?"Closed":"So far")+' against your bias</div>';
      px='<td class="mono">'+f(W.o,W.dec)+'</td><td class="mono">'+f(W.h,W.dec)+'</td><td class="mono">'+f(W.l,W.dec)+'</td><td class="mono">'+f(W.c,W.dec)+(W.done?"":' <span class="m">so far</span>')+'</td><td class="mono">'+(up?"Up ":dn?"Down ":"Flat ")+(ch>0?"+":ch<0?"\u2212":"")+Math.abs(ch).toFixed(2)+"%"+vs2+'</td>'}
    h+='<tr><th scope="row">'+esc(a)+'</th><td>'+biasTag(p.bias)+'</td><td class="stlv">'+esc(p.levels||"\u2014")+'</td>'+px+'<td class="mono">'+(tr.length?tr.length+(tr.length>1?" trades":" trade")+' \u00b7 <span class="'+cls(net)+'">'+esc(fmt(net))+'</span>':"None")+'<div><button type="button" class="link" data-st="newfor" data-a="'+esc(a)+'">Write a review note</button></div></td></tr>'}
  return h+'</tbody></table></div>'}
async function stImage(blob){const t=S.target||"",ws=S.ws;
  try{if(t==="stnote"){const n=ST.d[S.stOpen];if(!n){toast("Open a note first, then paste.");return}const rel=await saveImage(blob,"studies/"+n.id,"shot-"+stamp());if(rel){stSave(Object.assign({},n,{shots:(n.shots||[]).concat(rel)}));render();toast("Screenshot added to the note")}return}
    if(t.slice(0,3)==="st:"){const a=t.slice(3),rel=await saveImage(blob,dirFor(ws,a),"plan-"+stamp());if(rel){const p=plans()[a]||{};savePlan(a,{charts:(p.charts||[]).concat(rel)});render();toast("Chart added to the "+a+" plan")}return}
    toast("Tap Add chart on a market, or Add screenshot in a note, then paste.")}catch(e){toast("Couldn't save the chart: "+e.message)}}
function stClick(r){const k=r.dataset.st,a=r.dataset.a,n=ST.d[S.stOpen];
  if(k==="tab"){S.stTab=r.dataset.v;S.target=null;try{localStorage.setItem("sfpStTab",S.stTab)}catch(x){}if(S.stTab==="rv"&&S.ws===weekOf(nyToday()))S.ws=add(S.ws,-7);render();return}
  if(k==="lastwk"){S.ws=add(weekOf(nyToday()),-7);render();return}
  if(k==="bias"&&a){const p=plans()[a]||{},v=p.bias===r.dataset.v?"":r.dataset.v;savePlan(a,{bias:v});render();return}
  if(k==="paste"){const t=r.dataset.t;S.target=S.target===t?null:t;render();if(S.target&&desk&&desk.fs&&!fsOn)ensureFs();return}
  if(k==="rmplan"){const rel=r.dataset.rel,box=r.closest(".stc"),aa=box&&box.getAttribute("aria-label");if(aa){const p=plans()[aa]||{};savePlan(aa,{charts:(p.charts||[]).filter(x=>x!==rel)});render();toast("Removed from the plan. The file stays in your folder.")}return}
  if(k==="notesfor"&&a){S.stTab="notes";S.stA=a;S.stQ="";S.stTag="";const m=Object.values(ST.d).filter(x=>x.asset===a&&x.ws===S.ws);if(!m.length)S.stOpen=stNew(S.ws,a).id;try{localStorage.setItem("sfpStTab","notes")}catch(x){}render();return}
  if(k==="week"&&a){S.wsel=a;S.view="plan";S.target=null;try{localStorage.setItem("sfpView","plan")}catch(x){}main.scrollTop=0;render();return}
  if(k==="new"){S.stOpen=stNew(S.ws,S.stA||"").id;S.stTag="";S.stQ="";render();const i=main.querySelector('[data-stn="title"]');i&&i.focus();return}
  if(k==="newfor"&&a){S.stTab="notes";S.stA="";S.stQ="";S.stTag="";S.stOpen=stNew(S.ws,a,"Week of "+label(S.ws)+" \u00b7 "+a).id;try{localStorage.setItem("sfpStTab","notes")}catch(x){}render();return}
  if(k==="open"){S.stOpen=r.dataset.id;ST.ask="";S.target=null;render();return}
  if(k==="tag"){S.stTag=S.stTag===r.dataset.v?"":r.dataset.v;render();return}
  if(k==="trade"&&n){const L=(n.trades||[]).slice(),i=L.indexOf(r.dataset.tid);i>=0?L.splice(i,1):L.push(r.dataset.tid);stSave(Object.assign({},n,{trades:L}));render();return}
  if(k==="rmshot"&&n){stSave(Object.assign({},n,{shots:(n.shots||[]).filter(x=>x!==r.dataset.rel)}));render();toast("Removed from the note. The file stays in your folder.");return}
  if(k==="del"&&n){ST.ask=n.id;render();return}
  if(k==="delno"){ST.ask="";render();return}
  if(k==="delyes"&&n){stDel(n.id);ST.ask="";S.stOpen="";render();toast("Note deleted");return}}
'''
R('function render(){', JS + 'function render(){')

# the Studies view renders in main; the old frame (board.html) is no longer loaded
R('const stOn=S.view==="study";main.hidden=stOn;$("studyEl").hidden=!stOn;if(stOn)studyMount();',
  'const stOn=S.view==="study";main.hidden=false;$("studyEl").hidden=true;/* MARKET DESK M24: Studies renders in main */')
R('S.view==="review"?reviewHtml():stOn?"":', 'S.view==="review"?reviewHtml():stOn?stHtml():')

# typing in Studies keeps its focus and caret through a re-render
R('const k=a.dataset.wf?"wf":a.dataset.pf?"pf":a.dataset.ff?"ff":null;',
  'const k=a.dataset.wf?"wf":a.dataset.pf?"pf":a.dataset.ff?"ff":a.dataset.stk?"stk":a.dataset.stn?"stn":a.dataset.stp?"stp":null;/* MARKET DESK M24 */')

# clicks
R('S.view="exec";render();return}}}\n',
  'S.view="exec";render();return}}}\n  {const r=e.target.closest("[data-st]");if(r&&S.view==="study"){e.stopPropagation();stClick(r);return}}/* MARKET DESK M24 */\n')

# fields: saved when they change (no re-render, so a click that follows still lands); the search re-renders as you type
R('main.addEventListener("change",e=>{const t=e.target,d=t.dataset;if(d.rvNote!=null)',
  '''main.addEventListener("change",e=>{const t=e.target,d=t.dataset||{};if(S.view!=="study")return;/* MARKET DESK M24 */
  if(d.stp){const i=d.stp.lastIndexOf("|"),a=d.stp.slice(0,i),f=d.stp.slice(i+1),p=plans()[a]||{};if((p[f]||"")!==t.value){savePlan(a,{[f]:t.value});toast(a+" plan saved")}return}
  if(d.stn){const n=ST.d[S.stOpen];if(!n)return;let v=t.value;if(d.stn==="tags")v=v.split(",").map(x=>x.trim()).filter((x,j,A)=>x&&A.indexOf(x)===j);if(JSON.stringify(n[d.stn]==null?"":n[d.stn])===JSON.stringify(v))return;
    stSave(Object.assign({},n,{[d.stn]:v}));if(t.tagName==="SELECT")render();return}
  if(d.stk==="a"){S.stA=t.value;render()}});
main.addEventListener("input",e=>{const t=e.target;if(S.view==="study"&&t.dataset&&t.dataset.stk==="q"){S.stQ=t.value;render()}});
main.addEventListener("change",e=>{const t=e.target,d=t.dataset;if(d.rvNote!=null)''')

# paste goes to the market or note picked on the Studies tab
R('async function takeImage(blob){\n', 'async function takeImage(blob){if(S.view==="study"){await stImage(blob);return}/* MARKET DESK M24 */\n')

out = s.encode('utf-8')
open(P, 'wb').write(out)
print('M24 applied:', hashlib.sha256(out).hexdigest())

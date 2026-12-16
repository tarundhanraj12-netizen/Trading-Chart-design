#!/usr/bin/env python3
"""MARKET DESK M17 (DECISIONS T-26): watched zones.
- A rectangle's selection bar gets a Watch button. Its popover sets the direction (required; his own weekly bias is pre-picked,
  never price), confirmation timeframe (1H / 15M / 5M), news (calendar / high-impact / normal), expiry (Friday close / never)
  and label, with Watch this zone / Save / Stop monitoring / Delete zone.
- The watch lives in its own collection, "watchzones", linked to the drawing by its id: the drawing's record is never changed.
- Market Desk writes ~/TradingCharts/monitor/zones.json and weekplan.json for the monitor on the Mac (monitor/zone_monitor.py)
  and reads its state.json and alerts.jsonl. Moving the rectangle's edges bumps the zone's rev, so the monitor restarts its cycle.
- The right panel gets a Watch tab: monitor and data status, counts, every watched zone with its state, recent alerts,
  Open chart / Pause / Resume / Invalidate / Reset. #watch=<id> (the alert's link) opens the zone's chart.
Run from the repo root: python3 design/build/m17_watch_zones.py
"""
import hashlib, sys

P = 'app/market-desk.html'
BASE = '32451182511a34303f736abadfb46fc67b20048bb882f9bb82652a0af2902c7a'
raw = open(P, 'rb').read(); s = raw.decode('utf-8')
if 'MARKET DESK M17' in s: sys.exit('M17 already applied')
if hashlib.sha256(raw).hexdigest() != BASE: sys.exit('base SHA mismatch: found ' + hashlib.sha256(raw).hexdigest())


def R(a, b, n=1):
    global s
    c = s.count(a)
    if c != n: sys.exit(f'expected {n} x {a[:90]!r}, found {c}')
    s = s.replace(a, b)


CSS = r'''/* MARKET DESK M17 (T-26): watched zones: the Watch popover on a rectangle's bar and the right panel's Watch tab */
.drwbar .wzp{width:310px;white-space:normal}
.drwbar .wzp .wzf{display:grid;grid-template-columns:76px minmax(0,1fr);align-items:center;gap:8px;min-height:28px}
.drwbar .wzp .wzg{display:flex;gap:4px;flex-wrap:wrap}
.drwbar .wzp input[data-wzl]{width:100%;min-width:0;box-sizing:border-box}
.drwbar .wzp .wza{display:flex;flex-wrap:wrap;gap:6px}
.drwbar .wzp .wzm{margin:0;font-size:12px;line-height:1.35;color:var(--mut)}
.drwbar .wzp .wzw{color:var(--warn)}
.drwbar .btn.wzon{border-color:var(--acc);color:var(--acc)}
.exw2 .exrpn .wzl{display:flex;flex-direction:column;gap:8px}
.exw2 .exrpn .wzm{margin:0;font-size:12px;line-height:1.35;color:var(--mut)}
.exw2 .exrpn .wzw{color:var(--warn)}
.exw2 .exrpn .wzk{color:var(--up)}
.exw2 .exrpn .wzc{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:2px 10px;margin:0;font-size:12px;color:var(--ink2)}
.exw2 .exrpn .wzc b{color:var(--ink);font-variant-numeric:tabular-nums}
.exw2 .exrpn .wzt{margin:4px 0 0;font-size:12px;font-weight:600;color:var(--ink2)}
.exw2 .exrpn .wzr{display:flex;flex-direction:column;gap:4px;padding:8px;border:1px solid var(--line);border-radius:8px;background:var(--card);font-size:12.5px;min-width:0}
.exw2 .exrpn .wzh{display:flex;align-items:baseline;gap:6px;min-width:0}
.exw2 .exrpn .wzh span{flex:1 1 auto;min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.exw2 .exrpn .wzs{flex:none;padding:1px 7px;border-radius:9px;background:var(--tint);color:var(--ink2);font-size:11px;white-space:nowrap}
.exw2 .exrpn .wzs.on{background:var(--acc);color:var(--onacc)}
.exw2 .exrpn .wzs.off{color:var(--mut)}
.exw2 .exrpn .wzs.bad{color:var(--warn)}
.exw2 .exrpn .wzb{display:flex;flex-wrap:wrap;gap:4px}
/* END MARKET DESK M17 */
'''
R('/* END MARKET DESK M16 */\n</style>', '/* END MARKET DESK M16 */\n' + CSS + '</style>')

JS = r'''/* MARKET DESK M17 (T-26): watched zones. A rectangle can be watched; the watch lives in its own collection ("watchzones"),
   linked to the drawing by id, so the drawing's record never changes. The monitor on the Mac (monitor/zone_monitor.py) reads
   zones.json and weekplan.json (written here, the only writer) and writes state.json and alerts.jsonl (read here). */
const WZ_DIR="~/TradingCharts/monitor";
const WZ={d:{},st:null,al:[],err:"",sig:"",wsig:"",rd:0,keys:null,jump:null,busy:false,dl:0,wl:0,lh:""};
const WZ_ST={WATCHING_ZONE:"Watching",PRICE_ENTERED_ZONE:"In the zone",WAITING_FOR_CONFIRMATION:"Waiting for confirmation",CONFIRMATION_RECEIVED:"Confirmed",ALERT_SENT:"Alert sent",INVALIDATED:"Invalidated",EXPIRED:"Expired",PAUSED:"Paused",MONITORING_UNAVAILABLE:"Monitoring unavailable"};
const WZ_TF={"1h":"1H","15m":"15M","5m":"5M"};
const wzNy=()=>{try{return new Intl.DateTimeFormat("en-CA",{timeZone:"America/New_York",year:"numeric",month:"2-digit",day:"2-digit",hour:"2-digit",minute:"2-digit",hourCycle:"h23"}).format(new Date()).replace(", "," ")}catch(e){return new Date().toISOString().slice(0,16).replace("T"," ")}};
const wzFor=did=>Object.values(WZ.d).find(w=>w&&w.did===did)||null;
const wzZs=w=>{const z=WZ.st&&WZ.st.zones&&WZ.st.zones[w.id];return z&&z.rev===(w.rev||0)&&z.cycle===(w.cycle||0)?z:null};
const wzAgo=s=>s<60?"just now":s<3600?Math.round(s/60)+" min ago":Math.round(s/3600)+" h ago";
function wzStatus(w){if(!DK.drw[w.did])return["Drawing deleted","x"];const z=wzZs(w);if(!z)return[w.on===false?"Paused":"Not seen by the monitor yet","n"];return[WZ_ST[z.status]||z.status,z.status]}
function wzSave(w){WZ.d[w.id]=w;if(db)write("watchzones/"+w.id,()=>db.doc("watchzones/"+w.id).set(JSON.parse(JSON.stringify(w))))}
function wzPut(w){wzSave(w);wzSync()}
function wzDel(id){delete WZ.d[id];if(db)write("watchzones/"+id,()=>db.doc("watchzones/"+id).delete());wzSync()}
function wzSubscribe(){if(WZ.subs||!db)return;WZ.subs=true;
  db.collection("watchzones").onSnapshot(s=>{const m={};s.docs.forEach(x=>{m[x.id]=Object.assign({id:x.id},x.data())});WZ.d=m;WZ.wl=1;wzSync();wzLive(true)},e=>dkToast("Couldn't load watched zones ("+e.code+")"))}
/* zones.json and weekplan.json for the monitor; written only after both drawings and watches have loaded (an empty file would
   stop every watch), never while a drawing is being dragged; moving a rectangle's edges bumps rev, so the monitor starts a new cycle */
async function wzSync(){if(!(desk&&desk.fs)||!WZ.dl||!WZ.wl||WZ.busy||drwBusy())return;const Z=[];
  for(const w of Object.values(WZ.d)){const d=w&&DK.drw[w.did];if(!d||d.type!=="rect")continue;const a=+d.p1,b=+d.p2;if(!isFinite(a)||!isFinite(b))continue;const hl=[Math.max(a,b),Math.min(a,b)];
    if(!w.hl||w.hl[0]!==hl[0]||w.hl[1]!==hl[1]){if(w.hl)w.rev=(w.rev||0)+1;w.hl=hl;wzSave(w)}
    Z.push({id:w.id,did:w.did,sym:d.sym,hi:hl[0],lo:hl[1],dir:w.dir,ctf:w.ctf,tf:w.tf||"",label:w.label||"Zone",created:w.created,exp:w.exp==="never"?"never":"",on:w.on!==false,inv:!!w.inv,rev:w.rev||0,cycle:w.cycle||0,news:w.news||"auto"})}
  const txt=JSON.stringify({_v:1,_cal:dkCalPath(),zones:Z},null,1),ws=weekOf(nyToday()),A={};
  for(const [a,p] of Object.entries(plans(ws)||{})){if(!p||typeof p!=="object")continue;const o={};for(const [k,v] of Object.entries(p))if((typeof v==="string"&&v.trim())||typeof v==="number"||typeof v==="boolean")o[k]=v;A[a]=o}
  const wtx=JSON.stringify({week:ws,assets:A},null,1);if(txt===WZ.sig&&wtx===WZ.wsig)return;
  if(!fsOn){WZ.err="fs";wzLive();return}
  WZ.busy=true;try{await desk.fs.mkdir(WZ_DIR,{recursive:true});if(txt!==WZ.sig){await desk.fs.writeFile(WZ_DIR+"/zones.json",txt,"utf8");WZ.sig=txt}if(wtx!==WZ.wsig){await desk.fs.writeFile(WZ_DIR+"/weekplan.json",wtx,"utf8");WZ.wsig=wtx}WZ.err=""}
  catch(e){WZ.err=String(e&&e.message||e)}WZ.busy=false;wzLive()}
async function wzRead(){WZ.rd=Date.now();if(!(desk&&desk.fs))return;
  try{WZ.st=JSON.parse(await desk.fs.readFile(WZ_DIR+"/state.json","utf8"))}catch(e){WZ.st=null}
  try{const L=(await desk.fs.readFile(WZ_DIR+"/alerts.jsonl","utf8")).split("\n").filter(Boolean).slice(-20).map(l=>{try{return JSON.parse(l)}catch(e){return null}}).filter(a=>a&&a.key);
    if(WZ.keys)for(const a of L)if(!WZ.keys.has(a.key))toast(a.code+" "+a.label+": "+(WZ_TF[a.ctf]||a.ctf)+" confirmation"+(a.late?" (late)":""));
    WZ.keys=new Set(L.map(a=>a.key));WZ.al=L.slice(-5).reverse()}catch(e){WZ.al=[];if(!WZ.keys)WZ.keys=new Set()}
  wzLive()}
function wzTick(){if(WZ.dl&&WZ.wl)wzSync();if(Date.now()-WZ.rd>10e3)wzRead();
  const m=/^#watch=([\w-]+)$/.exec(location.hash||"");if(m&&WZ.wl&&WZ.dl){try{history.replaceState(null,"",location.pathname+location.search)}catch(e){}wzAct("open",m[1])}
  const j=WZ.jump;if(j){if(Date.now()-j.at>20e3)WZ.jump=null;else if(S.view==="exec"&&EX.sym===j.sym&&EX.bars&&EX.bars.length){WZ.jump=null;exDrwJump(j.did)}}}
function wzAct(k,id){if(k==="fs"){ensureFs().then(ok=>{if(ok){WZ.err="";wzSync()}});return}
  const w=WZ.d[id];if(!w){if(k==="open")toast("That watched zone is no longer in your journal");return}
  if(k==="open"){const d=DK.drw[w.did];if(!d){toast("That zone's drawing was deleted");return}exSetSym(d.sym);if(EX_TF[w.tf])exSetTf(w.tf);try{localStorage.setItem("sfpView","exec")}catch(x){}S.view="exec";WZ.jump={sym:d.sym,did:w.did,at:Date.now()};render();return}
  if(k==="rm"){wzDel(id);wzLive(true);return}
  const n=Object.assign({},w);if(k==="pause")n.on=w.on===false;else if(k==="inv")n.inv=true;else if(k==="reset"){n.cycle=(w.cycle||0)+1;n.inv=false;n.on=true}else return;
  wzPut(n);toast(k==="pause"?(n.on?"Monitoring resumed: a new cycle starts now":"Monitoring paused"):k==="inv"?"Zone invalidated":"New monitoring cycle started");wzLive(true)}
function wzLive(force){if(S.view!=="exec"||S.exRTab!=="wz")return;const el=document.getElementById("wzL");if(!el)return;const h=wzBody();
  if((force||h!==WZ.lh)&&!el.contains(document.activeElement)){el.innerHTML=h;WZ.lh=h}}
function wzHtml(){WZ.lh=wzBody();return'<div id="wzL" class="wzl">'+WZ.lh+'</div>'}
function wzBody(){const st=WZ.st,age=st&&st._utc?Math.max(0,Math.round((Date.now()-st._utc)/1000)):null,L=Object.values(WZ.d).filter(Boolean);let h="",m;
  if(!(desk&&desk.fs))m=["wzw","The monitor runs on your Mac. Open Market Desk there to watch zones."];
  else if(WZ.err==="fs")m=["wzw",'Market Desk needs file access to share your watched zones with the monitor. <button type="button" class="btn sm" data-wza="fs">Allow</button>'];
  else if(WZ.err)m=["wzw","Couldn't write your watched zones: "+esc(WZ.err)];
  else if(!st)m=["wzw","The monitor isn't running yet. Run Set up Zone Monitor on your Mac."];
  else if(age>90)m=["wzw","The monitor stopped: last update "+wzAgo(age)+"."];
  else m=["wzk","Monitor running · updated "+wzAgo(age)];
  h+='<p class="wzm '+m[0]+'">'+m[1]+'</p>';
  if(st&&age!=null&&age<=90){const f=st.feed||{};h+='<p class="wzm'+(f.ok?"":" wzw")+'">'+(f.ok?"Live data connected":"Live data: "+esc(f.why||"not connected"))+(st.calendar&&!st.calendar.ok?" · calendar unavailable":"")+'</p>'}
  if(!L.length)return h+'<p class="wzm">No zones watched. Select a rectangle on the chart and press Watch.</p>';
  const c={WATCHING_ZONE:0,PRICE_ENTERED_ZONE:0,WAITING_FOR_CONFIRMATION:0,ok:0,end:0,PAUSED:0},sy=new Set();
  for(const w of L){const k=wzStatus(w)[1];const d=DK.drw[w.did];if(d)sy.add(d.sym);if(k==="ALERT_SENT"||k==="CONFIRMATION_RECEIVED")c.ok++;else if(k==="INVALIDATED"||k==="EXPIRED")c.end++;else if(k in c)c[k]++}
  h+='<p class="wzc"><span>Awaiting entry <b>'+c.WATCHING_ZONE+'</b></span><span>In the zone <b>'+c.PRICE_ENTERED_ZONE+'</b></span><span>Awaiting confirmation <b>'+c.WAITING_FOR_CONFIRMATION+'</b></span><span>Confirmed <b>'+c.ok+'</b></span><span>Invalidated or expired <b>'+c.end+'</b></span><span>Paused <b>'+c.PAUSED+'</b></span></p>';
  h+='<p class="wzm">Instruments: '+esc([...sy].sort().join(", ")||"none")+'</p><p class="wzt">Watched zones</p>';
  const rank=w=>{const k=wzStatus(w)[1];return k==="WAITING_FOR_CONFIRMATION"||k==="PRICE_ENTERED_ZONE"?0:k==="WATCHING_ZONE"||k==="n"||k==="MONITORING_UNAVAILABLE"?1:k==="PAUSED"?2:3};
  for(const w of L.sort((a,b)=>rank(a)-rank(b)||String((DK.drw[a.did]||{}).sym).localeCompare(String((DK.drw[b.did]||{}).sym)))){const d=DK.drw[w.did],[sl,k]=wzStatus(w),z=wzZs(w),id=esc(w.id),done=["ALERT_SENT","CONFIRMATION_RECEIVED","INVALIDATED","EXPIRED"].includes(k);
    const cl=k==="ALERT_SENT"||k==="CONFIRMATION_RECEIVED"?" on":k==="MONITORING_UNAVAILABLE"||k==="x"?" bad":done||k==="PAUSED"||k==="n"?" off":"";
    h+='<div class="wzr"><div class="wzh"><b>'+esc(d?d.sym:"?")+'</b><span>'+esc(w.label||"Zone")+'</span><i class="wzs'+cl+'">'+esc(sl)+'</i></div>'+
      '<p class="wzm">'+(w.dir==="bear"?"Bearish":"Bullish")+' · '+(WZ_TF[w.ctf]||esc(w.ctf))+' confirmation'+(z&&z.news&&z.news.cls==="high"?" · high-impact news":z&&z.news&&z.news.cls==="unavailable"?" · news unavailable":"")+(z&&z.detail?" · "+esc(z.detail):"")+'</p><div class="wzb">'+
      (d?'<button type="button" class="btn sm" data-wza="open" data-wzid="'+id+'">Open chart</button>':'<button type="button" class="btn sm" data-wza="rm" data-wzid="'+id+'">Remove</button>')+
      (d&&!done?'<button type="button" class="btn sm" data-wza="pause" data-wzid="'+id+'">'+(w.on===false?"Resume":"Pause")+'</button><button type="button" class="btn sm" data-wza="inv" data-wzid="'+id+'">Invalidate</button>':"")+
      (d&&done?'<button type="button" class="btn sm" data-wza="reset" data-wzid="'+id+'">Reset</button>':"")+'</div></div>'}
  if(WZ.al.length){h+='<p class="wzt">Recent alerts</p>';for(const a of WZ.al)h+='<div class="wzr"><div class="wzh"><b>'+esc(a.code||a.sym||"")+'</b><span>'+esc(a.label||"")+'</span><i class="wzs on">'+(WZ_TF[a.ctf]||esc(a.ctf))+'</i></div><p class="wzm">'+(a.dir==="bear"?"Bearish":"Bullish")+' close '+esc(String(a.c))+' · '+esc(String(a.close_t||"").slice(5))+' ET'+(a.late?" · late":"")+(a.gap?" · gapped":"")+'</p>'+(WZ.d[a.id]?'<div class="wzb"><button type="button" class="btn sm" data-wza="open" data-wzid="'+esc(a.id)+'">Open chart</button></div>':"")+'</div>'}
  return h}
/* the rectangle's Watch button and popover (one popover open at a time with Opacity) */
function wzDraft(H,o,w){if(H.wzF&&H.wzF.did===o.id)return H.wzF;const b=(plans(weekOf(nyToday()))[o.sym]||{}).bias;
  return H.wzF={did:o.id,dir:w?w.dir:b==="long"?"bull":b==="short"?"bear":"",ctf:w?w.ctf:"1h",news:w?w.news||"auto":"auto",exp:w?w.exp||"fri":"fri",label:w?w.label||"":o.text||""}}
function wzBarHtml(H,o){if(H.wzFor!==o.id){H.wzOpen=false;H.wzF=null;H.wzFor=o.id}const w=wzFor(o.id);
  return'<button type="button" class="btn sm'+(H.wzOpen?" on":"")+(w?" wzon":"")+'" data-wzt aria-expanded="'+!!H.wzOpen+'" title="'+(w?"Monitoring settings":"Watch this zone")+'">'+(w?"Watching":"Watch")+'</button>'+(H.wzOpen?wzPopHtml(H,o,w):"")}
function wzPopHtml(H,o,w){const f=wzDraft(H,o,w),z=w&&wzZs(w),nw=z&&z.news,t=w?"Monitoring settings":"Watch this zone";
  const seg=(k,O)=>'<span class="wzg" role="group">'+O.map(([v,l])=>'<button type="button" class="btn sm'+(f[k]===v?" on":"")+'" data-wzo="'+k+'" data-v="'+v+'" aria-pressed="'+(f[k]===v)+'">'+l+'</button>').join("")+'</span>';
  let h='<div class="drwop wzp" role="dialog" aria-label="'+t+'"><b>'+t+'</b>'+(w?'<p class="wzm">'+esc(wzStatus(w)[0])+(z&&z.detail?" · "+esc(z.detail):"")+'</p>':"")+
    '<div class="wzf"><span>Direction</span>'+seg("dir",[["bull","Bullish"],["bear","Bearish"]])+'</div>'+
    '<div class="wzf"><span>Confirm on</span>'+seg("ctf",[["1h","1H"],["15m","15M"],["5m","5M"]])+'</div>'+
    (nw&&nw.cls==="high"&&f.ctf==="1h"?'<p class="wzm wzw">High-impact news today'+(nw.note?": "+esc(nw.note):"")+'. Switch to 15M or 5M?</p>':"")+
    '<p class="wzm">1H in normal conditions, 15M or 5M for high-impact news. The monitor never switches it for you.</p>'+
    '<div class="wzf"><span>News</span>'+seg("news",[["auto","Calendar"],["high","High-impact"],["normal","Normal"]])+'</div>'+
    '<div class="wzf"><span>Expires</span>'+seg("exp",[["fri","Friday close"],["never","Never"]])+'</div>'+
    '<label class="wzf"><span>Label</span><input data-wzl value="'+esc(f.label)+'" placeholder="Zone" maxlength="60"></label>'+
    (f.dir?"":'<p class="wzm">Pick the direction first.</p>')+
    '<div class="wza">'+(w?'<button type="button" class="btn sm on" data-wzgo>Save</button><button type="button" class="btn sm" data-wzstop>Stop monitoring</button>':'<button type="button" class="btn sm on" data-wzgo'+(f.dir?"":" disabled")+'>Watch this zone</button>')+'<button type="button" class="btn sm" data-wzdel>Delete zone</button></div>';
  return h+'</div>'}
function wzBarEvt(H,o,e,b){if(e.type==="input"&&e.target.matches("[data-wzl]")){wzDraft(H,o,wzFor(o.id)).label=e.target.value;return true}
  if(e.type!=="click"||!b)return false;if(b.hasAttribute("data-dbo")){H.wzOpen=false;return false}
  if(b.hasAttribute("data-wzt")){H.wzOpen=!H.wzOpen;H.opOpen=false;H.wzF=null;drwBar(H);return true}
  if(!H.wzOpen)return false;const w=wzFor(o.id),f=wzDraft(H,o,w);
  if(b.dataset.wzo){f[b.dataset.wzo]=b.dataset.v;drwBar(H);return true}
  if(b.hasAttribute("data-wzgo")){if(!f.dir)return true;const lab=(f.label||"").trim()||o.text||"Zone";
    if(w){const n=Object.assign({},w,{dir:f.dir,ctf:f.ctf,news:f.news,exp:f.exp,label:lab});if(n.dir!==w.dir||n.ctf!==w.ctf)n.rev=(w.rev||0)+1;wzPut(n);toast("Monitoring settings saved"+(n.rev!==w.rev?": a new cycle starts now":""))}
    else{const id="wz"+Date.now().toString(36)+Math.random().toString(36).slice(2,6);wzPut({id,did:o.id,sym:o.sym,dir:f.dir,ctf:f.ctf,news:f.news,exp:f.exp,label:lab,tf:H.id==="ex"?EX.tf:"",created:wzNy(),on:true,inv:false,rev:0,cycle:0,made:Date.now()});toast("Watching "+o.sym+" "+lab+": "+WZ_TF[f.ctf]+" confirmation")}
    H.wzOpen=false;H.wzF=null;drwBar(H);wzLive(true);return true}
  if(b.hasAttribute("data-wzstop")){if(w)wzDel(w.id);H.wzOpen=false;H.wzF=null;drwBar(H);toast("Stopped monitoring this zone");wzLive(true);return true}
  if(b.hasAttribute("data-wzdel")){if(w)wzDel(w.id);H.wzOpen=false;H.wzF=null;drwDelete(H);wzLive(true);return true}
  return false}
setInterval(wzTick,2000);
'''
R('/* MARKET DESK M11: right panel shell.', JS + '/* MARKET DESK M11: right panel shell.')
R('const EX_RT=[["ctx","Context"],["drw","Drawings"],["lay","Layers"]];', 'const EX_RT=[["ctx","Context"],["drw","Drawings"],["lay","Layers"],["wz","Watch"]];/* MARKET DESK M17: Watch tab */')
R('drw:DT_ICB.trend,lay:EXT_P.layers};', 'drw:DT_ICB.trend,lay:EXT_P.layers,wz:\'<path d="M1.5 8s2.4-4.5 6.5-4.5S14.5 8 14.5 8s-2.4 4.5-6.5 4.5S1.5 8 1.5 8z"/><circle cx="8" cy="8" r="2"/>\'};')
R('k==="ctx"?"Context":"Layers";', 'k==="ctx"?"Context":k==="wz"?"Watch · "+Object.keys(WZ.d).length+" watched zones":"Layers";')
R('if(S.exRTab!=="drw"&&S.exRTab!=="lay")S.exRTab="ctx";', 'if(S.exRTab!=="drw"&&S.exRTab!=="lay"&&S.exRTab!=="wz")S.exRTab="ctx";')
R('  else if(t==="lay")body=exLayHtml().replace(', '  else if(t==="wz")body=wzHtml();/* MARKET DESK M17 */\n  else if(t==="lay")body=exLayHtml().replace(')
R('(H.opOpen?drwOpHtml(o):""))+', '(H.opOpen?drwOpHtml(o):""))+(!pos&&o.type==="rect"?wzBarHtml(H,o):"")+')
R('function drwBarEvt(H,e){const o=H.sel&&dkFind(H.sel);if(!o)return;const b=e.target.closest("button");',
  'function drwBarEvt(H,e){const o=H.sel&&dkFind(H.sel);if(!o)return;const b=e.target.closest("button");if(wzBarEvt(H,o,e,b))return;/* MARKET DESK M17 */')
R('DK.drw=m;drwMigrateFibs()},e=>dkToast("Couldn\'t load drawings ("+e.code+")"))}',
  'DK.drw=m;WZ.dl=1;drwMigrateFibs()},e=>dkToast("Couldn\'t load drawings ("+e.code+")"));wzSubscribe()/* MARKET DESK M17 */}')
R('  if(d.exddel){exDrwDel(d.exddel);return}', '  if(d.exddel){exDrwDel(d.exddel);return}\n  if(d.wza){wzAct(d.wza,d.wzid);return}/* MARKET DESK M17: Watch tab */')

open(P, 'wb').write(s.encode('utf-8'))
print('M17 applied:', hashlib.sha256(s.encode('utf-8')).hexdigest())

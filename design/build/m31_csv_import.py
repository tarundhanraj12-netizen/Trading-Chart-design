#!/usr/bin/env python3
"""MARKET DESK M31 (DECISIONS T-45): trades from a CSV into the Journal.
- Tarun (20 Dec): "i will give you csv file to so you journal my trades actually".
- The Journal tab gets "Import trades from a CSV". It reads cTrader's History export (or a similar file from another platform): it finds
  the columns by their names (symbol, direction, opening and closing time, entry and closing price, quantity, net and its currency,
  position id), reads day/month or month/day dates from the file itself, and the time zone from the column header when cTrader puts it
  there (for example "Opening Time (UTC+5:30)"); otherwise he picks it (this computer, UTC, India, New York). Times are turned into New York
  time, as the journal keeps them.
- Partial closes of one position become one trade; positions on the same market and side that overlap in time become one trade (scaling
  in), the same rule the live feed uses for closed cTrader trades (T-40), and with the same id ("ct-" + the lowest position id), so a trade
  never comes in twice from the two paths.
- A preview lists every trade with its status before anything is saved. Trades already in the journal (same id, or a trade on the same
  day, market and side) are skipped. Nothing existing is changed. Net is kept in the note and in a "csv" block; it fills the journal's $ column
  only when the account currency is USD. Stop and R stay empty for him, as with the live feed's trades.
Run from the repo root after M30: python3 design/build/m31_csv_import.py
"""
import hashlib, sys

P = 'app/market-desk.html'
BASE = '128e77080c6b51aad940e6feb3f97dcafd10fe7a7a25459f71db5e68eb9df447'
raw = open(P, 'rb').read(); s = raw.decode('utf-8')
if 'MARKET DESK M31' in s: sys.exit('M31 already applied')
if hashlib.sha256(raw).hexdigest() != BASE: sys.exit('base SHA mismatch: found ' + hashlib.sha256(raw).hexdigest())


def R(a, b, n=1):
    global s
    c = s.count(a)
    if c != n: sys.exit('expected %d match(es), found %d for: %s' % (n, c, a[:100]))
    s = s.replace(a, b)


R('/* END MARKET DESK M30 */\n', '/* END MARKET DESK M30 */\n'
  '/* MARKET DESK M31 (T-45): the Journal\'s CSV import */\n'
  '.jimp{display:flex;flex-direction:column;gap:10px;padding:12px 14px;margin:0 0 12px}\n'
  '.jimp.closed{flex-direction:row;align-items:center;padding:8px 12px}\n'
  '.jimp .jih{display:flex;align-items:center;gap:10px;flex-wrap:wrap}\n'
  '.jimp .jih b{font-size:14px}\n'
  '.jimp .jim{color:var(--mut);font-size:12.5px;margin:0}\n'
  '.jimp .jie{color:var(--dn);font-size:13px;margin:0;font-weight:500}\n'
  '.jimp select,.jimp input[type=file]{font:inherit;font-size:12.5px}\n'
  '.jimp .jiw{overflow-x:auto;max-height:360px;overflow-y:auto;border:1px solid var(--line);border-radius:10px}\n'
  '.jimp table{border-collapse:collapse;width:100%;font-size:12.5px;font-variant-numeric:tabular-nums}\n'
  '.jimp th,.jimp td{padding:5px 8px;text-align:left;border-bottom:1px solid var(--line);white-space:nowrap}\n'
  '.jimp th{position:sticky;top:0;background:var(--card);color:var(--ink2);font-weight:600}\n'
  '.jimp tr.dup td{color:var(--faint)}\n'
  '.jimp .jif{display:flex;gap:8px;align-items:center;flex-wrap:wrap}\n'
  '/* END MARKET DESK M31 */\n')

R("h+='<div class=\"upper\"><section class=\"card econ\" aria-label=\"Economic calendar\"",
  "h+=jiHtml();/* MARKET DESK M31 */\n  h+='<div class=\"upper\"><section class=\"card econ\" aria-label=\"Economic calendar\"")

R('function weekHtml(){', r'''/* MARKET DESK M31 (T-45): trades from a CSV into the Journal. jiParse is pure (text, zone) -> trades; jiHtml shows a preview; nothing is saved
   before "Add". Ids follow the live feed's (T-40): "ct-" + the lowest position id of a group, so the two paths never add a trade twice. */
const JI={open:false,txt:"",name:"",tz:"local",res:null,err:""};
const JI_ALIAS={NAS100:"US100",USTEC:"US100",NDX:"US100",NQ:"US100",SPX500:"US500",SP500:"US500",SPX:"US500",ES:"US500",DJ30:"US30",WS30:"US30",DJI:"US30",YM:"US30",GOLD:"XAUUSD",GC:"XAUUSD",WTI:"USOIL",XTIUSD:"USOIL",CL:"USOIL",OIL:"USOIL",USCRUDE:"USOIL",DOLLARINDEX:"DXY",USDX:"DXY"};
const JI_TZ=[["local","This computer\u2019s time"],["utc","UTC"],["+330","India (UTC+5:30)"],["ny","New York"]];
function jiSym(x){const u=String(x||"").toUpperCase().replace(/[^A-Z0-9]/g,"");if(JI_ALIAS[u])return JI_ALIAS[u];const A=assets();if(A.indexOf(u)>=0)return u;const f=A.find(a=>u.indexOf(a)===0);return f||u}
function jiSplit(line,sep){const c=[];let q=false,f="";for(let i=0;i<line.length;i++){const ch=line[i];if(ch==='"'){if(q&&line[i+1]==='"'){f+='"';i++}else q=!q}else if(ch===sep&&!q){c.push(f.trim());f=""}else f+=ch}c.push(f.trim());return c}
function jiNum(x,dc){let s=String(x==null?"":x).replace(/[\s\u00a0$\u20b9\u20ac\u00a3]/g,"").replace(/[\u2212\u2013]/g,"-").replace(/[A-Za-z]/g,"");if(!s)return null;const neg=/^\(.*\)$/.test(s);s=s.replace(/[()]/g,"");
  const c=s.lastIndexOf(","),d=s.lastIndexOf(".");if(dc)s=s.replace(/\./g,"").replace(",",".");else if(c>=0&&d>=0)s=c>d?s.replace(/\./g,"").replace(",","."):s.replace(/,/g,"");else if(c>=0)s=/^-?\d{1,3}(,\d{3})+$/.test(s)?s.replace(/,/g,""):s.replace(",",".");
  const v=parseFloat(s);return isFinite(v)?(neg?-v:v):null}
const JI_COL={id:/^(position ?id|position|id|ticket|order ?id|deal ?id|trade ?id)$/,sym:/^(symbol|instrument|market|asset)$/,dir:/^(opening direction|direction|side|type|trade side|buy\/sell|action)$/,
  ot:/^(opening time|open time|entry time|time opened|opened|open date|opening date)$/,ct:/^(closing time|close time|exit time|time closed|closed|close date|closing date|time)$/,
  ep:/^(entry price|opening price|open price|entry|price open)$/,xp:/^(closing price|close price|exit price|exit|price close)$/,q:/^(closing quantity|quantity|volume|lots|closed volume|amount|size|closing volume)$/,
  net:/^(net|net profit|net p&?l|net pnl|profit|p&?l|pnl|net amount)$/,gross:/^(gross|gross profit)$/,comm:/^(commissions?|fees?)$/,swap:/^(swaps?)$/};
function jiHead(h){const raw=String(h||""),tz=/utc\s*([+-])\s*(\d{1,2})(?::?(\d{2}))?/i.exec(raw),cur=/\$|\u20b9|\u20ac|\u00a3|\b(usd|inr|eur|gbp|aud|jpy|cad|chf|aed|sgd)\b/i.exec(raw);
  const name=raw.toLowerCase().replace(/\(.*?\)/g," ").replace(/\b(usd|inr|eur|gbp|aud|jpy|cad|chf|aed|sgd)\b/g," ").replace(/[$\u20b9\u20ac\u00a3:]/g," ").replace(/\s+/g," ").trim();
  return{name,tz:tz?(tz[1]==="-"?-1:1)*(+tz[2]*60+(+tz[3]||0)):null,ccy:cur?({"$":"USD","\u20b9":"INR","\u20ac":"EUR","\u00a3":"GBP"}[cur[0]]||cur[1].toUpperCase()):""}}
function jiDT(x){const s=String(x||"").trim();let m=/^(\d{4})[-\/.](\d{1,2})[-\/.](\d{1,2})[ T]+(\d{1,2}):(\d{2})(?::(\d{2}))?(?:\.\d+)?\s*(am|pm)?\s*(z|[+-]\d{2}:?\d{2})?$/i.exec(s);if(m)return{y:+m[1],a:+m[2],b:+m[3],ymd:1,h:+m[4],mi:+m[5],s:+(m[6]||0),ap:m[7],z:m[8]};
  m=/^(\d{1,2})[-\/.](\d{1,2})[-\/.](\d{2,4})[ T,]+(\d{1,2}):(\d{2})(?::(\d{2}))?(?:\.\d+)?\s*(am|pm)?$/i.exec(s);if(m)return{y:+m[3]<100?2000+(+m[3]):+m[3],a:+m[1],b:+m[2],ymd:0,h:+m[4],mi:+m[5],s:+(m[6]||0),ap:m[7]};return null}
const jiNyFmt=new Intl.DateTimeFormat("en-CA",{timeZone:"America/New_York",year:"numeric",month:"2-digit",day:"2-digit",hour:"2-digit",minute:"2-digit",hourCycle:"h23"});
function jiNy(ms){const p={};for(const x of jiNyFmt.formatToParts(new Date(ms)))p[x.type]=x.value;return p.year+"-"+p.month+"-"+p.day+" "+p.hour+":"+p.minute}
function jiMs(w,dmy,tz){let mo,d;if(w.ymd){mo=w.a;d=w.b}else if(dmy){d=w.a;mo=w.b}else{mo=w.a;d=w.b}let h=w.h;if(w.ap){const pm=/pm/i.test(w.ap);if(h===12)h=pm?12:0;else if(pm)h+=12}
  if(!(mo>=1&&mo<=12&&d>=1&&d<=31&&h<24&&w.mi<60))return null;const U=Date.UTC(w.y,mo-1,d,h,w.mi,w.s);
  if(w.z){if(/^z$/i.test(w.z))return U;const zz=/([+-])(\d{2}):?(\d{2})/.exec(w.z);return U-(zz[1]==="-"?-1:1)*(+zz[2]*60+(+zz[3]))*60000}
  if(typeof tz==="number")return U-tz*60000;if(tz==="utc")return U;if(tz==="local")return new Date(w.y,mo-1,d,h,w.mi,w.s).getTime();
  if(tz==="ny"){let g=U;for(let i=0;i<3;i++){const n=jiNy(g),N=Date.UTC(+n.slice(0,4),+n.slice(5,7)-1,+n.slice(8,10),+n.slice(11,13),+n.slice(14,16));g+=U-N}return g}
  const o=parseInt(tz,10);return isFinite(o)?U-o*60000:U}
function jiParse(text,tzPick){const out={trades:[],skipped:[],cols:{},ccy:"",tz:null,tzFrom:"",dmy:null,err:""};
  const L=String(text||"").replace(/^\uFEFF/,"").split(/\r?\n/).filter(l=>l.trim());if(L.length<2){out.err="The file has no rows.";return out}
  let hi=-1,sep=",",H=null;for(let i=0;i<Math.min(L.length,15)&&hi<0;i++){const sp=[",",";","\t"].sort((a,b)=>L[i].split(b).length-L[i].split(a).length)[0],c=jiSplit(L[i],sp).map(jiHead),m={};
    c.forEach((x,j)=>{for(const [k,re] of Object.entries(JI_COL))if(m[k]==null&&re.test(x.name)){m[k]=j;break}});if(m.sym!=null&&m.dir!=null&&(m.ot!=null||m.ct!=null)){hi=i;sep=sp;H=c;out.cols=m}}
  if(hi<0){out.err="Couldn\u2019t find the columns. The file needs at least a symbol, a direction (buy or sell) and a time.";return out}
  const C=out.cols,hz=[C.ot,C.ct].map(j=>j!=null?H[j].tz:null).find(v=>v!=null);out.ccy=(C.net!=null&&H[C.net].ccy)||(C.gross!=null&&H[C.gross].ccy)||"";
  if(hz!=null){out.tz=hz;out.tzFrom="header"}else out.tz=tzPick||"local";
  const rows=L.slice(hi+1).map((l,k)=>({n:hi+2+k,c:jiSplit(l,sep)}));
  let dm=null;for(const r of rows)for(const j of [C.ot,C.ct]){const w=j!=null&&jiDT(r.c[j]);if(w&&!w.ymd){if(w.a>12)dm=true;else if(w.b>12&&dm==null)dm=false}}out.dmy=dm==null?true:dm;
  const dc=sep===";",P={};for(const r of rows){const c=r.c,g=j=>j==null?"":c[j]||"";const dir=g(C.dir).toLowerCase(),side=/buy|long/.test(dir)?"long":/sell|short/.test(dir)?"short":"";
    const ow=jiDT(g(C.ot)),cw=jiDT(g(C.ct)),ot=ow?jiMs(ow,out.dmy,out.tz):null,ct=cw?jiMs(cw,out.dmy,out.tz):null,sym=jiSym(g(C.sym));
    if(!sym||!side||(ot==null&&ct==null)){out.skipped.push({n:r.n,why:!sym?"no symbol":!side?"direction isn\u2019t buy or sell":"no time I can read"});continue}
    const id=g(C.id).replace(/[^\w-]/g,"")||("r"+r.n),q=Math.abs(jiNum(g(C.q),dc)||0)||1,o=P[id]||(P[id]={pid:id,sym,side,ot:ot??ct,ct:ct??ot,q:0,ep:0,xp:0,eq:0,xq:0,net:null,gross:null,comm:null,swap:null,n:0});
    o.n++;o.q+=q;const ep=jiNum(g(C.ep),dc),xp=jiNum(g(C.xp),dc);if(ep!=null){o.ep+=ep*q;o.eq+=q}if(xp!=null){o.xp+=xp*q;o.xq+=q}
    if(ot!=null&&ot<o.ot)o.ot=ot;if(ct!=null&&ct>o.ct)o.ct=ct;for(const k of["net","gross","comm","swap"]){const v=jiNum(g(C[k]),dc);if(v!=null)o[k]=(o[k]||0)+v}}
  const pos=Object.values(P).sort((a,b)=>a.ot-b.ot),G=[];
  for(const p of pos){const last=G.find(g=>g.sym===p.sym&&g.side===p.side&&p.ot<=g.ct&&!g.done);if(last){last.ps.push(p);if(p.ct>last.ct)last.ct=p.ct}else G.push({sym:p.sym,side:p.side,ot:p.ot,ct:p.ct,ps:[p]})}
  for(const g of G){const ps=g.ps,num=ps.every(p=>/^\d+$/.test(p.pid)),sum=k=>ps.some(p=>p[k]!=null)?+ps.reduce((a,p)=>a+(p[k]||0),0).toFixed(2):null,eq=ps.reduce((a,p)=>a+p.eq,0),xq=ps.reduce((a,p)=>a+p.xq,0);
    const id=num?"ct-"+ps.map(p=>+p.pid).sort((a,b)=>a-b)[0]:"csv-"+(g.sym+"-"+g.side+"-"+jiNy(g.ot)).replace(/[^\w-]/g,"");const o=jiNy(g.ot),c=jiNy(g.ct);
    out.trades.push({id,sym:g.sym,side:g.side,open:o,close:c,entry:eq?+(ps.reduce((a,p)=>a+p.ep,0)/eq).toPrecision(8):null,exit:xq?+(ps.reduce((a,p)=>a+p.xp,0)/xq).toPrecision(8):null,
      net:sum("net"),gross:sum("gross"),comm:sum("comm"),swap:sum("swap"),volume:+ps.reduce((a,p)=>a+p.q,0).toFixed(4),positions:ps.map(p=>p.pid)})}
  out.trades.sort((a,b)=>a.open<b.open?-1:a.open>b.open?1:0);return out}
function jiDoc(t,ccy,now){const day=t.open.slice(0,10),c=t.close,mo=MON[+c.slice(5,7)-1],n=t.positions.length,m=v=>(v>0?"+":v<0?"-":"")+Math.abs(v).toLocaleString("en-US",{minimumFractionDigits:2,maximumFractionDigits:2});
  let note="From CSV: closed "+(+c.slice(8,10))+" "+mo+" "+c.slice(11,16)+" New York";if(t.net!=null)note+=", net "+m(t.net)+(ccy?" "+ccy:"");if(n>1)note+=", "+n+" positions (scaled in)";
  return{date:day,week:weekOf(day),asset:t.sym,side:t.side,time:t.open.slice(11,16),entry:t.entry==null?"":String(t.entry),stop:"",exit:t.exit==null?"":String(t.exit),r:"",usd:t.net!=null&&ccy==="USD"?String(t.net):"",
    note,tags:[],by:"csv",created:now,updated:now,csv:{positions:t.positions,close:t.close,volume:t.volume,gross:t.gross,swap:t.swap,commission:t.comm,net:t.net,ccy}}}
function jiStatus(t){if(S.trades.some(x=>x.id===t.id))return"in";const d=t.open.slice(0,10);return S.trades.some(x=>x.date===d&&x.asset===t.sym&&x.side===t.side)?"same":"new"}
function jiHtml(){if(!JI.open)return'<div class="card jimp closed"><button type="button" class="btn sm" data-ji="open">Import trades from a CSV</button><span class="jim">cTrader\u2019s History export works; so does a similar file from another platform.</span></div>';
  let h='<section class="card jimp" aria-label="Import trades from a CSV"><div class="jih"><b>Import trades from a CSV</b><input type="file" accept=".csv,text/csv,text/plain" data-ji-file aria-label="CSV file"><button type="button" class="btn sm" data-ji="close">Close</button></div>';
  const R=JI.res;if(JI.err)h+='<p class="jie">'+esc(JI.err)+'</p>';
  if(!R){return h+'<p class="jim">Pick the file. Nothing is saved until you press Add.</p></section>'}
  if(R.err)return h+'<p class="jie">'+esc(JI.name)+': '+esc(R.err)+'</p></section>';
  const st=R.trades.map(jiStatus),nw=st.filter(x=>x==="new").length,tzl=R.tzFrom==="header"?"UTC"+(R.tz>=0?"+":"\u2212")+Math.floor(Math.abs(R.tz)/60)+(Math.abs(R.tz)%60?":"+String(Math.abs(R.tz)%60).padStart(2,"0"):"")+", from the file":"";
  h+='<p class="jim">'+esc(JI.name)+': '+R.trades.length+' trade'+(R.trades.length===1?"":"s")+' found, '+nw+' new'+(R.trades.length-nw?", "+(R.trades.length-nw)+" already in your journal":"")+(R.skipped.length?", "+R.skipped.length+" row"+(R.skipped.length>1?"s":"")+" skipped":"")+'. Times are shown in New York time.'+(R.ccy?" Account currency "+esc(R.ccy)+".":"")+'</p>';
  h+='<div class="jif"><label class="jim">Times in the file are '+(tzl?'<b>'+esc(tzl)+'</b>':'<select data-ji-tz aria-label="Time zone of the file">'+JI_TZ.map(([k,l])=>'<option value="'+k+'"'+(String(JI.tz)===k?" selected":"")+'>'+l+'</option>').join("")+'</select>')+'</label>'+(R.dmy!=null?'<span class="jim">Dates read as '+(R.dmy?"day/month":"month/day")+'</span>':"")+'</div>';
  if(R.trades.length)h+='<div class="jiw"><table><thead><tr><th scope="col">Opened (NY)</th><th scope="col">Closed (NY)</th><th scope="col">Market</th><th scope="col">Side</th><th scope="col">Entry</th><th scope="col">Exit</th><th scope="col">Net</th><th scope="col">Positions</th><th scope="col">Status</th></tr></thead><tbody>'+
    R.trades.map((t,i)=>'<tr class="'+(st[i]==="new"?"":"dup")+'"><td>'+esc(t.open)+'</td><td>'+esc(t.close)+'</td><td>'+esc(t.sym)+'</td><td>'+(t.side==="long"?"Long":"Short")+'</td><td>'+esc(t.entry==null?"\u2014":String(t.entry))+'</td><td>'+esc(t.exit==null?"\u2014":String(t.exit))+'</td><td class="'+cls(t.net)+'">'+(t.net==null?"\u2014":esc((t.net>0?"+":"")+t.net.toFixed(2)))+'</td><td>'+t.positions.length+'</td><td>'+(st[i]==="new"?"New":st[i]==="in"?"Already imported":"Same day, market and side in your journal")+'</td></tr>').join("")+'</tbody></table></div>';
  if(R.skipped.length)h+='<p class="jim">Skipped: '+esc(R.skipped.slice(0,6).map(x=>"row "+x.n+" ("+x.why+")").join(", "))+(R.skipped.length>6?" and "+(R.skipped.length-6)+" more":"")+'.</p>';
  h+='<div class="jif">'+(nw?'<button type="button" class="btn sm pri" data-ji="add">Add '+nw+' trade'+(nw>1?"s":"")+' to the Journal</button>':'<span class="jim">Nothing new to add.</span>')+'<span class="jim">Stop and R stay empty for you to fill in. Your existing trades are not changed.</span></div>';
  return h+'</section>'}
function jiRun(){JI.res=JI.txt?jiParse(JI.txt,JI.tz):null}
function jiClick(r){const k=r.dataset.ji;if(k==="open"){JI.open=true;render();return}if(k==="close"){Object.assign(JI,{open:false,txt:"",name:"",res:null,err:""});render();return}
  if(k==="add"&&JI.res&&db){const now=new Date().toISOString(),L=JI.res.trades.filter(t=>jiStatus(t)==="new");L.forEach(t=>{const d=jiDoc(t,JI.res.ccy,now);S.trades.push(Object.assign({id:t.id},d));write("trades/"+t.id,()=>db.doc("trades/"+t.id).set(d))});
    const wk=[...new Set(L.map(t=>weekOf(t.open.slice(0,10))))].sort();toast("Added "+L.length+" trade"+(L.length===1?"":"s")+" to your journal"+(wk.length?" ("+wk.length+" week"+(wk.length>1?"s":"")+", from "+label(wk[0])+")":""));
    Object.assign(JI,{open:false,txt:"",name:"",res:null,err:""});render()}}
async function jiFile(f){if(!f)return;if(f.size>5e6){JI.err="That file is over 5 MB; export a shorter period.";render();return}try{JI.txt=await f.text();JI.name=f.name;JI.err="";jiRun()}catch(e){JI.err="Couldn\u2019t read the file: "+(e&&e.message||e)}render()}
function weekHtml(){''')

R('  {const r=e.target.closest("[data-st]");if(r&&S.view==="study"){e.stopPropagation();stClick(r);return}}/* MARKET DESK M24 */',
  '  {const r=e.target.closest("[data-st]");if(r&&S.view==="study"){e.stopPropagation();stClick(r);return}}/* MARKET DESK M24 */\n'
  '  {const r=e.target.closest("[data-ji]");if(r&&S.view==="week"){e.stopPropagation();jiClick(r);return}}/* MARKET DESK M31 */')
R('main.addEventListener("change",e=>{const t=e.target,d=t.dataset||{};if(S.view!=="study")return;/* MARKET DESK M24 */',
  'main.addEventListener("change",e=>{const t=e.target;if(S.view!=="week"||!t.dataset)return;if("jiFile" in t.dataset){jiFile(t.files&&t.files[0]);return}if("jiTz" in t.dataset){JI.tz=t.value;jiRun();render()}});/* MARKET DESK M31 */\n'
  'main.addEventListener("change",e=>{const t=e.target,d=t.dataset||{};if(S.view!=="study")return;/* MARKET DESK M24 */')
open(P, 'wb').write(s.encode('utf-8'))
print('M31 applied:', hashlib.sha256(s.encode('utf-8')).hexdigest())

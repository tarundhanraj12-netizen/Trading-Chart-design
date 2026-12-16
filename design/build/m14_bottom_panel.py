"""M14 (F0 §5 row M14, F7): the Chart tab's bottom panel. Tabs Positions · Trades · Journal · Plan · News, this week's R and $ on the
right, the M6 collapse chevron kept as it is. Spec §5 "Bottom panel" and §7 (the chevron collapses it to its tab bar; a tab click expands it;
state remembered per device).
Applies to app/market-desk.html only. Base: main after PR 9 (2e8f3642...). Asserts the base SHA, refuses to run twice, every replacement is
exact-count; any miss stops the script. Prints the result SHA.

Every value is read from what the app already has; nothing new is calculated or stored except the chosen tab (key "sfpExBt"):
  Positions  the chart's long / short positions (DK.pos) whose result is not closed, read with dkOutcome() exactly as the chart's own tag:
             Symbol, Side, Size (dkLots, the "lots" the position tool shows), Entry, Stop, Target, Open R (dkR), Status (DK_KIND label).
             Empty: an icon and "No open positions".
  Trades     this week's journal trades (S.trades, week = this week in New York): day, time, symbol, side, entry, stop, exit, R, $, note.
  Journal    this week's review note from the Journal (week().review) and the notes on this week's trades; a button opens the Journal.
  Plan       this week's plan per asset from the Week tab (bias, daily read, weekly profile, star, plan notes), the chart's asset first.
  News       this week's medium / high releases for the chart's asset (USD plus its own currencies, as the Calendar tab filters them),
             from the same calendar lines the Calendar tab reads; today's rows marked.
  Summary    this week's R and $ from the same journal trades: the logged R and $; a trade with R but no $ counts R x the risk in $ from
             the account settings (dkAcct balance x risk %), as the position tool does. Hover shows the count.
CSS: one new <style> block "MARKET DESK M14", every rule rooted at .exw2 .exbp; tokens only.
Not changed: stored data and schemas, LWC 4.1.3, drawings, positions and their results, journal, news, grading, session rules, ICT / Zones,
Replay, price scale, live feed, the other tabs, the M6 chevron (same button, same key sfpExB).
"""
import sys,hashlib,re
P='app/market-desk.html'
BASE='2e8f3642ba274955491c3022c8ebe4cf54a67a5b1d932705467a168125d98e01'
raw=open(P,'rb').read(); s=raw.decode('utf-8')
if 'MARKET DESK M14' in s: sys.exit('M14 already applied')
if hashlib.sha256(raw).hexdigest()!=BASE: sys.exit('base SHA mismatch: expected '+BASE+', found '+hashlib.sha256(raw).hexdigest())
def R(a,b,n=1):
    global s
    c=s.count(a)
    if c!=n: sys.exit(f'expected {n} x {a[:100]!r}, found {c}')
    s=s.replace(a,b)
for c in ['ebh','ebt','ebs','ebb','ebtb','ebe','ebn','ebgo','ebjr']:
    if re.search(r'["\s.]'+c+r'["\s{,.:>]',s): sys.exit('class already in the base: '+c)
for f in ['EXBT','exBpHtml','exBpPos','exBpTrd','exBpJnl','exBpPln','exBpNws','exBpSum']:
    if re.search(r'(?<![\w$])'+f+r'(?![\w$])',s): sys.exit('name already in the base: '+f)

CSS='''<style>
/* MARKET DESK M14: the Chart tab's bottom panel (spec §5): tabs, this week's R and $, tables; rooted at .exw2 .exbp */
.exw2 .exbp{display:flex;flex-direction:column}
.exw2 .exbp .ebh{flex:none;display:flex;align-items:center;gap:12px;height:34px;padding:0 46px 0 8px;border-bottom:1px solid var(--line)}
.exw2.exbc .exbp .ebh{border-bottom:0}
.exw2 .exbp .ebt{display:flex;gap:2px;min-width:0;overflow-x:auto;scrollbar-width:none}
.exw2 .exbp .ebt button{flex:none;height:26px;padding:0 10px;border:0;border-radius:7px;background:transparent;color:var(--mut);font:inherit;font-size:12.5px;font-weight:500;cursor:pointer}
.exw2 .exbp .ebt button:hover{color:var(--ink2);background:var(--soft)}
.exw2 .exbp .ebt button[aria-selected="true"]{color:var(--acc);background:var(--accs);font-weight:600}
.exw2 .exbp .ebt button i{font-style:normal;margin-left:5px;font-size:11px;color:var(--mut);font-variant-numeric:tabular-nums}
.exw2 .exbp .ebs{margin-left:auto;flex:none;display:flex;align-items:baseline;gap:8px;font-size:12px;color:var(--mut);white-space:nowrap;font-variant-numeric:tabular-nums}
.exw2 .exbp .ebs b{font-size:13px;font-weight:600;color:var(--ink2)}
.exw2 .exbp .ebs b.up{color:var(--pro)}
.exw2 .exbp .ebs b.dn{color:var(--los)}
.exw2 .exbp .ebb{flex:1 1 auto;min-height:0;overflow:auto;padding:0 8px 6px}
.exw2.exbc .exbp .ebb{display:none}
.exw2 .exbp .ebtb{width:100%;border-collapse:collapse;font-size:12px;font-variant-numeric:tabular-nums;color:var(--ink2)}
.exw2 .exbp .ebtb th{position:sticky;top:0;z-index:1;background:var(--card);height:28px;padding:0 8px;text-align:left;font-size:11px;font-weight:600;letter-spacing:.04em;text-transform:uppercase;color:var(--mut);white-space:nowrap;border-bottom:1px solid var(--line)}
.exw2 .exbp .ebtb td{height:28px;padding:0 8px;border-bottom:1px solid var(--line);white-space:nowrap;vertical-align:middle}
.exw2 .exbp .ebtb tr:last-child td{border-bottom:0}
.exw2 .exbp .ebtb .r{text-align:right}
.exw2 .exbp .ebtb .sy{font-weight:600;color:var(--ink)}
.exw2 .exbp .ebtb .up{color:var(--pro)}
.exw2 .exbp .ebtb .dn{color:var(--los)}
.exw2 .exbp .ebtb .mu{color:var(--mut)}
.exw2 .exbp .ebtb .nt{white-space:normal;min-width:160px;color:var(--mut)}
.exw2 .exbp .ebtb tr.on td{background:var(--soft)}
.exw2 .exbp .ebtb td.hi::before,.exw2 .exbp .ebtb td.md::before{content:"";display:inline-block;width:6px;height:6px;border-radius:50%;margin-right:6px;vertical-align:1px}
.exw2 .exbp .ebtb td.hi::before{background:var(--dn)}
.exw2 .exbp .ebtb td.md::before{background:var(--warn)}
.exw2 .exbp .ebe{display:flex;flex-direction:column;align-items:center;justify-content:center;gap:8px;height:100%;min-height:90px;color:var(--mut);font-size:12.5px;text-align:center}
.exw2 .exbp .ebe svg{color:var(--faint)}
.exw2 .exbp .ebn{display:flex;align-items:center;gap:10px;padding:8px 8px 2px;font-size:12px;color:var(--mut)}
.exw2 .exbp .ebgo{margin-left:auto;flex:none;height:26px;padding:0 10px;border:1px solid var(--line2);border-radius:7px;background:var(--soft);color:var(--ink2);font:inherit;font-size:12px;cursor:pointer}
.exw2 .exbp .ebgo:hover{color:var(--ink)}
.exw2 .exbp .ebjr{margin:6px 8px 8px;padding:8px 10px;border:1px solid var(--line);border-radius:8px;font-size:12.5px;line-height:1.45;color:var(--ink2);white-space:pre-wrap}
/* END MARKET DESK M14 */
</style>
'''
R('/* END MARKET DESK M13 */\n</style>\n','/* END MARKET DESK M13 */\n</style>\n'+CSS)

# ---- 2 the bottom panel's markup: the same section and the same chevron button, with the tab bar, the summary and the body before it
OLD_BP='<section class="exbp" aria-label="Bottom panel"><button type="button" class="exbx" data-act="exb"'
R(OLD_BP,'<section class="exbp" aria-label="Bottom panel">\'+exBpHtml()+\'<button type="button" class="exbx" data-act="exb"')

# ---- 3 a tab click: remember it; when the panel is collapsed, expand it (spec §7)
OLD_CK='  if(d.act==="exb"){S.exB=!S.exB;exSave("sfpExB",S.exB);render();return}\n'
R(OLD_CK,'  if(d.exbt){EXBT=d.exbt;try{localStorage.setItem("sfpExBt",EXBT)}catch(x){}if(S.exB){S.exB=false;exSave("sfpExB",false)}render();return}/* MARKET DESK M14 */\n'+OLD_CK)

# ---- 4 the functions, after exSave
OLD_FN='const exSave=(k,v)=>{try{localStorage.setItem(k,v?"1":"")}catch(e){}};\n'
FN=r'''/* MARKET DESK M14: the Chart tab's bottom panel. Read only: every value comes from DK.pos / dkOutcome, S.trades, week(), plans() and the
   calendar lines the Calendar tab reads. Only the chosen tab is stored ("sfpExBt"). */
let EXBT="pos";try{const t=localStorage.getItem("sfpExBt");if(["pos","trd","jnl","pln","nws"].indexOf(t)>=0)EXBT=t}catch(e){}
const exBpDay=d=>DN3(d)+" "+(+d.slice(8,10));
const exBpEmpty=(ic,t)=>'<div class="ebe">'+exI(ic,20)+'<span>'+esc(t)+'</span></div>';
const exBpGo=(lab,v)=>'<button type="button" class="ebgo" data-wgo="'+v+'">'+esc(lab)+'</button>';
function exBpOpen(){return Object.values(DK.pos||{}).map(p=>({p,o:dkOutcome(p)})).filter(x=>["target","stop","manual"].indexOf(x.o.kind)<0).sort((a,b)=>(b.p.t||0)-(a.p.t||0))}
function exBpPos(L){
  if(!L.length)return exBpEmpty('<rect x="2.5" y="3.5" width="11" height="9" rx="1.5"/><path d="M2.5 6.5h11M5.5 9.5h2"/>',"No open positions");
  return '<table class="ebtb"><thead><tr><th>Symbol</th><th>Side</th><th class="r">Size</th><th class="r">Entry</th><th class="r">Stop</th><th class="r">Target</th><th class="r">Open R</th><th>Status</th></tr></thead><tbody>'+
    L.map(({p,o})=>{const s=p.sym,k=DK_KIND[o.kind]||DK_KIND.nodata,lg=p.dir>0;
      return '<tr><td class="sy">'+esc(s)+'</td><td class="'+(lg?"up":"dn")+'">'+(lg?"Long":"Short")+'</td><td class="r">'+dkLots(p).toFixed(2)+' lots</td><td class="r">'+dkP(s,p.entry)+'</td><td class="r">'+dkP(s,p.sl)+'</td><td class="r">'+dkP(s,p.tp)+'</td>'+
        '<td class="r '+(o.kind==="open"?(o.R>0?"up":o.R<0?"dn":""):"mu")+'">'+(o.kind==="open"?dkR(o.R):"—")+'</td><td>'+esc(k[0])+'</td></tr>'}).join("")+'</tbody></table>'}
function exBpWk(){const wk=weekOf(nyToday());return{wk,T:S.trades.filter(t=>t.week===wk).sort((x,y)=>((x.date||"")+(x.time||"")<(y.date||"")+(y.time||"")?1:-1))}}
function exBpSum(T){const rv=T.map(t=>num(t.r)),ru=dkAcct().bal*(+dkAcct().rp||0)/100;let r=null,u=null;
  T.forEach((t,i)=>{const a=rv[i],b=num(t.usd);if(a!==null)r=(r||0)+a;const v=b!==null?b:a!==null&&ru?a*ru:null;if(v!==null)u=(u||0)+v});return{r,u,n:T.length}}
function exBpTrd(T){
  if(!T.length)return exBpEmpty('<path d="M3 12.5l3-3.5 2.5 2 4.5-5.5"/><path d="M10 5.5h3v3"/>',"No trades in the Journal this week");
  return '<table class="ebtb"><thead><tr><th>Day</th><th>Time</th><th>Symbol</th><th>Side</th><th class="r">Entry</th><th class="r">Stop</th><th class="r">Exit</th><th class="r">R</th><th class="r">$</th><th>Note</th></tr></thead><tbody>'+
    T.map(t=>{const r=num(t.r),u=num(t.usd),c=v=>v>0?"up":v<0?"dn":"";
      return '<tr><td>'+(t.date?exBpDay(t.date):"—")+'</td><td>'+esc(t.time||"—")+'</td><td class="sy">'+esc(t.asset||"")+'</td><td class="'+(t.side==="long"?"up":t.side==="short"?"dn":"")+'">'+esc(t.side==="long"?"Long":t.side==="short"?"Short":"—")+'</td>'+
        '<td class="r">'+esc(t.entry||"—")+'</td><td class="r">'+esc(t.stop||"—")+'</td><td class="r">'+esc(t.exit||"—")+'</td><td class="r '+c(r)+'">'+fmt(r,"r")+'</td><td class="r '+c(u)+'">'+fmt(u,"usd")+'</td><td class="nt">'+esc(t.note||"")+'</td></tr>'}).join("")+'</tbody></table>'}
function exBpJnl(wk,T){const W=week(wk)||{},N=T.filter(t=>(t.note||"").trim());
  let h='<div class="ebn"><span>Week of '+esc(exBpDay(wk))+' '+esc(dt(wk).toLocaleString("en-US",{month:"short",timeZone:"UTC"}))+' · review and trade notes from the Journal</span>'+exBpGo("Open the week in Journal","journal")+'</div>';
  h+=(W.review||"").trim()?'<div class="ebjr">'+esc(W.review)+'</div>':'<div class="ebn">No review written for this week yet.</div>';
  if(N.length)h+='<table class="ebtb"><thead><tr><th>Day</th><th>Symbol</th><th>Note</th></tr></thead><tbody>'+N.map(t=>'<tr><td>'+(t.date?exBpDay(t.date):"—")+'</td><td class="sy">'+esc(t.asset||"")+'</td><td class="nt">'+esc(t.note)+'</td></tr>').join("")+'</tbody></table>';
  return h}
function exBpPln(wk){const P=plans(wk),prof={low:"Low formed",high:"High formed"},L=assets().filter(a=>P[a]&&(P[a].bias||P[a].plan||P[a].star||P[a].wprof));
  L.sort((a,b)=>(a===EX.sym?-1:b===EX.sym?1:0));
  if(!L.length)return exBpEmpty('<rect x="2.5" y="3.5" width="11" height="10" rx="1.5"/><path d="M2.5 6.5h11M5.5 2v3M10.5 2v3"/>',"No plan on the Week tab for this week yet");
  return '<div class="ebn"><span>This week’s plan from the Week tab</span>'+exBpGo("Open the Week tab","plan")+'</div><table class="ebtb"><thead><tr><th>Symbol</th><th>Bias</th><th>Daily</th><th>Weekly profile</th><th>Plan</th></tr></thead><tbody>'+
    L.map(a=>{const p=P[a],b=p.bias;return '<tr'+(a===EX.sym?' class="on"':"")+'><td class="sy">'+(p.star?'<span class="mu" title="Starred">★ </span>':"")+esc(a)+'</td><td class="'+(b==="long"?"up":b==="short"?"dn":"mu")+'">'+(b==="long"?"Long":b==="short"?"Short":b==="wait"?"Wait":"Not set")+'</td>'+
      '<td class="mu">'+(p.gDaily===true?"Agrees":p.gDaily===false?"Disagrees":"Not read")+'</td><td>'+esc(prof[p.wprof]||"Not formed yet")+'</td><td class="nt">'+esc(p.plan||"")+'</td></tr>'}).join("")+'</tbody></table>'}
function exBpNws(wk){const a=EX.sym,cur=new Set(["USD"].concat((EC_OWN[a]||"").split(" ").filter(Boolean))),today=nyToday(),last=add(wk,4);
  const NEWS=desk&&desk.fs?EC.news:(EC.cw&&EC.cw[add(wk,-1)]?EC.cw[add(wk,-1)].news:null);if(desk&&desk.fs&&!EC.news&&!EC.loading)ecLoad(false);
  if(!NEWS)return exBpEmpty('<circle cx="8" cy="8" r="5.5"/><path d="M8 5v3.2l2 1.3"/>',EC.loading?"Reading the calendar…":"The calendar hasn’t loaded yet");
  const L=NEWS.map(ecCsv).filter(c=>c[0]&&c[0].slice(0,10)>=wk&&c[0].slice(0,10)<=last&&(c[3]==="High"||c[3]==="Medium")&&cur.has(c[2])).sort((x,y)=>(x[0]+x[1]<y[0]+y[1]?-1:1));
  const head='<div class="ebn"><span>'+esc(a)+' · medium and high releases this week · '+esc([...cur].join(", "))+' · ET</span>'+exBpGo("Open the Calendar","cal")+'</div>';
  if(!L.length)return head+exBpEmpty('<circle cx="8" cy="8" r="5.5"/><path d="M8 5v3.2l2 1.3"/>',"No medium or high releases for "+a+" this week");
  return head+'<table class="ebtb"><thead><tr><th>Day</th><th>Time</th><th>Currency</th><th>Impact</th><th>Event</th><th class="r">Actual</th><th class="r">Forecast</th><th class="r">Previous</th></tr></thead><tbody>'+
    L.map(c=>{const d=c[0].slice(0,10);return '<tr'+(d===today?' class="on"':"")+'><td>'+exBpDay(d)+(d===today?' <span class="mu">· today</span>':"")+'</td><td>'+esc(c[1]||"All day")+'</td><td>'+esc(c[2])+'</td><td class="'+(c[3]==="High"?"hi":"md")+'">'+esc(c[3])+'</td><td class="sy">'+esc(c[4]||"")+'</td><td class="r">'+esc(c[7]||"—")+'</td><td class="r mu">'+esc(c[5]||"—")+'</td><td class="r mu">'+esc(c[6]||"—")+'</td></tr>'}).join("")+'</tbody></table>'}
function exBpHtml(){const W=exBpWk(),O=exBpOpen(),S0=exBpSum(W.T),cl=v=>v>0?"up":v<0?"dn":"";
  const tabs=[["pos","Positions",O.length],["trd","Trades",W.T.length],["jnl","Journal",0],["pln","Plan",0],["nws","News",0]];
  let h='<div class="ebh"><div class="ebt" role="tablist" aria-label="Bottom panel tabs">'+tabs.map(([k,t,n])=>'<button type="button" role="tab" data-exbt="'+k+'" aria-selected="'+(EXBT===k)+'"'+(S.exB?' title="Show '+t+'"':"")+'>'+t+(n?'<i>'+n+'</i>':"")+'</button>').join("")+'</div>'+
    '<div class="ebs" title="This week’s journal trades ('+S0.n+'): the logged R and $; a trade with R but no $ counts R × your risk in $ from the account settings">This week <b class="'+cl(S0.r)+'">'+(S0.r===null?"—":fmt(S0.r,"r"))+'</b><b class="'+cl(S0.u)+'">'+(S0.u===null?"—":fmt(S0.u,"usd"))+'</b></div></div>';
  if(S.exB)return h;
  const body=EXBT==="trd"?exBpTrd(W.T):EXBT==="jnl"?exBpJnl(W.wk,W.T):EXBT==="pln"?exBpPln(W.wk):EXBT==="nws"?exBpNws(W.wk):exBpPos(O);
  return h+'<div class="ebb" role="tabpanel">'+body+'</div>'}
'''
R(OLD_FN,OLD_FN+FN)
open(P,'wb').write(s.encode('utf-8'))
print('M14 applied:',hashlib.sha256(s.encode('utf-8')).hexdigest())

"""M12 (F0 §5 row M12, F6): the Market Context and ICT Everything cards, at the top of the Chart tab's right panel, Context tab
(board-Desk-1440, spec §5 "Cards"); the collapsed right strip gains the weekly bias written vertically (spec §7, board-Desk-1440-right).
Applies to app/market-desk.html only. Base: week-match 0bc562f (7b93f964...; first built on M11 36487d2 ff0a7bc6...). Asserts the base SHA, refuses to run twice, every replacement is
exact-count; any miss stops the script. Prints the result SHA.

What changes (Chart tab right panel only):
  1 Context tab = Market Context card + ICT Everything card + the panel's existing content (Session rules, Be active this week, Zones, the
    starred-assets note), byte-identical and built by the same code. M13 replaces Session rules / Be active with its cards; not touched here.
    Both cards are <details data-exsec="mc|ict"> with a chevron. Their open / closed state is remembered across launches (spec line 154,
    "state remembered") in one new UI-only localStorage key, "sfpExCards" = {"mc":bool,"ict":bool} (as sfpExRTab / mdCalUi); first
    launch: both open; written only when the user opens or closes one (a capture "toggle" listener of its own).
  2 Market Context (read only; every value is one the app already computes, for the chart's asset EX.sym):
    - header: the weekly bias tag = Tarun's own weekly plan bias (plans(weekOf(nyToday()))[sym].bias: long / short / wait; none: no tag).
      Bias is never inferred from price.
    - symbol (mdSym, the watchlist's mark), symbol, "cTrader CFD" (as the toolbar's asset button);
    - price and % change = the MARKETS row (mdWlRow: last 15m close; % against the previous trading-day D1 close), same strings;
    - Weekly high / low = the Week tab's week so far (wtLane: Sunday 17:00 New York onward, 15m with its 4H fill), as on the Week tab;
    - Daily high / low and PDH / PDL = the Zones overlay's own days, so the card's PDH / PDL are the PDH / PDL lines the chart draws:
      wlSvg's day finding (17:00 New York roll, Saturday / Sunday skipped, the weekday before) moves unchanged into wlDays(T), called by
      wlSvg and by the card with the last 15m candle; today = the 15m high / low in [D-7h, D+17h), previous day = [PD-7h, PD+17h)
      (wlSvg's rg). Not the D1 file (its day edges are the broker's).
    - Replay (EX.rp): the card shows the market up to the replay candle, as the corner (exCornerHtml) and the Zones overlay do: the 15m
      rows up to EX.rp.t give the price and % (mdWlRow's maths), the replay week so far (wtLane's window; "—" where the 15m file starts
      after that Sunday), the day and the previous day; a "Replay Mon 12-14" tag (the corner's .rptag) says so. Bias tag and profile
      stay the plan's this week (the bias wlSvg draws with).
    - Weekly profile = the workflow's Weekly profile line (mdFlow: Tarun's plan entry wprof); not price-derived.
    - states: prices loading -> "Loading prices…"; no files -> "No cTrader prices for <sym>" (the toolbar note's words); a value with no
      candle -> "—". A 1 s check (as M11's Drawings list) rewrites the card's body in place only when its text changed (live ticks,
      Replay steps).
      WT.lane (the Week tab's per-asset cache of wtLane, keyed by week, data load and 15m length) is not refreshed when a live tick only
      moves the last close; the card then deletes that asset's entry so wtLane rebuilds it from the same data. Harmless: WT.lane is a
      pure memo of wtLane(a,mon), read only through wtLane, which rebuilds a missing entry from DK.data; the Week tab then shows the
      same lane with the newer price.
  3 ICT Everything: the ICT on / off switch (data-exlay="ict", the ICT menu's own switch and handler: EXLAY.ict, sfpExLay, render) and one
    tick per ICTO item (the 15 items of the ICT settings, the menu's labels as titles), each an <input type="checkbox" data-ictk>, plus
    "SD count" (<select data-ictn>): the existing change handler writes the same ICTO object and "sfpIct" storage and redraws the overlay.
    That handler now also calls exIctSync(), which sets every data-ictk box and data-ictn select on the page (toolbar ICT menu, Layers tab,
    this card) from ICTO, so copies shown together never disagree. Range profile today = the chart's range table's "Suggested SD" (ictSvg's
    profile; the table shows only for FX on 30 min and below with ICT and the range table on), read from that table; hidden when it is.
  4 Collapsed strip: the asset and its weekly plan bias written vertically at the foot ("US500 · SHORT", board-Desk-1440-right), long /
    short only (as the watchlist); text, not a control.
CSS: one new <style> block "MARKET DESK M12", every rule rooted at .exw2 .exrpn / .exw2 .exside.exstrip, tokens only; every class M12
adds (mx*) is absent from the base file.
Not changed: stored data and schemas, existing storage keys, LWC 4.1.3, drawing engine and geometry, session rules, ICT / Zones
calculations and SVG (wlSvg's output is byte-identical; only its day finding moved into wlDays), Replay, price scale, opacity, live feed, positions, backup, the left column, the toolbar, the Drawings and Layers tabs, the other tabs.
"""
import sys,hashlib
P='app/market-desk.html'
BASE='7b93f96442cb91cd84e82579cd6df957fdc52a0328ed284f35bdde5eef58e7bc'
raw=open(P,'rb').read(); s=raw.decode('utf-8')
if 'MARKET DESK M12' in s: sys.exit('M12 already applied')
if hashlib.sha256(raw).hexdigest()!=BASE: sys.exit('base SHA mismatch: expected '+BASE+', found '+hashlib.sha256(raw).hexdigest())
def R(a,b,n=1):
    global s
    c=s.count(a)
    if c!=n: sys.exit(f'expected {n} x {a[:100]!r}, found {c}')
    s=s.replace(a,b)

# ---- CSS: its own <style> block after the M11W block (after the M11 block on the M11 base)
CSS='''<style>
/* MARKET DESK M12: Market Context and ICT Everything cards (Context tab) and the strip's weekly bias (board-Desk-1440, spec §5 and §7) */
.exw2 .exrpn details.mxc{flex:none;border:1px solid var(--line);border-radius:8px;background:var(--soft);padding:0}
.exw2 .exrpn .mxc>summary.mxh{display:flex;align-items:center;gap:8px;min-height:40px;padding:0 12px;list-style:none;font-size:14px;font-weight:600;color:var(--ink);cursor:pointer}
.exw2 .exrpn .mxc>summary.mxh::-webkit-details-marker{display:none}
.exw2 .exrpn .mxc>summary.mxh:focus-visible{outline:2px solid var(--acc);outline-offset:-2px;border-radius:8px}
.exw2 .exrpn .mxt{flex:none}
.exw2 .exrpn .mxg{flex:none;font-size:10.5px;font-weight:700;letter-spacing:.04em;text-transform:uppercase;line-height:16px;padding:1px 7px;border-radius:6px;white-space:nowrap}
.exw2 .exrpn .mxg.mxgs{background:var(--loss);color:var(--los)}
.exw2 .exrpn .mxg.mxgl{background:var(--pros);color:var(--pro)}
.exw2 .exrpn .mxg.mxgw{background:var(--line);color:var(--ink2)}
.exw2 .exrpn .mxv{flex:none;display:grid;margin-left:auto;color:var(--mut)}
.exw2 .exrpn .mxc:not([open]) .mxv{transform:rotate(180deg)}
.exw2 .exrpn .mxb{display:flex;flex-direction:column;gap:6px;padding:0 12px 10px}
.exw2 .exrpn .mxs{display:flex;align-items:center;gap:8px;min-width:0}
.exw2 .exrpn .mxs b{font-size:14px;font-weight:700;color:var(--ink)}
.exw2 .exrpn .mxs small{font-size:12px;color:var(--mut)}
.exw2 .exrpn .mxp{display:flex;align-items:baseline;gap:8px;font-variant-numeric:tabular-nums}
.exw2 .exrpn .mxp b{font-size:20px;font-weight:700;letter-spacing:-.01em;color:var(--ink)}
.exw2 .exrpn .mxp span{font-size:13px;font-weight:500;color:var(--ink2)}
.exw2 .exrpn .mxp .up{color:var(--pro)}
.exw2 .exrpn .mxp .dn{color:var(--dn)}
.exw2 .exrpn .mxl{display:flex;flex-direction:column;gap:2px;margin:0}
.exw2 .exrpn .mxl>div{display:flex;align-items:center;justify-content:space-between;gap:10px;min-height:22px}
.exw2 .exrpn .mxl dt{flex:none;font-size:12.5px;color:var(--ink2)}
.exw2 .exrpn .mxl dd{min-width:0;margin:0;font-size:12.5px;font-weight:500;color:var(--ink);text-align:right;font-variant-numeric:tabular-nums}
.exw2 .exrpn .mxn{margin:0;font-size:12px}
.exw2 .exrpn .mxc .mxw{min-height:36px;padding:4px 0;font-size:12.5px}
.exw2 .exrpn .mxc .mxw:hover{background:none}
.exw2 .exrpn .mxc .mxw:focus-visible{outline:2px solid var(--acc);outline-offset:-2px}
.exw2 .exrpn .mxi{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:2px 8px}
.exw2 .exrpn .mxr{position:relative;display:flex;align-items:center;gap:8px;min-width:0;min-height:26px;font-size:12.5px;color:var(--ink);cursor:pointer}
.exw2 .exrpn .mxr input{position:absolute;left:0;top:50%;width:16px;height:16px;margin:-8px 0 0;opacity:0;pointer-events:none}
.exw2 .exrpn .mxm{flex:none;display:grid;place-items:center;width:16px;height:16px;box-sizing:border-box;border-radius:50%;border:1.5px solid color-mix(in srgb,var(--mut) 70%,var(--card));color:var(--page)}
.exw2 .exrpn .mxm svg{display:none}
.exw2 .exrpn .mxr input:checked+.mxm{background:var(--chk);border-color:var(--chk)}
.exw2 .exrpn .mxr input:checked+.mxm svg{display:block}
.exw2 .exrpn .mxr input:not(:checked)~span{color:var(--mut)}
.exw2 .exrpn .mxr input:focus-visible+.mxm{outline:2px solid var(--acc);outline-offset:2px}
.exw2 .exrpn .mxr span{min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.exw2 .exrpn .mxd{display:flex;align-items:center;justify-content:space-between;gap:10px;font-size:12.5px;color:var(--ink2)}
.exw2 .exrpn .mxf{display:flex;align-items:center;justify-content:space-between;gap:10px;padding-top:8px;border-top:1px solid var(--line);font-size:12.5px;color:var(--ink2)}
.exw2 .exrpn .mxf b{font-weight:700;color:var(--warn)}
.exw2 .exside.exstrip .mxsb{flex:none;margin:auto 0 6px;writing-mode:vertical-rl;transform:rotate(180deg);font-size:11px;font-weight:700;letter-spacing:.06em;white-space:nowrap}
.exw2 .exside.exstrip .mxsb.mxss{color:var(--los)}
.exw2 .exside.exstrip .mxsb.mxsl{color:var(--pro)}
@media(max-width:860px){.exw2 .exside.exstrip .mxsb{margin:0 0 0 auto;writing-mode:horizontal-tb;transform:none}}
/* END MARKET DESK M12 */
</style>
</head>'''
R('/* END MARKET DESK M11W */\n</style>\n</head>','/* END MARKET DESK M11W */\n</style>\n'+CSS)

# ---- the Context tab: the two cards above the panel's existing content (built by the same code, unchanged)
R('  else body=ctx;\n','  else body=exCtxCards()+ctx;/* MARKET DESK M12: Market Context and ICT Everything above it */\n')
# ---- the collapsed strip: the weekly bias at its foot
R('  else sd=exRsHtml();','  else sd=exRsHtml().replace("</aside>",exRsBias()+"</aside>");/* MARKET DESK M12: the strip\'s weekly bias */')
# ---- ICT ticks: the existing change handler (same ICTO, same "sfpIct" storage, same redraw) also brings every other copy in line
R('ICTV=JSON.stringify(ICTO);exOverlay(true)});','ICTV=JSON.stringify(ICTO);exOverlay(true);exIctSync()/* MARKET DESK M12 */});')
# ---- the Zones overlay's day finding (wlSvg: 17:00 New York roll, weekends skipped) moved, unchanged, into wlDays, which wlSvg and the
#      Market Context card both call, so the card's day high / low and PDH / PDL are the days the Zones overlay draws (wlSvg's output is
#      byte-identical: test G)
R('function wlSvg(C,bias){','''/* MARKET DESK M12: the Zones overlay's trading day for a candle time T (New York wall clock, seconds): 17:00 roll, Saturday / Sunday
   skipped forward, and the weekday before it; returns their 00:00 as [D, PD]. wlSvg's own lines, moved here unchanged so the Market
   Context card finds the same days */
function wlDays(T){let dl=Math.floor(T/86400);if(T-dl*86400>=17*3600)dl++;while(((dl+4)%7)<1||((dl+4)%7)>5)dl++;
  let pd=dl-1;while(((pd+4)%7)<1||((pd+4)%7)>5)pd--;return[dl*86400,pd*86400]}
function wlSvg(C,bias){''')
R('term=lastT+3*3600;let dl=Math.floor(lastT/86400);if(lastT-dl*86400>=17*3600)dl++;while(((dl+4)%7)<1||((dl+4)%7)>5)dl++;\n  let pd=dl-1;while(((pd+4)%7)<1||((pd+4)%7)>5)pd--;const D=dl*86400,PD=pd*86400;\n',
  'term=lastT+3*3600;const [D,PD]=wlDays(lastT);/* MARKET DESK M12: the day finding, shared with the Market Context card */\n')

JS=r'''setInterval(()=>exDrwLive(false),1000);
/* MARKET DESK M12: Market Context and ICT Everything cards, at the top of the right panel's Context tab (F0 §5 M12; board-Desk-1440).
   Market Context is read only and shows only what the app already computes for the chart's asset: price and % change = the MARKETS row
   (mdWlRow); weekly high / low = the Week tab's week so far (wtLane); daily high / low and PDH / PDL = the 15m candles of the Zones
   overlay's trading day and the weekday before it (wlDays + wlSvg's rg), so they are the PDH / PDL lines the chart draws; in Replay, all of
   it up to the replay candle; weekly profile = the workflow's line (mdFlow, Tarun's plan); the bias tag = Tarun's weekly plan bias, never
   inferred from price. ICT Everything: the ICT menu's on / off switch and one tick per ICTO item
   (data-ictk / data-ictn: the existing change handler, same ICTO and "sfpIct"); exIctSync keeps every copy ticked alike; the range profile
   is the chart's range table's "Suggested SD", read from that table. */
const EXIC=[["cbdr","CBDR box","CBDR box"],["asia","ASIA box","ASIA box"],["flout","FLOUT box","FLOUT box"],["sd","SD lines","SD lines"],["wo","Weekly open","Weekly open"],["mo","Monthly open","Monthly open"],
  ["dow","Day of week","Day of week"],["tbl","Range table","Range table (FX)"],["nyopp","08:30 open","08:30 opening price"],["eopp","09:30 open","09:30 opening price"],["aftpp","13:30 open","13:30 opening price"],
  ["fill","Session fill","Session highlighting"],["asia2","Asia 20–00","Asia session 20:00–00:00"],["lop","London 03:00","London open 03:00 line"],["eop","Equities 09:30","Equities 09:30 line"]];
const exMcF=(v,dec)=>v==null||!isFinite(v)?"—":v.toLocaleString("en-US",{minimumFractionDigits:dec,maximumFractionDigits:dec});
const mxChev=()=>'<span class="mxv">'+exI('<path d="M4 10l4-4 4 4"/>',14)+'</span>';
/* the high / low of the rows [t,o,h,l,c] with x <= t < y: wlSvg's rg, on the 15m rows */
function exMcRg(m,x,y){let hi=-Infinity,lo=Infinity,n=0;for(const k of m){if(k[0]<x||k[0]>=y)continue;n++;if(k[2]>hi)hi=k[2];if(k[3]<lo)lo=k[3]}return n?[hi,lo]:null}
/* Replay: mdWlRow's price and % strings for the replay candle (its close against the D1 close before its New York trading day) */
function exMcPx(L,d,dec){const p=L[4],bk=Math.floor((L[0]+25200)/86400)*86400;let pv=null,c=null;for(let i=d.length-1;i>=0;i--)if(d[i][0]<bk){pv=d[i][4];break}if(pv)c=(p-pv)/pv*100;
  const ok=c!=null&&isFinite(c);return{ps:exMcF(p,dec),cs:ok?(c<0?"−":"+")+Math.abs(c).toFixed(2)+"%":"",cc:ok?c<0?"dn":"up":""}}
function exMcVals(a){const wk=weekOf(nyToday()),P=plans(wk),D=DK.data[a],dec=D&&D.dec!=null?D.dec:2,b=(P[a]||{}).bias,rp=EX.rp&&a===EX.sym?EX.rp.t:null;
  const o={a,wk,r:mdWlRow(a,P),dec,rp:rp!=null?exDayOf(rp):"",bias:b==="long"||b==="short"||b==="wait"?b:"",prof:mdFlow(a)[1].sub,st:D?"ok":EXD[a]===false?"none":"load",wh:null,wl:null,dh:null,dl:null,ph:null,pl:null};
  const m=D&&D.m15?rp!=null?D.m15.filter(x=>x[0]<=rp):D.m15:null,L=m&&m.length?m[m.length-1]:null;if(!L)return o;/* Replay: the candles up to the replay candle, as exCornerHtml */
  if(rp==null){const c=WT.lane[a];if(c&&c.px!==L[4])delete WT.lane[a];/* a live tick moved the price: the Week tab's cached lane is dropped and rebuilt by wtLane */
    const w=wtLane(a,wk);if(w&&!w.empty){o.wh=w.hi;o.wl=w.lo}}
  else{o.r=exMcPx(L,D.d1||[],dec);const ws=dt(add(weekOf(o.rp),-1)).getTime()/1000+17*3600;/* the replay week so far: wtLane's window, "—" where the 15m file starts later */
    if(D.m15[0][0]<=ws+3600){const w=exMcRg(m,ws,ws+(5*1440)*60);if(w){o.wh=w[0];o.wl=w[1]}}}
  const [T,PT]=wlDays(L[0]),t=exMcRg(m,T-25200,T+61200),p=exMcRg(m,PT-25200,PT+61200);/* the Zones overlay's day and previous day (wlSvg: rg(PD-7h, PD+17h)) */
  if(t){o.dh=t[0];o.dl=t[1]}if(p){o.ph=p[0];o.pl=p[1]}return o}
const exMcRows=o=>[["Weekly high",exMcF(o.wh,o.dec),"This week so far, from Sunday 17:00 New York (as on the Week tab; in Replay, up to the replay candle)"],["Weekly low",exMcF(o.wl,o.dec),"This week so far, from Sunday 17:00 New York (as on the Week tab; in Replay, up to the replay candle)"],
  ["Daily high",exMcF(o.dh,o.dec),"This trading day from 17:00 New York, on the 15m candles (the day the Zones overlay uses)"],["Daily low",exMcF(o.dl,o.dec),"This trading day from 17:00 New York, on the 15m candles (the day the Zones overlay uses)"],
  ["PDH",exMcF(o.ph,o.dec),"Previous day high: the weekday before, 17:00 to 17:00 New York, on the 15m candles (the Zones overlay's PDH)"],["PDL",exMcF(o.pl,o.dec),"Previous day low: the weekday before, 17:00 to 17:00 New York, on the 15m candles (the Zones overlay's PDL)"]];
function exMcBody(a){const o=exMcVals(a),row=(k,v,t)=>'<div'+(t?' title="'+esc(t)+'"':"")+'><dt>'+esc(k)+'</dt><dd>'+esc(v)+'</dd></div>';
  const top='<div class="mxs">'+mdSym(a,22,"var(--soft)")+'<b>'+esc(a)+'</b><small>cTrader CFD</small>'+(o.rp?'<em class="rptag" title="The card shows the market up to the replay candle">Replay '+DN3(o.rp)+" "+o.rp.slice(5)+'</em>':"")+'</div>',pf=row("Weekly profile",o.prof,"Your weekly plan (Week tab), as in the workflow");
  if(o.st!=="ok")return top+'<p class="m mxn">'+(o.st==="none"?"No cTrader prices for "+esc(a):"Loading prices…")+'</p><dl class="mxl">'+pf+'</dl>';
  return top+'<div class="mxp" title="Last 15m close · change against the previous trading-day close (as in MARKETS; in Replay, the replay candle)"><b>'+esc(o.r.ps)+'</b>'+(o.r.cs?'<span class="'+o.r.cc+'">'+esc(o.r.cs)+'</span>':"")+'</div>'+
    '<dl class="mxl">'+exMcRows(o).map(x=>row(x[0],x[1],x[2])).join("")+pf+'</dl>'}
let EXMB="",EXMP="";
/* the two cards' open / closed state, remembered across launches (spec §5 "state remembered"): one UI-only key, "sfpExCards" =
   {"mc":true|false,"ict":true|false}, as sfpExRTab / mdCalUi; first launch: both open */
let EXCS={};try{const j=JSON.parse(localStorage.getItem("sfpExCards")||"{}");if(j&&typeof j==="object")EXCS=j}catch(e){}
document.addEventListener("toggle",e=>{const t=e.target,k=t&&t.classList&&t.classList.contains("mxc")?t.dataset.exsec:"";if(k!=="mc"&&k!=="ict"||(EXCS[k]!==false)===t.open)return;/* only a real change is written */
  EXCS[k]=t.open;try{localStorage.setItem("sfpExCards",JSON.stringify({mc:EXCS.mc!==false,ict:EXCS.ict!==false}))}catch(x){}},true);
function exMcHtml(){const a=EX.sym,b=(plans(weekOf(nyToday()))[a]||{}).bias,op=EXCS.mc!==false;EXMB=exMcBody(a);
  const tag=b==="long"||b==="short"||b==="wait"?'<span class="mxg '+(b==="short"?"mxgs":b==="long"?"mxgl":"mxgw")+'" title="Your weekly bias for '+esc(a)+' (Week tab)">'+(b==="short"?"↓ ":b==="long"?"↑ ":"")+'Weekly '+b+'</span>':"";
  return'<details class="mxc" data-exsec="mc"'+(op?" open":"")+'><summary class="mxh"><span class="mxt">Market Context</span>'+tag+mxChev()+'</summary><div class="mxb" id="mxMcB">'+EXMB+'</div></details>'}
/* the range table's "Suggested SD" (ictSvg's range profile), as the chart shows it; "" while the table is hidden */
function exIcProf(){const t=EX.box&&EX.box.querySelector(".extbl");if(!t||t.hidden)return"";for(const r of t.children){const k=r.firstElementChild,v=r.querySelector("b");if(k&&v&&k.textContent==="Suggested SD")return v.textContent}return""}
function exIcHtml(){const op=EXCS.ict!==false,on=!!EXLAY.ict,pr=exIcProf();EXMP=pr;
  return'<details class="mxc" data-exsec="ict"'+(op?" open":"")+'><summary class="mxh"><span class="mxt">ICT Everything</span>'+mxChev()+'</summary><div class="mxb">'+
    '<button type="button" class="exlr mxw" role="switch" aria-checked="'+on+'" data-exlay="ict"><span>Show on the chart'+(EX_TF[EX.tf][1]>1860?'<small>Shown on 30 min and below</small>':"")+'</span><i class="sw" aria-hidden="true"></i></button>'+
    '<div class="mxi" role="group" aria-label="ICT Everything items">'+EXIC.map(([k,l,t])=>'<label class="mxr" title="'+esc(t)+'"><input type="checkbox" data-ictk="'+k+'"'+(ICTO[k]?" checked":"")+'><i class="mxm" aria-hidden="true">'+mdLi("check",10,2.6)+'</i><span>'+esc(l)+'</span></label>').join("")+'</div>'+
    '<label class="mxd">SD count <select data-ictn>'+[1,2,3,4].map(n=>'<option'+(ICTO.sdn===n?" selected":"")+'>'+n+'</option>').join("")+'</select></label>'+
    '<div class="mxf" id="mxIcP" title="The range table’s Suggested SD (FX, 30 min and below)"'+(pr?"":" hidden")+'><span>Range profile today</span><b>'+esc(pr)+'</b></div></div></details>'}
const exCtxCards=()=>{queueMicrotask(exIcObs);return exMcHtml()+exIcHtml()};
function exRsBias(){const b=(plans(weekOf(nyToday()))[EX.sym]||{}).bias;if(b!=="long"&&b!=="short")return"";
  return'<span class="mxsb '+(b==="short"?"mxss":"mxsl")+'" title="Your weekly bias for '+esc(EX.sym)+' (Week tab)">'+esc(EX.sym)+' · '+b.toUpperCase()+'</span>'}
/* every ICT tick and SD count on the page (toolbar ICT menu, Layers tab, this card) from the one ICTO, after a change in any of them */
function exIctSync(){document.querySelectorAll("#main [data-ictk]").forEach(c=>{const v=!!ICTO[c.dataset.ictk];if(c.checked!==v)c.checked=v});
  document.querySelectorAll("#main [data-ictn]").forEach(x=>{const v=String(ICTO.sdn);if(x.value!==v)x.value=v});exCtxLive()}
/* live prices and the range table: the cards' values rewritten in place, only when their text changed (1 s, as the Drawings list) */
function exCtxLive(){if(S.view!=="exec"||document.hidden)return;const b=document.getElementById("mxMcB");if(b){const h=exMcBody(EX.sym);if(h!==EXMB){EXMB=h;b.innerHTML=h}}
  exIcPLive();exIcObs()}
function exIcPLive(){const p=document.getElementById("mxIcP");if(p){const v=exIcProf();if(v!==EXMP){EXMP=v;p.querySelector("b").textContent=v;p.hidden=!v}}}
/* the range profile follows the chart's range table at once: one observer on the chart's own .extbl (the box is kept across renders) */
let EXTO=null;
function exIcObs(){const t=EX.box&&EX.box.querySelector(".extbl");if(!t||t===EXTO||!window.MutationObserver)return;EXTO=t;
  new MutationObserver(exIcPLive).observe(t,{childList:true,subtree:true,characterData:true,attributes:true,attributeFilter:["hidden"]})}
setInterval(exCtxLive,1000);
'''
R('setInterval(()=>exDrwLive(false),1000);\n',JS)

for bad in ['body=exCtxCards()+ctx']:
    if s.count(bad)!=1: sys.exit('check: '+bad)
out=s.encode('utf-8'); open(P,'wb').write(out)
print('M12 applied:',hashlib.sha256(out).hexdigest())

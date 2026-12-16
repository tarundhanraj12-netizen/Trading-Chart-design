"""M9 (F3): the MARKETS watchlist, expanded (left card) and collapsed (56 px strip), as on board-Desk-1440 / board-U11-left (gen2.py).
Applies to app/market-desk.html only (refuses to run twice). Base: M8 (c92f8c77).
What changes (Chart tab, view "exec", left column only):
  - sideHtml(): a MARKETS section at the top of the left card (header "MARKETS", one row per assets() entry: flag badge, symbol,
    Tarun's weekly bias mark, last price, % change). The calendar fold and footer stay below until M10.
  - exLStrip(): the collapsed strip gains the MARKETS block (32 px rows, flag + short code 9.5 px, bias mark, native tooltip).
  - every row is a button with data-exsym: the same delegated handler as the M7 asset list (no new click code).
  - bias = (plans(weekOf(nyToday()))[a]||{}).bias, exactly the value execHtml / the asset list use; long = up mark, short = down mark,
    wait / empty = no mark. Never derived from price.
  - price = last close of the cached 15m series, % change = that price against the previous trading-day close in the cached D1 series
    (day buckets as lvMerge: floor((t+25200)/86400)); both read DK.data[a] only (live candles reach it through lvMerge). the card itself loads
    nothing (see the background fill below): an asset that has no cached data shows a neutral "—".
  - flag art = the board's FL SVG set (copied from design/mockup); unknown (custom) assets get a neutral code badge.
  - a 1.5 s timer refreshes the visible price / % text in place (no render()), so live ticks and background-loaded assets show up.
  - (T-17) the same timer fills the watchlist in the background: once the current chart has painted and its data is cached, it loads the uncached
    assets one at a time with the EXISTING loader dkLoadData (5 CSV reads per asset, same cache DK.data), in idle time, never while the current
    asset loads, no render(); an asset without files is remembered and keeps its dash.
  - NOTE: the script needs design/mockup/build.py and design/mockup/gen2.py (flag SVGs) at build time; both are committed.
Not changed: chart engine, overlays, drawings, plans / bias logic, session rules, other tabs, stored data. The "+" button of the board is NOT drawn:
  no add-asset action exists on the Chart tab (it lives on the Week tab), so it would be a dead control.
"""
import sys,hashlib,json
P='app/market-desk.html'; s=open(P).read()
if 'MARKET DESK M9' in s: sys.exit('M9 already applied')
if 'MARKET DESK M8' not in s: sys.exit('M8 must be applied first')
def R(a,b,n=1):
    global s
    c=s.count(a)
    if c!=n: sys.exit(f'expected {n} x {a[:80]!r}, found {c}')
    s=s.replace(a,b)

# ---- flag art from the mockup sources (same SVGs as the boards)
src=open('design/mockup/build.py').read().split("src=open(sys.argv[1])")[0]
ns={};exec(src,ns);FL=dict(ns['FL'])
for l in open('design/mockup/gen2.py').read().split('\n'):
    if l.startswith("FL['"): exec(l,{'FL':FL})
need=['US','EU','GB','JP','AU','OIL','AU_F','CH','CA','NZ','DXY']
for k in need:
    if k not in FL: sys.exit('missing flag '+k)
FLJ=json.dumps({k:FL[k] for k in need},separators=(',',':'),ensure_ascii=False)

# ---- 1. JS: data + markup (before the left strip builder)
JS=r'''/* MARKET DESK M9: MARKETS watchlist (left card + collapsed strip). The card reads DK.data / plans() only; mdWlFill below loads uncached assets in the background via dkLoadData. */
const MDFL=__FL__;
const MDAS={US500:["US"],US100:["US"],US30:["US"],XAUUSD:["AU"],USOIL:["OIL"],DXY:["DXY"],EURUSD:["EU","US"],GBPUSD:["GB","US"],USDJPY:["US","JP"],AUDUSD:["AU_F","US"],USDCHF:["US","CH"],USDCAD:["US","CA"],NZDUSD:["NZ","US"]};
const MDIX={US500:"500",US100:"100",US30:"30"};
const mdFlag=(c,px)=>'<span class="mkf" style="width:'+px+'px;height:'+px+'px"><svg width="'+px+'" height="'+px+'" viewBox="0 0 20 20" aria-hidden="true">'+MDFL[c]+'</svg></span>';
function mdSym(a,px,ring){const p=MDAS[a],w=px+4;
  if(!p){const t=a.replace(/^USD/,"").slice(0,3);return'<span class="mkbg" aria-hidden="true" style="width:'+px+'px;height:'+px+'px;font-size:'+Math.max(7,Math.round(px*.44))+'px">'+esc(t.slice(0,2))+'</span>'}
  if(p.length===1){const b=MDIX[a]?'<span class="mkix" style="min-width:'+Math.round(px*.62)+'px;height:'+Math.round(px*.5)+'px;font:700 '+Math.max(7,Math.round(px*.32))+'px/'+Math.round(px*.5)+'px Inter,system-ui,sans-serif;box-shadow:0 0 0 1.5px '+ring+'">'+MDIX[a]+'</span>':"";
    return'<span class="mks" aria-hidden="true" style="width:'+w+'px;height:'+px+'px"><span style="position:absolute;left:0;top:0">'+mdFlag(p[0],px)+'</span>'+b+'</span>'}
  return'<span class="mks" aria-hidden="true" style="width:'+w+'px;height:'+px+'px"><span style="position:absolute;left:0;top:0">'+mdFlag(p[0],Math.round(px*.86))+'</span><span class="mks2" style="box-shadow:0 0 0 1.5px '+ring+'">'+mdFlag(p[1],Math.round(px*.68))+'</span></span>'}
const mdCode=a=>a==="US500"?"500":a==="US100"?"100":a==="US30"?"US30":a==="XAUUSD"?"XAU":a==="USOIL"?"OIL":/^USD[A-Z]{3}$/.test(a)?a.slice(3):a.slice(0,3);
/* one row of data: price = last cached 15m close; change = against the previous trading-day close in the cached D1 series; bias = the weekly plan */
function mdWlRow(a,P){const D=DK.data[a],m=D&&D.m15,d=D&&D.d1,dec=D&&D.dec!=null?D.dec:2;let p=null,c=null;
  if(m&&m.length){const L=m[m.length-1];p=L[4];if(d&&d.length){const bk=Math.floor((L[0]+25200)/86400)*86400;let pv=null;for(let i=d.length-1;i>=0;i--)if(d[i][0]<bk){pv=d[i][4];break}if(pv)c=(p-pv)/pv*100}}
  const b=(P[a]||{}).bias,bias=b==="long"||b==="short"?b:"";
  const ps=p==null||!isFinite(p)?"—":p.toLocaleString("en-US",{minimumFractionDigits:dec,maximumFractionDigits:dec}),
    cs=c==null||!isFinite(c)?"":(c<0?"−":"+")+Math.abs(c).toFixed(2)+"%";
  return{a,p,c,bias,ps,cs,cc:c==null||!isFinite(c)?"":c<0?"dn":"up",tip:a+"  "+ps+(cs?"  "+cs:"")+(bias?" · weekly "+bias:"")}}
const mdWlAll=()=>{const P=plans(weekOf(nyToday()));return assets().map(a=>mdWlRow(a,P))};
const mdBias=(r,strip)=>r.bias?'<i class="mkb '+(r.bias==="short"?"sh":"lg")+(strip?" st":"")+'" aria-hidden="true">'+(r.bias==="short"?"▼":"▲")+'</i>':"";
function mdWlCard(){const L=mdWlAll();
  return'<section class="mkc" aria-label="Markets"><div class="mkh"><span>MARKETS</span></div><div class="mkl">'+L.map(r=>{const on=r.a===EX.sym;
    return'<button type="button" class="mkr'+(on?" on":"")+'" data-exsym="'+esc(r.a)+'" data-mk="'+esc(r.a)+'" title="'+esc(r.tip)+'" aria-label="'+esc(r.tip)+'"'+(on?' aria-current="true"':"")+'>'+mdSym(r.a,16,on?"var(--sel)":"var(--card)")+
      '<span class="mkn">'+esc(r.a)+mdBias(r)+'</span><span class="mkp'+(r.p==null?" na":"")+'">'+esc(r.ps)+'</span><span class="mkq '+r.cc+'">'+esc(r.cs)+'</span></button>'}).join("")+'</div><div class="mkd"></div></section>'}
function mdWlStrip(){const L=mdWlAll();
  return'<span class="lslab">MARKETS</span><div class="lsmk" role="group" aria-label="Markets">'+L.map(r=>{const on=r.a===EX.sym;
    return'<button type="button" class="lsm'+(on?" on":"")+'" data-exsym="'+esc(r.a)+'" data-mk="'+esc(r.a)+'" title="'+esc(r.tip)+'" aria-label="'+esc(r.tip)+'"'+(on?' aria-current="true"':"")+'>'+(MDIX[r.a]?mdFlag("US",16):mdSym(r.a,16,on?"var(--sel)":"var(--card)"))+'<span class="lsc">'+esc(mdCode(r.a))+'</span>'+mdBias(r,true)+'</button>'}).join("")+'</div>'}
/* live ticks reach DK.data through lvMerge: refresh the visible numbers in place (text only, no render(), no file reads) */
function mdWlLive(){if(S.view!=="exec")return;const els=document.querySelectorAll("#side [data-mk]");if(!els.length)return;const P=plans(weekOf(nyToday())),M={};
  els.forEach(e=>{const a=e.getAttribute("data-mk"),r=M[a]||(M[a]=mdWlRow(a,P)),p=e.querySelector(".mkp"),q=e.querySelector(".mkq");
    if(p){if(p.textContent!==r.ps)p.textContent=r.ps;p.classList.toggle("na",r.p==null)}if(q){if(q.textContent!==r.cs)q.textContent=r.cs;const c="mkq "+r.cc;if(q.className!==c)q.className=c}
    if(e.getAttribute("title")!==r.tip){e.setAttribute("title",r.tip);e.setAttribute("aria-label",r.tip)}})}
/* background fill (T-17): after the first chart paint, load the not-yet-cached watchlist assets ONE at a time with the existing loader dkLoadData
   (same files / same cache DK.data as exData; no render, the in-place refresh above shows the numbers). Idle-time, staggered by the 1.5 s timer;
   never while the current asset is loading or has no bars yet; an asset with no files is remembered (MDWF) and keeps its dash. */
const MDWF={};let mdWlBusy=false;
function mdWlFill(){if(mdWlBusy||S.view!=="exec"||!(desk&&desk.fs)||document.hidden)return;
  if(!EX.chart||!EX.bars||!EX.bars.length||EXL[EX.sym]||!DK.data[EX.sym]||EX.rp)return;
  const a=assets().find(x=>!DK.data[x]&&!MDWF[x]&&!EXL[x]);if(!a)return;mdWlBusy=true;
  const go=()=>{if(S.view!=="exec"||!EX.chart||EXL[EX.sym]||EXL[a]){mdWlBusy=false;return}
    dkLoadData(a).catch(()=>{MDWF[a]=1}).then(()=>{mdWlBusy=false;mdWlLive()})};
  if(window.requestIdleCallback)requestIdleCallback(go,{timeout:3000});else setTimeout(go,50)}
setInterval(()=>{mdWlLive();mdWlFill()},1500);
'''.replace('__FL__',FLJ)
R('function exLStrip(){',JS+'function exLStrip(){')

# ---- 2. collapsed strip: MARKETS between the expand button and the filler (calendar / backup stay)
R('''title="Expand the left panel">'+exIp("lx")+'</button><span class="lfill"></span>''','''title="Expand the left panel">'+exIp("lx")+'</button>'+mdWlStrip()+'<span class="lfill"></span>''')

# ---- 3. expanded left card: MARKETS above the calendar fold
R('''+(S.view==="exec"?'<details class="sidecal"''','''+(S.view==="exec"?mdWlCard():"")+(S.view==="exec"?'<details class="sidecal"''')

# ---- 4. CSS (board gen2.py: section header 11/600 +.06em text.3, rows 28 px, grid auto/1fr/54/40, radius 7, selected = select.row + 2 px accent bar;
#         strip rows 32 px, code 9.5 px/600, short mark #FF5C66)
CSS=r'''
/* ---------- MARKET DESK M9: MARKETS watchlist (board-Desk-1440, board-U11-left) ---------- */
.side:has(.mkc){overflow-x:hidden;overflow-y:auto}
.mkc{flex:none}
.mkh{box-sizing:content-box;display:flex;align-items:center;min-height:24px;padding:14px 12px 8px}
.mkh span{font-size:11px;font-weight:600;letter-spacing:.06em;color:var(--mut)}
.mkl{display:flex;flex-direction:column;padding:0 6px}
.mkr{position:relative;box-sizing:border-box;display:grid;grid-template-columns:auto minmax(0,1fr) 54px 40px;align-items:center;gap:4px;height:28px;padding:0 5px;margin:0;border:0;border-radius:7px;background:transparent;color:var(--ink);text-align:left;cursor:pointer;font:inherit;font-size:12.5px;font-variant-numeric:tabular-nums}
.mkr:hover{background:color-mix(in srgb,#fff 4%,transparent)}.mkr.on{background:var(--sel)}.mkr.on:hover{background:color-mix(in srgb,#fff 4%,var(--sel))}
.mkr.on::before,.lsm.on::before{content:"";position:absolute;left:0;top:6px;bottom:6px;width:2px;border-radius:2px;background:var(--acc)}
.lsm.on::before{top:5px;bottom:5px}
.mkr:focus-visible,.lsm:focus-visible{outline:2px solid var(--acc);outline-offset:-2px}
.mkn{display:flex;align-items:center;gap:4px;min-width:0;font-weight:600;font-size:12px;white-space:nowrap}
.mkp{color:var(--ink2);font-weight:400;font-size:12px;text-align:right;white-space:nowrap}.mkr.on .mkp{color:var(--ink)}.mkp.na{color:var(--mut)}
.mkq{text-align:right;font-weight:500;font-size:11px;letter-spacing:-.01em;white-space:nowrap}.mkq.up{color:var(--pro)}.mkq.dn{color:var(--dn)}
.mkb{font-style:normal;font-size:7.5px;line-height:1}.mkb.sh{color:var(--dn)}.mkb.lg{color:var(--pro)}
.mkb.st{position:absolute;right:2px;top:2px;font-size:8.5px}.mkb.st.sh{color:var(--los)}
.mks{position:relative;display:block;flex:none}.mks2{position:absolute;right:0;bottom:-1px;border-radius:50%}
.mkf{display:block;flex:none;border-radius:50%;overflow:hidden;box-shadow:inset 0 0 0 1px rgba(255,255,255,.08)}.mkf svg{display:block}
.mkix{position:absolute;right:-3px;bottom:-3px;padding:0 2px;box-sizing:border-box;border-radius:4px;background:#1E2A44;color:#CFE0FF;text-align:center}
.mkbg{display:grid;place-items:center;flex:none;border-radius:50%;background:var(--soft);color:var(--ink2);font-weight:700;box-shadow:inset 0 0 0 1px var(--line2)}
.mkd{margin:10px 12px 0;border-top:1px solid var(--line)}
.lstrip .lslab{flex:none;height:12px;line-height:12px;margin:7px 0 2px;font-size:9px;font-weight:700;letter-spacing:.08em;color:var(--mut)}
.lsmk{flex:0 1 auto;min-height:0;width:100%;display:flex;flex-direction:column;align-items:center;gap:2px;overflow-x:hidden;overflow-y:auto;scrollbar-width:none}.lsmk::-webkit-scrollbar{display:none}
.lsm{position:relative;flex:none;width:44px;height:32px;box-sizing:border-box;padding:0;border:0;border-radius:7px;background:transparent;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:1px;cursor:pointer;font:inherit}
.lsm:hover{background:color-mix(in srgb,#fff 4%,transparent)}.lsm.on{background:var(--sel)}.lsm.on:hover{background:color-mix(in srgb,#fff 4%,var(--sel))}
.lsc{font-size:9.5px;line-height:12px;height:12px;font-weight:600;color:var(--ink2);letter-spacing:.01em;white-space:nowrap}.lsm.on .lsc{color:var(--ink)}
'''
R('</style>\n','/* MARKET DESK M9 */'+CSS+'</style>\n')
open(P,'w').write(s)
print('M9 applied; sha256',hashlib.sha256(s.encode()).hexdigest())

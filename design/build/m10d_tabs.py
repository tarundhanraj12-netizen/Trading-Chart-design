"""M10d (T-23): remove the Chart desk and Charts tabs; the Chart tab's axis text in the dimmer grey; desk-only workflow rows open Review.
Tarun, 16 Dec (Claude Duet): "remove the chart desk tab , it is useless and ugly"; "Also remove the charts tab , the one which comes after week tab
(not the chart)"; the Chart tab's axis labels looked white, so they take the dimmer grey he picked for the Charts tab (T-22); "Open Review".
Applies to app/market-desk.html only. Base: M10c c15f984 (c6686b38...). Asserts the base SHA, refuses to run twice, every replacement is
exact-count and the one removed JS block is checked by its SHA-256; any miss stops the script. Prints the result SHA.

What changes:
  1 Reach: the top bar (MD_TABS) loses "Charts" (view charts) and "Chart desk" (view desk); their two icons go. Every other way in goes too:
    the Week tab's and the Journal's 4H / 1H / 15m buttons (data-godesk) now open the Chart tab on that asset and timeframe (data-goex, the
    same EX.sym / EX.tf / sfpExSym / sfpExTf the Chart tab's own buttons use); the Review tab's per-trade "Chart desk" button goes (its
    "Execution" button, to the Chart tab, stays); a double-click on a position on the Chart tab no longer jumps to the desk (it stays selected
    where it is); the Charts tab's asset buttons (data-chsym) go with the tab.
  2 Saved view: sfpView "desk" or "charts" opens the Chart tab (exec), the tab both were charts of. The saved value is not rewritten.
  3 render(): no desk or charts branch (the #dk section stays in the page, hidden, because the kept desk code refers to it); mdFeed()
    counts only the Chart tab as a chart tab.
  4 Charts tab code removed: CH_PACK, CH, the sfpChSym read, chRows, chHtml, chBuild, chMount, chSet, chVal, chLiveDraw, chTag, and its
    calls in lvTick(). chRes() stays: the Chart tab builds its W and M candles with it. sfpChSym stays in storage, unread.
    Its CSS goes where only the Charts tab used it: the "Charts (14 Dec 2026)" rules and M2W's "Charts" rules. Selector lists shared with
    the Week / Calendar rules (.wk2 .btn,.ec .btn,.chw .btn and the 1800 px .wk2 h2,.chw .chct b) are left whole.
  5 Chart desk code kept, unreachable: DK, DK.pos, dkSubscribe, dkLoadData, dkPut / dkSnap / dkUndo / dkKeepRes, deskTrades(), the live
    feed and backup are shared with the Chart tab, Week, Journal, Review and Insights; the desk's own UI functions (dkBuild, dkShow, dkUi,
    dkClick, dkKey ...) are left in place because they are woven through the shared position code. Nothing calls dkShow() any more.
  6 Chart tab axis: exMount() creates the chart with layout.textColor = MC("--ink2") (#BBC4CE) instead of MC("--ink-chart") (#D1D4DC).
    Only that option: drawings, overlays, legend, ICT / Zones, the u4() ink and everything stored keep --ink-chart.
  7 Workflow (M10 left column): when this week's trades for the asset are all Chart-desk positions (deskTrades(), none in the Journal's
    list), the Execution and Review rows (and their strip circles) open the Review tab on this week (data-mdgo="review"); Review has no
    asset filter, so only the week is set and its mistake filter is cleared. Every other row, and these rows otherwise, still open the Journal.
  8 Copy that sent you to the Chart desk: the Chart tab's position-deleted toast, Review's and Insights' empty-state lines.
  9 Review fixes (16 Dec): (a) the Chart desk's dkLoad() stored each of a symbol's positions' result (dkKeepRes) after loading its candles;
    the Chart tab now does the same pass (exKeepRes, from exSetData(), so after exMount's load, its 60 s refresh and the refresh button),
    once per load of a symbol's candles and again when that symbol's position count changes. Same function, same stored res format, so a
    position saved without res reaches deskTrades() (Week, Journal, Review, Insights, workflow) as it did after opening the desk.
    (b) One Chart-tab asset switch (exSetSym: stop replay, clear replay pick, fib and drawing selection, clear the series, autoscale on,
    S.exAs off, save sfpExSym) and one timeframe switch (exSetTf), used by the Chart tab's own data-exsym / data-extf buttons (same effect
    as before) and by the Week / Journal 4H / 1H / 15m buttons (data-goex), which before this only set EX.sym / EX.tf.
 10 M10c follow-ups (Calendar only): the "Copied from your Mac" sync note in 24-hour time (hourCycle h23, as the app's other clocks);
    elBadge's fallback text has no font-size="8" (it takes the Calendar's .ec .wt-bdgt size, as wtBadge's does); an earnings row with no
    company name has the event cell's title "TICKER earnings" (the visible text's fallback), not " (TICKER) earnings".
Not changed: stored data and schemas, every storage key's meaning, LWC 4.1.3, drawings, session rules, ICT, Zones, Replay, price scale,
the live feed, positions, the Week / Calendar / Studies / Journal / Review / Insights tabs except the buttons above.
"""
import sys,hashlib
P='app/market-desk.html'
BASE='c6686b38d3dabe501bc969dafcc9b81e72529aff00a881a5d12f4167b08ab848'
raw=open(P,'rb').read(); s=raw.decode('utf-8')
if 'MARKET DESK M10d' in s: sys.exit('M10d already applied')
if hashlib.sha256(raw).hexdigest()!=BASE: sys.exit('base SHA mismatch: expected '+BASE+', found '+hashlib.sha256(raw).hexdigest())
def R(a,b,n=1):
    global s
    c=s.count(a)
    if c!=n: sys.exit(f'expected {n} x {a[:100]!r}, found {c}')
    s=s.replace(a,b)
def CUT(a,b,sha,new):
    """replace the text from anchor a up to anchor b (b not included), checked by its SHA-256"""
    global s
    if s.count(a)!=1 or s.count(b)!=1: sys.exit('anchor count: %d %d for %r'%(s.count(a),s.count(b),a[:60]))
    i=s.index(a);j=s.index(b)
    if j<=i: sys.exit('anchors out of order: '+a[:60])
    h=hashlib.sha256(s[i:j].encode('utf-8')).hexdigest()
    if h!=sha: sys.exit('removed block changed: '+a[:60]+' '+h)
    s=s[:i]+new+s[j:]

# ---- 1. the saved view: desk / charts open the Chart tab
R('if(v==="plan"||v==="charts"||v==="week"||v==="insights"||v==="desk"||v==="cal"||v==="exec"||v==="study"||v==="review")S.view=v}catch(e){}',
  'if(v==="plan"||v==="week"||v==="insights"||v==="cal"||v==="exec"||v==="study"||v==="review")S.view=v;else if(v==="desk"||v==="charts")S.view="exec"/* MARKET DESK M10d: the removed Chart desk / Charts tabs open the Chart tab */}catch(e){}')

# ---- 2. top bar: 7 tabs; the two icons go
R('const MD_TABS=[["plan","week","Week"],["charts","charts","Charts"],["cal","calendar","Calendar"],["study","studies","Studies"],["exec","chart","Chart"],["desk","desk","Chart desk"],["week","journal","Journal"],["review","review","Review"],["insights","insights","Insights"]];',
  'const MD_TABS=[["plan","week","Week"],["cal","calendar","Calendar"],["study","studies","Studies"],["exec","chart","Chart"],["week","journal","Journal"],["review","review","Review"],["insights","insights","Insights"]];')
R('\n charts:\'<rect x="2.5" y="2.5" width="4.5" height="4.5" rx="1"/><rect x="9" y="2.5" width="4.5" height="4.5" rx="1"/><rect x="2.5" y="9" width="4.5" height="4.5" rx="1"/><rect x="9" y="9" width="4.5" height="4.5" rx="1"/>\',\n','\n')
R('\n desk:\'<rect x="1.8" y="2.5" width="12.4" height="8.5" rx="1.3"/><path d="M6 14h4M8 11v3M4.3 8.6l2.3-2.4 1.9 1.4 3.2-3.2"/>\',\n','\n')

# ---- 3. render(): no desk / charts branch
R('  const dkOn=S.view==="desk",stOn=S.view==="study";main.hidden=dkOn||stOn;dkEl.hidden=!dkOn;$("studyEl").hidden=!stOn;if(stOn)studyMount();if(DK.ai==null){try{DK.ai=!!localStorage.getItem("sfpDeskAi")}catch(x){DK.ai=false}}shell.classList.toggle("dkwide",(dkOn&&!DK.ai)||S.view==="exec"||S.view==="plan"||S.view==="charts"||stOn);\n'
  '  main.innerHTML=(S.view==="insights"?insightsHtml():S.view==="review"?reviewHtml():dkOn||stOn?"":S.view==="cal"?ecHtml():S.view==="exec"?execHtml():S.view==="plan"?wkHtml():S.view==="charts"?chHtml():weekHtml());\n'
  '  if(dkOn)dkShow();\n'
  '  if(S.view==="cal"){ecLoad(false);elMount()}if(S.view==="exec")exMount();if(S.view==="charts")chMount();if(S.view==="plan")wtMount();\n',
  '  /* MARKET DESK M10d: no Chart desk (#dk stays hidden) and no Charts tab */const stOn=S.view==="study";main.hidden=stOn;$("studyEl").hidden=!stOn;if(stOn)studyMount();shell.classList.toggle("dkwide",S.view==="exec"||S.view==="plan"||stOn);\n'
  '  main.innerHTML=(S.view==="insights"?insightsHtml():S.view==="review"?reviewHtml():stOn?"":S.view==="cal"?ecHtml():S.view==="exec"?execHtml():S.view==="plan"?wkHtml():weekHtml());\n'
  '  if(S.view==="cal"){ecLoad(false);elMount()}if(S.view==="exec")exMount();if(S.view==="plan")wtMount();\n')
R('function mdFeed(){const charts=S.view==="exec"||S.view==="desk"||S.view==="charts";',
  'function mdFeed(){const charts=S.view==="exec";')
R('ti:"Live prices are read while a chart tab is open"}','ti:"Live prices are read while the Chart tab is open"}')

# ---- 4. the Charts tab's code (chRes stays: the Chart tab's W and M candles use it)
CHRES=('/* MARKET DESK M10d: the Charts tab is removed (T-23). chRes stays: the Chart tab (exRows) builds its weekly and monthly candles with it. */\n'
  '/* weekly bars start on the Monday trading day, monthly on the 1st (both from the daily candles, which are labelled by trading day) */\n'
  'function chRes(d1,k){const out=[];let cur=null;for(const r of d1){const day=Math.floor(r[0]/86400);let key;\n'
  '    if(k==="wk"){const dow=(day+4)%7;key=(day-((dow+6)%7))*86400}else{const d=new Date(r[0]*1000);key=Date.UTC(d.getUTCFullYear(),d.getUTCMonth(),1)/1000}\n'
  '    if(!cur||cur[0]!==key){cur=[key,r[1],r[2],r[3],r[4]];out.push(cur)}else{cur[2]=Math.max(cur[2],r[2]);cur[3]=Math.min(cur[3],r[3]);cur[4]=r[4]}}return out}\n\n')
if s.count(CHRES.split('\n',1)[1][:-1])!=1: sys.exit('chRes text not found once')
CUT('/* ---------- Charts (14 Dec 2026): the chart pack as live charts','function weekHtml(){','1b9b49a350a8eedf1605f3e866ceeeaf2f8c3ff2f896fd104d30f45a035f1897',CHRES)
R('\n  if(d.chsym){if(d.chsym!==CH.sym){CH.sym=d.chsym;CH.key="";try{localStorage.setItem("sfpChSym",CH.sym)}catch(x){}}render();return}\n','\n')
R('dk=S.view==="desk"&&DK.series&&DK.sym,ch=S.view==="charts"&&CH.panes.length&&CH.sym;if(LV.busy||!(desk&&desk.fs)||document.hidden||!(ex||dk||ch))return;',
  'dk=S.view==="desk"&&DK.series&&DK.sym;if(LV.busy||!(desk&&desk.fs)||document.hidden||!(ex||dk))return;')
R('lvDeskTag();chTag();','lvDeskTag();')
R('if(ex)exLiveDraw();if(dk)dkLiveDraw();if(ch)chLiveDraw()}finally','if(ex)exLiveDraw();if(dk)dkLiveDraw()}finally')
# its CSS: the two Charts-only groups (shared selector lists stay whole)
R('\n/* Charts (14 Dec 2026): the chart pack as live charts */\n.chw{padding:14px 16px;display:flex;flex-direction:column;gap:12px}.chh{display:flex;align-items:baseline;gap:12px;flex-wrap:wrap}.chh h2{margin:0;font-size:18px}\n'
  '.chst{margin-left:auto;font-size:12.5px;color:var(--ink2)}.chst.on{color:var(--up)}\n'
  '.chg{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px}.chg.one{grid-template-columns:minmax(0,1fr)}\n'
  '.chc{border:1px solid var(--line);border-radius:10px;overflow:hidden;display:flex;flex-direction:column;background:var(--card)}\n'
  '.chct{display:flex;align-items:center;gap:8px;padding:6px 8px 6px 12px;border-bottom:1px solid var(--line);font-size:13px}.chct .btn{margin-left:auto;min-width:32px}\n'
  '.chps{display:flex;min-height:0}.chp{flex:1 1 0;min-width:0;position:relative;height:max(320px,calc((var(--mdh) - 300px)/2))}.chp+.chp{border-left:1px solid var(--line)}\n'
  '.chg.one .chp{height:max(480px,calc(var(--mdh) - 260px))}\n'
  '.chpc{position:absolute;inset:0}.chpl{position:absolute;left:8px;top:6px;z-index:3;font-size:12px;font-weight:600;pointer-events:none}.chpv{position:absolute;left:8px;top:22px;z-index:3;font-size:12px;pointer-events:none}.chpv i{font-style:normal}\n'
  '@media(max-width:900px){.chg{grid-template-columns:minmax(0,1fr)}}\n',
  '\n/* Charts tab: removed in M10d (T-23) */\n')
R('\n/* Charts */\n.chw.card{background:transparent;border:0;border-radius:0;padding:0;gap:10px}\n.chw .chh{align-items:center;gap:12px;min-height:32px}\n'
  '.chw .chh h2{font-size:22px;font-weight:600;letter-spacing:-.02em;line-height:1.15}\n.chw .chh>.m{font-size:12px}\n'
  '.chw .chst{height:24px;display:inline-flex;align-items:center;padding:0 10px;border-radius:6px;font-size:12px;font-weight:600;color:var(--warn);background:color-mix(in srgb,var(--warn) 12%,transparent)}\n'
  '.chw .chst.on{color:var(--up);background:color-mix(in srgb,var(--up) 12%,transparent)}\n.chw .chst:empty{display:none}\n'
  '.chw .exa{gap:4px;padding:4px;border:1px solid var(--line);border-radius:10px;background:var(--card)}\n'
  '.chw .exa button{height:28px;padding:0 10px;gap:6px;border:0;border-radius:6px;background:transparent;font-size:13px;font-weight:600;color:var(--ink2)}\n'
  '.chw .exa button:hover{background:var(--soft);color:var(--ink)}\n.chw .exa button.on{background:var(--accs);color:var(--ink);box-shadow:inset 0 0 0 1px var(--acc)}\n'
  '.chw .exa .chstar{color:var(--star)}\n.chw .chg{gap:10px}\n.chw .chc{border-color:var(--line);border-radius:10px;background:var(--card)}\n'
  '.chw .chct{height:40px;padding:0 6px 0 12px;border-bottom-color:var(--line)}\n.chw .chct b{font-size:14px;font-weight:600;color:var(--ink)}\n'
  '.chw .chct .btn{width:28px;min-width:28px;height:28px;padding:0;font-size:14px;color:var(--ink2)}\n'
  '.chw .chp{height:max(280px,calc((var(--mdh) - 280px)/2));background:var(--plot)}\n.chw .chp+.chp{border-left-color:var(--line)}\n'
  '.chw .chg.one .chp{height:max(420px,calc(var(--mdh) - 220px))}\n.chw .chpl{left:10px;top:8px;font-size:12px;font-weight:600;color:var(--ink)}\n'
  '.chw .chpv{left:10px;top:24px;font-size:12px;font-weight:500;font-variant-numeric:tabular-nums}\n',
  '\n/* Charts: removed with the Charts tab (M10d) */\n')

# ---- 5. other ways into the Chart desk
# the Week tab's and the Journal's 4H / 1H / 15m buttons: the Chart tab on that asset and timeframe
J=lambda a:('<button type="button" class="btn sm" data-'+a+'="\'+esc(a)+\'" data-tf="h4">4H</button><button type="button" class="btn sm" data-'+a+'="\'+esc(a)+\'" data-tf="h1">1H</button><button type="button" class="btn sm" data-'+a+'="\'+esc(a)+\'" data-tf="m15">15m</button>')
R(J('godesk'),J('goex'),2)
R('  if(d.godesk){DK.sym=d.godesk;if(DK_TF[d.tf])DK.tf=d.tf;try{localStorage.setItem("sfpDeskSym",d.godesk);localStorage.setItem("sfpDeskTf",DK.tf);localStorage.setItem("sfpView","desk")}catch(x){}S.view="desk";main.scrollTop=0;render();return}\n',
  '  if(d.goex){/* MARKET DESK M10d: the Chart tab on this asset and timeframe (was the Chart desk) */EX.sym=d.goex;if(EX_TF[d.tf])EX.tf=d.tf;try{localStorage.setItem("sfpExSym",EX.sym);localStorage.setItem("sfpExTf",EX.tf);localStorage.setItem("sfpView","exec")}catch(x){}S.view="exec";main.scrollTop=0;render();return}\n')
# Review: the per-trade "Chart desk" button and its handler
R('\'<button type="button" class="btn sm" data-rv="desk" data-id="\'+t.id+\'">Chart desk</button><button type="button" class="btn sm" data-rv="exec"',
  '\'<button type="button" class="btn sm" data-rv="exec"')
R('\n    if(k==="desk"&&o){DK.sym=o.sym;try{localStorage.setItem("sfpDeskSym",o.sym);localStorage.setItem("sfpView","desk")}catch(x){}S.view="desk";render();setTimeout(()=>{try{dkSelect(id)}catch(x){}},700);return}\n','\n')
# the Chart tab: double-click on a position no longer opens the desk
R('function exPDbl(e){const el=e.target.closest("[data-pid]");if(!el)return;const id=el.dataset.pid;DK.sym=EX.sym;try{localStorage.setItem("sfpDeskSym",EX.sym);localStorage.setItem("sfpView","desk")}catch(x){}S.view="desk";render();setTimeout(()=>{try{dkSelect(id)}catch(x){}},700)}\n','')
R(',dbl:id=>{if(DK.pos[id])exPDbl({target:{closest:()=>({dataset:{pid:id}})}})}\n  },EX.box,60,28,','\n  },EX.box,60,28,')
# copy that pointed to the desk
R('toast("Position deleted (undo in the Chart desk with \\u2318Z)")','toast("Position deleted \\u00b7 \\u2318Z undoes")')
R('No positions for this week. Draw them with the long/short tools on the Chart desk or the Execution chart, then review them here.',
  'No positions for this week. Draw them with the long/short tools on the Chart tab, then review them here.')
R('or draw them on the Chart desk: a position counts here','or draw them on the Chart tab: a position counts here')

# ---- 6. the Chart tab's axis text: --ink2 (the dimmer grey, T-22 / T-23)
R('if(!EX.chart){const bg=MC("--plot"),fg=MC("--ink-chart");',
  'if(!EX.chart){/* MARKET DESK M10d: Chart tab axis text = --ink2 (Tarun: the dimmer grey) */const bg=MC("--plot"),fg=MC("--ink2");')

# ---- 7. workflow: Execution / Review open Review when this week's trades are Chart-desk positions only
R('  const cur=L.findIndex(x=>!x[1]);return L.map((x,i)=>({n:i+1,t:x[0],st:x[1]?"done":i===cur?"cur":"open",sub:x[2]}))}',
  '  /* MARKET DESK M10d: desk-only week (every trade from deskTrades(), none in the Journal) -> Execution and Review open the Review tab */const dOnly=T.length>0&&T.every(t=>t.desk===true);\n'
  '  const cur=L.findIndex(x=>!x[1]);return L.map((x,i)=>({n:i+1,t:x[0],st:x[1]?"done":i===cur?"cur":"open",sub:x[2],go:i>=3&&dOnly?"review":"week"}))}')
R('const mdFlowTip=(a,x)=>x.n+" \\u00b7 "+x.t+": "+MD_ST[x.st]+" \\u00b7 "+x.sub+" \\u00b7 opens "+a+" in the Journal (this week)";',
  'const mdFlowTip=(a,x)=>x.n+" \\u00b7 "+x.t+": "+MD_ST[x.st]+" \\u00b7 "+x.sub+" \\u00b7 "+(x.go==="review"?"opens the Review tab (this week)":"opens "+a+" in the Journal (this week)");')
R('const mdFlowSig=(a,L)=>a+"|"+L.map(x=>x.st+":"+x.sub).join("|");','const mdFlowSig=(a,L)=>a+"|"+L.map(x=>x.st+":"+x.sub+":"+x.go).join("|");')
R('\'<button type="button" class="mdwr \'+x.st+\'" data-mdgo="week" data-mda="','\'<button type="button" class="mdwr \'+x.st+\'" data-mdgo="\'+x.go+\'" data-mda="')
R('\'<button type="button" class="lsf \'+x.st+\'" data-mdgo="week" data-mda="','\'<button type="button" class="lsf \'+x.st+\'" data-mdgo="\'+x.go+\'" data-mda="')
R('  if(d.mdgo==="week"&&d.mda){',
  '  if(d.mdgo==="review"){S.ws=weekOf(nyToday());S.rvF="";S.view="review";try{localStorage.setItem("sfpView",S.view)}catch(x){}main.scrollTop=0;render();return}\n  if(d.mdgo==="week"&&d.mda){')

# ---- 8. review fixes (16 Dec)
# (a) the Chart desk's dkLoad() ran dkKeepRes on the loaded symbol's positions; the Chart tab does it now, in exSetData()
R('function exSetData(){const D=DK.data[EX.sym];if(!D||!EX.series){if(EX.series&&!EX.bars.length){exLegend();exOverlay(true)}exEmptyUi();return}',
  'function exSetData(){const D=DK.data[EX.sym];if(!D||!EX.series){if(EX.series&&!EX.bars.length){exLegend();exOverlay(true)}exEmptyUi();return}exKeepRes(EX.sym,D);')
# (b) one asset switch and one timeframe switch for the Chart tab's buttons and the Week / Journal buttons
R('\nasync function exMount(){',
  '\n/* MARKET DESK M10d (review fix): what the removed Chart desk\'s dkLoad() did after loading a symbol\'s candles: store each of its positions\' result\n'
  '   (dkKeepRes, unchanged), so deskTrades() and Week, Journal, Review, Insights and the workflow count them. Once per load, and again when the count changes. */\n'
  'function exKeepRes(sym,D){const P=Object.values(DK.pos||{}).filter(p=>p.sym===sym),k=sym+"|"+D.at+"|"+P.length;if(EX.krk===k)return;EX.krk=k;P.forEach(dkKeepRes)}\n'
  '/* MARKET DESK M10d (review fix): the Chart tab\'s asset and timeframe switches, shared by its own buttons and the Week / Journal 4H / 1H / 15m buttons */\n'
  'function exSetSym(a){if(a!==EX.sym){exRpStop();EX.rp=null;EX.rpPick=false;EX.fib=0;EX.fibA=null;EX.fibH=null;exFibHint();const H=DRW.hosts.ex;if(H){H.draft=null;H.drag=null;H.sel=null;drwTool(H,"");drwBar(H)}}if(a!==EX.sym&&EX.series){EX.series.setData([]);EX.bars=[];EX.dkey="";EX.chart.priceScale("right").applyOptions({autoScale:true})}EX.sym=a;S.exAs=false;try{localStorage.setItem("sfpExSym",EX.sym)}catch(x){}}\n'
  'function exSetTf(t){EX.tf=EX_TF[t]?t:"m15";try{localStorage.setItem("sfpExTf",EX.tf)}catch(x){}}\n'
  'async function exMount(){')
R('  if(d.exsym){if(d.exsym!==EX.sym){exRpStop();EX.rp=null;EX.rpPick=false;EX.fib=0;EX.fibA=null;EX.fibH=null;exFibHint();const H=DRW.hosts.ex;if(H){H.draft=null;H.drag=null;H.sel=null;drwTool(H,"");drwBar(H)}}if(d.exsym!==EX.sym&&EX.series){EX.series.setData([]);EX.bars=[];EX.dkey="";EX.chart.priceScale("right").applyOptions({autoScale:true})}EX.sym=d.exsym;S.exAs=false;try{localStorage.setItem("sfpExSym",EX.sym)}catch(x){}render();return}\n',
  '  if(d.exsym){exSetSym(d.exsym);render();return}\n')
R('  if(d.extf){EX.tf=EX_TF[d.extf]?d.extf:"m15";try{localStorage.setItem("sfpExTf",EX.tf)}catch(x){}render();return}\n',
  '  if(d.extf){exSetTf(d.extf);render();return}\n')
R('  if(d.goex){/* MARKET DESK M10d: the Chart tab on this asset and timeframe (was the Chart desk) */EX.sym=d.goex;if(EX_TF[d.tf])EX.tf=d.tf;try{localStorage.setItem("sfpExSym",EX.sym);localStorage.setItem("sfpExTf",EX.tf);localStorage.setItem("sfpView","exec")}catch(x){}S.view="exec";main.scrollTop=0;render();return}\n',
  '  if(d.goex){/* MARKET DESK M10d: the Chart tab on this asset and timeframe (was the Chart desk), switched as the Chart tab\'s own buttons do */exSetSym(d.goex);if(EX_TF[d.tf])exSetTf(d.tf);try{localStorage.setItem("sfpView","exec")}catch(x){}S.view="exec";main.scrollTop=0;render();return}\n')

# ---- 9. M10c follow-ups (Calendar only)
R('"Copied from your Mac "+new Date(W.at).toLocaleString([], {weekday:"short",hour:"numeric",minute:"2-digit"})+',
  '"Copied from your Mac "+new Date(W.at).toLocaleString([], {weekday:"short",hour:"2-digit",minute:"2-digit",hourCycle:"h23"})+')
R('<text x="9" y="12" text-anchor="middle" font-size="8" class="wt-bdgt">','<text x="9" y="12" text-anchor="middle" class="wt-bdgt">')
R('<td class="ev" title="\'+esc(x.ev)+\'">\'+name+\'</td>','<td class="ev" title="\'+esc(x.earn&&!x.co?x.tk+" earnings":x.ev)+\'">\'+name+\'</td>')

# ---- checks: nothing left that opens the two views
for bad in ['S.view="desk"','S.view="charts"','"sfpView","desk"','"sfpView","charts"','chHtml','chMount','CH.','data-godesk','data-chsym','data-rv="desk"','exPDbl','sfpChSym','font-size="8" class="wt-bdgt"','{weekday:"short",hour:"numeric",minute:"2-digit"}']:
    if bad in s: sys.exit('left over: '+bad)
out=s.encode('utf-8'); open(P,'wb').write(out)
print('M10d applied:',hashlib.sha256(out).hexdigest())

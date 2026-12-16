"""M9M (merge of GitHub PR #2 into the M2-M9 line; DECISIONS T-18, T-21): M2W's finish pass for Week, Charts, Calendar and Studies,
ported onto the M9 build. app/market-desk.html only. Base: M9 (ad02d55b). Run from the repo root; refuses to run twice.
Source: design/build/m2w_week_tabs.py (commit 637f311), whose anchors are M1 text. Every edit below is M2W's own, in M2W's order, with
the same exact-count anchors, except where the M2-M9 shell already changed that text (rule: inside Week/Charts/Calendar/Studies content
main wins; where it overlaps the top bar, the Chart tab or the left column, the shell wins). Differences from M2W, all listed in
docs/market-desk/m9m/OVERLAPS.md:
  - step 5 (Charts, chMount): M2 already moved these Lightweight Charts colours to tokens (text --ink-chart, background --plot,
    grid --grid, borders --line), so M2W's hard-coded hex colours (#BBC4CE text, #121821 grid, #1A212C borders, transparent
    background) are NOT ported. M2W's non-colour cosmetics are ported: axis font Inter and size 11.5.
  - step 6 (CSS): the two Charts heights written against the old full window (100vh) use var(--mdh), the height below the top bar,
    exactly as M3+M4 did for the app's other nine 100vh heights. Every rule is otherwise M2W's, byte for byte, and is appended
    after the M9 block at the end of the main <style> (the same place M2W appended it on M1).
Everything else M2W did applies to M9 text unchanged (wkHtml stepper / grading title / "Execution" -> "Chart" copy, chHtml star span).
Note: PR #3 (m9m2_week_timeline.py) then replaces most of the Week (plan) part of this script."""
import sys,hashlib
P='app/market-desk.html'; s=open(P,encoding='utf-8',newline='').read()
if 'MARKET DESK M2W' in s: sys.exit('M9M (M2W port) already applied')
if 'MARKET DESK M9' not in s: sys.exit('M9 must be applied first')
print('before', hashlib.sha256(s.encode()).hexdigest())
def R(a,b,n=1):
    global s
    c=s.count(a)
    if c!=n: sys.exit(f'expected {n} x {a[:70]!r}, found {c}')
    s=s.replace(a,b)
# 1 Week (wkHtml): stepper number in its own circle; the <ol> still numbers the steps for assistive tech
R("""const step=(on,t)=>'<li class="'+(on?"on":"")+'">'+t+'</li>';""",
  """const step=(on,n,t)=>'<li class="'+(on?"on":"")+'"><i>'+n+'</i><span>'+t+'</span></li>';""")
R('step(nBias>=Math.min(6,nReal),"1 Bias "+nBias+"/"+nReal)','step(nBias>=Math.min(6,nReal),"1","Bias "+nBias+"/"+nReal)')
R('step(G.some(g=>g.p.gDaily!=null),"2 Grade")','step(G.some(g=>g.p.gDaily!=null),"2","Grade")')
R('step(R.picks.length>0,"3 Pick "+R.picks.length+"/2")','step(R.picks.length>0,"3","Pick "+R.picks.length+"/2")')
R('step(R.picks.length>0&&R.picks.every(g=>g.p.star),"4 Star the picks")','step(R.picks.length>0&&R.picks.every(g=>g.p.star),"4","Star the picks")')
# 2 Week: visible title on the grading card (reuses the existing .wkg .sec header style)
R("""h+='<section class="card wkg" aria-label="Grading">'+""",
  """h+='<section class="card wkg" aria-label="Grading"><div class="sec"><h2>Bias and grade</h2><span class="m">Steps 1–2 · a pick passes 3 of the 4 checks: bias set, daily agrees, own news, agrees with DXY (n/a counts)</span></div>'+""")
# 3 Week: the tab is called Chart now (contract 5); hooks unchanged
R('data-wgo="exec">Open in Execution</button>','data-wgo="exec">Open in Chart</button>')
R('title="Starred: shows in Execution"','title="Starred: shows first in Chart"')
R('data-act="wkstar">Star the picks for Execution</button>','data-act="wkstar">Star the picks for Chart</button>')
R('✓ Picks are starred in Execution</span>','✓ Picks are starred in Chart</span>')
# 4 Charts (chHtml): star in its own span (the Chart tab's <option> star is left alone)
R("""data-chsym="'+esc(a)+'">'+(P[a]&&P[a].star?"★ ":"")""","""data-chsym="'+esc(a)+'">'+(P[a]&&P[a].star?'<span class="chstar">★</span> ':"")""")
# 5 Charts (chMount): M2W's Lightweight Charts cosmetics without its hex colours (M2 already set text/grid/borders/background
#   from tokens): axis font Inter, size 11.5. Data, ranges, timeVisible, rightOffset, crosshair and the candle colours unchanged.
R("""layout:{background:{color:bg},textColor:fg,fontSize:11,fontFamily:"-apple-system,BlinkMacSystemFont,'Trebuchet MS',Roboto,Ubuntu,sans-serif"},grid:{vertLines:{color:MC("--grid")},horzLines:{color:MC("--grid")}},
        rightPriceScale:{borderColor:MC("--line")},timeScale:{borderColor:MC("--line"),timeVisible:k!=="d1"&&k!=="wk"&&k!=="mo",""",
  """layout:{background:{color:bg},textColor:fg,fontSize:11.5,fontFamily:"Inter,system-ui,sans-serif"},grid:{vertLines:{color:MC("--grid")},horzLines:{color:MC("--grid")}},
        rightPriceScale:{borderColor:MC("--line")},timeScale:{borderColor:MC("--line"),timeVisible:k!=="d1"&&k!=="wk"&&k!=="mo",""")
# 6 CSS: one scoped block at the end of the main <style> block
CSS=r'''
/* MARKET DESK M2W: Week, Charts, Calendar, Studies finish pass (docs/MARKET_DESK_DESIGN_SPEC.md 2-5). Every rule is scoped under .wk2 / .chw / .chg / .ec / #studyEl; equal-specificity rules win by order. */
/* shared: buttons + direction tags */
.wk2 .btn,.ec .btn,.chw .btn{height:32px;border-radius:8px;padding:0 12px;font-size:13px;font-weight:500;background:var(--soft);border:1px solid var(--line2);color:var(--ink)}
.wk2 .btn:hover,.ec .btn:hover,.chw .btn:hover{background:color-mix(in srgb,var(--soft) 96%,var(--ink))}
.wk2 .btn.pri{background:var(--accf);border-color:var(--accf);color:var(--ink);font-weight:600}
.wk2 .tag,.chw .exa .tag{font-style:normal;font-size:11px;font-weight:700;text-transform:uppercase;letter-spacing:.04em;line-height:16px;padding:2px 7px;border-radius:6px}
.wk2 .tag.long,.chw .exa .tag.lg{background:var(--pros);color:var(--pro)}
.wk2 .tag.short,.chw .exa .tag.sh{background:var(--loss);color:var(--los)}
.wk2 .tag.wait{background:var(--soft);color:var(--mut)}
/* Week (plan) */
.wk2{max-width:none;gap:12px}
.wk2 .card{border-radius:10px}
.wk2 h2{font-size:14px;font-weight:600;letter-spacing:0}
.wk2 .ok{color:var(--chk)}.wk2 .no{color:var(--los)}
/* header + stepper */
.wk2 .wkh{gap:12px 16px;align-items:flex-end}
.wk2 .wkh .m{font-size:12px}
.wk2 .wkh h1{margin:2px 0 0;font-size:22px;font-weight:600;letter-spacing:-.02em;line-height:1.15}
.wk2 .wkh .pill{padding:1px;border-radius:8px;border-color:var(--line2);background:var(--soft);box-shadow:none}
.wk2 .wkh .pill button{height:28px;min-width:28px;padding:0 10px;border-radius:6px;font-size:13px;font-weight:500;color:var(--ink)}
.wk2 .wks{gap:4px;align-items:center}
.wk2 .wks li{height:32px;gap:8px;padding:0 12px 0 6px;border:1px solid var(--line);border-radius:8px;background:var(--card);font-size:12.5px;font-weight:500;color:var(--ink2)}
.wk2 .wks li i{width:20px;height:20px;border-radius:50%;display:grid;place-items:center;font-style:normal;font-size:11px;font-weight:700;color:var(--mut);box-shadow:inset 0 0 0 1.5px var(--line2)}
.wk2 .wks li.on{background:var(--card);color:var(--ink);border-color:var(--line)}
.wk2 .wks li.on i{background:var(--chk);color:var(--bg);box-shadow:none}
/* grading table */
.wk2 .wkg .sec,.wk2 .wktr .sec{padding:12px 12px 8px;gap:10px}
.wk2 .wkg .sec .m,.wk2 .wktr .sec .m{font-size:12px}
.wk2 .wkg .scroll{overflow-x:auto}
.wk2 .wkt{font-size:12.5px}
.wk2 .wkt th,.wk2 .wkt td{height:32px;padding:5px 10px;line-height:1.35;border-top-color:var(--line)}
.wk2 .wkt thead th{height:30px;font-size:12px;font-weight:500;color:var(--mut)}
.wk2 .wkt th:first-child,.wk2 .wkt td:first-child{padding-left:12px}
.wk2 .wkt tbody th .m{font-size:11.5px;margin-left:2px}
.wk2 .wkt tbody tr:hover>*{background:var(--soft)}
.wk2 .wkt tbody tr.sel>*{background:var(--sel)}
.wk2 .wkt tbody tr.sel>th:first-child{box-shadow:inset 2px 0 0 var(--acc)}
.wk2 .wka{font-size:13px;font-weight:600;color:var(--ink)}.wk2 .wka:hover{color:var(--acc)}
.wk2 .wkb{min-width:64px;height:24px;border-radius:6px;font-size:11px;font-weight:700;letter-spacing:.04em;background:transparent;color:var(--mut);box-shadow:inset 0 0 0 1px var(--line2)}
.wk2 .wkb.long{background:var(--pros);color:var(--pro);box-shadow:none}
.wk2 .wkb.short{background:var(--loss);color:var(--los);box-shadow:none}
.wk2 .wkt2{min-width:28px;height:24px;border-radius:6px;border-color:var(--line2);background:var(--soft);font-size:12.5px}
/* result badges */
.wk2 .wkr{font-size:11px;font-weight:700;padding:2px 7px;border-radius:6px;line-height:16px;background:var(--soft);color:var(--mut)}
.wk2 .wkr.pick{background:var(--accf);color:var(--ink)}
.wk2 .wkr.bk{background:var(--accs);color:var(--acc)}
/* plan card + side */
.wk2 .wkcols{gap:12px;flex-wrap:nowrap}
.wk2 .wkp{flex:1 1 0;padding:12px;gap:12px}
.wk2 .wkph{gap:8px}.wk2 .wkph h2{font-size:16px;font-weight:700}.wk2 .wkph .m{font-size:12px}
.wk2 .wk3{grid-template-columns:minmax(0,1fr) minmax(0,1.3fr) minmax(0,1fr);gap:8px}
.wk2 .wk3>div{background:var(--soft);border-color:var(--line);border-radius:8px;padding:10px 12px;gap:4px;font-size:12.5px}
.wk2 .wk3>div>.m:first-child{font-size:11px;font-weight:600;text-transform:uppercase;letter-spacing:.06em}
.wk2 .wk3>div>b{font-size:13px;font-weight:600;color:var(--ink)}
.wk2 .wk3>div>.m:last-child{font-size:12px}
.wk2 .wk3 .wkseg{display:inline-flex;align-self:flex-start;gap:2px;padding:2px;border:1px solid var(--line2);border-radius:8px;background:var(--bg)}
.wk2 .wk3 .wkseg button{height:26px;padding:0 9px;border:0;border-radius:6px;background:transparent;font-size:12px;font-weight:500;color:var(--ink2)}
.wk2 .wk3 .wkseg button.on{background:var(--accf);color:var(--ink);font-weight:600}
.wk2 .wklv{gap:8px}
.wk2 .wklv span{padding:6px 10px;border:1px solid var(--line);border-radius:8px;background:var(--soft);font-size:13px;font-weight:600;color:var(--ink)}
.wk2 .wklv i{display:block;margin:0 0 1px;font-size:11px;font-weight:500;color:var(--mut)}
.wk2 .wkqc .qc{border-top:1px solid var(--line);padding-top:10px;gap:4px}
.wk2 .wkqc .qc>b,.wk2 .wkpk>.lab,.wk2 .wkp .fld>span{font-size:11px;font-weight:600;text-transform:uppercase;letter-spacing:.06em;color:var(--mut)}
.wk2 .wkpk>.lab .m{text-transform:none;letter-spacing:0;font-weight:400}
.wk2 .wkqc .qr{font-size:12.5px;color:var(--ink2)}.wk2 .wkqc .qt{font-size:12px;font-weight:600;color:var(--ink)}
.wk2 .wkqc .qm.y{color:var(--chk)}.wk2 .wkqc .qm.n{color:var(--los)}
.wk2 .wkpg{grid-template-columns:repeat(4,minmax(0,1fr));gap:8px;margin-top:6px}
.wk2 .wkpc{font-size:12px;color:var(--ink2)}
.wk2 .wkpc .shot{width:100%;aspect-ratio:16/10;border-radius:8px;border-color:var(--line)}
.wk2 .wkph2{height:auto;aspect-ratio:16/10;border-color:var(--line2);border-radius:8px;background:var(--tint);font-size:12px}
.wk2 .wkp textarea{font-size:13px;line-height:1.45;padding:8px 10px;border-radius:8px;border-color:var(--line2);background:var(--bg);min-height:64px}
.wk2 .wkgo{gap:8px}
.wk2 .wkside{flex:0 0 300px;max-width:none;gap:12px}
.wk2 .wkpi,.wk2 .wkru{padding:12px;gap:8px}
.wk2 .wkpi>.m{font-size:12px}
.wk2 .wkpb{height:40px;padding:0 12px;gap:8px;border-radius:8px;border-color:var(--line);background:var(--soft);font-size:12.5px}
.wk2 .wkpb:hover{border-color:var(--line2)}
.wk2 .wkpb b{font-size:13px;font-weight:700}.wk2 .wkpb>span[title]{color:var(--star)}
.wk2 .wkru ul{gap:8px;font-size:12.5px;line-height:1.45;color:var(--ink2)}
.wk2 .wkru li{gap:10px;align-items:flex-start}
.wk2 .wkru li b{flex:none;min-width:32px;height:22px;display:inline-grid;place-items:center;border-radius:6px;background:var(--soft);font-size:11.5px;font-weight:700}
.wk2 .wkru li b.ok{background:color-mix(in srgb,var(--chk) 14%,transparent)}
.wk2 .wkru li b.no{background:var(--loss)}
/* triggers */
.wk2 .wktr{padding-bottom:12px}
.wk2 .wkdays{grid-template-columns:repeat(5,minmax(0,1fr));gap:8px;padding:0 12px}
.wk2 .wkday{min-height:96px;padding:8px;gap:6px;border-radius:8px;border-color:var(--line);font-size:12px}
.wk2 .wkday>b{font-size:12.5px;font-weight:600;color:var(--ink2)}
.wk2 .wkday.td{border-color:var(--acc)}.wk2 .wkday.td>b{color:var(--acc)}
.wk2 .wkev{gap:1px;padding:6px 8px;border-radius:6px;background:var(--soft);color:var(--ink2);box-shadow:inset 2px 0 0 var(--line2)}
.wk2 .wkev.p1{background:var(--sel);box-shadow:inset 2px 0 0 var(--acc)}
.wk2 .wkev .mono{font-size:12px;font-weight:600;color:var(--ink)}
.wk2 .wkev b{color:var(--ink)}
/* week so far */
.wk2 .wkso{gap:12px}
.wk2 .wkso .card{padding:12px;gap:2px}
.wk2 .wkso .card>.m{font-size:11px;font-weight:600;text-transform:uppercase;letter-spacing:.06em}
.wk2 .wkso .card b{font-size:20px;font-weight:600}
.wk2 .wkso .card.wide{font-size:12.5px;color:var(--ink2)}
@media (max-width:1100px){.wk2 .wkcols{flex-wrap:wrap}.wk2 .wkside{flex:1 1 300px}.wk2 .wk3{grid-template-columns:minmax(0,1fr)}.wk2 .wkdays{grid-template-columns:repeat(auto-fit,minmax(170px,1fr))}.wk2 .wkpg{grid-template-columns:repeat(2,minmax(0,1fr))}}
/* Charts */
.chw.card{background:transparent;border:0;border-radius:0;padding:0;gap:10px}
.chw .chh{align-items:center;gap:12px;min-height:32px}
.chw .chh h2{font-size:22px;font-weight:600;letter-spacing:-.02em;line-height:1.15}
.chw .chh>.m{font-size:12px}
.chw .chst{height:24px;display:inline-flex;align-items:center;padding:0 10px;border-radius:6px;font-size:12px;font-weight:600;color:var(--warn);background:color-mix(in srgb,var(--warn) 12%,transparent)}
.chw .chst.on{color:var(--up);background:color-mix(in srgb,var(--up) 12%,transparent)}
.chw .chst:empty{display:none}
.chw .exa{gap:4px;padding:4px;border:1px solid var(--line);border-radius:10px;background:var(--card)}
.chw .exa button{height:28px;padding:0 10px;gap:6px;border:0;border-radius:6px;background:transparent;font-size:13px;font-weight:600;color:var(--ink2)}
.chw .exa button:hover{background:var(--soft);color:var(--ink)}
.chw .exa button.on{background:var(--accs);color:var(--ink);box-shadow:inset 0 0 0 1px var(--acc)}
.chw .exa .chstar{color:var(--star)}
.chw .chg{gap:10px}
.chw .chc{border-color:var(--line);border-radius:10px;background:var(--card)}
.chw .chct{height:40px;padding:0 6px 0 12px;border-bottom-color:var(--line)}
.chw .chct b{font-size:14px;font-weight:600;color:var(--ink)}
.chw .chct .btn{width:28px;min-width:28px;height:28px;padding:0;font-size:14px;color:var(--ink2)}
.chw .chp{height:max(280px,calc((var(--mdh) - 280px)/2));background:var(--plot)}
.chw .chp+.chp{border-left-color:var(--line)}
.chw .chg.one .chp{height:max(420px,calc(var(--mdh) - 220px))}
.chw .chpl{left:10px;top:8px;font-size:12px;font-weight:600;color:var(--ink)}
.chw .chpv{left:10px;top:24px;font-size:12px;font-weight:500;font-variant-numeric:tabular-nums}
/* Calendar */
.ec{gap:12px}
.ec .ec-top{gap:10px 12px}
.ec .ec-h{font-size:22px;font-weight:600;letter-spacing:-.02em;line-height:1.15}
.ec .ec-wk{gap:4px}.ec .ec-wk .btn[aria-label]{width:32px;padding:0}
.ec .ec-wk b{margin-left:8px;font-size:14px;font-weight:600}
.ec .ec-sub{font-size:12px}
.ec .ec-fl{gap:8px 10px}
.ec .ec-ts{gap:4px}
.ec .ec-t{height:32px;min-height:32px;padding:0 10px 0 8px;gap:6px;border:1px solid var(--line2);border-radius:8px;background:var(--soft);font-size:12.5px;font-weight:500;color:var(--mut);opacity:1}
.ec .ec-t:not(.on) svg{opacity:.4}
.ec .ec-t.on{background:var(--accs);border-color:transparent;color:var(--ink);box-shadow:none}
.ec .ec-as{gap:2px;padding:2px;border:1px solid var(--line);border-radius:8px;background:var(--card)}
.ec .ec-as button{height:28px;min-height:28px;padding:0 10px;border-radius:6px;font-size:12.5px;font-weight:500;color:var(--ink2)}
.ec .ec-as button.on{background:var(--accf);color:var(--ink);box-shadow:none;font-weight:600}
.ec .ec-note{font-size:12px}
.ec .ec-strip{gap:6px}
.ec .ec-day{padding:8px 10px;gap:2px;border-radius:8px;border-color:var(--line);background:var(--card)}
.ec .ec-day b{font-size:13px;font-weight:600}.ec .ec-day>span{font-size:12px}
.ec .ec-day.we{background:var(--tint)}
.ec .ec-day:hover{border-color:var(--line2)}
.ec .ec-day.td{border-color:var(--acc);box-shadow:inset 0 0 0 1px var(--acc)}
.ec .ec-dots{gap:8px;font-size:11.5px;color:var(--ink2)}
.ec .ec-tw{border-radius:10px;border-color:var(--line);background:var(--card)}
.ec .ec-tb{font-size:13px}
.ec .ec-tb thead th{height:34px;padding:0 10px;background:var(--card);font-size:12px;font-weight:500;color:var(--mut);border-bottom-color:var(--line2)}
.ec .ec-r td{height:32px;padding:5px 10px}  /* .ec-r only: .ec-now (height 0) and .ec-none rows keep their own rules */
.ec .ec-dh th{height:30px;padding:0 10px;background:var(--soft);font-size:12.5px;font-weight:600;color:var(--ink);border-top-color:var(--line)}
.ec .ec-dh.td th{color:var(--acc)}
.ec .ec-tm{color:var(--ink2)}.ec .ec-cc{color:var(--ink)}
.ec .ec-ix,.ec .ec-tag{font-size:10.5px;font-weight:600;padding:1px 6px;border-radius:6px;background:var(--soft);color:var(--mut)}
.ec .ec-dh.td .ec-tag{background:var(--accs);color:var(--acc)}
.ec .ec-none td{font-style:normal;font-size:12.5px;color:var(--mut)}
.ec .ec-now td b{background:var(--accf);color:var(--ink);font-size:10.5px}
/* Be active (asset chosen) */
.ec .bact{padding:12px;gap:6px;border:1px solid var(--line);border-radius:10px;background:var(--card)}
.ec .bact>span{font-size:14px;font-weight:600;color:var(--ink)}
.ec .bact>span em{font-size:12px;font-weight:400}
.ec .bact>p{margin:0;font-size:12.5px}
.ec .bact ul{display:grid;grid-template-columns:repeat(auto-fill,minmax(280px,1fr));gap:6px}
.ec .bact li{padding:6px 10px;border-color:var(--line);border-radius:8px;background:var(--soft);font-size:12.5px}
.ec .bact li small{font-size:12px}
.ec .bact li.now{border-color:var(--chk);background:color-mix(in srgb,var(--chk) 8%,var(--soft))}
.ec .bact .tag{font-size:10.5px;font-weight:700;padding:1px 6px;border-radius:6px;background:var(--card);color:var(--ink2)}
.ec .bact .tag.now{background:var(--chk);color:var(--bg)}
/* Studies frame */
#studyEl{display:flex;flex-direction:column;padding-left:6px;padding-right:6px;padding-bottom:6px;background:var(--bg)}
#studyEl iframe{flex:1 1 0;min-height:0;height:auto;margin-top:6px;border:1px solid var(--line);border-radius:10px;background:var(--card)}
/* 1920x1080: larger type and rows (last, so it overrides the rules above) */
@media (min-width:1800px){
 .wk2 .wkt,.ec .ec-tb{font-size:14px}
 .wk2 .wkt th,.wk2 .wkt td,.ec .ec-r td{height:40px}
 .wk2 h2,.chw .chct b,.ec .bact>span{font-size:16px}
 .wk2 .wkph h2{font-size:18px}
 .wk2 .wkside{flex-basis:388px}
 .wk2 .wkp,.wk2 .wkpi,.wk2 .wkru{padding:16px}
}
/* END MARKET DESK M2W */
'''
m=s.index('id="claude-artifacts-manifest"'); i=s.index('<style>',m); j=s.index('</style>',i)
blk=s[i:j]
if not ('.wk2{' in blk and '.chw{' in blk and '.wkev.p1{' in blk): sys.exit('main <style> block not where expected')
s=s[:j]+CSS+s[j:]
open(P,'w',encoding='utf-8',newline='').write(s)
print('M9M (M2W port) applied; sha256', hashlib.sha256(s.encode()).hexdigest())

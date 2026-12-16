"""M10c (T-20): the Calendar tab (view "cal") as one reading list, no chart: the approved round 3 Calendar design (PLAN.md "Queued: M10c Calendar tab"),
ported from the reference build (trading-chart-design 1431b8e, built on the pre-shell app) onto the M3+M4 shell, with the review and test fixes.
Applies to app/market-desk.html only. Base: M10b 6f162a4 (136c608b...). Asserts the base SHA, refuses to run twice, every replacement is
exact-count (the two removed blocks are also checked by their SHA-256) and fails loudly. Prints the result SHA.

What changes (view "cal" only; every other view renders byte-identical):
  - ecHtml() / ecClick(): the reading list. Left: Markets (All + 12 badges, the Week tab's order and bias / star, the same data-cx="asset" filter).
    Centre: header (week switcher, dates in ET, Refresh, impact toggles, Focus), the app's notes in its own words, then one table for the week: a pinned
    7-day jump strip, pinned column heads (Time . impact . Cur. . Event . Actual . Forecast . Previous), one foldable section per day, each time once per
    group, earnings and holidays inside their day, auctions as "4.69% . 2.4x", one now line in today, past days of this week folded to one line.
    Right: Be active (beActive, unchanged; same words, same Now / Next). Both columns fold to strips; layout saved in mdCalUi (new key).
  - ecWeekRows(IM) takes an optional impact set (default EC.imp, so unchanged) and keeps the company name (co) on earnings rows.
  - The three T-20 changes and no others: USOIL with Low off also lists the Low releases that open a USOIL window (Crude Oil Inventories), tagged Low;
    the now line's wording; past days of this week start folded.
  - Shell fit: the side columns sit inside the main area (as the Week timeline); heights from --mdh; before the first layout the main area's width
    comes from the shell at run time (mdSideW(), elAiW() reads the Claude column from the grid); at <=860 px the pinned strip and heads sit below --mdtop.
  - render(): on any other view the Calendar's Focus ends first (elFocusLeave: T-20, Focus never carries across tabs); the "aihide" class comes from
    elAiHidden() = S.aiHide || (view "cal" && the Calendar's Focus), identical to S.aiHide on every other view;
    render() mounts the list (elMount) after ecLoad. The data-act="aihide" toggle (Show Claude) ends the Calendar's Focus first (elAiShow).
  - CSS: one MARKET DESK CALENDAR LIST block rooted at .ec, tokens only; the old scoped Calendar rules of the M2W block and the top-level
    .ec{display:flex} rule are removed (their .wk2 halves in the 1800 px media query stay as they were). Removed: EC_COL, ecAmpm, ecIcon (unused).
Review / test fixes (all in this script):
   1 Focus never writes S.aiHide / sfpAiHide; it hides the panel only while view is "cal"; Focus is not saved and ends when the tab is left (a reload
     or another tab ends it, with the columns as before it); 2 the day jump scrolls the window when the main area cannot scroll (<=860 px), under the pinned top bar; 3 no countdown
     to an earnings report ("ACN before the open"); 4 Expand on a strip during Focus ends Focus, so the Claude panel is back as it was before Focus;
   5 the now line wraps instead of being cut; 6 one column opened by hand at a time: the other folds for room, and if the list would still be under 560 px
     the reopened column lays over the list; 7 the header takes two rows when one row would not fit the list (measured, 13 or 15 px type);
   8 the minute tick runs only on the Calendar and rewrites only the now line, or the tab alone (not render()) when a release passed / the window
     state / the day changed; resizes re-render the tab alone; 9 fold lines include USOIL's tagged Crude row and show a name with no result once;
  10 the folded Be active strip describes the viewed week; 11 a folded day names its holidays; 13 an earnings row with no company reads "TK earnings".
Not changed: beActive, activeHtml (Journal), wkGrade, quickCheck, grading, news-to-asset rules, ecLoad / ecSync / sfpCal, the chart engine, every
other tab, stored data. No new storage keys except mdCalUi.
"""
import sys,hashlib
P='app/market-desk.html'
BASE='136c608bbc1a81ea4d08e525350332a88e8d6d14d9249a1e0132f16dd4f014ed'
raw=open(P,'rb').read(); s=raw.decode('utf-8')
if 'MARKET DESK CALENDAR LIST' in s: sys.exit('M10c already applied')
if hashlib.sha256(raw).hexdigest()!=BASE: sys.exit('base SHA mismatch: expected '+BASE+', found '+hashlib.sha256(raw).hexdigest())
def R(a,b,n=1):
    global s
    c=s.count(a)
    if c!=n: sys.exit(f'expected {n} x {a[:90]!r}, found {c}')
    s=s.replace(a,b)
def CUT(a,b,sha,new):
    """replace the text from anchor a up to and including anchor b (or up to b, exclusive, when b starts with '<'), checked by its SHA-256"""
    global s
    excl=b.startswith('<');b=b[1:] if excl else b
    if s.count(a)!=1 or s.count(b)!=1: sys.exit('anchor count: %d %d for %r'%(s.count(a),s.count(b),a[:60]))
    i=s.index(a);j=s.index(b)+(0 if excl else len(b))
    if j<=i: sys.exit('anchors out of order: '+a[:60])
    h=hashlib.sha256(s[i:j].encode('utf-8')).hexdigest()
    if h!=sha: sys.exit('removed block changed: '+a[:60]+' '+h)
    s=s[:i]+new+s[j:]

# ---- 1. CSS: the top-level .ec rule (the old tab's flex column) goes; the list's grid is in the new block
R('[hidden]:not([hidden=until-found i]){display:none!important}.ec{display:flex;flex-direction:column;gap:12px}\n','[hidden]:not([hidden=until-found i]){display:none!important}\n')
# ---- 2. CSS: the old scoped Calendar rules of the M2W block (all rooted at .ec) go
CUT('/* Calendar */\n.ec{gap:12px}','.ec .bact .tag.now{background:var(--chk);color:var(--bg)}\n','3321ff692a1715d6f35b274fce7b40d2edfbbe120431c1880d2901819ff07cd8',
    '/* Calendar: its rules moved to the MARKET DESK CALENDAR LIST block (M10c) */\n')
# ---- 3. CSS: the 1800 px media query keeps its .wk2 / .chw halves, unchanged
R(' .wk2 .wkt,.ec .ec-tb{font-size:14px}\n .wk2 .wkt th,.wk2 .wkt td,.ec .ec-r td{height:40px}\n .wk2 h2,.chw .chct b,.ec .bact>span{font-size:16px}\n',
  ' .wk2 .wkt{font-size:14px}\n .wk2 .wkt th,.wk2 .wkt td{height:40px}\n .wk2 h2,.chw .chct b{font-size:16px}\n')
# ---- 4. CSS: the new block, after the Week timeline's
CSS=r'''/* MARKET DESK CALENDAR LIST (M10c, 16 Dec 2026): the Calendar tab (view cal) as a reading list, round 3 design. Every rule is rooted at .ec; colours are the :root tokens
   (the badge sprites in the markup keep their own muted flag colours). Text floor: 11 px at the 13 px base, 12.7 px at 15 px. It sits in the M3+M4 shell's main area:
   heights come from --mdh, and at 860 px and narrower (the page scrolls under the pinned top bar) the pinned day strip and heads sit below --mdtop. */
.ec.el{--ef:13px;--e11:calc(var(--ef)*.846);--e12:calc(var(--ef)*.923);--e15:calc(var(--ef)*1.154);
  --egap:6px;--epad:12px;--er:10px;--er2:8px;--er3:6px;--elc:236px;--erc:256px;--elcs:56px;--ercs:40px;--elcw:var(--elc);--ercw:var(--erc);
  display:grid;grid-template-columns:var(--elcw) minmax(0,1fr) var(--ercw);gap:var(--egap);align-items:start;max-width:none;font-size:var(--ef);line-height:1.38;color:var(--ink);font-variant-numeric:tabular-nums}
.ec.el.el-lc-off{--elcw:var(--elcs)}
.ec.el.el-rc-off{--ercw:var(--ercs)}
.ec .el-sprite,.ec .wt-sprite{position:absolute;width:0;height:0;overflow:hidden}
.ec .el-bt{font:inherit;color:inherit;background:none;border:0;padding:0;margin:0;cursor:pointer;text-align:left;border-radius:0}
.ec .el-bt:focus-visible,.ec.el .btn:focus-visible{outline:2px solid var(--acc);outline-offset:1px}
.ec.el .m{color:var(--mut)}
.ec.el .btn{height:28px;padding:0 12px;border-radius:var(--er2);background:var(--soft);border:1px solid var(--line2);color:var(--ink);font-size:var(--ef);font-weight:500;display:inline-flex;align-items:center;gap:6px;white-space:nowrap;box-shadow:none}
.ec.el .btn.sm{height:24px;padding:0 8px;font-size:var(--e12)}
.ec.el .btn svg{width:14px;height:14px;flex:none}
.ec.el .btn[aria-pressed="true"]{background:var(--accs);border-color:var(--accf);color:var(--ink)}
/* columns: the sides stay in view while the list scrolls */
.ec .el-side{position:sticky;top:0;max-height:calc(var(--mdh) - 32px);min-width:0;display:flex;flex-direction:column;gap:var(--egap)}
.ec .el-full{display:flex;flex-direction:column;gap:var(--egap);min-height:0;flex:1;overflow:auto}
.ec .el-main{display:flex;flex-direction:column;gap:var(--egap);min-width:0;container-type:inline-size;container-name:elc}
/* a reopened column that lays over the list (elLayout): the track keeps the strip's width, the column keeps its own */
.ec.el.el-lc-ovl{--elcw:var(--elcs)}
.ec.el.el-rc-ovl{--ercw:var(--ercs)}
.ec .el-side.el-ovl{z-index:4}
.ec .el-lc.el-ovl{width:var(--elc);margin-right:calc(var(--elcs) - var(--elc))}
.ec .el-rc.el-ovl{width:var(--erc);margin-left:calc(var(--ercs) - var(--erc))}
.ec .el-side.el-ovl .el-sec{border-color:var(--line2);box-shadow:var(--sh)}
/* sections (Markets, Be active): a header line with a chevron that folds the section to that line */
.ec .el-sec{background:var(--card);border:1px solid var(--line);border-radius:var(--er);min-width:0}
.ec .el-sh{display:flex;align-items:center;gap:8px;min-height:calc(var(--ef)*2.3);padding:0 var(--epad) 0 4px;min-width:0}
.ec .el-shd{margin:0;font:inherit;display:flex;min-width:0;flex:none;letter-spacing:0}
.ec .el-st{display:flex;align-items:center;gap:6px;min-height:calc(var(--ef)*2.3);padding:0 6px;border-radius:var(--er3);font-weight:600;white-space:nowrap;min-width:0}
.ec .el-st:hover{background:var(--soft)}
.ec .wt-chev{width:12px;height:12px;flex:none;color:var(--mut);transition:transform .15s}
.ec .el-sec.off>.el-sh .wt-chev{transform:rotate(-90deg)}
.ec .el-sec>.el-sb{border-top:1px solid var(--line)}
.ec .el-sec.off>.el-sb{display:none}
.ec .el-sm{color:var(--mut);font-size:var(--e12);white-space:nowrap;overflow:hidden;text-overflow:ellipsis;min-width:0;display:flex;align-items:center;gap:4px}
.ec .el-sec.off>.el-sh .el-sm{display:none}
.ec .el-ss{display:none;color:var(--ink2);font-size:var(--e12);white-space:nowrap;overflow:hidden;text-overflow:ellipsis;min-width:0}
.ec .el-sec.off>.el-sh .el-ss{display:block}
.ec .el-sx{margin-left:auto;display:flex;align-items:center;gap:6px;flex:none}
.ec .el-colx{width:24px;height:24px;border-radius:var(--er3);display:grid;place-items:center;color:var(--mut);flex:none}
.ec .el-colx:hover{background:var(--soft);color:var(--ink)}
/* badges (the Week tab's sprite) */
.ec .wt-bdg{display:inline-block;flex:none;vertical-align:-4px}
.ec .wt-ring{fill:var(--ebg,var(--card))}
.ec .wt-bdg0{fill:var(--line2)}
.ec .wt-bdgt{font-weight:700;fill:var(--ink2)}
.ec .el-cb{display:inline-block;flex:none;margin-right:6px;vertical-align:-3px}
.ec .el-glb circle{fill:none;stroke:var(--ink2);stroke-width:1.1}
.ec .el-glb circle.o{fill:var(--soft);stroke:var(--line2);stroke-width:1}
.ec .el-glb path{fill:none;stroke:var(--ink2);stroke-width:1}
/* impact glyphs: the next release is blue, a past one muted */
.ec .el-gly{flex:none}
.ec .el-gly .gh{fill:var(--ink)}
.ec .el-gly .gm,.ec .el-gly .ge{fill:var(--card);stroke:var(--ink2);stroke-width:1.3}
.ec .el-gly .ge.big{fill:var(--ink);stroke:var(--ink)}
.ec .el-gly .gl,.ec .el-gly .gd{fill:var(--mut)}
.ec .el-gly.past .gh{fill:var(--mut)}
.ec .el-gly.past .gm,.ec .el-gly.past .ge{stroke:var(--mut)}
.ec .el-gly.past .ge.big{fill:var(--mut);stroke:var(--mut)}
.ec .el-gly.nx .gh,.ec .el-gly.nx .gl{fill:var(--acc)}
.ec .el-gly.nx .gm,.ec .el-gly.nx .ge{stroke:var(--acc)}
.ec .el-gly.nx .ge.big{fill:var(--acc);stroke:var(--acc)}
/* header: one row when it fits the list's width (elHeadW); otherwise (.two) the impact toggles take a second row */
.ec .el-ch{display:flex;align-items:center;flex-wrap:wrap;gap:6px 8px;min-height:36px;padding:0 4px}
.ec .el-ch h1{margin:0;font-size:var(--e15);font-weight:700;letter-spacing:-.01em;white-space:nowrap;line-height:1.2}
.ec .el-sw{display:inline-flex;align-items:center;height:28px;border:1px solid var(--line2);border-radius:var(--er2);background:var(--soft);overflow:hidden}
.ec .el-icb{width:26px;height:26px;display:grid;place-items:center;color:var(--ink2);text-align:center;flex:none}
.ec .el-icb:hover{background:var(--card);color:var(--ink)}
.ec .el-tw{padding:0 6px;font-weight:500;border-left:1px solid var(--line2);border-right:1px solid var(--line2);line-height:26px;white-space:nowrap}
.ec .el-tw:hover{color:var(--acc)}
.ec .el-tw[aria-pressed="true"]{color:var(--ink);cursor:default}
.ec .el-wkl{font-weight:600;white-space:nowrap}
.ec .el-wkl small{font-weight:500;color:var(--mut);margin-left:4px;font-size:var(--e12)}
.ec .el-rf{display:inline-flex;align-items:center;gap:5px;height:26px;padding:0 6px;border-radius:var(--er3);color:var(--ink2);white-space:nowrap;font-size:var(--e12)}
.ec .el-rf:hover{background:var(--soft);color:var(--ink)}
.ec .el-rf svg{flex:none}
.ec .el-rf.busy{color:var(--ink)}
.ec .el-imps{display:flex;gap:2px;align-items:center;margin-left:auto;flex-wrap:nowrap}
.ec .el-imp{height:26px;padding:0 7px 0 5px;border-radius:var(--er2);border:1px solid transparent;display:inline-flex;align-items:center;gap:5px;color:var(--mut);font-weight:500;white-space:nowrap;font-size:var(--e12)}
.ec .el-imp:hover{background:var(--soft)}
.ec .el-imp[aria-pressed="true"]{color:var(--ink);border-color:var(--line2);background:var(--soft)}
.ec .el-imp[aria-pressed="false"] svg{opacity:.45}
.ec .el-fx{flex:none}
.ec .el-ch.two .el-imps{order:5;flex-basis:100%;margin-left:0}
.ec .el-ch.two .el-fx{margin-left:auto}
/* the app's notes under the header */
.ec .el-notes{display:flex;flex-direction:column;gap:2px;padding:0 4px;margin-top:-2px}
.ec .el-notes p{margin:0;font-size:var(--e12);line-height:1.4;color:var(--mut)}
.ec .el-notes p.el-ne{color:var(--dn);font-weight:500}
.ec .el-notes p.el-ns{color:var(--ink2)}
.ec .el-notes p.el-ns::before{content:"";display:inline-block;width:6px;height:6px;border-radius:50%;background:var(--warn);margin-right:7px;vertical-align:1px}
/* Markets: the asset filter as the Week tab's watchlist */
.ec .el-wl{display:grid;grid-template-columns:18px minmax(0,1fr);column-gap:6px;align-items:center;width:100%;min-height:calc(var(--ef)*2.3);padding:0 var(--epad) 0 calc(var(--epad) - 4px);position:relative;--ebg:var(--card)}
.ec .el-wl+.el-wl{border-top:1px solid var(--line)}
.ec .el-wl.grp{border-top-color:var(--line2)}
.ec .el-wl:hover{background:var(--soft);--ebg:var(--soft)}
.ec .el-wl.sel{background:var(--sel);box-shadow:inset 2px 0 0 var(--acc);--ebg:var(--sel)}
.ec .el-s1{display:flex;align-items:center;gap:5px;min-width:0;line-height:18px}
.ec .el-sym{font-weight:500;color:var(--ink2);white-space:nowrap}
.ec .el-wl.sel .el-sym{font-weight:700;color:var(--ink)}
.ec .el-allg{width:18px;height:18px;border-radius:50%;border:1.5px solid var(--line2);display:grid;place-items:center;color:var(--ink2);flex:none}
.ec .el-star{display:inline-flex;color:var(--line2);flex:none}
.ec .el-star svg{width:12px;height:12px}
.ec .el-star.on{color:var(--ink)}
.ec .el-bm{flex:none}
.ec .el-bm .u{fill:var(--up)}
.ec .el-bm .d{fill:var(--dn)}
/* Be active */
.ec .el-st2{padding:4px var(--epad) 10px}
.ec .el-bah{margin:0 0 6px;color:var(--mut);font-size:var(--e11)}
.ec .el-evr{margin:0;color:var(--ink2);font-size:var(--e12)}
.ec .el-bal{list-style:none;margin:0;padding:0}
.ec .el-bal li{padding:5px 0;border-top:1px solid var(--line)}
.ec .el-bal li:first-child{border-top:0}
.ec .el-w1{display:flex;align-items:center;gap:6px;font-weight:600;white-space:nowrap}
.ec .el-w1 .d{width:calc(var(--ef)*2.2);color:var(--ink2)}
.ec .el-tg2{font-size:var(--e11);font-weight:600;padding:0 6px;border-radius:8px;line-height:16px;border:1px solid var(--line2);color:var(--ink2)}
.ec .el-tg2.now{background:var(--accf);border-color:var(--accf);color:var(--ink)}
.ec .el-bal small{display:block;color:var(--mut);font-size:var(--e11);line-height:1.4;padding-left:calc(var(--ef)*2.2);margin-left:6px}
.ec .el-bal small i{display:inline-block;width:6px;height:6px;margin-right:4px;transform:rotate(45deg);vertical-align:1px}
.ec .el-bal small i.hi{background:var(--ink)}
.ec .el-bal small i.md{border:1.2px solid var(--ink2)}
.ec .el-bal li.past .el-w1,.ec .el-bal li.past .el-w1 .d{color:var(--mut)}
.ec .el-bal li.live{background:color-mix(in srgb,var(--acc) 8%,transparent)}
/* the folded columns: icon strips */
.ec .el-rail{display:flex;flex-direction:column;align-items:center;gap:2px;padding:6px 0;background:var(--card);border:1px solid var(--line);border-radius:var(--er);overflow:auto;min-height:0;max-height:calc(var(--mdh) - 32px)}
.ec .el-rx{width:calc(100% - 8px);height:28px;border-radius:var(--er3);border:1px solid var(--line2);background:var(--soft);display:grid;place-items:center;color:var(--ink2);flex:none;margin-bottom:4px}
.ec .el-rx:hover{color:var(--ink)}
.ec .el-rh{font-size:var(--e11);color:var(--mut);margin:4px 0 2px}
.ec .el-ra{width:calc(100% - 8px);min-height:calc(var(--ef)*2.6);display:flex;flex-direction:column;align-items:center;justify-content:center;gap:1px;border-radius:var(--er3);position:relative;font-size:var(--e11);font-weight:600;color:var(--ink2);flex:none;--ebg:var(--card);text-align:center;padding:3px 0}
.ec .el-ra:hover{background:var(--soft);--ebg:var(--soft);color:var(--ink)}
.ec .el-ra.sel{background:var(--sel);box-shadow:inset 2px 0 0 var(--acc);--ebg:var(--sel);color:var(--ink)}
.ec .el-ra small{font-size:var(--e11);font-weight:500;color:var(--mut)}
.ec .el-v{writing-mode:vertical-rl;transform:rotate(180deg);font-size:var(--e11);white-space:nowrap;padding:4px 0}
.ec .el-v.acc{color:var(--acc)}
/* the week: one table, so the columns line up across every day */
.ec .el-lsec{--djh:calc(var(--ef)*3.2);background:var(--card);border:1px solid var(--line);border-radius:var(--er);min-width:0}
.ec .el-lsec.tall{--djh:calc(var(--ef)*4.5)}
.ec .el-dj{position:sticky;top:0;z-index:3;box-sizing:border-box;background:var(--card);border-radius:var(--er) var(--er) 0 0;display:grid;grid-template-columns:repeat(7,minmax(0,1fr));height:var(--djh);padding:4px 4px 0;gap:2px;border-bottom:1px solid var(--line)}
.ec .el-djb{display:flex;flex-direction:column;align-items:flex-start;gap:1px;min-width:0;padding:4px 6px 6px;border-radius:var(--er3) var(--er3) 0 0;white-space:nowrap;overflow:hidden;box-shadow:inset 0 -2px 0 transparent}
.ec .el-djb:hover{background:var(--soft)}
.ec .el-dn{font-size:var(--e12);font-weight:600;color:var(--ink2);line-height:1.35}
.ec .el-dn small{font-size:var(--e12);font-weight:500;color:var(--mut);margin-left:4px}
.ec .el-djb.past .el-dn,.ec .el-djb.past .el-dn small{color:var(--mut)}
.ec .el-djb.td{box-shadow:inset 0 -2px 0 var(--acc)}
.ec .el-djb.td .el-dn{color:var(--ink)}
.ec .el-djb.td .el-dn small{color:var(--acc)}
.ec .el-dc{display:flex;gap:7px;font-size:var(--e11);color:var(--ink2);align-items:center;line-height:1.3;min-height:calc(var(--ef)*1.1)}
.ec .el-lsec.tall .el-dc{flex-wrap:wrap;row-gap:0;align-content:flex-start}
.ec .el-dc>span{display:inline-flex;align-items:center;gap:3px}
.ec .el-djb.past .el-dc,.ec .el-djb.empty .el-dc{color:var(--mut)}
.ec table.el-et{width:100%;border-collapse:collapse;table-layout:fixed;font-size:var(--ef)}
.ec .el-et thead th{position:sticky;top:var(--djh);z-index:2;background:var(--card);border-bottom:1px solid var(--line2);font-size:var(--e11);font-weight:600;color:var(--mut);text-align:left;padding:5px 6px 6px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.ec .el-et th.n,.ec .el-et td.n{text-align:right}
.ec .el-et thead th.tm{padding-left:var(--epad)}
.ec .el-et thead th.pv{padding-right:var(--epad)}
.ec .el-et th.sp,.ec .el-et td.sp,.ec .el-et th.im{padding:0}
/* day header: the whole line folds the day */
.ec .el-et .el-dh>th{padding:0;text-align:left;font-weight:400;border-bottom:0}
.ec .el-dhb{display:flex;align-items:center;gap:8px;width:100%;min-height:calc(var(--ef)*2.8);padding:10px var(--epad) 6px 4px;min-width:0}
.ec .el-dhb:hover .el-dd{color:var(--ink)}
.ec .el-dhb .wt-chev{margin:0 2px}
.ec .el-day.fold .el-dhb .wt-chev{transform:rotate(-90deg)}
.ec .el-dd{font-size:var(--e15);font-weight:700;letter-spacing:-.01em;color:var(--ink);white-space:nowrap;flex:none}
.ec .el-dd small{font-size:var(--e15);font-weight:500;color:var(--ink2);margin-left:5px;letter-spacing:0}
.ec .el-tdt{font-size:var(--e11);font-weight:600;color:var(--acc);letter-spacing:.06em;text-transform:uppercase;flex:none}
.ec .el-ds{color:var(--ink2);font-size:var(--e12);white-space:nowrap;overflow:hidden;text-overflow:ellipsis;min-width:0;flex:1 1 0}
.ec .el-de{font-size:var(--e12);color:var(--mut);white-space:nowrap;overflow:hidden;text-overflow:ellipsis;min-width:0}
.ec .el-day.past .el-dd,.ec .el-day.past .el-dd small{color:var(--mut)}
.ec .el-day.td .el-dd{color:var(--ink)}
.ec .el-day.flash .el-dd{color:var(--acc)}
.ec .el-day.none .el-dhb{min-height:calc(var(--ef)*2.3);padding-top:6px;padding-bottom:4px;cursor:default}
.ec .el-day.none .el-dd,.ec .el-day.none .el-dd small{font-size:var(--ef);font-weight:600;color:var(--mut)}
.ec .el-day.none .wt-chev{visibility:hidden}
.ec .el-day+.el-day>.el-dh>th{border-top:1px solid var(--line2)}
.ec .el-day.fold>.el-r,.ec .el-day.fold>.el-nowr{display:none}
.ec .el-day.fold .el-dhb{padding-bottom:10px}
/* release rows: grouped by time, a hairline only between groups */
.ec .el-et td{padding:0 6px;height:calc(var(--ef)*2);vertical-align:middle;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;border-bottom:0}
.ec .el-et tr.g0>td{border-top:1px solid var(--line)}
.ec .el-dh+.el-r>td,.ec .el-dh+.el-nowr>td{border-top:0}
.ec .el-et td.tm{vertical-align:top;padding:6px 4px 0 var(--epad);font-weight:600;color:var(--ink);line-height:1.15;white-space:normal}
.ec .el-tw2{display:block;font-size:var(--e11);font-weight:500;color:var(--ink2);line-height:1.2}
.ec .el-et td.tm.nx,.ec .el-et td.tm.nx .el-tw2{color:var(--acc)}
.ec .el-et td.im{padding:0;text-align:center}
.ec .el-et td.im .el-gly{vertical-align:-1px}
.ec .el-et td.cc{font-weight:600;color:var(--ink2);padding-left:4px}
.ec .el-tk{color:var(--ink);font-weight:700}
.ec .el-et td.ev{white-space:normal;overflow-wrap:anywhere;line-height:1.3;padding-top:4px;padding-bottom:4px;color:var(--ink)}
.ec .el-r.hi td.ev{font-weight:600}
.ec .el-r.lo td.ev,.ec .el-r.hol td.ev{color:var(--ink2)}
.ec .el-ix{color:var(--mut);font-weight:400;font-size:var(--e12);margin-left:6px;white-space:nowrap}
.ec .el-tag{display:inline-block;font-size:var(--e11);font-weight:500;color:var(--mut);border:1px solid var(--line2);border-radius:9px;padding:0 6px;line-height:16px;margin-left:6px;white-space:nowrap;vertical-align:1px}
.ec .el-tag.el-wtag{border-style:dashed;color:var(--ink2)}
.ec .el-et td.ac{font-weight:700;color:var(--ink)}
.ec .el-et td.fc{color:var(--ink2)}
.ec .el-et td.pv{color:var(--mut);padding-right:var(--epad)}
.ec .el-et td.el-cap{color:var(--mut);padding-right:var(--epad);text-align:right}
.ec .el-cap b{color:var(--ink2);font-weight:600;margin-left:4px}
.ec .el-cap.big b{color:var(--ink)}
.ec .el-auc{white-space:nowrap}
.ec .el-auc i{font-style:normal;color:var(--mut);margin:0 3px}
.ec .el-auc small{font-size:inherit;color:inherit}
.ec .el-et.stk .el-auc{display:inline-flex;flex-direction:column;align-items:flex-end;line-height:1.15;vertical-align:middle}
.ec .el-et.stk .el-auc i{display:none}
.ec .el-et.stk .el-auc small{font-size:var(--e11);color:var(--mut)}
/* past rows keep their numbers readable: the actual stays bright, the rest step down one token */
.ec .el-r.past td.tm,.ec .el-r.past td.ev,.ec .el-r.past td.cc,.ec .el-r.past td.fc,.ec .el-r.past .el-tk,.ec .el-r.past .el-tw2{color:var(--mut)}
.ec .el-r.past td.ac{color:var(--ink2)}
.ec .el-r:hover>td:not(.tm){background:var(--soft)}
/* now: one line in today's list */
.ec .el-et .el-nowr>td{padding:0;height:calc(var(--ef)*2.2);border-top:0}
.ec .el-nwl{display:flex;align-items:flex-start;gap:10px;padding:4px var(--epad) 4px calc(var(--epad) - 4px);position:relative;min-width:0}
.ec .el-nwl::before{content:"";position:absolute;left:0;right:0;top:14px;border-top:1.5px solid var(--acc);z-index:0}
.ec .el-nwl>*{position:relative;z-index:1}
.ec .el-np{background:var(--accf);color:var(--ink);font-size:var(--e12);font-weight:700;padding:0 8px;border-radius:9px;line-height:20px;white-space:nowrap;flex:none}
.ec .el-nt{background:var(--card);padding:0 8px;font-size:var(--e12);line-height:20px;color:var(--ink2);white-space:normal;overflow-wrap:break-word;min-width:0}
.ec .el-nt b{color:var(--acc);font-weight:600}
.ec .el-nt em{font-style:normal;color:var(--ink);font-weight:600}
.ec .el-lmsg{padding:14px var(--epad);color:var(--mut);font-size:var(--e12);margin:0}
/* narrow windows: one column, the list first, both side columns open below it */
@media (max-width:900px){.ec.el{grid-template-columns:minmax(0,1fr)}.ec .el-side{position:static;max-height:none}.ec .el-main{order:1}.ec .el-lc{order:2}.ec .el-rc{order:3}}
@media (max-width:860px){.ec .el-dj{top:var(--mdtop)}.ec .el-et thead th{top:calc(var(--mdtop) + var(--djh))}}
@media (min-width:1800px){.ec.el{--ef:15px;--egap:8px;--epad:16px;--er:12px;--elc:280px;--erc:300px;--ercs:48px}}
/* END MARKET DESK CALENDAR LIST */
'''
R('/* END MARKET DESK WEEK TIMELINE */\n','/* END MARKET DESK WEEK TIMELINE */\n'+CSS)
# ---- 5. render(): the Claude panel's class from elAiHidden() (S.aiHide on every view but the Calendar with Focus on); mount the list after ecLoad
R('shell.classList.toggle("aihide",!!S.aiHide);','elFocusLeave();shell.classList.toggle("aihide",elAiHidden());')
R('if(S.view==="cal")ecLoad(false);if(S.view==="exec")exMount();','if(S.view==="cal"){ecLoad(false);elMount()}if(S.view==="exec")exMount();')
# ---- 6. Show Claude (data-act="aihide") while the Calendar's Focus hides the panel: Focus ends and the panel shows (never toggles it to hidden)
R('    case"aihide":S.aiHide=!S.aiHide;','    case"aihide":if(elAiShow())break;S.aiHide=!S.aiHide;')
# ---- 7. ecWeekRows: an optional impact set (default EC.imp: unchanged), and the company name kept on earnings rows
R('function ecWeekRows(){\n','function ecWeekRows(IM){IM=IM||EC.imp;\n')
R('    if(!EC.imp[imp]&&!auct)continue;\n','    if(!IM[imp]&&!auct)continue;\n')
R('  if(EC.imp.Earn&&(all||EC_IDX[a]))for(const c of EARN||[]){','  if(IM.Earn&&(all||EC_IDX[a]))for(const c of EARN||[]){')
R('ev:co+" ("+tk+") earnings",tk,ix:ixs,','ev:co+" ("+tk+") earnings",co,tk,ix:ixs,')
# ---- 8. helpers only the old table used
R('const EC_COL={High:"#e0301e",Medium:"#f08a24",Low:"#f3d33b",Holiday:"#b9bec7",Earn:"#7c5cff"};\n','')
CUT('const ecAmpm=t=>','<function ecNowNY(){','1fc73f3301d925fa879d6d09a221a7b9b3b1fa133c8029554e591f829eadd43a','')
# ---- 9. the tab: ecHtml, ecClick and their helpers (the 5-minute calendar re-read line is kept as it was)
JS=r'''/* ---------- MARKET DESK CALENDAR LIST (M10c, 16 Dec 2026): the Calendar tab as a reading list, built from the approved round 3 design (no chart) ----------
   Left: Markets, the asset filter as the Week tab's watchlist (All + every asset, badges, in the Week tab's order). Centre: the header (week switcher, Refresh,
   impact toggles, Focus), the app's notes, then one table for the week: a pinned day strip, pinned column heads, one section per day (folds to a line),
   the time once per group, the now line inside today. Right: Be active for the chosen asset (beActive, as before). Both sides fold to strips; Focus folds both.
   Data: ecWeekRows (EC.news / calweeks, earnings), beActive, wkGrade (order, bias, star), ecNowNY for now. Filters stay in sfpCal; this layout in mdCalUi.
   Focus (T-20) lives only while the Calendar is shown: it folds both columns and hides the Claude panel (elAiHidden, read by render()); sfpAiHide
   is never written; leaving the tab (elFocusLeave, from render()) or a reload ends it, with the columns as they were before it. */
const EL_KEY="mdCalUi",EL_SECS=["mkts","act"];
const EL={ui:{lc:true,rc:true,focus:false,pre:null,off:{},days:{}},ovr:{},auto:{},ovl:{},meas:{k:"",w:0},k:"",W:0,C:null,ro:null,roW:0,rz:0,sc:{lc:0,rc:0},tick:"",sig:""};
(function(){const U=EL.ui;let s=null;try{s=JSON.parse(localStorage.getItem(EL_KEY)||"null")}catch(e){s=null}
  /* first visit: as on the Week tab, the right column opens only from 1800 px */
  U.rc=(window.innerWidth||1440)>=1800;if(!s||typeof s!=="object"||Array.isArray(s))return;
  if(typeof s.lc==="boolean")U.lc=s.lc;if(typeof s.rc==="boolean")U.rc=s.rc;
  if(s.off&&typeof s.off==="object")for(const k of EL_SECS)if(s.off[k]===true)U.off[k]=true;
  if(s.days&&typeof s.days==="object"&&!Array.isArray(s.days))for(const k in s.days)if(/^\d{4}-\d\d-\d\d$/.test(k)&&typeof s.days[k]==="boolean")U.days[k]=s.days[k]})();
/* a day's fold is kept for six weeks either side of today; Focus is not saved: while it is on, the columns are saved as they were before it */
function elSave(){const t=nyToday(),lo=add(t,-42),hi=add(t,42),U=EL.ui;for(const k of Object.keys(U.days))if(k<lo||k>hi)delete U.days[k];
  const o={lc:U.focus&&U.pre?U.pre.lc:U.lc,rc:U.focus&&U.pre?U.pre.rc:U.rc,off:U.off,days:U.days};try{localStorage.setItem(EL_KEY,JSON.stringify(o))}catch(e){}}
/* the Claude panel is hidden by the app-wide setting, or by the Calendar's Focus while the Calendar is shown (render() reads this; T-20) */
function elAiHidden(){return !!S.aiHide||(S.view==="cal"&&!!EL.ui.focus)}
/* Focus belongs to the Calendar: render() on another tab ends it, and the columns come back as they were before it */
function elFocusLeave(){if(S.view==="cal"||!EL.ui.focus)return;const U=EL.ui,p=U.pre||{lc:U.lc,rc:U.rc};U.lc=p.lc;U.rc=p.rc;U.focus=false;U.pre=null;elSave()}
/* the Claude panel's column in the shell grid, read at run time (390 px today) */
function elAiW(){try{const t=getComputedStyle(shell).gridTemplateColumns.trim().split(/\s+(?![^(]*\))/),v=parseFloat(t[2]);return t.length>=3&&isFinite(v)&&v>0?v:390}catch(e){return 390}}
const EL_DN=["Sun","Mon","Tue","Wed","Thu","Fri","Sat"];
/* short names in a folded day: the Week tab's list, then what only the Calendar shows */
const EL_SHORT=WT_SHORT.concat([[/Bond Auction/,"Auction","Auction"],[/BOJ Policy Rate/,"BOJ Rate","BOJ"],[/PPI/,"PPI","PPI"],[/JOLTS/,"JOLTS","JOLTS"],[/Housing Starts/,"Housing Starts","Starts"],[/NAHB/,"NAHB","NAHB"],
  [/Business Inventories/,"Inventories","Inv."],[/Trade Balance/,"Trade Balance","Trade"],[/Durable Goods/,"Durable Goods","Durables"],[/OPEC/,"OPEC","OPEC"]]);
function elShort(r,pre){if(r.earn)return r.tk;const cc=pre&&r.ccy&&r.ccy!=="USD"&&r.ccy!=="All"?r.ccy+" ":"";
  for(const [re,s] of EL_SHORT)if(re.test(r.ev))return cc+s;return cc+r.ev.replace(/ (m\/m|q\/q|y\/y|3m\/y)$/,"").slice(0,16)}
const elOwn=a=>["USD"].concat((EC_OWN[a]||"").split(" ").filter(Boolean));
/* the Canadian flag, the one currency the Week tab's sprite does not draw (same muted colours) */
const EL_SPRITE='<svg class="el-sprite" aria-hidden="true" focusable="false" xmlns="http://www.w3.org/2000/svg"><symbol id="el-fl-ca" viewBox="0 0 20 20"><g clip-path="url(#wt-clip)"><rect width="20" height="20" fill="#D8DDE4"/><rect width="5" height="20" fill="#B4424C"/><rect x="15" width="5" height="20" fill="#B4424C"/><path d="M10 4.6l1.1 2.3 1.6-.6-.5 3 1.8-1.3.4 1.4 1.5-.2-.9 2 .7.6-3.2 1.7.3 1.6H9.2l.3-1.6-3.2-1.7.7-.6-.9-2 1.5.2.4-1.4 1.8 1.3-.5-3 1.6.6z" fill="#B4424C"/></g></symbol></svg>';
const EL_FL=Object.assign({CAD:"ca"},WT_CCY),elFl=c=>EL_FL[c]?(EL_FL[c]==="ca"?"el-fl-ca":"wt-fl-"+EL_FL[c]):"";
/* an asset's badge: the Week tab's, with the Canadian flag for a CAD pair */
function elBadge(a,sz){sz=sz||18;const h=wtBadge(a,sz);if(h.indexOf("wt-bdg0")<0)return h;const o='<svg class="wt-bdg" width="'+sz+'" height="'+sz+'" viewBox="0 0 18 18" aria-hidden="true">';
  const p=/^[A-Z]{6}$/.test(a)?[elFl(a.slice(0,3)),elFl(a.slice(3))]:[];
  if(p[0]&&p[1])return o+'<use href="#'+p[0]+'" width="13" height="13"/><circle class="wt-ring" cx="12.5" cy="12.5" r="6.2"/><use href="#'+p[1]+'" x="7" y="7" width="11" height="11"/></svg>';
  return o+'<circle cx="9" cy="9" r="9" class="wt-bdg0"/><text x="9" y="12" text-anchor="middle" font-size="8" class="wt-bdgt">'+esc(String(a).slice(0,2))+'</text></svg>'}
/* a currency's flag in the Cur. column; OPEC's "All" is a globe; a currency with no flag (ZAR) is its code alone */
function elCcy(c){if(elFl(c))return '<svg class="el-cb" width="16" height="16" viewBox="0 0 18 18" aria-hidden="true"><use href="#'+elFl(c)+'" width="18" height="18"/></svg>';
  if(c==="All")return '<svg class="el-cb el-glb" width="16" height="16" viewBox="0 0 18 18" aria-hidden="true"><circle class="o" cx="9" cy="9" r="8.2"/><path d="M4.4 9h9.2M9 4.4c-1.6 1.3-1.6 7.9 0 9.2M9 4.4c1.6 1.3 1.6 7.9 0 9.2"/><circle cx="9" cy="9" r="4.6"/></svg>';return ""}
/* impact glyphs: the shape carries the impact (High a filled diamond, Medium hollow, Low a small dot, Holiday a bar, Earnings a square, filled when $400B or more) */
function elGly(imp,S,st,big){S=S||12;const r=S*.4,f=v=>(+v).toFixed(1),dp=k=>"M0 "+f(-r*k)+"L"+f(r*k)+" 0L0 "+f(r*k)+"L"+f(-r*k)+" 0Z";let g;
  if(imp==="High")g='<path class="gh" d="'+dp(1)+'"/>';else if(imp==="Medium")g='<path class="gm" d="'+dp(.86)+'"/>';else if(imp==="Low")g='<path class="gl" d="'+dp(.55)+'"/>';
  else if(imp==="Holiday")g='<rect class="gd" x="'+f(-r*.95)+'" y="'+f(-r*.32)+'" width="'+f(r*1.9)+'" height="'+f(r*.64)+'" rx="1"/>';
  else{const s=r*.78;g='<rect class="ge'+(big?" big":"")+'" x="'+f(-s)+'" y="'+f(-s)+'" width="'+f(2*s)+'" height="'+f(2*s)+'" rx="1.5"/>'}
  return '<svg class="el-gly'+(st?" "+st:"")+'" width="'+S+'" height="'+S+'" viewBox="'+(-S/2)+" "+(-S/2)+" "+S+" "+S+'" aria-hidden="true">'+g+'</svg>'}
const EL_IMP=[["High","High"],["Medium","Medium"],["Low","Low"],["Holiday","Holiday"],["Earn","Earnings"]];
const EL_IMPT={High:"High impact",Medium:"Medium impact",Low:"Low impact",Holiday:"Bank holidays and other non-economic days",Earn:"Earnings reports (index assets and All)"};
const EL_ICO={l:'<path d="M7.5 2.5 4 6l3.5 3.5"/>',r:'<path d="M4.5 2.5 8 6l-3.5 3.5"/>'};
const elIco12=k=>'<svg viewBox="0 0 12 12" width="12" height="12" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'+EL_ICO[k]+'</svg>';
const EL_REF='<svg viewBox="0 0 16 16" width="14" height="14" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M13.5 8a5.5 5.5 0 1 1-1.6-3.9"/><path d="M12.2 1.8l-.2 2.6-2.6-.2"/></svg>';
const EL_FOC='<svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M2 6V2h4M14 6V2h-4M2 10v4h4M14 10v4h-4"/></svg>';
const EL_ALLG='<span class="el-allg"><svg viewBox="0 0 10 10" width="10" height="10" fill="currentColor" aria-hidden="true"><rect width="4" height="4" rx="1"/><rect x="6" width="4" height="4" rx="1"/><rect y="6" width="4" height="4" rx="1"/><rect x="6" y="6" width="4" height="4" rx="1"/></svg></span>';
const elBias=b=>b==="long"||b==="short"?'<svg class="el-bm" width="8" height="7" viewBox="0 0 8 7" aria-label="'+b+' bias"><path class="'+(b==="long"?"u":"d")+'" d="'+(b==="long"?"M4 0 8 7H0z":"M0 0h8L4 7z")+'"/></svg>':"";
/* auctions: the file gives "yield|bid-to-cover", read as "4.69% · 2.4×" */
const elVal=v=>{if(!/\|/.test(v||""))return esc(v);const [y,b]=v.split("|");return '<span class="el-auc" title="High yield '+esc(y)+'% · bid-to-cover '+esc(b)+'×">'+esc(y)+'%<i>·</i><small>'+esc(b)+'×</small></span>'};
const elValT=v=>/\|/.test(v||"")?v.split("|")[0]+"% · "+v.split("|")[1]+"×":v;
const elIn=m=>m<=0?"now":m<60?"in "+m+" min":m<1440?"in "+Math.floor(m/60)+" h"+(m%60?" "+(m%60)+" min":""):"in "+Math.floor(m/1440)+" d "+Math.floor((m%1440)/60)+" h";
const elRange=s0=>{const s1=add(s0,6);return(+s0.slice(8))+(s0.slice(5,7)!==s1.slice(5,7)?" "+MON[+s0.slice(5,7)-1]:"")+"\u2013"+(+s1.slice(8))+" "+MON[+s1.slice(5,7)-1]+" "+s1.slice(0,4)};
const elKey=r=>r.date+"|"+r.time+"|"+r.ccy+" "+r.ev;
const elSort=(x,y)=>x.date<y.date?-1:x.date>y.date?1:x.k<y.k?-1:x.k>y.k?1:0;
/* the rows: ecWeekRows as before; for USOIL with Low off, the low-impact releases that open a USOIL Be active window are added and tagged (EIA Crude Oil Inventories) */
function elRows(a){const rows=ecWeekRows();
  if(a==="USOIL"&&!EC.imp.Low){const W=beActive(a,add(EC.ws,1));if(W&&W.length){const keys=new Set(),have=new Set(rows.map(elKey));
    for(const w of W)for(const e of w.ev)keys.add(e.date+"|"+wtHm(e.t)+"|"+e.txt);
    const more=ecWeekRows(Object.assign({},EC.imp,{Low:1})).filter(r=>r.imp==="Low"&&!r.earn&&!have.has(elKey(r))&&keys.has(elKey(r)));
    if(more.length){more.forEach(r=>r.lowWin=true);rows.push(...more);rows.sort(elSort)}}}
  return rows}
/* the Week tab's watchlist order for the viewed week: picks, backups, the rest by score, then DXY */
function elOrder(mon){const R=wkGrade(mon),G=R.G,ranked=R.picks.concat(R.backups),rest=G.filter(g=>!g.ref&&ranked.indexOf(g)<0).sort((x,y)=>y.score-x.score);
  const L=ranked.concat(rest,G.filter(g=>g.ref)).map(g=>({a:g.a,b:g.b,star:!!(g.p&&g.p.star),grp:R.picks.indexOf(g)>=0?"pick":g.res[2]==="bk"?"bk":g.res[2]==="out"?"out":"ref"}));
  for(const a of assets())if(!L.some(x=>x.a===a))L.push({a,b:"",star:false,grp:"out"});return L}
/* one read of everything the tab shows */
function elCtx(){if(!EC.ws)EC.ws=ecSun(nyToday());
  const s0=EC.ws,mon=add(s0,1),today=nyToday(),now=ecNowNY(),a=EC.asset,fs=desk&&desk.fs;if(!fs)ecSub();
  const Wc=!fs&&EC.cw?EC.cw[s0]:null,have=fs?!!EC.news:!!Wc,rows=have?elRows(a):[],cur=ecSun(today),inWeek=s0===cur;
  const nowOk=/^\d{4}-\d\d-\d\d \d\d:\d\d$/.test(now),nowM=nowOk?(dt(now.slice(0,10)).getTime()-dt(s0).getTime())/6e4+(+now.slice(11,13))*60+(+now.slice(14,16)):null;
  rows.forEach(r=>{r.when=r.date+" "+r.k;r.timed=!!r.earn||/^\d\d:\d\d$/.test(r.time);r.dp=r.date<today||(r.date===today&&r.timed&&nowOk&&r.when<now)});
  const nx=inWeek?rows.find(r=>!r.dp&&r.timed):null;
  return{s0,s1:add(s0,6),mon,today,now,nowOk,nowM,a,all:a==="All",fs,Wc,have,rows,cur,inWeek,nextWhen:nx?nx.when:null,next:nx||null,days:[0,1,2,3,4,5,6].map(i=>add(s0,i)),order:elOrder(mon)}}
/* the chosen asset's Be active state now (this week), for the now line and the folded right column */
function elActNow(C){const a=C.a,W=beActive(a,add(C.cur,1)),n=C.now,nowM=C.nowOk?(dt(n.slice(0,10)).getTime()-dt(C.cur).getTime())/6e4+(+n.slice(11,13))*60+(+n.slice(14,16)):-1;
  if(W==null)return{k:"nocal",txt:C.fs?"Loading the calendar\u2026":"Not on this device yet",tip:C.fs?"Loading the calendar\u2026":"This week isn\u2019t on this device yet."};
  if(W.out)return{k:"out",txt:"Out this week",tip:"Out this week: no medium or high impact "+W.out+" news, so no "+a+" trades."};
  if(!W.length)return{k:"none",txt:"No windows this week",tip:"No medium or high impact releases for "+a+" this week."};
  const wd=w=>EL_DN[dt(w.a.d).getUTCDay()],live=W.find(w=>nowM>=w.s&&nowM<=w.e);
  if(live)return{k:"live",w:live,txt:"Open "+live.a.hm+"\u2013"+live.b.hm,tip:"Window open "+live.a.hm+"\u2013"+live.b.hm+" ET"};
  const nx=W.find(w=>w.s>nowM);if(nx)return{k:"nx",w:nx,txt:"Next "+(nx.a.d===C.today?"":wd(nx)+" ")+nx.a.hm,tip:"Next window "+wd(nx)+" "+nx.a.hm+"\u2013"+nx.b.hm+" ET"};
  return{k:"done",txt:"No windows left",tip:"No windows left this week."}}
/* the now line: what is open or next for the chosen asset, and the next release with these filters */
function elNowLine(C){const parts=[],hm=C.now.slice(11);
  if(!C.all){const s=elActNow(C),wd=w=>EL_DN[dt(w.a.d).getUTCDay()];
    parts.push(s.k==="live"?'<b>'+esc(C.a)+' window open '+s.w.a.hm+'\u2013'+s.w.b.hm+'</b>':s.k==="nx"?esc(C.a)+' next window <em>'+(s.w.a.d===C.today?"":wd(s.w)+" ")+s.w.a.hm+'</em>':
      esc(C.a)+" "+(s.k==="out"?"out this week":s.k==="done"?"has no windows left this week":s.k==="none"?"has no windows this week":"Be active: "+s.txt.toLowerCase()))}
  const r=C.next;if(r){const m=Math.round((dt(r.date).getTime()-dt(C.today).getTime())/6e4+(+r.k.slice(0,2))*60+(+r.k.slice(3))-((+hm.slice(0,2))*60+(+hm.slice(3))));
    const dn=r.date===C.today?"":EL_DN[dt(r.date).getUTCDay()]+" ";
    /* an earnings report has no exact time (the 09:29 / 16:01 sort keys are not times), so it gets no countdown */
    if(r.earn)parts.push('next release <em>'+esc(dn+r.tk+(r.time==="Before open"?" before the open":r.time==="After close"?" after the close":r.time?" "+r.time:""))+'</em>');
    else parts.push(!dn?'next release <em>'+esc(elIn(m))+'</em>':'next release <em>'+esc(dn+r.k)+'</em>, '+esc(elIn(m)))}
  else parts.push("no more releases this week with these filters");
  const t=parts.join(" \u00b7 ");return '<span class="el-np">Now '+esc(hm)+'</span><span class="el-nt">'+t.charAt(0).toUpperCase()+t.slice(1)+'</span>'}
/* a folded day reads as its results: the day's holidays, the medium and high releases (and USOIL's tagged Low ones) with their actual and the forecast
   beside it, then the day's earnings. A name with no result shows once (FOMC x3 reads FOMC); two results under one short name use their own names */
function elFoldSum(C,r){const pre=C.all||elOwn(C.a).length>1,H=r.filter(x=>x.imp==="Holiday").map(x=>(x.ccy&&x.ccy!=="All"?x.ccy+" ":"")+x.ev);
  const X=r.filter(x=>!x.earn&&(x.imp==="High"||x.imp==="Medium"||x.lowWin)).map(x=>({x,n:elShort(x,pre)})),cnt={};
  for(const o of X)if(o.x.ac)cnt[o.n]=(cnt[o.n]||0)+1;
  const L=[],seen=new Set();for(const o of X){const x=o.x,n=x.ac&&cnt[o.n]>1?(pre&&x.ccy&&x.ccy!=="USD"&&x.ccy!=="All"?x.ccy+" ":"")+x.ev.replace(/ (m\/m|q\/q|y\/y|3m\/y)$/,""):o.n;
    const t=n+(x.ac?" "+elValT(x.ac)+(x.fc?" (fc "+elValT(x.fc)+")":""):"");if(!seen.has(t)){seen.add(t);L.push(t)}}
  const e=r.filter(x=>x.earn).map(x=>x.tk);return H.concat(L,e.length?[e.join(" ")+" earnings"]:[]).join(" \u00b7 ")}
const elDayFolded=(C,d,r)=>!r.length?false:EL.ui.days[d]!=null?EL.ui.days[d]:C.inWeek&&d<C.today;
function elSetDay(d,open){const C=EL.C;if(!C)return;const def=C.inWeek&&d<C.today;if(open===!def)delete EL.ui.days[d];else EL.ui.days[d]=!open;elSave()}

/* ---- the shell: the side columns fold to strips when the list would be under 560 px, and both show below the list under 900 px.
   A column opened by hand (EL.ovr, one at a time) stays open and the other one folds for room; if the list would still be under 560 px
   (1440 with the Claude panel shown), the reopened column lays over the list instead of narrowing it. The main area's width is measured;
   before the first layout it comes from the shell's own columns (mdSideW, elAiW), read at run time. The column sizes are this block's CSS. ---- */
function elLayout(){const vw=window.innerWidth||1440,big=vw>=1800,U=EL.ui,narrow=vw<=900,lc=big?280:236,rc=big?300:256,lcs=56,rcs=big?48:40,g=big?8:6;
  let mw=main.clientWidth,pad;if(mw){const cs=getComputedStyle(main);pad=(parseFloat(cs.paddingLeft)||0)+(parseFloat(cs.paddingRight)||0)}
  else{mw=vw-(vw<=860?0:mdSideW())-(vw>=1281&&!elAiHidden()?elAiW():0);pad=2*Math.max(16,Math.min(28,vw*.02))}
  const cw=(l,r)=>mw-pad-(l?lc:lcs)-(r?rc:rcs)-2*g,fit=(l,r)=>cw(l,r)>=560;let L=U.lc,R=U.rc;const auto={},ovl={};
  if(narrow){L=true;R=true}else{
    if(R&&!fit(L,R)&&!EL.ovr.rc){R=false;auto.rc=1}if(L&&!fit(L,R)&&!EL.ovr.lc){L=false;auto.lc=1}
    if(L&&R&&!fit(L,R)){if(EL.ovr.lc){R=false;auto.rc=1}else{L=false;auto.lc=1}}
    if(L&&!fit(true,R))ovl.lc=1;if(R&&!fit(L&&!ovl.lc,true))ovl.rc=1}
  EL.auto=auto;EL.ovl=ovl;const c=Math.round(narrow?mw-pad:cw(L&&!ovl.lc,R&&!ovl.rc));
  return{lc:L,rc:R,ovl,narrow,cw:c,k:[L,R,!!ovl.lc,!!ovl.rc,narrow,mw,vw].join("|")}}
/* column widths from the list's own width (the numbers the design was checked at): the time and currency columns fit their longest label,
   the three numbers stay together (7.5 em at most), the event stops at 40 em and what is left goes to an empty spacer on the right */
function elCols(W){const f=wtF(),pad=f>=15?16:12,sm=f*.846,tw=wtTw;
  const tm=Math.ceil(pad+Math.max(tw("Tentative",sm,500),tw("Before",f,600),tw("00:00",f,600))+6);
  const im=Math.round(f*1.8),cc=Math.ceil(4+Math.max(16+6+tw("USD",f,600),tw("ORCL",f,700))+8);
  const nm=Math.round(W<760?f*4.8:Math.max(f*4.8,Math.min(f*7.5,W*.1))),pv=nm+(pad-6);
  let ev=W-tm-im-cc-2*nm-pv,sp=0;const cap=Math.round(f*40);if(ev>cap){sp=ev-cap;ev=cap}
  return{tm,im,cc,nm,pv,ev,sp,W,f,pad,stack:nm<tw("4.69%",f,400)+tw(" \u00b7 ",f)+tw("2.4\u00d7",f,400)+12}}

/* ---- header and notes ---- */
/* the header's one-row width (the CSS sizes below plus the words at the tab's type size); wider than the list, it takes two rows: the impact toggles drop below */
function elHeadW(C){const f=wtF(),s12=f*.923,tw=wtTw;
  return 8+5*8+tw("Calendar",f*1.154,700)+(26+12+2+tw("This week",f,500)+26+2)+tw(elRange(C.s0),f,600)+4+tw("ET",s12,500)+(31+tw(EC.loading?"Loading\u2026":"Refresh",s12))+
    EL_IMP.reduce((s,[k,l])=>s+31+tw(l,s12,500),0)+4*2+(38+tw("Focus",s12,500))+16}
function elHead(C,W){const busy=EC.loading,thisWk=C.inWeek;
  const rt=C.fs?"Read the calendar files again (the app also does this every 5 minutes).\n"+dkCalPath()+"\n"+ecEarnPath():"Show the latest copy of the calendar from your Mac.";
  return '<div class="el-ch'+(elHeadW(C)>W?" two":"")+'"><h1 title="All times are New York time (ET)">Calendar</h1>'+
    '<div class="el-sw" role="group" aria-label="Week"><button type="button" class="el-bt el-icb" data-cx="wk" data-n="-7" aria-label="Previous week">'+elIco12("l")+'</button><button type="button" class="el-bt el-tw" data-cx="wk" data-n="0" aria-pressed="'+thisWk+'">This week</button><button type="button" class="el-bt el-icb" data-cx="wk" data-n="7" aria-label="Next week">'+elIco12("r")+'</button></div>'+
    '<span class="el-wkl" title="New York time (ET)">'+esc(elRange(C.s0))+'<small>ET</small></span>'+
    '<button type="button" class="el-bt el-rf'+(busy?" busy":"")+'" data-cx="reload" title="'+esc(rt)+'">'+EL_REF+'<span>'+(busy?"Loading\u2026":"Refresh")+'</span></button>'+
    '<div class="el-imps" role="group" aria-label="Impact">'+EL_IMP.map(([k,l])=>'<button type="button" class="el-bt el-imp" data-cx="imp" data-k="'+k+'" aria-pressed="'+(EC.imp[k]?"true":"false")+'" title="'+esc(EL_IMPT[k])+'">'+elGly(k,12)+l+'</button>').join("")+'</div>'+
    '<button type="button" class="btn sm el-fx" data-cx="focus" aria-pressed="'+EL.ui.focus+'" title="Fold both side columns and hide the Claude panel on this tab; press again to bring them back">'+EL_FOC+'Focus</button></div>'}
/* the app's own lines, word for word, each only when it applies: the asset note, the error line, the note about the copy from the Mac */
function elNotes(C){const a=C.a,W=C.Wc;
  const sync=C.fs?"":EC.cw==null?"Loading the calendar\u2026":W?"Copied from your Mac "+new Date(W.at).toLocaleString([], {weekday:"short",hour:"numeric",minute:"2-digit"})+". It updates whenever the SFP Journal app is open on your Mac.":"This week isn't on this device yet. Open the SFP Journal app on your Mac once and it will appear here.";
  const h=(!C.all?'<p class="el-an">'+esc(a)+' shows '+esc(elOwn(a).join(" and "))+' news'+(a==="USOIL"?", OPEC meetings":"")+(EC_AUCT[a]?", US Treasury auctions":"")+(EC_IDX[a]?" and "+esc(a)+" earnings":"")+'.</p>':"")+
    (EC.err?'<p class="el-ne">'+esc(EC.err)+'</p>':"")+(sync?'<p class="el-ns">'+esc(sync)+'</p>':"");
  return h?'<div class="el-notes">'+h+'</div>':""}

/* ---- the list ---- */
function elList(C,W){const c=elCols(W),rows=C.rows,a=C.a,tall=c.W<700,NC=8;EL.W=W;
  const dj='<div class="el-dj" role="group" aria-label="Jump to a day">'+C.days.map((d,i)=>{const r=rows.filter(x=>x.date===d),n=k=>r.filter(x=>x.imp===k).length,pd=C.inWeek&&d<C.today;
    const cnt=["High","Medium","Low","Earn"].filter(k=>n(k)).map(k=>'<span title="'+n(k)+" "+(k==="Earn"?"earnings":k.toLowerCase()+" impact")+'">'+elGly(k,9,pd?"past":"")+n(k)+'</span>').join("")||(n("Holiday")?'<span title="Holiday">'+elGly("Holiday",9)+'</span>':"");
    return '<button type="button" class="el-bt el-djb'+(d===C.today?" td":"")+(pd?" past":"")+(r.length?"":" empty")+'" data-cx="jump" data-d="'+d+'" aria-label="'+esc(EL_DN[i]+" "+(+d.slice(8))+" "+MON[+d.slice(5,7)-1]+": "+(r.length?r.length+(r.length===1?" item":" items"):"nothing")+" with these filters")+'"><span class="el-dn">'+EL_DN[i]+'<small>'+(+d.slice(8))+'</small></span><span class="el-dc">'+(cnt||'<span class="m">\u2013</span>')+'</span></button>'}).join("")+'</div>';
  const open='<section class="el-lsec'+(tall?" tall":"")+'" aria-label="The week\u2019s news and earnings">';
  if(!C.have)return open+dj+'<p class="el-lmsg">'+(C.fs?"Loading the calendar\u2026":"No calendar for this week here yet.")+'</p></section>';
  const head='<thead><tr><th class="tm" scope="col">Time</th><th class="im" scope="col" aria-label="Impact" title="Impact"></th><th scope="col">Cur.</th><th scope="col">Event</th><th class="n" scope="col">Actual</th><th class="n" scope="col">Forecast</th><th class="n pv" scope="col">Previous</th><th class="sp" aria-hidden="true"></th></tr></thead>';
  const cg='<colgroup><col style="width:'+c.tm+'px"><col style="width:'+c.im+'px"><col style="width:'+c.cc+'px"><col><col style="width:'+c.nm+'px"><col style="width:'+c.nm+'px"><col style="width:'+c.pv+'px"><col style="width:'+c.sp+'px"></colgroup>';
  const nowRow='<tr class="el-nowr"><td colspan="'+NC+'"><div class="el-nwl">'+(C.nowOk?elNowLine(C):"")+'</div></td></tr>';
  let body="",nowDone=!C.inWeek||!C.nowOk;
  C.days.forEach((d,i)=>{const r=rows.filter(x=>x.date===d),folded=elDayFolded(C,d,r),past=C.inWeek?d<C.today:C.s0<C.cur,fs1=folded?elFoldSum(C,r):"";
    body+='<tbody class="el-day'+(folded?" fold":"")+(d===C.today?" td":"")+(past?" past":"")+(r.length?"":" none")+'" id="ec-'+d+'"><tr class="el-dh"><th colspan="'+NC+'" scope="rowgroup">'+
      '<button type="button" class="el-bt el-dhb" data-cx="day" data-d="'+d+'"'+(r.length?' aria-expanded="'+(!folded)+'"':' aria-disabled="true"')+'>'+WT_CHEV+
      '<span class="el-dd">'+EL_DN[i]+'<small>'+(+d.slice(8))+" "+MON[+d.slice(5,7)-1]+(i===0&&r.length&&r.every(x=>x.timed&&x.time>="17:00")?" \u00b7 evening":"")+'</small></span>'+(d===C.today?'<span class="el-tdt">Today</span>':"")+
      (folded?'<span class="el-ds" title="'+esc(fs1)+'">'+esc(fs1)+'</span>':"")+(r.length?"":'<span class="el-de">No '+(C.all?"events":"events for "+esc(a))+' with these filters</span>')+'</button></th></tr>';
    /* one group per time label, so a time shows once on the rail */
    const G=[];for(const x of r){const g=G[G.length-1],lab=x.earn?x.time:x.timed?x.k:x.time;if(g&&g.lab===lab)g.rows.push(x);else G.push({lab,rows:[x]})}
    for(const g of G){const x0=g.rows[0];
      if(!nowDone&&d===C.today&&x0.timed&&!x0.dp){body+=nowRow;nowDone=true}
      const nx=C.nextWhen&&x0.when===C.nextWhen&&x0.timed,tl=x0.earn?(x0.time==="Before open"?'Before<span class="el-tw2">open</span>':x0.time==="After close"?'After<span class="el-tw2">close</span>':esc(x0.time)):x0.timed?esc(x0.k):'<span class="el-tw2">'+esc(x0.time==="All Day"?"All day":x0.time)+'</span>';
      g.rows.forEach((x,j)=>{
        const it=x.earn?(x.big?"Earnings, a large report ($400B or more)":"Earnings"):x.imp==="Holiday"?"Holiday":x.imp+" impact";
        const cc=x.earn?'<span class="el-tk">'+esc(x.tk)+'</span>':elCcy(x.ccy)+esc(x.ccy);
        const name=x.earn?esc(x.co||x.tk)+' earnings<span class="el-ix">'+esc(x.ix.join(" \u00b7 "))+'</span>':esc(x.ev)+(x.auct?'<span class="el-tag">auction</span>':"")+(x.lowWin?'<span class="el-tag el-wtag" title="Low impact, shown with Low off because it opens a USOIL Be active window">Low</span>':"");
        const nums=x.earn?'<td class="el-cap'+(x.big?" big":"")+'" colspan="3" title="Market cap">'+(x.fc?'cap<b>'+esc(x.fc.replace(/^cap /,""))+'</b>':"")+'</td>':
          '<td class="n ac">'+elVal(x.ac)+'</td><td class="n fc">'+elVal(x.fc)+'</td><td class="n pv">'+elVal(x.pv)+'</td>';
        body+='<tr class="el-r'+(j===0?" g0":"")+(x.dp?" past":"")+(x.imp==="High"||(x.earn&&x.big)?" hi":"")+(x.imp==="Low"?" lo":"")+(x.imp==="Holiday"?" hol":"")+(x.earn?" earn":"")+'">'+
          (j===0?'<td class="tm'+(nx?" nx":"")+'" rowspan="'+g.rows.length+'">'+tl+'</td>':"")+
          '<td class="im" title="'+esc(it)+'">'+elGly(x.imp,x.earn?11:12,nx?"nx":x.dp?"past":"",x.earn&&x.big)+'</td><td class="cc">'+cc+'</td><td class="ev" title="'+esc(x.ev)+'">'+name+'</td>'+nums+'<td class="sp"></td></tr>'})}
    if(!nowDone&&d===C.today){body+=nowRow;nowDone=true}
    body+='</tbody>'});
  return open+dj+'<table class="el-et'+(c.stack?" stk":"")+'">'+cg+head+body+'</table></section>'}

/* ---- left: Markets (the asset filter) ---- */
function elSec(id,o){const off=!!EL.ui.off[id];
  return '<section class="el-sec'+(off?" off":"")+'" id="el-s-'+id+'"><div class="el-sh"><h2 class="el-shd"><button type="button" class="el-bt el-st" data-cx="tog" data-s="'+id+'" aria-expanded="'+(!off)+'" aria-controls="el-b-'+id+'">'+WT_CHEV+o.title+'</button></h2>'+
    (o.meta?'<span class="el-sm">'+o.meta+'</span>':"")+(o.sum?'<span class="el-ss">'+o.sum+'</span>':"")+'<span class="el-sx">'+o.extra+'</span></div><div class="el-sb" id="el-b-'+id+'">'+o.body+'</div></section>'}
const elColx=(c,narrow)=>narrow?"":'<button type="button" class="el-bt el-colx" data-cx="col" data-c="'+c+'" data-o="0" aria-expanded="true" aria-label="'+(c==="lc"?"Fold the markets column to icons":"Fold the Be active column to icons")+'" title="Fold to icons">'+wtIco(c==="lc"?WT_OUT:WT_IN)+'</button>';
function elNote(a){return a+" shows "+elOwn(a).join(" and ")+" news"+(a==="USOIL"?", OPEC meetings":"")+(EC_AUCT[a]?", US Treasury auctions":"")+(EC_IDX[a]?" and "+a+" earnings":"")+"."}
function elMkts(C,L){let prev="",h='<button type="button" class="el-bt el-wl all'+(C.all?" sel":"")+'" data-cx="asset" data-a="All" aria-pressed="'+C.all+'" title="Every currency and every earnings report">'+EL_ALLG+'<span class="el-s1"><span class="el-sym">All markets</span></span></button>';
  for(const x of C.order){const sel=C.a===x.a,gb=prev&&x.grp!==prev;prev=x.grp;
    h+='<button type="button" class="el-bt el-wl'+(gb?" grp":"")+(sel?" sel":"")+'" data-cx="asset" data-a="'+esc(x.a)+'" aria-pressed="'+sel+'" title="'+esc(elNote(x.a))+'">'+elBadge(x.a)+
      '<span class="el-s1"><span class="el-sym">'+esc(x.a)+'</span>'+elBias(x.b)+'<span class="el-star'+(x.star?" on":"")+'" title="'+(x.star?"Starred":"Not starred")+'">'+wtStar(x.star)+'</span></span></button>'}
  return elSec("mkts",{title:"Markets",sum:esc(C.all?"All markets":C.a),extra:elColx("lc",L.narrow),body:h})}
function elLeftRail(C){
  return '<nav class="el-rail" aria-label="Markets, folded"><button type="button" class="el-bt el-rx" data-cx="col" data-c="lc" data-o="1" aria-expanded="false" aria-label="Expand the markets column" title="Expand'+(EL.auto.lc?" (folded for room: the centre would be under 560 px)":"")+'">'+wtIco(WT_IN)+'</button><span class="el-rh">Markets</span>'+
    '<button type="button" class="el-bt el-ra'+(C.all?" sel":"")+'" data-cx="asset" data-a="All" aria-pressed="'+C.all+'" aria-label="All markets" title="All markets">'+EL_ALLG+'<small>All</small></button>'+
    C.order.map(x=>'<button type="button" class="el-bt el-ra'+(C.a===x.a?" sel":"")+'" data-cx="asset" data-a="'+esc(x.a)+'" aria-pressed="'+(C.a===x.a)+'" aria-label="'+esc(x.a)+'" title="'+esc(elNote(x.a))+'">'+elBadge(x.a,20)+'<small>'+esc(wtCode(x.a))+'</small></button>').join("")+'</nav>'}

/* ---- right: Be active (beActive, the same words and the same Now / Next as before) ---- */
/* another week than this one: its Be active state for the folded strip (no now in it) */
function elActWeek(C){const a=C.a,W=beActive(a,C.mon),wd=w=>EL_DN[dt(w.a.d).getUTCDay()];
  if(W==null)return{k:"nocal",txt:C.fs?"Loading the calendar\u2026":"Not on this device yet",tip:C.fs?"Loading the calendar\u2026":"That week isn\u2019t on this device yet."};
  if(W.out)return{k:"out",txt:"Out that week",tip:"Out that week: no medium or high impact "+W.out+" news, so no "+a+" trades."};
  if(!W.length)return{k:"none",txt:"No windows that week",tip:"No medium or high impact releases for "+a+" that week."};
  return{k:"wk",txt:W.length+(W.length===1?" window":" windows"),tip:W.length+(W.length===1?" window":" windows")+" that week ("+elRange(C.s0)+"): "+W.map(w=>wd(w)+" "+w.a.hm+"\u2013"+w.b.hm).join(", ")}}
function elAct(C,L){const a=C.a;let body,sum;const head='<p class="el-bah">ET \u00b7 30 minutes before each medium or high impact release</p>';
  if(C.all){body='<div class="el-st2"><p class="el-bah">Pick a market in Markets to see when to be active for it this week.</p></div>';sum="pick a market"}
  else{const W=beActive(a,C.mon);
    if(W==null){body='<div class="el-st2">'+head+'<p class="el-evr">'+(C.fs?"Loading the calendar\u2026":"Open the SFP Journal app on your Mac once to load this week\u2019s calendar.")+'</p></div>';sum=C.fs?"loading":"not on this device yet"}
    else if(W.out){body='<div class="el-st2">'+head+'<p class="el-evr"><b>Out this week</b> \u00b7 no medium or high impact '+esc(W.out)+' news, so no '+esc(a)+' trades.</p></div>';sum="out this week"}
    else if(!W.length){body='<div class="el-st2">'+head+'<p class="el-evr">No medium or high impact releases for '+esc(a)+' this week.</p></div>';sum="no windows"}
    else{const nowM=C.nowM==null?-1:C.nowM;let nextDone=false;
      const li=W.map(w=>{const live=nowM>=w.s&&nowM<=w.e,past=nowM>w.e,nx=!live&&!past&&!nextDone;if(nx)nextDone=true;
        return '<li class="'+(live?"live":past?"past":"")+'"><span class="el-w1"><span class="d">'+EL_DN[dt(w.a.d).getUTCDay()]+'</span>'+w.a.hm+'\u2013'+w.b.hm+(live?' <span class="el-tg2 now">Now</span>':nx?' <span class="el-tg2">Next</span>':"")+'</span><small>'+w.ev.map(e=>'<i class="'+(e.imp==="High"?"hi":"md")+'"></i>'+esc(e.txt)).join(" \u00b7 ")+'</small></li>'}).join("");
      body='<div class="el-st2">'+head+'<ul class="el-bal">'+li+'</ul></div>';sum=C.inWeek?elActNow(C).tip:W.length+(W.length===1?" window":" windows")}}
  return elSec("act",{title:"Be active",meta:C.all?"":elBadge(a,14)+" "+esc(a),sum:esc(sum),extra:elColx("rc",L.narrow),body})}
function elRightRail(C){const s=C.all?null:C.inWeek?elActNow(C):elActWeek(C);
  return '<nav class="el-rail" aria-label="Be active, folded"><button type="button" class="el-bt el-rx" data-cx="col" data-c="rc" data-o="1" aria-expanded="false" aria-label="Expand the Be active column" title="Expand'+(EL.auto.rc?" (folded for room: the centre would be under 560 px)":"")+'">'+wtIco(WT_OUT)+'</button>'+
    '<button type="button" class="el-bt el-ra" data-cx="open" data-s="act" aria-label="'+esc("Be active"+(s?": "+s.tip:": pick a market"))+'" title="'+esc("Be active"+(s?": "+s.tip:": pick a market"))+'"><svg class="el-i" viewBox="0 0 16 16" width="16" height="16" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="8" cy="8" r="6"/><path d="M8 4.8V8l2.2 1.4"/></svg>'+
    '<span class="el-v'+(s&&s.k==="live"?" acc":"")+'">'+esc(!s?"Be active: pick a market":s.txt)+'</span></button></nav>'}

/* ---- the tab ---- */
function ecHtml(){
  const C=EL.C=elCtx(),L=elLayout();EL.k=L.k;EL.tick=C.now;EL.sig=elSig(C);
  const W=EL.meas.k===L.k&&EL.meas.w?EL.meas.w:Math.max(300,L.cw-2);
  return '<section class="ec el'+(L.lc&&!L.ovl.lc?"":" el-lc-off")+(L.rc&&!L.ovl.rc?"":" el-rc-off")+(L.ovl.lc?" el-lc-ovl":"")+(L.ovl.rc?" el-rc-ovl":"")+(L.narrow?" el-narrow":"")+(EL.ui.focus?" el-focus-on":"")+'" aria-label="Calendar">'+WT_SPRITE+EL_SPRITE+
    '<aside class="el-side el-lc'+(L.ovl.lc?" el-ovl":"")+'" aria-label="Markets">'+(L.lc?'<div class="el-full">'+elMkts(C,L)+'</div>':elLeftRail(C))+'</aside>'+
    '<div class="el-main">'+elHead(C,W)+elNotes(C)+elList(C,W)+'</div>'+
    '<aside class="el-side el-rc'+(L.ovl.rc?" el-ovl":"")+'" aria-label="Be active">'+(L.rc?'<div class="el-full">'+elAct(C,L)+'</div>':elRightRail(C))+'</aside></section>'}
/* what the minute tick may change besides the now line's words: the day, which releases are past, the next release, the asset's window state */
function elSig(C){const s=C.all||!C.inWeek?null:elActNow(C);return [C.today,C.s0,C.nextWhen,C.rows.map(r=>r.dp?1:0).join(""),s?s.k+(s.w?s.w.a.d+s.w.a.hm:""):""].join("|")}
/* after the tab is in the page: size the list to its real width once, keep the side columns' scroll, and follow the window's size */
function elMount(){const sec=main.querySelector(".ec.el .el-lsec");elScrollBack();
  if(sec&&sec.clientWidth&&EL.C){const w=sec.clientWidth,h=main.querySelector(".ec.el .el-ch");EL.meas={k:EL.k,w};if(h)h.classList.toggle("two",elHeadW(EL.C)>w);
    if(Math.abs(w-EL.W)>1){const t=document.createElement("div");t.innerHTML=elList(EL.C,w);sec.replaceWith(t.firstChild)}}
  if(!EL.ro&&typeof ResizeObserver!=="undefined"){EL.ro=new ResizeObserver(en=>{if(S.view!=="cal")return;const w=Math.round(en[0].contentRect.width);if(w&&w!==EL.roW){const first=!EL.roW;EL.roW=w;if(first)return;clearTimeout(EL.rz);EL.rz=setTimeout(elRefresh,40)}});EL.ro.observe(main)}}
function elRefresh(){if(S.view!=="cal")return;elPaint()}
if(typeof ResizeObserver==="undefined")window.addEventListener("resize",()=>{if(S.view!=="cal")return;clearTimeout(EL.rz);EL.rz=setTimeout(elRefresh,80)});
main.addEventListener("scroll",e=>{const t=e.target;if(S.view==="cal"&&t&&t.classList&&t.classList.contains("el-full")){const k=t.parentNode&&t.parentNode.classList.contains("el-rc")?"rc":"lc";EL.sc[k]=t.scrollTop}},true);
function elScrollBack(){for(const k of ["lc","rc"]){const el=main.querySelector(".ec.el .el-"+k+" .el-full");if(el&&EL.sc[k]&&el.scrollTop!==EL.sc[k])el.scrollTop=EL.sc[k]}}
/* re-render and keep the keyboard where it was (the button with the same data-cx and target): elRender for a click (the app's render()),
   elPaint for the tab alone (a resize, or the minute tick when more than the now line changed) */
function elFocusQ(){const a=document.activeElement;let q=null;
  if(a&&main.contains(a)&&a.dataset&&a.dataset.cx){q='[data-cx="'+a.dataset.cx+'"]';for(const k of ["n","k","a","d","c","s"])if(a.dataset[k]!=null)q+='[data-'+k+'="'+String(a.dataset[k]).replace(/["\\]/g,"\\$&")+'"]'}
  return q?{q,cx:a.dataset.cx,c:a.dataset.c}:null}
function elFocusBack(f){if(!f)return;const b=main.querySelector(f.q)||(f.cx==="col"?main.querySelector('[data-cx="col"][data-c="'+f.c+'"]'):null);if(b)b.focus()}
function elRender(){const f=elFocusQ();render();elFocusBack(f)}
function elPaint(){if(S.view!=="cal"||!S.loaded)return;const f=elFocusQ();main.innerHTML=ecHtml();elMount();elFocusBack(f)}
/* each minute, only while the Calendar is shown: the now line's words in place; the tab again only when a release passed, the day or the window state changed */
function elTick(){if(S.view!=="cal"||!S.loaded||document.hidden||!EL.C)return;const now=ecNowNY();if(now===EL.tick)return;
  const C=elCtx();if(elSig(C)!==EL.sig){elPaint();return}
  EL.C=C;EL.tick=C.now;const nl=main.querySelector(".ec.el .el-nwl");if(nl&&C.inWeek&&C.nowOk)nl.innerHTML=elNowLine(C)}
setInterval(elTick,60000);document.addEventListener("visibilitychange",elTick);
setInterval(()=>{if(desk&&desk.fs&&S.loaded)ecLoad(true)},5*60e3);setTimeout(function t(){if(!S.loaded)return setTimeout(t,1000);if(desk&&desk.fs)ecLoad(true)},1500);
/* the day strip: the main area scrolls above 860 px; at 860 px and narrower it does not (overflow visible) and the page scrolls, under the pinned top bar */
function elJump(d){const tb=document.getElementById("ec-"+d);if(!tb)return;const sec=tb.closest(".el-lsec"),dj=sec&&sec.querySelector(".el-dj"),th=sec&&sec.querySelector(".el-et thead");
  const off=(dj?dj.offsetHeight:0)+(th?th.offsetHeight:0);let ms=false;try{ms=main.scrollHeight>main.clientHeight+1&&getComputedStyle(main).overflowY!=="visible"}catch(e){}
  if(ms){const y=tb.getBoundingClientRect().top-main.getBoundingClientRect().top+main.scrollTop-off;if(main.scrollTo)main.scrollTo({top:Math.max(0,y),behavior:"smooth"});else main.scrollTop=Math.max(0,y)}
  else{const tp=document.getElementById("mdtop");let bar=0;try{bar=tp&&getComputedStyle(tp).position==="sticky"?tp.offsetHeight:0}catch(e){}
    const y=tb.getBoundingClientRect().top+(window.scrollY||window.pageYOffset||0)-off-bar;window.scrollTo({top:Math.max(0,y),behavior:"smooth"})}
  tb.classList.add("flash");setTimeout(()=>tb.classList.remove("flash"),1200)}
function ecClick(b){const d=b.dataset,U=EL.ui;
  if(d.cx==="imp"){EC.imp[d.k]=EC.imp[d.k]?0:1;ecSave();elRender();return}
  if(d.cx==="asset"){EC.asset=d.a;ecSave();elRender();return}
  if(d.cx==="wk"){EC.ws=+d.n?add(EC.ws,+d.n):ecSun(nyToday());elRender();return}
  if(d.cx==="reload"){if(desk&&desk.fs)ecLoad(true);elRender();return}
  if(d.cx==="jump"){const tb=document.getElementById("ec-"+d.d);if(tb&&tb.classList.contains("fold")){elSetDay(d.d,true);elRender()}elJump(d.d);return}
  if(d.cx==="day"){if(b.getAttribute("aria-disabled")==="true")return;const tb=document.getElementById("ec-"+d.d);elSetDay(d.d,!!(tb&&tb.classList.contains("fold")));elRender();return}
  if(d.cx==="tog"){if(U.off[d.s])delete U.off[d.s];else U.off[d.s]=true;elSave();elRender();return}
  if(d.cx==="col"){const open=d.o==="1",c=d.c;if(open)EL.ovr={[c]:true};if(!open)delete EL.ovr[c];U[c]=open;if(open&&U.focus){U.focus=false;U.pre=null}elSave();elRender();return}
  if(d.cx==="focus"){if(U.focus){const p=U.pre||{lc:true,rc:(window.innerWidth||1440)>=1800};U.lc=p.lc;U.rc=p.rc;U.focus=false;U.pre=null}
    else{U.pre={lc:U.lc,rc:U.rc};U.lc=false;U.rc=false;U.focus=true;EL.ovr={}}
    elSave();elRender();return}
  if(d.cx==="open"){if(U.off[d.s])delete U.off[d.s];EL.ovr={rc:true};U.rc=true;if(U.focus){U.focus=false;U.pre=null}elSave();elRender();const el=document.getElementById("el-s-"+d.s);if(el&&el.scrollIntoView)el.scrollIntoView({block:"nearest"});return}}
/* the app's Show Claude while the Calendar's Focus hides the panel: Focus ends (the columns stay as they are) and the panel shows */
function elAiShow(){if(S.view!=="cal"||!EL.ui.focus)return false;EL.ui.focus=false;EL.ui.pre=null;elSave();if(S.aiHide){S.aiHide=false;try{localStorage.setItem("sfpAiHide","")}catch(x){}}return true}
'''
CUT('function ecHtml(){','</* ---------- start ---------- */','19f80773e3dab5f8d407523eea729f613a7b4df413cd731d137c158603e5a93f',JS)
if '\nsetInterval(()=>{if(desk&&desk.fs&&S.loaded)ecLoad(true)},5*60e3);' not in s: sys.exit('the 5-minute calendar re-read line is missing')
out=s.encode('utf-8'); open(P,'wb').write(out)
print('M10c applied; sha256',hashlib.sha256(out).hexdigest())

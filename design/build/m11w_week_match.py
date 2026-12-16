"""M11W (DECISIONS T-24): the Week tab matches the approved design C round 3b (the approved mockup "Direction C, round 3b") at 1440 px.
Source: Tarun, 16 Dec 2026, "it doesn't look like that at all ... crucial fix". Applies to app/market-desk.html only.
Base: main 2c7273d (M11, ff0a7bc6...). Asserts the base SHA, refuses to run twice, every replacement is exact-count; any miss stops the
script. Prints the result SHA.

What changes (the Week tab, view "plan", only):
  1 The shell's left card column (#side, sideHtml) is hidden on the Week tab above 860 px and its width goes to the main area: render()
    toggles class wkw on #shell while S.view==="plan"; CSS (own <style> block "MARKET DESK M11W", inside @media(min-width:861px)) gives
    .shell.wkw.dkwide one column and hides .shell.wkw .side. Every other tab keeps the side column exactly as before. At 860 px and below
    the shell is one stacked column on every tab and the top bar's Month button shows the side's calendar, so the Week tab keeps the side
    there (no dead Month button). sideHtml() still renders on the Week tab (its output is unchanged; it is only not shown).
    mdSideW() returns 0 on the Week tab (no side column beside the main area at any width), so wtCentreW() and the lane / chart widths
    are measured against the full window.
  2 A Month card under Markets in the Week tab's left column (design C "Month · December 2026"): a collapsible section (id "month",
    added to WT_SECS, so its state is kept in mdWeekUi.off like the others), the month name, previous / next month buttons on the existing
    data-mon handler (S.month, as the side calendar's arrows), the same four stats as the side column (Month, Trades, Win rate, Avg trade)
    from one shared helper mdMonth() that sideHtml() now uses too (same filter, same stats(); sideHtml's output is byte-identical), the
    Month value also in the other unit (stats() of the same trades with S.unit switched for that one call), the Charts folder and the
    existing data-act="backup" Back up now button with the last backup date. The collapsed strip (wtLeftRail) is unchanged (it keeps its
    backup button). The left column's label becomes "Markets and month", as the design.
  3 The right column (Rules, Week so far, Friday review) opens by default from 1280 px (was 1800 px, when the shell's side column took
    224 px of the Week tab). mdWeekUi gains a version field v:2. A stored mdWeekUi without v:2 is migrated once when the window is at
    least 1280 px wide: rc = true (or, while Focus is on, the column Focus will restore), lc / focus / off kept, saved with v:2; after that
    the stored choice is kept. Below 1280 px nothing is migrated or saved, so the first wide visit migrates.
CSS: one new <style> block, "MARKET DESK M11W": the two shell rules (rooted at .shell.wkw) and the Month card rules (rooted at .wk2),
tokens only, no colour literals.
Not changed: stored data and schemas (mdWeekUi only gains v), drawing geometry, chart engine, session rules, grading, news, quick checks,
the Today strip, the timeline, lanes, news diamonds, the plan section, the right column's content, the other six tabs, the top bar."""
import sys,hashlib
P='app/market-desk.html'
BASE='ff0a7bc6d8b126134bd799b072b2a28b9a588a79f0c3b535d5765c4713397688'
raw=open(P,'rb').read(); s=raw.decode('utf-8')
if 'MARKET DESK M11W' in s: sys.exit('M11W already applied')
if hashlib.sha256(raw).hexdigest()!=BASE: sys.exit('base SHA mismatch: expected '+BASE+', found '+hashlib.sha256(raw).hexdigest())
def R(a,b,n=1):
    global s
    c=s.count(a)
    if c!=n: sys.exit(f'expected {n} x {a[:100]!r}, found {c}')
    s=s.replace(a,b)

# ---- 1 CSS: its own <style> block after the M11 block
CSS='''<style>
/* MARKET DESK M11W: the Week tab as design C round 3b. The shell's side column is hidden on the Week tab above 860 px (its width goes to
   the main area); the Month card under Markets. Shell rules are rooted at .shell.wkw (class set by render() on the Week tab only). */
@media(min-width:861px){.shell.wkw.dkwide{grid-template-columns:minmax(0,1fr)}.shell.wkw .side{display:none}}
.wk2 .wt-mst{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr)}
.wk2 .wt-mst>div{padding:6px var(--wpad) 4px;min-width:0}
.wk2 .wt-mst>div:nth-child(odd){border-right:1px solid var(--line)}
.wk2 .wt-mst>div:nth-child(n+3){border-top:1px solid var(--line)}
.wk2 .wt-mst span{display:block;font-size:var(--w11);color:var(--mut)}
.wk2 .wt-mst b{font-size:var(--w15);font-weight:600}
.wk2 .wt-mst small{font-size:var(--w11);color:var(--mut);margin-left:4px;font-weight:400;white-space:nowrap}
.wk2 .wt-lcf{padding:8px var(--wpad) 10px;border-top:1px solid var(--line);font-size:var(--w11);color:var(--mut);display:flex;flex-direction:column;gap:2px;min-width:0}
.wk2 .wt-lcf>span{overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.wk2 .wt-lcf .wt-mlnk{color:var(--acc);font-weight:500}
.wk2 .wt-lcf .wt-mlnk:hover{text-decoration:underline}
.wk2 .wt-lc .wt-full{scrollbar-width:none}.wk2 .wt-lc .wt-full::-webkit-scrollbar{display:none}
/* END MARKET DESK M11W */
</style>
'''
R('/* END MARKET DESK M11 */\n</style>\n</head>','/* END MARKET DESK M11 */\n</style>\n'+CSS+'</head>')

# ---- 1 render(): the Week tab's shell class (next to dkwide, which the Week tab already sets)
R('shell.classList.toggle("dkwide",S.view==="exec"||S.view==="plan"||stOn);',
  'shell.classList.toggle("dkwide",S.view==="exec"||S.view==="plan"||stOn);shell.classList.toggle("wkw",S.view==="plan");')

# ---- 1 mdSideW(): no side column beside the main area on the Week tab
R('function mdSideW(){try{const v=parseFloat(getComputedStyle(shell).gridTemplateColumns);',
  '/* MARKET DESK M11W: the Week tab has no side column beside the main area (hidden above 860 px, stacked above it below) */\n'
  'function mdSideW(){if(S.view==="plan")return 0;try{const v=parseFloat(getComputedStyle(shell).gridTemplateColumns);')

# ---- 2 shared month helper; sideHtml uses it (same filter, same stats(), same output)
R('''function sideHtml(){
  if(S.view==="exec"&&S.exL)return exLStrip();
  const mm=(S.month||S.ws.slice(0,7)).split("-"),first=mm[0]+"-"+mm[1]+"-01",start=monOf(first),today=nyToday();''',
  '''/* MARKET DESK M11W: the month shown by the side column and the Week tab's Month card (S.month, else the week's month), its trades and stats() */
function mdMonth(){const mm=(S.month||S.ws.slice(0,7)).split("-"),mt=S.trades.filter(t=>t.date&&t.date.slice(0,7)===mm[0]+"-"+mm[1]);return{mm,mt,ms:stats(mt)}}
function sideHtml(){
  if(S.view==="exec"&&S.exL)return exLStrip();
  const MS=mdMonth(),mm=MS.mm,first=mm[0]+"-"+mm[1]+"-01",start=monOf(first),today=nyToday();''')
R('''  const mt=S.trades.filter(t=>t.date&&t.date.slice(0,7)===mm[0]+"-"+mm[1]),ms=stats(mt);
  const calb=''','''  const ms=MS.ms;
  const calb=''')

# ---- 2 + 3 section list, version field, first-visit default and the one-time migration
R('const WT_KEY="mdWeekUi",WT_SECS=["today","timeline","watch","plan",',
  'const WT_KEY="mdWeekUi",WT_SECS=["today","timeline","watch","month","plan",')
R('const WT={ui:{lc:true,rc:true,focus:false,pre:null,off:{}},',
  'const WT={ui:{v:2,lc:true,rc:true,focus:false,pre:null,off:{}},')
R('''  /* first visit: with the app's nav column, the centre is narrow below 1800 px, so the right column starts as its icon strip */
  U.rc=(window.innerWidth||1440)>=1800;if(!s||typeof s!=="object"||Array.isArray(s))return;''',
  '''  /* first visit (M11W): the Week tab has no shell side column, so the right column starts open from 1280 px (its icon strip below) */
  const wide=(window.innerWidth||1440)>=1280;U.rc=wide;if(!s||typeof s!=="object"||Array.isArray(s))return;''')
R('''  if(s.off&&typeof s.off==="object")for(const k of WT_SECS)if(typeof s.off[k]==="boolean")U.off[k]=s.off[k]})();
const wtSave=()=>{try{localStorage.setItem(WT_KEY,JSON.stringify(WT.ui))}catch(e){}};''',
  '''  if(s.off&&typeof s.off==="object")for(const k of WT_SECS)if(typeof s.off[k]==="boolean")U.off[k]=s.off[k];
  /* one-time layout migration (M11W): a layout saved before v:2 had the right column folded by the old 1800 px default; open it once from
     1280 px (while Focus is on, in the layout Focus restores), keep the rest, save v:2. Narrower: not migrated yet, nothing saved. */
  if(s.v!==2){if(wide){if(U.focus){if(U.pre)U.pre.rc=true}else U.rc=true;wtSave()}else delete U.v}})();
/* a function declaration (was a const arrow) so the migration above, which runs first, can save */
function wtSave(){try{localStorage.setItem(WT_KEY,JSON.stringify(WT.ui))}catch(e){}}''')

# ---- 2 the Month card (design C renderMonth), after the Markets section
R('''function wtLeftRail(C){''','''/* ---- MARKET DESK M11W: the Month card under Markets (design C): the side column's month and stats (mdMonth), Charts folder, Back up now ---- */
function wtMonth(){const M=mdMonth(),mm=M.mm,ms=M.ms,u=S.unit,u2=u==="usd"?"r":"usd";
  /* the Month value in the other unit too: stats() of the same trades with S.unit switched for this one call */
  let alt=null;if(ms.net!=null){S.unit=u2;try{alt=stats(M.mt).net}finally{S.unit=u}}
  const ucls=v=>v>0?"wt-up":v<0?"wt-dn":"";
  const ex='<button type="button" class="wt-bt wt-icb" data-mon="-1" aria-label="Previous month" title="Previous month">'+wtIco("M8.5 3.5 5 7l3.5 3.5")+'</button><button type="button" class="wt-bt wt-icb" data-mon="1" aria-label="Next month" title="Next month">'+wtIco("M5.5 3.5 9 7l-3.5 3.5")+'</button>';
  const body='<div class="wt-mst"><div><span>Month</span><b class="mono '+ucls(ms.net)+'">'+fmt(ms.net)+'</b>'+(alt!=null?'<small class="mono">'+fmt(alt,u2)+'</small>':"")+'</div>'+
    '<div><span>Trades</span><b class="mono">'+ms.n+'</b></div><div><span>Win rate</span><b class="mono">'+ms.wr+'</b></div><div><span>Avg trade</span><b class="mono '+ucls(ms.avg)+'">'+fmt(ms.avg)+'</b></div></div>'+
    '<div class="wt-lcf"><span title="'+esc(folder())+'">Charts: '+esc(folder())+'</span><span><button type="button" class="wt-bt wt-mlnk" data-act="backup">Back up now</button>'+(S.settings&&S.settings.lastBackup?' \\u00b7 last '+esc(S.settings.lastBackup):"")+'</span></div>';
  return wtSec("month",{title:"Month",meta:esc(MONL[+mm[1]-1]+" "+mm[0]),sum:esc(ms.n?fmt(ms.net)+" \\u00b7 "+ms.n+" trade"+(ms.n>1?"s":""):"no trades"),extra:ex,body})}
function wtLeftRail(C){''')
R('''    '<aside class="wt-side wt-lc" aria-label="Markets">'+(U.lc?'<div class="wt-full">'+wtWatch(C)+'</div>':wtLeftRail(C))+'</aside>'+''',
  '''    '<aside class="wt-side wt-lc" aria-label="Markets and month">'+(U.lc?'<div class="wt-full">'+wtWatch(C)+wtMonth()+'</div>':wtLeftRail(C))+'</aside>'+''')

for bad in ['the centre is narrow below 1800 px','const wtSave=()=>','class="wt-side wt-lc" aria-label="Markets">']:
    if bad in s: sys.exit('left over: '+bad)
out=s.encode('utf-8'); open(P,'wb').write(out)
print('M11W applied:',hashlib.sha256(out).hexdigest())

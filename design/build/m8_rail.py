"""M8 (F6): the Chart-tab drawing rail as an attached card, as on board-Desk-1440 (gen2.py "rail").
Applies to app/market-desk.html only (refuses to run twice). Base: M7 (c860fe24).
What changes (Chart tab rail = the .exrail node; markup of drwRail + CSS only):
  - card: surface (--card) fill, 1 px border, radius 10, 44 px wide, full chart height, 8 px top padding, 2 px gap
  - tool buttons 32 x 32, radius 8, 16 px line icons (the board's 16-grid set, 1.5 px stroke), --ink2 ink; hover +4% white;
    active = accent.soft fill + accent ink
  - groups as on the board, separated by 20 px hairlines:  pointer | trend line group | rectangle, Fibonacci, long/short |
    range tools, text | magnet, hide, undo, delete selected, remove all   (render order only; every tool / flyout kept)
  - flyout carets kept (small corner triangle on a group's button), styled for the 32 px button; flyout panel re-skinned to the card look
  - icon substitutions: tools that have a board icon use it (pointer, trend, ray, horizontal line, rectangle, Fibonacci, long/short -> pos,
    range -> measure, text, magnet, hide -> eye, remove all -> trash, undo). Tools with no board equivalent keep their current icon
    (extended line, horizontal ray, vertical line, arrow, channel, date range, delete selected, lock)
Not changed: drwRail click logic, drwTool, drwBar / exBarPlace, DT / DT_GRP / DT_PAL, drawing geometry, stored data,
the Chart desk tab's rail (same function, but it keeps its own icons, order and separators)."""
import sys,hashlib
P='app/market-desk.html'; s=open(P).read()
if 'MARKET DESK M8' in s: sys.exit('M8 already applied')
if 'MARKET DESK M7' not in s: sys.exit('M7 must be applied first')
def R(a,b,n=1):
    global s
    c=s.count(a)
    if c!=n: sys.exit(f'expected {n} x {a[:80]!r}, found {c}')
    s=s.replace(a,b)

# 1. board icon set (16 grid, same paths as design/mockup/build.py IC)
R('''const drwId=p=>p+Date.now()''','''/* MARKET DESK M8: rail icons (board 16-px line set); tools without a board equivalent keep their current icon */
const DT_ICB={cursor:'<path d="M4 2.6l8.6 5.1-3.9 1-1.8 3.9z" fill="currentColor" fill-opacity=".18"/>',trend:'<path d="M4.2 11.8l7.6-7.6"/><circle cx="3.3" cy="12.7" r="1.3"/><circle cx="12.7" cy="3.3" r="1.3"/>',
  hline:'<path d="M1.5 8h13"/><circle cx="8" cy="8" r="1.4" fill="currentColor"/>',ray:'<path d="M4.6 8h9.9"/><circle cx="3.2" cy="8" r="1.4"/><path d="M12.2 5.8L14.5 8l-2.3 2.2"/>',
  rect:'<rect x="2.5" y="4" width="11" height="8" rx="1"/><circle cx="2.5" cy="4" r="1" fill="currentColor"/><circle cx="13.5" cy="12" r="1" fill="currentColor"/>',fib:'<path d="M2.5 2v12M2.5 3h11M2.5 6.4h11M2.5 9.6h11M2.5 13h11"/>',
  pos:'<rect x="2.5" y="2.5" width="11" height="5.2" rx="1" fill="#26A69A" fill-opacity=".35" stroke="#26A69A"/><rect x="2.5" y="8.3" width="11" height="5.2" rx="1" fill="#EF5350" fill-opacity=".35" stroke="#EF5350"/>',
  measure:'<path d="M2.4 10.6l8.2-8.2 3 3-8.2 8.2z"/><path d="M5 8l1.4 1.4M7 6l1.4 1.4M9 4l1.4 1.4"/>',text:'<path d="M3.5 3.5h9M8 3.5v9.5M6.3 13h3.4"/>',
  magnet:'<path d="M3.5 2.5v5.5a4.5 4.5 0 0 0 9 0V2.5"/><path d="M3.5 2.5h2.6v5.5a1.9 1.9 0 0 0 3.8 0V2.5h2.6"/><path d="M3.5 5h2.6M9.9 5h2.6"/>',
  eye:'<path d="M1.5 8S3.8 3.6 8 3.6 14.5 8 14.5 8 12.2 12.4 8 12.4 1.5 8 1.5 8z"/><circle cx="8" cy="8" r="2"/>',trash:'<path d="M2.8 4.3h10.4M6.2 4.3V2.8h3.6v1.5M4 4.3l.7 9.2h6.6l.7-9.2M6.7 6.8v4.4M9.3 6.8v4.4"/>',
  undo:'<path d="M5.2 3.8L2.6 6.4 5.2 9"/><path d="M2.6 6.4h7a3.6 3.6 0 0 1 0 7.2H7"/>'};
const DT_ICM={long:"pos",short:"pos",prange:"measure",hide:"eye",clear:"trash"};
const drwIconB=k=>{const m=DT_ICM[k]||k;return DT_ICB[m]?'<svg width="16" height="16" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'+DT_ICB[m]+'</svg>':'<svg width="16" height="16" viewBox="0 0 20 20" aria-hidden="true">'+(DT_ICON[k]||"")+'</svg>'};
const drwId=p=>p+Date.now()''')

# 2. drwRail: icon function + render order + group separators (Chart tab rail only)
R('function drwRail(H){const el=H.rail;if(!el)return;const on=k=>H.tool===k;','function drwRail(H){const el=H.rail;if(!el)return;const ex=el.classList.contains("exrail"),drwIcon=k=>ex?drwIconB(k):drwIconOld(k),on=k=>H.tool===k;')
R('  for(const g of DT_GRP){const cur=g.indexOf(H.tool)>=0?H.tool:','  for(const g of (ex?[0,2,1,3,4,5].map(i=>DT_GRP[i]):DT_GRP)){const cur=g.indexOf(H.tool)>=0?H.tool:')
R("""h+='</span>'}
  h+='<i></i><button type="button" data-dr="magnet\"""","""h+='</span>';if(ex&&(g[0]==="trend"||g[0]==="long"))h+='<i></i>'}
  h+='<i></i><button type="button" data-dr="magnet\"""")
R('const drwIcon=k=>','const drwIconOld=k=>')
R('/* MARKET DESK M8: rail icons','const drwIcon=drwIconOld;\n/* MARKET DESK M8: rail icons')

# 3. CSS
CSS=r'''
/* ---------- MARKET DESK M8: drawing rail as an attached card (board-Desk-1440 rail) ---------- */
.exw2 .exrail{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:8px 0 0;gap:2px;box-shadow:none;display:flex;flex-direction:column;align-items:center;overflow:visible}
.exw2 .exrail button{width:32px;height:32px;flex:none;border:0;border-radius:8px;background:transparent;color:var(--ink2);box-shadow:none}
.exw2 .exrail button:hover{background:color-mix(in srgb,#fff 4%,var(--soft));color:var(--ink)}
.exw2 .exrail button[aria-pressed=true]{background:var(--accs);color:var(--acc);box-shadow:none}
.exw2 .exrail button:focus-visible{outline:2px solid var(--acc);outline-offset:1px}
.exw2 .exrail>i{display:block;flex:none;width:20px;height:1px;margin:4px 0;background:var(--line)}
.exw2 .exrail svg{display:block;flex:none}
.exw2 .exrail .dgx{position:absolute;right:2px;bottom:2px;width:9px;height:9px;min-width:0;padding:0;border-radius:2px}
.exw2 .exrail .dgx::before{right:1px;bottom:1px;border-left-width:4px;border-bottom-width:4px}
.exw2 .exrail button[data-tip]:hover::after{left:40px}
.exw2 .exrail .dfly{left:calc(100% + 6px);top:-2px;background:var(--card);border:1px solid var(--line2);border-radius:10px;padding:6px;gap:2px}
.exw2 .exrail .dfly button{width:auto;height:32px;border-radius:8px;gap:10px;padding:0 10px;color:var(--ink)}
.exw2 .exrail .dfly button:hover{background:var(--soft)}
'''
R('</style>\n','/* MARKET DESK M8 */'+CSS+'</style>\n')
open(P,'w').write(s)
print('M8 applied; sha256',hashlib.sha256(s.encode()).hexdigest())

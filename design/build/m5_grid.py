"""M5 (F3): the Chart-tab grid at the 1440 board sizes. Applies to app/market-desk.html only (refuses to run twice).
Chart tab (view "exec") only. Changes the execHtml containers and CSS; nothing else.
Grid (board-Desk-1440, design/mockup/gen2.py page(), 1440 values; kept at every width above 860 px like the left column in T-7):
  .main padding 0 on the Chart tab; .exw2 = 6 px top/right/bottom padding, 6 px gaps, columns main (1fr) + right 290,
  rows toolbar (48) / chart row (1fr) / bottom panel (190). At 1440x900 (app area): left 212 (+6 gutters, M3+M4),
  main 914, toolbar row 48 across main+right, rail 44 + 6 gap + chart card 864 x 584, right column 290 x 584,
  bottom panel 914 x 190. Plot (LWC pane) with everything open = 796 x 554.
Region content before M7-M14 (no new content, no new controls):
  toolbar row = the existing toolbar (.extb) unchanged; rail slot = the existing drawing rail (.exrail, same node, same
  tools) stretched to the 44 px slot, full chart-card height; right column = the existing Panels aside (.exside: Session
  rules, Be active this week, Zones) unchanged inside; chart card = the existing .exbox mounted by exMount into #exSlot;
  bottom panel = an EMPTY card (geometry only; no content, no controls) until M14 fills it. The area under the right column
  (Today's Focus, M13) stays empty.
Panels toggle (button, "]" key, sfpExSide): kept. It now shows/hides the right column; on = right column, off = the main
  column spans the full width (collapse proper is M6, retired in M11). The default is now ON (it was off) so that the
  first view is the board's all-open layout: only an explicit "off" (stored "") keeps it closed.
Focus mode: unchanged logic (exFocus saves/restores the logical range and price range); its CSS now also drops the grid to a
  single full-window cell and hides the bottom panel.
Not changed: chart engine, exMount, ResizeObserver/EX.w/EX.h, overlays, drawing geometry, logic, other tabs, data."""
import sys,hashlib
P='app/market-desk.html'; s=open(P).read()
if 'MARKET DESK M5' in s: sys.exit('M5 already applied')
if 'MARKET DESK M3' not in s or 'MARKET DESK M2' not in s: sys.exit('M2 and M3+M4 must be applied first')
def R(a,b,n=1):
    global s
    c=s.count(a)
    if c!=n: sys.exit(f'expected {n} x {a[:80]!r}, found {c}')
    s=s.replace(a,b)

# ---- 1. markup: Panels default open (explicit off stays off); an empty bottom-panel card after the slot / right column
R('try{S.exSide=localStorage.getItem("sfpExSide")==="1"}catch(e){}','try{S.exSide=localStorage.getItem("sfpExSide")!==""}catch(e){}')
R('''h+='<div class="exmain"><div id="exSlot" class="exslot"></div>'+sd+'</div>';''','''h+='<div class="exmain"><div id="exSlot" class="exslot"></div>'+sd+'<section class="exbp" aria-label="Bottom panel"></section></div>';''')

# ---- 2. CSS (last block of the stylesheet, so it wins over the stage-1/2 Chart-tab rules)
CSS='''
/* ---------- MARKET DESK M5: Chart-tab grid (board-Desk-1440; 1440 values at every width above 860 px) ---------- */
.main:has(>.exw2 .exmain){padding:0;gap:0}
.exw2{display:grid;grid-template-columns:minmax(0,1fr);grid-template-rows:minmax(48px,auto) minmax(0,1fr) 190px;gap:6px;height:var(--mdh);min-height:560px;padding:6px 6px 6px 0;box-sizing:border-box}
.exw2.exsb{grid-template-columns:minmax(0,1fr) 290px}
.exw2 .exmain{display:contents}
.exw2 .extb{grid-column:1/-1;grid-row:1;min-height:48px}
.exw2 .exslot{grid-column:1;grid-row:2}
.exw2 .exside{grid-column:2;grid-row:2;width:auto;min-height:0}
.exw2 .exbp{grid-column:1;grid-row:3;min-height:0;background:var(--card);border:1px solid var(--line);border-radius:10px}
.exw2 .exbox{margin-left:50px}
.exw2 .exrail{left:-51px;top:-1px;width:44px;height:calc(100% + 2px);max-height:none;box-sizing:border-box;align-items:center}
.exw2.focus,.exw2.focus.exsb{grid-template-columns:minmax(0,1fr);grid-template-rows:minmax(0,1fr);gap:0;padding:0}
.exw2.focus .exbp{display:none}
.exw2.focus .exslot{grid-column:1;grid-row:1}
@media(max-width:860px){.exw2 .exbp{display:none}.exw2,.exw2.exsb{grid-template-rows:auto minmax(320px,1fr)}.exw2.exsb{grid-template-columns:minmax(0,1fr)}.exw2 .exside{grid-column:1;grid-row:3;max-height:300px}}
'''
R('</style>\n','/* MARKET DESK M5 */'+CSS+'</style>\n')
open(P,'w').write(s)
print('M5 applied. sha256',hashlib.sha256(s.encode()).hexdigest())

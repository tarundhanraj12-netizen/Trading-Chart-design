#!/usr/bin/env python3
"""MARKET DESK M22 (DECISIONS T-31): on every tab but Chart and Week, the left column collapses with its calendar.
- Tarun (17 Dec): "calendar you built is not collapsible and occupies space which is blank, i want it to be collapsible like on chart tab".
- With the calendar fold closed, the left column shrinks to a 68 px strip, as the Chart tab's collapsed left panel does: a calendar button
  (opens the column with the calendar showing) and Back up now. The main area takes the freed width.
- With the fold open, the column shows the calendar fold and the footer as in M20; closing the fold collapses the column again.
- The open / closed state is the same one the Chart tab's fold uses (S.sideCal, sfpSideCal). The top bar's Month button (narrow screens)
  still opens it. The Chart tab and the Week tab are unchanged.
Run from the repo root after M21: python3 design/build/m22_calendar_collapse.py
"""
import hashlib, sys

P = 'app/market-desk.html'
BASE = '561332a2de6feb86c4c88693582c2ad870e757e826621ec62dbe2e13bc785945'
raw = open(P, 'rb').read(); s = raw.decode('utf-8')
if 'MARKET DESK M22' in s: sys.exit('M22 already applied')
if hashlib.sha256(raw).hexdigest() != BASE: sys.exit('base SHA mismatch: found ' + hashlib.sha256(raw).hexdigest())


def R(a, b, n=1):
    global s
    c = s.count(a)
    if c != n: sys.exit(f'expected {n} x {a[:90]!r}, found {c}')
    s = s.replace(a, b)


# the left column: the strip when the fold is closed
R("""  return'<div class="mdlc mdlc0">'+mdCalFold(calb)+'</div>'+mdFootHtml();/* MARKET DESK M20 */
}""", """  if(mdLColl())return mdLStrip();/* MARKET DESK M22 */
  return'<div class="mdlc mdlc0">'+mdCalFold(calb)+'</div>'+mdFootHtml();/* MARKET DESK M20 */
}
/* MARKET DESK M22 (T-31): on the tabs with a calendar-only left column, a closed fold collapses the column to a strip like the Chart tab's */
const mdLColl=()=>S.view!=="exec"&&S.view!=="plan"&&!(S.sideCal||S.showCal);
function mdLStrip(){const lb=S.settings&&S.settings.lastBackup;
  return'<div class="lstrip mdls" role="group" aria-label="Left column (collapsed)"><button type="button" class="lsb lx" data-act="sidecal" aria-expanded="false" aria-label="Calendar and month stats" title="Calendar \\u00b7 month stats (opens the left column)">'+exIp("cal")+'</button><span class="lfill"></span>'+
    '<button type="button" class="lsb lbk" data-act="backup" aria-label="Back up now" title="Back up now'+(lb?' \\u00b7 last '+esc(lb):"")+' \\u00b7 Charts: '+esc(folder())+'">'+exIp("save")+'</button></div>'}""")
# the shell's first column narrows while collapsed
R("""shell.classList.toggle("exl",S.view==="exec"&&!!S.exL);""",
  """shell.classList.toggle("exl",S.view==="exec"&&!!S.exL);shell.classList.toggle("lcol",mdLColl());/* MARKET DESK M22 */""")
# the strip's calendar button opens the column with the calendar
R("""  if(d.act==="excal"){""",
  """  if(d.act==="sidecal"){S.sideCal=true;try{localStorage.setItem("sfpSideCal","1")}catch(x){}render();return}/* MARKET DESK M22 */
  if(d.act==="excal"){""")
# closing the fold off the Chart tab collapses the column
R("""if(t&&t.classList&&t.classList.contains("sidecal")){S.sideCal=t.open;try{localStorage.setItem("sfpSideCal",t.open?"1":"")}catch(x){}return}""",
  """if(t&&t.classList&&t.classList.contains("sidecal")){S.sideCal=t.open;try{localStorage.setItem("sfpSideCal",t.open?"1":"")}catch(x){}if(!t.open&&S.view!=="exec"&&S.view!=="plan"){S.showCal=false;render()}return}/* MARKET DESK M22: closing collapses the column */""")
# CSS
R("""/* END MARKET DESK M21 */
""", """/* END MARKET DESK M21 */
/* MARKET DESK M22 (T-31): the collapsed left column (68 px, as the Chart tab's) on the tabs with a calendar-only column */
@media(min-width:861px){
.shell.lcol{grid-template-columns:68px minmax(0,1fr) 390px}
.shell.lcol.aihide,.shell.lcol.dkwide{grid-template-columns:68px minmax(0,1fr)}
}
@media(min-width:861px) and (max-width:1280px){.shell.lcol{grid-template-columns:68px minmax(0,1fr)}}
/* END MARKET DESK M22 */
""")

open(P, 'wb').write(s.encode('utf-8'))
print('M22 applied:', hashlib.sha256(s.encode('utf-8')).hexdigest())

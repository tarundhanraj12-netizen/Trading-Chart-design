#!/usr/bin/env python3
"""MARKET DESK M20 (DECISIONS T-29): the month calendar moves to a fold at the bottom of the left column on every tab.
- Journal, Calendar, Studies, Review and Insights showed the month calendar at the top of the left column. They now show it as the
  Chart tab does: a "Calendar · month stats" fold at the bottom of the left column, with the same open / closed state (sfpSideCal),
  and the footer (charts folder, Back up now) under it. The calendar itself (calb) is unchanged.
- The top bar's Month button (narrow screens) opens the fold, and an open fold shows its calendar there too.
- The Week tab has no left column of this kind (its Markets column keeps its own Month card); the Chart tab is unchanged.
Run from the repo root after M19: python3 design/build/m20_calendar_fold.py
"""
import hashlib, sys

P = 'app/market-desk.html'
BASE = '12dee8363ed8cc9fcdf735e295244fb04077d1626ed600b4887fb32b1cbc734f'
raw = open(P, 'rb').read(); s = raw.decode('utf-8')
if 'MARKET DESK M20' in s: sys.exit('M20 already applied')
if hashlib.sha256(raw).hexdigest() != BASE: sys.exit('base SHA mismatch: found ' + hashlib.sha256(raw).hexdigest())


def R(a, b, n=1):
    global s
    c = s.count(a)
    if c != n: sys.exit(f'expected {n} x {a[:90]!r}, found {c}')
    s = s.replace(a, b)


# one fold, used by the Chart tab's left panel and by every other tab's left column
R("""    '<details class="sidecal mdfold"'+(S.sideCal?" open":"")+'><summary class="mdsum"><span>'+exIp("cal")+'Calendar \\u00b7 month stats</span>'+mdLi("right",13)+'</summary>'+calb+'<p class="mdnote">Green and red days show that day\\'s result.</p></details></div>'+
    '<div class="sfoot mdft"><span>Charts: '+esc(folder())+'</span><span><button type="button" class="link" data-act="backup" style="padding:0">Back up now</button>'+(lb?' \\u00b7 last '+esc(lb):"")+'</span></div>'}""",
  """    mdCalFold(calb)+'</div>'+mdFootHtml()}
/* MARKET DESK M20 (T-29): the calendar fold and the footer, on the Chart tab's left panel and at the bottom of every other tab's left column */
function mdCalFold(calb){return'<details class="sidecal mdfold"'+(S.sideCal||S.showCal?" open":"")+'><summary class="mdsum"><span>'+exIp("cal")+'Calendar \\u00b7 month stats</span>'+mdLi("right",13)+'</summary>'+calb+'<p class="mdnote">Green and red days show that day\\'s result.</p></details>'}
function mdFootHtml(){const lb=S.settings&&S.settings.lastBackup;return'<div class="sfoot mdft"><span>Charts: '+esc(folder())+'</span><span><button type="button" class="link" data-act="backup" style="padding:0">Back up now</button>'+(lb?' \\u00b7 last '+esc(lb):"")+'</span></div>'}""")
R("""  if(S.view==="exec")return mdLeftHtml(calb);
  return calb+
   '<div class="sfoot"><span>Green and red days show that day\\'s result.</span><span>Charts: '+esc(folder())+'</span><span><button type="button" class="link" data-act="backup" style="padding:0">Back up now</button>'+(S.settings&&S.settings.lastBackup?' · last '+esc(S.settings.lastBackup):"")+'</span></div>';
}""",
  """  if(S.view==="exec")return mdLeftHtml(calb);
  return'<div class="mdlc mdlc0">'+mdCalFold(calb)+'</div>'+mdFootHtml();/* MARKET DESK M20 */
}""")

CSS = r'''/* MARKET DESK M20 (T-29): the calendar fold at the bottom of every tab's left column; on narrow screens an open fold shows its calendar */
.side .sidecal[open] .cal,.side .sidecal[open] .mwrap{display:block}
/* END MARKET DESK M20 */
'''
R('/* END MARKET DESK M18 */\n', '/* END MARKET DESK M18 */\n' + CSS)

open(P, 'wb').write(s.encode('utf-8'))
print('M20 applied:', hashlib.sha256(s.encode('utf-8')).hexdigest())

"""M16 fix (spec §3 "Today's Focus card, aligned with the bottom panel"; Tarun's yes on 16 Dec 2026): on the Chart tab, when the right
panel and the bottom panel are both open, Today's Focus sits in the slot under the right panel, beside the bottom panel (grid column 2, row 3),
instead of inside the Context tab. The card itself is the M13 card, unchanged (exTfHtml, same rows, same open / closed key "tf" in sfpExCards).
When the bottom panel is collapsed or the right panel is the strip, nothing moves: the card stays in the Context tab as in M13. Focus mode
hides the slot, as it hides the right panel. At 860 px and below the slot goes under the right panel in the one column.
Applies to app/market-desk.html only. Base: main after PR 10 (46f6e098...). Base SHA assert, run-twice guard, exact-count replacements.
CSS: one new <style> block "MARKET DESK M16", rooted at .exw2 .exftf; tokens only. No new storage key, no data change.
"""
import sys,hashlib
P='app/market-desk.html'
BASE='46f6e098a762c0bdcd47678e2a90f1680403be5f31cbadccffb1fc750d5a18ab'
raw=open(P,'rb').read(); s=raw.decode('utf-8')
if 'MARKET DESK M16' in s: sys.exit('M16 already applied')
if hashlib.sha256(raw).hexdigest()!=BASE: sys.exit('base SHA mismatch: found '+hashlib.sha256(raw).hexdigest())
def R(a,b,n=1):
    global s
    c=s.count(a)
    if c!=n: sys.exit(f'expected {n} x {a[:90]!r}, found {c}')
    s=s.replace(a,b)
if 'exftf' in s or 'EXFTFS' in s: sys.exit('name already in the base')
# 1 the sidebar string: Today's Focus leaves the Context tab only while the bottom panel is open; the card is kept for the slot
R("    sd=exSsHtml(cur)+exTfHtml(ba)+exBaHtml(ba)+\n",
  "    EXFTFS=S.exB?\"\":exTfHtml(ba);/* MARKET DESK M16: Today's Focus in the slot beside the bottom panel while it is open */\n    sd=exSsHtml(cur)+(S.exB?exTfHtml(ba):\"\")+exBaHtml(ba)+\n")
R("  let sd=\"\";if(S.exSide){","  let sd=\"\";EXFTFS=\"\";if(S.exSide){")
# 2 the slot, after the bottom panel
R("the bottom panel\">'+exIp(S.exB?\"bx\":\"bc\")+'</button></section></div>';\n",
  "the bottom panel\">'+exIp(S.exB?\"bx\":\"bc\")+'</button></section>'+(EXFTFS?'<section class=\"exftf exrpn\" aria-label=\"Today’s Focus\">'+EXFTFS+'</section>':\"\")+'</div>';\n")
R("function exTfHtml(ba){","let EXFTFS=\"\";\nfunction exTfHtml(ba){")
CSS='''<style>
/* MARKET DESK M16: Today's Focus in the slot under the right panel, aligned with the bottom panel (spec §3); rooted at .exw2 .exftf */
.exw2 .exftf{grid-column:2;grid-row:3;min-height:0;overflow:auto;display:flex;flex-direction:column;padding:6px;background:var(--card);border:1px solid var(--line);border-radius:10px;scrollbar-width:thin}
.exw2 .exftf>details.mxc{flex:1 0 auto}
.exw2.focus .exftf{display:none}
@media(max-width:860px){.exw2 .exftf{grid-column:1;grid-row:4;max-height:300px}}
/* END MARKET DESK M16 */
</style>
'''
R('/* END MARKET DESK M15 */\n</style>\n','/* END MARKET DESK M15 */\n</style>\n'+CSS)
open(P,'wb').write(s.encode('utf-8'))
print('M16 applied:',hashlib.sha256(s.encode('utf-8')).hexdigest())

#!/usr/bin/env python3
"""MARKET DESK CI3 (DECISIONS T-58): the symbol search dialog on the Chart tab.
Adds (slots CI3 JS / CI3 CSS of the CI1 block):
- MDX.openSearch(initialText): an mdDlg with a search box (autofocus, caret at the end, Clear), filter chips (All + the categories that have rows, from one data-driven
  symbol table mdSymTable: the watchlist's cTrader markets + the Hyperliquid perps once the perps code has loaded them + MDX.symSources), rows with icon, symbol,
  name, badge and source, ranking (exact, symbol prefix, name-word prefix, substring; ties cTrader first, perps in the list's own order), highlight of the typed letters,
  keyboard (up/down, Enter, Esc, Tab, left/right on the chips), a Recent list (localStorage mdSymRecent, 8) when the box is empty.
- Opens on any plain letter nothing owns (mdKeys.onLetter; f, l, s and every modifier / typing case never reach it) and on a click of the symbol name in the chart legend
  (now a button that looks the same). A pick opens the symbol through the same path as a MARKETS row (data-exsym).
Does not change: trading logic, sessions, ICT / Zones, the LWC workarounds, stored data, drawings, positions, the live feed, the perps code, the server.
Non-slot edits (exact text in the script): exSetSym notes the symbol in the Recent list; the two legend strings in exLegend get the name button, and exLegend binds one click listener on the legend element.
Run from the repo root after CI1 (siblings CI2 / CI4 may already be applied with --stack): python3 design/build/ci3_symbol_search.py [--stack]
"""
import hashlib, sys

P = 'app/market-desk.html'
BASE = '1be6129eede7f4c4076c1624fbe4468190e1fad441084d07f7d4ac88b2eea4b1'
raw = open(P, 'rb').read(); s = raw.decode('utf-8')
if 'MARKET DESK CI3' in s: sys.exit('CI3 already applied')
h = hashlib.sha256(raw).hexdigest()
if not (h == BASE or ('--stack' in sys.argv and 'MARKET DESK CI1' in s)): sys.exit('base SHA mismatch: found ' + h)


def R(a, b, n=1):
    global s
    c = s.count(a)
    if c != n: sys.exit('expected %d match(es), found %d for: %s' % (n, c, a[:100]))
    s = s.replace(a, b)


CSS = open(__file__.replace('.py', '.css')).read()
JS = open(__file__.replace('.py', '.js')).read()

R('/* MD SLOT CI3 CSS */', CSS.rstrip('\n'))
R('/* MD SLOT CI3 JS */', JS.rstrip('\n'))

# the Recent list: every symbol change goes through exSetSym (MARKETS rows, search, watched-zone and Week buttons)
R('}EX.sym=a;S.exAs=false;try{localStorage.setItem("sfpExSym",EX.sym)}catch(x){}}',
  '}mdSymNote(a);/* MARKET DESK CI3 */EX.sym=a;S.exAs=false;try{localStorage.setItem("sfpExSym",EX.sym)}catch(x){}}')

# the symbol name in the legend is a button (same look; the legend itself ignores the pointer)
OLD = r"""'<b>'+esc(pvIs(EX.sym)?pvName(EX.sym):EX.sym)+' \u00b7 '+EX_TF[EX.tf][0]+'</b>"""
NEW = r"""'<b><button type="button" class="mdsn" data-mdss="1" title="Search symbol" style="all:unset;cursor:pointer;pointer-events:auto">'+esc(pvIs(EX.sym)?pvName(EX.sym):EX.sym)+' \u00b7 '+EX_TF[EX.tf][0]+'</button></b>"""
R(OLD, NEW, 2)
R('const el=EX.lgEl||(EX.box&&(EX.lgEl=EX.box.querySelector(".exlg")));', 'const el=EX.lgEl||(EX.box&&(EX.lgEl=mdSsBind(EX.box.querySelector(".exlg"))));/* MARKET DESK CI3 */')

out = s.encode('utf-8'); open(P, 'wb').write(out)
print('CI3 applied:', hashlib.sha256(out).hexdigest())

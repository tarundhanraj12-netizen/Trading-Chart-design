#!/usr/bin/env python3
"""MARKET DESK CI2 (DECISIONS T-58): the Chart tab's right-click menu. Fills the CI2 slots of the CI1 shared block; no other line of the app is edited.
Adds (all in the slots, CSS rooted at .mddlg):
- MDX.chartMenu(e, at): Reset chart view, Copy price, Paste (MDX.paste from CI4, disabled until it exists), Add alert, Sell / Buy 1 @ price limit / stop,
  Add order..., Lock vertical cursor line by time, Table view, Object tree, Chart template >, Remove N indicators, Settings...
- MDX.addAlert / alerts (settings/chart "alerts", drawn as a dashed line with a bell label from the existing drawing render loop), MDX.objectTree,
  MDX.chartSettings, keys Option+A, Option+Shift+S, Option+Shift+B, Shift+T (mdKeys). "Orders" are planned long / short positions with the risk reward tool's own
  defaults; nothing is sent anywhere.
- Wraps three function bindings (assigned in the slot): drwRender (also draws the alert / vertical-line overlay), exDrwHtml (Drawings tab rows with show / hide,
  lock, delete + the Alerts group) and dkUndo (one entry type for alerts / Remove indicators).
Does not change: trading logic, sessions, ICT / Zones, LWC workarounds, stored geometry, drawings, positions, any existing key.
Run from the repo root after CI1:  python3 design/build/ci2_chart_menu.py [--stack]
--stack: accept any file that already has CI1 (the lead applies CI2, CI3, CI4 in order on one file).
"""
import hashlib, sys

P = 'app/market-desk.html'
BASE = '1be6129eede7f4c4076c1624fbe4468190e1fad441084d07f7d4ac88b2eea4b1'
raw = open(P, 'rb').read(); s = raw.decode('utf-8')
if 'MARKET DESK CI2' in s: sys.exit('CI2 already applied')
if '--stack' in sys.argv:
    if 'MARKET DESK CI1' not in s: sys.exit('--stack needs CI1 in the file')
elif hashlib.sha256(raw).hexdigest() != BASE: sys.exit('base SHA mismatch: found ' + hashlib.sha256(raw).hexdigest())


def R(a, b, n=1):
    global s
    c = s.count(a)
    if c != n: sys.exit('expected %d match(es), found %d for: %s' % (n, c, a[:100]))
    s = s.replace(a, b)


CSS = open(__file__.replace('.py', '.css')).read()
JS = open(__file__.replace('.py', '.js')).read()
# the slot comments stay (the CI1 tests count them); the code goes just above them
R('/* MD SLOT CI2 CSS */', CSS + '/* MD SLOT CI2 CSS */')
R('/* MD SLOT CI2 JS */', JS + '/* MD SLOT CI2 JS */')
out = s.encode('utf-8'); open(P, 'wb').write(out)
print('CI2 applied:', hashlib.sha256(out).hexdigest())

#!/usr/bin/env python3
"""MARKET DESK M23 (DECISIONS T-32): the Feed pill in the top bar shows the live feed's state on every tab.
- Tarun (17 Dec): "the feed show grey on all tabs, i want it to be green when the market data is live and connected".
- Cause: the live file (live.json) was only read while the Chart tab (or the Week tab's chart) was showing, and the pill showed a grey
  "Feed" on every other tab by design. The path and the 15 s freshness rule were right.
- Now live.json is read once a second on every tab (while the window is visible, in the Mac app), and the pill shows green
  "Live · cTrader" while prices are fresh, amber "Offline · last hh:mm:ss ET" when they stop, and grey "Feed" only before the first read.
  Replay on the Chart tab still shows "Replay". Charts are redrawn only on their own tabs, as before.
Run from the repo root after M22: python3 design/build/m23_feed_everywhere.py
"""
import hashlib, sys

P = 'app/market-desk.html'
BASE = 'e93794aa20b4d6e118d5df55088d21f56c2255573b84d83528ad70e625764291'
raw = open(P, 'rb').read(); s = raw.decode('utf-8')
if 'MARKET DESK M23' in s: sys.exit('M23 already applied')
if hashlib.sha256(raw).hexdigest() != BASE: sys.exit('base SHA mismatch: found ' + hashlib.sha256(raw).hexdigest())


def R(a, b, n=1):
    global s
    c = s.count(a)
    if c != n: sys.exit(f'expected {n} x {a[:90]!r}, found {c}')
    s = s.replace(a, b)


R("""if(LV.busy||!(desk&&desk.fs)||document.hidden||!(ex||dk||pl))return;LV.busy=true;""",
  """if(LV.busy||!(desk&&desk.fs)||document.hidden)return;LV.busy=true;/* MARKET DESK M23: read on every tab, for the Feed pill */""")
R("""/* status pill: a read-only view of the existing live-feed state (LV). The feed is only read while a chart tab is open. */
function mdFeed(){const charts=S.view==="exec";
  if(S.view==="exec"&&EX.rp)return{c:"rp",t:"Replay",ti:"Replay: live prices paused"};
  if(!charts||LV.first!==1)return{c:"idle",t:"Feed",ti:"Live prices are read while the Chart tab is open"};""",
  """/* status pill: a read-only view of the existing live-feed state (LV). MARKET DESK M23 (T-32): the feed is read on every tab, so the pill is green
   whenever prices are live; grey only before the first read (or outside the Mac app) */
function mdFeed(){
  if(S.view==="exec"&&EX.rp)return{c:"rp",t:"Replay",ti:"Replay: live prices paused"};
  if(LV.first!==1)return{c:"idle",t:"Feed",ti:(desk&&desk.fs)?"Checking the live feed":"Live prices are read in the Mac app"};""")

open(P, 'wb').write(s.encode('utf-8'))
print('M23 applied:', hashlib.sha256(s.encode('utf-8')).hexdigest())

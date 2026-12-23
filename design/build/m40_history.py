#!/usr/bin/env python3
"""MARKET DESK M40 (DECISIONS T-54): price history for Replay on every timeframe.
- Tarun (23 Dec): "i cant market replay on 15m 5m chart ... historical data, on both forex and perps ... you may use a local storage
  for it", "even on 1m".
- The charts add the candles kept on his Mac (GET /api/history, marketdata/candle_store.py) to what they already load: older candles
  before the first one, newer ones after the last. Forex: 1m, 5m and 15m (1H and 4H get the older 15m candles too, built the way the
  app already builds them). Perps: every timeframe. What was loaded before is untouched, so the chart opens on the same candles and
  Replay simply has more to go back to. Off the Mac app nothing changes. Run after M39 (perps from the best source).
"""
import hashlib, sys

P = 'app/market-desk.html'
BASE = 'c551dd84263ba1f9f50527cc41e8343e6c7b322ce47fbd106aad0a6eaad85f79'
raw = open(P, 'rb').read(); s = raw.decode('utf-8')
if 'MARKET DESK M40' in s: sys.exit('M40 already applied')
if hashlib.sha256(raw).hexdigest() != BASE: sys.exit('base SHA mismatch: found ' + hashlib.sha256(raw).hexdigest())


def R(a, b, n=1):
    global s
    c = s.count(a)
    if c != n: sys.exit('expected %d match(es), found %d for: %s' % (n, c, a[:100]))
    s = s.replace(a, b)


JS = open(__file__.replace('.py', '.js')).read()
# perps from the server: its chart answer, then the kept history before it (a perp shown from its cTrader twin's files already has
# the twin's history, so it is left as it is)
R('if(pvIs(sym))return pvLoad(sym);/* MARKET DESK M35 */',
  'if(pvIs(sym))return pvLoad(sym).then(async D=>D&&D.perp?hsAdd(sym,D,await hsGet(sym)):D);/* MARKET DESK M35, M40 */')
# forex: the saved files, then the kept history around them, then the live feed (as before)
R('  try{const j=await lvBars(),e=j&&j[code];if(e)lvMerge(sym,D,',
  '  hsAdd(sym,D,await hsGet(sym));/* MARKET DESK M40 */\n  try{const j=await lvBars(),e=j&&j[code];if(e)lvMerge(sym,D,')
R('/* Live feed (11 Dec 2026): the JournalExporter cBot writes', JS + '/* Live feed (11 Dec 2026): the JournalExporter cBot writes')

out = s.encode('utf-8'); open(P, 'wb').write(out)
print('M40 applied:', hashlib.sha256(out).hexdigest())

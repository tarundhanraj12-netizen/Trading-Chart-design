#!/usr/bin/env python3
"""MARKET DESK M36 (DECISIONS T-50): every Hyperliquid perp in All perps, Tradeify Perps' markets first.
- Tarun (23 Dec): "i am only able to find cryptos, not nq es, oil, gold, there is nothing there", then "i want the complete markets
  which are available on new tradiefy perps".
- The server's list now holds Hyperliquid's builder-deployed (HIP-3) markets too, where the Nasdaq 100 (xyz:XYZ100), S&P 500
  (xyz:SP500), gold, oil, silver and stocks are listed (marketdata/hyperliquid.py). All perps shows Tradeify Perps' 39 markets first,
  in Tradeify's order, then the rest by group; each has a plain name ("Nasdaq 100", "WTI crude oil", "Apple") and the search also
  matches futures roots and the app's symbols (NQ, ES, CL, GC, US100, XAUUSD). A Tradeify market missing on Hyperliquid is named.
- Rows show the plain name; the chart shows "Nasdaq 100 perp · xyz". Crypto keeps "BTC-PERP". Ids stay "HL:" + coin ("HL:xyz:XYZ100").
- Only the PERPS code from M35 changes (the functions below are replaced whole); forex, the MARKETS rows and the panel layout don't.
Run from the repo root after M35: python3 design/build/m36_perps_markets.py
"""
import hashlib, re, sys

P = 'app/market-desk.html'
BASE = 'fd4fb5afe4bc73a1dc6d3114a517c0b096d0a8b085c16d337b661d88e63cd182'
raw = open(P, 'rb').read(); s = raw.decode('utf-8')
if 'MARKET DESK M36' in s: sys.exit('M36 already applied')
if hashlib.sha256(raw).hexdigest() != BASE: sys.exit('base SHA mismatch: found ' + hashlib.sha256(raw).hexdigest())


def R(a, b, n=1):
    global s
    c = s.count(a)
    if c != n: sys.exit('expected %d match(es), found %d for: %s' % (n, c, a[:100]))
    s = s.replace(a, b)


def blocks(src):
    """function name -> its whole text (from its 'function' line to the line before the next top-level statement)."""
    out, cur, name = {}, [], None
    for line in src.splitlines(keepends=True):
        m = re.match(r'(?:async )?function (\w+)\(', line)
        if m or re.match(r'(?:var |document\.|setInterval|/\*)', line):
            if name: out[name] = ''.join(cur)
            name, cur = (m.group(1) if m else None), []
        if name: cur.append(line)
    if name: out[name] = ''.join(cur)
    return out


OLD = blocks(open(__file__.replace('m36_perps_markets.py', 'm35_perps.js')).read())
NEW = open(__file__.replace('.py', '.js')).read()
NEWB = blocks(NEW)

# ---------- the M35 functions, replaced whole (pvName also brings pvLabel and pvMatch) ----------
for fn in ('pvMarkets', 'pvRow', 'pvIcon', 'pvRowsHtml', 'pvPickList', 'pvStrip'):
    R(OLD[fn], NEWB[fn])
R(OLD['pvName'], NEWB['pvName'] + '/* MARKET DESK M36 (T-50): the short name in a row (a builder market\'s perp by its plain name, "Nasdaq 100"), and the search */\n' + NEWB['pvLabel'] + NEWB['pvMatch'])

# ---------- a group heading in All perps ----------
R('#side .pvnote{', '#side .pvgh{margin:8px 2px 2px;color:var(--mut);font-size:10.5px;font-weight:600;letter-spacing:.06em;text-transform:uppercase}/* MARKET DESK M36 */\n#side .pvnote{')

out = s.encode('utf-8'); open(P, 'wb').write(out)
print('M36 applied:', hashlib.sha256(out).hexdigest())

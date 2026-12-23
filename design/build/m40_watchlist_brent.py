#!/usr/bin/env python3
"""MARKET DESK M40 (DECISIONS T-54): the grouped Markets card (M38) shows a perp once only when it is the same contract as one of his
markets and charts from his own files (M39's pvCt: Nasdaq 100, S&P 500, Dow, gold, WTI, the FX pairs). Brent (xyz:BRENTOIL) shares
USOIL's news and rules (mkTw) but charts from its own prices, so M38 hid it wrongly; it now has its own row under Commodities.
Run from the repo root after M39: python3 design/build/m40_watchlist_brent.py
"""
import hashlib, sys

P = 'app/market-desk.html'
BASE = 'c551dd84263ba1f9f50527cc41e8343e6c7b322ce47fbd106aad0a6eaad85f79'
raw = open(P, 'rb').read(); s = raw.decode('utf-8')
if 'MARKET DESK M40' in s: sys.exit('M40 already applied')
if hashlib.sha256(raw).hexdigest() != BASE: sys.exit('base SHA mismatch: found ' + hashlib.sha256(raw).hexdigest())
a = 'const t=mkTw(a);if(L.indexOf(a)<0&&(a===EX.sym||!(t!==a&&A.indexOf(t)>=0)))L.push(a)'
b = 'const t=pvCt(a);/* MARKET DESK M40: same contract, from his files */if(L.indexOf(a)<0&&(a===EX.sym||!(t&&A.indexOf(t)>=0)))L.push(a)'
if s.count(a) != 1: sys.exit('wlMarkets line not found once')
s = s.replace(a, b)
c = "/* his markets, then his perps that aren't the same market as one of them (unless that perp is the one on the chart) */"
if s.count(c) != 1: sys.exit('wlMarkets comment not found once')
s = s.replace(c, "/* his markets, then his perps that aren't the same contract as one of them (unless that perp is the one on the chart); M40: pvCt, not mkTw */")
out = s.encode('utf-8'); open(P, 'wb').write(out)
print('M40 applied:', hashlib.sha256(out).hexdigest())

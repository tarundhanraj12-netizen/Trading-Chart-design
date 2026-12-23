#!/usr/bin/env python3
"""MARKET DESK M41 (DECISIONS T-55): the grouped Markets card (M38) shows a perp once only when it is the same contract as one of his
markets and charts from his own files (M39's pvCt: Nasdaq 100, S&P 500, Dow, gold, WTI, the FX pairs). Brent (xyz:BRENTOIL) shares
USOIL's news and rules (mkTw) but charts from its own prices, so M38 hid it wrongly; it now has its own row under Commodities.
Run from the repo root after M40 (price history): python3 design/build/m41_watchlist_brent.py
"""
import hashlib, sys

P = 'app/market-desk.html'
BASE = '0842debed323966ed742b8df5852f80f59a06bb8989515dee3786bf8ab2f1945'
raw = open(P, 'rb').read(); s = raw.decode('utf-8')
if 'MARKET DESK M41' in s: sys.exit('M41 already applied')
if hashlib.sha256(raw).hexdigest() != BASE: sys.exit('base SHA mismatch: found ' + hashlib.sha256(raw).hexdigest())
a = 'const t=mkTw(a);if(L.indexOf(a)<0&&(a===EX.sym||!(t!==a&&A.indexOf(t)>=0)))L.push(a)'
b = 'const t=pvCt(a);/* MARKET DESK M41: same contract, from his files */if(L.indexOf(a)<0&&(a===EX.sym||!(t&&A.indexOf(t)>=0)))L.push(a)'
if s.count(a) != 1: sys.exit('wlMarkets line not found once')
s = s.replace(a, b)
c = "/* his markets, then his perps that aren't the same market as one of them (unless that perp is the one on the chart) */"
if s.count(c) != 1: sys.exit('wlMarkets comment not found once')
s = s.replace(c, "/* his markets, then his perps that aren't the same contract as one of them (unless that perp is the one on the chart); M41: pvCt, not mkTw */")
out = s.encode('utf-8'); open(P, 'wb').write(out)
print('M41 applied:', hashlib.sha256(out).hexdigest())

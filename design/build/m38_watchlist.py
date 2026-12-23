#!/usr/bin/env python3
"""MARKET DESK M38 (DECISIONS T-52): the Chart tab's Markets card in groups by market type.
- Tarun (23 Dec): "complete market watchlist redesign, since it is not easy to navigate now"; "same layout we design earlier for our
  market watchlist"; "Remove company names like hyperliquid and tradiefy"; approved the grouped design: "segregate get them in the market
  watchlist as per their type".
- Rows as on the Dec 16 board (docs/design-fidelity/board-Desk-1440.png): round symbol (mkIcon, the shared icon set), symbol, weekly bias,
  price, change. Groups: This week (his starred markets), Indices, Commodities, Crypto, Stocks, Forex, More; each folds on its header
  (sfpWlFold). One search box (the All perps box, [data-pvq]) finds his markets by symbol or name and, under them, every other market
  to add. "+" ([data-pvpick]) opens the list of markets to add. A perp that is one of his markets (mkTw) is shown once, as his market.
- Unchanged: prices, changes, bias, the live refresh, picking a market, the perps list and its stars, the folded strip, every other tab.
Run from the repo root after M37: python3 design/build/m38_watchlist.py
"""
import hashlib, sys

P = 'app/market-desk.html'
BASE = 'd8a03f11628cfdceed25902bfa1188049d195f381007894d49ffeb44784ce216'
raw = open(P, 'rb').read(); s = raw.decode('utf-8')
if 'MARKET DESK M38' in s: sys.exit('M38 already applied')
if hashlib.sha256(raw).hexdigest() != BASE: sys.exit('base SHA mismatch: found ' + hashlib.sha256(raw).hexdigest())


def R(a, b, n=1):
    global s
    c = s.count(a)
    if c != n: sys.exit('expected %d match(es), found %d for: %s' % (n, c, a[:100]))
    s = s.replace(a, b)


here = __file__.rsplit('/', 1)[0] + '/' if '/' in __file__ else ''
CSS = open(here + 'm38_watchlist.css').read()
JS = open(here + 'm38_watchlist.js').read()

# ---------- CSS, after the M35 block (the perps rules it builds on) ----------
R('/* END MARKET DESK M35 */\n', '/* END MARKET DESK M35 */\n' + CSS)

# ---------- the grouped card's code, before the top bar code ----------
R('\n/* ---------- MARKET DESK M3: top bar (replaces the sidebar navigation) ---------- */',
  '\n' + JS + '\n/* ---------- MARKET DESK M3: top bar (replaces the sidebar navigation) ---------- */')

# ---------- a market's tooltip gives its full name ("EURUSD · Euro / US Dollar"), in the card, the strip and the live refresh ----------
R('tip:a+"  "+ps+(cs?"  "+cs:"")+(bias?" · weekly "+bias:"")}', 'tip:a+(wlName(a)!==a?" · "+wlName(a):"")+"  "+ps+(cs?"  "+cs:"")+(bias?" · weekly "+bias:"")}/* MARKET DESK M38 */')

# ---------- the left column's Markets card is the grouped one ----------
a = 'function mdWlCard(){'; e = '/* MARKET DESK M35: PERPS section */'
i = s.find(a); j = s.find(e, i)
if s.count(a) != 1 or j < 0 or j - i > 2000: sys.exit('mdWlCard not found once')
s = s[:i] + 'function mdWlCard(){return wlCard()}/* MARKET DESK M38: the Markets card in groups by type (wlCard) */' + s[j + len(e):]

out = s.encode('utf-8'); open(P, 'wb').write(out)
print('M38 applied:', hashlib.sha256(out).hexdigest())

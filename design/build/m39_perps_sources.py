#!/usr/bin/env python3
"""MARKET DESK M39 (DECISIONS T-53): perps take their candles from the best source for their kind.
- Tarun (23 Dec): "there are not candles visible accross all timeframes", then "shall we try some other than hyperliquid, it doesnt seem
  convininet and has a budget and sometime doesnt even loads on time", and "even if it diiefers in pricing the structure should remains the sam".
- The Nasdaq 100, S&P 500, Dow, gold, WTI and FX perps chart from his own cTrader files (US100, US500, US30, XAUUSD, USOIL and the pairs), so they
  load at once, have the same history as his cTrader charts and follow his live feed. If those files are missing, the server's candles are used.
- Crypto comes from Binance and the rest from Hyperliquid, through the Mac app's server (marketdata/perps.py); the app asks the server as before.
- When the server on his Mac is an older one (no perps answer it can read), the chart says to run the install command again.
- Replaces whole the M35/M37 functions pvGet, pvLoad, pvMarkets, pvRow and pvTick. Forex is untouched. Run after M38 (the grouped Markets card).
"""
import hashlib, re, sys

P = 'app/market-desk.html'
BASE = '8d53a8bfc39b765718bee38d5cc0a8fd05aabca8c10f085858b3a42c6d5f5b9c'
raw = open(P, 'rb').read(); s = raw.decode('utf-8')
if 'MARKET DESK M39' in s: sys.exit('M39 already applied')
if hashlib.sha256(raw).hexdigest() != BASE: sys.exit('base SHA mismatch: found ' + hashlib.sha256(raw).hexdigest())

NEXT = re.compile(r'\n(?:async function |function |var |document\.|setInterval|/\*)')


def func(src, name):
    """the whole text of a top-level function (up to the next top-level line)"""
    m = re.search(r'(?:^|\n)((?:async )?function ' + name + r'\()', src)
    if not m: sys.exit('no function ' + name)
    i = m.start(1); j = NEXT.search(src, i + 1)
    return src[i:j.start() + 1 if j else len(src)]


NEW = open(__file__.replace('.py', '.js')).read()
for name in ('pvGet', 'pvLoad', 'pvMarkets', 'pvRow', 'pvTick'):
    old, new = func(s, name), func(NEW, name)
    if s.count(old) != 1: sys.exit('expected one ' + name)
    if name == 'pvGet':      # the M39 helpers and their comment come right after pvGet
        new = NEW[:NEW.index('async function pvLoad(')]
    s = s.replace(old, new)



def R(a, b, n=1):
    global s
    c = s.count(a)
    if c != n: sys.exit('expected %d match(es), found %d for: %s' % (n, c, a[:100]))
    s = s.replace(a, b)


# ---------- a fresh load of a cTrader market also refreshes the perps that chart from it (review, 23 Dec) ----------
R('[c(L.bar5)]:[],L.bar1?[c(L.bar1)]:[])}}catch(e){}\n  D.at=Date.now();DK.data[sym]=D;return D}',
  '[c(L.bar5)]:[],L.bar1?[c(L.bar1)]:[])}}catch(e){}\n  D.at=Date.now();DK.data[sym]=D;for(const k in DK.data)if(pvIs(k)&&pvCt(k)===sym&&!DK.data[k].perp)DK.data[k]=D;/* MARKET DESK M39 */return D}')
# ---------- an older server is named where he looks ----------
R('function pvNoData(a){return"<b>No prices for "+esc(pvName(a))+"</b><span>"+(PV.err?esc(PV.err)+". ":"")',
  'function pvNoData(a){return"<b>No prices for "+esc(pvName(a))+"</b><span>"+(PV.err?esc(PV.err)+". ":PV.old?esc(pvWhy({status:404}))+". ":"")')
R("let h=!q&&(PV.missing||[]).length?", "let h=(PV.old?'<p class=\"pvnote\">'+esc(pvWhy({status:404}))+'.</p>':\"\")+(!q&&(PV.missing||[]).length?")
R("esc(PV.missing.join(\", \"))+'</p>':\"\";", "esc(PV.missing.join(\", \"))+'</p>':\"\");")

# ---------- every market printed as text goes through mkName (Tarun: no raw codes such as "HL:SOL" on screen) ----------
# A market id inside an HTML attribute that the code reads back (data-*, value, id ...) stays as it is; mkName(x) is x for every
# non-perp market, so forex text is unchanged.
NAMEV = r'(?:a|cur\.a|EX\.sym|sym|t\.asset|g\.a|r\.a|x\.a|C\.a|s\.a|o\.sym|p\.sym|d\.sym|w\.asset|t\.sym|o\.a|q\.a|tr\.asset|DK\.sym|asset)'
KEEP = re.compile(r'(?:data-[\w-]+|value|id|href|src|for|name|class)="\'\+$')
s = re.sub(r'esc\((' + NAMEV + r')\)', lambda m: m.group(0) if KEEP.search(s[max(0, m.start() - 40):m.start()]) else 'esc(mkName(' + m.group(1) + '))', s)

R('"opens "+a+" in the Journal (this week)"', '"opens "+mkName(a)+" in the Journal (this week)"')
R("' title=\"'+esc(q[1]+\": \"+q[2]+(q[3]?\"\":a))+'\" aria-label=\"'+esc(q[1]+\": \"+q[2]+(q[3]?\"\":a))+'\"'",
  "' title=\"'+esc(q[1]+\": \"+q[2]+(q[3]?\"\":mkName(a)))+'\" aria-label=\"'+esc(q[1]+\": \"+q[2]+(q[3]?\"\":mkName(a)))+'\"'")
R('sum:esc(L&&!L.empty?a+" "+wtFx(', 'sum:esc(L&&!L.empty?mkName(a)+" "+wtFx(')
R('const tip=a+" \\u00b7 "+g.res[0]', 'const tip=mkName(a)+" \\u00b7 "+g.res[0]')
R('svg(H,s,a+(L&&L.src==="4H"?" 4H closes"', 'svg(H,s,mkName(a)+(L&&L.src==="4H"?" 4H closes"')

out = s.encode('utf-8'); open(P, 'wb').write(out)
print('M39 applied:', hashlib.sha256(out).hexdigest())

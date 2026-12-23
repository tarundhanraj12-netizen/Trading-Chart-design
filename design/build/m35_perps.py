#!/usr/bin/env python3
"""MARKET DESK M35 (DECISIONS T-49): Hyperliquid perps on the Chart tab, beside the cTrader markets.
- Tarun (23 Dec): "can we add all perps charts too there", "i like hyperliquid, i mean we can have both", "Yes, add it now".
- The left column gets a PERPS · HYPERLIQUID section under MARKETS: his own list of perps (BTC, ETH and SOL to start, kept in this
  browser as sfpPerps) plus the perp on the chart, and an All perps finder that lists every listed Hyperliquid perp, busiest first,
  with a search box and a star to keep one in the list. A perp opens on the same chart as any market: timeframes 1m to M, drawings,
  positions, overlays and Replay as they are.
- Candles come from the Mac app's server (/api/perps/chart and /api/perps/live, marketdata/hyperliquid.py), not from the cTrader files;
  the running candle moves every second while a perp is on the chart. Ids are "HL:" + coin, shown as "BTC-PERP" and "Hyperliquid perp".
- Every change is behind pvIs(): forex markets, their files, the live feed and the markets rows above PERPS behave exactly as before.
Run from the repo root after M34: python3 design/build/m35_perps.py
"""
import hashlib, sys

P = 'app/market-desk.html'
BASE = '27676fc208adde5af2405c7e3e7b44a82c65e2cd42ed963f116b6eb9cf85f0bb'
raw = open(P, 'rb').read(); s = raw.decode('utf-8')
if 'MARKET DESK M35' in s: sys.exit('M35 already applied')
if hashlib.sha256(raw).hexdigest() != BASE: sys.exit('base SHA mismatch: found ' + hashlib.sha256(raw).hexdigest())


def R(a, b, n=1):
    global s
    c = s.count(a)
    if c != n: sys.exit('expected %d match(es), found %d for: %s' % (n, c, a[:100]))
    s = s.replace(a, b)


CSS = open(__file__.replace('.py', '.css')).read()
JS = open(__file__.replace('.py', '.js')).read()

# ---------- CSS, after the M34 block ----------
R('/* END MARKET DESK M34 */\n/* MARKET DESK M31 (T-45)', '/* END MARKET DESK M34 */\n' + CSS + '/* MARKET DESK M31 (T-45)')

# ---------- the perps code, before the top bar code ----------
R('\n/* ---------- MARKET DESK M3: top bar (replaces the sidebar navigation) ---------- */',
  '\n' + JS + '\n/* ---------- MARKET DESK M3: top bar (replaces the sidebar navigation) ---------- */')

# ---------- a perp's candles come from the server, in the same shape as the cTrader files' ----------
R('async function dkLoadData(sym,force){if(DK.data[sym]&&!force)return DK.data[sym];if(!await ensureFs())throw new Error("fs");',
  'async function dkLoadData(sym,force){if(DK.data[sym]&&!force)return DK.data[sym];if(pvIs(sym))return pvLoad(sym);/* MARKET DESK M35 */if(!await ensureFs())throw new Error("fs");')

# ---------- markets rows, icons and names ----------
R('function mdWlRow(a,P){const D=DK.data[a]',
  'function mdWlRow(a,P){if(pvIs(a))return pvRow(a);/* MARKET DESK M35 */const D=DK.data[a]')
R('function mdSym(a,px,ring){const p=MDAS[a],w=px+4;',
  'function mdSym(a,px,ring){if(pvIs(a))return pvIcon(a,px);/* MARKET DESK M35 */const p=MDAS[a],w=px+4;')
R("""'</span></button>'}).join("")+'</div><div class="mkd"></div></section>'}""",
  """'</span></button>'}).join("")+'</div>'+pvSec()+'<div class="mkd"></div></section>'}/* MARKET DESK M35: PERPS section */""")
R("""+mdBias(r,true)+'</button>'}).join("")+'</div>'}""",
  """+mdBias(r,true)+'</button>'}).join("")+'</div>'+pvStrip()}/* MARKET DESK M35 */""")
R("""<b>'+esc(EX.sym)+'</b><small>cTrader CFD</small>""",
  """<b>'+esc(pvIs(EX.sym)?pvName(EX.sym):EX.sym)+'</b><small>'+(pvIs(EX.sym)?"Hyperliquid perp":"cTrader CFD")+'</small>""")
R("""'<b>'+esc(a)+'</b><small>cTrader CFD</small>'""",
  """'<b>'+esc(pvIs(a)?pvName(a):a)+'</b><small>'+(pvIs(a)?"Hyperliquid perp":"cTrader CFD")+'</small>'""")
R("""'<b>'+esc(EX.sym)+' \\u00b7 '""", """'<b>'+esc(pvIs(EX.sym)?pvName(EX.sym):EX.sym)+' \\u00b7 '""", 2)

# ---------- a perp stays on the chart (it isn't one of the asset list's markets) ----------
R('if(all.indexOf(EX.sym)<0)EX.sym=list[0];', 'if(all.indexOf(EX.sym)<0&&!pvIs(EX.sym))EX.sym=list[0];/* MARKET DESK M35 */')

# ---------- the chart's empty state names Hyperliquid for a perp ----------
R('if(!D)m=EXD[a]===false?"<b>No cTrader prices for "',
  'if(!D)m=EXD[a]===false?pvIs(a)?pvNoData(a):"<b>No cTrader prices for "')

# ---------- perps trade every day: the space right of the last candle doesn't skip weekends for them ----------
R('let t=lastT+step,g=0;', 'let t=lastT+step,g=0;const pv=pvIs(EX.sym);/* MARKET DESK M35 */')
R('const closed=wd===6||(wd===5&&h>=17)||(wd===0&&h<18);if(step>=86400?!(wd===0||wd===6):!closed)out.push(t)',
  'const closed=!pv&&(wd===6||(wd===5&&h>=17)||(wd===0&&h<18));if(step>=86400?pv||!(wd===0||wd===6):!closed)out.push(t)')

# ---------- clicks: All perps, the star, and a perp picked in the finder closes it ----------
R('if(d.exsym){exSetSym(d.exsym);render();return}',
  'if(d.pvpick){pvPick();return}if(d.pvpin){pvPin(d.pvpin);return}/* MARKET DESK M35 */if(d.exsym){if(d.pvx)PV.open=false;exSetSym(d.exsym);render();return}')

out = s.encode('utf-8'); open(P, 'wb').write(out)
print('M35 applied:', hashlib.sha256(out).hexdigest())

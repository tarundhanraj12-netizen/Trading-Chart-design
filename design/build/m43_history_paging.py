#!/usr/bin/env python3
"""MARKET DESK M43 (DECISIONS T-57): years of price history on every timeframe, without lag.
- Tarun (23 Dec): "i want more data atleast like 50 years of data for all of them whenever possible , accross all the timeframes i have",
  "Find out way also such that there must be no lag at all".
- M40's history read is replaced (design/build/m42_history_paging.js): only the Chart tab's market reads history; a chart opens with the newest
  5000 kept candles of each timeframe and pages older ones in, 20000 at a time, as the view nears the oldest (up to 100000 a timeframe);
  forex 1H, 4H and D take the store's own cTrader candles.
- Replay holds the last 30000 candles before its point, and a step forward appends the next candle (series.update, and the new space
  right of it) instead of redrawing every candle (setData), so a step costs about the same with any amount of history.
- The loaded candles themselves are untouched; other tabs load as before M40. Run after M42 (markets everywhere).
"""
import hashlib, sys

P = 'app/market-desk.html'
BASE = '51371c20c78647737d39e1735ee59e8e1dd74f6e5e06b951cb9e25040730d1cc'
raw = open(P, 'rb').read(); s = raw.decode('utf-8')
if 'MARKET DESK M43' in s: sys.exit('M43 already applied')
if hashlib.sha256(raw).hexdigest() != BASE: sys.exit('base SHA mismatch: found ' + hashlib.sha256(raw).hexdigest())


def R(a, b, n=1):
    global s
    c = s.count(a)
    if c != n: sys.exit('expected %d match(es), found %d for: %s' % (n, c, a[:100]))
    s = s.replace(a, b)


JS = open(__file__.replace('.py', '.js')).read()
i = s.index('/* ---------- MARKET DESK M40 (T-54): price history for Replay ----------')
j = s.index('\n', s.index('window.__mdHS=', i)) + 1
s = s[:i] + JS + s[j:]
# history for the Chart tab's market only (and its cTrader twin)
R('if(pvIs(sym))return pvLoad(sym).then(async D=>D&&D.perp?hsAdd(sym,D,await hsGet(sym)):D);/* MARKET DESK M35, M40 */',
  'if(pvIs(sym))return pvLoad(sym).then(async D=>{if(D&&!D.hs&&hsWant(sym)){const t=D.perp?sym:pvCt(sym);if(t)hsAdd(t,D,await hsGet(t))}return D});/* MARKET DESK M35, M40, M43 */')
R('  hsAdd(sym,D,await hsGet(sym));/* MARKET DESK M40 */', '  if(hsWant(sym))hsAdd(sym,D,await hsGet(sym));/* MARKET DESK M40, M43 */')
# the Chart tab's market reloads once to take its history when it was loaded by another tab without it
R('function exData(a){if(!(desk&&desk.fs))return null;const D=DK.data[a],old=!D||Date.now()-(D.at||0)>60000;',
  'function exData(a){if(!(desk&&desk.fs))return null;const D=DK.data[a],old=!D||Date.now()-(D.at||0)>60000||(!D.hs&&hsOn()&&a===EX.sym);/* MARKET DESK M43 */')
# Replay: it holds the last RP_WIN candles before its point (not all of them), and a step forward appends the next candle instead of
# redrawing them all (the chart library's work per step grows with the candles held)
R('function exApply(){const rp=EX.rp;EX.bars=rp?EX.all.filter(b=>b.time<=rp.t):EX.all;',
  'function exApply(){const rp=EX.rp;EX.bars=rp?exRpWin(rp.t):EX.all;/* MARKET DESK M43 */')
R('if(n>0){const nx=EX.all.find(b=>b.time>rp.t);if(!nx){exRpStop();exRpUi();toast("Replay reached the latest candle");return}rp.t=nx.time;EX.bars=EX.bars.concat([nx]);exSet();exLegend();exOverlay(true);exRpUi();return}',
  'if(n>0){const nx=EX.all[exRpAt(rp.t)];if(!nx){exRpStop();exRpUi();toast("Replay reached the latest candle");return}rp.t=nx.time;'
  '/* MARKET DESK M43: append, not redraw */const L=EX.bars[EX.bars.length-1];if(EX.wsS&&EX.bars!==EX.all&&L&&L.time<nx.time){EX.bars.push(nx);EX.nShown=EX.bars.length;EX.series.update(nx);'
  'const F0=EX.fut||[],L0=F0.length?F0[F0.length-1]:0;EX.fut=exFut(nx.time,EX_TF[EX.tf][1]);for(const t of EX.fut)if(t>L0)EX.wsS.update({time:t})}'
  'else{EX.bars=EX.bars.concat([nx]);exSet()}exLegend();exOverlay(true);exRpUi();return}')
R('function exRpStop(){', 'const RP_WIN=30000;/* MARKET DESK M43: index of the first candle after t, and Replay\'s candles up to t (the last RP_WIN) */\n'
  'function exRpAt(t){const A=EX.all;let lo=0,hi=A.length;while(lo<hi){const m=(lo+hi)>>1;A[m].time<=t?lo=m+1:hi=m}return lo}\n'
  'function exRpWin(t){const i=exRpAt(t);return EX.all.slice(Math.max(0,i-RP_WIN),i)}\nfunction exRpStop(){')

out = s.encode('utf-8'); open(P, 'wb').write(out)
print('M43 applied:', hashlib.sha256(out).hexdigest())

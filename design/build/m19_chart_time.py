#!/usr/bin/env python3
"""MARKET DESK M19 (DECISIONS T-28): two small time labels Tarun asked for.
- The Chart tab's crosshair time label adds the weekday: "Thu 17 Dec '26 09:30" (daily and longer candles: "Thu 17 Dec '26").
  Candle times are New York wall-clock seconds, so the label reads them as UTC, as the axis does.
- The New York clock in the top bar shows seconds (it already ticks every second).
Run from the repo root after M18: python3 design/build/m19_chart_time.py
"""
import hashlib, sys

P = 'app/market-desk.html'
BASE = '46d1f648e983fe1a4d05fe84f514205c2ac50bf5868f6dfba690904db64bdac8'
raw = open(P, 'rb').read(); s = raw.decode('utf-8')
if 'MARKET DESK M19' in s: sys.exit('M19 already applied')
if hashlib.sha256(raw).hexdigest() != BASE: sys.exit('base SHA mismatch: found ' + hashlib.sha256(raw).hexdigest())


def R(a, b, n=1):
    global s
    c = s.count(a)
    if c != n: sys.exit(f'expected {n} x {a[:90]!r}, found {c}')
    s = s.replace(a, b)


R('timeScale:{borderColor:MC("--line"),timeVisible:true,secondsVisible:false,rightOffset:12},crosshair:{mode:0}});',
  'timeScale:{borderColor:MC("--line"),timeVisible:true,secondsVisible:false,rightOffset:12},crosshair:{mode:0},localization:{timeFormatter:exCrossTime}});')
R('function mdNyTime(){try{return new Intl.DateTimeFormat("en-GB",{timeZone:"America/New_York",hour:"2-digit",minute:"2-digit",hourCycle:"h23"}).format(new Date())}catch(e){return""}}',
  'function mdNyTime(){try{return new Intl.DateTimeFormat("en-GB",{timeZone:"America/New_York",hour:"2-digit",minute:"2-digit",second:"2-digit",hourCycle:"h23"}).format(new Date())}catch(e){return""}}/* MARKET DESK M19: seconds */\n'
  '/* MARKET DESK M19 (T-28): the Chart tab\'s crosshair time with its weekday: "Thu 17 Dec \'26 09:30" (New York wall clock, read as UTC like the axis) */\n'
  'function exCrossTime(t){const d=typeof t==="number"?new Date(t*1000):t&&t.year?new Date(Date.UTC(t.year,t.month-1,t.day)):null;if(!d||isNaN(d))return"";const p=n=>String(n).padStart(2,"0");\n'
  '  return WD[d.getUTCDay()]+" "+d.getUTCDate()+" "+MON[d.getUTCMonth()]+" \'"+p(d.getUTCFullYear()%100)+((EX_TF[EX.tf]||[0,0])[1]<86400?" "+p(d.getUTCHours())+":"+p(d.getUTCMinutes()):"")}')

open(P, 'wb').write(s.encode('utf-8'))
print('M19 applied:', hashlib.sha256(s.encode('utf-8')).hexdigest())

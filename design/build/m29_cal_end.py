#!/usr/bin/env python3
"""MARKET DESK M29 (DECISIONS T-42): the Calendar says when its file ends.
- Tarun (20 Dec): "check if the calendar news and earnings is autopopulated".
- Found: the app reads ~/TradingCharts/forexfactory_calendar_ET.csv and earnings_calendar_ET.csv, written by daily_update.py, a script that
  lives only on his Mac (not in this repository). When that file stops short of the week on screen, the week simply showed no news,
  which looks like a quiet week rather than a missing file.
- Now: when the economic calendar file ends before the last day of the week shown, the Calendar tab's notes say so in one line, with the
  file's last date. Nothing else changes; the server side keeps the files filled (mac-app/server.py, same date).
Run from the repo root after M28: python3 design/build/m29_cal_end.py
"""
import hashlib, sys

P = 'app/market-desk.html'
BASE = '8db545d795f3f8e2fdc29ff5b753d486b00eaf2ffaed37c5073e467ed51af198'
raw = open(P, 'rb').read(); s = raw.decode('utf-8')
if 'MARKET DESK M29' in s: sys.exit('M29 already applied')
if hashlib.sha256(raw).hexdigest() != BASE: sys.exit('base SHA mismatch: found ' + hashlib.sha256(raw).hexdigest())


def R(a, b, n=1):
    global s
    c = s.count(a)
    if c != n: sys.exit('expected %d match(es), found %d for: %s' % (n, c, a[:100]))
    s = s.replace(a, b)


R('EC.news=t.split(/\\r?\\n/).slice(1).filter(l=>l.length>11)}',
  'EC.news=t.split(/\\r?\\n/).slice(1).filter(l=>l.length>11);EC.last=EC.news.reduce((m,l)=>{const d=l.slice(0,10);return /^\\d{4}-\\d\\d-\\d\\d$/.test(d)&&d>m?d:m},"")/* MARKET DESK M29 */}')
R("""    (EC.err?'<p class="el-ne">'+esc(EC.err)+'</p>':"")+(sync?'<p class="el-ns">'+esc(sync)+'</p>':"");""",
  """    (EC.err?'<p class="el-ne">'+esc(EC.err)+'</p>':"")+elEnd(C)+(sync?'<p class="el-ns">'+esc(sync)+'</p>':"");""")
R('function elNotes(C){',
  '/* MARKET DESK M29: one line when the calendar file stops before the end of the week shown */\n'
  'function elEnd(C){if(!C.fs||EC.err||!EC.news||!EC.last||EC.last>=add(C.s0,6))return"";const d=dt(EC.last),day=["Sun","Mon","Tue","Wed","Thu","Fri","Sat"][d.getUTCDay()]+" "+d.getUTCDate()+" "+MON[d.getUTCMonth()];\n'
  '  return\'<p class="el-ne">The news calendar file ends on \'+esc(day)+\', so \'+(EC.last<C.s0?"this week\\u2019s news isn\\u2019t":"the rest of this week isn\\u2019t")+\' in it yet.</p>\'}\n'
  'function elNotes(C){')
open(P, 'wb').write(s.encode('utf-8'))
print('M29 applied:', hashlib.sha256(s.encode('utf-8')).hexdigest())

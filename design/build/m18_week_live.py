#!/usr/bin/env python3
"""MARKET DESK M18 (DECISIONS T-27): the Week tab's line chart follows the live feed every second, and three fixes Tarun asked for.
- lvTick (the one-second live tick) now also runs while the Week tab is open. It merges live.json's running candles into the loaded
  prices, as it does for the Chart tab, then redraws the Week tab's timeline and chart (wtDraw), not the whole tab.
- It redraws only when the last 15m candle of an asset the tab shows has changed, and waits while the keyboard focus or the pointer's
  tooltip is inside the timeline or the chart, so a hover or a focused button isn't lost, and catches up on the next tick after.
  The rest of the tab (prices in the lists, % today) still re-reads every minute.
- wtLane's cache key includes the last 15m candle, so a running candle that changes in place redraws the lane.
- The main lane's line is drawn in the theme's blue (--acc) with a soft glow, and while prices are live its last point has a glowing head
  (his screen recording, in Market Desk's blue). Only the line's look changes.
- Fix: the Watch popover on the Chart tab was clipped by the drawing bar's sideways scroll (.exbox .drwbar overflow-x:auto), so pressing
  Watch seemed to do nothing. The bar now lets a popover show while one is open (the Opacity popover had the same problem).
- Fix: DXY is in the default market list (it sets the DXY check for the pairs). A journal with its own list keeps that list.
Run from the repo root: python3 design/build/m18_week_live.py
"""
import hashlib, sys

P = 'app/market-desk.html'
BASE = 'bb5f5f1b00b12ddb1d5c4f51ea3624dd339b371b6f0f1fee01e5207cf314f3e8'
raw = open(P, 'rb').read(); s = raw.decode('utf-8')
if 'MARKET DESK M18' in s: sys.exit('M18 already applied')
if hashlib.sha256(raw).hexdigest() != BASE: sys.exit('base SHA mismatch: found ' + hashlib.sha256(raw).hexdigest())


def R(a, b, n=1):
    global s
    c = s.count(a)
    if c != n: sys.exit(f'expected {n} x {a[:90]!r}, found {c}')
    s = s.replace(a, b)


# the live tick also runs on the Week tab
R('async function lvTick(){const ex=S.view==="exec"&&EX.series&&EX.sym,dk=S.view==="desk"&&DK.series&&DK.sym;if(LV.busy||!(desk&&desk.fs)||document.hidden||!(ex||dk))return;',
  'async function lvTick(){const ex=S.view==="exec"&&EX.series&&EX.sym,dk=S.view==="desk"&&DK.series&&DK.sym,pl=S.view==="plan"&&!!WT.C;if(LV.busy||!(desk&&desk.fs)||document.hidden||!(ex||dk||pl))return;')
R('    if(ex)exLiveDraw();if(dk)dkLiveDraw()}finally{LV.busy=false}}',
  '    if(ex)exLiveDraw();if(dk)dkLiveDraw();if(pl)wtLiveDraw()}finally{LV.busy=false}}\n'
  '/* MARKET DESK M18 (T-27): the Week tab follows the live feed every second. Only the timeline and the chart are redrawn (wtDraw), and only\n'
  '   when the last 15m candle of an asset the tab shows has changed or the feed goes live or stops; it waits while the focus or a hovered tooltip is inside them. */\n'
  'function wtLiveDraw(){const C=WT.C;if(!C||S.view!=="plan")return;\n'
  '  const sig=(LV.on?"on|":"off|")+C.order.map(g=>{const D=DK.data[g.a],r=D&&D.m15&&D.m15[D.m15.length-1];return r?g.a+":"+r.join(","):""}).join("|");\n'
  '  if(WT.liveSig==null&&!LV.on){WT.liveSig=sig;return}if(sig===WT.liveSig)return;\n'
  '  const a=document.activeElement,hov=b=>{try{return!!b.querySelector(":hover > title")}catch(e){return false}};\n'
  '  if([$("wtTl"),$("wtChart")].some(b=>b&&((a&&a!==document.body&&b.contains(a))||hov(b))))return;\n'
  '  WT.liveSig=sig;wtDraw()}')
# a redraw that waited (focus or hover) catches up on the next tick, even when live.json hasn't changed since
R('if(!LV.on||!LV.j||LV.j._done===LV.at)return;LV.j._done=LV.at;',
  'if(!LV.on||!LV.j||LV.j._done===LV.at){if(pl)wtLiveDraw();return}LV.j._done=LV.at;')
# a running candle changes in place: the lane's cache key includes the last 15m candle
R('function wtLane(a,mon){const D=DK.data[a];if(!D||!D.m15)return null;const k=mon+"|"+(D.at||0)+"|"+D.m15.length,c=WT.lane[a];',
  'function wtLane(a,mon){const D=DK.data[a];if(!D||!D.m15)return null;const k=mon+"|"+(D.at||0)+"|"+D.m15.length+"|"+(D.m15.length?D.m15[D.m15.length-1].join(","):""),c=WT.lane[a];')
# the comment over the minute re-read
R('/* the prices of the open week and the picks are re-read every minute while the tab is open (the files the daily job and the live feed write) */',
  '/* the prices of the open week and the picks are re-read every minute while the tab is open (the files the daily job and the live feed write);\n'
  '   between those reads the running candle comes from live.json every second (M18, lvTick) */')

# the main lane's line: blue with a glow; a glowing head while live
R("""    s+='<polyline points="'+L.path.filter(p=>p[0]>=C.M0&&p[0]<=C.M1).map(p=>X(p[0]).toFixed(1)+","+Y(p[1]).toFixed(1)).join(" ")+'" style="fill:none;stroke:var(--ink);stroke-width:1.5;stroke-linejoin:round"/>';""",
  """    {const pts=L.path.filter(p=>p[0]>=C.M0&&p[0]<=C.M1).map(p=>X(p[0]).toFixed(1)+","+Y(p[1]).toFixed(1)).join(" ");s+='<polyline class="wt-pglow" points="'+pts+'"/><polyline class="wt-pline" points="'+pts+'"/>'}/* MARKET DESK M18 */""")
R("""    s+=wtLastSvg(L,c,Y,up,3.4,.7,true);""",
  """    if(LV.on&&C.inWk&&now-L.lastM<=30)s+='<circle class="wt-phalo" cx="'+X(L.lastM).toFixed(1)+'" cy="'+Y(L.last).toFixed(1)+'" r="'+(f*.75).toFixed(1)+'"/>';/* MARKET DESK M18: live head */
    s+=wtLastSvg(L,c,Y,up,3.4,.7,true);""")
CSS = r'''/* MARKET DESK M18 (T-27): the Week tab's main lane line in the theme's blue with a soft glow, a glowing head while prices are live;
   the drawing bar on the Chart tab lets an open popover (Watch, Opacity) show instead of clipping it */
.wk2 .wt-pline{fill:none;stroke:var(--acc);stroke-width:2;stroke-linejoin:round;stroke-linecap:round}
.wk2 .wt-pglow{fill:none;stroke:var(--acc);stroke-width:6;stroke-opacity:.3;stroke-linejoin:round;stroke-linecap:round;filter:blur(3px)}
.wk2 .wt-phalo{fill:var(--acc);opacity:.5;filter:blur(4px)}
.exbox .drwbar:has(.drwop){overflow:visible}
/* END MARKET DESK M18 */
'''
R('/* END MARKET DESK M17 */\n', '/* END MARKET DESK M17 */\n' + CSS)
# DXY in the default market list
R('DEFAULT_ASSETS=["EURUSD","GBPUSD","USDJPY","AUDUSD","USDCHF","NZDUSD","XAUUSD","USOIL","US100","US500","US30"];',
  'DEFAULT_ASSETS=["EURUSD","GBPUSD","USDJPY","AUDUSD","USDCHF","NZDUSD","XAUUSD","USOIL","US100","US500","US30","DXY"];/* MARKET DESK M18: DXY */')

open(P, 'wb').write(s.encode('utf-8'))
print('M18 applied:', hashlib.sha256(s.encode('utf-8')).hexdigest())

#!/usr/bin/env python3
"""MARKET DESK M21 (DECISIONS T-30): the Week tab's line loses its glow; a point of light travels along it from start to end.
- Tarun (17 Dec): "i didnt like the glow, i dont want glow, i want a travelling light start to end of the line just like in animation".
- The main lane's line is the plain blue line (wt-pline). The glow under it (wt-pglow) and the glowing live head (wt-phalo) are removed.
- A small light (wt-plight: a soft blue dot with a white centre, no blur) runs along the line from its first point to its last, every 4 s,
  at an even speed, and starts again. Its place comes from the clock (performance.now), so the redraw every second while prices are live
  doesn't restart it. It only runs while the Week tab is showing and the window is visible.
Run from the repo root after M20: python3 design/build/m21_week_light.py
"""
import hashlib, sys

P = 'app/market-desk.html'
BASE = '4979e05c90b7535995b11bfd6ae91f25f58b409a2b9f46e62d946de35bbe1444'
raw = open(P, 'rb').read(); s = raw.decode('utf-8')
if 'MARKET DESK M21' in s: sys.exit('M21 already applied')
if hashlib.sha256(raw).hexdigest() != BASE: sys.exit('base SHA mismatch: found ' + hashlib.sha256(raw).hexdigest())


def R(a, b, n=1):
    global s
    c = s.count(a)
    if c != n: sys.exit(f'expected {n} x {a[:90]!r}, found {c}')
    s = s.replace(a, b)


# the line: plain blue, then the light (placed at the line's first point until the animation moves it)
R("""s+='<polyline class="wt-pglow" points="'+pts+'"/><polyline class="wt-pline" points="'+pts+'"/>'}/* MARKET DESK M18 */""",
  """s+='<polyline class="wt-pline" points="'+pts+'"/>'+(pts.indexOf(" ")>0?'<g class="wt-plight" transform="translate('+pts.slice(0,pts.indexOf(" "))+')"><circle r="'+(f*.55).toFixed(1)+'"/><circle class="wt-plc" r="'+(f*.2).toFixed(1)+'"/></g>':"")}/* MARKET DESK M21: plain line, travelling light */""")
# no glowing live head
R("""    if(LV.on&&C.inWk&&now-L.lastM<=30)s+='<circle class="wt-phalo" cx="'+X(L.lastM).toFixed(1)+'" cy="'+Y(L.last).toFixed(1)+'" r="'+(f*.75).toFixed(1)+'"/>';/* MARKET DESK M18: live head */
""", "")
# the animation: one frame loop, cheap when the Week tab isn't showing
R("""function wtLiveDraw(){""",
  """/* MARKET DESK M21 (T-30): the light runs along each lane line from its first point to its last every WT_LIGHT_MS, at an even speed.
   Its place comes from the clock, so a redraw (every second while live) doesn't restart it; nothing runs off the Week tab or in a hidden window. */
const WT_LIGHT_MS=4000;
function wtLight(){requestAnimationFrame(wtLight);if(S.view!=="plan"||document.hidden)return;const fr=(performance.now()%WT_LIGHT_MS)/WT_LIGHT_MS;
  document.querySelectorAll(".wk2 .wt-plight").forEach(g=>{const p=g.previousElementSibling;if(!p||typeof p.getTotalLength!=="function")return;
    try{const n=p.getAttribute("points");if(g._n!==n){g._n=n;g._l=p.getTotalLength()}const q=p.getPointAtLength(g._l*fr);g.setAttribute("transform","translate("+q.x.toFixed(1)+","+q.y.toFixed(1)+")")}catch(e){}})}
if(typeof requestAnimationFrame==="function")requestAnimationFrame(wtLight);
function wtLiveDraw(){""")
# CSS: the glow rules go; the light's look
R("""/* MARKET DESK M18 (T-27): the Week tab's main lane line in the theme's blue with a soft glow, a glowing head while prices are live;
   the drawing bar on the Chart tab lets an open popover (Watch, Opacity) show instead of clipping it */
.wk2 .wt-pline{fill:none;stroke:var(--acc);stroke-width:2;stroke-linejoin:round;stroke-linecap:round}
.wk2 .wt-pglow{fill:none;stroke:var(--acc);stroke-width:6;stroke-opacity:.3;stroke-linejoin:round;stroke-linecap:round;filter:blur(3px)}
.wk2 .wt-phalo{fill:var(--acc);opacity:.5;filter:blur(4px)}
""", """/* MARKET DESK M18 (T-27): the Week tab's main lane line in the theme's blue (its glow and glowing head removed in M21);
   the drawing bar on the Chart tab lets an open popover (Watch, Opacity) show instead of clipping it */
.wk2 .wt-pline{fill:none;stroke:var(--acc);stroke-width:2;stroke-linejoin:round;stroke-linecap:round}
""")
R("""/* END MARKET DESK M20 */
""", """/* END MARKET DESK M20 */
/* MARKET DESK M21 (T-30): the light that travels along the Week tab's line: a soft blue dot with a white centre, no blur */
.wk2 .wt-plight{pointer-events:none}
.wk2 .wt-plight circle{fill:var(--acc);fill-opacity:.35}
.wk2 .wt-plight .wt-plc{fill:var(--onacc);fill-opacity:1}
/* END MARKET DESK M21 */
""")

open(P, 'wb').write(s.encode('utf-8'))
print('M21 applied:', hashlib.sha256(s.encode('utf-8')).hexdigest())

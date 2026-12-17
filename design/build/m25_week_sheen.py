#!/usr/bin/env python3
"""MARKET DESK M25 (DECISIONS T-34): a soft sheen sweeps along the Week line, in place of the M21 dot.
- Tarun (17 Dec): the M21 light was "so ugly and distracting, like some sort of 2D cartoon animation"; "i wanted it to be glow light
  travelling smoothly"; "older windows 7 when we use to copy paste, there was a green progress bar ... you may get the idea";
  "stick to theme".
- The dot (two circles) and its loop go. The line stays the plain --acc blue line. Over it, the same line is drawn again with a moving
  gradient: a wide band of a lighter tint of the theme's blue (--acc mixed with --onacc), fading to nothing at both ends, with no dot
  and no halo. The band sweeps from the line's start to its end in 2.8 s, eased in and out, rests 0.5 s, and loops.
- Its place comes from the clock, so the redraw every second while live does not restart it. Nothing runs off the Week tab, in a hidden
  window, or when the system asks for reduced motion (then there is no sheen).
Run from the repo root after M24: python3 design/build/m25_week_sheen.py
"""
import hashlib, sys

P = 'app/market-desk.html'
BASE = '18e88d5643488b6580a2288ff8fa21a2dc398ea3add6e660e22e2cfc63772a1a'
raw = open(P, 'rb').read(); s = raw.decode('utf-8')
if 'MARKET DESK M25' in s: sys.exit('M25 already applied')
if hashlib.sha256(raw).hexdigest() != BASE: sys.exit('base SHA mismatch: found ' + hashlib.sha256(raw).hexdigest())


def R(a, b, n=1):
    global s
    c = s.count(a)
    if c != n: sys.exit('expected %d match(es), found %d for: %s' % (n, c, a[:90]))
    s = s.replace(a, b)


# markup: the line, then the same points again as the sheen, stroked with its own gradient (one id per drawing)
R('''s+='<polyline class="wt-pline" points="'+pts+'"/>'+(pts.indexOf(" ")>0?'<g class="wt-plight" transform="translate('+pts.slice(0,pts.indexOf(" "))+')"><circle r="'+(f*.55).toFixed(1)+'"/><circle class="wt-plc" r="'+(f*.2).toFixed(1)+'"/></g>':"")}/* MARKET DESK M21: plain line, travelling light */''',
  '''s+='<polyline class="wt-pline" points="'+pts+'"/>';if(pts.indexOf(" ")>0){const gid="wtsh"+(++WT_SH.n),x0=pts.slice(0,pts.indexOf(",")),x1=pts.slice(pts.lastIndexOf(" ")+1,pts.lastIndexOf(","));
      s+='<defs><linearGradient id="'+gid+'" gradientUnits="userSpaceOnUse" x1="-9999" y1="0" x2="-9998" y2="0"><stop offset="0" class="wt-pst0"/><stop offset=".5" class="wt-pst1"/><stop offset="1" class="wt-pst0"/></linearGradient></defs><polyline class="wt-psheen" points="'+pts+'" stroke="url(#'+gid+')" data-g="'+gid+'" data-x0="'+x0+'" data-x1="'+x1+'"/>'}}/* MARKET DESK M25: plain line + sheen */''')

# the loop: replaces the M21 dot loop
i = s.index('/* MARKET DESK M21 (T-30): the light runs along each lane line')
end_mark = 'if(typeof requestAnimationFrame==="function")requestAnimationFrame(wtLight);'
j = s.index(end_mark, i) + len(end_mark)
assert j - i < 1200, 'unexpected span'
s = s[:i] + r'''/* MARKET DESK M25 (T-34): the sheen on the Week line. A band 22% as wide as the line sweeps from before its start to past its end in
   WT_SH.ms, eased in and out, then rests WT_SH.rest; its place comes from the clock, so a redraw (every second while live) doesn't restart it.
   Nothing runs off the Week tab, in a hidden window, or with reduced motion (the gradient then stays off the line). */
const WT_SH={n:0,ms:2800,rest:500,rm:false};
try{WT_SH.rm=!!(window.matchMedia&&matchMedia("(prefers-reduced-motion: reduce)").matches)}catch(e){}
function wtSheen(){requestAnimationFrame(wtSheen);if(S.view!=="plan"||document.hidden||WT_SH.rm)return;
  const per=WT_SH.ms+WT_SH.rest,t=performance.now()%per,fr=t<WT_SH.ms?t/WT_SH.ms:1,e=fr<1?(1-Math.cos(Math.PI*fr))/2:1;
  document.querySelectorAll(".wk2 .wt-psheen").forEach(p=>{const g=document.getElementById(p.dataset.g);if(!g)return;const x0=+p.dataset.x0,x1=+p.dataset.x1;if(!(x1>x0))return;
    const w=(x1-x0)*.22,c=fr<1?x0-w+(x1-x0+2*w)*e:-9999;g.setAttribute("x1",(c-w).toFixed(1));g.setAttribute("x2",(c+w).toFixed(1))})}
if(typeof requestAnimationFrame==="function")requestAnimationFrame(wtSheen);''' + s[j:]

# CSS: the M21 dot rules go; the sheen uses the theme's blue and a lighter tint of it
i = s.index('/* MARKET DESK M21 (T-30): the light that travels along the Week tab')
j = s.index('/* END MARKET DESK M21 */', i) + len('/* END MARKET DESK M21 */')
assert j - i < 600, 'unexpected css span'
s = s[:i] + '''/* MARKET DESK M25 (T-34): the sheen on the Week line: the same line drawn again with a moving gradient, a lighter tint of the theme's blue fading to nothing at both ends */
.wk2 .wt-psheen{fill:none;stroke-width:2.6;stroke-linejoin:round;stroke-linecap:round;pointer-events:none}
.wk2 .wt-pst0{stop-color:var(--acc);stop-opacity:0}
.wk2 .wt-pst1{stop-color:color-mix(in srgb,var(--acc),var(--onacc) 55%);stop-opacity:.95}
/* END MARKET DESK M25 */''' + s[j:]

for k in ('wt-plight', 'wtLight', 'WT_LIGHT_MS', 'wt-plc'):
    if k in s: sys.exit('left over: ' + k)
out = s.encode('utf-8')
open(P, 'wb').write(out)
print('M25 applied:', hashlib.sha256(out).hexdigest())

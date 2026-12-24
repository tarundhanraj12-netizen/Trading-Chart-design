#!/usr/bin/env python3
"""MARKET DESK CI4 (DECISIONS T-58): drawing selection on the Chart tab, like TradingView's desktop app.
Tarun (23 Dec): click any drawing (rectangle first) -> handles on the corners and edge midpoints, the drawing's time and price range lit on the axes with
its start / end dates and top / bottom prices, a floating toolbar (template, line colour, fill colour, text, line width, line style, settings, add alert,
lock, delete, more), a right-click menu (add alert, template, visual order, visibility on intervals, object tree, clone, copy, lock, hide, remove,
settings), clone with Cmd+drag, Copy / Paste (Cmd+C / Cmd+V), a settings dialog. Every change is one undo step (drwPatch / dkSnap) and is saved with the chart.

Changes (JS in the CI1 slot `/* MD SLOT CI4 JS */`, CSS in `/* MD SLOT CI4 CSS */`; both from ci4_select.js / ci4_select.css), plus these anchors (exact old text in the report):
 1  drwHd        a selected line / channel / fib / range handle also gets a 12 px transparent grab circle (positions: unchanged)
 2  drwOne0 rect the 4 corner dots become 4 corners + 4 edge midpoints + 4 edge bands (selected and unlocked only; unselected SVG is byte for byte as before)
 3  drwDown      a right-click / ctrl-click on a drawing selects it but starts no drag (so the context menu can open); Cmd+drag marks a clone
 4  drwMove      the clone is made once the drag passes the existing 4 px; four new handle keys (et1 et2 ep1 ep2) move one edge
 5  drwRender    the selected rectangle's handles are appended after every drawing; the axis highlights follow the render cycle, only while something is selected (and hide themselves when it is not)
 6  drwBar       on the Chart tab a selected NON-position drawing shows the floating toolbar (the old selection bar element, .mdftb look); positions keep the M28 bar
 7  drwBarEvt    the toolbar's own buttons are handled first
Does not change: trading logic, sessions, ICT / Zones, the LWC workarounds, stored geometry, the long / short tool, how unselected drawings look.
Run from the repo root on the CI1 build (1be6129e...) or, with --stack, on a build that already has CI1 (and CI2 / CI3): python3 design/build/ci4_select.py [--stack]
"""
import hashlib, sys

P = 'app/market-desk.html'
BASE = '1be6129ed356ecf68af20fa21b5af96356813119ecd191bed25d9de11748ab6c'
raw = open(P, 'rb').read(); s = raw.decode('utf-8')
if 'MARKET DESK CI4' in s: sys.exit('CI4 already applied')
if '--stack' in sys.argv:
    if 'MARKET DESK CI1' not in s: sys.exit('--stack needs a build that contains MARKET DESK CI1')
elif hashlib.sha256(raw).hexdigest() != BASE: sys.exit('base SHA mismatch: found ' + hashlib.sha256(raw).hexdigest())


def R(a, b, n=1):
    global s
    c = s.count(a)
    if c != n: sys.exit('expected %d match(es), found %d for: %s' % (n, c, a[:100]))
    s = s.replace(a, b)


JS = open(__file__.replace('.py', '.js')).read()
CSS = open(__file__.replace('.py', '.css')).read()
R('/* MD SLOT CI4 CSS */', CSS.rstrip('\n'))
R('/* MD SLOT CI4 JS */', '/* MARKET DESK CI4 JS */\n' + JS.rstrip('\n') + '\n/* END MARKET DESK CI4 JS */')

# 1 handle grab area (drawings only: a position has no type)
R('function drwHd(H,d,k,x,y,c){return\'<circle class="pt"', 'function drwHd(H,d,k,x,y,c){return(d.type?mdHit(d,k,x,y):"")+\'<circle class="pt"')
# 2 rectangle: 8 handles
R('hd("a",x1,y1)+hd("b",x2,y2)+hd("c",x1,y2)+hd("d",x2,y1)}', 'mdRectHd(H,d,sel&&!lk,x1,y1,x2,y2,c)/* MARKET DESK CI4 */}')
# 3 drwDown: right / ctrl click selects only; Cmd+drag = clone
R('if(H.sel!==o.id)drwSel(H,o.id);H.justSel=true;if(o.lock)return;', 'if(H.sel!==o.id)drwSel(H,o.id);H.justSel=true;if(o.lock||e.button===2||(e.ctrlKey&&!e.metaKey))return;/* MARKET DESK CI4 */')
R('l0:G.Lx(x),c:JSON.parse(JSON.stringify(o)),moved:false};H.a.lock(true)}', 'l0:G.Lx(x),c:JSON.parse(JSON.stringify(o)),moved:false,clone:md39CloneOk(e,o,el)};H.a.lock(true)}')
# 4 drwMove: clone after the 4 px threshold; edge keys
R('/* MARKET DESK M28: no move before 4 px */const d=g.d,c=g.c,', '/* MARKET DESK M28: no move before 4 px */if(g.clone)mdCloneStart(H,g);/* MARKET DESK CI4 */const d=g.d,c=g.c,')
R('else if(g.k==="d"){d.t2=q.t;d.p1=q.p}}', 'else if(g.k==="d"){d.t2=q.t;d.p1=q.p}else if(g.k==="et1")d.t1=q.t;else if(g.k==="et2")d.t2=q.t;else if(g.k==="ep1")d.p1=q.p;else if(g.k==="ep2")d.p2=q.p/* MARKET DESK CI4 */}')
# 5 drwRender: the selected rectangle's handles go on top of every drawing; axis highlights
R('let s="";for(const d of drwList(H,G.sym))s+=dkIsPos(d)?drwPosSvg(H,G,d):drwOne(H,G,d,false);if(H.draft)s+=drwOne(H,G,H.draft,true);',
  'let s="";H.mdHd="";for(const d of drwList(H,G.sym))s+=dkIsPos(d)?drwPosSvg(H,G,d):drwOne(H,G,d,false);s+=H.mdHd;/* MARKET DESK CI4 */if(H.draft)s+=drwOne(H,G,H.draft,true);')
R('if(!G){if(H.svg.innerHTML)H.svg.innerHTML="";return}', 'if(!G){if(H.svg.innerHTML)H.svg.innerHTML="";if(H.mdAx)mdAx(H,null);return}')
R('H.svg.innerHTML=s}', 'H.svg.innerHTML=s;if(H.sel||H.mdAx)mdAx(H,G)/* MARKET DESK CI4 */}')
# 6 drwBar: the floating toolbar for non-position drawings on the Chart tab
# 5a fill colour: the optional stored field fc (absent = the line colour, the same SVG as before)
R('fill="\'+c+\'" fill-opacity="\'+fa(".18")', 'fill="\'+md39Fc(d,c)+\'" fill-opacity="\'+fa(".18")')
R('fill="\'+c+\'" fill-opacity="\'+fa(".10")', 'fill="\'+md39Fc(d,c)+\'" fill-opacity="\'+fa(".10")')
R('fill="\'+c+\'" fill-opacity="\'+opF(tf)', 'fill="\'+md39Fc(d,c)+\'" fill-opacity="\'+opF(tf)')
R('fill="\'+col+\'" fill-opacity="\'+fa(".12")', 'fill="\'+md39Fc(d,col)+\'" fill-opacity="\'+fa(".12")')
# 5b mdKeys: a way to register an entry ahead of the others (CI1's Option+A, at the cursor, would otherwise win over CI4's Option+A on the selected drawing)
R('return{add(id,d){R.set(id,Object.assign({},d))},owned,', 'return{add(id,d){R.set(id,Object.assign({},d))},addFirst(id,d){const o=[...R].filter(x=>x[0]!==id);R.clear();R.set(id,Object.assign({},d));for(const x of o)R.set(x[0],x[1])}/* MARKET DESK CI4 */,owned,')
R('if(!o||DRW.hide){el.hidden=true;el.innerHTML="";return}el.hidden=false;const pos=dkIsPos(o);',
  'if(!o||DRW.hide){el.hidden=true;el.innerHTML="";mdBarOff(H,el);return}el.hidden=false;const pos=dkIsPos(o);if(H.id==="ex"&&!pos){mdBarOn(H,el,o);return}mdBarOff(H,el);/* MARKET DESK CI4 */')
# 7 drwBarEvt: toolbar buttons first
R('const b=e.target.closest("button");if(wzBarEvt(H,o,e,b))return;/* MARKET DESK M17 */', 'const b=e.target.closest("button");if(H.bar.classList.contains("mdftb")&&mdBarEvt(H,o,e,b))return;/* MARKET DESK CI4 */if(wzBarEvt(H,o,e,b))return;/* MARKET DESK M17 */')

out = s.encode('utf-8'); open(P, 'wb').write(out)
print('CI4 applied:', hashlib.sha256(out).hexdigest())

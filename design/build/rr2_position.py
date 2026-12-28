#!/usr/bin/env python3
"""RR2: the Chart tab's long / short position tool looks and works like TradingView's Long / Short Position.

Changes: on hover or selection a Target label (distance, %, ticks, Amount), a Stop label and a centre box (Open / Closed PnL, Qty,
Risk/reward ratio); handles at target, entry and stop on the left edge and a width handle on the right edge; price and time axis
highlights while selected; the floating toolbar for positions, with target and stop fill colours; optional stored fields te, tfc, sfc,
written only by a user action.
Does not change: dkOutcome, dkRiskUsd, dkLots, stored positions without the new fields (same place, same look when not selected or
hovered), the drawing tools, the LWC workarounds, session rules, keyboard shortcuts.

usage: rr2_position.py [app/market-desk.html]
"""
import hashlib, pathlib, sys

BASE = "78643c53698eace9e9d73e460346506a34d4f906ba987e279a26e8403f0d0fc7"  # main 47d719f
HERE = pathlib.Path(__file__).resolve().parent
APP = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else HERE.parent.parent / "app" / "market-desk.html")
raw = APP.read_bytes()
s = raw.decode("utf-8")
if "MARKET DESK RR2" in s:
    sys.exit("RR2 is already applied; refusing to run twice")
if hashlib.sha256(raw).hexdigest() != BASE:
    sys.exit("base SHA-256 differs from %s" % BASE)


def rep(old, new, count=1):
    global s
    n = s.count(old)
    if n != count:
        sys.exit("expected %d of %r, found %d" % (count, old[:90], n))
    s = s.replace(old, new)


css = (HERE / "rr2_position.css").read_text(encoding="utf-8")
js = (HERE / "rr2_position.js").read_text(encoding="utf-8")
rep("\n</style>\n</head>", "\n" + css + "</style>\n</head>")

# 1. the position renderer is replaced (M28's drwPosHd and drwPosSvg, to the start of the tools section)
START = "/* MARKET DESK M28: a position handle with a 12 px grab area under the 5 px dot */\n"
END = "/* ---------------- tools, selection, dragging ---------------- */\n"
for m in (START, END):
    if s.count(m) != 1:
        sys.exit("expected one %r" % m)
a, b = s.index(START), s.index(END)
if not a < b:
    sys.exit("position block markers out of order")
s = s[:a] + js + s[b:]

# 2. the selected / hovered position is drawn over the others
# the hovered position's extras are a group added after the drawings (rr2Over), so hover is not part of the redraw key
rep('H.sel,H.tool,H.draft&&JSON.stringify(H.draft),H.hov].join("|")', 'H.sel,H.tool,H.draft&&JSON.stringify(H.draft)].join("|")')
rep('for(const d of drwList(H,G.sym))s+=dkIsPos(d)?drwPosSvg(H,G,d):drwOne(H,G,d,false);s+=H.mdHd;',
    'let top="",pos=false;for(const d of drwList(H,G.sym)){if(!dkIsPos(d)){s+=drwOne(H,G,d,false);continue}pos=true;if(d.id===H.sel)top+=drwPosSvg(H,G,d);else s+=drwPosSvg(H,G,d)}s+=top+H.mdHd;/* MARKET DESK RR2 */')

# 3. drags: entry handle, width handle, time shift of a dragged end
rep('v=q?q.p:p,sg=g.k==="tp"?1:-1;d[g.k]=dkRd(s,(v-d.entry)*sg*d.dir>=tk?v:d.entry+sg*d.dir*tk)}\n',
    'v=q?q.p:p,sg=g.k==="tp"?1:-1;d[g.k]=dkRd(s,(v-d.entry)*sg*d.dir>=tk?v:d.entry+sg*d.dir*tk)}\n'
    '    else if(g.k==="en")rr2Entry(H,G,g,d,c,x,y,p);else if(g.k==="te")rr2Width(G,g,d,c,x);/* MARKET DESK RR2 */\n')
rep('if(g.k==="move"){const l=G.Lx(x);if(l!=null&&g.l0!=null){d.t=drwTL(G,Math.round(drwL(G,c.t)+l-g.l0));const k=drwBarAt(G,d.t);if(!k){const b=G.b;d.t=b[Math.max(0,Math.min(b.length-1,Math.round(drwL(G,d.t))))].time}d.week=dkWeekOf(d.t)}}}',
    'if(g.k==="move")rr2Time(G,g,d,c,x)}')
# the toolbar is placed again around the box just drawn out
rep('if(d&&P.moved){d.res=null;dkPut(d);dkKeepRes(d)}drwBar(H);', 'if(d&&P.moved){d.res=null;dkPut(d);dkKeepRes(d)}if(H.bar&&!H.mdPos)H.bar.style.left="";/* MARKET DESK RR2 */drwBar(H);')

# a width drag changes no price or time of the trade: the stored result is left as it is
rep('const d=g.d;if(dkIsPos(d)){d.res=null;dkPut(d);dkKeepRes(d)}else dkPut(d);', 'const d=g.d;if(dkIsPos(d)&&g.k!=="te"){d.res=null;dkPut(d);dkKeepRes(d)}else dkPut(d);')

# 4. hover: a position's elements are bound after each render that has one
rep('H.svg.innerHTML=s;if(H.sel||H.mdAx)mdAx(H,G)', 'H.svg.innerHTML=s;H.rr2C=H.rr2G=null;if(pos&&!H.drag){rr2Bind(H);if(H.hov)rr2Over(H,G)}if(H.sel||H.mdAx)mdAx(H,G)')

# 5. the floating toolbar for positions on the Chart tab
rep('const pos=dkIsPos(o);if(H.id==="ex"&&!pos){mdBarOn(H,el,o);return}', 'const pos=dkIsPos(o);if(H.id==="ex"){mdBarOn(H,el,o);return}')
rep('function md39BarHtml(H,o){', 'function md39BarHtml(H,o){if(dkIsPos(o))return rr2BarHtml(H,o);/* MARKET DESK RR2 */')
rep('function mdBarOn(H,el,o){el.classList.add("mdftb");', 'function mdBarOn(H,el,o){el.classList.add("mdftb");el.classList.toggle("rr2tb",!!dkIsPos(o));')
rep('if(el.classList.contains("mdftb")){el.classList.remove("mdftb");', 'if(el.classList.contains("mdftb")){el.classList.remove("mdftb","rr2tb");')
rep('if(e.type!=="click"||!b||!b.dataset.mdt)return false;const a=b.dataset.mdt;e.stopPropagation();',
    'if(e.type==="click"&&b&&b.dataset.rr2c){e.stopPropagation();const [f,v]=b.dataset.rr2c.split(":");H.mdPop="";if(v!==(o[f]||""))drwPatch(H,o.id,x=>{if(v)x[f]=v;else delete x[f]},(f==="tfc"?"Target":"Stop")+" colour");else drwBar(H);return true}/* MARKET DESK RR2 */\n'
    '  if(e.type!=="click"||!b||!b.dataset.mdt)return false;const a=b.dataset.mdt;e.stopPropagation();\n'
    '  if(a==="tfill"||a==="sfill"){H.mdPop=H.mdPop===a?"":a;drwBar(H);return true}')

# 6. the toolbar's place and the axis highlights
rep('function md39Box(G,o){const r=md39Range(o);', 'function md39Box(G,o){if(dkIsPos(o))return rr2Range(G,o);/* MARKET DESK RR2 */const r=md39Range(o);')
rep('const t=[],p=[];\n  switch(o.type){', 'const t=[],p=[];if(dkIsPos(o))return{t:[o.t,o.t],p:[Math.min(o.sl,o.tp),Math.max(o.sl,o.tp)]};\n  switch(o.type){')
rep('function md39Shown(o){if(!o||o.hid||DRW.hide)return false;', 'function md39Shown(o){if(!o||o.hid||DRW.hide)return false;if(dkIsPos(o)&&typeof EXLAY!=="undefined"&&!EXLAY.pos)return false;/* MARKET DESK RR2 */')
rep('B=G&&md39Box(G,o);', 'B=G&&md39Box(G,o),gap=dkIsPos(o)?36:12;/* MARKET DESK RR2: clear of the target and stop labels */')
rep('y=B.t-h-12;if(y<8)y=B.b+12}', 'y=B.t-h-gap;if(y<8)y=B.b+gap}')
rep('const o=G&&H.sel&&DK.drw[H.sel];\n  if(!o||!md39Shown(o)||', 'const o=G&&H.sel&&(DK.drw[H.sel]||DK.pos[H.sel]);\n  if(!o||(dkIsPos(o)&&G.s>86400)||!md39Shown(o)||')
rep('lab(E.p1,R.p[1],G.Y(R.p[1]));if(R.p[1]!==R.p[0])lab(E.p2,R.p[0],G.Y(R.p[0]));else show(E.p2,false)}else{show(pb,false);show(E.p1,false);show(E.p2,false)}}',
    'if(dkIsPos(o)){show(E.p1,false);show(E.p2,false);rr2AxPrices(H,G,o,E);rr2AxTimes(G,E,R)}else{for(const k of ["q1","q2","q3"])if(E[k])show(E[k],false);lab(E.p1,R.p[1],G.Y(R.p[1]));if(R.p[1]!==R.p[0])lab(E.p2,R.p[0],G.Y(R.p[0]));else show(E.p2,false)}}else{show(pb,false);show(E.p1,false);show(E.p2,false);for(const k of ["q1","q2","q3"])if(E[k])show(E[k],false)}}')

APP.write_text(s, encoding="utf-8")
print("RR2 applied:", APP)
print("SHA-256", hashlib.sha256(APP.read_bytes()).hexdigest())

#!/usr/bin/env python3
"""PN1: the side and bottom panels are resizable by dragging their edge, and hide when dragged closed (the WL1 divider pattern).

Changes: a divider on the right panel's left edge (Chart, Week, Calendar; one width, localStorage sfpRpW) and on the Chart tab's bottom
panel's top edge (height, sfpBpH); below 60 px the panel hides completely; double-click restores / resets. elLayout takes the chosen
right width. Does not change: trading logic, chart engine, drawings, stored data, the existing collapse buttons, the Markets column (WL1),
or anything at all while sfpRpW and sfpBpH are unset.

usage: pn1_panels.py [app/market-desk.html]
"""
import hashlib, pathlib, sys

BASE = "c48a6a0f90a3bf81075fddd371aa053185ac23b17cef7b09610b6bd9c7b5c953"  # main a5f3601 (WL1 + WD1)
HERE = pathlib.Path(__file__).resolve().parent
APP = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else HERE.parent.parent / "app" / "market-desk.html")
raw = APP.read_bytes()
s = raw.decode("utf-8")
if "MARKET DESK PN1" in s:
    sys.exit("PN1 is already applied; refusing to run twice")
if hashlib.sha256(raw).hexdigest() != BASE:
    sys.exit("base SHA-256 differs from %s" % BASE)

def rep(old, new, count=1):
    global s
    n = s.count(old)
    if n != count:
        sys.exit("expected %d of %r, found %d" % (count, old[:90], n))
    s = s.replace(old, new)

css = (HERE / "pn1_panels.css").read_text(encoding="utf-8")
js = (HERE / "pn1_panels.js").read_text(encoding="utf-8")
rep("\n</style>\n</head>", "\n" + css + "</style>\n</head>")
# the script goes after the WL1 script block (the marker now left alone in the script is the second one)
END = "/* END MARKET DESK WL1 */\n"
if s.count(END) != 2:
    sys.exit("expected the WL1 end marker twice (style, script)")
i = s.rindex(END) + len(END)
s = s[:i] + js + s[i:]
# follow every render, the Calendar's own repaint and the Markets column's divider (the bottom panel's left edge moves with it)
rep("wl1Sync();/* MARKET DESK WL1 */\n", "wl1Sync();/* MARKET DESK WL1 */pn1Sync();/* MARKET DESK PN1 */\n")
rep("if(!WL1.drag)wl1Later()}", "if(!WL1.drag)wl1Later();pn1Later()}")
rep("function wl1Place(){", "function wl1Place(){pn1Later();")
# Calendar: the chosen right width enters the layout sums
rep("lc0=big?280:236,rc=big?300:256,lcs=WL1.w===0&&!narrow?0:56,rcs=big?48:40,",
    "lc0=big?280:236,rc0=big?300:256,lcs=WL1.w===0&&!narrow?0:56,rcs=PN1.r.w===0&&!narrow?0:big?48:40,")
# (the list keeps 560 px; where the left column does not fit beside the default right column it folds by itself, so its room is the strip's)
rep("const lc=wl1CalW(lc0,", "const rc=pn1CalW(rc0,mw-pad-(U.lc&&mw-pad-lc0-rc0-2*g>=560?lc0:lcs)-2*g-560);\n  const lc=wl1CalW(lc0,")

# Today's Focus (M16) stays reachable while the bottom panel is hidden
rep('EXFTFS=S.exB?"":exTfHtml(ba);', 'EXFTFS=S.exB||pn1BpGone()?"":exTfHtml(ba);')
rep("sd=exSsHtml(cur)+(S.exB?exTfHtml(ba):\"\")+", "sd=exSsHtml(cur)+(S.exB||pn1BpGone()?exTfHtml(ba):\"\")+")

APP.write_text(s, encoding="utf-8")
print("PN1 applied:", APP)
print("SHA-256", hashlib.sha256(APP.read_bytes()).hexdigest())

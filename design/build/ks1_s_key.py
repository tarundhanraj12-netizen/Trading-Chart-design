#!/usr/bin/env python3
"""KS1: plain L and S on the Chart tab open symbol search instead of the risk-reward tools.

Changes: the page keydown handler's plain L / S branch is removed and l and s leave mdKeys' page-owned list, so they reach onLetter like any
other letter (the type-to-search Tarun built); the "L" and "S" hints are removed from the position tools' tooltip and flyout rows. Does not
change: f, the toolbar buttons, the position tools themselves, Alt+Shift+B / Alt+Shift+S, drawings or stored data.

usage: ks1_s_key.py [app/market-desk.html]
"""
import hashlib, pathlib, sys

BASE = "44ba7d91fff9efd5a75a33dfa4ff18f61311ef31d4ceae34a98ff4bb7136ebe6"  # PN1 on main a5f3601
HERE = pathlib.Path(__file__).resolve().parent
APP = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else HERE.parent.parent / "app" / "market-desk.html")
raw = APP.read_bytes()
s = raw.decode("utf-8")
if "MARKET DESK KS1" in s:
    sys.exit("KS1 is already applied; refusing to run twice")
if hashlib.sha256(raw).hexdigest() != BASE:
    sys.exit("base SHA-256 differs from %s" % BASE)

def rep(old, new, count=1):
    global s
    n = s.count(old)
    if n != count:
        sys.exit("expected %d of %r, found %d" % (count, old[:90], n))
    s = s.replace(old, new)

rep('if(S.view==="exec"&&!typ&&!e.metaKey&&!e.ctrlKey&&!e.altKey&&!e.shiftKey&&(e.key==="l"||e.key==="s")){const H=DRW.hosts.ex;if(H&&H.a.ok())drwTool(H,e.key==="l"?"long":"short");return}',
    '/* MARKET DESK KS1: plain L and S are letters like any other (symbol search) */')
rep('long:["Long position",1,"L"],short:["Short position",1,"S"]', 'long:["Long position",1],short:["Short position",1]')
rep('LH=[],OWN="fls";', 'LH=[],OWN="f";')
rep("and the keys the page owns (f, l, s, Esc,", "and the keys the page owns (f, Esc,")
rep("f, l and s are the page's own keys and never reach it.", "f is the page's own key and never reaches it (KS1: l and s do, like any letter).")
rep("the page's own f, l, s never get here", "the page's own f never gets here")

APP.write_text(s, encoding="utf-8")
print("KS1 applied:", APP)
print("SHA-256", hashlib.sha256(APP.read_bytes()).hexdigest())

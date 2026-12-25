#!/usr/bin/env python3
"""MARKET DESK WF1: a flag on every Markets row (Chart, Week, Calendar), kept in localStorage sfpFlags, so every tab shows the same flags.
- Tarun (25 Dec): "Can you also add a flag button like in screenshot, i want same changes to be then reflected accross all the tabs".
- A flag marks a row only: no plan, bias, star, order or journal data changes. Named WF1, not numbered. Run after WD1 (main bafba58).

usage: wf1_flags.py [app/market-desk.html]
"""
import hashlib, pathlib, sys

HERE = pathlib.Path(__file__).resolve().parent
APP = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else HERE.parent.parent / "app" / "market-desk.html")
BASE = "c48a6a0f90a3bf81075fddd371aa053185ac23b17cef7b09610b6bd9c7b5c953"
raw = APP.read_bytes(); s = raw.decode("utf-8")
if "MARKET DESK WF1" in s:
    sys.exit("WF1 is already applied; refusing to run twice")
if hashlib.sha256(raw).hexdigest() != BASE:
    sys.exit("base SHA mismatch: found " + hashlib.sha256(raw).hexdigest())

def rep(old, new, count=1):
    global s
    n = s.count(old)
    if n != count:
        sys.exit("expected %d of %r, found %d" % (count, old[:90], n))
    s = s.replace(old, new)

css = (HERE / "wf1_flags.css").read_text(encoding="utf-8")
js = (HERE / "wf1_flags.js").read_text(encoding="utf-8")
rep("\n</style>\n</head>", "\n" + css + "</style>\n</head>")
i = s.index("/* END MARKET DESK WD1 */\n", s.index("var WDL=")) + len("/* END MARKET DESK WD1 */\n")
s = s[:i] + js + s[i:]
# Chart tab: the Markets card's rows
rep("(on?' aria-current=\"true\"':\"\")+'>'+mkIcon(a,18,on?\"var(--sel)\":\"var(--card)\")+",
    "(on?' aria-current=\"true\"':\"\")+'>'+wfFlag(a)/* MARKET DESK WF1 */+mkIcon(a,18,on?\"var(--sel)\":\"var(--card)\")+")
# Week tab: the Markets column's rows
rep("'\" title=\"'+esc(tip)+'\"></button>'+\n      wtBadge(a)+'<span class=\"wt-s1\">",
    "'\" title=\"'+esc(tip)+'\"></button>'+wfFlag(a,1)/* MARKET DESK WF1 */+\n      wtBadge(a)+'<span class=\"wt-s1\">")
# Calendar: the Markets column's rows (not "All markets")
rep("title=\"'+esc(elNote(x.a))+'\">'+elBadge(x.a)+", "title=\"'+esc(elNote(x.a))+'\">'+wfFlag(x.a)/* MARKET DESK WF1 */+elBadge(x.a)+")

out = s.encode("utf-8"); APP.write_bytes(out)
print("WF1 applied:", APP)
print("SHA-256", hashlib.sha256(out).hexdigest())

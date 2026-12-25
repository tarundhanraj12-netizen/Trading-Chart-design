#!/usr/bin/env python3
"""MARKET DESK WD1: a bin on every Markets row (Chart, Week, Calendar) takes the market off his list, with Undo.
- Tarun (25 Dec): "At week tab there is no option to delete markets ... i want to add this accross all tabs in marketwatchlist".
- Removal is the Journal's existing Remove: settings/app "assets" for his own markets, sfpPerps for perps. Plans, trades, zones, drawings and
  watches are not touched. Named WD1, not numbered: parallel sessions take M numbers. Run after PL1 (main 3bfdb01).

usage: wd1_remove.py [app/market-desk.html]
"""
import hashlib, pathlib, sys

HERE = pathlib.Path(__file__).resolve().parent
APP = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else HERE.parent.parent / "app" / "market-desk.html")
BASE = "0c40d98351fb9259b61f01eab2a12329a496d6c645fc8a0eb1fcab4794d68e54"
raw = APP.read_bytes(); s = raw.decode("utf-8")
if "MARKET DESK WD1" in s:
    sys.exit("WD1 is already applied; refusing to run twice")
if hashlib.sha256(raw).hexdigest() != BASE:
    sys.exit("base SHA mismatch: found " + hashlib.sha256(raw).hexdigest())

def rep(old, new, count=1):
    global s
    n = s.count(old)
    if n != count:
        sys.exit("expected %d of %r, found %d" % (count, old[:90], n))
    s = s.replace(old, new)

css = (HERE / "wd1_remove.css").read_text(encoding="utf-8")
js = (HERE / "wd1_remove.js").read_text(encoding="utf-8")
rep("\n</style>\n</head>", "\n" + css + "</style>\n</head>")
i = s.index("/* END MARKET DESK M42 */\n", s.index("function mpBtn(")) + len("/* END MARKET DESK M42 */\n")
s = s[:i] + js + s[i:]
# Chart tab: the Markets card's rows
rep("esc(r.cs)+'</span></button>'}\nfunction wlMatch", "esc(r.cs)+'</span>'+wdDel(a)+'</button>'}/* MARKET DESK WD1 */\nfunction wlMatch")
# Week tab: the Markets column's rows
rep("'<span class=\"wt-res\">'+(g.ref?\"Reference\":g.res[0])+'</span></div>'}).join(\"\");",
    "'<span class=\"wt-res\">'+(g.ref?\"Reference\":g.res[0])+'</span>'+wdDel(a,1)+'</div>'}).join(\"\");/* MARKET DESK WD1 */")
# Calendar: the Markets column's rows (not "All markets")
rep("wtStar(x.star)+'</span></span></button>'}", "wtStar(x.star)+'</span></span>'+wdDel(x.a)+'</button>'}/* MARKET DESK WD1 */")

out = s.encode("utf-8"); APP.write_bytes(out)
print("WD1 applied:", APP)
print("SHA-256", hashlib.sha256(out).hexdigest())

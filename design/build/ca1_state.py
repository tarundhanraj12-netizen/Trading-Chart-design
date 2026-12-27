"""CA1: one read-only export for the Claude connector's get_chart_state.

Changes: adds mdState() next to mdProbe(). The app's script is wrapped in a { } block, so its const / let values are not visible
from outside it; mdState() hands the connector's read-only browser the ones it reads the chart with (function declarations are
already visible). Nothing in the app calls it.
Unchanged: behaviour, rendering, CSS, storage, session rules, ICT / Zones calculations, drawings.
Run once, from the repo root:  python3 design/build/ca1_state.py
"""
import hashlib, sys

PATH = "app/market-desk.html"
BASE = "f957626bae44ffcd144ebcbf76fbbba81ae303097c546b08b9cdb5e685bd6934"
MARK = "MARKET DESK CA1"

src = open(PATH, "rb").read()
if MARK.encode() in src:
    sys.exit("CA1 is already applied")
if hashlib.sha256(src).hexdigest() != BASE:
    sys.exit("unexpected base: " + hashlib.sha256(src).hexdigest())
s = src.decode("utf-8")


def sub(old, new, count=1):
    global s
    if s.count(old) != count:
        sys.exit("expected %d of %r, found %d" % (count, old[:60], s.count(old)))
    s = s.replace(old, new)


PROBE = "function mdProbe(){return{S,EX,DK,DRW,MDX,mdMenu,mdDlg,mdFtb,mdKeys,mdIcons}}\n"
sub(PROBE, PROBE + "/* MARKET DESK CA1: what the Claude connector's read-only browser reads the chart with (get_chart_state); nothing in the app calls it */\n"
    "function mdState(){return{EX,EX_TF,DK,DRW,DT,DK_KIND,EC,WZ,EXD,EXIC,EXLAY,ICTO,nyToday,weekOf,plans,assetsAll,exMcRows,dkR,dkLots,mdAlerts}}\n")

out = s.encode("utf-8")
open(PATH, "wb").write(out)
print(hashlib.sha256(out).hexdigest())

#!/usr/bin/env python3
"""MARKET DESK CL2: price history on the cloud server. Patches app/market-desk.html.

Changes, all in the history reader (M40/M43):
  - hsOn(): history is read whenever the page is served by Market Desk's own server, at any address. The signal is
    window.SFP_LOCAL, which only local-app/shim.js sets, and only build_local.py puts that into the page server.py serves.
    127.0.0.1 and localhost still count, as before. The Claude artifact and a file:// page still read nothing.
  - hsBridge(): where the price files end before the store's newest page starts (nothing rewrites the files on the server),
    older pages of 1m, 5m and 15m are read until the two meet, so no hole is left between them.
  - hsGet(): a full store's newest page is read again after an hour (before: never while the page stayed open), so a page left
    open for days gets no hole between that page and the live feed's last 24 hours.
Unchanged: merge precedence (hsAdd), the files and live feed, session rules, ICT, Zones, drawings, per-frame chart paths.
"""
import hashlib, pathlib, sys

APP = pathlib.Path(__file__).resolve().parents[2] / "app" / "market-desk.html"
BASE = "0175aeed884d3a4533f47c7c6ffd6de7d19e4698a3f8b1f33b6f01cd016b0199"
MARK = "MARKET DESK CL2"

raw = APP.read_bytes()
s = raw.decode("utf-8")
if MARK in s:
    sys.exit("CL2 already applied")
if hashlib.sha256(raw).hexdigest() != BASE:
    sys.exit("base SHA-256 is not " + BASE)


def rep(old, new, count=1):
    global s
    n = s.count(old)
    if n != count:
        sys.exit("expected %d of %r, found %d" % (count, old[:90], n))
    s = s.replace(old, new)


rep("""function hsOn(){try{return/^https?:$/.test(location.protocol)&&/^(127\\.0\\.0\\.1|localhost)$/.test(location.hostname)}catch(e){return false}}""",
    """/* MARKET DESK CL2: SFP_LOCAL is set by local-app/shim.js, which only the page Market Desk's server serves carries, so history is read there at any address (the Mac or the cloud server) */
function hsOn(){try{return/^https?:$/.test(location.protocol)&&(window.SFP_LOCAL===true||/^(127\\.0\\.0\\.1|localhost)$/.test(location.hostname))}catch(e){return false}}""")
rep("if(h&&(h.v&&!h.fill||Date.now()-h.at<(h.v?120000:60000)))return",
    "if(h&&(h.v&&!h.fill&&Date.now()-h.at<3600000/* MARKET DESK CL2 */||Date.now()-h.at<(h.v?120000:60000)))return")
rep("""  if(hsWant(sym))hsAdd(sym,D,await hsGet(sym));/* MARKET DESK M40, M43 */""",
    """  if(hsWant(sym)){const H=await hsGet(sym);await hsBridge(sym,D,H);hsAdd(sym,D,H)}/* MARKET DESK M40, M43, CL2 */""")
rep("""function hsAdd(sym,D,H){""",
    """/* MARKET DESK CL2: where a file ends before the store's newest page starts, older pages are read until they meet */
async function hsBridge(sym,D,H){const k=hsKey(sym),h=HS[k];if(!H||!h)return;
  for(const tf of ["m1","m5","m15"]){const R=D[tf];if(!R||!R.length)continue;const t1=R[R.length-1][0];
    for(let i=0;i<5&&H[tf]&&H[tf].length&&H[tf][0][0]>t1&&H[tf].length<HS_MAX&&h.more[tf];i++){
      let j=null;try{j=await hsFetch("sym="+encodeURIComponent(k)+"&tf="+tf+"&before="+h.cur[tf])}catch(e){}if(!j||!j.rows||!j.rows.length)break;
      H[tf]=hsOld(H[tf],j.rows).concat(H[tf]);h.cur[tf]=j.first;h.more[tf]=j.more!=null}}}
function hsAdd(sym,D,H){""")
APP.write_text(s, encoding="utf-8")
print("CL2 applied:", APP)
print("SHA-256", hashlib.sha256(APP.read_bytes()).hexdigest())

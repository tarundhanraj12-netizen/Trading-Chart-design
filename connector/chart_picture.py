#!/usr/bin/env python3
"""Market Desk chart picture (24 Dec 2026, CP1): a picture of Market Desk's own Chart tab for one market and timeframe,
with everything the chart draws on it (your rectangles and lines, watch zones, ICT, sessions, positions).

The Claude connector (market_desk_mcp.py) runs this in its own Python, the one that has Playwright and a headless Chromium
(set up once by setup_chart_pictures.sh), so the connector itself stays standard Python only.

    python chart_picture.py --sym XAUUSD --tf m15 --out /tmp/gold.png [--drawing dG] [--app http://127.0.0.1:8765]

It opens the app that already runs on this machine (mac-app/server.py on 127.0.0.1:8765) in a fresh, empty browser profile
and is strictly read-only:
  - every request that would save something (/api/set, /api/delete, /api/fs/writeFile, /api/fs/mkdir) is answered "done"
    here and never reaches the app, so the journal, the backups, zones.json and the app's settings stay exactly as they were;
  - only Market Desk's own address is reachable; any other site is blocked;
  - the chart's view (tab, market, timeframe, closed side panels) is set in this throw-away profile's local storage, which
    is deleted when the browser closes, so the app open in your own window doesn't change either.
Prints one line of JSON: {"ok": true, "file": ..., "symbol": ..., "timeframe": ...} or {"ok": false, "error": ...}.
"""
import argparse, json, os, sys
from urllib.parse import urlsplit

TFS = ("m1", "m5", "m15", "h1", "h4", "d1", "w1", "mo1")
WRITES = ("/api/set", "/api/delete", "/api/fs/writeFile", "/api/fs/mkdir")
READS = ("/api/fs/readFile", "/api/fs/exists")      # POST requests that only read
STYLE = ".expsb,.exhint,.exrail{display:none!important}"   # the Auto button, hints and the drawing tools aren't part of the picture


def decide(method, url, origin):
    """What the picture's browser does with one request: "pass" (a read from Market Desk), "fake" (a save, answered "done"
    without reaching the app), "abort-write" (any other non-read to the app) or "abort" (another site)."""
    u = urlsplit(url)
    if u.scheme in ("data", "blob"):
        return "pass"
    if "%s://%s" % (u.scheme, u.netloc) != origin:
        return "abort"
    if method in ("GET", "HEAD") or (method == "POST" and u.path in READS):
        return "pass"
    return "fake" if method == "POST" and u.path in WRITES else "abort-write"


def say(**k):
    print(json.dumps(k, ensure_ascii=False), flush=True)
    return 0 if k.get("ok") else 1


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--sym", required=True)
    ap.add_argument("--tf", required=True, choices=TFS)
    ap.add_argument("--out", required=True)
    ap.add_argument("--drawing", default="")
    ap.add_argument("--app", default=os.environ.get("MDC_APP_URL", "http://127.0.0.1:8765"))
    ap.add_argument("--width", type=int, default=1280)
    ap.add_argument("--height", type=int, default=760)
    ap.add_argument("--timeout", type=float, default=40)
    ap.add_argument("--channel", default=os.environ.get("MDC_PICTURE_CHANNEL", ""))   # "chrome" uses the installed Google Chrome
    a = ap.parse_args(argv)
    try:
        from playwright.sync_api import sync_playwright, Error as PwError, TimeoutError as PwTimeout
    except ImportError:
        return say(ok=False, error="Playwright isn't installed for chart pictures (run setup_chart_pictures.sh)")

    app = a.app.rstrip("/")
    origin = "%s://%s" % (urlsplit(app).scheme, urlsplit(app).netloc)
    blocked = {"writes": 0, "other_sites": 0}

    def route(r):
        what = decide(r.request.method, r.request.url, origin)
        if what == "pass":
            return r.continue_()
        if what == "fake":                                       # a save: answered here, never sent to the app
            blocked["writes"] += 1
            return r.fulfill(status=200, content_type="application/json", body='{"ok":true}')
        blocked["writes" if what == "abort-write" else "other_sites"] += 1
        return r.abort()

    view = {"sfpView": "exec", "sfpExSym": a.sym, "sfpExTf": a.tf, "sfpExSide": "", "sfpExL": "", "sfpExB": ""}
    init = ("(()=>{try{const v=%s;for(const k in v)localStorage.setItem(k,v[k]);"
            "localStorage.setItem('sfpExFibMig','1')}catch(e){}})()" % json.dumps(view))
    shot = None
    try:
        with sync_playwright() as pw:
            kw = {"headless": True, "args": ["--disable-gpu", "--no-first-run", "--disable-extensions"]}
            if a.channel:
                kw["channel"] = a.channel
            br = pw.chromium.launch(**kw)
            try:
                ctx = br.new_context(viewport={"width": a.width, "height": a.height}, device_scale_factor=1.5,
                                     color_scheme="dark", service_workers="block")
                ctx.route("**/*", route)
                ctx.add_init_script(init)
                pg = ctx.new_page()
                pg.set_default_timeout(a.timeout * 1000)
                try:
                    pg.goto(app + "/", wait_until="domcontentloaded")
                except PwError:
                    return say(ok=False, error="Market Desk isn't running at %s, so there's no chart to picture" % app)
                pg.add_style_tag(content=STYLE)
                # ready when the Chart tab shows this market's candles, or says why it can't (no prices, no 1m file...)
                try:
                    state = pg.wait_for_function(
                        """sym => {try{if(typeof EX==='undefined'||!EX.box)return false;
                            if(S.view==='exec'&&EX.sym===sym&&EX.bars&&EX.bars.length)return {ok:true};
                            const e=EX.box.querySelector('.exempty');
                            if(e&&!e.hidden&&e.textContent&&!/Loading/.test(e.textContent))return {ok:false,why:e.textContent};
                            if(S.view==='exec'&&EX.sym&&EX.sym!==sym)return {ok:false,why:'the chart opened '+EX.sym+' instead'};
                            return false}catch(x){return false}}""", arg=a.sym).json_value()
                except PwTimeout:
                    return say(ok=False, error="Market Desk's chart for %s didn't finish loading within %d seconds" % (a.sym, a.timeout))
                if not state.get("ok"):
                    return say(ok=False, error="no chart for %s: %s" % (a.sym, " ".join(str(state.get("why") or "").split())[:300]))
                pg.evaluate("()=>{try{exFocus(true)}catch(e){}}")       # Focus Mode: the chart takes the whole window
                if a.drawing:
                    pg.evaluate("id=>{try{exDrwJump(id)}catch(e){}}", a.drawing)
                # let the overlays (zones, ICT, sessions, drawings) and the live price settle, then two quiet frames
                pg.wait_for_timeout(1500)
                pg.evaluate("()=>new Promise(ok=>requestAnimationFrame(()=>requestAnimationFrame(ok)))")
                info = pg.evaluate("()=>({sym:EX.sym,tf:EX.tf,bars:EX.bars.length,"
                                   "last:EX.bars.length?EX.bars[EX.bars.length-1].time:null})")
                box = pg.locator(".exbox").first
                shot = box.screenshot(path=a.out, type="png", animations="disabled")
            finally:
                br.close()
    except PwError as e:
        msg = str(e).splitlines()[0][:300]
        if "Executable doesn't exist" in msg or "browserType.launch" in msg:
            msg = "the headless browser for chart pictures isn't installed (run setup_chart_pictures.sh): " + msg
        return say(ok=False, error=msg)
    if not shot:
        return say(ok=False, error="the picture came out empty")
    return say(ok=True, file=a.out, symbol=info["sym"], timeframe=info["tf"], candles=info["bars"], last_candle=info["last"],
               saves_blocked=blocked["writes"], other_sites_blocked=blocked["other_sites"])


if __name__ == "__main__":
    sys.exit(main())

"""Chart pictures for the Market Desk connector (24 Dec 2026, CP1). Standard Python only.

Adds the tool get_chart_picture: a picture of Market Desk's own Chart tab for one market and timeframe, with your zones
and drawings on it, sent back to Claude as an image. The picture is drawn by chart_picture.py in a headless browser,
which needs Playwright and Chromium; setup_chart_pictures.sh installs them in their own folder and switches pictures on.

Off until switched on: while it's off, the connector lists exactly the tools it listed before.
    python3 market_desk_mcp.py --pictures status|on|off|test [market]
The switch lives in ~/.market-desk-connector/pictures.json:
    {"on": true, "python": "<Python with Playwright>", "browsers": "<its Chromium folder>", "channel": ""}
("channel": "chrome" uses an installed Google Chrome instead of Playwright's Chromium, e.g. on a Mac.)
"""
import base64, json, os, subprocess, sys, tempfile, threading

NAME = "get_chart_picture"
HERE = os.path.dirname(os.path.abspath(__file__))
RENDER = os.path.join(HERE, "chart_picture.py")
TFS = {"1m": "m1", "5m": "m5", "15m": "m15", "1h": "h1", "4h": "h4", "1d": "d1", "1w": "w1", "1mo": "mo1"}
LOCK = threading.Lock()          # one picture at a time: each opens a whole browser
TIMEOUT = 75                     # seconds for the whole picture, browser start included


def conf_file(conf_dir):
    return os.path.join(conf_dir, "pictures.json")


def settings(conf_dir):
    try:
        with open(conf_file(conf_dir), encoding="utf-8") as f:
            j = json.load(f)
        return j if isinstance(j, dict) else {}
    except (OSError, ValueError):
        return {}


def enabled(conf_dir):
    s = settings(conf_dir)
    py = str(s.get("python") or "")
    return s.get("on") is True and bool(py) and os.access(py, os.X_OK) and os.path.isfile(RENDER)


def tool(sym_schema):
    return (NAME, "A picture of Tarun's Market Desk chart for one market and timeframe: the app's own Chart tab, with his "
                  "rectangles (zones), lines, watch zones, ICT and sessions drawn on it, as an image. Use it when he asks to see "
                  "a chart or a zone. It only reads; it changes nothing in Market Desk.",
            {"symbol": sym_schema,
             "timeframe": {"type": "string", "enum": list(TFS), "description": "default 15m"},
             "drawing_id": {"type": "string", "description": "optional, from list_zones: centre the picture on this rectangle "
                                                             "(the chart may switch timeframe so the whole zone fits, as the app does)"}},
            ["symbol"], None, {"readOnlyHint": True, "openWorldHint": False})


def norm_tf(v):
    t = str(v or "15m").strip().lower().replace("min", "m")
    t = {"m1": "1m", "m5": "5m", "m15": "15m", "h1": "1h", "h4": "4h", "d1": "1d", "d": "1d", "w": "1w", "w1": "1w", "1wk": "1w",
         "mo1": "1mo", "1month": "1mo", "month": "1mo"}.get(t, t)
    return t if t in TFS else None


def render(conf_dir, sym, tf_key, drawing="", app_url="http://127.0.0.1:8765"):
    """Runs chart_picture.py in the pictures Python. -> (png bytes, info dict). Raises RuntimeError with a plain reason."""
    s = settings(conf_dir)
    fd, out = tempfile.mkstemp(prefix="md-chart-", suffix=".png")
    os.close(fd)
    cmd = [str(s.get("python")), "-I", RENDER, "--sym", sym, "--tf", tf_key, "--out", out, "--app", app_url]
    if drawing:
        cmd += ["--drawing", drawing]
    if s.get("channel"):
        cmd += ["--channel", str(s["channel"])]
    env = {k: v for k, v in os.environ.items() if k in ("PATH", "HOME", "LANG", "LC_ALL", "TMPDIR", "PLAYWRIGHT_BROWSERS_PATH",
                                                        "XDG_CACHE_HOME", "DISPLAY")}
    if s.get("browsers"):
        env["PLAYWRIGHT_BROWSERS_PATH"] = str(s["browsers"])
    try:
        if not LOCK.acquire(timeout=TIMEOUT):
            raise RuntimeError("another chart picture is still being drawn; ask again in a moment")
        try:
            p = subprocess.run(cmd, capture_output=True, text=True, timeout=TIMEOUT, env=env, cwd=tempfile.gettempdir())
        finally:
            LOCK.release()
        last = (p.stdout or "").strip().splitlines()[-1:] or [""]
        try:
            info = json.loads(last[0])
        except ValueError:
            info = {"ok": False, "error": (p.stderr or p.stdout or "no answer").strip().splitlines()[-1][:300]
                    if (p.stderr or p.stdout or "").strip() else "the picture program gave no answer"}
        if not info.get("ok"):
            raise RuntimeError(str(info.get("error") or "the picture couldn't be drawn"))
        with open(out, "rb") as f:
            png = f.read()
        if not png.startswith(b"\x89PNG"):
            raise RuntimeError("the picture came out empty")
        return png, info
    except subprocess.TimeoutExpired:
        raise RuntimeError("the chart picture took longer than %d seconds" % TIMEOUT)
    except OSError as e:
        raise RuntimeError("the picture program couldn't start (%s)" % e)
    finally:
        try:
            os.remove(out)
        except OSError:
            pass


def picture(md, a):
    """The tool. md is the connector module (load_store, pick_sym, coll, ToolError, ...)."""
    if not enabled(md.conf_dir()):
        raise md.ToolError("chart pictures are switched off on this connector")
    store, _ = md.load_store()
    sym = md.pick_sym(store, a.get("symbol"))
    tf = norm_tf(a.get("timeframe"))
    if not tf:
        raise md.ToolError("timeframe must be one of " + ", ".join(TFS))
    did = str(a.get("drawing_id") or "").strip()
    if did:
        d = md.coll(store, "drawings").get(did)
        if not d:
            raise md.ToolError("no drawing with id %s (list_zones shows the drawing ids)" % did)
        if d.get("sym") != sym:
            raise md.ToolError("drawing %s is on %s, not %s" % (did, d.get("sym"), sym))
    try:
        png, info = render(md.conf_dir(), sym, TFS[tf], did, md.app_url())
    except RuntimeError as e:
        raise md.ToolError("no chart picture: %s" % e)
    back = {v: k for k, v in TFS.items()}
    res = {"symbol": sym, "timeframe": back.get(info.get("timeframe"), tf), "candles_on_chart": info.get("candles"),
           "picture": "Market Desk's Chart tab, New York time"}
    if info.get("last_candle"):
        res["last_candle_ny"] = md.wstr(info["last_candle"])
    if did:
        res["centred_on"] = did
    res["_picture"] = base64.b64encode(png).decode()
    return res


def switch(md, what, arg=""):
    """--pictures status|on|off|test [market] from the command line. md is the connector module."""
    conf_dir = md.conf_dir()
    s = settings(conf_dir)
    if what == "test":     # draws one picture with the pictures Python, whether or not pictures are switched on
        if not (s.get("python") and os.access(str(s["python"]), os.X_OK)):
            sys.exit("Chart pictures aren't installed yet: run  bash setup_chart_pictures.sh  first.")
        store, _ = md.load_store()
        try:
            sym = md.pick_sym(store, arg or md.assets(store)[0])
            png, info = render(conf_dir, sym, "m15", "", md.app_url())
        except (RuntimeError, md.ToolError) as e:
            sys.exit("Test picture failed: %s" % e)
        out = os.path.join(conf_dir, "pictures-test.png")
        with open(out, "wb") as f:
            f.write(png)
        return print("Test picture OK: %s 15m, %s candles, %d KB, saved as %s" % (info.get("symbol"), info.get("candles"), len(png) // 1024, out))
    if what == "on":
        py = s.get("python") or os.path.join(conf_dir, "pictures-venv", "bin", "python")
        if not os.access(py, os.X_OK):
            sys.exit("Chart pictures aren't installed yet: run  bash setup_chart_pictures.sh  first.")
        s.update(on=True, python=py)
        md.save_private("pictures.json", s)
        return print("Chart pictures are on. Claude sees the new tool get_chart_picture the next time it connects.")
    if what == "off":
        s["on"] = False
        md.save_private("pictures.json", s)
        return print("Chart pictures are off. The connector lists its other tools only.")
    print("Chart pictures: %s%s" % ("on" if enabled(conf_dir) else "off",
                                    "" if s.get("python") else " (not installed: run  bash setup_chart_pictures.sh)"))

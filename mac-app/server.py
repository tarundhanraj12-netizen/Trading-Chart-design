#!/usr/bin/env python3
"""Market Desk on this Mac: serves the app on http://127.0.0.1:8765 and stands in for Claude's storage and file access
(the API that local-app/shim.js calls). Standard library only. Your journal is kept in data/journal-data.json next to this file.

- Listens on 127.0.0.1 only and answers only requests addressed to 127.0.0.1 or localhost (no other device, no other site).
- Writes need the X-SFP header that the app sends, which another web page can't send to this server.
- File access is limited to your home folder.
- Hyperliquid perps (23 Dec 2026, T-49): the Chart tab's perps markets and candles, read from Hyperliquid's public market data
  through marketdata/hyperliquid.py while the app asks for them. No account or key.
- Price history for Replay (23 Dec 2026, T-54, T-57): GET /api/history?sym=EURUSD (or HL:BTC) answers the newest candles kept in
  ~/TradingCharts/history (marketdata/candle_store.py): forex.db, filled by the cTrader live feed, and perps.db, which this
  server fills in the background for every perp opened on the chart; ...&tf=m1&before=<cursor> pages older ones in.
- Trades you close in cTrader come into the Journal by themselves (18 Dec 2026, T-40): the live feed writes them to
  ~/TradingCharts/live/trades.json and this server adds each new one as a journal trade, once. A trade you delete
  stays deleted, and a trade you already logged by hand (same day, market and side) isn't added twice.
"""
import base64, datetime, importlib.util, json, os, re, shutil, sys, threading, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs

PORT = int(os.environ.get("MD_PORT", "8765"))
HERE = os.path.dirname(os.path.abspath(__file__))
APP = os.path.join(HERE, "app")
DATA = os.path.join(HERE, "data")
DB = os.path.join(DATA, "journal-data.json")
HOME = os.path.realpath(os.path.expanduser("~"))
STATIC = {"/": "index.html", "/index.html": "index.html", "/lwc.js": "lwc.js"}
LOCK = threading.Lock()
CT_TRADES = os.environ.get("MD_CT_TRADES") or os.path.join(HOME, "TradingCharts", "live", "trades.json")
CT_SEEN = os.path.join(DATA, "ctrader-imported.json")   # ids already added once (so a deleted trade stays deleted)
CT_EVERY = 30                                            # seconds between looks at trades.json


def load():
    try:
        with open(DB, encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return {}


STORE = load()


def save():
    os.makedirs(DATA, exist_ok=True)
    day = os.path.join(DATA, "backups", "journal-data-%s.json" % datetime.date.today().isoformat())
    if os.path.exists(DB) and not os.path.exists(day):
        os.makedirs(os.path.dirname(day), exist_ok=True)
        shutil.copy2(DB, day)  # one copy per day, before the day's first change
    tmp = DB + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(STORE, f, ensure_ascii=False, separators=(",", ":"))
    os.replace(tmp, DB)


def week_of(day):
    d = datetime.date.fromisoformat(day)
    return (d - datetime.timedelta(days=d.weekday())).isoformat()


def money(v):
    return ("+" if v > 0 else "-" if v < 0 else "") + "{:,.2f}".format(abs(v))


def ct_doc(t, ccy, now):
    """One closed cTrader trade (live_feed.py closed_trades) as a journal trade. Stop and R stay empty for you."""
    day, hm = t["open"][:10], t["open"][11:16]
    n = len(t.get("positions") or [])
    net = t.get("net")
    c = datetime.datetime.strptime(t["close"][:16], "%Y-%m-%d %H:%M")
    note = "From cTrader: closed %d %s %s New York" % (c.day, c.strftime("%b"), c.strftime("%H:%M"))
    if net is not None: note += ", net %s %s" % (money(net), ccy or "")
    if n > 1: note += ", %d positions (scaled in)" % n
    return {"date": day, "week": week_of(day), "asset": t["sym"], "side": t["side"], "time": hm,
            "entry": "" if t.get("entry") is None else str(t["entry"]), "stop": "",
            "exit": "" if t.get("exit") is None else str(t["exit"]), "r": "",
            "usd": str(net) if net is not None and ccy == "USD" else "", "note": note.strip(), "tags": [],
            "by": "ctrader", "created": now, "updated": now,
            "ctrader": {"positions": t.get("positions") or [], "close": t["close"], "volume": t.get("volume"),
                        "gross": t.get("gross"), "swap": t.get("swap"), "commission": t.get("commission"),
                        "net": net, "ccy": ccy}}


def ct_import():
    """Adds the closed trades in trades.json that were never added before. Returns how many were added."""
    try:
        with open(CT_TRADES, encoding="utf-8") as f:
            j = json.load(f)
    except (OSError, ValueError):
        return 0
    try:
        with open(CT_SEEN, encoding="utf-8") as f:
            seen = set(json.load(f))
    except (OSError, ValueError):
        seen = set()
    before, added = len(seen), 0
    now = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.000Z")
    with LOCK:
        logged = {(v.get("date"), v.get("asset"), v.get("side")) for k, v in STORE.items()   # trades you logged by hand
                  if k.startswith("trades/") and isinstance(v, dict) and v.get("by") != "ctrader"}
        for t in j.get("trades") or []:
            tid = str(t.get("id", ""))
            if not re.fullmatch(r"ct-\d+", tid) or tid in seen: continue
            try:
                d = ct_doc(t, j.get("ccy"), now)
            except (KeyError, TypeError, ValueError):
                continue
            seen.add(tid)
            if "trades/" + tid in STORE or (d["date"], d["asset"], d["side"]) in logged: continue
            STORE["trades/" + tid] = d
            added += 1
        if added: save()
    if len(seen) != before:
        os.makedirs(DATA, exist_ok=True)
        tmp = CT_SEEN + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(sorted(seen), f)
        os.replace(tmp, CT_SEEN)
    return added


def ct_loop():
    while True:
        try:
            n = ct_import()
            if n: print("Journal: added %d trade%s from cTrader" % (n, "" if n == 1 else "s"), flush=True)
        except Exception as e:
            print("Journal: cTrader trades not added (%s)" % e, flush=True)
        time.sleep(CT_EVERY)


def home_path(p):
    q = os.path.realpath(os.path.expanduser(str(p or "")))
    if q != HOME and not q.startswith(HOME + os.sep):
        raise PermissionError("outside your home folder")
    return q


# ---------------------------------------------------------------------------------------------------------------------------------
# News and earnings calendar (20 Dec 2026, DECISIONS T-44). The app's Calendar, the zone monitor and the connector read
# ~/TradingCharts/forexfactory_calendar_ET.csv and earnings_calendar_ET.csv. Until now only daily_update.py on the Mac wrote them, and
# it isn't in this repository or on a cloud server. This keeps them filled: at start (after 20 s) and every 4 hours it reads Forex
# Factory's weekly feed (this week and next) and Nasdaq's earnings calendar (the next 14 days) and MERGES them in: rows are added or
# updated (time, forecast, previous), an actual already in the file is kept, and nothing is removed, so it can run beside
# daily_update.py. A failed fetch changes nothing. MD_CAL_OFF=1 turns it off; MD_EARNINGS_OFF=1 turns off the earnings part.
CAL_DIR = os.environ.get("MD_CAL_DIR") or os.path.join(HOME, "TradingCharts")
CAL_NEWS = os.path.join(CAL_DIR, "forexfactory_calendar_ET.csv")
CAL_EARN = os.path.join(CAL_DIR, "earnings_calendar_ET.csv")
CAL_EVERY = 4 * 3600
CAL_FF = ("https://nfs.faireconomy.media/ff_calendar_thisweek.json", "https://nfs.faireconomy.media/ff_calendar_nextweek.json")
CAL_NQ = "https://api.nasdaq.com/api/calendar/earnings?date=%s"
NEWS_HEAD = ["date", "time_et", "currency", "impact", "event", "forecast", "previous", "actual"]
EARN_HEAD = ["date", "time", "ticker", "company", "market_cap_b", "indices"]
EARN_MIN_B = 10      # earnings of companies worth at least $10B
SPX_MIN_B = 15       # US500 tag: worth $15B or more (a stand-in for S&P 500 membership; Nasdaq's list gives no index)
# index lists for the US100 and US30 tags (check once a year; a company missing here still shows under US500 if large enough)
DOW30 = set("AAPL AMGN AMZN AXP BA CAT CRM CSCO CVX DIS GS HD HON IBM JNJ JPM KO MCD MMM MRK MSFT NKE NVDA PG SHW TRV UNH V VZ WMT".split())
NDX100 = set(("AAPL ABNB ADBE ADI ADP ADSK AEP AMAT AMD AMGN AMZN ANSS APP ARM ASML AVGO AXON AZN BIIB BKNG BKR CCEP CDNS CDW CEG CHTR CMCSA "
              "COST CPRT CRWD CSCO CSGP CSX CTAS CTSH DASH DDOG DXCM EA EXC FANG FAST FTNT GEHC GFS GILD GOOG GOOGL HON IDXX INTC INTU ISRG "
              "KDP KHC KLAC LIN LRCX LULU MAR MCHP MDB MDLZ MELI META MNST MRVL MSFT MSTR MU NFLX NVDA NXPI ODFL ON ORLY PANW PAYX PCAR PDD "
              "PEP PLTR PYPL QCOM REGN ROP ROST SBUX SHOP SNPS TEAM TMUS TSLA TTD TTWO TXN VRSK VRTX WBD WDAY XEL ZS").split())


def ny_wall(utc):
    """New York wall clock for a UTC datetime (US daylight time: second Sunday of March 07:00 UTC to first Sunday of November 06:00 UTC)."""
    y = utc.year
    mar = datetime.datetime(y, 3, 8 + (6 - datetime.date(y, 3, 8).weekday()) % 7, 7)
    nov = datetime.datetime(y, 11, 1 + (6 - datetime.date(y, 11, 1).weekday()) % 7, 6)
    u = utc.replace(tzinfo=None)
    return u - datetime.timedelta(hours=4 if mar <= u < nov else 5)


def cal_http(url):
    import urllib.request
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (Macintosh) MarketDesk/1.0", "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=25) as r:
        return json.loads(r.read().decode("utf-8"))


def ff_rows(items):
    """Forex Factory feed items ({title, country, date ISO with offset, impact, forecast, previous}) as calendar rows in New York time."""
    out = []
    for it in items or []:
        try:
            d = datetime.datetime.fromisoformat(str(it["date"]).replace("Z", "+00:00"))
            if d.tzinfo is None: raise ValueError("no offset")
            w = ny_wall(d.astimezone(datetime.timezone.utc))
        except (KeyError, ValueError, TypeError):
            continue
        imp = str(it.get("impact") or "").strip()
        allday = imp in ("Holiday", "Non-Economic") or (w.hour == 0 and w.minute == 0 and imp == "Holiday")
        out.append({"date": w.strftime("%Y-%m-%d"), "time_et": "" if allday else w.strftime("%H:%M"), "currency": str(it.get("country") or "").strip(),
                    "impact": imp, "event": str(it.get("title") or "").strip(), "forecast": str(it.get("forecast") or "").strip(),
                    "previous": str(it.get("previous") or "").strip(), "actual": ""})
    return [r for r in out if r["event"] and r["currency"]]


def nq_rows(day, j):
    """Nasdaq earnings rows for one day ({data:{rows:[{symbol,name,marketCap,time}]}}) as calendar rows; small companies left out."""
    import re
    out = []
    for it in ((j or {}).get("data") or {}).get("rows") or []:
        tk = str(it.get("symbol") or "").strip().upper()
        try:
            cap = float(re.sub(r"[^\d.]", "", str(it.get("marketCap") or "")) or 0) / 1e9
        except ValueError:
            cap = 0
        if not tk or (cap < EARN_MIN_B and tk not in NDX100 and tk not in DOW30): continue
        t = str(it.get("time") or "")
        ix = [k for k, ok in (("US100", tk in NDX100), ("US500", cap >= SPX_MIN_B or tk in DOW30), ("US30", tk in DOW30)) if ok]
        out.append({"date": day, "time": "Before open" if "pre" in t else "After close" if "after" in t else "", "ticker": tk,
                    "company": str(it.get("name") or "").strip(), "market_cap_b": str(int(round(cap))), "indices": " ".join(ix)})
    return out


def csv_read(path, head):
    import csv
    try:
        with open(path, newline="", encoding="utf-8") as f:
            r = csv.reader(f)
            h = next(r, None)
            if not h: return head, []
            return h, [dict(zip(h, row)) for row in r if row]
    except FileNotFoundError:
        return head, []


def csv_write(path, head, rows):
    import csv, io
    b = io.StringIO()
    w = csv.writer(b, lineterminator="\n")
    w.writerow(head)
    for x in rows: w.writerow([x.get(k, "") for k in head])
    txt = b.getvalue()
    try:
        with open(path, encoding="utf-8") as f:
            if f.read() == txt: return False
    except FileNotFoundError:
        pass
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = path + ".tmp-md"
    with open(tmp, "w", encoding="utf-8", newline="") as f: f.write(txt)
    os.replace(tmp, path)
    return True


def merge_news(path, new):
    head, rows = csv_read(path, NEWS_HEAD)
    key = lambda r: (r.get("date", ""), r.get("currency", ""), r.get("event", ""))
    at = {key(r): r for r in rows}
    added = changed = 0
    for n in new:
        o = at.get(key(n))
        if o is None:
            rows.append(dict(n)); at[key(n)] = rows[-1]; added += 1; continue
        for k in ("time_et", "impact", "forecast", "previous"):
            if n.get(k) and o.get(k) != n[k]: o[k] = n[k]; changed += 1
    rows.sort(key=lambda r: (r.get("date", ""), r.get("time_et", "") or "00:00"))
    wrote = csv_write(path, head, rows)
    return added, changed, wrote


def merge_earn(path, new):
    head, rows = csv_read(path, EARN_HEAD)
    key = lambda r: (r.get("date", ""), r.get("ticker", ""))
    have = {key(r): r for r in rows}
    tk_day = {}
    for r in rows: tk_day.setdefault(r.get("ticker", ""), set()).add(r.get("date", ""))
    added = 0
    for n in new:
        o = have.get(key(n))
        if o is not None:
            if not o.get("time") and n["time"]: o["time"] = n["time"]
            continue
        rows.append(dict(n)); have[key(n)] = rows[-1]; added += 1
    rows.sort(key=lambda r: (r.get("date", ""), r.get("ticker", "")))
    wrote = csv_write(path, head, rows)
    return added, wrote


def cal_refresh(get=None, today=None):
    """One pass. Returns {"news": (added, changed, wrote) or error text, "earnings": ...}."""
    get = get or cal_http
    res = {}
    try:
        new, ok = [], 0
        for u in CAL_FF:
            try:
                new += ff_rows(get(u)); ok += 1
            except Exception as e:
                if u == CAL_FF[0]: raise
        res["news"] = merge_news(CAL_NEWS, new) if ok else "no feed"
    except Exception as e:
        res["news"] = "not updated (%s)" % e
    if os.environ.get("MD_EARNINGS_OFF") != "1":
        try:
            d0 = today or ny_wall(datetime.datetime.now(datetime.timezone.utc)).date()
            new, ok, err = [], 0, None
            for i in range(14):
                d = d0 + datetime.timedelta(days=i)
                if d.weekday() >= 5: continue
                try:
                    new += nq_rows(d.isoformat(), get(CAL_NQ % d.isoformat())); ok += 1
                except Exception as e:
                    err = e
            res["earnings"] = merge_earn(CAL_EARN, new) if ok else "not updated (%s)" % err
        except Exception as e:
            res["earnings"] = "not updated (%s)" % e
    return res


def cal_loop():
    import time
    time.sleep(20)
    while True:
        try:
            print("Calendar: %s" % json.dumps(cal_refresh()), flush=True)
        except Exception as e:
            print("Calendar: not updated (%s)" % e, flush=True)
        time.sleep(CAL_EVERY)


def cal_start():
    if os.environ.get("MD_CAL_OFF") != "1":
        threading.Thread(target=cal_loop, daemon=True).start()


# ---------------------------------------------------------------------------------------------------------------------------------
# Hyperliquid perps (23 Dec 2026, DECISIONS T-49). The Chart tab's perps come from Hyperliquid's public market data, read by
# marketdata/ (installed next to this file; in the repository it sits one folder up): crypto from Binance, the rest from Hyperliquid
# (T-53). Read on demand only, while the app asks: GET /api/perps/markets, /api/perps/chart?coin=BTC, /api/perps/live?coin=BTC,
# /api/perps/status. No account or key. MD_PERPS_OFF=1 turns it off.
def perps_source():
    """Loads the marketdata package installed next to this file (in the repository it sits one folder up) by its own path."""
    for d in (HERE, os.path.dirname(HERE)):
        pkg = os.path.join(d, "marketdata")
        if os.path.isfile(os.path.join(pkg, "__init__.py")) and os.path.isfile(os.path.join(pkg, "perps.py")):
            spec = importlib.util.spec_from_file_location("marketdata", os.path.join(pkg, "__init__.py"), submodule_search_locations=[pkg])
            m = importlib.util.module_from_spec(spec)
            sys.modules["marketdata"] = m
            spec.loader.exec_module(m)
            p = importlib.import_module("marketdata.perps")
            return p.Perps(), p
    return None, None


PERPS, PERPS_MOD, PERPS_ERR = None, None, ""
if os.environ.get("MD_PERPS_OFF") != "1":
    try:
        PERPS, PERPS_MOD = perps_source()
        if not PERPS: PERPS_ERR = "marketdata/ is missing: run the install command again"
    except Exception as e:
        PERPS_ERR = "perps source didn't load (%s)" % e
else:
    PERPS_ERR = "perps are turned off (MD_PERPS_OFF)"


def perps_answer(path, query):
    """(status, body) for a GET under /api/perps/."""
    if not PERPS:
        return 503, {"error": PERPS_ERR}
    q = parse_qs(query or "")
    coin = (q.get("coin") or [""])[0]
    try:
        if path == "/api/perps/markets":
            L = PERPS.markets()
            return 200, {"v": PERPS_MOD.V, "markets": L, "tradeify_missing": getattr(PERPS, "missing", [])}
        if path == "/api/perps/status":
            return 200, PERPS.status()
        if path == "/api/perps/chart":
            return 200, PERPS.chart(coin)
        if path == "/api/perps/live":
            return 200, PERPS.live(coin)
        return 404, {"error": "not found"}
    except ValueError as e:
        return 400, {"error": str(e), "v": PERPS_MOD.V}
    except PERPS_MOD.Busy as e:
        return 503, {"error": "Too many price requests this minute; it tries again shortly", "v": PERPS_MOD.V}
    except Exception as e:
        why = "timed out" if "timed out" in str(e).lower() else type(e).__name__ if not getattr(e, "code", None) else "HTTP %s" % e.code
        print("Perps: no answer from the price source for %s (%s: %s)" % (coin, type(e).__name__, e), flush=True)
        return 502, {"error": "The perps price source didn't answer (%s)" % why, "v": PERPS_MOD.V}


# ---------------------------------------------------------------------------------------------------------------------------------
# Price history for Replay (23 Dec 2026, DECISIONS T-54): the local candle store. MD_HISTORY_OFF=1 turns it off.
def history_source():
    for d in (HERE, os.path.dirname(HERE)):
        f = os.path.join(d, "marketdata", "candle_store.py")
        if os.path.isfile(f):
            spec = importlib.util.spec_from_file_location("md_candle_store", f)
            m = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(m)
            return m
    return None


HIST, HIST_MOD, HIST_PERPS, HIST_ERR = None, None, None, ""
if os.environ.get("MD_HISTORY_OFF") != "1":
    try:
        HIST_MOD = history_source()
        if HIST_MOD:
            HIST = HIST_MOD.History()
        else:
            HIST_ERR = "marketdata/candle_store.py is missing: run the install command again"
    except Exception as e:
        HIST_ERR = "price history didn't load (%s)" % e
else:
    HIST_ERR = "price history is turned off (MD_HISTORY_OFF)"


FOCUS_WAIT = 8      # seconds a history answer may wait for a perp's candles the back-fill hasn't stored yet


def history_start():
    """Starts filling perps.db for the perps opened on the chart (needs the perps source)."""
    global HIST_PERPS
    if not (HIST and PERPS) or HIST_PERPS: return
    try:
        HIST_PERPS = HIST_MOD.PerpsCollector(PERPS, HIST.store(HIST_MOD.PERPS, write=True)).start()
    except Exception as e:
        print("History: perps history not kept (%s)" % e, flush=True)


def history_answer(query, chart=False):
    """chart: the request is the Market Desk page's own read (not the Claude connector's), so its perp is put first."""
    if not HIST:
        return 503, {"error": HIST_ERR}
    q = parse_qs(query or "")
    one = lambda k: (q.get(k) or [None])[0]
    sym = one("sym") or ""
    if chart and HIST_PERPS and sym.startswith("HL:"):  # DH1: the perp on the chart is filled first
        try:
            HIST_PERPS.focus(sym[3:], FOCUS_WAIT, one("tf"), one("before"))
        except Exception as e:
            print("History: %s not put first (%s)" % (sym, e), flush=True)
    try:
        return 200, HIST.answer(sym, one("tf"), one("before"), one("n"))
    except ValueError as e:
        return 400, {"error": str(e)}
    except Exception as e:
        print("History: not read (%s)" % e, flush=True)
        return 500, {"error": "The price history couldn't be read"}


class H(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def ok_host(self):
        h = (self.headers.get("Host") or "").split(":")[0]
        return h in ("127.0.0.1", "localhost")

    def send(self, code, body, ctype="application/json"):
        b = body if isinstance(body, bytes) else json.dumps(body).encode()
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(b)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(b)

    def do_GET(self):
        if not self.ok_host():
            return self.send(403, {"error": "forbidden"})
        path = self.path.split("#")[0].split("?")[0]
        if path.startswith("/api/perps/"):
            q = self.path.split("#")[0].partition("?")[2]
            code, body = perps_answer(path, q)
            if code == 200 and path == "/api/perps/chart" and HIST_PERPS:     # T-54: keep this coin's history
                HIST_PERPS.opened(body.get("coin") or (parse_qs(q).get("coin") or [""])[0])
            return self.send(code, body)
        if path == "/api/history":
            # a browser marks a page's own fetch; the connector's reads carry no such header, its chart pictures say they are
            own = self.headers.get("Sec-Fetch-Site") == "same-origin" and not self.headers.get("X-MD-Reader")
            return self.send(*history_answer(self.path.split("#")[0].partition("?")[2], own))
        if path == "/api/data":
            with LOCK:
                return self.send(200, STORE)
        name = STATIC.get(path)
        if not name:
            return self.send(404, {"error": "not found"})
        with open(os.path.join(APP, name), "rb") as f:
            b = f.read()
        self.send(200, b, "text/html; charset=utf-8" if name.endswith(".html") else "text/javascript; charset=utf-8")

    def do_POST(self):
        if not self.ok_host() or self.headers.get("X-SFP") != "1":
            return self.send(403, {"error": "forbidden"})
        try:
            n = int(self.headers.get("Content-Length") or 0)
            j = json.loads(self.rfile.read(n) or b"{}")
            p = self.path
            if p == "/api/set":
                with LOCK:
                    STORE[str(j["path"])] = j.get("data")
                    save()
                return self.send(200, {"ok": True})
            if p == "/api/delete":
                with LOCK:
                    STORE.pop(str(j["path"]), None)
                    save()
                return self.send(200, {"ok": True})
            if p == "/api/fs/readFile":
                q = home_path(j.get("path"))
                if not os.path.isfile(q):
                    return self.send(404, {"error": "not_found"})
                with open(q, "rb") as f:
                    b = f.read()
                data = base64.b64encode(b).decode() if j.get("enc") == "base64" else b.decode("utf-8", "replace")
                return self.send(200, {"data": data})
            if p == "/api/fs/writeFile":
                q = home_path(j.get("path"))
                os.makedirs(os.path.dirname(q), exist_ok=True)
                b = base64.b64decode(j["b64"]) if "b64" in j else str(j.get("text", "")).encode("utf-8")
                tmp = q + ".tmp-md"
                with open(tmp, "wb") as f:
                    f.write(b)
                os.replace(tmp, q)
                return self.send(200, {"ok": True})
            if p == "/api/fs/exists":
                return self.send(200, {"exists": os.path.exists(home_path(j.get("path")))})
            if p == "/api/fs/mkdir":
                os.makedirs(home_path(j.get("path")), exist_ok=True)
                return self.send(200, {"ok": True})
            return self.send(404, {"error": "not found"})
        except PermissionError as e:
            return self.send(403, {"error": str(e)})
        except Exception as e:
            return self.send(500, {"error": str(e)})


if __name__ == "__main__":
    cal_start()
    history_start()
    try:
        srv = ThreadingHTTPServer(("127.0.0.1", PORT), H)
    except OSError as e:
        sys.exit("Port %d is busy (%s). Is Market Desk already open?" % (PORT, e))
    print("Market Desk: http://127.0.0.1:%d  (journal: %s)" % (PORT, DB), flush=True)
    threading.Thread(target=ct_loop, daemon=True).start()
    srv.serve_forever()

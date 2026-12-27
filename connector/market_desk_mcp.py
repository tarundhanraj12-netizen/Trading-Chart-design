#!/usr/bin/env python3
"""Market Desk connector for Claude (17 Dec 2026).

A small MCP server ("connector") that lets Claude read Market Desk the way it reads Gmail: live prices, candles,
your zones and watches, the zone monitor's alerts, your week plan, your journal and the news calendar. It can also
start, pause, reset or stop a Watch on a rectangle you drew. It never places orders, never talks to cTrader and
never sees your cTrader keys: it only reads the files the live feed, the monitor and Market Desk already write.

Only you can use it: Claude signs in once with a passcode that you choose (OAuth 2.1 with PKCE, the same kind of
sign-in other connectors use), and every call after that carries a token that expires within an hour.

    python3 market_desk_mcp.py --setup     choose the passcode and the public address (https://...) once
    python3 market_desk_mcp.py             run it (listens on 127.0.0.1:8766; a secure link forwards to it)
    python3 market_desk_mcp.py --sign-out  sign every Claude session out (they must type the passcode again)
    python3 market_desk_mcp.py --pictures status|on|off|test   chart pictures (off until setup_chart_pictures.sh installs them)

Standard Python only: nothing to install. Files:
  reads   ~/TradingCharts/live/live.json, live_bars.json        the live feed
          ~/TradingCharts/data_live/<code>_<tf>_ET.csv          price history
          ~/TradingCharts/monitor/state.json, alerts.jsonl      the zone monitor
          ~/TradingCharts/forexfactory_calendar_ET.csv          the news calendar
          perps (HL:...): Market Desk's own server while it's open, else marketdata/ reads the same public prices
          your journal, from Market Desk on 127.0.0.1:8765, or ~/Market Desk/data/journal-data.json when it's closed
  writes  watchzones/<id> in your journal and ~/TradingCharts/monitor/zones.json, only when you ask Claude to change a Watch
          ~/.market-desk-connector/  the passcode's hash and the sign-in tokens (readable by you only)
"""
import base64, calendar, getpass, hashlib, hmac, html, json, os, re, secrets, shutil, sys, threading, time
import urllib.error, urllib.parse, urllib.request
from datetime import date, datetime, timedelta, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

VERSION = "1.4.1"
PROTOCOLS = ("2025-11-25", "2025-06-18", "2025-03-26", "2024-11-05")


# ---------------------------------------------------------------- places (env overrides are for the tests)
def _home():
    return os.environ.get("MDC_HOME") or os.path.expanduser("~")


def _p(*parts):
    return os.path.join(_home(), *parts)


def conf_dir():
    return os.environ.get("MDC_CONF") or _p(".market-desk-connector")


def journal_file():
    return os.environ.get("MDC_JOURNAL") or _p("Market Desk", "data", "journal-data.json")


def app_url():
    return os.environ.get("MDC_APP_URL", "http://127.0.0.1:8765")


def expand(p):
    p = str(p or "")
    return os.path.join(_home(), p[2:]) if p.startswith("~/") else _home() if p == "~" else p


TC = lambda *a: _p("TradingCharts", *a)

# ---------------------------------------------------------------- symbols (same as live_feed.py and the app)
DEFAULT_ASSETS = ["EURUSD", "GBPUSD", "USDJPY", "AUDUSD", "USDCHF", "NZDUSD", "USDCAD", "XAUUSD", "USOIL",
                  "US100", "US500", "US30", "DXY"]
CODE = {"US100": "NQ", "US500": "ES", "US30": "YM", "XAUUSD": "GC", "USOIL": "CL"}
OWN = {"EURUSD": "EUR", "GBPUSD": "GBP", "AUDUSD": "AUD", "NZDUSD": "NZD", "USDCHF": "CHF", "USDJPY": "JPY",
       "USDCAD": "CAD", "EURJPY": "EUR JPY", "GBPJPY": "GBP JPY", "EURGBP": "EUR GBP", "AUDJPY": "AUD JPY"}
ALIAS = {"GOLD": "XAUUSD", "XAU": "XAUUSD", "GC": "XAUUSD", "OIL": "USOIL", "WTI": "USOIL", "CRUDE": "USOIL", "CL": "USOIL",
         "NASDAQ": "US100", "NAS100": "US100", "NAS": "US100", "NQ": "US100", "SPX": "US500", "SP500": "US500", "ES": "US500",
         "DOW": "US30", "YM": "US30", "DOLLAR": "DXY", "USDX": "DXY", "EU": "EURUSD", "GU": "GBPUSD", "UJ": "USDJPY"}
TF = {"1m": 60, "5m": 300, "15m": 900, "1h": 3600, "4h": 14400, "1d": 86400, "1w": 604800}
CSV_TF = {"1m": "1m", "5m": "5m", "15m": "15m", "4h": "4H", "1d": "D1"}
WATCH_TF = ("1h", "15m", "5m")
STATUS = {"WATCHING_ZONE": "Watching", "PRICE_ENTERED_ZONE": "In the zone", "WAITING_FOR_CONFIRMATION": "Waiting for confirmation",
          "CONFIRMATION_RECEIVED": "Confirmed", "ALERT_SENT": "Alert sent", "INVALIDATED": "Invalidated", "EXPIRED": "Expired",
          "PAUSED": "Paused", "MONITORING_UNAVAILABLE": "Monitoring unavailable"}


class ToolError(Exception):
    pass


HERE = os.path.dirname(os.path.abspath(__file__))
if os.path.dirname(HERE) not in sys.path:
    sys.path.append(os.path.dirname(HERE))      # marketdata/ sits next to this folder, in the repository and on the Mac
try:
    from marketdata import markets as K
except ImportError:                              # cTrader markets work without it
    K = None
try:                                             # chart pictures (CP1), from the file next to this one, even under python3 -I;
    import importlib.util                        # off until switched on with --pictures on
    _cp = importlib.util.spec_from_file_location("chart_pictures", os.path.join(HERE, "chart_pictures.py"))
    CP = importlib.util.module_from_spec(_cp)
    _cp.loader.exec_module(CP)
except Exception:                                # a broken pictures file never takes the connector down
    CP = None


def code_of(sym):
    return CODE.get(sym, sym)


def norm_sym(s):
    s = re.sub(r"[^A-Z0-9]", "", str(s or "").upper())
    return ALIAS.get(s, s)


# ---------------------------------------------------------------- New York time (no extra packages; same rule as the feed)
def _nth_sunday(y, m, n):
    d = datetime(y, m, 1)
    d += timedelta(days=(6 - d.weekday()) % 7)
    return d + timedelta(weeks=n - 1)


def ny(ts=None):
    u = datetime.fromtimestamp(time.time() if ts is None else ts, timezone.utc).replace(tzinfo=None)
    start = _nth_sunday(u.year, 3, 2) + timedelta(hours=7)
    end = _nth_sunday(u.year, 11, 1) + timedelta(hours=6)
    return u - timedelta(hours=4 if start <= u < end else 5)


def now_ny():
    v = os.environ.get("MDC_NOW")          # tests pin the clock: "YYYY-MM-DD HH:MM" New York
    return datetime.strptime(v, "%Y-%m-%d %H:%M") if v else ny()


def now_utc():
    v = os.environ.get("MDC_NOW_UTC")
    return float(v) if v else time.time()


def wall(s):
    """'YYYY-MM-DD HH:MM[:SS]' or 'YYYY-MM-DD' (New York) -> seconds, counted as if New York were UTC (like the app)."""
    m = re.match(r"(\d+)-(\d+)-(\d+)(?:[ T](\d+):(\d+)(?::(\d+))?)?", str(s).strip())
    if not m:
        return None
    y, mo, d, h, mi, se = (int(x or 0) for x in m.groups())
    return calendar.timegm((y, mo, d, h, mi, se))


def wstr(t):
    return datetime.fromtimestamp(t, timezone.utc).strftime("%Y-%m-%d %H:%M")


def week_of(d):
    """Monday of the trading week, as the app's weekOf: Saturday and Sunday belong to the next week."""
    w = d.weekday()
    return d + timedelta(days=2 if w == 5 else 1 if w == 6 else -w)


# ---------------------------------------------------------------- files
def read_json(path):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return None


def age_of(path):
    try:
        return max(0, now_utc() - os.path.getmtime(path))
    except OSError:
        return None


def swap(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = path + ".tmp-mdc"
    with open(tmp, "w", encoding="utf-8") as f:
        f.write(text)
    os.replace(tmp, path)


def clip(v, n=1500):
    """Leave out pictures and very long text so answers stay small."""
    if isinstance(v, str):
        if v.startswith("data:"):
            return "(picture left out)"
        return v if len(v) <= n else v[:n] + "... (cut)"
    if isinstance(v, dict):
        return {k: clip(x, n) for k, x in v.items()}
    if isinstance(v, list):
        return [clip(x, n) for x in v[:200]]
    return v


# ---------------------------------------------------------------- your journal (Market Desk's store)
JLOCK = threading.Lock()


def _app(path, body=None, timeout=3):
    req = urllib.request.Request(app_url() + path, data=None if body is None else json.dumps(body).encode(),
                                 headers={"Content-Type": "application/json", "X-SFP": "1"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read() or b"{}")


def _refused(e):
    r = getattr(e, "reason", e)
    return isinstance(r, (ConnectionRefusedError, ConnectionResetError)) or "refused" in str(r).lower()


def load_store():
    """(store, source). Market Desk's own server holds the newest copy while it runs; otherwise the file is current."""
    try:
        return _app("/api/data"), "Market Desk app"
    except urllib.error.HTTPError:
        pass
    except (urllib.error.URLError, OSError, ValueError):
        pass
    j = read_json(journal_file())
    return (j, "journal file") if isinstance(j, dict) else ({}, "not found")


def put_doc(path, doc):
    """Writes one document the way the app does: through Market Desk's server when it runs, else into the file."""
    with JLOCK:
        try:
            if doc is None:
                _app("/api/delete", {"path": path})
            else:
                _app("/api/set", {"path": path, "data": doc})
            return "app"
        except urllib.error.HTTPError as e:
            raise ToolError("Market Desk refused the change (HTTP %s)" % e.code)
        except (urllib.error.URLError, OSError) as e:
            if not _refused(e):
                raise ToolError("couldn't reach Market Desk on this Mac (%s)" % e)
        f = journal_file()
        st = read_json(f)
        if not isinstance(st, dict):
            if os.path.exists(f):
                raise ToolError("your journal file couldn't be read, so nothing was changed")
            st = {}
        day = os.path.join(os.path.dirname(f), "backups", "journal-data-%s.json" % date.today().isoformat())
        if os.path.exists(f) and not os.path.exists(day):
            os.makedirs(os.path.dirname(day), exist_ok=True)
            shutil.copy2(f, day)  # one copy a day before the day's first change, as Market Desk does
        if doc is None:
            st.pop(path, None)
        else:
            st[path] = doc
        swap(f, json.dumps(st, ensure_ascii=False, separators=(",", ":")))
        return "file"


def coll(store, name):
    out = {}
    for k, v in (store or {}).items():
        c, _, i = k.partition("/")
        if c == name and i and isinstance(v, dict):
            out[i] = dict(v, id=i)
    return out


def settings(store):
    s = (store or {}).get("settings/app")
    return s if isinstance(s, dict) else {}


def assets(store):
    a = settings(store).get("assets")
    return [str(x) for x in a] if isinstance(a, list) and a else list(DEFAULT_ASSETS)


def live_dir(store):
    return expand(settings(store).get("liveData") or "~/TradingCharts/live")


def data_dir(store):
    return expand(settings(store).get("chartData") or "~/TradingCharts/data_live")


def cal_setting(store):
    return settings(store).get("chartCalendar") or "~/TradingCharts/forexfactory_calendar_ET.csv"


# ---------------------------------------------------------------- perps ("HL:" ids), as on the chart (24 Dec 2026)
PLOCK = threading.Lock()
COINS = {"bitcoin": "btc", "ethereum": "eth", "ether": "eth", "solana": "sol", "ripple": "xrp", "dogecoin": "doge", "hyperliquid": "hype"}
PDIRECT = None


def is_perp(sym):
    return str(sym or "").startswith("HL:")


def perps_direct():
    """The app's own price source, for when Market Desk is closed (its server and this never read at the same time, so the
    request limit is shared fairly)."""
    global PDIRECT
    with PLOCK:
        if PDIRECT is None:
            from marketdata import perps
            PDIRECT = perps.Perps()
        return PDIRECT


def perp_get(what, coin=""):
    """'markets', 'chart' or 'live' for a coin: from Market Desk's server while it's open, else read here."""
    try:
        j = _app("/api/perps/" + what + ("?coin=" + urllib.parse.quote(coin, safe="") if coin else ""), timeout=30)
        return j["markets"] if what == "markets" else j
    except urllib.error.HTTPError as e:
        try:
            why = json.loads(e.read() or b"{}").get("error")
        except (ValueError, OSError, AttributeError):
            why = None
        raise ToolError("no perp prices right now: %s" % (why or "HTTP %s" % e.code))
    except (urllib.error.URLError, OSError) as e:
        if not _refused(e):
            raise ToolError("no perp prices right now: Market Desk didn't answer")
    except (KeyError, TypeError, ValueError):
        raise ToolError("no perp prices right now: Market Desk's answer couldn't be read")
    try:
        p = perps_direct()
        return p.markets() if what == "markets" else getattr(p, what)(coin)
    except Exception as e:
        raise ToolError("no perp prices right now (%s)" % (str(e)[:120] or type(e).__name__))


def ctrader_sym(store, sym):
    """The market whose cTrader candles the chart shows for sym: itself, a same-contract perp's own (HL:xyz:GOLD -> XAUUSD)
    while those are current, or "" when it has none and the perp source is used."""
    if not is_perp(sym):
        return sym
    t = K.same_contract(sym) if K else ""
    if not t:
        return ""
    now = wall(now_ny().strftime("%Y-%m-%d %H:%M"))
    rows = live_rows(store, t, "m15") or csv_rows(os.path.join(data_dir(store), "%s_15m_ET.csv" % code_of(t)))
    return t if rows and now - rows[-1][0] < K.FRESH else ""


def used_perps(store):
    """Perps in his drawings, watches, open plans (this week and next) and positions. The app keeps its starred list in its own window."""
    m = week_of(now_ny().date())
    found = [d.get("sym") for c in ("drawings", "watchzones", "positions") for d in coll(store, c).values()]
    for ws in (m, m + timedelta(days=7)):
        p = ((store or {}).get("weeks/" + ws.isoformat()) or {}).get("plans")
        found += list(p) if isinstance(p, dict) else []
    return sorted({s for s in found if is_perp(s)})


def find_perp(s):
    """'AMD', 'bitcoin perp', 'HL:xyz:AMD' -> its id, or None. His prop firm's market first, then the busiest."""
    raw = str(s).strip()
    if raw.upper().startswith("HL:"):
        dex, sep, tick = raw[3:].rpartition(":")
        want = "HL:" + dex.lower() + sep + tick
        hit = [m for m in perp_get("markets") if m["id"].lower() == want.lower()]
        return hit[0]["id"] if hit else None
    clean = lambda v: re.sub(r"[^a-z0-9]", "", str(v or "").lower())
    q = clean(raw)
    names = {q} | {q[:-len(e)] for e in ("perp", "usdt", "usd") if q.endswith(e) and len(q) > len(e)}
    names |= {COINS[n] for n in names if n in COINS}
    hit = [m for m in perp_get("markets") if names & {clean(m.get("ticker")), clean(m.get("name")), clean(m.get("short"))}]
    hit = hit or [m for m in perp_get("markets") if m.get("tradeify") is not None and q in str(m.get("find") or "").split()]
    hit.sort(key=lambda m: (m.get("tradeify") is None, -(m.get("vol") or 0)))
    return hit[0]["id"] if hit else None


def pick_sym(store, s, required=True):
    if not s:
        if required:
            raise ToolError("say which market, e.g. XAUUSD, gold or AMD")
        return None
    if is_perp(s) and s in used_perps(store):
        return s
    if str(s).strip().upper().startswith("HL:"):
        p = find_perp(s)
        if p:
            return p
        raise ToolError("there is no perp called %s now" % s)
    n = norm_sym(s)
    if n in assets(store) or n in DEFAULT_ASSETS or n in OWN:
        return n
    for a in assets(store):
        if code_of(a) == n:
            return a
    why = ""
    try:
        p = find_perp(s)
        if p:
            return p
    except ToolError as e:
        why = "; perps couldn't be checked: %s" % e
    raise ToolError("%s isn't one of your markets (%s) or a listed perp%s" % (s, ", ".join(assets(store)), why))


# ---------------------------------------------------------------- prices
def live_doc(store):
    p = os.path.join(live_dir(store), "live.json")
    return read_json(p), age_of(p)


def feed_age(doc, fallback):
    try:
        return max(0, now_utc() - float(doc["_utc"]) / 1000)
    except (TypeError, KeyError, ValueError):
        return fallback


def csv_rows(path):
    """data_live CSV (time_et or day, open, high, low, close) -> [[t, o, h, l, c]]."""
    try:
        with open(path, encoding="utf-8") as f:
            lines = f.read().strip().splitlines()
    except OSError:
        return []
    if not lines:
        return []
    h = [x.strip().lower() for x in lines[0].split(",")]
    ix = lambda k: h.index(k) if k in h else -1
    it = ix("time_et") if ix("time_et") >= 0 else ix("day")
    io, ih, il, ic = ix("open"), ix("high"), ix("low"), ix("close")
    if min(it, io, ih, il, ic) < 0:
        return []
    out = []
    for l in lines[1:]:
        c = l.split(",")
        try:
            t = wall(c[it])
            r = [t, float(c[io]), float(c[ih]), float(c[il]), float(c[ic])]
        except (IndexError, ValueError):
            continue
        if t is not None:
            out.append(r)
    out.sort(key=lambda r: r[0])
    return out


def merge(a, b):
    m = {r[0]: r for r in a}
    for r in b:
        m[r[0]] = r
    return [m[k] for k in sorted(m)]


def resample(rows, step, off):
    out, cur = [], None
    for r in rows:
        k = (r[0] - off) // step * step + off
        if not cur or cur[0] != k:
            cur = [k, r[1], r[2], r[3], r[4]]
            out.append(cur)
        else:
            cur[2] = max(cur[2], r[2]); cur[3] = min(cur[3], r[3]); cur[4] = r[4]
    return out


def live_rows(store, sym, key):
    j = read_json(os.path.join(live_dir(store), "live_bars.json")) or {}
    out = []
    for r in ((j.get(code_of(sym)) or {}).get(key) or []):
        try:
            out.append([wall(r[0]), float(r[1]), float(r[2]), float(r[3]), float(r[4])])
        except (TypeError, ValueError, IndexError):
            pass
    lv, _ = live_doc(store)
    e = (lv or {}).get(code_of(sym)) or {}
    b = e.get({"m1": "bar1", "m5": "bar5", "m15": "bar15"}[key])
    if isinstance(b, dict):
        try:
            out.append([wall(b["t"]), float(b["o"]), float(b["h"]), float(b["l"]), float(b["c"])])
        except (KeyError, TypeError, ValueError):
            pass
    return out


PERP_TF = {"1m": "m1", "5m": "m5", "15m": "m15", "1h": "h1", "4h": "h4", "1d": "d1"}


def candles(store, sym, tf):
    own = ctrader_sym(store, sym)
    if not own:
        rows = perp_get("chart", sym[3:]).get(PERP_TF[tf])
        if not rows:      # a first load that ran into the request limit leaves some timeframes empty
            raise ToolError("the %s candles for %s haven't loaded yet (too many price requests this minute); ask again in a minute" % (tf, sym))
        return rows
    sym = own
    d, code = data_dir(store), code_of(sym)
    base = lambda k: csv_rows(os.path.join(d, "%s_%s_ET.csv" % (code, CSV_TF[k])))
    # as on the chart: the price files, then the server's kept candles before and after them, then the live feed (newest)
    if tf in ("1m", "5m"):
        k = "m" + tf[0]
        return merge(with_kept(base(tf), kept(code, k)), live_rows(store, sym, k))
    files = base("15m")
    # 600 covers the most get_candles returns; the higher timeframes are built from 15m, so they read further back
    k15 = kept(code, "m15", 600 if tf == "15m" else 20000)
    if tf == "15m":
        return merge(with_kept(files, k15), live_rows(store, sym, "m15"))
    # 1h, 4h and 1d before the files are the kept candles of that timeframe; after them they're built from the 15m ones
    after = [r for r in k15 if not files or r[0] > files[-1][0]]
    m15 = merge(files + after, live_rows(store, sym, "m15"))
    kh = kept(code, PERP_TF[tf])
    if not kh and k15:
        m15 = merge([r for r in k15 if not files or r[0] < files[0][0]], m15)
    off = (7200 if sym in CODE else 3600) if tf == "4h" else 0
    hist = [] if tf == "1h" else base(tf)
    if tf == "1d":   # a trading day runs 17:00 to 17:00 New York (18:00 for CME markets) and is labelled with its date
        built = resample([[r[0] + 25200] + r[1:] for r in m15], TF[tf], 0)
    else:
        built = resample(m15, TF[tf], off)
    if hist:
        hist = with_kept(hist, [r for r in kh if r[0] < hist[0][0]])
        return merge(hist, [r for r in built if r[0] >= hist[-1][0]])
    return with_kept(built, [r for r in kh if not built or r[0] < built[0][0]])


def kept(code, tf, n=600):
    """The newest n candles of the server's price history (GET /api/history), oldest first. Only Market Desk's server has
    them; none without it."""
    try:
        j = _app("/api/history?sym=%s&tf=%s&n=%d" % (urllib.parse.quote(code, safe=""), tf, n), timeout=10)
        return [r for r in j["rows"] if len(r) == 5]
    except (OSError, KeyError, TypeError, ValueError):
        return []


def with_kept(rows, old):
    """The app's hsOld and hsNew: kept candles go only before the first and after the last of the rows already held."""
    if not rows:
        return list(old)
    return [r for r in old if r[0] < rows[0][0]] + rows + [r for r in old if r[0] > rows[-1][0]]


def weeks(d1):
    """Daily candles into weeks as the app's chRes builds them: by the Monday of each day's date (epoch day 4 was a Monday)."""
    return resample(d1, TF["1w"], 4 * 86400)


def older_days(store, sym, first):
    """The kept daily candles from before `first`, which the chart also shows. Only Market Desk's server has them; without it
    the chart data's own days are used, as the app does."""
    own = ctrader_sym(store, sym)
    try:
        j = _app("/api/history?tf=d1&n=3600&sym=" + urllib.parse.quote(code_of(own) if own else sym, safe=""))
        return [r for r in j["rows"] if r[0] < first]
    except (OSError, KeyError, TypeError, ValueError):
        return []


def week_candles(store, sym, n):
    d1 = candles(store, sym, "1d")
    out = weeks(d1)
    if d1 and len(out) <= n:      # the oldest week held may start mid-week: only a longer history completes it
        out = weeks(older_days(store, sym, d1[0][0]) + d1)
    return out


def fmt(v):
    return None if v is None else round(v, 5)


def rel(price, hi, lo):
    if price is None:
        return {"where": "no live price"}
    if lo <= price <= hi:
        return {"where": "inside", "distance": 0}
    d = price - hi if price > hi else lo - price
    return {"where": "above" if price > hi else "below", "distance": fmt(d), "distance_pct": round(d / price * 100, 3)}


def mid(e):
    try:
        return (float(e["bid"]) + float(e["ask"])) / 2
    except (KeyError, TypeError, ValueError):
        return None


class Prices:
    """Prices now for many markets at once: cTrader's from the live file, crypto as the chart reads it, other perps from one read
    of the market list (at most 30 seconds old)."""

    def __init__(self, store):
        self.store, (lv, self.age) = store, live_doc(store)
        self.lv = lv if isinstance(lv, dict) else None
        self.list, self.memo, self.why = None, {}, ""

    def get(self, sym):
        if sym not in self.memo:
            try:
                self.memo[sym] = self._get(sym)
            except ToolError as e:
                self.why, self.memo[sym] = str(e), None
        return self.memo[sym]

    def _get(self, sym):
        own = ctrader_sym(self.store, sym)
        if own:
            return mid((self.lv or {}).get(code_of(own)) or {})
        if ":" not in sym[3:]:
            return perp_get("live", sym[3:]).get("mid")
        if self.list is None:
            self.list = {m["id"]: m.get("px") for m in perp_get("markets")}
        return self.list.get(sym)


# ---------------------------------------------------------------- monitor files
def mon(*a):
    return TC("monitor", *a)


def watch_status(w, st, drw):
    if not drw:
        return "Drawing deleted", ""
    z = ((st or {}).get("zones") or {}).get(w["id"])
    if not z or z.get("rev") != (w.get("rev") or 0) or z.get("cycle") != (w.get("cycle") or 0):
        return ("Paused" if w.get("on") is False else "Not seen by the monitor yet"), ""
    return STATUS.get(z.get("status"), z.get("status") or "?"), z.get("detail") or ""


def num_clean(v):
    return int(v) if isinstance(v, float) and v.is_integer() else v


def zones_doc(store):
    """zones.json exactly as the app's wzSync builds it, plus the watches whose edges moved (rev + 1)."""
    drws, ws, bumped, Z = coll(store, "drawings"), coll(store, "watchzones"), [], []
    for wid in sorted(ws):
        w = ws[wid]
        d = drws.get(w.get("did"))
        if not d or d.get("type") != "rect":
            continue
        try:
            a, b = float(d["p1"]), float(d["p2"])
        except (KeyError, TypeError, ValueError):
            continue
        hl = [num_clean(max(a, b)), num_clean(min(a, b))]
        if w.get("hl") != hl:
            if w.get("hl"):
                w["rev"] = (w.get("rev") or 0) + 1
            w["hl"] = hl
            bumped.append(w)
        Z.append({"id": w["id"], "did": w["did"], "sym": d.get("sym"), "hi": hl[0], "lo": hl[1], "dir": w.get("dir"),
                  "ctf": w.get("ctf"), "tf": w.get("tf") or "", "label": w.get("label") or "Zone", "created": w.get("created"),
                  "exp": "never" if w.get("exp") == "never" else "", "on": w.get("on") is not False, "inv": bool(w.get("inv")),
                  "rev": w.get("rev") or 0, "cycle": w.get("cycle") or 0, "news": w.get("news") or "auto"})
    return {"_v": 1, "_cal": cal_setting(store), "zones": Z}, bumped


def sync_zones(store):
    doc, bumped = zones_doc(store)
    for w in bumped:
        put_doc("watchzones/" + w["id"], {k: v for k, v in w.items() if k != "id"})
    swap(mon("zones.json"), json.dumps(doc, ensure_ascii=False, indent=1))
    return len(doc["zones"])


# ---------------------------------------------------------------- tools
def t_status(a):
    store, src = load_store()
    lv, lage = live_doc(store)
    fa = feed_age(lv, lage)
    st = read_json(mon("state.json"))
    sa = age_of(mon("state.json"))
    on_disk = read_json(mon("zones.json"))
    want, _ = zones_doc(store)
    return {"new_york_time": now_ny().strftime("%Y-%m-%d %H:%M"), "journal": src,
            "live_feed": {"running": fa is not None and fa < 15, "last_update_seconds_ago": None if fa is None else round(fa),
                          "note": "" if fa is not None and fa < 15 else "no fresh prices: the live feed is off or the market is closed"},
            "zone_monitor": {"running": sa is not None and sa < 60, "last_update_seconds_ago": None if sa is None else round(sa),
                             "feed": (st or {}).get("feed"), "zones": len(((st or {}).get("zones") or {}))},
            "watch_file_matches_journal": isinstance(on_disk, dict) and (on_disk.get("zones") or []) == want["zones"],
            "markets": assets(store), "perps_in_use": used_perps(store),
            "perps_note": "any listed perp also works by name, e.g. AMD, Nvidia or BTC", "connector_version": VERSION,
            "chart_pictures": "on" if pictures_on() else "off"}


def t_price(a):
    store, _ = load_store()
    syms = [pick_sym(store, a["symbol"])] if a.get("symbol") else assets(store) + [p for p in used_perps(store) if p not in assets(store)]
    P = Prices(store)
    lv, fa = P.lv, feed_age(P.lv, P.age)
    if lv is None and not any(is_perp(s) for s in syms):
        raise ToolError("no live prices: the live feed file isn't there (is the live feed running on the Mac?)")
    out = []
    for s in syms:
        own = ctrader_sym(store, s)
        if not own:
            out.append(perp_price(P, s, bool(a.get("symbol")))); continue
        e = (lv or {}).get(code_of(own))
        if not isinstance(e, dict):
            out.append({"symbol": s, "error": "no live price for this market"}); continue
        r = {"symbol": s, "bid": e.get("bid"), "ask": e.get("ask"), "mid": fmt(mid(e)), "time_ny": e.get("t")}
        if own != s:
            r["prices_from"] = "%s on the cTrader feed, as on the chart" % own
        if a.get("symbol"):
            for k, n in (("bar1", "running_1m"), ("bar5", "running_5m"), ("bar15", "running_15m")):
                if isinstance(e.get(k), dict):
                    r[n] = e[k]
        out.append(r)
    return {"feed_seconds_old": None if fa is None else round(fa), "stale": fa is None or fa >= 15,
            "feed_note": "feed age and stale are about the cTrader markets; perps say where their price is from", "prices": out}


def perp_price(P, sym, one):
    """A perp's price now; for one market also its running 1m, 5m and 15m candles, like the cTrader markets."""
    if not one:
        px = P.get(sym)
        return {"symbol": sym, "mid": px, "prices_from": "perp market"} if px is not None else {"symbol": sym, "error": P.why or "no price for this perp now"}
    try:
        j = perp_get("live", sym[3:])
    except ToolError as e:
        return {"symbol": sym, "error": str(e)}
    if j.get("mid") is None:
        return {"symbol": sym, "error": "no price for this perp now"}
    r = {"symbol": sym, "bid": None, "ask": None, "mid": j["mid"], "prices_from": "perp market"}
    for k, n in (("m1", "running_1m"), ("m5", "running_5m"), ("m15", "running_15m")):
        t = (j.get("tails") or {}).get(k)
        if t:
            r[n] = {"t": wstr(t[-1][0]), "o": t[-1][1], "h": t[-1][2], "l": t[-1][3], "c": t[-1][4]}
    return r


def t_candles(a):
    store, _ = load_store()
    sym = pick_sym(store, a.get("symbol"))
    tf = str(a.get("timeframe") or "15m").lower().replace("min", "m").replace("w1", "1w").replace("d1", "1d").replace("h4", "4h").replace("h1", "1h")
    if tf not in TF:
        raise ToolError("timeframe must be one of " + ", ".join(TF))
    n = max(1, min(int(a.get("count") or 30), 500))
    rows = week_candles(store, sym, n) if tf == "1w" else candles(store, sym, tf)
    if not rows:
        raise ToolError("no %s candles for %s (no price file and no live feed for it)" % (tf, sym))
    own = ctrader_sym(store, sym)
    if own:
        lv, lage = live_doc(store)
        asof = wall((lv or {}).get("_t")) if isinstance(lv, dict) and lv.get("_t") else None
        if tf == "1w":      # the market's week is over at Friday 17:00 New York, before the candle's seven days are
            now = wall(now_ny().strftime("%Y-%m-%d %H:%M:%S"))
            asof = now + 2 * 86400 + 25200
    else:      # a perp's daily candle is a UTC day, labelled with its date; its week is seven of them
        asof = now_utc() if tf in ("1d", "1w") else wall(now_ny().strftime("%Y-%m-%d %H:%M:%S"))
    rows = rows[-n:]
    out = [{"t": wstr(r[0]), "o": fmt(r[1]), "h": fmt(r[2]), "l": fmt(r[3]), "c": fmt(r[4])} for r in rows]
    if asof is not None and rows[-1][0] + TF[tf] > asof:
        out[-1]["running"] = True
    res = {"symbol": sym, "timeframe": tf, "time": "New York, candle open time", "candles": out}
    if tf == "1w":
        res["time"] = ("Monday's date; the week runs Sunday 17:00 (18:00 for metals, oil and indices) to Friday 17:00 New York, as on the chart"
                       if own else "Monday's date; the week runs Monday 00:00 to Monday 00:00 UTC, as on the chart")
    if own != sym:
        res["prices_from"] = "%s on the cTrader feed, as on the chart" % own if own else "perp market"
        if not own and tf == "1d":
            res["time"] = "UTC day (a perp's daily candle runs 00:00 to 00:00 UTC, as on the chart)"
    return res


def watch_info(w, st, d):
    """A rectangle's Watch as list_zones and get_chart_state give it."""
    s, det = watch_status(w, st, d)
    return {"watch_id": w["id"], "direction": "bullish" if w.get("dir") == "bull" else "bearish",
            "confirm_on": w.get("ctf"), "status": s, "detail": det, "paused": w.get("on") is False,
            "invalidated": bool(w.get("inv")), "expires": "never" if w.get("exp") == "never" else "Friday 17:00 ET",
            "news": w.get("news") or "auto"}


def t_zones(a):
    store, _ = load_store()
    sym = pick_sym(store, a.get("symbol"), required=False)
    days = max(1, min(int(a.get("days") or 10), 120))
    drws, watches = coll(store, "drawings"), coll(store, "watchzones")
    by_did = {w.get("did"): w for w in watches.values()}
    st = read_json(mon("state.json"))
    P = Prices(store)
    cut = wall(now_ny().strftime("%Y-%m-%d %H:%M")) - days * 86400
    out = []
    for d in drws.values():
        if d.get("type") != "rect" or (sym and d.get("sym") != sym):
            continue
        w = by_did.get(d["id"])
        try:
            hi, lo = max(float(d["p1"]), float(d["p2"])), min(float(d["p1"]), float(d["p2"]))
        except (KeyError, TypeError, ValueError):
            continue
        ts = [x for x in (d.get("t1"), d.get("t2")) if isinstance(x, (int, float))]
        if not w and ts and max(ts) < cut:
            continue
        price = P.get(d.get("sym"))
        z = {"drawing_id": d["id"], "symbol": d.get("sym"), "label": d.get("text") or "", "high": hi, "low": lo,
             "drawn_from_ny": wstr(min(ts)) if ts else None, "drawn_to_ny": wstr(max(ts)) if ts else None,
             "price_now": fmt(price), "price_vs_zone": rel(price, hi, lo)}
        if w:
            z["watch"] = watch_info(w, st, d)
        out.append(z)
    out.sort(key=lambda z: (0 if "watch" in z else 1, z["price_vs_zone"].get("distance") if z["price_vs_zone"].get("distance") is not None else 1e18))
    orphans = [{"watch_id": w["id"], "symbol": w.get("sym"), "status": "Drawing deleted"} for w in watches.values() if w.get("did") not in drws]
    return {"zones": out, "watches_without_drawing": orphans, "shown": "rectangles drawn in the last %d days, and every watched one" % days}


def t_alerts(a):
    n = max(1, min(int(a.get("count") or 10), 50))
    try:
        with open(mon("alerts.jsonl"), encoding="utf-8") as f:
            lines = f.read().splitlines()
    except OSError:
        return {"alerts": [], "note": "no alerts yet (the zone monitor hasn't written any)"}
    out = []
    for l in lines[-n:]:
        try:
            x = json.loads(l)
        except ValueError:
            continue
        x.pop("sent", None)
        out.append(clip(x, 600))
    return {"alerts": out[::-1], "order": "newest first"}


def t_week(a):
    store, _ = load_store()
    ws = a.get("week")
    if ws:
        try:
            ws = week_of(datetime.strptime(str(ws)[:10], "%Y-%m-%d").date()).isoformat()
        except ValueError:
            raise ToolError("week must be a date like 2026-12-14")
    else:
        ws = week_of(now_ny().date()).isoformat()
    w = (store or {}).get("weeks/" + ws)
    if not isinstance(w, dict):
        return {"week_of": ws, "plan": None, "note": "no plan saved for this week yet"}
    return {"week_of": ws, "week": clip(w)}


def t_journal(a):
    store, _ = load_store()
    sym = pick_sym(store, a.get("symbol"), required=False)
    days = max(1, min(int(a.get("days") or 14), 400))
    since = (now_ny().date() - timedelta(days=days)).isoformat()
    tr = [t for t in coll(store, "trades").values() if str(t.get("date") or "") >= since and (not sym or t.get("asset") == sym)]
    tr.sort(key=lambda t: (str(t.get("date") or ""), str(t.get("time") or "")))
    rs = []
    for t in tr:
        try:
            rs.append(float(t.get("r")))
        except (TypeError, ValueError):
            pass
    return {"since": since, "trades": [clip(t, 800) for t in tr[-100:]],
            "summary": {"trades": len(tr), "with_r": len(rs), "total_r": round(sum(rs), 2),
                        "wins": sum(1 for r in rs if r > 0), "losses": sum(1 for r in rs if r < 0)}}


def csv_line(line):
    c, q, f = [], False, ""
    for ch in line:
        if ch == '"': q = not q
        elif ch == "," and not q: c.append(f); f = ""
        else: f += ch
    c.append(f)
    return c


def t_news(a):
    store, _ = load_store()
    p = expand(cal_setting(store))
    try:
        with open(p, encoding="utf-8") as f:
            lines = f.read().splitlines()
    except OSError:
        raise ToolError("the news calendar file isn't on the Mac (%s)" % cal_setting(store))
    today = now_ny().date()
    when = str(a.get("when") or "today").lower()
    if when == "today":
        days = {today.isoformat()}
    elif when == "tomorrow":
        days = {(today + timedelta(days=1)).isoformat()}
    elif when == "week":
        m = week_of(today)
        days = {(m + timedelta(days=i)).isoformat() for i in range(-1, 6)}
    else:
        try:
            days = {datetime.strptime(when[:10], "%Y-%m-%d").date().isoformat()}
        except ValueError:
            raise ToolError("when must be today, tomorrow, week or a date like 2026-12-17")
    ccys, oil = None, False
    if a.get("symbol"):
        s = pick_sym(store, a["symbol"])
        s = K.news_market(s) if K else s          # a perp follows the news of its cTrader market
        oil = s == "USOIL"
        ccys = set(OWN.get(s, "").split()) | {"USD"}
    if a.get("currencies"):
        ccys = {c.strip().upper() for c in re.split(r"[ ,]+", str(a["currencies"])) if c.strip()}
    impact = str(a.get("impact") or "high").lower()
    out, latest = [], ""
    for l in lines:
        c = csv_line(l)
        if len(c) < 5 or not re.match(r"\d{4}-\d\d-\d\d$", c[0]):
            continue
        latest = max(latest, c[0])
        if c[0] not in days or (impact == "high" and c[3] != "High") or (impact == "medium" and c[3] not in ("High", "Medium")):
            continue
        if ccys and c[2] not in ccys and not (oil and (c[2] == "All" or "crude oil" in c[4].lower())):
            continue
        out.append({"date": c[0], "time_ny": c[1], "currency": c[2], "impact": c[3], "event": c[4], "more": [x for x in c[5:] if x]})
    note = "" if latest >= max(days) else "the calendar file only goes up to %s" % (latest or "nothing")
    return {"events": out, "note": note}


def find_watch(store, wid):
    w = coll(store, "watchzones").get(str(wid or ""))
    if not w:
        raise ToolError("no watch with id %s (list_zones shows the watch ids)" % wid)
    return w


def t_watch(a):
    store, _ = load_store()
    d = coll(store, "drawings").get(str(a.get("drawing_id") or ""))
    if not d or d.get("type") != "rect":
        raise ToolError("no rectangle with id %s (list_zones shows the drawing ids)" % a.get("drawing_id"))
    dr = str(a.get("direction") or "").lower()
    dr = "bull" if dr in ("bull", "bullish", "long", "buy") else "bear" if dr in ("bear", "bearish", "short", "sell") else ""
    if not dr:
        raise ToolError("direction must be bullish or bearish (your call, from your weekly bias)")
    ctf = str(a.get("confirm_on") or "1h").lower()
    if ctf not in WATCH_TF:
        raise ToolError("confirm_on must be 1h, 15m or 5m")
    news = str(a.get("news") or "auto").lower()
    if news not in ("auto", "high", "normal"):
        raise ToolError("news must be auto, high or normal")
    exp = "never" if str(a.get("expires") or "").lower() == "never" else "fri"
    w = next((x for x in coll(store, "watchzones").values() if x.get("did") == d["id"]), None)
    label = (str(a.get("label") or "").strip() or (w or {}).get("label") or d.get("text") or "Zone")[:60]
    if w:
        n = dict(w, dir=dr, ctf=ctf, news=news, exp=exp, label=label)
        if n["dir"] != w.get("dir") or n["ctf"] != w.get("ctf"):
            n["rev"] = (w.get("rev") or 0) + 1
        msg = "Watch updated" + (": a new cycle starts now" if n.get("rev") != w.get("rev") else "")
    else:
        wid = "wz" + base36(int(now_utc() * 1000)) + secrets.token_hex(2)
        n = {"id": wid, "did": d["id"], "sym": d.get("sym"), "dir": dr, "ctf": ctf, "news": news, "exp": exp, "label": label,
             "tf": "", "created": now_ny().strftime("%Y-%m-%d %H:%M"), "on": True, "inv": False, "rev": 0, "cycle": 0,
             "made": int(now_utc() * 1000)}
        msg = "Watching %s %s: %s confirmation" % (d.get("sym"), label, ctf.upper())
    return save_watch(n, msg)


def base36(n):
    s = ""
    while True:
        n, r = divmod(n, 36)
        s = "0123456789abcdefghijklmnopqrstuvwxyz"[r] + s
        if not n:
            return s


def save_watch(n, msg):
    via = put_doc("watchzones/" + n["id"], {k: v for k, v in n.items() if k != "id"})
    store, _ = load_store()
    k = sync_zones(store)
    return {"done": msg, "watch_id": n["id"], "watches_sent_to_monitor": k,
            "note": "Saved in your journal (%s). If Market Desk is open on the Mac, reload it (Cmd-R) to see the change there."
                    % ("through the open app" if via == "app" else "the app was closed")}


def t_change(a):
    store, _ = load_store()
    w = find_watch(store, a.get("watch_id"))
    act = str(a.get("action") or "").lower()
    if act == "stop":
        put_doc("watchzones/" + w["id"], None)
        store, _ = load_store()
        k = sync_zones(store)
        return {"done": "Stopped watching %s %s" % (w.get("sym"), w.get("label")), "watches_sent_to_monitor": k}
    n = dict(w)
    if act == "pause":
        n["on"] = False; msg = "Monitoring paused"
    elif act == "resume":
        n["on"] = True; msg = "Monitoring resumed: a new cycle starts now"
    elif act == "invalidate":
        n["inv"] = True; msg = "Zone invalidated"
    elif act == "reset":
        n["cycle"] = (w.get("cycle") or 0) + 1; n["inv"] = False; n["on"] = True; msg = "New monitoring cycle started"
    else:
        raise ToolError("action must be pause, resume, reset, invalidate or stop")
    return save_watch(n, msg)


# ---------------------------------------------------------------- the perp list (25 Dec 2026)
GROUP_OF = {"indices": "Indices", "commodities": "Commodities", "fx": "FX", "stocks": "Stocks and more", "crypto": "Crypto"}


def t_perps(a):
    """Every perp Market Desk can chart, from the same market list the app reads (Hyperliquid's own crypto market and every
    builder-deployed market), so a scan can go through all of them by id."""
    g = str(a.get("group") or "all").lower()
    if g != "all" and g not in GROUP_OF:
        raise ToolError("group must be one of all, " + ", ".join(GROUP_OF))
    q = [w for w in re.split(r"\s+", str(a.get("search") or "").lower()) if w]
    lo = a.get("min_volume")
    try:
        lo = float(lo) if lo not in (None, "") else None
    except (TypeError, ValueError):
        raise ToolError("min_volume must be a number of US dollars, e.g. 1000000")
    by = str(a.get("sort") or "volume").lower()
    if by not in ("volume", "name", "group"):
        raise ToolError("sort must be volume, name or group")
    L = perp_get("markets")
    total = len(L)
    hit = [m for m in L
           if (g == "all" or m.get("group") == GROUP_OF[g])
           and (lo is None or (m.get("vol") or 0) >= lo)
           and (not a.get("tradeify_only") or m.get("tradeify") is not None)
           and all(w in " ".join([str(m.get("find") or ""), str(m.get("id") or "").lower()]) for w in q)]
    if by == "volume":
        hit.sort(key=lambda m: -(m.get("vol") or 0))
    elif by == "name":
        hit.sort(key=lambda m: (str(m.get("name") or m.get("ticker") or "").lower(), m.get("id")))
    else:      # the Markets card's order: by group, busiest first within each
        gs = list(GROUP_OF.values())
        hit.sort(key=lambda m: (gs.index(m["group"]) if m.get("group") in gs else len(gs), -(m.get("vol") or 0)))
    start = max(0, int(a.get("offset") or 0))
    n = max(1, min(int(a.get("count") or 200), 1000))
    out = []
    for m in hit[start:start + n]:
        r = {"id": m.get("id"), "name": m.get("name") or m.get("ticker"), "ticker": m.get("ticker"), "group": m.get("group"),
             "venue": m.get("venue") or m.get("dex") or "Hyperliquid", "price": m.get("px"), "change_24h_pct": m.get("chg"),
             "volume_24h_usd": round(m["vol"]) if isinstance(m.get("vol"), (int, float)) else None}
        if m.get("tradeify") is not None:
            r["tradeify"] = True
        same = K.same_contract(m.get("id")) if K else ""
        if same:
            r["charted_from"] = same
        out.append(r)
    res = {"total_listed": total, "matching": len(hit), "offset": start, "shown": len(out), "perps": out,
           "note": "use id with get_price and get_candles. volume_24h_usd is the last 24 hours' traded value. charted_from: the chart "
                   "draws this perp from that cTrader market's files, so its candles are that market's."}
    if start + len(out) < len(hit):
        res["more"] = "call again with offset %d for the rest" % (start + len(out))
    return res


SYM = {"type": "string", "description": "Market, e.g. XAUUSD, EURUSD, US100, a common name like gold, oil, nasdaq, or any listed perp: "
                                             "a stock or crypto name like AMD, Nvidia, BTC, or its id like HL:xyz:AMD"}
RO = {"readOnlyHint": True, "openWorldHint": False}
TOOLS = [
    ("market_status", "Is Market Desk's live feed running, is the zone monitor running, and New York time now.",
     {}, [], t_status, RO),
    ("get_price", "Live price. cTrader markets: bid and ask from the live feed on Tarun's Mac. Perps (stocks, crypto and more): the mid "
                  "price the chart uses. One market (with its running 1m, 5m and 15m candles), or his markets and the perps he uses "
                  "when symbol is left out.", {"symbol": SYM}, [], t_price, RO),
    ("get_candles", "Candles for one market (New York time, open time, newest last), the same ones his chart shows: "
                    "the Mac's price files, price history and live feed, or the perp market. The last candle is marked running when it hasn't closed.",
     {"symbol": SYM, "timeframe": {"type": "string", "enum": list(TF), "description": "default 15m"},
      "count": {"type": "integer", "minimum": 1, "maximum": 500, "description": "default 30"}}, ["symbol"], t_candles, RO),
    ("list_perps", "Every perp Market Desk can chart (stocks, indices, commodities, FX and crypto on Hyperliquid and its builder "
                   "markets), with its id for get_price and get_candles, name, group, venue, price, 24h change and 24h traded volume. "
                   "Busiest first unless sorted otherwise. Filters are optional.",
     {"group": {"type": "string", "enum": ["all"] + list(GROUP_OF), "description": "default all"},
      "min_volume": {"type": "number", "minimum": 0, "description": "only perps with at least this much traded in the last 24 hours, in US dollars"},
      "search": {"type": "string", "description": "words that must all match its name, ticker, venue or id, e.g. nvidia, xyz, oil"},
      "tradeify_only": {"type": "boolean", "description": "only the markets Tradeify Perps offers"},
      "sort": {"type": "string", "enum": ["volume", "name", "group"], "description": "default volume"},
      "count": {"type": "integer", "minimum": 1, "maximum": 1000, "description": "default 200; the answer says when there are more"},
      "offset": {"type": "integer", "minimum": 0, "description": "skip this many matches, for the next page"}}, [], t_perps, RO),
    ("list_zones", "Tarun's rectangles (zones) from Market Desk with where price is now against each, and each zone's Watch "
                   "and the monitor's status. Watched zones come first.",
     {"symbol": SYM, "days": {"type": "integer", "minimum": 1, "maximum": 120,
                              "description": "unwatched rectangles drawn within this many days (default 10)"}}, [], t_zones, RO),
    ("get_alerts", "The zone monitor's latest confirmed-setup alerts, newest first.",
     {"count": {"type": "integer", "minimum": 1, "maximum": 50}}, [], t_alerts, RO),
    ("get_week_plan", "Tarun's own plan for a trading week from Market Desk (bias, levels, notes). Never infer a bias yourself.",
     {"week": {"type": "string", "description": "any date in the week, YYYY-MM-DD; default this week"}}, [], t_week, RO),
    ("get_journal", "Trades from Tarun's journal, oldest first, with a short summary.",
     {"days": {"type": "integer", "minimum": 1, "maximum": 400, "description": "default 14"}, "symbol": SYM}, [], t_journal, RO),
    ("get_news", "Economic calendar events (New York time) from the calendar file Market Desk uses.",
     {"when": {"type": "string", "description": "today (default), tomorrow, week, or YYYY-MM-DD"},
      "symbol": {"type": "string", "description": "only events in this market's currencies"},
      "currencies": {"type": "string", "description": "e.g. USD EUR"},
      "impact": {"type": "string", "enum": ["high", "medium", "all"], "description": "default high"}}, [], t_news, RO),
    ("watch_zone", "Start or change the zone monitor's Watch on one of Tarun's rectangles, as the Watch button in Market Desk "
                   "does. Only on Tarun's request, with the direction he gives.",
     {"drawing_id": {"type": "string", "description": "from list_zones"},
      "direction": {"type": "string", "enum": ["bullish", "bearish"]},
      "confirm_on": {"type": "string", "enum": list(WATCH_TF), "description": "1h normally, 15m or 5m for high-impact news"},
      "news": {"type": "string", "enum": ["auto", "high", "normal"]},
      "expires": {"type": "string", "enum": ["friday", "never"], "description": "default Friday 17:00 ET"},
      "label": {"type": "string"}}, ["drawing_id", "direction"], t_watch,
     {"readOnlyHint": False, "destructiveHint": False, "idempotentHint": True, "openWorldHint": False}),
    ("change_watch", "Pause, resume, reset (new cycle), invalidate or stop a Watch. Only on Tarun's request.",
     {"watch_id": {"type": "string", "description": "from list_zones"},
      "action": {"type": "string", "enum": ["pause", "resume", "reset", "invalidate", "stop"]}}, ["watch_id", "action"], t_change,
     {"readOnlyHint": False, "destructiveHint": True, "idempotentHint": False, "openWorldHint": False}),
]
BY_NAME = {t[0]: t for t in TOOLS}
INSTRUCTIONS = ("Market Desk is Tarun's trading app on his Mac. Times are New York. Direction is always Tarun's own weekly "
                "bias: never infer or suggest one from price. This connector reads prices and his records; it can't trade.")


def pictures_on():
    return bool(CP) and CP.enabled(conf_dir())


def tools_now():
    """The tools listed now: chart pictures only while they're switched on."""
    if not pictures_on():
        return TOOLS
    n, d, p, r, _, ann = CP.tool(SYM)
    out = TOOLS + [(n, d, p, r, lambda a: CP.picture(sys.modules[__name__], a), ann)]
    n2, d2, p2, r2, _, ann2 = CP.state_tool(SYM)
    return out + [(n2, d2, p2, r2, lambda a: CP.state(sys.modules[__name__], a), ann2)]


def tool_list():
    return [{"name": n, "title": n.replace("_", " ").capitalize(), "description": d,
             "inputSchema": {"type": "object", "properties": p, "required": r, "additionalProperties": False},
             "annotations": ann} for n, d, p, r, _, ann in tools_now()]


def call_tool(name, args):
    t = BY_NAME.get(name) or next((x for x in tools_now() if x[0] == name), None)
    if not t:
        return None
    try:
        res = t[4](args if isinstance(args, dict) else {})
        pic = res.pop("_picture", None) if isinstance(res, dict) else None
        text = {"type": "text", "text": json.dumps(res, ensure_ascii=False)}
        if pic:      # a chart picture: the image itself, then what it shows
            return {"content": [{"type": "image", "data": pic, "mimeType": "image/png"}, text], "structuredContent": res, "isError": False}
        return {"content": [text], "structuredContent": res, "isError": False}
    except ToolError as e:
        return {"content": [{"type": "text", "text": str(e)}], "isError": True}
    except Exception as e:  # a bad file should never take the connector down
        return {"content": [{"type": "text", "text": "couldn't read that (%s)" % type(e).__name__}], "isError": True}


def rpc(msg):
    """One JSON-RPC message -> response dict, or None for a notification."""
    if not isinstance(msg, dict) or msg.get("jsonrpc") != "2.0" or not isinstance(msg.get("method"), str):
        return {"jsonrpc": "2.0", "id": msg.get("id") if isinstance(msg, dict) else None,
                "error": {"code": -32600, "message": "invalid request"}}
    mid_, m, p = msg.get("id"), msg["method"], msg.get("params") or {}
    if "id" not in msg:
        return None
    ok = lambda r: {"jsonrpc": "2.0", "id": mid_, "result": r}
    if m == "initialize":
        v = p.get("protocolVersion")
        return ok({"protocolVersion": v if v in PROTOCOLS else PROTOCOLS[0], "capabilities": {"tools": {"listChanged": False}},
                   "serverInfo": {"name": "Market Desk", "title": "Market Desk", "version": VERSION}, "instructions": INSTRUCTIONS})
    if m == "ping":
        return ok({})
    if m == "tools/list":
        return ok({"tools": tool_list()})
    if m == "tools/call":
        r = call_tool(p.get("name"), p.get("arguments"))
        return ok(r) if r else {"jsonrpc": "2.0", "id": mid_, "error": {"code": -32602, "message": "unknown tool"}}
    if m in ("resources/list", "prompts/list"):
        return ok({m.split("/")[0]: []})
    return {"jsonrpc": "2.0", "id": mid_, "error": {"code": -32601, "message": "method not found"}}


# ---------------------------------------------------------------- sign-in (OAuth 2.1, one person, a passcode)
CALLBACKS = ("https://claude.ai/api/mcp/auth_callback", "https://claude.com/api/mcp/auth_callback")
ACCESS_TTL, REFRESH_TTL, CODE_TTL = 3600, 30 * 86400, 120
MAX_FAILS, LOCK_SECS = 5, 15 * 60
ALOCK = threading.Lock()
CODES = {}
FAILS = {"n": 0, "until": 0}


def conf():
    return read_json(os.path.join(conf_dir(), "config.json")) or {}


def auth_db():
    j = read_json(os.path.join(conf_dir(), "auth.json"))
    return j if isinstance(j, dict) else {}


def save_private(name, obj):
    d = conf_dir()
    os.makedirs(d, exist_ok=True)
    os.chmod(d, 0o700)
    p = os.path.join(d, name)
    tmp = p + ".tmp"
    fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        json.dump(obj, f, indent=1)
    os.replace(tmp, p)


def h(s):
    return hashlib.sha256(s.encode()).hexdigest()


def pass_hash(pw, salt, n):
    return hashlib.pbkdf2_hmac("sha256", pw.encode(), bytes.fromhex(salt), n).hex()


def check_pass(pw):
    c = conf()
    if not c.get("pass") or not pw:
        return False
    return hmac.compare_digest(pass_hash(pw, c["salt"], c["iter"]), c["pass"])


def redirect_ok(u, allowed):
    if u in allowed:
        return True
    p = urllib.parse.urlsplit(u)
    for a in allowed:  # loopback (Claude Code) matches on any port
        q = urllib.parse.urlsplit(a)
        if p.scheme == "http" and q.scheme == "http" and p.hostname in ("localhost", "127.0.0.1") \
                and p.hostname == q.hostname and p.path == q.path:
            return True
    return False


def allowed_redirect(u):
    if u in CALLBACKS:
        return True
    p = urllib.parse.urlsplit(u)
    return p.scheme == "http" and p.hostname in ("localhost", "127.0.0.1") and not p.query and not p.fragment


def issue(db, client, resource):
    at, rt = secrets.token_urlsafe(32), secrets.token_urlsafe(40)
    t = now_utc()
    db.setdefault("access", {})[h(at)] = {"client": client, "exp": t + ACCESS_TTL, "res": resource}
    db.setdefault("refresh", {})[h(rt)] = {"client": client, "exp": t + REFRESH_TTL, "res": resource}
    db["access"] = {k: v for k, v in db["access"].items() if v["exp"] > t}
    db["refresh"] = {k: v for k, v in db["refresh"].items() if v["exp"] > t}
    return {"access_token": at, "token_type": "Bearer", "expires_in": ACCESS_TTL, "refresh_token": rt, "scope": "market-desk"}


def token_ok(tok):
    if not tok:
        return False
    a = auth_db().get("access", {}).get(h(tok))
    return bool(a) and a["exp"] > now_utc()


def base_url(handler):
    c = conf().get("public_url")
    if c:
        return c.rstrip("/")
    return "http://%s" % (handler.headers.get("Host") or "127.0.0.1")


PAGE = """<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Market Desk</title><style>body{font:16px -apple-system,system-ui,sans-serif;background:#131722;color:#d1d4dc;display:flex;
justify-content:center;padding:40px 16px}main{max-width:380px;width:100%%}h1{font-size:20px}p{color:#9598a1;line-height:1.45}
input{width:100%%;box-sizing:border-box;padding:12px;font-size:16px;border-radius:8px;border:1px solid #363a45;background:#1e222d;color:#fff}
button{margin-top:12px;width:100%%;padding:12px;font-size:16px;border:0;border-radius:8px;background:#2962ff;color:#fff}
.e{color:#f23645}b{color:#fff}</style></head><body><main><h1>Connect Claude to Market Desk</h1>
<p><b>%(who)s</b> is asking to read your prices, zones, alerts, week plan and journal, and to change Watches when you ask.
After you approve, you'll go back to <b>%(host)s</b>.</p>%(err)s
<form method="post" action="/authorize">%(hidden)s<input type="password" name="passcode" placeholder="Your Market Desk passcode"
autocomplete="current-password" autofocus required><button type="submit">Approve</button></form></main></body></html>"""


class H(BaseHTTPRequestHandler):
    server_version = "MarketDeskConnector/" + VERSION
    protocol_version = "HTTP/1.1"
    timeout = 30      # seconds a connection may stay silent: a stalled or abandoned one never holds a thread for good

    def log_message(self, fmt_, *a):
        if os.environ.get("MDC_QUIET"):
            return
        sys.stderr.write("%s %s\n" % (time.strftime("%Y-%m-%d %H:%M:%S"), fmt_ % a))

    def out(self, code, body=b"", ctype="application/json", extra=None):
        b = body if isinstance(body, bytes) else json.dumps(body).encode()
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(b)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        for k, v in (extra or {}).items():
            self.send_header(k, v)
        self.end_headers()
        self.wfile.write(b)

    def body(self, limit=1 << 20):
        if len(self._b) > limit:
            raise ValueError("too large")
        return self._b

    def read_body(self):
        """Read the whole request body first, so an early answer (401, 404) never leaves bytes on a kept-alive connection."""
        n = int(self.headers.get("Content-Length") or 0)
        if n > 1 << 20:
            self.close_connection = True
            raise ValueError("too large")
        self._b = self.rfile.read(n) if n > 0 else b""

    def path_only(self):
        return urllib.parse.urlsplit(self.path).path.rstrip("/") or "/"

    def meta(self):
        b = base_url(self)
        return {"issuer": b, "authorization_endpoint": b + "/authorize", "token_endpoint": b + "/token",
                "registration_endpoint": b + "/register", "response_types_supported": ["code"],
                "grant_types_supported": ["authorization_code", "refresh_token"], "code_challenge_methods_supported": ["S256"],
                "token_endpoint_auth_methods_supported": ["none"], "scopes_supported": ["market-desk"]}

    def resource(self):
        b = base_url(self)
        return {"resource": b + "/mcp", "authorization_servers": [b], "scopes_supported": ["market-desk"],
                "bearer_methods_supported": ["header"], "resource_name": "Market Desk"}

    # -------- GET
    def do_GET(self):
        p = self.path_only()
        if p == "/.well-known/oauth-authorization-server" or p == "/.well-known/openid-configuration":
            return self.out(200, self.meta())
        if p.startswith("/.well-known/oauth-protected-resource"):
            return self.out(200, self.resource())
        if p == "/authorize":
            return self.authorize_page(dict(urllib.parse.parse_qsl(urllib.parse.urlsplit(self.path).query)))
        if p == "/mcp":
            return self.out(405, {"error": "use POST"}, extra={"Allow": "POST"})
        if p == "/":
            return self.out(200, b"Market Desk connector is running.\n", "text/plain; charset=utf-8")
        return self.out(404, {"error": "not found"})

    def do_DELETE(self):
        self.close_connection = True
        return self.out(405, {"error": "use POST"}, extra={"Allow": "POST"})

    # -------- POST
    def do_POST(self):
        p = self.path_only()
        try:
            self.read_body()
            if p == "/mcp":
                return self.mcp()
            if p == "/register":
                return self.register()
            if p == "/authorize":
                return self.authorize_post()
            if p == "/token":
                return self.token()
        except ValueError:
            return self.out(400, {"error": "invalid_request"})
        return self.out(404, {"error": "not found"})

    def unauthorized(self, bad):
        v = 'Bearer resource_metadata="%s/.well-known/oauth-protected-resource"' % base_url(self)
        if bad:
            v += ', error="invalid_token"'
        return self.out(401, {"error": "invalid_token" if bad else "unauthorized"}, extra={"WWW-Authenticate": v})

    def mcp(self):
        a = self.headers.get("Authorization") or ""
        tok = a[7:].strip() if a.lower().startswith("bearer ") else ""
        if not token_ok(tok):
            return self.unauthorized(bool(tok))
        try:
            msg = json.loads(self.body() or b"null")
        except ValueError:
            return self.out(400, {"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": "parse error"}})
        if isinstance(msg, list):
            res = [r for r in (rpc(m) for m in msg) if r]
            return self.out(200, res) if res else self.out(202)
        r = rpc(msg)
        return self.out(200, r) if r else self.out(202)

    def register(self):
        try:
            j = json.loads(self.body(64 * 1024) or b"{}")
        except ValueError:
            return self.out(400, {"error": "invalid_client_metadata"})
        ru = j.get("redirect_uris")
        if not isinstance(ru, list) or not ru or not all(isinstance(u, str) and allowed_redirect(u) for u in ru):
            return self.out(400, {"error": "invalid_redirect_uri",
                                  "error_description": "only Claude's own sign-in addresses are accepted"})
        cid = "mdc_" + secrets.token_urlsafe(16)
        with ALOCK:
            db = auth_db()
            cl = db.setdefault("clients", {})
            cl[cid] = {"redirect_uris": ru, "name": str(j.get("client_name") or "Claude")[:80], "at": now_utc()}
            if len(cl) > 50:
                for k in sorted(cl, key=lambda k: cl[k]["at"])[:-50]:
                    cl.pop(k)
            save_private("auth.json", db)
        return self.out(201, {"client_id": cid, "client_id_issued_at": int(now_utc()), "redirect_uris": ru,
                              "client_name": cl[cid]["name"], "token_endpoint_auth_method": "none",
                              "grant_types": ["authorization_code", "refresh_token"], "response_types": ["code"]})

    def check_authz(self, q):
        cl = auth_db().get("clients", {}).get(q.get("client_id", ""))
        if not cl:
            return None, "This sign-in link isn't from a Claude that has registered here. Start again from Claude."
        if not redirect_ok(q.get("redirect_uri", ""), cl["redirect_uris"]):
            return None, "The return address doesn't match. Start again from Claude."
        if q.get("response_type") != "code" or q.get("code_challenge_method") != "S256" or not q.get("code_challenge"):
            return None, "This sign-in request is missing its security check (PKCE). Start again from Claude."
        return cl, ""

    def authorize_page(self, q, err=""):
        cl, why = self.check_authz(q)
        if not cl:
            return self.out(400, ("<p>%s</p>" % html.escape(why)).encode(), "text/html; charset=utf-8")
        keep = ("response_type", "client_id", "redirect_uri", "code_challenge", "code_challenge_method", "state", "scope", "resource")
        hidden = "".join('<input type="hidden" name="%s" value="%s">' % (k, html.escape(q[k], quote=True)) for k in keep if k in q)
        host = urllib.parse.urlsplit(q["redirect_uri"]).hostname or "?"
        page = PAGE % {"who": html.escape(cl["name"]), "host": html.escape(host), "hidden": hidden,
                       "err": '<p class="e">%s</p>' % html.escape(err) if err else ""}
        # form-action must also allow Claude's return address: browsers apply it to the redirect that follows
        # the form, so 'self' alone stops the sign-in on this page after the passcode is accepted.
        ru = urllib.parse.urlsplit(q["redirect_uri"])
        back = "%s://%s" % (ru.scheme, ru.netloc)
        if ru.hostname in ("claude.ai", "claude.com"):
            back = "https://claude.ai https://claude.com"
        return self.out(200 if not err else 401, page.encode(), "text/html; charset=utf-8",
                        {"X-Frame-Options": "DENY", "Content-Security-Policy":
                         "default-src 'none'; style-src 'unsafe-inline'; form-action 'self' %s; frame-ancestors 'none'" % back})

    def authorize_post(self):
        q = dict(urllib.parse.parse_qsl(self.body(16 * 1024).decode("utf-8", "replace")))
        cl, why = self.check_authz(q)
        if not cl:
            return self.out(400, ("<p>%s</p>" % html.escape(why)).encode(), "text/html; charset=utf-8")
        with ALOCK:
            if FAILS["until"] > now_utc():
                return self.authorize_page(q, "Too many wrong passcodes. Try again in 15 minutes.")
            if not check_pass(q.get("passcode", "")):
                FAILS["n"] += 1
                if FAILS["n"] >= MAX_FAILS:
                    FAILS["n"], FAILS["until"] = 0, now_utc() + LOCK_SECS
                return self.authorize_page(q, "That passcode isn't right.")
            FAILS["n"] = 0
            code = secrets.token_urlsafe(32)
            CODES[h(code)] = {"client": q["client_id"], "redirect_uri": q["redirect_uri"], "challenge": q["code_challenge"],
                              "exp": now_utc() + CODE_TTL, "res": q.get("resource", "")}
        sep = "&" if urllib.parse.urlsplit(q["redirect_uri"]).query else "?"
        loc = q["redirect_uri"] + sep + urllib.parse.urlencode(
            dict([("code", code)] + ([("state", q["state"])] if "state" in q else []) + [("iss", base_url(self))]))
        return self.out(302, b"", "text/plain", {"Location": loc})

    def token(self):
        f = dict(urllib.parse.parse_qsl(self.body(16 * 1024).decode("utf-8", "replace")))
        bad = lambda e="invalid_grant": self.out(400, {"error": e})
        g = f.get("grant_type")
        with ALOCK:
            db = auth_db()
            if g == "authorization_code":
                c = CODES.pop(h(f.get("code", "")), None)
                if not c or c["exp"] < now_utc() or c["client"] != f.get("client_id") or c["redirect_uri"] != f.get("redirect_uri"):
                    return bad()
                v = f.get("code_verifier", "")
                calc = base64.urlsafe_b64encode(hashlib.sha256(v.encode()).digest()).rstrip(b"=").decode()
                if not v or not hmac.compare_digest(calc, c["challenge"]):
                    return bad()
                out = issue(db, c["client"], c["res"])
            elif g == "refresh_token":
                r = db.get("refresh", {}).pop(h(f.get("refresh_token", "")), None)
                if not r or r["exp"] < now_utc() or (f.get("client_id") and f["client_id"] != r["client"]):
                    save_private("auth.json", db)
                    return bad()
                out = issue(db, r["client"], r["res"])   # the old refresh token is used up (rotation)
            else:
                return bad("unsupported_grant_type")
            save_private("auth.json", db)
        return self.out(200, out)


# ---------------------------------------------------------------- command line
def setup():
    c = conf()
    print("Market Desk connector setup. Your answers stay on this Mac in %s." % conf_dir())
    found = (os.environ.get("MDC_PUBLIC_URL") or "").strip() or c.get("public_url", "")
    u = input("Public address of this connector (https://..., from Tailscale Funnel or your server)%s: "
              % (" [%s]" % found if found else "")).strip() or found
    if not u.startswith("https://"):
        sys.exit("The address must start with https://")
    while True:
        a = getpass.getpass("Choose a passcode for Claude's sign-in (at least 10 characters): ")
        if len(a) < 10:
            print("Too short."); continue
        if getpass.getpass("Type it again: ") != a:
            print("They don't match."); continue
        break
    salt = secrets.token_hex(16)
    save_private("config.json", {"public_url": u.rstrip("/"), "salt": salt, "iter": 300000, "pass": pass_hash(a, salt, 300000),
                                 "port": int(c.get("port") or 8766)})
    save_private("auth.json", {})
    print("Saved. In Claude Duet: Settings > Plugins > Add custom connector, name  Market Desk , address  %s/mcp" % u.rstrip("/"))


def main():
    a = sys.argv[1:]
    if "--setup" in a:
        return setup()
    if "--sign-out" in a:
        save_private("auth.json", {})
        return print("Every Claude session is signed out. Connect again with your passcode.")
    if "--pictures" in a:
        i = a.index("--pictures")
        what = a[i + 1] if len(a) > i + 1 else "status"
        if not CP or what not in ("status", "on", "off", "test"):
            sys.exit("Use  --pictures status, on, off or test  (chart_pictures.py must sit next to this file).")
        return CP.switch(sys.modules[__name__], what, a[i + 2] if len(a) > i + 2 else "")
    c = conf()
    if not c.get("pass"):
        sys.exit("Run  python3 market_desk_mcp.py --setup  first.")
    port = int(os.environ.get("MDC_PORT") or c.get("port") or 8766)
    srv = ThreadingHTTPServer(("127.0.0.1", port), H)
    print("Market Desk connector on http://127.0.0.1:%d  (public: %s/mcp)" % (port, c.get("public_url")), flush=True)
    srv.serve_forever()


if __name__ == "__main__":
    main()

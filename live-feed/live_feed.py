#!/usr/bin/env python3
"""SFP Journal live feed: cTrader Open API -> ~/TradingCharts/live/live.json (14 Dec 2026).

Connects to the cTrader Open API (JSON over WebSocket, port 5036) with your own app credentials,
subscribes to live prices for the journal's symbols and writes, in New York time:
  live.json        about every half second: bid, ask, and the running 1m, 5m and 15m candle per symbol
  live_bars.json   every minute: 1m candles for the last 3 days, and 5m and 15m candles back to where the
                   saved price files in ~/TradingCharts/data_live end (at least 2 and 3 days, at most 21 and
                   60 days), so the charts have no hole when cTrader hasn't exported for a while
  trades.json      every 5 minutes: your closed trades of the last 21 days from the account's deal history
                   (positions of one symbol and side that were open at the same time, a scale-in, are one trade).
                   Market Desk's server.py adds each new one to the Journal.
and keeps every candle it gets in ~/TradingCharts/history/forex.db (23 Dec 2026, T-54), for Replay. In the background, when
nothing else waits, it also fills that store back as far as cTrader holds (T-57): 1H, 4H and D up to 50 years, 15m up to 10,
5m up to 5 and 1m up to 2, and after a pause it fills the hole since the last candle kept. From then on the store only grows.
Same format the JournalExporter cBot wrote, so the journal reads either one.

Credentials stay on this Mac only, in ~/.sfp-openapi/credentials.json (readable by you only).
They are typed in once with:  python3 live_feed.py --setup
Standard Python only: nothing to install.
"""
import base64, calendar, getpass, json, os, random, re, socket, sqlite3, ssl, struct, sys, time, traceback
from datetime import datetime, timedelta, timezone

HOME = os.path.expanduser("~")
CRED_DIR = os.path.join(HOME, ".sfp-openapi")
CRED = os.path.join(CRED_DIR, "credentials.json")
OUT = os.path.join(HOME, "TradingCharts", "live")
DATA = os.path.join(HOME, "TradingCharts", "data_live")   # the saved price files (cBot export)
HIST = os.path.join(HOME, "TradingCharts", "history", "forex.db")   # the candle store (T-54, marketdata/candle_store.py reads it)
LOG = os.path.join(OUT, "live_feed.log")
PORT = 5036
HOSTS = {True: "live.ctraderapi.com", False: "demo.ctraderapi.com"}

# journal name = cTrader symbol (same as the JournalExporter cBot); file code as in data_live
SYMBOLS = {"EURUSD": "EURUSD", "GBPUSD": "GBPUSD", "USDJPY": "USDJPY", "AUDUSD": "AUDUSD", "USDCHF": "USDCHF",
           "NZDUSD": "NZDUSD", "USDCAD": "USDCAD", "XAUUSD": "XAUUSD", "USOIL": "SpotCrude", "US100": "NAS100",
           "US500": "US500", "US30": "US30", "DXY": "USDX"}
CODE = {"US100": "NQ", "US500": "ES", "US30": "YM", "XAUUSD": "GC", "USOIL": "CL"}

PT = dict(HEARTBEAT=51, ERROR=50, APP_AUTH=2100, APP_AUTH_RES=2101, ACC_AUTH=2102, ACC_AUTH_RES=2103,
          SYMBOLS=2114, SYMBOLS_RES=2115, SYMBOL_BY_ID=2116, SYMBOL_BY_ID_RES=2117, SUB_SPOTS=2127,
          SUB_SPOTS_RES=2128, SPOT=2131, TRENDBARS=2137, TRENDBARS_RES=2138, OA_ERROR=2142,
          TOKEN_INVALIDATED=2147, CLIENT_DISCONNECT=2148, ACCOUNTS=2149, ACCOUNTS_RES=2150,
          ACCOUNT_DISCONNECT=2164, REFRESH=2173, REFRESH_RES=2174, ASSETS=2112, ASSETS_RES=2113,
          TRADER=2121, TRADER_RES=2122, DEALS=2133, DEALS_RES=2134)
M1, M5, M15 = 1, 5, 7                # ProtoOATrendbarPeriod
H1, H4, D1 = 9, 10, 12               # T-57: kept in the candle store only (live_bars.json stays 1m, 5m, 15m)
STEP = {M1: 60, M5: 300, M15: 900, H1: 3600, H4: 14400, D1: 86400}
KEY = {M1: "m1", M5: "m5", M15: "m15", H1: "h1", H4: "h4", D1: "d1"}
LIVE_KEYS = ("m1", "m5", "m15")
WRITE_EVERY = 0.5                    # seconds between live.json writes (only when something changed)
BARS_EVERY = 60                      # seconds between live_bars.json refreshes from the server (last 24 hours)
DEEP_EVERY = 1800                    # seconds between refreshes of the whole window held (and once on connect)
# 18 Dec 2026 (T-39): how far back live_bars.json reaches. The price CSVs only move when the cBot exports, so when
# cTrader was closed for a few days the charts jumped from the last export straight to the last 24 hours.
# Each timeframe reaches back to the end of its saved file (one hour of overlap), never less than MIN, never more
# than KEEP. With no saved file it holds MIN (KEEP if the data folder itself is missing).
KEEP = {"m1": 3 * 86400, "m5": 21 * 86400, "m15": 60 * 86400}
MIN = {"m1": 3 * 86400, "m5": 2 * 86400, "m15": 3 * 86400}
FILE_TF = {"m1": "1m", "m5": "5m", "m15": "15m"}
# cTrader limits the time span of one trendbar request by period (M1 to M5: 3.5 days), so long spans are split.
CHUNK = {M1: 3 * 86400, M5: 3 * 86400, M15: 28 * 86400, H1: 120 * 86400, H4: 365 * 86400, D1: 365 * 86400}
# 23 Dec 2026 (T-54): the candle store. How far back the background fill reaches, one request at a time when nothing else waits.
# T-57 (Tarun: "atleast like 50 years of data for all of them whenever possible, accross all the timeframes"): each timeframe goes
# back as far as cTrader holds, up to these (1m and 5m are capped for disk: about 25 MB and 12 MB a symbol).
YEAR = 365 * 86400
BACK = {"m1": 2 * YEAR, "m5": 5 * YEAR, "m15": 10 * YEAR, "h1": 50 * YEAR, "h4": 50 * YEAR, "d1": 50 * YEAR}
BACK_ORDER = ("d1", "h4", "h1", "m15", "m1", "m5")    # the long, cheap ones first
BACK_PACE = 0.5                      # seconds between fill requests (cTrader allows 5 history requests a second)
BACK_EMPTY = 10 * 86400              # this much time with no candles at all = cTrader holds nothing older
# 18 Dec 2026 (T-40): closed trades for the Journal, read from the account's deal history.
DEALS_EVERY = 300                    # seconds between reads (and once on connect)
DEALS_BACK = 21 * 86400              # how far back each read reaches
DEALS_CHUNK = 7 * 86400              # one request per week of that window
BUY = (1, "BUY")                     # ProtoOATradeSide BUY (the JSON API sends enum numbers; names accepted too)
FILLED = (2, 3, "FILLED", "PARTIALLY_FILLED")
TEST = {}                            # --test-host / --test-port / --insecure for the fake server


def log(*a):
    line = datetime.now().strftime("%Y-%m-%d %H:%M:%S ") + " ".join(str(x) for x in a)
    print(line, flush=True)


# ---------------------------------------------------------------- New York time (no extra packages)
def _nth_sunday(y, m, n):
    d = datetime(y, m, 1)
    d += timedelta(days=(6 - d.weekday()) % 7)
    return d + timedelta(weeks=n - 1)


def ny(ts):
    """UTC seconds -> New York wall-clock datetime (US DST: 2nd Sunday Mar 07:00 UTC .. 1st Sunday Nov 06:00 UTC)."""
    u = datetime.fromtimestamp(ts, timezone.utc).replace(tzinfo=None)
    start = _nth_sunday(u.year, 3, 2) + timedelta(hours=7)
    end = _nth_sunday(u.year, 11, 1) + timedelta(hours=6)
    return u - timedelta(hours=4 if start <= u < end else 5)


def nys(ts, sec=False):
    return ny(ts).strftime("%Y-%m-%d %H:%M:%S" if sec else "%Y-%m-%d %H:%M")


def utc_of_ny(d):
    """New York wall-clock datetime -> UTC seconds (inverse of ny)."""
    base = calendar.timegm(d.timetuple())
    for h in (5, 4):
        if ny(base + h * 3600) == d: return base + h * 3600
    return base + 5 * 3600


def file_end(path):
    """UTC seconds of the last candle in a saved price file (time_et column, New York time), or None."""
    try:
        with open(path, "rb") as f:
            f.seek(0, 2)
            f.seek(max(0, f.tell() - 4096))
            lines = f.read().decode("utf-8", errors="replace").splitlines()
    except OSError:
        return None
    for line in reversed(lines):
        m = re.match(r"\s*(\d{4})-(\d\d)-(\d\d)[ T](\d\d):(\d\d)", line)
        if m: return utc_of_ny(datetime(*map(int, m.groups())))
    return None


def reach(code, key, now):
    """Oldest candle time live_bars.json holds for this symbol and timeframe (see KEEP)."""
    end = file_end(os.path.join(DATA, "%s_%s_ET.csv" % (code, FILE_TF[key])))
    if end is None:
        back = MIN[key] if os.path.isdir(DATA) else KEEP[key]
    else:
        back = min(KEEP[key], max(MIN[key], now - end + 3600))
    return now - back


# ---------------------------------------------------------------- tiny WebSocket client (TLS, text frames)
class WS:
    def __init__(self, host, port):
        ctx = ssl.create_default_context()
        if TEST.get("insecure"):
            ctx.check_hostname = False
            ctx.verify_mode = ssl.CERT_NONE
        raw = socket.create_connection((host, port), timeout=15)
        self.s = ctx.wrap_socket(raw, server_hostname=host)
        key = base64.b64encode(os.urandom(16)).decode()
        self.s.sendall(("GET / HTTP/1.1\r\nHost: %s:%d\r\nUpgrade: websocket\r\nConnection: Upgrade\r\n"
                        "Sec-WebSocket-Key: %s\r\nSec-WebSocket-Version: 13\r\n\r\n" % (host, port, key)).encode())
        head = b""
        while b"\r\n\r\n" not in head:
            c = self.s.recv(4096)
            if not c: raise ConnectionError("closed during handshake")
            head += c
        head, self.buf = head.split(b"\r\n\r\n", 1)
        if b" 101 " not in head.split(b"\r\n")[0]:
            raise ConnectionError("handshake refused: " + head.split(b"\r\n")[0].decode(errors="replace"))
        self.s.settimeout(0.2)
        self.parts = []

    def send(self, text):
        data = text.encode()
        n = len(data)
        hdr = bytes([0x81])
        hdr += bytes([0x80 | n]) if n < 126 else (bytes([0x80 | 126]) + struct.pack(">H", n) if n < 65536
                                                   else bytes([0x80 | 127]) + struct.pack(">Q", n))
        mask = os.urandom(4)
        self.s.sendall(hdr + mask + bytes(b ^ mask[i % 4] for i, b in enumerate(data)))

    def _ctrl(self, op, payload):
        mask = os.urandom(4)
        self.s.sendall(bytes([0x80 | op, 0x80 | len(payload)]) + mask + bytes(b ^ mask[i % 4] for i, b in enumerate(payload)))

    def _frame(self):
        b = self.buf
        if len(b) < 2: return None
        op, n, i = b[0] & 15, b[1] & 127, 2
        if n == 126:
            if len(b) < 4: return None
            n, i = struct.unpack(">H", b[2:4])[0], 4
        elif n == 127:
            if len(b) < 10: return None
            n, i = struct.unpack(">Q", b[2:10])[0], 10
        if b[1] & 128: i += 4                  # servers don't mask, but be safe
        if len(b) < i + n: return None
        self.buf = b[i + n:]
        return b[0] & 128, op, b[i:i + n]

    def recv(self):
        """One text message, or None if nothing arrived within 0.2 s."""
        while True:
            f = self._frame()
            if f:
                fin, op, data = f
                if op == 9: self._ctrl(10, data); continue          # ping -> pong
                if op == 10: continue
                if op == 8: raise ConnectionError("server closed the connection")
                self.parts.append(data)
                if fin:
                    msg = b"".join(self.parts); self.parts = []
                    return msg.decode("utf-8", errors="replace")
                continue
            try:
                c = self.s.recv(65536)
            except (socket.timeout, ssl.SSLWantReadError):
                return None
            if not c: raise ConnectionError("connection lost")
            self.buf += c

    def close(self):
        try: self.s.close()
        except Exception: pass


# ---------------------------------------------------------------- credentials
def load_cred():
    with open(CRED) as f:
        return json.load(f)


def save_cred(c):
    os.makedirs(CRED_DIR, exist_ok=True)
    os.chmod(CRED_DIR, 0o700)
    tmp = CRED + ".tmp"
    fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w") as f:
        json.dump(c, f, indent=1)
    os.replace(tmp, CRED)
    os.chmod(CRED, 0o600)


def swap(path, text):
    tmp = path + ".tmp"
    with open(tmp, "w") as f:
        f.write(text)
    os.replace(tmp, path)


def merge(old, rows, keep_from):
    """Candles from the server merged into the ones held, by open time, oldest first, none before keep_from.
    The server's candle replaces a held one, except the newest held candle (the running one), where the
    high, low and close the ticks already saw are kept. Held candles the answer doesn't cover stay."""
    m = {r[0]: r for r in old}
    last = old[-1][0] if old else None
    for r in sorted(rows):
        o = m.get(r[0])
        if o is not None and r[0] == last:
            r = [r[0], r[1], max(r[2], o[2]), min(r[3], o[3]), o[4]]
        m[r[0]] = r
    return [m[k] for k in sorted(m) if k >= keep_from]


# ---------------------------------------------------------------- candle store (T-54)
class Store:
    """~/TradingCharts/history/forex.db, the same SQLite layout as marketdata/candle_store.py (which the server reads it with):
    candles(sym, tf, t, o, h, l, c) with t in UTC seconds and prices in 1/100000 as cTrader sends them; meta(sym, tf, k, v)."""
    def __init__(self, path):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        self.db = sqlite3.connect(path, timeout=10)
        self.db.execute("PRAGMA journal_mode=WAL")
        self.db.execute("PRAGMA synchronous=NORMAL")
        self.db.executescript(
            "CREATE TABLE IF NOT EXISTS candles (sym TEXT NOT NULL, tf TEXT NOT NULL, t INTEGER NOT NULL,"
            " o NUMERIC, h NUMERIC, l NUMERIC, c NUMERIC, PRIMARY KEY (sym, tf, t)) WITHOUT ROWID;"
            "CREATE TABLE IF NOT EXISTS meta (sym TEXT NOT NULL, tf TEXT NOT NULL, k TEXT NOT NULL, v, PRIMARY KEY (sym, tf, k)) WITHOUT ROWID;")
        self.ends = {}                # (sym, tf) -> [oldest t, newest t] held

    def span(self, sym, tf):
        if (sym, tf) not in self.ends:
            r = self.db.execute("SELECT MIN(t), MAX(t) FROM candles WHERE sym=? AND tf=?", (sym, tf)).fetchone()
            self.ends[(sym, tf)] = [r[0], r[1]] if r and r[0] is not None else [None, None]
        return self.ends[(sym, tf)]

    def put(self, sym, tf, rows, all_rows=False):
        """Rows [[utc s, o, h, l, c], ...] (whole numbers). Unless all_rows, only candles outside what is held, and the
        newest held one (it may have been the running candle), are written: the every-minute refresh writes a few rows."""
        e = self.span(sym, tf)
        if not all_rows and e[0] is not None:
            rows = [r for r in rows if r[0] >= e[1] or r[0] < e[0]]
        if not rows: return 0
        with self.db:
            self.db.executemany("INSERT OR REPLACE INTO candles VALUES (?,?,?,?,?,?,?)", [(sym, tf) + tuple(r) for r in rows])
        lo, hi = min(r[0] for r in rows), max(r[0] for r in rows)
        e[0] = lo if e[0] is None else min(e[0], lo)
        e[1] = hi if e[1] is None else max(e[1], hi)
        return len(rows)

    def get(self, sym, tf, k, default=None):
        r = self.db.execute("SELECT v FROM meta WHERE sym=? AND tf=? AND k=?", (sym, tf, k)).fetchone()
        return r[0] if r else default

    def set(self, sym, tf, k, v):
        with self.db:
            self.db.execute("INSERT OR REPLACE INTO meta VALUES (?,?,?,?)", (sym, tf, k, v))


def open_store():
    try:
        return Store(HIST)
    except Exception as e:
        log("Candle store not opened (%s): Replay history isn't kept this time" % e)
        return None


# ---------------------------------------------------------------- closed trades from deals (T-40)
def _i(v, d=0):
    try: return int(v)
    except (TypeError, ValueError): return d


def _wavg(pairs):
    w = sum(v for _, v in pairs)
    return sum(p * v for p, v in pairs) / w if w else None


def closed_trades(deals, names, digits=None):
    """cTrader deals -> closed trades, oldest first.
    A position is closed when its closing deals' closed volume reaches the volume its opening deals filled.
    Positions of one symbol and side that were open at the same time (a scale-in) make one trade; a trade is
    listed only once every position in it is closed. Positions whose opening deal is older than the deals read
    are left out, since their entry time isn't known. Money is in the account currency."""
    digits = digits or {}
    pos = {}
    for d in deals:
        if d.get("dealStatus", 2) not in FILLED or not d.get("positionId"): continue
        P = pos.setdefault(_i(d["positionId"]), {"open": [], "close": []})
        (P["close"] if d.get("closePositionDetail") else P["open"]).append(d)
    one = []
    for pid, P in pos.items():
        if not P["open"]: continue
        ov = sum(_i(d.get("filledVolume") or d.get("volume")) for d in P["open"])
        cv = sum(_i(d["closePositionDetail"].get("closedVolume")) for d in P["close"])
        o = min(P["open"], key=lambda d: _i(d.get("executionTimestamp") or d.get("createTimestamp")))
        sid = _i(o.get("symbolId"))
        t_open = min(_i(d.get("executionTimestamp") or d.get("createTimestamp")) for d in P["open"]) / 1000
        done = ov > 0 and cv >= ov
        x = {"pid": pid, "sym": names.get(sid, "symbol %d" % sid), "sid": sid,
             "side": "long" if o.get("tradeSide") in BUY else "short", "t_open": t_open, "done": done,
             "t_close": max(_i(d.get("executionTimestamp") or d.get("createTimestamp")) for d in P["close"]) / 1000
             if done else float("inf"),
             "entry": [(float(d.get("executionPrice") or 0), _i(d.get("filledVolume") or d.get("volume"))) for d in P["open"]],
             "exit": [(float(d.get("executionPrice") or 0), _i(d["closePositionDetail"].get("closedVolume"))) for d in P["close"]],
             "vol": ov, "gross": 0.0, "swap": 0.0, "commission": 0.0}
        for d in P["open"] + P["close"]:
            c = d.get("closePositionDetail") or {}
            md = 10 ** _i(d.get("moneyDigits") or c.get("moneyDigits"), 2)
            x["gross"] += _i(c.get("grossProfit")) / md
            x["swap"] += _i(c.get("swap")) / md
            x["commission"] += (_i(d["commission"]) if d.get("commission") is not None else _i(c.get("commission"))) / md
            x["commission"] += _i(c.get("pnlConversionFee")) / md
        one.append(x)
    groups = []
    for x in sorted(one, key=lambda x: (x["t_open"], x["pid"])):
        g = next((g for g in groups if g["sym"] == x["sym"] and g["side"] == x["side"]
                  and g["t_open"] <= x["t_open"] < g["t_close"]), None)
        if g is None: groups.append(dict(x, members=[x])); continue
        g["members"].append(x); g["t_close"] = max(g["t_close"], x["t_close"])
    out = []
    for g in groups:
        M = g["members"]
        if not all(m["done"] for m in M): continue
        dg = digits.get(g["sid"], 5)
        r = lambda v: None if v is None else round(v, dg)
        out.append({"id": "ct-%d" % min(m["pid"] for m in M), "positions": sorted(m["pid"] for m in M),
                    "sym": g["sym"], "side": g["side"], "open": nys(g["t_open"]), "close": nys(g["t_close"]),
                    "entry": r(_wavg([e for m in M for e in m["entry"]])), "exit": r(_wavg([e for m in M for e in m["exit"]])),
                    "volume": round(sum(m["vol"] for m in M) / 100, 2),
                    "gross": round(sum(m["gross"] for m in M), 2), "swap": round(sum(m["swap"] for m in M), 2),
                    "commission": round(sum(m["commission"] for m in M), 2),
                    "net": round(sum(m["gross"] + m["swap"] + m["commission"] for m in M), 2)})
    return out


# ---------------------------------------------------------------- one connection session
class Feed:
    def __init__(self, cred):
        self.c = cred
        self.n = 0
        self.ws = None
        self.sym = {}          # symbolId -> {name, code, digits, bid, ask, m5:[...], m15:[...]}
        self.dirty = False
        self.last_write = 0
        self.last_bars = 0
        self.last_deep = 0
        self.queue = []        # trendbar requests waiting (rate limit 5/s for history)
        self.last_req = 0
        self.last_q = 0        # last request from the queue (the store's fill requests don't hold up live_bars.json)
        self.names = {}        # symbolId -> journal name (cTrader name for symbols the journal doesn't list)
        self.ccy = None        # account currency, e.g. USD or INR
        self.deals = {}        # dealId -> deal, for the read under way
        self.deal_wait = {}    # clientMsgId -> (from ms, to ms) of deal requests not answered yet
        self.deal_fail = False
        self.last_deals = 0
        self.store = None            # T-54: every candle is kept here too (opened on connect)
        self.back_wait = {}          # clientMsgId -> (symbolId, key, from s, to s) of the fill request under way
        self.back_empty = {}         # (code, key) -> seconds of time answered with no candles in a row
        self.back_done = set()       # (code, key) filled back as far as asked (or as cTrader has)
        self.back_last = 0

    def send(self, pt, payload=None, mid=None):
        self.n += 1
        m = {"clientMsgId": mid or ("m%d" % self.n), "payloadType": pt}
        if payload is not None: m["payload"] = payload
        self.ws.send(json.dumps(m))

    def wait(self, want, timeout=20):
        """Wait for a response type (other messages are handled normally meanwhile)."""
        end = time.time() + timeout
        while time.time() < end:
            t = self.ws.recv()
            if t is None: continue
            m = json.loads(t)
            pt, p = m.get("payloadType"), m.get("payload") or {}
            if pt in (PT["OA_ERROR"], PT["ERROR"]):
                raise RuntimeError("%s: %s" % (p.get("errorCode"), p.get("description", "")))
            if pt == want: return p
            self.handle(pt, p, m.get("clientMsgId"))
        raise TimeoutError("no answer from cTrader (waiting for %d)" % want)

    def connect(self):
        host = TEST.get("host") or HOSTS[bool(self.c.get("isLive"))]
        self.ws = WS(host, TEST.get("port") or PORT)
        self.send(PT["APP_AUTH"], {"clientId": self.c["clientId"], "clientSecret": self.c["clientSecret"]})
        self.wait(PT["APP_AUTH_RES"])
        if not self.c.get("ctidTraderAccountId"): self.find_account()
        try:
            self.send(PT["ACC_AUTH"], {"ctidTraderAccountId": self.c["ctidTraderAccountId"], "accessToken": self.c["accessToken"]})
            self.wait(PT["ACC_AUTH_RES"])
        except RuntimeError as e:
            if "TOKEN" not in str(e).upper() and "ACCESS" not in str(e).upper(): raise
            log("Access token refused (%s): refreshing it" % e)
            self.refresh()
            self.send(PT["ACC_AUTH"], {"ctidTraderAccountId": self.c["ctidTraderAccountId"], "accessToken": self.c["accessToken"]})
            self.wait(PT["ACC_AUTH_RES"])
        log("Connected to %s, account %s" % (host, self.c.get("accountNumber")))
        if self.store is None: self.store = open_store()
        self.currency()
        self.symbols()

    def find_account(self):
        self.send(PT["ACCOUNTS"], {"accessToken": self.c["accessToken"]})
        p = self.wait(PT["ACCOUNTS_RES"])
        accs = p.get("ctidTraderAccount") or []
        want = str(self.c.get("accountNumber", "")).strip()
        for a in accs:
            if str(a.get("traderLogin")) == want:
                self.c["ctidTraderAccountId"] = a["ctidTraderAccountId"]
                self.c["isLive"] = bool(a.get("isLive"))
                save_cred(self.c)
                if self.c["isLive"] and not TEST:          # live account: reconnect to the live host
                    raise ConnectionResetError("account is live: switching host")
                return
        raise RuntimeError("account %s is not on this access token. Accounts found: %s"
                           % (want, ", ".join("%s (%s)" % (a.get("traderLogin"), "live" if a.get("isLive") else "demo") for a in accs) or "none"))

    def refresh(self):
        if not self.c.get("refreshToken"): raise RuntimeError("access token expired and no refresh token saved: run the setup again")
        self.send(PT["REFRESH"], {"refreshToken": self.c["refreshToken"]})
        p = self.wait(PT["REFRESH_RES"])
        self.c["accessToken"], self.c["refreshToken"] = p["accessToken"], p.get("refreshToken", self.c["refreshToken"])
        self.c["expiresAt"] = int(time.time() + int(p.get("expiresIn", 0)))
        save_cred(self.c)
        log("Access token refreshed (good for %d days)" % (int(p.get("expiresIn", 0)) // 86400))

    def symbols(self):
        acc = self.c["ctidTraderAccountId"]
        self.send(PT["SYMBOLS"], {"ctidTraderAccountId": acc, "includeArchivedSymbols": False})
        lst = self.wait(PT["SYMBOLS_RES"]).get("symbol") or []
        by = {s.get("symbolName", "").upper(): s for s in lst}
        back = {ct.upper(): name for name, ct in SYMBOLS.items()}
        self.names = {int(s["symbolId"]): back.get(s.get("symbolName", "").upper(), s.get("symbolName", ""))
                      for s in lst if s.get("symbolId") is not None}
        self.sym = {}
        for name, ct in SYMBOLS.items():
            s = by.get(ct.upper())
            if not s:
                hint = [k for k in by if k.startswith(ct.upper()[:3])][:8]
                log("Symbol for %s not found ('%s'). Similar: %s" % (name, ct, ", ".join(hint)))
                continue
            self.sym[int(s["symbolId"])] = {"name": name, "code": CODE.get(name, name), "digits": 5,
                                            "bid": None, "ask": None, "t": 0, "m1": [], "m5": [], "m15": [], "from": {}}
        ids = list(self.sym)
        if not ids: raise RuntimeError("none of the journal symbols were found on this account")
        try:
            self.send(PT["SYMBOL_BY_ID"], {"ctidTraderAccountId": acc, "symbolId": ids})
            for s in self.wait(PT["SYMBOL_BY_ID_RES"]).get("symbol") or []:
                if int(s["symbolId"]) in self.sym and s.get("digits") is not None:
                    self.sym[int(s["symbolId"])]["digits"] = int(s["digits"])
        except Exception as e:
            log("Symbol digits not read (%s): using 5" % e)
        if self.store:
            try:
                for s in self.sym.values(): self.store.set(s["code"], "", "digits", s["digits"])
            except Exception as e:
                log("Candle store: %s" % e)
        self.send(PT["SUB_SPOTS"], {"ctidTraderAccountId": acc, "symbolId": ids, "subscribeToSpotTimestamp": True})
        self.wait(PT["SUB_SPOTS_RES"])
        log("Live prices on for %d symbols: %s" % (len(ids), ", ".join(v["code"] for v in self.sym.values())))
        self.ask_bars(deep=True)

    def currency(self):
        """The account's deposit currency (for the trades' money), or None if cTrader doesn't say."""
        try:
            acc = self.c["ctidTraderAccountId"]
            self.send(PT["TRADER"], {"ctidTraderAccountId": acc})
            aid = (self.wait(PT["TRADER_RES"]).get("trader") or {}).get("depositAssetId")
            self.send(PT["ASSETS"], {"ctidTraderAccountId": acc})
            for a in self.wait(PT["ASSETS_RES"]).get("asset") or []:
                if aid is not None and _i(a.get("assetId"), -1) == _i(aid, -2):
                    self.ccy = a.get("name") or a.get("displayName")
        except Exception as e:
            log("Account currency not read (%s)" % e)

    def ask_deals(self):
        """Read the deal history of the last DEALS_BACK seconds, one request per DEALS_CHUNK."""
        now = int(time.time() * 1000)
        self.deals, self.deal_wait, self.deal_fail = {}, {}, False
        to = now + 60000
        frm = to - DEALS_BACK * 1000
        while to > frm:
            a = max(frm, to - DEALS_CHUNK * 1000)
            self.ask_deal_span(a, to)
            to = a
        self.last_deals = time.time()

    def ask_deal_span(self, a, b):
        self.n += 1
        mid = "deals%d" % self.n
        self.deal_wait[mid] = (a, b)
        self.send(PT["DEALS"], {"ctidTraderAccountId": self.c["ctidTraderAccountId"], "fromTimestamp": a, "toTimestamp": b}, mid)

    def got_deals(self, p, mid):
        span = self.deal_wait.pop(mid, None)
        got = p.get("deal") or []
        for d in got:
            if d.get("dealId") is not None: self.deals[_i(d["dealId"])] = d
        if p.get("hasMore") and span and got:            # the answer was cut: ask for the part not returned
            ts = [_i(d.get("executionTimestamp") or d.get("createTimestamp")) for d in got]
            lo, hi = min(ts), max(ts)
            if span[0] < lo < span[1]: self.ask_deal_span(span[0], lo)
            elif span[0] < hi < span[1]: self.ask_deal_span(hi, span[1])
        if not self.deal_wait and not self.deal_fail:
            self.write_trades()

    def write_trades(self):
        digits = {sid: s["digits"] for sid, s in self.sym.items()}
        trades = closed_trades(list(self.deals.values()), self.names, digits)
        out = {"_utc": int(time.time() * 1000), "_t": nys(time.time(), True), "_src": "openapi",
               "ccy": self.ccy, "days": DEALS_BACK // 86400, "trades": trades}
        swap(os.path.join(OUT, "trades.json"), json.dumps(out, separators=(",", ":")) + "\n")

    def ask_bars(self, deep=False):
        """Queue trendbar requests: the last 24 hours, or with deep=True everything back to reach() (where the
        saved file ends), split into spans cTrader accepts. Answers are merged into what is held (see merge)."""
        t = time.time()
        now = int(t * 1000)
        for sid, s in self.sym.items():
            for per in (M1, M5, M15):
                s["from"][KEY[per]] = reach(s["code"], KEY[per], t)
                span = int((t - s["from"][KEY[per]]) * 1000) if deep else 86400000
                if deep and self.store:                 # T-54: after a pause, also the hole since the newest candle kept
                    newest = self.store.span(s["code"], KEY[per])[1]
                    if newest is not None and t - BACK[KEY[per]] < newest < t - span / 1000:
                        span = int((t - newest + STEP[per]) * 1000)
                to, frm = now + 60000, now - span
                while to > frm:
                    a = max(frm, to - CHUNK[per] * 1000)
                    self.queue.append({"ctidTraderAccountId": self.c["ctidTraderAccountId"], "symbolId": sid,
                                       "period": per, "fromTimestamp": a, "toTimestamp": to})
                    to = a
        if deep and self.store:                         # T-57: 1H, 4H and D, for the store only: from the newest kept to now
            for sid, s in self.sym.items():
                for per in (H1, H4, D1):
                    newest = self.store.span(s["code"], KEY[per])[1]
                    to, frm = now + 60000, (newest - STEP[per]) * 1000 if newest is not None else now - CHUNK[per] * 1000
                    while to > frm:
                        a = max(frm, to - CHUNK[per] * 1000)
                        self.queue.append({"ctidTraderAccountId": self.c["ctidTraderAccountId"], "symbolId": sid,
                                           "period": per, "fromTimestamp": a, "toTimestamp": to})
                        to = a
        self.last_bars = time.time()
        if deep: self.last_deep = self.last_bars

    # ---------------- the candle store's background fill (T-54)
    def next_back(self):
        """Asks for the next span the store lacks: per timeframe (BACK_ORDER) and symbol, 3 days (1m, 5m) or 28 days (15m)
        older than the oldest candle kept, until BACK is reached or cTrader has nothing older. Returns False when all is done."""
        now = time.time()
        for key in BACK_ORDER:
            per = {v: k for k, v in KEY.items()}[key]
            for sid, s in self.sym.items():
                code = s["code"]
                if (code, key) in self.back_done: continue
                if self.store.get(code, key, "floor") is not None:
                    self.back_done.add((code, key)); continue
                oldest = self.store.span(code, key)[0]
                b = self.store.get(code, key, "back") or oldest
                if b is None: continue           # nothing kept yet: the first refresh comes first
                b = min(int(b), oldest if oldest is not None else int(b))
                target = now - BACK[key]
                if b <= target:
                    self.store.set(code, key, "done", 1)
                    self.back_done.add((code, key)); continue
                a = int(max(target, b - CHUNK[per]))
                self.n += 1
                mid = "back%d" % self.n
                self.back_wait[mid] = (sid, key, a, b)
                self.send(PT["TRENDBARS"], {"ctidTraderAccountId": self.c["ctidTraderAccountId"], "symbolId": sid, "period": per,
                                            "fromTimestamp": a * 1000, "toTimestamp": b * 1000}, mid)
                self.back_last = self.last_req = time.time()
                return True
        return False

    def got_back(self, s, key, span, whole):
        code, a, b = s["code"], span[2], span[3]
        self.store.set(code, key, "back", a)
        if whole:
            self.back_empty[(code, key)] = 0
            return
        self.back_empty[(code, key)] = self.back_empty.get((code, key), 0) + (b - a)
        if self.back_empty[(code, key)] >= BACK_EMPTY:  # nothing for 10 days: cTrader holds nothing older
            self.store.set(code, key, "floor", a)
            self.store.set(code, key, "done", 1)
            self.back_done.add((code, key))
            log("Candle store: %s %s goes back to %s" % (code, key, nys(self.store.span(code, key)[0] or b)))

    def handle(self, pt, p, mid=None):
        if pt == PT["DEALS_RES"]:
            self.got_deals(p, mid)
        elif pt in (PT["OA_ERROR"], PT["ERROR"]) and mid in self.deal_wait:
            self.deal_wait.pop(mid, None); self.deal_fail = True
            log("Trades not read this time:", p.get("errorCode"), p.get("description", ""))
        elif pt == PT["SPOT"]:
            s = self.sym.get(int(p.get("symbolId", -1)))
            if not s: return
            if p.get("bid") is not None: s["bid"] = int(p["bid"]) / 1e5
            if p.get("ask") is not None: s["ask"] = int(p["ask"]) / 1e5
            ts = int(p["timestamp"]) / 1000 if p.get("timestamp") else time.time()
            s["t"] = ts
            if p.get("bid") is not None: self.tick(s, s["bid"], ts)
            self.dirty = True
        elif pt in (PT["OA_ERROR"], PT["ERROR"]) and mid in self.back_wait:
            sid, key, a, b = self.back_wait.pop(mid)
            s = self.sym.get(sid)
            if s: self.back_done.add((s["code"], key))
            log("Candle store: cTrader gave no %s candles for %s before %s (%s %s)" % (key, s and s["code"], nys(b),
                p.get("errorCode"), p.get("description", "")))
        elif pt == PT["TRENDBARS_RES"]:
            s = self.sym.get(int(p.get("symbolId", -1)))
            per = int(p.get("period", 0))
            if not s or per not in STEP: return
            rows, whole = [], []
            for b in p.get("trendbar") or []:
                lo = int(b.get("low", 0))
                t = int(b["utcTimestampInMinutes"]) * 60
                o, h, c = lo + int(b.get("deltaOpen", 0)), lo + int(b.get("deltaHigh", 0)), lo + int(b.get("deltaClose", 0))
                rows.append([t, o / 1e5, h / 1e5, lo / 1e5, c / 1e5])
                whole.append([t, o, h, lo, c])
            key = KEY[per]
            back = self.back_wait.pop(mid, None) if mid else None
            if self.store:
                try:
                    self.store.put(s["code"], key, whole, all_rows=back is not None)
                    if back: self.got_back(s, key, back, whole)
                except Exception as e:
                    log("Candle store: %s" % e)
            if back or key not in LIVE_KEYS: return   # older than live_bars.json holds, or 1H, 4H, D: only for the store
            s[key] = merge(s[key], rows, s["from"].get(key, time.time() - KEEP[key]))
            self.dirty = True
        elif pt == PT["HEARTBEAT"]:
            pass
        elif pt in (PT["TOKEN_INVALIDATED"], PT["CLIENT_DISCONNECT"], PT["ACCOUNT_DISCONNECT"]):
            raise ConnectionResetError("cTrader ended the session (%d) %s" % (pt, p.get("reason", "")))
        elif pt in (PT["OA_ERROR"], PT["ERROR"]):
            log("cTrader error:", p.get("errorCode"), p.get("description", ""))

    def tick(self, s, price, ts):
        for key, step in (("m1", 60), ("m5", 300), ("m15", 900)):
            k = int(ts // step * step)
            rows = s[key]
            if rows and rows[-1][0] == k:
                r = rows[-1]; r[2] = max(r[2], price); r[3] = min(r[3], price); r[4] = price
            elif not rows or rows[-1][0] < k:
                rows.append([k, price, price, price, price])
                if len(rows) > KEEP[key] // step + 400: del rows[:-(KEEP[key] // step + 200)]

    # ---------------- outgoing files
    def num(self, v, d):
        return None if v is None else round(v, d)

    def bar(self, r, d):
        return {"t": nys(r[0]), "o": self.num(r[1], d), "h": self.num(r[2], d), "l": self.num(r[3], d), "c": self.num(r[4], d)}

    def write_live(self):
        now = time.time()
        out = {"_utc": int(now * 1000), "_t": nys(now, True), "_src": "openapi"}
        for s in self.sym.values():
            if s["bid"] is None or not s["m15"]: continue
            d = s["digits"]
            e = {"bid": self.num(s["bid"], d), "ask": self.num(s["ask"], d), "t": nys(s["t"] or now, True)}
            if s["m1"]: e["bar1"] = self.bar(s["m1"][-1], d)
            if s["m5"]: e["bar5"] = self.bar(s["m5"][-1], d)
            e["bar15"] = self.bar(s["m15"][-1], d)
            out[s["code"]] = e
        swap(os.path.join(OUT, "live.json"), json.dumps(out, separators=(",", ":")) + "\n")

    def write_bars(self):
        now = time.time()
        out = {"_utc": int(now * 1000), "_src": "openapi"}
        for s in self.sym.values():
            d = s["digits"]
            out[s["code"]] = {k: [[nys(r[0]), self.num(r[1], d), self.num(r[2], d), self.num(r[3], d), self.num(r[4], d)]
                                  for r in s[k] if r[0] >= s["from"].get(k, now - KEEP[k])] for k in ("m1", "m5", "m15")}
        swap(os.path.join(OUT, "live_bars.json"), json.dumps(out, separators=(",", ":")) + "\n")

    def run(self):
        last_hb = time.time()
        bars_written = 0
        while True:
            t = self.ws.recv()
            if t is not None:
                m = json.loads(t)
                self.handle(m.get("payloadType"), m.get("payload") or {}, m.get("clientMsgId"))
            now = time.time()
            if now - last_hb >= 10:
                self.send(PT["HEARTBEAT"]); last_hb = now
            if self.queue and now - self.last_req >= 0.3:
                self.send(PT["TRENDBARS"], self.queue.pop(0)); self.last_req = self.last_q = now
            elif self.store and not self.queue and now - self.last_req >= BACK_PACE:
                if self.back_wait and now - self.back_last > 30:      # no answer: ask again later
                    self.back_wait = {}
                if not self.back_wait: self.next_back()
            if now - self.last_deep >= DEEP_EVERY:
                self.ask_bars(deep=True)
            elif now - self.last_bars >= BARS_EVERY and not self.queue:
                self.ask_bars()
            if now - self.last_deals >= DEALS_EVERY:
                if self.deal_wait: log("Trades not read this time: no answer from cTrader")
                self.ask_deals()
            if self.dirty and now - self.last_write >= WRITE_EVERY:
                self.write_live(); self.dirty = False; self.last_write = now
            if not self.queue and self.last_bars > bars_written and now - self.last_q > 2:
                self.write_bars(); bars_written = now
            if self.c.get("expiresAt") and self.c["expiresAt"] - now < 3 * 86400 and self.c.get("refreshToken"):
                try: self.refresh()
                except Exception as e: log("Token refresh failed:", e); self.c["expiresAt"] = now + 3600 * 6 + 3 * 86400


def main():
    os.makedirs(OUT, exist_ok=True)
    if not os.path.exists(CRED):
        log("No credentials yet. Run the setup first (Set up cTrader Live Feed.command).")
        time.sleep(60); sys.exit(1)
    wait = 2
    while True:
        try:
            f = Feed(load_cred())
            f.connect()
            wait = 2
            f.run()
        except KeyboardInterrupt:
            log("Stopped."); return
        except ConnectionResetError as e:
            log("Reconnecting:", e); wait = 2
        except Exception as e:
            log("Connection problem:", e)
            if os.environ.get("SFP_DEBUG"): traceback.print_exc()
        try: f.ws.close()
        except Exception: pass
        time.sleep(wait + random.random())
        wait = min(wait * 2, 60)


def setup():
    print("\nSFP Journal live feed: cTrader Open API setup")
    print("Paste each value and press Return. Secrets are not shown while you paste.")
    print("They are saved only on this Mac, in %s (readable by you only).\n" % CRED)
    old = {}
    if os.path.exists(CRED):
        old = load_cred()
        print("Existing settings found: press Return on a line to keep the saved value.\n")
    def ask(label, key, secret=False):
        v = (getpass.getpass if secret else input)("%s%s: " % (label, " (saved)" if old.get(key) else ""))
        return v.strip() or old.get(key, "")
    c = {"clientId": ask("Client ID", "clientId"), "clientSecret": ask("Client Secret", "clientSecret", True),
         "accessToken": ask("Access token", "accessToken", True), "refreshToken": ask("Refresh token", "refreshToken", True),
         "accountNumber": ask("Pepperstone account number (the number shown in cTrader)", "accountNumber")}
    if not all(c[k] for k in ("clientId", "clientSecret", "accessToken", "accountNumber")):
        print("\nClient ID, Client Secret, access token and account number are all needed. Nothing saved."); sys.exit(1)
    if old.get("accountNumber") == c["accountNumber"] and old.get("accessToken") == c["accessToken"]:
        c["ctidTraderAccountId"], c["isLive"] = old.get("ctidTraderAccountId"), old.get("isLive")
    c["expiresAt"] = old.get("expiresAt") if old.get("accessToken") == c["accessToken"] else int(time.time() + 25 * 86400)
    save_cred(c)
    print("\nSaved. Testing the connection...")
    f = Feed(load_cred())
    for attempt in range(2):
        try:
            f.connect(); break
        except ConnectionResetError:
            f.ws.close(); f = Feed(load_cred())
    end = time.time() + 6
    while time.time() < end:
        t = f.ws.recv()
        if t: m = json.loads(t); f.handle(m.get("payloadType"), m.get("payload") or {})
    got = [s["code"] for s in f.sym.values() if s["bid"] is not None]
    f.ws.close()
    print("\nWorks: prices received for %d of %d symbols (%s)." % (len(got), len(f.sym), ", ".join(got) or "market closed?"))


if __name__ == "__main__":
    a = sys.argv[1:]
    if "--test-host" in a: TEST["host"] = a[a.index("--test-host") + 1]
    if "--test-port" in a: TEST["port"] = int(a[a.index("--test-port") + 1])
    if "--insecure" in a: TEST["insecure"] = True
    if "--out" in a: OUT = a[a.index("--out") + 1]
    if "--cred" in a: CRED = a[a.index("--cred") + 1]; CRED_DIR = os.path.dirname(CRED)
    if "--data" in a: DATA = a[a.index("--data") + 1]
    if "--history" in a: HIST = a[a.index("--history") + 1]
    if "--test-back" in a:                # days of 1m, 5m, 15m (then 1H, 4H, D) the store's fill reaches back (tests)
        BACK.update(zip(("m1", "m5", "m15", "h1", "h4", "d1"), (float(x) * 86400 for x in a[a.index("--test-back") + 1].split(","))))
    try:
        setup() if "--setup" in a else main()
    except KeyboardInterrupt:
        pass
    except Exception as e:
        print("\nProblem:", e); sys.exit(1)

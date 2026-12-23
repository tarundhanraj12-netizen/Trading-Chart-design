"""Market Desk's local candle store (23 Dec 2026, DECISIONS T-54).

Replay and the charts need more past candles than the price sources hand out at once (cTrader's saved files hold 14 days,
Hyperliquid only serves its latest 5000 candles per timeframe). So every candle that comes in is also kept here, on this Mac,
and the store keeps growing from then on:

    ~/TradingCharts/history/forex.db   written by the cTrader live feed (live-feed/live_feed.py), which also fills it back
    ~/TradingCharts/history/perps.db   written by Market Desk's server (mac-app/server.py, PerpsCollector below)

Both are SQLite files (Python's standard library), one row per candle:

    candles(sym, tf, t, o, h, l, c)   t = the candle's open time in UTC seconds; tf = m1, m5, m15, h1, h4 or d1
                                      forex prices are whole numbers in 1/100000 (as cTrader sends them), perps prices are decimals
    meta(sym, tf, k, v)               small facts: "digits" (forex), "floor" (the source has nothing older), "back" (filled back to)

The server reads them with history() for GET /api/history?sym=..., which the app adds to the candles it already shows
(older ones before them, any newer ones after them). Nothing here changes how the live prices or the saved files are read.
"""
import os, sqlite3, threading, time

HOME = os.path.expanduser("~")
DIR = os.environ.get("MD_HISTORY_DIR") or os.path.join(HOME, "TradingCharts", "history")
FOREX = "forex.db"
PERPS = "perps.db"
STEP = {"m1": 60, "m5": 300, "m15": 900, "h1": 3600, "h4": 14400, "d1": 86400}
# how much the app is sent per timeframe (days back from the newest candle): enough for Replay, small enough for a fast chart
WINDOW = {"m1": 30, "m5": 180, "m15": 365, "h1": 730, "h4": 1500, "d1": 4000}

SCHEMA = """
CREATE TABLE IF NOT EXISTS candles (sym TEXT NOT NULL, tf TEXT NOT NULL, t INTEGER NOT NULL,
  o NUMERIC, h NUMERIC, l NUMERIC, c NUMERIC, PRIMARY KEY (sym, tf, t)) WITHOUT ROWID;
CREATE TABLE IF NOT EXISTS meta (sym TEXT NOT NULL, tf TEXT NOT NULL, k TEXT NOT NULL, v, PRIMARY KEY (sym, tf, k)) WITHOUT ROWID;
"""


class Store:
    """One SQLite file. Safe to use from several threads of one process (one connection, one lock); another process may
    read or write the same file at the same time (WAL journal)."""

    def __init__(self, path, readonly=False):
        self.path = path
        self.lock = threading.RLock()
        self.ro = readonly
        if readonly:
            if not os.path.exists(path):
                raise FileNotFoundError(path)
            self.db = sqlite3.connect("file:%s?mode=ro" % path, uri=True, check_same_thread=False, timeout=10)
        else:
            os.makedirs(os.path.dirname(path), exist_ok=True)
            self.db = sqlite3.connect(path, check_same_thread=False, timeout=10)
            self.db.execute("PRAGMA journal_mode=WAL")
            self.db.execute("PRAGMA synchronous=NORMAL")
            self.db.executescript(SCHEMA)

    def close(self):
        with self.lock:
            self.db.close()

    def put(self, sym, tf, rows):
        """Rows [[utc seconds, o, h, l, c], ...] in (a candle already held at that time is replaced). Returns how many."""
        rows = [(sym, tf, int(r[0]), r[1], r[2], r[3], r[4]) for r in rows if r and r[0] is not None]
        if not rows:
            return 0
        with self.lock, self.db:
            self.db.executemany("INSERT OR REPLACE INTO candles VALUES (?,?,?,?,?,?,?)", rows)
        return len(rows)

    def rows(self, sym, tf, since=None, until=None):
        """[[utc seconds, o, h, l, c], ...] oldest first, since <= t <= until."""
        q, a = "SELECT t,o,h,l,c FROM candles WHERE sym=? AND tf=?", [sym, tf]
        if since is not None:
            q += " AND t>=?"; a.append(int(since))
        if until is not None:
            q += " AND t<=?"; a.append(int(until))
        with self.lock:
            return [list(r) for r in self.db.execute(q + " ORDER BY t", a)]

    def span(self, sym, tf):
        """(oldest t, newest t, count), or (None, None, 0)."""
        with self.lock:
            r = self.db.execute("SELECT MIN(t), MAX(t), COUNT(*) FROM candles WHERE sym=? AND tf=?", (sym, tf)).fetchone()
        return (r[0], r[1], r[2]) if r and r[2] else (None, None, 0)

    def get(self, sym, tf, k, default=None):
        with self.lock:
            r = self.db.execute("SELECT v FROM meta WHERE sym=? AND tf=? AND k=?", (sym, tf, k)).fetchone()
        return r[0] if r else default

    def set(self, sym, tf, k, v):
        with self.lock, self.db:
            self.db.execute("INSERT OR REPLACE INTO meta VALUES (?,?,?,?)", (sym, tf, k, v))

    def syms(self):
        with self.lock:
            return sorted({r[0] for r in self.db.execute("SELECT DISTINCT sym FROM candles")})


# ---------------------------------------------------------------------------------------------------------------------------------
# reading for the app (New York wall-clock times, like the cTrader files: a candle's time is its New York time written as UTC seconds)
_DST = {}


def ny_wall(utc_s):
    """UTC seconds -> New York wall-clock seconds (US daylight time: second Sunday of March 07:00 UTC to first Sunday of
    November 06:00 UTC). The same rule as live_feed.py, server.py and hyperliquid.py; the year's two dates are worked out once."""
    y = time.gmtime(utc_s).tm_year
    b = _DST.get(y)
    if b is None:
        import calendar, datetime
        mar = datetime.datetime(y, 3, 8 + (6 - datetime.date(y, 3, 8).weekday()) % 7, 7)
        nov = datetime.datetime(y, 11, 1 + (6 - datetime.date(y, 11, 1).weekday()) % 7, 6)
        b = _DST[y] = (calendar.timegm(mar.timetuple()), calendar.timegm(nov.timetuple()))
    return int(utc_s) - (4 if b[0] <= utc_s < b[1] else 5) * 3600


def to_app(rows, tf, scale=None, digits=None):
    """Stored rows -> the app's rows: New York wall-clock times (daily candles keep their own date), prices as decimals.
    When New York's clocks go back, the repeated hour's candles share times and are merged into one."""
    out = []
    for r in rows:
        t = r[0] if tf == "d1" else ny_wall(r[0])
        v = r[1:5]
        if scale:
            v = [x / scale for x in v]
        if digits is not None:
            v = [round(x, digits) for x in v]
        if out and t <= out[-1][0]:
            if t == out[-1][0]:
                L = out[-1]
                L[2] = max(L[2], v[1]); L[3] = min(L[3], v[2]); L[4] = v[3]
            continue
        out.append([t] + list(v))
    return out


class History:
    """What GET /api/history?sym=... answers: the stored candles of one market, per timeframe, within WINDOW."""

    def __init__(self, folder=None):
        self.dir = folder or DIR
        self.open = {}
        self.lock = threading.Lock()

    def store(self, name, write=False):
        path = os.path.join(self.dir, name)
        key = (name, write)
        with self.lock:
            s = self.open.get(key)
            if s is None:
                if not write and not os.path.exists(path):
                    return None
                s = self.open[key] = Store(path, readonly=not write)
            return s

    def answer(self, sym, now=None):
        """{"sym", "tfs": {tf: [[NY wall seconds, o, h, l, c], ...]}, "held": {tf: [oldest, newest, count]}} for an app market id:
        "HL:<coin>" for a perp, otherwise the cTrader file code (EURUSD, NQ, GC ...)."""
        sym = str(sym or "")
        perp = sym.startswith("HL:")
        key = sym[3:] if perp else sym
        if not key or len(key) > 48:
            raise ValueError("unknown market")
        s = self.store(PERPS if perp else FOREX)
        out = {"sym": sym, "tfs": {}, "held": {}}
        if s is None:
            return out
        tfs = ("m1", "m5", "m15", "h1", "h4", "d1") if perp else ("m1", "m5", "m15")
        digits = None if perp else s.get(key, "", "digits")
        digits = int(digits) if digits is not None else (None if perp else 5)
        for tf in tfs:
            a, b, n = s.span(key, tf)
            if not n:
                continue
            out["held"][tf] = [a, b, n]
            rows = s.rows(key, tf, since=b - WINDOW[tf] * 86400)
            out["tfs"][tf] = to_app(rows, tf, None if perp else 100000, digits)
        return out


# ---------------------------------------------------------------------------------------------------------------------------------
# perps: keep what the price sources serve, fill back as far as they allow, and keep adding to it
CATCH_UP_EVERY = 3600      # seconds between catch-ups of each kept coin (Hyperliquid's 1m reaches back 5000 minutes, about 3.5 days)
SHARE = 0.5                # this collector reads only while a source's last minute stays under half its budget (the chart comes first)
FORGET_AFTER = 30 * 86400  # a coin opened once is kept up to date for 30 days after it was last opened
# per source: candles one read asks for, and how far back the source serves (None: as far as WINDOW, or the market's first day)
PAGE = {"Hyperliquid": 5000, "Binance": 15000}
DEPTH = {"Hyperliquid": 5000, "Binance": None}


def read_weight(source, n):
    if source == "Binance":
        return 10 * (-(-n // 1500))          # 10 per 1500 klines (marketdata/binance.py's kline_weight)
    return 20 + n // 60                      # Hyperliquid's candleSnapshot


class PerpsCollector:
    """Fills perps.db and keeps it growing while Market Desk's server runs, from the same source the chart uses for that coin
    (marketdata/perps.py: Binance for crypto it lists, Hyperliquid for the rest, Hyperliquid for 5 minutes after a Binance failure).

    Kept coins: every coin opened on the chart in the last 30 days (a 1m history grows about 25 MB a year per coin, so coins never
    opened aren't collected). A coin opened now goes first. For each timeframe: the latest candles first, then back to WINDOW
    (Binance: as far as that, or the market's first day; Hyperliquid: its latest 5000 candles are all it serves), then a catch-up every
    hour. Reads count in the source's own request budget and are made only while that budget is less than half used."""

    def __init__(self, perps, store, clock=None, share=SHARE):
        self.perps = perps
        self.store = store
        self.clock = clock or time.time
        self.share = share
        self.urgent = []
        self.lock = threading.Lock()
        self.stop = False
        self.err = ""

    def source(self, coin):
        p = self.perps
        return p._src(coin) if hasattr(p, "_src") else p

    def opened(self, coin):
        """The chart asked for this coin: keep it, and read its history first."""
        if not coin:
            return
        self.store.set(coin, "", "opened", int(self.clock()))
        with self.lock:
            if coin not in self.urgent:
                self.urgent.append(coin)

    def kept(self):
        with self.store.lock:
            return [r[0] for r in self.store.db.execute("SELECT sym FROM meta WHERE tf='' AND k='opened' AND v>=?",
                                                         (int(self.clock() - FORGET_AFTER),))]

    def room(self, src, weight):
        with getattr(src, "blim", None) or src.lock:
            now = self.clock()
            spent = sum(w for t, w in src.spent if now - t < 60)
        return spent + weight <= src.budget * self.share

    def due(self, coin, tf, name):
        """("first" | "ahead" | "back", start s, end s, candles) of the read this coin and timeframe needs now, or None."""
        now = self.clock()
        step, page, depth = STEP[tf], PAGE.get(name, 5000), DEPTH.get(name, 5000)
        floor = now - depth * step if depth else None
        if (self.store.get(coin, tf, "retry", 0) or 0) > now:
            return None
        a, b, n = self.store.span(coin, tf)
        if not n:
            start = now - page * step
            return "first", start, now, page
        if now - (self.store.get(coin, tf, "synced", 0) or 0) >= CATCH_UP_EVERY:
            start = max(b, floor) if floor else b
            end = min(now, start + page * step)
            return "ahead", start, end, int((end - start) // step) + 2
        if self.store.get(coin, tf, "done"):
            return None
        target = now - WINDOW[tf] * 86400
        back = self.store.get(coin, tf, "back") or a
        back = min(back, a)
        if back <= target:
            self.store.set(coin, tf, "done", 1)
            return None
        if floor and back <= floor + step:          # this source serves nothing older (Hyperliquid)
            return None
        start = max(target, back - page * step, floor or target)
        return "back", start, back, int((back - start) // step) + 1

    def step_once(self, coin):
        """At most one read per timeframe of this coin. Returns (budget left, reads made)."""
        made = 0
        for tf in STEP:
            src = self.source(coin)
            name = getattr(src, "SOURCE", "Hyperliquid")
            d = self.due(coin, tf, name)
            if d is None:
                continue
            kind, start, end, n = d
            if not self.room(src, read_weight(name, n)):
                return False, made
            made += 1
            try:
                rows, _dec = src._candles(coin, tf, start * 1000, end * 1000, n)
            except Exception as e:          # no answer, over the budget, or a coin the source doesn't list: try again later
                if type(e).__name__ == "Busy":
                    return False, made
                self.err = "%s %s: %s" % (coin, tf, e)
                self.store.set(coin, tf, "retry", int(self.clock()) + 600)
                continue
            rows = [[int(r[0]) // 1000, r[1], r[2], r[3], r[4]] for r in rows]
            self.store.put(coin, tf, rows)
            if kind == "back":
                self.store.set(coin, tf, "back", int(start))
                if not rows:                 # nothing that far back: the market's first day is later
                    self.store.set(coin, tf, "done", 1)
            else:
                if kind == "first":
                    self.store.set(coin, tf, "back", int(rows[0][0]) if rows else int(start))
                if end >= self.clock() - STEP[tf]:
                    self.store.set(coin, tf, "synced", int(self.clock()))
        return True, made

    def run_once(self):
        """One pass: coins just opened first, then the kept ones. Returns (budget left, reads made)."""
        with self.lock:
            first = list(self.urgent)
        made = 0
        for c in first + [c for c in self.kept() if c not in first]:
            ok, m = self.step_once(c)
            made += m
            if not ok:
                return False, made
            if c in first and not m:
                with self.lock:
                    if c in self.urgent:
                        self.urgent.remove(c)
        return True, made

    def loop(self, idle=60, busy=3):
        while not self.stop:
            try:
                ok, made = self.run_once()
            except Exception as e:
                ok, made = False, 0
                self.err = str(e)
            with self.lock:
                hurry = bool(self.urgent)
            end = self.clock() + (busy if (made or not ok) else idle)
            while not self.stop and self.clock() < end:
                time.sleep(1)
                with self.lock:
                    if self.urgent and not hurry:
                        break

    def start(self):
        threading.Thread(target=self.loop, daemon=True, name="perps-history").start()
        return self

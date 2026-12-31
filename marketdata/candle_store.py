"""Market Desk's local candle store (23 Dec 2026, DECISIONS T-54, T-57).

Replay and the charts need more past candles than the price sources hand out at once (cTrader's saved files hold 14 days,
Hyperliquid only serves its latest 5000 candles per timeframe). So every candle that comes in is also kept here, on this Mac,
and the store keeps growing from then on:

    ~/TradingCharts/history/forex.db   written by the cTrader live feed (live-feed/live_feed.py), which also fills it back
    ~/TradingCharts/history/perps.db   written by Market Desk's server (mac-app/server.py, PerpsCollector below)

Both are SQLite files (Python's standard library), one row per candle:

    candles(sym, tf, t, o, h, l, c)   t = the candle's open time in UTC seconds; tf = m1, m5, m15, h1, h4 or d1
                                      forex prices are whole numbers in 1/100000 (as cTrader sends them), perps prices are decimals
    meta(sym, tf, k, v)               small facts: "digits" (forex), "floor" (the source has nothing older), "back" (filled back to),
                                      "done" (filled back as far as BACK or the source goes)

Each timeframe is filled back as far as its source holds, up to BACK (T-57). The server answers GET /api/history from them
(History below) a page at a time, through the (sym, tf, t) index: the newest PAGE0 candles when a chart opens, then PAGE older
ones as it scrolls back. The app adds them to the candles it already shows (older ones before them, any newer ones after them).
Nothing here changes how the live prices or the saved files are read.
"""
import os, re, sqlite3, threading, time

HOME = os.path.expanduser("~")
DIR = os.environ.get("MD_HISTORY_DIR") or os.path.join(HOME, "TradingCharts", "history")
FOREX = "forex.db"
PERPS = "perps.db"
STEP = {"m1": 60, "m5": 300, "m15": 900, "h1": 3600, "h4": 14400, "d1": 86400}
TFS = ("m1", "m5", "m15", "h1", "h4", "d1")
# how far back the store is filled (T-57: "atleast like 50 years of data for all of them whenever possible"), where the source has it;
# 1m and 5m are capped for disk (a year of 1m is about 12 MB for a forex symbol, about 24 MB for a perp)
YEAR = 365 * 86400
BACK = {"m1": 2 * YEAR, "m5": 5 * YEAR, "m15": 10 * YEAR, "h1": 50 * YEAR, "h4": 50 * YEAR, "d1": 50 * YEAR}
# what the app is sent (T-57, no lag): the newest PAGE0 candles of each timeframe when a chart opens, then PAGE older ones at a
# time as it scrolls back or replays further back
PAGE0 = 5000
PAGE = 20000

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

    def page(self, sym, tf, before=None, n=PAGE):
        """The n newest candles older than before (all if before is None), oldest first, and whether older ones remain."""
        q, a = "SELECT t,o,h,l,c FROM candles WHERE sym=? AND tf=?", [sym, tf]
        if before is not None:
            q += " AND t<?"; a.append(int(before))
        with self.lock:
            L = [list(r) for r in self.db.execute(q + " ORDER BY t DESC LIMIT ?", a + [int(n) + 1])]
        more = len(L) > n
        L = L[:n]
        L.reverse()
        return L, more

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


def to_app(rows, tf, scale=None, digits=None, session_days=False):
    """Stored rows -> the app's rows: New York wall-clock times, prices as decimals. Daily candles: a perp's keep their UTC date;
    with session_days (cTrader's, which open at 17:00 New York) they take the trading day's date, as the app labels them.
    When New York's clocks go back, the repeated hour's candles share times and are merged into one."""
    out = []
    for r in rows:
        if tf != "d1":
            t = ny_wall(r[0])
        elif session_days:
            t = (ny_wall(r[0]) + 25200) // 86400 * 86400
        else:
            t = r[0]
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
    """What GET /api/history answers.

    /api/history?sym=EURUSD            the newest PAGE0 candles of each timeframe kept: {"sym", "tfs": {tf: rows}, "first": {tf: cursor},
                                       "more": {tf: cursor while older ones remain, else null},
                                       "held": {tf: [oldest, newest, count]}, "filling": true while the store is still being filled back}
    /api/history?sym=..&tf=m1&before=C the PAGE candles before cursor C: {"sym", "tf", "rows", "first": cursor, "more": cursor or null}
    Rows are [[New York wall seconds, o, h, l, c], ...], oldest first. A cursor is the oldest row's stored time (UTC seconds), so
    the app never has to turn its New York times back. sym is "HL:<coin>" for a perp, otherwise the cTrader file code (EURUSD, NQ, GC ...)."""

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

    def _market(self, sym):
        sym = str(sym or "")
        perp = sym.startswith("HL:")
        key = sym[3:] if perp else sym
        if not key or len(key) > 48:
            raise ValueError("unknown market")
        s = self.store(PERPS if perp else FOREX)
        digits = None
        if s is not None and not perp:
            d = s.get(key, "", "digits")
            digits = int(d) if d is not None else 5
        return perp, key, s, digits

    def _app(self, perp, digits, rows, tf):
        return to_app(rows, tf, None if perp else 100000, digits, session_days=not perp)

    def answer(self, sym, tf=None, before=None, n=None):
        perp, key, s, digits = self._market(sym)
        if tf is not None:
            if tf not in TFS:
                raise ValueError("unknown timeframe")
            n = max(1, min(int(n or PAGE), 50000))
            if s is None:
                return {"sym": sym, "tf": tf, "rows": [], "first": None, "more": None}
            rows, more = s.page(key, tf, None if before is None else int(before), n)
            first = rows[0][0] if rows else None
            return {"sym": sym, "tf": tf, "rows": self._app(perp, digits, rows, tf), "first": first, "more": first if more else None}
        out = {"sym": sym, "tfs": {}, "first": {}, "more": {}, "held": {}, "filling": False}
        if s is None:
            return out
        for t in TFS:
            a, b, c = s.span(key, t)
            if not c:
                continue
            out["held"][t] = [a, b, c]
            rows, more = s.page(key, t, None, int(n or PAGE0))
            out["tfs"][t] = self._app(perp, digits, rows, t)
            out["first"][t] = rows[0][0] if rows else None
            out["more"][t] = rows[0][0] if more and rows else None
            if not s.get(key, t, "done"):
                out["filling"] = True
        return out


# ---------------------------------------------------------------------------------------------------------------------------------
# perps: keep what the price sources serve, fill back as far as they allow, and keep adding to it
CATCH_UP_EVERY = 3600      # seconds between catch-ups of each kept coin (Hyperliquid's 1m reaches back 5000 minutes, about 3.5 days)
SHARE = 0.5                # this collector reads only while a source's last minute stays under half its budget (the chart comes first)
FIRST_SHARE = 0.8          # the first candles of the coin on the chart may use this much: someone is waiting for them ...
CHART_LOAD = 300           # ... but this much weight stays free for another chart's own load (Hyperliquid: about 270)
RETRY_EMPTY = 3600         # seconds before asking again for candles the source answered with none
HOLDS = 4                  # history answers held at the same time, at most
FORGET_AFTER = 30 * 86400  # a coin opened once is kept up to date for 30 days after it was last opened
ORDER = ("m15", "h1", "h4", "d1", "m5", "m1")   # first reads: the chart's usual timeframe and the long histories before 5m and 1m
BACK_ORDER = ("d1", "h4", "h1", "m15", "m5", "m1")   # filling back (DH2): coarse to fine, as the forex feed does (T-57)
LONG = BACK_ORDER[:3]      # these are full after a few reads, so a coin's 15m, 5m and 1m don't go further back until they are
FIRST_TRIES = 2            # a timeframe the source had nothing for this often waits its coin's turn like any other read
FIRST_FAILS = 4            # and so does one whose read failed this often, whether or not the source answered anything else
SHORT_TURN = 3             # seconds of reading the other source gets, one coin at most, between two steps of the chart's coin
FULL_PASS = 60             # seconds a pass goes on once a budget is used up: after a minute that source has room again
COIN_RE = re.compile(r"^(?:[a-z0-9]{1,16}:)?[A-Za-z0-9]{1,30}$")   # a perp's name, as marketdata/hyperliquid.py has it
# per source: candles one read asks for, and how far back the source serves (None: as far as BACK, or the market's first day)
READ = {"Hyperliquid": 5000, "Binance": 5000}    # small (Binance: 4 requests), so a back-fill read soon gives way to the chart's coin
DEPTH = {"Hyperliquid": 5000, "Binance": None}


def read_weight(source, n):
    if source == "Binance":
        return 10 * (-(-n // 1500))          # 10 per 1500 klines (marketdata/binance.py's kline_weight)
    return 20 + n // 60                      # Hyperliquid's candleSnapshot


class PerpsCollector:
    """Fills perps.db and keeps it growing while Market Desk's server runs, from the same source the chart uses for that coin
    (marketdata/perps.py: Binance for crypto it lists, Hyperliquid for the rest, Hyperliquid for 5 minutes after a Binance failure).

    Kept coins: every coin opened on the chart in the last 30 days (a 1m history grows about 25 MB a year per coin, so coins never
    opened aren't collected). The order (DH1, 31 Dec 2026): the coin whose history the chart is reading (focus) until it is full,
    then every timeframe with nothing stored (coins not read yet first; DH2), then the others in turn, each pass going on where the
    pass stopped, so one coin's two years of 1m can't hold up the rest. Each source has its own budget and its own turn: a full
    one doesn't stop the other source's coins being read (for a minute at most), and while the chart's coin is being filled the
    other source gets a short turn between its steps. Within a coin, a timeframe with nothing stored is read
    first, then the catch-ups, then the back-fill from coarse to fine, and 15m, 5m and 1m go further back once D, 4H and 1H need no more (except the one
    the chart is waiting for). For each timeframe: the latest candles first, then back to BACK
    (Binance: as far as that, or the market's first day; Hyperliquid: its latest 5000 candles are all it serves), then a catch-up every
    hour. Reads count in the source's own request budget and are made only while that budget is less than half used (the first
    candles of the chart's coin: see FIRST_SHARE). An empty or failed answer is left alone for a while, and only reads that
    added something count, so a coin the source has nothing for can't hold up the others."""

    def __init__(self, perps, store, clock=None, share=SHARE):
        self.perps = perps
        self.store = store
        self.clock = clock or time.time
        self.share = share
        self.urgent = []
        self.lock = threading.Lock()
        self.stop = False
        self.err = ""
        self.focused = ""                  # the coin whose history the chart is reading
        self.wanted = None                 # the timeframe it is reading older candles of
        self.missed = {}                   # (coin, tf) -> times since the start its source had nothing for it
        self.turn = {}                     # source -> the coin of it where the next pass over the other coins starts
        self.full = ""                     # the source whose budget stopped the last step_once
        self.answered = {}                 # source -> reads it has answered, with or without candles
        self.failed = {}                   # (source, coin, tf) -> what that source had answered when this read last failed
        self.errors = {}                   # (coin, tf) -> reads of it that have failed since it last succeeded
        self.moved = threading.Event()     # the chart went to a coin that needs reading now
        self.begun = 0                     # step_once calls started
        self.ended = {}                    # coin -> number of the last step_once over it that finished
        self.holds = threading.BoundedSemaphore(HOLDS)
        self.running = False
        self.asked = 0                     # reads made, with or without candles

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

    def has_candles(self, coin, tf=None, before=None):
        q, a = "SELECT 1 FROM candles WHERE sym=?", [coin]
        if tf:
            q, a = q + " AND tf=?", a + [tf]
        if before is not None:
            q, a = q + " AND t<?", a + [before]
        with self.store.lock:
            return self.store.db.execute(q + " LIMIT 1", a).fetchone() is not None

    def gaps(self, coin):
        """Timeframes with nothing stored that are due their first read ahead of any back-fill, in reading order."""
        now = self.clock()
        return [tf for tf in ORDER if self.missed.get((coin, tf), 0) < FIRST_TRIES and self.errors.get((coin, tf), 0) < FIRST_FAILS
                and (self.store.get(coin, tf, "retry", 0) or 0) <= now and not self.has_candles(coin, tf)]

    def focus(self, coin, wait=0, tf=None, before=None):
        """The chart is reading this coin's history: fill it first. Only a coin already kept (the chart asks
        /api/perps/chart before its history, and that keeps it) is taken, so no other name is stored.
        The answer is held up to wait seconds while what it asks for isn't stored yet: a timeframe with no candles at all, or
        (tf, before) candles older than the chart's oldest that the back-fill can still bring. It isn't held once a read begun
        after the request has finished, or while the source is being left alone ("retry"), nor for more than HOLDS at a time."""
        coin = str(coin or "")
        if not COIN_RE.match(coin) or self.store.get(coin, "", "opened") is None:
            return
        if tf is None:
            ready = lambda: not self.gaps(coin)
            missing = not ready()
        else:
            if tf not in STEP:
                return
            before = None if before is None else int(before)
            ready = lambda: self.has_candles(coin, tf, before) or bool(self.store.get(coin, tf, "done"))
            missing = not ready()
        # a chart that is opening waits for every missing timeframe: gaps() leaves out those being left alone
        left = lambda: tf is not None and (self.store.get(coin, tf, "retry", 0) or 0) > self.clock()
        with self.lock:
            changed, self.focused = self.focused != coin, coin
            self.wanted = tf
            mark = self.begun                  # a step_once with this number or a later one began after this request
        if changed or missing:
            self.moved.set()
        if not (missing and wait and self.running) or not self.holds.acquire(blocking=False):
            return
        try:
            end = time.monotonic() + wait
            while not self.stop and time.monotonic() < end and not ready() and not left():
                if self.ended.get(coin, -1) >= mark:
                    break
                time.sleep(0.05)
        finally:
            self.holds.release()

    def kept(self):
        with self.store.lock:
            return [r[0] for r in self.store.db.execute("SELECT sym FROM meta WHERE tf='' AND k='opened' AND v>=?",
                                                         (int(self.clock() - FORGET_AFTER),))]

    def room(self, src, weight, share=None):
        with getattr(src, "blim", None) or src.lock:
            now = self.clock()
            spent = sum(w for t, w in src.spent if now - t < 60)
        cap = src.budget * self.share
        if share:
            cap = max(cap, min(src.budget * share, src.budget - CHART_LOAD))
        return spent + weight <= cap

    def due(self, coin, tf, name):
        """("first" | "ahead" | "back", start s, end s, candles) of the read this coin and timeframe needs now, or None."""
        now = self.clock()
        step, page, depth = STEP[tf], READ.get(name, 5000), DEPTH.get(name, 5000)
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
        target = now - BACK[tf]
        back = self.store.get(coin, tf, "back") or a
        back = min(back, a)
        if back <= target:
            self.store.set(coin, tf, "done", 1)
            return None
        if floor and back <= floor + step:          # this source serves nothing older (Hyperliquid)
            bn = getattr(self.perps, "bn", None)
            if not (bn and bn.has(coin)):           # (a Binance coin read from Hyperliquid for now isn't finished)
                self.store.set(coin, tf, "done", 1)
            return None
        start = max(target, back - page * step, floor or target)
        return "back", start, back, int((back - start) // step) + 1

    def step_once(self, coin, gaps_only=False, until=None):
        """At most one read per timeframe of this coin (gaps_only: only of those with nothing stored; until: no further read
        is begun at or after this time).
        Returns (budget left, reads that added to the store)."""
        with self.lock:
            number, self.begun = self.begun, self.begun + 1
        made = asked = 0
        ok = True
        longer = False                      # D, 4H or 1H still has older candles to fetch
        tfs = self.gaps(coin)
        if not gaps_only:                   # then the hourly catch-ups, the chart's usual timeframe first, then filling back
            now = self.clock()
            tfs += [tf for tf in ORDER if tf not in tfs and now - (self.store.get(coin, tf, "synced", 0) or 0) >= CATCH_UP_EVERY]
            tfs += [tf for tf in BACK_ORDER if tf not in tfs]
        for tf in tfs:
            if self.moved.is_set() and coin != self.focused:
                break                       # the chart moved on: its coin first
            if until is not None and asked and self.clock() >= until:
                break                       # the short turn is over
            src = self.source(coin)
            name = getattr(src, "SOURCE", "Hyperliquid")
            d = self.due(coin, tf, name)
            if d is None:
                continue
            kind, start, end, n = d
            if kind == "ahead" and tf in LONG and not self.store.get(coin, tf, "done"):
                longer = True               # its catch-up goes first this time
            if kind == "back":
                if tf in LONG:
                    longer = True
                elif longer and not (coin == self.focused and tf == self.wanted):
                    continue
            if not self.room(src, read_weight(name, n), FIRST_SHARE if kind == "first" and coin == self.focused else None):
                ok, self.full = False, name
                break
            asked += 1
            newest = self.store.span(coin, tf)[1] if kind == "ahead" else None
            try:
                rows, _dec = src._candles(coin, tf, start * 1000, end * 1000, n)
            except Exception as e:          # no answer, over the budget, or a coin the source doesn't list: try again later
                if type(e).__name__ == "Busy":
                    ok, self.full = False, name
                    break
                self.err = "%s %s: %s" % (coin, tf, e)
                self.store.set(coin, tf, "retry", int(self.clock()) + 600)
                # A failure says something about the coin only if its source has answered other reads since this read
                # last failed (otherwise it may be an outage); "too many requests" (429) never does.
                # Failures are counted too, so a coin that only ever fails can't stay in front for good.
                said = self.failed.get((name, coin, tf))
                failed = kind == "first" and getattr(e, "code", None) != 429
                counts = failed and said is not None and self.answered.get(name, 0) > said
                self.failed[name, coin, tf] = self.answered.get(name, 0)
                if counts:
                    self._miss(coin, tf)
                if failed:
                    self._error(coin, tf)
                if self._left_alone(coin, tf, 600, counts, failed):
                    break
                continue
            self.answered[name] = self.answered.get(name, 0) + 1
            self.errors.pop((coin, tf), None)
            rows = [[int(r[0]) // 1000, r[1], r[2], r[3], r[4]] for r in rows]
            self.store.put(coin, tf, rows)
            if kind == "first" and not rows:        # nothing at all: not asked again for a while
                self.store.set(coin, tf, "retry", int(self.clock()) + RETRY_EMPTY)
                self._miss(coin, tf)
                if self._left_alone(coin, tf, RETRY_EMPTY):
                    break
                continue
            if kind == "back":
                made += 1                            # the cursor moved back, or the timeframe is finished
                self.store.set(coin, tf, "back", int(start))
                if not rows:                 # nothing that far back: the market's first day is later
                    self.store.set(coin, tf, "done", 1)
            else:
                if kind == "first":
                    made += 1
                    self.store.set(coin, tf, "back", int(rows[0][0]))
                advanced = kind == "ahead" and bool(rows) and rows[-1][0] > newest
                made += advanced
                if end >= self.clock() - STEP[tf]:
                    self.store.set(coin, tf, "synced", int(self.clock()))
                elif kind == "ahead" and not advanced:   # the source has stopped short of now: don't ask over and over
                    self.store.set(coin, tf, "retry", int(self.clock()) + RETRY_EMPTY)
        if asked:
            self.store.set(coin, "", "tried", 1)
            self.asked += asked
        self.ended[coin] = number
        return ok, made

    def _miss(self, coin, tf):
        self.missed[coin, tf] = self.missed.get((coin, tf), 0) + 1

    def _error(self, coin, tf):
        self.errors[coin, tf] = self.errors.get((coin, tf), 0) + 1

    def _left_alone(self, coin, tf, seconds, counts=True, failed=False):
        """A coin with no candles at all, daily ones included (a dormant market can have none of 15m and 1H): its 5m and 1m
        wait too."""
        if tf != "d1" or self.has_candles(coin):
            return False
        for tf in ORDER:
            if (self.store.get(coin, tf, "retry", 0) or 0) <= self.clock():
                self.store.set(coin, tf, "retry", int(self.clock()) + seconds)
                if counts:
                    self._miss(coin, tf)
                if failed:
                    self._error(coin, tf)
        return True

    def run_once(self):
        """One pass: the chart's coin, then what has nothing stored (coins not read yet first), then the others in turn.
        Returns (budget left, reads that added to the store)."""
        self.moved.clear()
        with self.lock:
            first, focused = list(self.urgent), self.focused
        coins = [c for c in dict.fromkeys(first + self.kept()) if c != focused]
        empty = [c for c in coins if not self.has_candles(c) and not self.store.get(c, "", "tried")]
        rest = [c for c in coins if c not in empty]
        source = lambda c: getattr(self.source(c), "SOURCE", "Hyperliquid")
        groups = {}
        for c in rest:
            groups.setdefault(source(c), []).append(c)
        rest = []
        for name, L in groups.items():      # each source's coins from where its budget stopped last time
            i = L.index(self.turn[name]) if self.turn.get(name) in L else 0
            rest += L[i:] + L[:i]
        made = 0
        full = set()                        # sources not to read any more in this pass
        spent = False                       # a budget ran out
        turn = end = None                   # the other source's short turn beside the chart's coin; the end of a pass
        chart = [focused] if focused else []
        for c, gaps_only in [(c, False) for c in chart] + [(c, True) for c in empty + rest] + [(c, False) for c in empty + rest]:
            if end is not None and self.clock() >= end:
                break
            name = source(c)
            if name in full or (gaps_only and not self.gaps(c)):
                continue
            before = self.asked
            ok, m = self.step_once(c, gaps_only, turn)
            made += m
            read = self.asked > before
            if not ok:
                spent = True
                full.add(self.full)
                if end is None:
                    end = self.clock() + FULL_PASS
            L = groups.get(name, ())
            if c in L and not gaps_only:    # the next pass starts after the last coin read, or at one the budget left unread
                if read:
                    self.turn[name] = L[(L.index(c) + 1) % len(L)]
                elif not ok:
                    self.turn[name] = c
            if self.moved.is_set() or (turn is not None and read):
                return not spent, made      # start again from the chart's coin
            if c == focused and (m or not ok):
                full.add(name)              # its source's next read is for the chart's coin again,
                turn = self.clock() + SHORT_TURN        # which the other source holds up only briefly
                continue
            if not ok:
                continue
            if c in first and not m and not gaps_only:
                with self.lock:
                    if c in self.urgent:
                        self.urgent.remove(c)
        return not spent, made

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
                if self.moved.wait(1):
                    break
                with self.lock:
                    if self.urgent and not hurry:
                        break

    def start(self):
        self.running = True
        threading.Thread(target=self.loop, daemon=True, name="perps-history").start()
        return self

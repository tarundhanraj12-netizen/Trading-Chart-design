"""Candles for watched perps ("HL:xyz:AMD", "HL:BTC"), for the zone monitor (24 Dec 2026).

live_bars.json holds the cTrader markets only, so a watched perp had no data. This reads its candles with the same source code as
the chart (marketdata/: crypto from Binance, the rest from Hyperliquid), only for perps with a zone still being watched, and only the
timeframes the engine needs. It runs in its own thread, so a slow answer never holds up the other zones. No account or key.

Hyperliquid allows 1200 request weight a minute from one address and the app keeps to 900, so this keeps to 250.
"""
import os, sys, threading, time
from datetime import datetime, timedelta

import zone_engine as E

UP = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))      # marketdata/ sits next to this folder, in the repository and on the Mac
if UP not in sys.path: sys.path.append(UP)
try:
    from marketdata import markets as K
except ImportError:                  # the cTrader zones go on without it; perps show why they can't
    K = None

PREFIX = "HL:"
BUDGET = 250
EVERY = 30            # seconds between re-reads of a perp (longer with more than one or two, to stay in the budget)
FIRST = 60            # a perp seen for the first time gets this long to load before it counts as unavailable


def is_perp(sym):
    return str(sym).startswith(PREFIX)


def news_sym(sym):
    """The market whose news a perp follows (gold's for HL:xyz:GOLD); any other symbol is its own."""
    return K.news_market(sym) if K else sym


def ctrader_code(sym, bars, now):
    """The live feed's code for a perp the app charts from the cTrader files (HL:xyz:GOLD -> GC), or "". As in the app, those
    files are left once their last 15m candle is more than 4 days old."""
    t = K.same_contract(sym) if K else ""
    if not t: return ""
    code = E.CODE.get(t, t)
    rows = bars.rows(code, "m15")
    return code if rows and (now - rows[-1][0]).total_seconds() < K.FRESH else ""


def sources():
    """(Hyperliquid, Binance) from marketdata/."""
    from marketdata import binance, hyperliquid
    return hyperliquid.Hyperliquid(budget=BUDGET), binance.Binance()


def stamp(wall_s):
    return E.S(datetime(1970, 1, 1) + timedelta(seconds=wall_s))


class PerpFeed:
    def __init__(self, make=sources, clock=time.time):
        self.make, self.clock = make, clock
        self.hl = self.bn = None
        self.wanted = {}      # sym -> set of timeframes
        self.seen = {}        # sym -> when it was first wanted
        self.got = {}         # sym -> (Bars, UTC seconds its candles were read)
        self.err = {}         # sym -> why the last read failed
        self.tried = {}       # sym -> when it was last read

    def want(self, need):
        """The perps to read now: {sym: {"m1", "m15", ...}}. Anything else is dropped."""
        now = self.clock()
        self.seen = {s: self.seen.get(s, now) for s in need}
        self.wanted = need
        for d in (self.got, self.err, self.tried):
            for s in list(d):
                if s not in need: d.pop(s, None)

    def get(self, sym, now, stale):
        """(Bars or None, ok, why). ok None = still loading for the first time."""
        bars, at = self.got.get(sym) or (None, None)
        if at is not None and now - at < stale: return bars, True, ""
        err = self.err.get(sym)
        if at is not None:
            return bars, False, "perp prices stale: last update %d min ago%s" % ((now - at) // 60, " (%s)" % err if err else "")
        if not err and now - self.seen.get(sym, now) < FIRST: return None, None, ""
        return None, False, "no perp prices for %s%s" % (sym, " (%s)" % err if err else " yet")

    def read(self, sym, tfs):
        if self.hl is None: self.hl, self.bn = self.make()
        coin = sym[len(PREFIX):]
        src = self.bn if not self.bn.down() and self.bn.has(coin) else self.hl
        try:
            return self._read(src, sym, coin, tfs)
        except Exception:
            if src is self.hl: raise
            return self._read(self.hl, sym, coin, tfs)      # Binance didn't answer: the same coin from Hyperliquid, as the chart does

    def _read(self, src, sym, coin, tfs):
        from marketdata.hyperliquid import to_app
        with src.lock:
            c = src._coin(coin)
            for tf in sorted(tfs): src._sync(coin, c, tf)
            # a failed re-read keeps the old candles and the old time: the oldest read decides how fresh (and how final) they are
            at = min(c["synced"][tf] for tf in tfs)
            doc = {"_utc": at * 1000, sym: {tf: [[stamp(r[0])] + r[1:] for r in to_app(c["rows"][tf], tf)] for tf in tfs}}
        return E.Bars(doc), at

    def poll(self):
        """Read every wanted perp whose turn it is."""
        need = dict(self.wanted)
        every = max(EVERY, 20 * len(need))
        for sym, tfs in need.items():
            now = self.clock()
            if now - self.tried.get(sym, -1e12) < every and (sym not in self.got or self.got[sym][0].doc[sym].keys() >= tfs): continue
            self.tried[sym] = now
            try:
                got = self.read(sym, tfs)
                old = self.got.get(sym)
                if old and got[1] <= old[1] and got[0].doc[sym].keys() == old[0].doc[sym].keys():
                    self.err[sym] = "the price source didn't answer"
                    continue
                self.got[sym] = got
                self.err.pop(sym, None)
            except Exception as e:
                self.err[sym] = (str(e) or type(e).__name__)[:120]

    def start(self):
        def loop():
            while True:
                try: self.poll()
                except Exception as e: print("Perp prices: check failed:", repr(e), flush=True)
                time.sleep(2)
        threading.Thread(target=loop, daemon=True, name="perps").start()

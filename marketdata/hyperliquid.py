"""Hyperliquid perpetual futures for Market Desk (23 Dec 2026, DECISIONS T-49).

The list of perp markets and their candles, read from Hyperliquid's public market data (https://api.hyperliquid.xyz/info).
No account, wallet or key is needed or used: this module only reads prices. Standard library only.

It is a price source of its own, kept apart from the cTrader feed (live-feed/live_feed.py), so the same code can serve the
current Mac app (mac-app/server.py calls it) and a native rebuild later. Another exchange can be added as another module
with the same three calls:

    markets()       -> every listed perp, busiest first: id, coin, price, 24 h change, 24 h volume, max leverage, decimals
    chart(coin)     -> candles for 1m, 5m, 15m, 1H, 4H and D, in Market Desk's time convention (below)
    live(coin)      -> the last candles of each timeframe, with the running candle moved to the latest mid price

Time convention (the same as the cTrader files): a candle's time is its New York wall-clock time, written as if it were UTC
seconds. Daily candles are Hyperliquid's own (00:00 to 00:00 UTC) and are labelled with that UTC date. When New York's clocks
go back, the repeated hour's candles share times and are merged into one.

Hyperliquid allows 1200 request weight a minute from one address. This module keeps to BUDGET (900) and answers from what it
already holds when a request would go over, so the app never gets the address blocked.
"""
import bisect, datetime, json, re, threading, time, urllib.request

API = "https://api.hyperliquid.xyz/info"
SOURCE = "Hyperliquid"
PREFIX = "HL:"                      # Market Desk's id for a Hyperliquid perp: "HL:" + coin, e.g. "HL:BTC"
# app timeframe -> (Hyperliquid interval, seconds)
TF = {"m1": ("1m", 60), "m5": ("5m", 300), "m15": ("15m", 900), "h1": ("1h", 3600), "h4": ("4h", 14400), "d1": ("1d", 86400)}
# candles fetched the first time a coin is opened (about 1 day of 1m, 7 days of 5m, 21 days of 15m, like the cTrader feed)
DEPTH = {"m1": 1440, "m5": 2016, "m15": 2016, "h1": 1500, "h4": 1100, "d1": 1000}
TAIL_EVERY = 20       # seconds between re-reads of each timeframe's latest candles
MIDS_EVERY = 1        # seconds between reads of the latest mid prices (moves the running candle in between)
MARKETS_EVERY = 30    # seconds between reads of the market list
FORGET_AFTER = 600    # a coin nobody asked about for this long is dropped from memory
BUDGET = 900          # request weight per rolling minute (Hyperliquid's limit is 1200)
COIN_RE = re.compile(r"^[A-Za-z0-9]{1,24}$")


class Busy(Exception):
    """Reading now would go over the request budget, and nothing is held to answer with."""


def http_post(body, timeout=20):
    req = urllib.request.Request(API, data=json.dumps(body).encode("utf-8"),
                                 headers={"Content-Type": "application/json", "User-Agent": "MarketDesk/1.0"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode("utf-8"))


def ny_wall(utc_s):
    """New York wall clock for UTC seconds, as seconds (US daylight time: second Sunday of March 07:00 UTC to first Sunday
    of November 06:00 UTC). The same rule as mac-app/server.py."""
    u = datetime.datetime(1970, 1, 1) + datetime.timedelta(seconds=utc_s)
    y = u.year
    mar = datetime.datetime(y, 3, 8 + (6 - datetime.date(y, 3, 8).weekday()) % 7, 7)
    nov = datetime.datetime(y, 11, 1 + (6 - datetime.date(y, 11, 1).weekday()) % 7, 6)
    return int(utc_s) - (4 if mar <= u < nov else 5) * 3600


def num(v):
    try:
        f = float(v)
        return f if f == f else None
    except (TypeError, ValueError):
        return None


def decimals(s):
    """Decimal places written in a price string ("95123.5" -> 1, "0.004120" -> 5)."""
    s = str(s or "")
    return len(s.split(".")[1].rstrip("0")) if "." in s else 0


def to_app(rows, tf):
    """[[utc ms, o, h, l, c], ...] -> [[New York wall seconds, o, h, l, c], ...]; daily candles keep their UTC date."""
    out = []
    for r in rows:
        t = r[0] // 1000 if tf == "d1" else ny_wall(r[0] // 1000)
        if out and t <= out[-1][0]:
            if t == out[-1][0]:        # the repeated hour when clocks go back: one candle
                L = out[-1]
                L[2] = max(L[2], r[2]); L[3] = min(L[3], r[3]); L[4] = r[4]
            continue
        out.append([t, r[1], r[2], r[3], r[4]])
    return out


def merge(rows, new):
    """New candles into a list sorted by time: same time = replaced, newer = added."""
    for r in new:
        if not rows or r[0] > rows[-1][0]:
            rows.append(r)
        elif r[0] == rows[-1][0]:
            rows[-1] = r
        else:
            i = bisect.bisect_left([x[0] for x in rows], r[0])
            if i < len(rows) and rows[i][0] == r[0]:
                rows[i] = r
            else:
                rows.insert(i, r)
    return rows


class Hyperliquid:
    def __init__(self, post=None, clock=None, budget=BUDGET):
        self.post = post or http_post
        self.clock = clock or time.time
        self.budget = budget
        self.lock = threading.RLock()
        self.spent = []          # (time, weight) of the last minute's requests
        self.coins = {}          # coin -> {"rows": {tf: [[ms,o,h,l,c]]}, "synced": {tf: s}, "dec": n, "used": s}
        self.mk, self.mk_at = None, 0
        self.mids, self.mids_at = {}, 0

    # ---------------------------------------------------------------- requests, kept under the budget
    def _call(self, body, weight):
        now = self.clock()
        self.spent = [x for x in self.spent if now - x[0] < 60]
        if sum(w for _, w in self.spent) + weight > self.budget:
            raise Busy("Hyperliquid request budget used up for this minute")
        self.spent.append((now, weight))
        return self.post(body)

    def _candles(self, coin, tf, start_ms, end_ms, expect):
        j = self._call({"type": "candleSnapshot", "req": {"coin": coin, "interval": TF[tf][0],
                                                          "startTime": int(start_ms), "endTime": int(end_ms)}},
                       20 + expect // 60)
        rows, dec = [], 0
        for x in j or []:
            try:
                r = [int(x["t"]), float(x["o"]), float(x["h"]), float(x["l"]), float(x["c"])]
            except (KeyError, TypeError, ValueError):
                continue
            rows.append(r)
            dec = max(dec, decimals(x.get("c")))
        rows.sort(key=lambda r: r[0])
        return rows, dec

    # ---------------------------------------------------------------- market list
    def markets(self):
        with self.lock:
            now = self.clock()
            if self.mk is not None and now - self.mk_at < MARKETS_EVERY:
                return self.mk
            try:
                meta, ctxs = self._call({"type": "metaAndAssetCtxs"}, 20)
            except Exception:
                if self.mk is not None:
                    return self.mk
                raise
            out = []
            for u, c in zip(meta.get("universe") or [], ctxs or []):
                name = u.get("name")
                if not name or u.get("isDelisted") or not COIN_RE.match(name):
                    continue
                c = c or {}
                px = num(c.get("midPx")) or num(c.get("markPx"))
                prev = num(c.get("prevDayPx"))
                maxdec = max(0, 6 - int(u.get("szDecimals") or 0))
                out.append({"id": PREFIX + name, "coin": name, "px": px, "prev": prev,
                            "chg": round((px - prev) / prev * 100, 4) if px and prev else None,
                            "vol": num(c.get("dayNtlVlm")), "lev": u.get("maxLeverage"), "funding": num(c.get("funding")),
                            "dec": min(maxdec, max(decimals(c.get("midPx") or c.get("markPx")), decimals(c.get("prevDayPx"))))})
            out.sort(key=lambda m: -(m["vol"] or 0))
            self.mk, self.mk_at = out, now
            return out

    # ---------------------------------------------------------------- candles
    def _coin(self, coin):
        if not COIN_RE.match(str(coin or "")):
            raise ValueError("not a Hyperliquid coin name")
        now = self.clock()
        for k in [k for k, v in self.coins.items() if now - v["used"] > FORGET_AFTER]:
            del self.coins[k]
        c = self.coins.setdefault(coin, {"rows": {}, "synced": {}, "dec": 0, "used": now})
        c["used"] = now
        return c

    def _sync(self, coin, c, tf):
        """Loads a timeframe the first time, then re-reads its latest candles every TAIL_EVERY seconds. A failed read keeps
        what is held (the next call tries again)."""
        now = self.clock()
        step = TF[tf][1]
        rows = c["rows"].get(tf)
        if rows is not None and now - c["synced"].get(tf, 0) < TAIL_EVERY:
            return
        try:
            if not rows or (now - rows[-1][0] / 1000) / step > DEPTH[tf]:
                new, dec = self._candles(coin, tf, (now - (DEPTH[tf] + 1) * step) * 1000, now * 1000, DEPTH[tf])
                c["rows"][tf] = new
            else:
                n = int((now - rows[-1][0] / 1000) // step) + 2
                new, dec = self._candles(coin, tf, rows[-1][0], now * 1000, n)
                merge(rows, new)
                del rows[:max(0, len(rows) - int(DEPTH[tf] * 1.2))]
            c["dec"] = max(c["dec"], dec)
            c["synced"][tf] = now
        except Exception:
            if rows is None:
                c["rows"][tf] = None
                raise

    def _mids(self):
        now = self.clock()
        if now - self.mids_at >= MIDS_EVERY:
            try:
                j = self._call({"type": "allMids"}, 2)
                self.mids = {k: num(v) for k, v in (j or {}).items() if COIN_RE.match(k)}
                self.mids_at = now
            except Exception:
                pass
        return self.mids

    def _move(self, c, mid):
        """The running candle of each timeframe follows the latest mid price (a new candle starts on the hour etc.);
        the next re-read replaces it with Hyperliquid's own candle."""
        if not mid:
            return
        now = self.clock()
        for tf, rows in c["rows"].items():
            if not rows:
                continue
            step = TF[tf][1]
            b = int(now // step * step) * 1000
            L = rows[-1]
            if L[0] == b:
                L[2] = max(L[2], mid); L[3] = min(L[3], mid); L[4] = mid
            elif b > L[0]:
                rows.append([b, mid, mid, mid, mid])

    def chart(self, coin):
        """Every timeframe's candles for a coin. Raises if none at all could be read."""
        with self.lock:
            c = self._coin(coin)
            err = None
            for tf in TF:
                try:
                    self._sync(coin, c, tf)
                except Exception as e:
                    err = err or e
            if not any(c["rows"].get(tf) for tf in TF):
                del self.coins[coin]
                raise err or ValueError("Hyperliquid has no candles for " + coin)
            out = {"id": PREFIX + coin, "coin": coin, "source": SOURCE, "dec": c["dec"]}
            for tf in TF:
                out[tf] = to_app(c["rows"].get(tf) or [], tf)
            return out

    def live(self, coin, n=3):
        """The last n candles of each timeframe (the running one moved to the latest mid) and the mid price."""
        with self.lock:
            c = self._coin(coin)
            if not any(c["rows"].get(tf) for tf in TF):
                self.chart(coin)
            for tf in TF:
                if c["rows"].get(tf):
                    try:
                        self._sync(coin, c, tf)
                    except Exception:
                        pass
            mid = self._mids().get(coin)
            self._move(c, mid)
            tails = {tf: to_app((c["rows"].get(tf) or [])[-(n + 4):], tf)[-n:] for tf in TF}
            return {"id": PREFIX + coin, "coin": coin, "mid": mid, "dec": c["dec"], "tails": tails}

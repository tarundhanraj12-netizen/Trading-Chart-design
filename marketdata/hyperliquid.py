"""Hyperliquid perpetual futures for Market Desk (23 Dec 2026, DECISIONS T-49).

The list of perp markets and their candles, read from Hyperliquid's public market data (https://api.hyperliquid.xyz/info).
No account, wallet or key is needed or used: this module only reads prices. Standard library only.

It is a price source of its own, kept apart from the cTrader feed (live-feed/live_feed.py), so the same code can serve the
current Mac app (mac-app/server.py calls it) and a native rebuild later. Another exchange can be added as another module
with the same three calls:

    markets()       -> every listed perp: Hyperliquid's own (crypto) and its builder-deployed (HIP-3) markets, which carry
                       indices (Nasdaq 100, S&P 500), gold, oil and stocks; grouped, with plain names, search words, and
                       Tradeify Perps' markets marked
    chart(coin)     -> candles for 1m, 5m, 15m, 1H, 4H and D, in Market Desk's time convention (below)
    live(coin)      -> the last candles of each timeframe, with the running candle moved to the latest mid price

Time convention (the same as the cTrader files): a candle's time is its New York wall-clock time, written as if it were UTC
seconds. Daily candles are Hyperliquid's own (00:00 to 00:00 UTC) and are labelled with that UTC date. When New York's clocks
go back, the repeated hour's candles share times and are merged into one.

Hyperliquid allows 1200 request weight a minute from one address. This module keeps to BUDGET (900) and answers from what it
already holds when a request would go over, so the app never gets the address blocked.
"""
import bisect, datetime, json, re, threading, time, urllib.request
from concurrent.futures import ThreadPoolExecutor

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
# a coin: "BTC" on Hyperliquid's own perp market, or "<dex>:<NAME>" on a builder-deployed (HIP-3) market such as "xyz:XYZ100"
COIN_RE = re.compile(r"^(?:[a-z0-9]{1,16}:)?[A-Za-z0-9]{1,30}$")
DEXES_EVERY = 600     # seconds between reads of the list of perp markets (dexes)

# Tradeify Perps' markets (Tarun trades there), in its own order and names, from its help page "Markets and leverage"
# (help.tradeifyperps.co, read 23 Dec 2026). Its tickers are trade.xyz's on Hyperliquid (xyz:XYZ100 etc.); crypto is Hyperliquid's own.
# Check the page again when Tradeify adds or drops a market.
TRADEIFY = [
    ("Indices", "SP500", "S&P 500"), ("Indices", "XYZ100", "Nasdaq 100"),
    ("Commodities", "GOLD", "Gold"), ("Commodities", "CL", "WTI crude oil"), ("Commodities", "BRENTOIL", "Brent crude oil"),
    ("Commodities", "SILVER", "Silver"), ("Commodities", "COPPER", "Copper"), ("Commodities", "NATGAS", "Natural gas"),
    ("Commodities", "PLATINUM", "Platinum"),
    ("Crypto", "BTC", "BTC"), ("Crypto", "ETH", "ETH"), ("Crypto", "SOL", "SOL"), ("Crypto", "XRP", "XRP"), ("Crypto", "BNB", "BNB"),
    ("Crypto", "HYPE", "HYPE"), ("Crypto", "ZEC", "ZEC"),
    ("Stocks", "AAPL", "Apple"), ("Stocks", "MSFT", "Microsoft"), ("Stocks", "AMZN", "Amazon"), ("Stocks", "NVDA", "Nvidia"),
    ("Stocks", "GOOGL", "Alphabet (Google)"), ("Stocks", "META", "Meta"), ("Stocks", "SNDK", "SanDisk"), ("Stocks", "SPCX", "SpaceX"),
    ("Stocks", "MU", "Micron"), ("Stocks", "NBIS", "Nebius"), ("Stocks", "TSLA", "Tesla"), ("Stocks", "MSTR", "Strategy (MicroStrategy)"),
    ("Stocks", "INTC", "Intel"), ("Stocks", "MRVL", "Marvell"), ("Stocks", "HOOD", "Robinhood"), ("Stocks", "AMD", "AMD"),
    ("Stocks", "BABA", "Alibaba"), ("Stocks", "PLTR", "Palantir"), ("Stocks", "ORCL", "Oracle"), ("Stocks", "TSM", "TSMC"),
    ("Stocks", "AVGO", "Broadcom"), ("Stocks", "COIN", "Coinbase"), ("Stocks", "CRWV", "CoreWeave"),
]

# Builder-deployed markets list stock indices, commodities and more under their own tickers. These give the well-known ones a
# plain name, a group and the words he searches by (the app's own symbols and futures roots). Anything else on a builder market is
# "Stocks and more"; Hyperliquid's own market is "Crypto".
GROUPS = ("Indices", "Commodities", "FX", "Stocks and more", "Crypto")
KNOWN = [
    # group, name, short code, tickers it is listed under, extra search words
    ("Indices", "Nasdaq 100", "NQ", "XYZ100 US100 NDX NQ NAS100 NASDAQ NASDAQ100 USTECH TECH100 NDX100 USTEC", "QQQ"),
    ("Indices", "S&P 500", "ES", "SP500 US500 SPX ES SPX500 USA500", "SPY"),
    ("Indices", "Dow Jones 30", "YM", "US30 DJI DJIA YM DOW DOW30 WS30", "DIA"),
    ("Indices", "Russell 2000", "RTY", "US2000 RUT RTY RUSSELL RUSSELL2000", "IWM"),
    ("Indices", "Japan 225", "NK", "JP225 JPN225 NIKKEI NIKKEI225 N225 NKY", ""),
    ("Indices", "Korea 200", "K200", "KR200 KOSPI KOSPI200", ""),
    ("Indices", "Nifty 50", "NIFTY", "NIFTY NIFTY50", "india"),
    ("Indices", "Germany 40", "DAX", "DE40 GER40 DAX DAX40", ""),
    ("Indices", "UK 100", "FTSE", "UK100 FTSE FTSE100", ""),
    ("Indices", "Hong Kong 50", "HSI", "HK50 HSI HANGSENG", ""),
    ("Indices", "VIX", "VIX", "VIX", "volatility"),
    ("Commodities", "Gold", "GC", "GOLD XAU XAUUSD GC", ""),
    ("Commodities", "Silver", "SI", "SILVER XAG XAGUSD SI", ""),
    ("Commodities", "WTI crude oil", "CL", "CL OIL WTI USOIL CRUDE CRUDEOIL WTIOIL", ""),
    ("Commodities", "Brent crude oil", "BZ", "BRENTOIL BRENT UKOIL BZ", "oil"),
    ("Commodities", "Natural gas", "NG", "NATGAS NG NATURALGAS", "gas"),
    ("Commodities", "Heating oil", "HO", "HO HEATINGOIL", "oil"),
    ("Commodities", "Copper", "HG", "COPPER HG XCU", ""),
    ("Commodities", "Platinum", "PL", "PLATINUM XPT PL", ""),
    ("Commodities", "Palladium", "PA", "PALLADIUM XPD PA", ""),
    ("FX", "EUR/USD", "EUR", "EUR EURUSD", "euro"),
    ("FX", "GBP/USD", "GBP", "GBP GBPUSD", "pound"),
    ("FX", "USD/JPY", "JPY", "JPY USDJPY", "yen"),
    ("FX", "US dollar index", "DXY", "DXY USDX", "dollar"),
]
KNOWN_BY = {}
for _g, _n, _c, _tick, _extra in KNOWN:
    for _t in _tick.split():
        KNOWN_BY[_t] = (_g, _n, _c, _tick.split() + _extra.split())


def describe(coin):
    """{dex, ticker, group, name, short, find} for a coin; find = the words a search matches (lower case)."""
    dex, _, ticker = coin.rpartition(":")
    t = ticker.upper()
    k = None
    if dex:
        k = KNOWN_BY.get(t)
        for end in ("USDC", "USDT", "USD"):
            if not k and t.endswith(end) and t[:-len(end)] in KNOWN_BY:
                k = KNOWN_BY[t[:-len(end)]]
    if k:
        group, name, short, words = k
    else:
        group, name, short, words = ("Stocks and more" if dex else "Crypto"), ticker, ticker, []
    find = " ".join(dict.fromkeys(w.lower() for w in [ticker, coin, dex, name, short] + words + name.split() if w))
    return {"dex": dex, "ticker": ticker, "group": group, "name": name, "short": short, "find": find}


def tradeify(markets):
    """Marks the markets Tradeify Perps offers (m["tradeify"] = its place in Tradeify's list, its name as m["name"]) and returns
    the Tradeify names with no market on Hyperliquid now. Crypto is Hyperliquid's own; the rest is trade.xyz's (xyz) first, then
    any other builder market with the same ticker, busiest first."""
    by = {}
    for m in markets:
        by.setdefault(m["ticker"].upper(), []).append(m)
    missing = []
    for i, (group, ticker, name) in enumerate(TRADEIFY):
        L = by.get(ticker, [])
        if group == "Crypto":
            L = [m for m in L if not m["dex"]]
        else:
            L = sorted((m for m in L if m["dex"]), key=lambda m: (m["dex"] != "xyz", -(m["vol"] or 0)))
        if not L:
            missing.append(name)
            continue
        m = L[0]
        m["tradeify"] = i
        m["tgroup"] = group
        if m["name"] == m["ticker"]:
            m["name"] = name
        m["find"] = " ".join(dict.fromkeys(m["find"].split() + name.lower().replace("(", "").replace(")", "").split() + ["tradeify"]))
    return missing


class Busy(Exception):
    """Reading now would go over the request budget, and nothing is held to answer with."""


def http_post(body, timeout=20):
    req = urllib.request.Request(API, data=json.dumps(body).encode("utf-8"),
                                 headers={"Content-Type": "application/json", "User-Agent": "MarketDesk/1.0"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        b = r.read()
    try:
        return json.loads(b.decode("utf-8"))
    except ValueError:                       # a block page or portal, not a price answer
        raise OSError("not a price answer")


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
    SOURCE = SOURCE
    def __init__(self, post=None, clock=None, budget=BUDGET):
        self.post = post or http_post
        self.clock = clock or time.time
        self.budget = budget
        self.lock = threading.RLock()
        self.blim = threading.Lock()     # guards the budget (first loads read several timeframes at once)
        self.spent = []          # (time, weight) of the last minute's requests
        self.coins = {}          # coin -> {"rows": {tf: [[ms,o,h,l,c]]}, "synced": {tf: s}, "dec": n, "used": s}
        self.mk, self.mk_at = None, 0
        self.mids, self.mids_at = {}, {}     # mids per dex ("" = Hyperliquid's own market)
        self.dexes, self.dexes_at, self.full = None, 0, {}
        self.missing = []

    # ---------------------------------------------------------------- requests, kept under the budget
    def _spend(self, weight):
        with self.blim:
            now = self.clock()
            self.spent = [x for x in self.spent if now - x[0] < 60]
            if sum(w for _, w in self.spent) + weight > self.budget:
                raise Busy("request budget used up for this minute")
            self.spent.append((now, weight))

    def _call(self, body, weight):
        self._spend(weight)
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
    def _dexes(self):
        """Names of the builder-deployed perp markets, in Hyperliquid's order (its own market first, as "")."""
        now = self.clock()
        if self.dexes is None or now - self.dexes_at >= DEXES_EVERY:
            try:
                j = self._call({"type": "perpDexs"}, 20)
                L = [d for d in (j or [])[1:] if isinstance(d, dict)]
                self.dexes = [""] + [d.get("name") or "" for d in L]
                self.full = {d.get("name"): d.get("fullName") or "" for d in L}
                self.dexes_at = now
            except Exception:
                if self.dexes is None:
                    self.dexes = [""]
        return self.dexes

    def _metas(self):
        """[(dex, meta, asset contexts)] for every perp market: one allPerpMetas read, or one read per market if that fails."""
        dexes = self._dexes()
        try:
            j = self._call({"type": "allPerpMetas"}, 20)
            if isinstance(j, list) and j and isinstance(j[0], list):
                return [(dexes[i] if i < len(dexes) else "", p[0], p[1]) for i, p in enumerate(j) if isinstance(p, list) and len(p) == 2]
        except Busy:
            raise
        except Exception:
            pass
        out = []
        for d in dexes:
            try:
                m, c = self._call({"type": "metaAndAssetCtxs", "dex": d} if d else {"type": "metaAndAssetCtxs"}, 20)
                out.append((d, m, c))
            except Exception:
                if not d:
                    raise
        return out

    def markets(self):
        """Every listed perp, on Hyperliquid's own market (crypto) and on every builder-deployed market (indices, commodities,
        stocks), grouped (Indices, Commodities, FX, Stocks and more, Crypto) and busiest first within a group. Tradeify Perps'
        markets are marked (see tradeify); self.missing names those with no market now."""
        with self.lock:
            now = self.clock()
            if self.mk is not None and now - self.mk_at < MARKETS_EVERY:
                return self.mk
            try:
                metas = self._metas()
            except Exception:
                if self.mk is not None:
                    return self.mk
                raise
            out = []
            for dex, meta, ctxs in metas:
                for u, c in zip((meta or {}).get("universe") or [], ctxs or []):
                    name = u.get("name") or ""
                    if dex and name and ":" not in name:
                        name = dex + ":" + name
                    if not name or u.get("isDelisted") or not COIN_RE.match(name):
                        continue
                    c = c or {}
                    px = num(c.get("midPx")) or num(c.get("markPx"))
                    prev = num(c.get("prevDayPx"))
                    maxdec = max(0, 6 - int(u.get("szDecimals") or 0))
                    m = {"id": PREFIX + name, "coin": name, "px": px, "prev": prev,
                         "chg": round((px - prev) / prev * 100, 4) if px and prev else None,
                         "vol": num(c.get("dayNtlVlm")), "lev": u.get("maxLeverage"), "funding": num(c.get("funding")),
                         "dec": min(maxdec, max(decimals(c.get("midPx") or c.get("markPx")), decimals(c.get("prevDayPx"))))}
                    m.update(describe(name))
                    m["venue"] = self.full.get(m["dex"]) or m["dex"] or "Hyperliquid"
                    out.append(m)
            out.sort(key=lambda m: (GROUPS.index(m["group"]), -(m["vol"] or 0)))
            self.missing = tradeify(out)
            self.mk, self.mk_at = out, now
            return out

    # ---------------------------------------------------------------- candles
    def _coin(self, coin):
        if not COIN_RE.match(str(coin or "")):
            raise ValueError("not a perp market name")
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

    def _mids(self, dex=""):
        """Latest mid prices of one perp market, keyed by coin ("xyz:XYZ100" on a builder market)."""
        now = self.clock()
        if now - self.mids_at.get(dex, 0) >= MIDS_EVERY:
            try:
                j = self._call({"type": "allMids", "dex": dex} if dex else {"type": "allMids"}, 2)
                m = {}
                for k, v in (j or {}).items():
                    k = k if not dex or ":" in k else dex + ":" + k
                    if COIN_RE.match(k):
                        m[k] = num(v)
                self.mids[dex] = m
                self.mids_at[dex] = now
            except Exception:
                pass
        return self.mids.get(dex, {})

    def _mid(self, coin):
        return self._mids(coin.rpartition(":")[0]).get(coin)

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
            first = [tf for tf in TF if not c["rows"].get(tf)]
            if len(first) > 1:                     # a first load reads its timeframes at once, not one after another
                now = self.clock()

                def get(tf):
                    step = TF[tf][1]
                    return self._candles(coin, tf, (now - (DEPTH[tf] + 1) * step) * 1000, now * 1000, DEPTH[tf])
                with ThreadPoolExecutor(max_workers=len(first)) as ex:
                    futs = {tf: ex.submit(get, tf) for tf in first}
                for tf, f in futs.items():
                    try:
                        new, dec = f.result()
                        c["rows"][tf] = new
                        c["dec"] = max(c["dec"], dec)
                        c["synced"][tf] = now
                    except Exception as e:
                        err = err or e
            for tf in TF:
                if tf in first and len(first) > 1:
                    continue
                try:
                    self._sync(coin, c, tf)
                except Exception as e:
                    err = err or e
            if not any(c["rows"].get(tf) for tf in TF):
                del self.coins[coin]
                raise err or ValueError("no candles for " + coin)
            out = {"id": PREFIX + coin, "coin": coin, "source": self.SOURCE, "dec": c["dec"]}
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
            mid = self._mid(coin)
            self._move(c, mid)
            tails = {tf: to_app((c["rows"].get(tf) or [])[-(n + 4):], tf)[-n:] for tf in TF}
            return {"id": PREFIX + coin, "coin": coin, "mid": mid, "dec": c["dec"], "tails": tails}

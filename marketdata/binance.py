"""Crypto perps from Binance USD-M futures public market data (23 Dec 2026, DECISIONS T-52). No account or key.

Tarun asked to move off Hyperliquid where something better exists ("it doesnt seem convininet and has a budget and sometime
doesnt even loads on time"; prices may differ a little, "the structure should remains the same"). Binance's futures klines are
fast, go back years and allow 2400 request weight a minute. Same calls and candle shapes as hyperliquid.Hyperliquid, which this
reuses (cache, re-reads, running candle, New York times); only the requests differ. A coin keeps its Market Desk id ("HL:BTC").

    symbols()       -> Binance perp symbols that are trading, e.g. {"BTCUSDT", "1000PEPEUSDT"}
    has(coin)       -> its Binance symbol for a coin ("BTC" -> "BTCUSDT", "kPEPE" -> "1000PEPEUSDT"), or ""
    chart(coin), live(coin) as in hyperliquid.py
"""
import json, threading, time, urllib.parse, urllib.request

from . import hyperliquid as hl

API = "https://fapi.binance.com"
SOURCE = "Binance"
BUDGET = 1800         # request weight per rolling minute (Binance allows 2400)
SYMBOLS_EVERY = 6 * 3600
PRICE_EVERY = 1


DOWN_FOR = 300        # after a failed read, crypto goes to Hyperliquid for 5 minutes


def http_get(path, params, timeout=6):
    url = API + path + ("?" + urllib.parse.urlencode(params) if params else "")
    req = urllib.request.Request(url, headers={"User-Agent": "MarketDesk/1.0"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        b = r.read()
    try:
        return json.loads(b.decode("utf-8"))
    except ValueError:                       # a block page or portal, not a price answer
        raise OSError("not a price answer")


def kline_weight(limit):
    return 1 if limit < 100 else 2 if limit < 500 else 5 if limit <= 1000 else 10


class Binance(hl.Hyperliquid):
    SOURCE = SOURCE

    def __init__(self, get=None, clock=None, budget=BUDGET):
        super().__init__(post=lambda body: None, clock=clock, budget=budget)
        self._get = get or http_get
        self.slock = threading.Lock()
        self.down_at = -1e9      # when a read last failed
        self.syms, self.syms_at = None, 0
        self.prices = {}       # symbol -> (time, price)

    def get(self, path, params):
        try:
            return self._get(path, params)
        except Exception:
            self.down_at = self.clock()
            raise

    def down(self):
        return self.clock() - self.down_at < DOWN_FOR

    def symbols(self):
        with self.slock:
            now = self.clock()
            if self.syms is None or now - self.syms_at >= SYMBOLS_EVERY:
                try:
                    self._spend(1)
                    j = self.get("/fapi/v1/exchangeInfo", None)
                    self.syms = {s["symbol"] for s in (j or {}).get("symbols") or []
                                 if s.get("status") == "TRADING" and s.get("contractType") == "PERPETUAL" and s.get("quoteAsset") == "USDT"}
                    self.syms_at = now
                except Exception:
                    if self.syms is None:
                        self.syms = set()
                    self.syms_at = now - SYMBOLS_EVERY + 300      # try again in 5 minutes; meanwhile crypto comes from Hyperliquid
            return self.syms

    def has(self, coin):
        """Binance symbol for a Hyperliquid main-market coin, or "" (builder markets such as xyz:XYZ100 are never here)."""
        coin = str(coin or "")
        if ":" in coin or not hl.COIN_RE.match(coin):
            return ""
        syms = self.symbols()
        base = ("1000" + coin[1:]) if coin[:1] == "k" and coin[1:2].isupper() else coin.upper()
        sym = base + "USDT"
        return sym if sym in syms else ""

    def _candles(self, coin, tf, start_ms, end_ms, expect):
        sym = self.has(coin)
        if not sym:
            raise ValueError("no Binance market for " + coin)
        rows, dec, t = [], 0, int(start_ms)
        while t <= end_ms:
            lim = int(min(1500, max(2, (end_ms - t) // (hl.TF[tf][1] * 1000) + 2)))
            self._spend(kline_weight(lim))
            j = self.get("/fapi/v1/klines", {"symbol": sym, "interval": hl.TF[tf][0], "startTime": t, "endTime": int(end_ms), "limit": lim})
            if not j:
                break
            for x in j:
                try:
                    r = [int(x[0]), float(x[1]), float(x[2]), float(x[3]), float(x[4])]
                except (IndexError, TypeError, ValueError):
                    continue
                rows.append(r)
                dec = max(dec, hl.decimals(x[4]))
            nxt = int(j[-1][0]) + hl.TF[tf][1] * 1000
            if len(j) < lim or nxt <= t:
                break
            t = nxt
        rows.sort(key=lambda r: r[0])
        out = []
        for r in rows:                      # one candle per time
            if out and out[-1][0] == r[0]:
                out[-1] = r
            else:
                out.append(r)
        return out, dec

    def _mid(self, coin):
        sym = self.has(coin)
        if not sym:
            return None
        now = self.clock()
        p = self.prices.get(sym)
        if p and now - p[0] < PRICE_EVERY:
            return p[1]
        try:
            self._spend(1)
            v = hl.num((self.get("/fapi/v1/ticker/price", {"symbol": sym}) or {}).get("price"))
            if v:
                self.prices[sym] = (now, v)
            return v
        except Exception:
            return p[1] if p else None

    def markets(self):
        raise NotImplementedError("the market list comes from hyperliquid.Hyperliquid")

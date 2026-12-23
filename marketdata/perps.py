"""Which source each perp's candles come from (23 Dec 2026, DECISIONS T-52).

The market list (names, groups, his prop firm's markets) is still read from Hyperliquid, which lists every market. Candles:
- crypto that Binance lists as a perp: Binance (fast, deep history, loose limits); Hyperliquid if Binance can't answer;
- everything else (stocks, silver, copper, platinum, natural gas, Brent, other builder markets): Hyperliquid;
- the Nasdaq 100, S&P 500, gold, WTI and FX perps chart from his own cTrader files in the app itself (see M38), so they never ask here
  unless those files are missing.
Same three calls as each source: markets(), chart(coin), live(coin); plus status() for a quick check.
"""
from . import hyperliquid as hl
from . import binance as bn

V = 2                 # the app checks this to tell an old server (one that needs restarting) from a new one
Busy = hl.Busy


class Perps:
    def __init__(self, hyper=None, binance=None):
        self.hl = hyper or hl.Hyperliquid()
        self.bn = binance or bn.Binance()
        self.errors = {}

    def _src(self, coin):
        """Binance for crypto it lists, unless a read from it failed in the last 5 minutes."""
        return self.bn if not self.bn.down() and self.bn.has(coin) else self.hl

    def markets(self):
        L = self.hl.markets()
        for m in L:
            m["src"] = "b" if not self.bn.down() and self.bn.has(m["coin"]) else "h"
        return L

    def _go(self, coin, call):
        if not hl.COIN_RE.match(str(coin or "")):
            raise ValueError("not a perp market name")
        src = self._src(coin)
        try:
            out = call(src)
            self.errors.pop(src.SOURCE, None)
            return out
        except (ValueError, Busy):
            raise
        except Exception as e:
            self.errors[src.SOURCE] = "%s: %s" % (type(e).__name__, str(e)[:160])
            if src is self.hl:
                raise
            return call(self.hl)                      # Binance down or blocked: the same coin from Hyperliquid

    def chart(self, coin):
        return self._go(coin, lambda s: s.chart(coin))

    def live(self, coin):
        out = self._go(coin, lambda s: s.live(coin))
        if self.bn.down() and self.bn.has(coin) and out.get("mid") is None:
            return self._go(coin, lambda s: s.live(coin))   # its re-reads failed just now: the same coin from Hyperliquid
        return out

    @property
    def missing(self):
        return self.hl.missing

    def status(self):
        return {"v": V, "errors": dict(self.errors)}

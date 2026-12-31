"""Tests for marketdata/candle_store.py and GET /api/history in mac-app/server.py (T-54, 23 Dec 2026).

A fake Hyperliquid answers instead of the real one, and every store is a temporary file (nothing goes over the network or into ~).

    python3 -m unittest discover -s tests/marketdata -v
"""
import datetime, importlib.util, json, os, shutil, sys, tempfile, threading, unittest, urllib.request, warnings

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def load(name, rel):
    spec = importlib.util.spec_from_file_location(name, os.path.join(ROOT, rel))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


CS = load("cs_under_test", "marketdata/candle_store.py")
HL = load("hl_for_store", "marketdata/hyperliquid.py")
LF = load("lf_for_store", "live-feed/live_feed.py")
from test_hyperliquid import Fake, FakeBinance  # noqa: E402  the same fake Hyperliquid as the perps tests

DAY = 86400


def utc(*a):
    return int(datetime.datetime(*a, tzinfo=datetime.timezone.utc).timestamp())


class Clock:
    def __init__(self, t): self.t = t
    def __call__(self): return self.t


class Tmp(unittest.TestCase):
    def setUp(self):
        warnings.simplefilter("ignore", ResourceWarning)     # stores are left open, as the server does
        self.tmp = tempfile.mkdtemp()

    def tearDown(self):
        shutil.rmtree(self.tmp)


class StoreBasics(Tmp):
    def test_put_replaces_by_time_and_reads_in_order(self):
        s = CS.Store(os.path.join(self.tmp, "x", "perps.db"))
        s.put("BTC", "m1", [[120, 3, 4, 2, 3.5], [60, 1, 2, 0.5, 1.5]])
        s.put("BTC", "m1", [[120, 3, 5, 1, 4.5]])
        self.assertEqual(s.rows("BTC", "m1"), [[60, 1, 2, 0.5, 1.5], [120, 3, 5, 1, 4.5]])
        self.assertEqual(s.span("BTC", "m1"), (60, 120, 2))
        self.assertEqual(s.span("ETH", "m1"), (None, None, 0))
        s.set("BTC", "m1", "back", 60)
        self.assertEqual(s.get("BTC", "m1", "back"), 60)
        self.assertEqual(s.get("BTC", "m5", "back", "none"), "none")

    def test_another_process_can_read_while_one_writes(self):
        p = os.path.join(self.tmp, "forex.db")
        w = CS.Store(p)
        w.put("EURUSD", "m1", [[60, 1, 2, 0, 1]])
        r = CS.Store(p, readonly=True)
        w.put("EURUSD", "m1", [[120, 1, 2, 0, 1]])
        self.assertEqual(r.span("EURUSD", "m1")[2], 2)
        with self.assertRaises(Exception):
            r.put("EURUSD", "m1", [[180, 1, 2, 0, 1]])

    def test_new_york_time_and_daylight_saving(self):
        self.assertEqual(CS.ny_wall(utc(2026, 12, 15, 13, 0)), utc(2026, 12, 15, 8, 0))      # winter: 5 hours
        self.assertEqual(CS.ny_wall(utc(2026, 7, 15, 12, 0)), utc(2026, 7, 15, 8, 0))        # summer: 4 hours
        self.assertEqual(CS.ny_wall(utc(2026, 3, 8, 7, 0)), utc(2026, 3, 8, 3, 0))           # clocks go forward at 07:00 UTC
        self.assertEqual(CS.ny_wall(utc(2026, 11, 1, 5, 59)), utc(2026, 11, 1, 1, 59))
        self.assertEqual(CS.ny_wall(utc(2026, 11, 1, 6, 0)), utc(2026, 11, 1, 1, 0))         # and back at 06:00 UTC
        for t in range(utc(2026, 1, 1), utc(2027, 1, 1), 3 * 3607):                            # the same as hyperliquid.py's rule
            self.assertEqual(CS.ny_wall(t), HL.ny_wall(t))

    def test_to_app_merges_the_repeated_hour(self):
        a = utc(2026, 11, 1, 5, 0)
        rows = CS.to_app([[a, 1, 2, 0, 1], [a + 3600, 1, 3, 0.5, 2]], "h1")
        self.assertEqual(rows, [[utc(2026, 11, 1, 1, 0), 1, 3, 0, 2]])
        self.assertEqual(CS.to_app([[a, 100000, 200000, 50000, 150000]], "d1", 100000, 5), [[a, 1.0, 2.0, 0.5, 1.5]])


class Answer(Tmp):
    def forex(self):
        LF.HIST = os.path.join(self.tmp, "forex.db")
        w = LF.Store(LF.HIST)
        w.set("EURUSD", "", "digits", 5)
        w.set("NQ", "", "digits", 1)
        return w

    def test_forex_from_the_live_feeds_store(self):
        w = self.forex()
        now = utc(2026, 12, 15, 13, 0)
        w.put("EURUSD", "m1", [[now - 40 * DAY, 108000, 108010, 107990, 108005], [now - 60, 108123, 108130, 108100, 108111]])
        w.put("EURUSD", "m15", [[now - 300 * DAY, 107000, 107010, 106990, 107005], [now - 900, 108000, 108010, 107990, 108005]])
        w.put("NQ", "m5", [[now - 300, 2608050000, 2608100000, 2608000000, 2608060000]])
        h = CS.History(self.tmp)
        a = h.answer("EURUSD")
        self.assertEqual(a["tfs"]["m1"], [[CS.ny_wall(now - 40 * DAY), 1.08, 1.0801, 1.0799, 1.08005], [CS.ny_wall(now - 60), 1.08123, 1.0813, 1.081, 1.08111]])
        self.assertEqual(len(a["tfs"]["m15"]), 2)
        self.assertEqual(a["held"]["m1"], [now - 40 * DAY, now - 60, 2])
        self.assertEqual(a["first"]["m1"], now - 40 * DAY)
        self.assertIsNone(a["more"]["m1"])
        self.assertTrue(a["filling"])                          # nothing marked done yet
        self.assertNotIn("m5", a["tfs"])
        self.assertEqual(h.answer("NQ")["tfs"]["m5"], [[CS.ny_wall(now - 300), 26080.5, 26081.0, 26080.0, 26080.6]])
        self.assertEqual(h.answer("GBPUSD")["tfs"], {})

    def test_forex_daily_candles_take_the_trading_days_date(self):
        w = self.forex()
        d = utc(2026, 12, 14, 22, 0)                           # cTrader's day opens 17:00 New York (22:00 UTC in winter)
        w.put("EURUSD", "d1", [[d, 108000, 108100, 107900, 108050], [utc(2026, 7, 13, 21, 0), 1, 1, 1, 1]])
        a = CS.History(self.tmp).answer("EURUSD")
        self.assertEqual([r[0] for r in a["tfs"]["d1"]], [utc(2026, 7, 14), utc(2026, 12, 15)])
        w.put("EURUSD", "h4", [[utc(2026, 12, 14, 22, 0), 1, 1, 1, 1]])
        self.assertEqual(CS.History(self.tmp).answer("EURUSD")["tfs"]["h4"][0][0], utc(2026, 12, 14, 17, 0))

    def test_pages_back_from_the_newest(self):
        w = self.forex()
        t0 = utc(2026, 1, 5, 0, 0)
        w.put("EURUSD", "m1", [[t0 + i * 60, 108000 + i, 108000 + i, 108000 + i, 108000 + i] for i in range(12000)])
        for tf in CS.TFS:
            w.set("EURUSD", tf, "done", 1)
        h = CS.History(self.tmp)
        a = h.answer("EURUSD")
        self.assertEqual(len(a["tfs"]["m1"]), CS.PAGE0)
        self.assertEqual(a["first"]["m1"], t0 + 7000 * 60)
        self.assertEqual(a["more"]["m1"], t0 + 7000 * 60)
        self.assertFalse(a["filling"])
        p = h.answer("EURUSD", "m1", a["more"]["m1"], 4000)
        self.assertEqual(len(p["rows"]), 4000)
        self.assertEqual(p["rows"][-1][0], CS.ny_wall(t0 + 6999 * 60))
        self.assertEqual((p["first"], p["more"]), (t0 + 3000 * 60, t0 + 3000 * 60))
        p = h.answer("EURUSD", "m1", p["more"])                 # 20000 asked for, 3000 left
        self.assertEqual((len(p["rows"]), p["first"], p["more"]), (3000, t0, None))
        self.assertEqual(h.answer("EURUSD", "m1", t0)["rows"], [])
        self.assertEqual(len(h.answer("EURUSD", "m1", None, 10 ** 9)["rows"]), 12000)       # at most 50000 a page
        with self.assertRaises(ValueError):
            h.answer("EURUSD", "m2", t0)

    def test_nothing_kept_yet(self):
        h = CS.History(os.path.join(self.tmp, "none"))
        self.assertEqual(h.answer("EURUSD"), {"sym": "EURUSD", "tfs": {}, "first": {}, "more": {}, "held": {}, "filling": False})
        self.assertEqual(h.answer("HL:BTC")["tfs"], {})
        self.assertEqual(h.answer("HL:BTC", "m1", 123)["rows"], [])
        self.assertFalse(os.path.exists(os.path.join(self.tmp, "none")))
        with self.assertRaises(ValueError):
            h.answer("")

    def test_perps_every_timeframe(self):
        s = CS.Store(os.path.join(self.tmp, "perps.db"))
        now = utc(2026, 12, 15, 13, 0)
        for tf, st in CS.STEP.items():
            s.put("xyz:XYZ100", tf, [[now - st, 25000.5, 25010, 24990, 25001.25]])
        a = CS.History(self.tmp).answer("HL:xyz:XYZ100")
        self.assertEqual(sorted(a["tfs"]), sorted(CS.STEP))
        self.assertEqual(a["tfs"]["m15"], [[CS.ny_wall(now - 900), 25000.5, 25010, 24990, 25001.25]])
        self.assertEqual(a["tfs"]["d1"], [[now - DAY, 25000.5, 25010, 24990, 25001.25]])      # a perp's day keeps its UTC date


class Collector(Tmp):
    """The collector reads from the source the chart uses (marketdata/perps.py): Binance for BTC and ETH, Hyperliquid for the rest."""
    def make(self, t=None, share=CS.SHARE):
        load("md_server_pkg_for_store", "mac-app/server.py")          # registers the marketdata package, as the server does
        hlm, bnm, pm = (sys.modules["marketdata." + n] for n in ("hyperliquid", "binance", "perps"))
        self.clock = Clock(t or utc(2026, 12, 15, 13, 0, 30))
        self.fake, self.bget = Fake(self.clock), FakeBinance(self.clock)
        self.hl = hlm.Hyperliquid(post=self.fake, clock=self.clock)
        self.bn = bnm.Binance(get=self.bget, clock=self.clock)
        self.p = pm.Perps(self.hl, self.bn)
        self.store = CS.Store(os.path.join(self.tmp, "perps.db"))
        self.c = CS.PerpsCollector(self.p, self.store, clock=self.clock, share=share)
        return self.c

    def reads(self):
        return [(b["req"]["coin"], b["req"]["interval"], b["req"]["startTime"] // 1000) for b in self.fake.calls if b["type"] == "candleSnapshot"]

    def klines(self):
        return [(c[1]["interval"], c[1]["startTime"] // 1000) for c in self.bget.calls if c[0] == "/fapi/v1/klines"]

    def until_done(self, n=200):
        for _ in range(n):
            ok, made = self.c.run_once()
            if ok and not made:
                return
            if not ok:
                self.clock.t += 61
        raise AssertionError("still reading")

    def test_nothing_opened_nothing_read(self):
        c = self.make()
        self.assertEqual(c.run_once(), (True, 0))
        self.assertEqual(self.reads() + self.klines(), [])

    def test_hyperliquid_coin_is_filled_back_to_its_limit(self):
        c = self.make(share=10 ** 6)
        c.opened("xyz:TSLA")
        self.until_done()
        R = self.reads()
        self.assertEqual(sorted(r[1] for r in R), sorted(["1m", "5m", "15m", "1h", "4h", "1d"]))
        for coin, iv, start in R:
            self.assertEqual(start, int(self.clock() - 5000 * CS.STEP[{"1m": "m1", "5m": "m5", "15m": "m15", "1h": "h1", "4h": "h4", "1d": "d1"}[iv]]))
        self.assertEqual(self.store.span("xyz:TSLA", "m1")[2], 5000)
        self.assertGreater(self.store.span("xyz:TSLA", "m15")[1] - self.store.span("xyz:TSLA", "m15")[0], 52 * DAY)
        self.assertEqual(self.klines(), [])
        self.assertEqual(c.kept(), ["xyz:TSLA"])
        self.assertTrue(all(self.store.get("xyz:TSLA", tf, "done") for tf in CS.TFS))   # Hyperliquid serves nothing older
        self.assertFalse(CS.History(self.tmp).answer("HL:xyz:TSLA")["filling"])
        self.fake.calls.clear()
        self.clock.t += 600
        self.assertEqual(c.run_once(), (True, 0))           # nothing more until the hour is up

    def test_binance_coin_is_filled_back_to_the_window(self):
        old = dict(CS.BACK)
        CS.BACK.update({"m1": 30 * DAY, "m5": 60 * DAY, "m15": 90 * DAY, "h1": 400 * DAY, "h4": 900 * DAY, "d1": 3000 * DAY})
        self.addCleanup(CS.BACK.update, old)
        c = self.make(share=10 ** 6)
        c.opened("BTC")
        self.until_done()
        self.assertEqual(self.reads(), [])                  # crypto comes from Binance only
        now = self.clock()
        for tf in CS.TFS:
            a, b, n = self.store.span("BTC", tf)
            self.assertLessEqual(a, now - CS.BACK[tf] + CS.STEP[tf], tf)
            self.assertEqual(n, (b - a) // CS.STEP[tf] + 1, tf + ": no hole")
            self.assertTrue(self.store.get("BTC", tf, "done"))
        self.assertGreater(self.store.span("BTC", "m1")[2], 30 * 1440 - 2)

    def test_catch_up_starts_at_the_newest_candle_and_the_store_grows(self):
        c = self.make(share=10 ** 6)
        c.opened("xyz:TSLA")
        self.until_done()
        n0, new0 = self.store.span("xyz:TSLA", "m1")[2], self.store.span("xyz:TSLA", "m1")[1]
        self.fake.calls.clear()
        self.clock.t += 2 * 3600
        self.until_done()
        m1 = [r for r in self.reads() if r[1] == "1m"][0]
        self.assertEqual(m1[2], new0)
        self.assertEqual(self.store.span("xyz:TSLA", "m1")[2], n0 + 120)      # nothing dropped: the store keeps growing
        self.fake.calls.clear()
        self.clock.t += 4 * DAY                               # the server was off: only Hyperliquid's latest 5000 can be read
        self.until_done()
        m1 = [r for r in self.reads() if r[1] == "1m"][0]
        self.assertEqual(m1[2], int(self.clock() - 5000 * 60))

    def test_the_budget_share_comes_first(self):
        c = self.make(share=0.12)                              # 108 of Hyperliquid's 900
        c.opened("xyz:TSLA")
        ok, made = c.run_once()
        self.assertFalse(ok)
        self.assertEqual(len(self.reads()), 1)
        self.assertLessEqual(sum(w for _, w in self.hl.spent), 108)
        self.clock.t += 61
        c.run_once()
        self.assertEqual(len(self.reads()), 2)

    def test_binance_failure_reads_from_hyperliquid_meanwhile(self):
        c = self.make(share=10 ** 6)
        self.bn.symbols()
        self.bget.down = True
        c.opened("BTC")
        c.run_once()                                          # the first read fails; Binance is counted down for 5 minutes
        c.run_once()
        self.assertTrue(self.reads())                         # then the coin is read from Hyperliquid
        self.assertTrue(all(r[0] == "BTC" for r in self.reads()))

    def test_a_coin_that_fails_does_not_stop_the_others(self):
        c = self.make(share=10 ** 6)
        real = self.fake.__call__

        def post(body):
            if body.get("req", {}).get("coin") == "xyz:BAD":
                raise OSError("unknown coin")
            return real(body)
        self.hl.post = post
        c.opened("xyz:BAD"); c.opened("xyz:AAPL")
        self.until_done()
        self.assertEqual(self.store.span("xyz:AAPL", "h1")[2], 5000)
        self.assertEqual(self.store.span("xyz:BAD", "h1")[2], 0)
        self.assertIn("xyz:BAD", c.err)
        n = len(self.fake.calls)
        c.run_once()
        self.assertEqual(len(self.fake.calls), n)            # and it isn't asked again for 10 minutes

    def test_a_coin_not_opened_for_30_days_is_left(self):
        c = self.make(share=10 ** 6)
        c.opened("xyz:TSLA")
        c.run_once()
        self.clock.t += 31 * DAY
        self.assertEqual(c.kept(), [])

    def test_does_not_hold_the_charts_lock_while_reading(self):
        c = self.make(share=10 ** 6)
        seen = []
        real = self.fake.__call__

        def post(body):
            got = self.hl.lock.acquire(blocking=False)
            seen.append(got)
            if got: self.hl.lock.release()
            return real(body)
        self.hl.post = post
        c.opened("xyz:TSLA")
        t = threading.Thread(target=c.run_once); t.start(); t.join(30)
        self.assertTrue(seen and all(seen))


class ChartFirst(Tmp):
    """DH1: the perp on the chart is filled first, and no coin can hold up the others."""
    make, klines, reads = Collector.make, Collector.klines, Collector.reads
    GOOD = ["xyz:G%02d" % n for n in range(10)]

    def held(self, coin):
        return {tf for tf in CS.TFS if self.store.span(coin, tf)[2]}

    def chart(self, coin, *a, **k):
        """As the page does: /api/perps/chart keeps the coin, then its history is read."""
        self.c.opened(coin)
        self.c.focus(coin, *a, **k)

    def passes(self, n, until=lambda: False):
        for i in range(n):
            if not i % 10 and until():
                return
            ok, made = self.c.run_once()
            self.clock.t += 3 if (made or not ok) else 60          # as loop() waits

    def silent(self, *dead):
        """The source answers these coins (or (coin, interval) pairs) with no candles."""
        post = self.hl.post

        def answer(body):
            q = body.get("req") or {}
            if body.get("type") == "candleSnapshot" and (q["coin"] in dead or (q["coin"], q["interval"]) in dead):
                self.fake.calls.append(body)
                return []
            return post(body)
        self.hl.post = answer

    def done(self, coins):
        return sum(all(self.store.get(x, tf, "done") for tf in CS.TFS) for x in coins)

    def real_time(self):
        self.c.clock = self.hl.clock = self.bn.clock = self.fake.clock = self.bget.clock = __import__("time").time

    def test_the_charts_coin_is_read_before_coins_opened_earlier(self):
        c = self.make()
        for n in range(40):
            c.opened("xyz:C%02d" % n)
        self.chart("ETH")
        order = []
        for src, name in ((self.hl, "HL"), (self.bn, "BN")):
            def read(coin, *a, _r=src._candles, **k):
                order.append(coin)
                return _r(coin, *a, **k)
            src._candles = read
        c.run_once()
        self.assertEqual(self.held("ETH"), set(CS.TFS))       # in the very first pass, although it was opened last
        self.assertEqual(order[:6], ["ETH"] * 6)              # and nothing else was read before it

    def test_the_charts_coin_is_filled_to_the_end_first(self):
        c = self.make()
        c.opened("BTC")
        self.chart("xyz:TSLA")
        for _ in range(400):
            self.passes(1)
            if self.done(["xyz:TSLA"]):
                break
        self.assertEqual((self.done(["xyz:TSLA"]), self.done(["BTC"])), (1, 0))

    def test_coins_not_read_yet_go_before_other_back_fills(self):
        c = self.make(share=10 ** 6)
        c.opened("BTC")
        c.run_once()
        c.opened("ETH")
        before = len(self.klines())
        c.run_once()
        self.assertEqual(self.held("ETH"), set(CS.TFS))
        first = [x for x in self.bget.calls if x[0] == "/fapi/v1/klines"][before]
        self.assertEqual(first[1]["symbol"], "ETHUSDT")

    def test_every_coin_gets_a_turn(self):
        c = self.make()
        coins = ["xyz:C%02d" % n for n in range(12)]
        for x in coins:
            c.opened(x)
        self.passes(600, lambda: all(self.held(x) == set(CS.TFS) for x in coins))
        self.assertEqual([x for x in coins if self.held(x) != set(CS.TFS)], [])

    def test_a_charts_coin_with_an_empty_timeframe_does_not_hold_up_the_others(self):
        c = self.make()
        self.silent(("xyz:ILQ", "1m"))
        for x in self.GOOD:
            c.opened(x)
        self.chart("xyz:ILQ")
        start = self.clock.t
        self.passes(600, lambda: self.done(self.GOOD) == 10)
        self.assertEqual(self.done(self.GOOD), 10)
        asked = len([r for r in self.reads() if r[:2] == ("xyz:ILQ", "1m")])
        self.assertLessEqual(asked, (self.clock.t - start) // CS.RETRY_EMPTY + 1)     # once an hour, not every pass

    def test_a_source_that_stops_short_of_now_is_not_asked_over_and_over(self):
        c = self.make(share=10 ** 6)
        self.chart("ETH")
        c.run_once()
        get, asked = self.bn.get, []

        def stopped(path, params):
            if path == "/fapi/v1/klines" and params["symbol"] == "ETHUSDT":
                asked.append(params["interval"])
                return []
            return get(path, params)
        self.bn.get = stopped
        self.clock.t += 30 * DAY                              # more than one read's worth behind, and nothing comes
        for x in self.GOOD:
            c.opened(x)
        start = self.clock.t
        self.passes(200)
        self.assertEqual([x for x in self.GOOD if self.held(x) != set(CS.TFS)], [])
        self.assertLessEqual(asked.count("1m"), (self.clock.t - start) // CS.RETRY_EMPTY + 1)     # once an hour

    def test_coins_that_answer_empty_do_not_block_the_rest(self):
        c = self.make()
        self.silent("xyz:NOPE1", "xyz:NOPE2")
        for x in self.GOOD:
            c.opened(x)
        for _ in range(3):
            c.run_once()
            self.clock.t += 61
        for x in ("xyz:NOPE1", "xyz:NOPE2"):
            c.opened(x)
        self.passes(800, lambda: self.done(self.GOOD) == 10)
        self.assertEqual(self.done(self.GOOD), 10)
        hour = [r for r in self.reads() if r[0] == "xyz:NOPE1"]
        self.assertLess(len(hour), 4 * (self.clock.t - utc(2026, 12, 15, 13)) / 3600 + 8)     # 15m to daily once an hour, not every pass
        self.assertEqual([r for r in hour if r[1] in ("5m", "1m")], [])

    def test_a_dormant_coin_with_no_15m_or_1h_still_gets_the_rest(self):
        c = self.make()
        self.silent(("xyz:OLDY", "15m"), ("xyz:OLDY", "1h"))
        c.opened("xyz:OLDY")
        for x in self.GOOD:
            c.opened(x)
        self.passes(600, lambda: self.held("xyz:OLDY") == {"m1", "m5", "h4", "d1"})
        self.assertEqual(self.held("xyz:OLDY"), {"m1", "m5", "h4", "d1"})

    def test_two_new_hyperliquid_charts_in_a_minute_both_get_every_timeframe(self):
        c = self.make()
        for coin in ("xyz:TSLA", "xyz:AAPL"):
            out = self.p.chart(coin)                          # the chart's own load
            self.assertEqual([tf for tf in CS.TFS if not out.get(tf)], [], coin)
            self.chart(coin)
            c.run_once()
            self.clock.t += 20

    def test_a_new_coin_on_the_chart_is_read_even_when_the_share_is_spent(self):
        c = self.make()
        self.bn.spent.append((self.clock(), int(self.bn.budget * 0.6)))     # other back-fills used the collector's half
        c.opened("BTC")
        self.chart("ETH")
        c.run_once()
        self.assertEqual(self.held("ETH"), set(CS.TFS))
        self.assertEqual(self.held("BTC"), set())

    def test_the_first_answer_of_a_new_coin_has_candles(self):
        c = self.make()
        self.real_time()
        for n in range(30):
            c.opened("xyz:C%02d" % n)
        c.start()
        try:
            self.chart("ETH", wait=10)
            self.assertIn("m15", self.held("ETH"))
        finally:
            c.stop = True

    def test_a_page_of_older_candles_waits_for_the_back_fill(self):
        c = self.make()
        self.real_time()
        c.opened("ETH")
        c.run_once()                                       # the first candles only
        oldest = self.store.span("ETH", "m15")[0]
        c.start()
        try:
            c.focus("ETH", 10, "m15", str(oldest))
            self.assertLess(self.store.span("ETH", "m15")[0], oldest)
        finally:
            c.stop = True

    def test_a_page_the_source_cannot_bring_is_not_held_the_full_wait(self):
        import time
        c = self.make()
        self.real_time()
        c.opened("ETH")
        c.run_once()
        oldest = str(self.store.span("ETH", "m15")[0])
        self.bget.down, self.fake.down = True, True
        c.start()
        try:
            for _ in range(2):                             # the failing read itself, then while it is left alone
                t = time.monotonic()
                c.focus("ETH", 20, "m15", oldest)
                self.assertLess(time.monotonic() - t, 5)
        finally:
            c.stop = True

    def test_only_a_few_answers_are_held_at_a_time(self):
        import time
        c = self.make()
        c.running = True                                   # no thread: nothing ever arrives
        c.opened("ETH")
        for _ in range(CS.HOLDS):
            c.holds.acquire()
        t = time.monotonic()
        c.focus("ETH", 20)
        self.assertLess(time.monotonic() - t, 1)

    def test_a_name_that_is_not_kept_is_not_stored(self):
        c = self.make()
        for name in ("../x y", "A" * 60, "NOSUCHCOIN", "xyz:NOPE"):
            c.focus(name, wait=5)
            c.focus(name, 5, "m15", "1")
        self.assertEqual((c.kept(), c.focused), ([], ""))
        with self.store.lock:
            self.assertEqual(self.store.db.execute("SELECT COUNT(*) FROM meta").fetchone()[0], 0)


class GapsFirst(Tmp):
    """DH2: a timeframe with nothing stored is read before any back-fill goes deeper, and filling back goes coarse to fine."""
    make, klines, reads = Collector.make, Collector.klines, Collector.reads
    silent, real_time, passes, done, GOOD = ChartFirst.silent, ChartFirst.real_time, ChartFirst.passes, ChartFirst.done, ChartFirst.GOOD
    held, chart = ChartFirst.held, ChartFirst.chart
    LONG = {"h1", "h4", "d1"}

    def old(self, *coins):
        """As the code before DH1 left them: 15m, 5m and 1m stored and caught up, no 1H, 4H or D."""
        now = self.clock()
        for coin in coins:
            self.c.opened(coin)
            self.store.set(coin, "", "tried", 1)
            for tf in ("m15", "m5", "m1"):
                t = int(now - 10 * DAY)
                self.store.put(coin, tf, [[t, 1, 2, 0.5, 1.5]])
                self.store.set(coin, tf, "back", t)
                self.store.set(coin, tf, "synced", int(now))
        self.c.urgent = []

    def asked(self):
        """(symbol, interval, is it older than what was held) of each Binance read."""
        now = self.clock()
        return [(c[1]["symbol"], c[1]["interval"], c[1]["startTime"] // 1000 < now - 10 * DAY)
                for c in self.bget.calls if c[0] == "/fapi/v1/klines"]

    def test_the_charts_coin_gets_its_missing_timeframes_on_the_next_pass(self):
        c = self.make()
        self.old("BTC", "ETH")
        self.c.focus("ETH")
        c.run_once()
        self.assertEqual(self.held("ETH"), set(CS.TFS))
        symbols = [a[0] for a in self.asked()]
        self.assertEqual(symbols[0], "ETHUSDT")
        self.assertNotIn("BTCUSDT", symbols[:symbols.index("ETHUSDT") + 1])

    def test_every_coins_missing_timeframes_come_before_any_deeper_back_fill(self):
        c = self.make(share=10 ** 6)
        self.old("BTC", "ETH")
        self.passes(200)
        self.assertEqual((self.held("BTC"), self.held("ETH")), (set(CS.TFS), set(CS.TFS)))
        A = self.asked()
        for symbol in ("BTCUSDT", "ETHUSDT"):
            first = [i for i, a in enumerate(A) if a[0] == symbol and a[1] in ("1h", "4h", "1d")][:3]
            deeper = [i for i, a in enumerate(A) if a[1] in ("15m", "5m", "1m")]
            self.assertTrue(deeper)
            self.assertLess(max(first), deeper[0], symbol)

    def test_filling_back_goes_coarse_to_fine(self):
        old = dict(CS.BACK)
        CS.BACK.update({"m1": 30 * DAY, "m5": 60 * DAY, "m15": 200 * DAY, "h1": 700 * DAY, "h4": 2000 * DAY, "d1": 9000 * DAY})
        self.addCleanup(CS.BACK.update, old)
        c = self.make(share=10 ** 6)
        c.opened("BTC")
        c.run_once()                                     # the first candles
        fine_before = {tf: self.store.span("BTC", tf)[0] for tf in ("m15", "m5", "m1")}
        for _ in range(50):
            c.run_once()
            now = {tf: self.store.span("BTC", tf)[0] for tf in ("m15", "m5", "m1")}
            if now != fine_before:
                break
            self.clock.t += 3
        self.assertNotEqual(now, fine_before)
        for tf in CS.LONG:                               # D, 4H and 1H were full before 15m, 5m or 1m went further back
            self.assertLessEqual(self.store.span("BTC", tf)[0], self.clock() - CS.BACK[tf] + DAY, tf)

    def test_the_chart_waiting_for_15m_is_not_made_to_wait_for_the_long_ones(self):
        c = self.make(share=10 ** 6)
        c.opened("BTC")
        c.run_once()
        oldest = self.store.span("BTC", "m15")[0]
        c.focus("BTC", 0, "m15", str(oldest))
        c.run_once()
        self.assertLess(self.store.span("BTC", "m15")[0], oldest)

    def test_the_first_answer_of_a_coin_with_gaps_is_held_until_they_are_in(self):
        c = self.make()
        self.real_time()
        self.old("ETH")
        c.start()
        try:
            self.chart("ETH", wait=10)
            self.assertLessEqual(self.LONG, self.held("ETH"))
        finally:
            c.stop = True

    def test_gaps_the_source_cannot_fill_do_not_starve_the_back_fill(self):
        c = self.make()
        dead = ["xyz:N%02d" % n for n in range(30)]
        self.silent(*dead)
        for x in dead + self.GOOD:
            c.opened(x)
        self.passes(1200, lambda: self.done(self.GOOD) == 10)
        self.assertEqual(self.done(self.GOOD), 10)
        for _ in range(60):                                    # hours later, each has been asked twice ahead of the rest
            self.clock.t += CS.RETRY_EMPTY + 1
            c.run_once()
        self.clock.t += CS.RETRY_EMPTY + 1
        self.assertEqual([x for x in dead if c.gaps(x)], [])   # and from then on waits its turn
        self.assertEqual([r for r in self.reads() if r[0] in dead and r[1] in ("5m", "1m")], [])


    def test_a_full_hyperliquid_budget_does_not_stop_binance_coins(self):
        c = self.make()
        for n in range(20):
            c.opened("xyz:C%02d" % n)
        self.old("ETH")
        ok, made = c.run_once()
        self.assertFalse(ok)                               # Hyperliquid's share is used up ...
        self.assertEqual(self.held("ETH"), set(CS.TFS))    # ... and ETH, from Binance, was still read in that pass

    def test_binance_coins_are_read_while_the_charts_hyperliquid_coin_fills(self):
        c = self.make()
        self.old("ETH")
        self.chart("xyz:TSLA")
        ok, made = c.run_once()
        self.assertEqual(self.held("ETH"), set(CS.TFS))                    # not waiting for the next pass
        self.assertLessEqual(self.LONG, self.held("xyz:TSLA"))

    def test_an_outage_does_not_put_missing_timeframes_behind_the_back_fill(self):
        c = self.make()
        self.old("ETH")
        self.bget.down, self.fake.down = True, True
        for _ in range(CS.FIRST_FAILS - 1):               # half an hour without an answer from anywhere
            c.run_once()
            self.clock.t += 601
        self.assertEqual(set(c.gaps("ETH")), self.LONG)
        self.bget.down, self.fake.down = False, False
        c.run_once()
        self.assertEqual(self.held("ETH"), set(CS.TFS))

    def test_a_coin_that_always_fails_while_others_answer_waits_its_turn(self):
        c = self.make()
        post = self.hl.post

        def answer(body):
            if (body.get("req") or {}).get("coin") == "xyz:BAD":
                raise OSError("unknown coin")
            return post(body)
        self.hl.post = answer
        c.opened("xyz:BAD")
        for n in range(6):
            c.opened("xyz:G%02d" % n)                      # something else answers between BAD's tries
            for _ in range(11):
                c.run_once()
                self.clock.t += 61
        self.clock.t += 601                                # not just left alone for now
        self.assertEqual(c.gaps("xyz:BAD"), [])

    def test_too_many_requests_is_not_held_against_a_coin(self):
        c = self.make()
        post = self.hl.post

        def answer(body):
            if (body.get("req") or {}).get("coin") == "xyz:BUSY":
                e = OSError("too many requests")
                e.code = 429
                raise e
            return post(body)
        self.hl.post = answer
        c.opened("xyz:BUSY")
        for n in range(6):
            c.opened("xyz:G%02d" % n)
            for _ in range(11):
                c.run_once()
                self.clock.t += 61
        self.assertIn(("Hyperliquid", "xyz:BUSY", "d1"), c.failed)     # it was asked ...
        self.clock.t += 601
        self.assertIn("d1", c.gaps("xyz:BUSY"))            # ... and is still ahead of the back-fill

    def test_the_answer_is_held_for_missing_timeframes_while_15m_is_left_alone(self):
        c = self.make()
        self.real_time()
        self.old("ETH")
        self.store.set("ETH", "m15", "retry", int(__import__("time").time()) + 600)
        c.start()
        try:
            self.chart("ETH", wait=10)
            self.assertLessEqual(self.LONG, self.held("ETH"))
        finally:
            c.stop = True

    def test_a_long_timeframe_due_a_catch_up_still_goes_before_filling_15m(self):
        c = self.make(share=10 ** 6)
        c.opened("BTC")
        c.run_once()
        before = [self.store.span("BTC", tf)[0] for tf in ("m15", "m5", "m1")]
        for tf in CS.LONG:
            self.store.set("BTC", tf, "synced", 0)
        c.run_once()
        self.assertEqual([self.store.span("BTC", tf)[0] for tf in ("m15", "m5", "m1")], before)


    def timed(self, seconds=3):
        """Every read takes this long on the fake clock. Returns the list of coins read, in order."""
        order = []
        for src in (self.hl, self.bn):
            def read(coin, *a, _r=src._candles):
                order.append(coin)
                self.clock.t += seconds
                return _r(coin, *a)
            src._candles = read
        return order

    def test_the_other_source_holds_the_charts_coin_up_by_one_read_at_most(self):
        c = self.make()
        order = self.timed()
        others = ["xyz:H%02d" % n for n in range(30)]
        for x in others:
            c.opened(x)
        self.chart("ETH")
        self.passes(40)
        mine = [i for i, coin in enumerate(order) if coin == "ETH"]
        self.assertGreater(len(mine), 40)
        self.assertLessEqual(max(b - a - 1 for a, b in zip(mine, mine[1:])), 1)
        self.assertGreater(len(set(order) - {"ETH"}), 3)         # and they are still being read

    def test_the_other_sources_turn_moves_on_without_a_budget_running_out(self):
        c = self.make(share=10 ** 6)
        others = ["xyz:H%02d" % n for n in range(8)]
        for x in others:
            c.opened(x)
        for _ in range(30):                                      # a minute apart: Hyperliquid's own budget refills
            c.run_once()
            self.clock.t += 61
        self.assertEqual([x for x in others if self.held(x) != set(CS.TFS)], [])
        order = self.timed()
        for x in others:                                         # all due a catch-up
            for tf in CS.TFS:
                self.store.set(x, tf, "synced", 0)
        self.chart("ETH")
        self.passes(16)
        self.assertEqual(set(others) - set(order), set())

    def test_coins_that_only_ever_fail_do_not_hold_their_source_for_good(self):
        c = self.make()
        post, dead = self.hl.post, ["xyz:B%02d" % n for n in range(30)]

        def answer(body):
            if (body.get("req") or {}).get("coin") in dead:
                raise OSError("HTTP 500")
            return post(body)
        self.hl.post = answer
        for x in dead + self.GOOD:
            c.opened(x)
        self.passes(3000, lambda: all(self.held(x) == set(CS.TFS) for x in self.GOOD))
        self.assertEqual([x for x in self.GOOD if self.held(x) != set(CS.TFS)], [])
        self.clock.t += 601
        self.assertEqual([x for x in dead if c.gaps(x)], [])


class Api(Tmp):
    def test_history_route(self):
        os.environ["MD_HISTORY_DIR"] = self.tmp
        os.environ["MD_PERPS_OFF"] = "1"
        try:
            CS2 = load("cs_env", "marketdata/candle_store.py")
            self.assertEqual(CS2.DIR, self.tmp)
            srv = load("md_server_history", "mac-app/server.py")
        finally:
            del os.environ["MD_HISTORY_DIR"], os.environ["MD_PERPS_OFF"]
        s = CS.Store(os.path.join(self.tmp, "perps.db"))
        s.put("BTC", "m5", [[utc(2026, 12, 15, 13, 0), 1, 2, 0.5, 1.5]])
        httpd = srv.ThreadingHTTPServer(("127.0.0.1", 0), srv.H)
        port = httpd.server_address[1]
        threading.Thread(target=httpd.serve_forever, daemon=True).start()
        try:
            def get(q, **headers):
                req = urllib.request.Request("http://127.0.0.1:%d/api/history?%s" % (port, q), headers=headers)
                try:
                    with urllib.request.urlopen(req, timeout=10) as r:
                        return r.status, json.loads(r.read())
                except urllib.error.HTTPError as e:
                    return e.code, json.loads(e.read())
            code, j = get("sym=HL%3ABTC")
            self.assertEqual(code, 200)
            self.assertEqual(j["tfs"]["m5"], [[utc(2026, 12, 15, 8, 0), 1, 2, 0.5, 1.5]])
            code, j = get("sym=HL%3ABTC&tf=m5&before=" + str(utc(2026, 12, 15, 13, 0) + 1))
            self.assertEqual((code, len(j["rows"]), j["more"]), (200, 1, None))
            code, j = get("sym=HL%3ABTC&tf=m5&before=abc")
            self.assertEqual(code, 400)
            code, j = get("sym=EURUSD")
            self.assertEqual((code, j["tfs"]), (200, {}))
            code, j = get("sym=")
            self.assertEqual(code, 400)
            self.assertIsNone(srv.HIST_PERPS)          # without the perps source nothing is collected
            asked = []                                  # DH1: a perp's history request puts that perp first
            srv.HIST_PERPS = type("P", (), {"focus": lambda _, coin, wait=0, tf=None, before=None: asked.append((coin, tf, before))})()
            get("sym=HL%3ABTC"); get("sym=HL%3ABTC&tf=m5&n=600")            # the connector's reads: no browser's mark
            page = {"Sec-Fetch-Site": "same-origin"}
            get("sym=HL%3ABTC", **dict(page, **{"X-MD-Reader": "picture"}))    # its chart pictures
            get("sym=HL%3ABTC", **{"Sec-Fetch-Site": "none"})
            self.assertEqual(asked, [])
            get("sym=HL%3AETH", **page); get("sym=HL%3Axyz%3AAMD&tf=m15&before=1", **page); get("sym=EURUSD", **page)
            self.assertEqual(asked, [("ETH", None, None), ("xyz:AMD", "m15", "1")])
        finally:
            httpd.shutdown(); httpd.server_close()


if __name__ == "__main__":
    unittest.main()

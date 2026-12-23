"""Tests for marketdata/hyperliquid.py and the /api/perps/ routes in mac-app/server.py (T-49, 23 Dec 2026).

A fake Hyperliquid answers instead of the real one (made-up prices; nothing goes over the network).

    python3 -m unittest discover -s tests/marketdata -v
"""
import datetime, importlib.util, json, os, threading, unittest, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def load(name, rel):
    spec = importlib.util.spec_from_file_location(name, os.path.join(ROOT, rel))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


HL = load("hl_under_test", "marketdata/hyperliquid.py")
STEP = {"1m": 60, "5m": 300, "15m": 900, "1h": 3600, "4h": 14400, "1d": 86400}


def utc(*a):
    return int(datetime.datetime(*a, tzinfo=datetime.timezone.utc).timestamp())


class Fake:
    """Answers like api.hyperliquid.xyz/info. Candles exist every step up to the clock's time; price = 100 + minutes / 1000."""
    def __init__(self, clock):
        self.clock, self.calls, self.down, self.no_all = clock, [], False, False

    def px(self, t):
        return 100 + (t // 60) % 100000 / 1000.0

    def __call__(self, body):
        self.calls.append(body)
        if self.down:
            raise OSError("network down")
        k = body["type"]
        if k == "perpDexs":
            return [None, {"name": "xyz", "fullName": "trade.xyz"}, {"name": "flx", "fullName": "Felix"}]
        if k == "allPerpMetas":
            if self.no_all:
                raise OSError("unknown type")
            return [self({"type": "metaAndAssetCtxs"}), self({"type": "metaAndAssetCtxs", "dex": "xyz"}),
                    self({"type": "metaAndAssetCtxs", "dex": "flx"})]
        if k == "metaAndAssetCtxs" and body.get("dex") == "xyz":
            names = ["XYZ100", "SP500", "GOLD", "CL", "TSLA", "AAPL", "JP225"]
            return [{"universe": [{"name": "xyz:" + n, "szDecimals": 2, "maxLeverage": 10} for n in names]},
                    [{"midPx": "25451.0", "prevDayPx": "25000.0", "dayNtlVlm": str(1000 * (len(names) - i))} for i in range(len(names))]]
        if k == "metaAndAssetCtxs" and body.get("dex") == "flx":
            return [{"universe": [{"name": "GOLD", "szDecimals": 2, "maxLeverage": 10}]},   # written without its dex, as a test
                    [{"midPx": "4300.5", "prevDayPx": "4290.0", "dayNtlVlm": "99999999.0"}]]
        if k == "metaAndAssetCtxs":
            return [{"universe": [{"name": "ETH", "szDecimals": 4, "maxLeverage": 25},
                                  {"name": "BTC", "szDecimals": 5, "maxLeverage": 40},
                                  {"name": "OLD", "szDecimals": 1, "maxLeverage": 3, "isDelisted": True},
                                  {"name": "kPEPE", "szDecimals": 0, "maxLeverage": 10}]},
                    [{"midPx": "3400.5", "markPx": "3400.4", "prevDayPx": "3300.0", "dayNtlVlm": "500000000.0", "funding": "0.0000125"},
                     {"midPx": "95123.0", "markPx": "95120.0", "prevDayPx": "96000.0", "dayNtlVlm": "900000000.0", "funding": "0.00001"},
                     {"midPx": "1.0", "prevDayPx": "1.0", "dayNtlVlm": "999999999999.0"},
                     {"midPx": "0.012345", "markPx": None, "prevDayPx": "0.012", "dayNtlVlm": "1000.0"}]]
        if k == "allMids":
            if body.get("dex") == "xyz":
                return {"XYZ100": "25460.0", "SP500": "6900.25"}
            return {"BTC": "95200.5", "ETH": "3401.0", "@107": "1.0"}
        if k == "candleSnapshot":
            r = body["req"]
            step = STEP[r["interval"]]
            end = min(r["endTime"] // 1000, int(self.clock()))
            t = -(-(r["startTime"] // 1000) // step) * step
            out = []
            while t <= end:
                p = self.px(t)
                out.append({"t": t * 1000, "T": (t + step) * 1000 - 1, "s": r["coin"], "i": r["interval"],
                            "o": "%.3f" % p, "h": "%.3f" % (p + 1), "l": "%.3f" % (p - 1), "c": "%.3f" % (p + 0.5), "v": "1.0", "n": 3})
                t += step
            return out[-5000:]
        raise AssertionError("unexpected request %r" % body)


class FakeBinance:
    """Answers like fapi.binance.com: BTCUSDT, ETHUSDT, 1000PEPEUSDT trade; klines every step, at most `limit` per answer."""
    def __init__(self, clock):
        self.clock, self.calls, self.down = clock, [], False

    def __call__(self, path, params):
        self.calls.append((path, dict(params or {})))
        if self.down:
            raise OSError("blocked")
        if path == "/fapi/v1/exchangeInfo":
            return {"symbols": [{"symbol": s, "status": "TRADING", "contractType": "PERPETUAL", "quoteAsset": "USDT"}
                                for s in ("BTCUSDT", "ETHUSDT", "1000PEPEUSDT")] +
                               [{"symbol": "OLDUSDT", "status": "SETTLING", "contractType": "PERPETUAL", "quoteAsset": "USDT"},
                                {"symbol": "BTCUSDT_260327", "status": "TRADING", "contractType": "CURRENT_QUARTER", "quoteAsset": "USDT"}]}
        if path == "/fapi/v1/ticker/price":
            return {"symbol": params["symbol"], "price": "95300.10"}
        if path == "/fapi/v1/klines":
            step = STEP[params["interval"]]
            end = min(params["endTime"] // 1000, int(self.clock()))
            t = -(-(params["startTime"] // 1000) // step) * step
            out = []
            while t <= end and len(out) < params["limit"]:
                out.append([t * 1000, "100.5", "101.5", "99.5", "100.75", "1", (t + step) * 1000 - 1])
                t += step
            return out
        raise AssertionError(path)


class Clock:
    def __init__(self, t):
        self.t = t

    def __call__(self):
        return self.t


class Module(unittest.TestCase):
    def setUp(self):
        self.clock = Clock(utc(2026, 12, 23, 6, 0, 30))
        self.fake = Fake(self.clock)
        self.hl = HL.Hyperliquid(post=self.fake, clock=self.clock)

    def test_ny_wall(self):
        self.assertEqual(HL.ny_wall(utc(2026, 12, 23, 12, 0)), utc(2026, 12, 23, 7, 0))   # winter: UTC-5
        self.assertEqual(HL.ny_wall(utc(2026, 7, 1, 12, 0)), utc(2026, 7, 1, 8, 0))       # summer: UTC-4
        self.assertEqual(HL.ny_wall(utc(2026, 3, 8, 6, 59)), utc(2026, 3, 8, 1, 59))      # just before clocks go forward
        self.assertEqual(HL.ny_wall(utc(2026, 3, 8, 7, 0)), utc(2026, 3, 8, 3, 0))

    def test_markets(self):
        L = self.hl.markets()
        ids = [m["id"] for m in L]
        self.assertNotIn("HL:OLD", ids)                                               # delisted left out
        self.assertEqual([m["group"] for m in L], sorted((m["group"] for m in L), key=HL.GROUPS.index))
        btc = next(m for m in L if m["id"] == "HL:BTC")
        self.assertEqual((btc["coin"], btc["px"], btc["prev"], btc["lev"], btc["group"]), ("BTC", 95123.0, 96000.0, 40, "Crypto"))
        self.assertAlmostEqual(btc["chg"], (95123 - 96000) / 96000 * 100, places=3)
        self.assertEqual(btc["dec"], 0)                                               # "95123.0": no decimals written
        self.assertEqual(next(m for m in L if m["id"] == "HL:kPEPE")["dec"], 6)       # "0.012345"
        self.assertEqual([m["id"] for m in L if m["group"] == "Crypto"], ["HL:BTC", "HL:ETH", "HL:kPEPE"])   # busiest first
        self.hl.markets(); n = len(self.fake.calls)
        self.hl.markets(); self.assertEqual(len(self.fake.calls), n)                  # held for 30 s
        self.clock.t += 31; self.fake.down = True
        self.assertEqual(self.hl.markets(), L)                                        # a failed read keeps the list

    def test_builder_markets_named_and_grouped(self):
        L = {m["id"]: m for m in self.hl.markets()}
        nq, es, cl = L["HL:xyz:XYZ100"], L["HL:xyz:SP500"], L["HL:xyz:CL"]
        self.assertEqual((nq["name"], nq["group"], nq["dex"], nq["ticker"], nq["short"], nq["venue"]),
                         ("Nasdaq 100", "Indices", "xyz", "XYZ100", "NQ", "trade.xyz"))
        for w in ("nq", "us100", "nasdaq", "xyz100"):
            self.assertIn(w, nq["find"].split())
        self.assertEqual((es["name"], es["short"]), ("S&P 500", "ES"))
        self.assertTrue({"es", "us500", "spx"} <= set(es["find"].split()))
        self.assertEqual((cl["name"], cl["group"]), ("WTI crude oil", "Commodities"))
        self.assertTrue({"oil", "usoil", "wti"} <= set(cl["find"].split()))
        self.assertEqual(L["HL:flx:GOLD"]["coin"], "flx:GOLD")                        # a dex's name added when the list leaves it out
        self.assertEqual(L["HL:flx:GOLD"]["name"], "Gold")
        self.assertEqual(L["HL:xyz:JP225"]["name"], "Japan 225")
        self.assertEqual(L["HL:xyz:TSLA"]["group"], "Stocks and more")
        self.assertEqual(sum(1 for c in self.fake.calls if c["type"] == "allPerpMetas"), 1)

    def test_tradeify(self):
        L = {m["id"]: m for m in self.hl.markets()}
        self.assertEqual(L["HL:xyz:SP500"]["tradeify"], 0)                            # Tradeify's own order
        self.assertEqual(L["HL:xyz:XYZ100"]["tradeify"], 1)
        self.assertEqual(L["HL:xyz:GOLD"]["tradeify"], 2)                             # trade.xyz's gold, though Felix's is busier
        self.assertNotIn("tradeify", L["HL:flx:GOLD"])
        self.assertEqual((L["HL:xyz:TSLA"]["name"], L["HL:xyz:AAPL"]["name"]), ("Tesla", "Apple"))
        self.assertIn("tesla", L["HL:xyz:TSLA"]["find"].split())
        self.assertIn("tradeify", L["HL:BTC"]["find"].split())
        self.assertNotIn("tradeify", L["HL:kPEPE"])
        self.assertEqual(len(HL.TRADEIFY), 39)                                   # its help page lists 39
        self.assertIn("Silver", self.hl.missing)                                      # not in the fake lists
        self.assertIn("SOL", self.hl.missing)
        self.assertNotIn("Nasdaq 100", self.hl.missing)
        self.assertEqual(len(self.hl.missing) + sum(1 for m in L.values() if "tradeify" in m), 39)

    def test_markets_without_allperpmetas(self):
        self.fake.no_all = True
        ids = [m["id"] for m in self.hl.markets()]
        self.assertIn("HL:xyz:XYZ100", ids)
        self.assertIn("HL:BTC", ids)
        self.assertEqual(sorted(c.get("dex", "") for c in self.fake.calls if c["type"] == "metaAndAssetCtxs"), ["", "flx", "xyz"])

    def test_builder_coin_chart_and_live(self):
        j = self.hl.chart("xyz:XYZ100")
        self.assertEqual(j["id"], "HL:xyz:XYZ100")
        self.assertTrue(all(c["req"]["coin"] == "xyz:XYZ100" for c in self.fake.calls if c["type"] == "candleSnapshot"))
        self.clock.t += 1
        j = self.hl.live("xyz:XYZ100")
        self.assertEqual(j["mid"], 25460.0)                                           # that market's own mids (dex "xyz")
        self.assertIn({"type": "allMids", "dex": "xyz"}, self.fake.calls)
        with self.assertRaises(ValueError):
            self.hl.chart("xyz:../x")

    def test_chart_times_and_shape(self):
        j = self.hl.chart("BTC")
        self.assertEqual(sorted(k for k in j if k in HL.TF), sorted(HL.TF))
        self.assertEqual((j["id"], j["source"], j["dec"]), ("HL:BTC", "Hyperliquid", 3))
        last = j["m15"][-1]
        self.assertEqual(last[0], utc(2026, 12, 23, 1, 0))                            # 06:00 UTC = 01:00 New York (winter)
        self.assertEqual(len(last), 5)
        self.assertEqual(j["d1"][-1][0], utc(2026, 12, 23))                           # daily labelled with its UTC date
        self.assertEqual(j["h4"][-1][0], utc(2026, 12, 23, 4) - 5 * 3600)             # Hyperliquid's 04:00 UTC 4H candle
        for tf in HL.TF:
            t = [r[0] for r in j[tf]]
            self.assertEqual(t, sorted(set(t)), tf)                                   # strictly rising
        self.assertAlmostEqual(len(j["m15"]), HL.DEPTH["m15"], delta=2)
        self.assertEqual(len(self.fake.calls), 6)

    def test_tail_refresh_only_after_20s(self):
        self.hl.chart("BTC")
        n = len(self.fake.calls)
        self.clock.t += 10; self.hl.chart("BTC")
        self.assertEqual(len(self.fake.calls), n)                                     # served from memory
        self.clock.t += 15; j = self.hl.chart("BTC")
        tails = self.fake.calls[n:]
        self.assertEqual(len(tails), 6)
        self.assertTrue(all(c["req"]["endTime"] - c["req"]["startTime"] < 2 * 86400 * 1000 for c in tails))
        self.assertEqual(j["m1"][-1][0], HL.ny_wall(utc(2026, 12, 23, 6, 0)))

    def test_clocks_go_back_hour_is_merged(self):
        rows = [[utc(2026, 11, 1, 5, 30) * 1000, 1, 2, 0.5, 1.5],    # 01:30 New York, daylight time
                [utc(2026, 11, 1, 6, 30) * 1000, 1.5, 3, 1, 2.5]]    # 01:30 New York again, standard time
        out = HL.to_app(rows, "h1")
        self.assertEqual(out, [[utc(2026, 11, 1, 1, 30), 1, 3, 0.5, 2.5]])

    def test_live_moves_running_candle(self):
        self.hl.chart("BTC")
        self.clock.t += 1
        j = self.hl.live("BTC")
        self.assertEqual(j["mid"], 95200.5)
        for tf in HL.TF:
            self.assertEqual(len(j["tails"][tf]), 3, tf)
            self.assertEqual(j["tails"][tf][-1][4], 95200.5, tf)                      # close = latest mid
            self.assertGreaterEqual(j["tails"][tf][-1][2], 95200.5, tf)
        self.clock.t = utc(2026, 12, 23, 6, 0, 50)
        self.hl = HL.Hyperliquid(post=self.fake, clock=self.clock)
        self.hl.chart("BTC")
        self.clock.t = utc(2026, 12, 23, 6, 1, 2)                                     # a new minute, before the next re-read
        j = self.hl.live("BTC")
        m1 = j["tails"]["m1"][-1]
        self.assertEqual(m1[0], HL.ny_wall(utc(2026, 12, 23, 6, 1)))
        self.assertEqual(m1[1:], [95200.5] * 4)                                       # started from the mid
        self.assertEqual(sum(1 for c in self.fake.calls if c["type"] == "allMids"), 2)

    def test_budget(self):
        hl = HL.Hyperliquid(post=self.fake, clock=self.clock, budget=200)
        j = hl.chart("BTC")                                   # read at once; what doesn't fit in 200 waits for the next minute
        self.assertTrue(any(j[tf] for tf in HL.TF))
        self.assertTrue(any(not j[tf] for tf in HL.TF))
        self.assertLessEqual(sum(w for _, w in hl.spent), 200)
        with self.assertRaises(HL.Busy):
            hl._call({"type": "allMids"}, 200)
        self.clock.t += 61
        j = hl.chart("BTC")                                   # the next minute fills the rest in
        self.assertTrue(all(j[tf] for tf in HL.TF))

    def test_bad_coin_and_unknown_coin(self):
        with self.assertRaises(ValueError):
            self.hl.chart("../etc")
        self.assertEqual(self.fake.calls, [])
        self.fake.down = True
        with self.assertRaises(OSError):
            self.hl.chart("BTC")
        self.assertNotIn("BTC", self.hl.coins)

    def test_forgets_idle_coins(self):
        self.hl.chart("BTC")
        self.clock.t += HL.FORGET_AFTER + 1
        self.hl.chart("ETH")
        self.assertEqual(list(self.hl.coins), ["ETH"])


class BinanceAndRouter(unittest.TestCase):
    def setUp(self):
        import sys
        load("md_server_pkg_loader", "mac-app/server.py")          # registers the marketdata package
        self.hlm, self.bnm, self.pm = (sys.modules["marketdata." + n] for n in ("hyperliquid", "binance", "perps"))
        self.clock = Clock(utc(2026, 12, 23, 6, 0, 30))
        self.fake, self.bget = Fake(self.clock), FakeBinance(self.clock)
        self.bn = self.bnm.Binance(get=self.bget, clock=self.clock)
        self.p = self.pm.Perps(self.hlm.Hyperliquid(post=self.fake, clock=self.clock), self.bn)

    def test_symbols(self):
        self.assertEqual(self.bn.has("BTC"), "BTCUSDT")
        self.assertEqual(self.bn.has("kPEPE"), "1000PEPEUSDT")
        self.assertEqual(self.bn.has("OLD"), "")                     # not trading
        self.assertEqual(self.bn.has("xyz:XYZ100"), "")              # builder markets are never on Binance
        self.assertEqual(self.bn.has("SOL"), "")
        self.assertEqual(sum(1 for c in self.bget.calls if c[0] == "/fapi/v1/exchangeInfo"), 1)

    def test_crypto_charts_from_binance(self):
        j = self.p.chart("BTC")
        self.assertEqual(j["id"], "HL:BTC")
        self.assertTrue(all(len(j[tf]) > 0 for tf in self.hlm.TF))
        self.assertEqual(j["m15"][-1][0], utc(2026, 12, 23, 1, 0))       # New York time, as from Hyperliquid
        self.assertAlmostEqual(len(j["m5"]), self.hlm.DEPTH["m5"], delta=2)   # 2016 candles read in two pages of up to 1500
        kl = [c for c in self.bget.calls if c[0] == "/fapi/v1/klines"]
        self.assertTrue(all(c[1]["limit"] <= 1500 for c in kl))
        self.assertTrue(any(c[1]["interval"] == "5m" and c[1]["startTime"] > utc(2026, 12, 17) * 1000 for c in kl))
        self.assertFalse(any(c["type"] == "candleSnapshot" for c in self.fake.calls))
        self.clock.t += 1
        self.assertEqual(self.p.live("BTC")["mid"], 95300.1)

    def test_other_markets_from_hyperliquid(self):
        self.p.chart("xyz:XYZ100")
        self.p.chart("SOL")
        coins = {c["req"]["coin"] for c in self.fake.calls if c["type"] == "candleSnapshot"}
        self.assertEqual(coins, {"xyz:XYZ100", "SOL"})

    def test_falls_back_to_hyperliquid(self):
        self.bn.symbols()
        self.bget.down = True
        j = self.p.chart("BTC")
        self.assertEqual(j["id"], "HL:BTC")
        self.assertTrue(any(c["type"] == "candleSnapshot" and c["req"]["coin"] == "BTC" for c in self.fake.calls))
        self.assertIn("Binance", self.p.status()["errors"])

    def test_markets_mark_source(self):
        L = {m["id"]: m for m in self.p.markets()}
        self.assertEqual((L["HL:BTC"]["src"], L["HL:xyz:XYZ100"]["src"], L["HL:kPEPE"]["src"]), ("b", "h", "b"))

    def test_binance_down_at_start(self):
        self.bget.down = True
        self.assertEqual(self.bn.has("BTC"), "")
        n = len(self.bget.calls)
        self.bn.has("ETH")
        self.assertEqual(len(self.bget.calls), n)                  # waits 5 minutes before asking again
        self.p.chart("BTC")                                        # meanwhile from Hyperliquid
        self.clock.t += 301
        self.bget.down = False
        self.assertEqual(self.bn.has("BTC"), "BTCUSDT")

    def test_binance_failure_sends_crypto_elsewhere_for_5_minutes(self):
        self.bn.symbols()
        self.bget.down = True
        self.p.chart("BTC")                                        # fails over to Hyperliquid
        n = len(self.bget.calls)
        self.p.chart("ETH"); self.p.live("ETH")
        self.assertEqual(len(self.bget.calls), n)                  # no waiting on Binance again meanwhile
        self.assertEqual({m["id"]: m["src"] for m in self.p.markets()}["HL:BTC"], "h")
        self.clock.t += 301
        self.bget.down = False
        self.assertIs(self.p._src("BTC"), self.bn)

    def test_block_page_is_not_a_bad_name(self):
        hlm = self.hlm

        def html_get(path, params):
            raise OSError("not a price answer")                    # what http_get raises for a non-JSON reply
        self.bn.symbols()
        self.bn._get = html_get
        j = self.p.chart("BTC")
        self.assertEqual(j["id"], "HL:BTC")                       # fell back; not a 400

    def test_parallel_first_load_keeps_budget(self):
        hl = self.hlm.Hyperliquid(post=self.fake, clock=self.clock, budget=200)
        j = hl.chart("ETH")
        self.assertTrue(j["m15"])
        self.assertLessEqual(sum(w for _, w in hl.spent), 200)


class Server(unittest.TestCase):
    def setUp(self):
        os.environ.pop("MD_PERPS_OFF", None)
        self.srv_mod = load("md_server_perps_test", "mac-app/server.py")
        self.clock = Clock(utc(2026, 12, 23, 6, 0, 30))
        self.fake = Fake(self.clock)
        import sys
        hlm, bnm = sys.modules["marketdata.hyperliquid"], sys.modules["marketdata.binance"]
        self.bget = FakeBinance(self.clock)
        self.bget.down = True                      # these tests are about the Hyperliquid path; Binance has its own below
        self.srv_mod.PERPS = self.srv_mod.PERPS_MOD.Perps(hlm.Hyperliquid(post=self.fake, clock=self.clock),
                                                          bnm.Binance(get=self.bget, clock=self.clock))

    def test_source_loads_from_repo_layout(self):
        self.assertIsNotNone(self.srv_mod.PERPS_MOD)
        self.assertEqual(self.srv_mod.PERPS_MOD.V, 2)
        self.assertEqual(self.srv_mod.perps_answer("/api/perps/status", "")[1]["v"], 2)

    def test_answers(self):
        A = self.srv_mod.perps_answer
        code, j = A("/api/perps/markets", "")
        self.assertEqual((code, j["v"]), (200, 2))
        self.assertNotIn("source", j)
        self.assertIn("HL:xyz:XYZ100", [m["id"] for m in j["markets"]])
        self.assertIn("Silver", j["tradeify_missing"])
        code, j = A("/api/perps/chart", "coin=ETH")
        self.assertEqual((code, j["id"]), (200, "HL:ETH"))
        code, j = A("/api/perps/live", "coin=ETH")
        self.assertEqual((code, j["mid"]), (200, 3401.0))
        code, j = A("/api/perps/chart", "coin=xyz%3ASP500")
        self.assertEqual((code, j["id"]), (200, "HL:xyz:SP500"))
        self.assertEqual(A("/api/perps/chart", "coin=%2E%2E")[0], 400)
        self.assertEqual(A("/api/perps/nope", "")[0], 404)
        self.fake.down = True
        code, j = A("/api/perps/chart", "coin=SOL")
        self.assertEqual(code, 502)
        self.assertTrue(j["error"].startswith("The perps price source didn't answer ("), j)
        self.assertNotIn("yperliquid", j["error"])

    def test_off(self):
        self.srv_mod.PERPS, self.srv_mod.PERPS_ERR = None, "perps are turned off (MD_PERPS_OFF)"
        self.assertEqual(self.srv_mod.perps_answer("/api/perps/markets", "")[0], 503)

    def test_http_route(self):
        m = self.srv_mod
        srv = m.ThreadingHTTPServer(("127.0.0.1", 0), m.H)
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        try:
            port = srv.server_address[1]
            with urllib.request.urlopen("http://127.0.0.1:%d/api/perps/chart?coin=BTC" % port, timeout=10) as r:
                j = json.loads(r.read())
            self.assertEqual(j["id"], "HL:BTC")
            self.assertTrue(j["m15"])
            req = urllib.request.Request("http://127.0.0.1:%d/api/perps/markets" % port, headers={"Host": "evil.example"})
            with self.assertRaises(urllib.error.HTTPError) as e:
                urllib.request.urlopen(req, timeout=10)
            self.assertEqual(e.exception.code, 403)                                   # other sites still can't ask
        finally:
            srv.shutdown(); srv.server_close()


if __name__ == "__main__":
    unittest.main()

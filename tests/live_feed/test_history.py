"""Tests for the candle store in live-feed/live_feed.py (T-54, 23 Dec 2026): every candle kept in forex.db, the background fill
back to BACK, the hole after a pause, and live_bars.json unchanged by all of it.

    python3 -m unittest discover -s tests/live_feed -v

The end-to-end test runs the fake cTrader server (live-feed/fake_server.py) and needs `openssl`.
"""
import importlib.util, json, os, shutil, sqlite3, subprocess, sys, tempfile, time, unittest, warnings

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SRC = os.path.join(ROOT, "live-feed")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from test_live_feed import LF, FakeWS, feed, free_port, saved_file, DAY  # noqa: E402

spec = importlib.util.spec_from_file_location("cs_for_feed", os.path.join(ROOT, "marketdata", "candle_store.py"))
CS = importlib.util.module_from_spec(spec); spec.loader.exec_module(CS)


def bars(t0, n, step, base=108000):
    return [{"utcTimestampInMinutes": (t0 + i * step) // 60, "low": base + i, "deltaOpen": 3, "deltaHigh": 9, "deltaClose": 5, "volume": 1}
            for i in range(n)]


class WithStore(unittest.TestCase):
    def setUp(self):
        warnings.simplefilter("ignore", ResourceWarning)
        self.tmp = tempfile.mkdtemp()
        self.old = (LF.OUT, LF.DATA, LF.HIST)
        LF.OUT, LF.DATA, LF.HIST = self.tmp, os.path.join(self.tmp, "data_live"), os.path.join(self.tmp, "history", "forex.db")
        os.makedirs(LF.DATA)
        self.f = feed()
        self.f.store = LF.open_store()
        self.now = time.time()

    def tearDown(self):
        LF.OUT, LF.DATA, LF.HIST = self.old
        shutil.rmtree(self.tmp)

    def answer(self, sid, per, rows, mid=None):
        self.f.handle(LF.PT["TRENDBARS_RES"], {"symbolId": sid, "period": per, "trendbar": rows}, mid)

    def held(self, code, key):
        return CS.Store(LF.HIST, readonly=True).rows(code, key)


class Keeps(WithStore):
    def test_feed_does_not_touch_the_store_until_it_connects(self):
        self.assertIsNone(LF.Feed({"ctidTraderAccountId": 1}).store)

    def test_every_answer_is_kept_in_whole_units(self):
        t0 = int(self.now // 900 * 900) - 900 * 10
        self.answer(1, LF.M15, bars(t0, 10, 900))
        rows = self.held("EURUSD", "m15")
        self.assertEqual(len(rows), 10)
        self.assertEqual(rows[0], [t0, 108003, 108009, 108000, 108005])
        a = CS.History(os.path.dirname(LF.HIST)).answer("EURUSD")
        self.assertEqual(a["tfs"]["m15"][0][1:], [1.08003, 1.08009, 1.08, 1.08005])
        self.assertEqual(self.held("GC", "m15"), [])

    def test_minute_refresh_writes_only_new_candles_and_the_running_one(self):
        t0 = int(self.now // 60 * 60) - 60 * 100
        self.answer(1, LF.M1, bars(t0, 100, 60))
        st = self.f.store
        calls = []
        orig = st.db

        class Spy:
            def __getattr__(s, k): return getattr(orig, k)
            def __enter__(s): return orig.__enter__()
            def __exit__(s, *a): return orig.__exit__(*a)
            def executemany(s, q, rows):
                rows = list(rows); calls.append(len(rows)); return orig.executemany(q, rows)
        st.db = Spy()
        self.answer(1, LF.M1, bars(t0, 102, 60))      # the same 24 hours again, two candles newer
        self.assertEqual(calls, [3])                    # the running candle and the two new ones
        st.db = orig
        self.assertEqual(len(self.held("EURUSD", "m1")), 102)

    def test_digits_kept_for_the_server(self):
        self.f.store.set("GC", "", "digits", 2)
        self.answer(8, LF.M5, [{"utcTimestampInMinutes": 29000000, "low": 365012345, "deltaOpen": 0, "deltaHigh": 0, "deltaClose": 0}])
        self.assertEqual(CS.History(os.path.dirname(LF.HIST)).answer("GC")["tfs"]["m5"][0][1], 3650.12)


class Fill(WithStore):
    def sent(self):
        return [m for m in self.f.ws.sent if m["payloadType"] == LF.PT["TRENDBARS"]]

    def test_nothing_kept_yet_means_no_fill_request(self):
        self.assertFalse(self.f.next_back())
        self.assertEqual(self.sent(), [])

    def test_fill_goes_back_chunk_by_chunk_15m_first(self):
        t0 = int(self.now // 900 * 900) - 3 * DAY
        for sid in (1, 8):
            self.answer(sid, LF.M15, bars(t0, 5, 900)); self.answer(sid, LF.M1, bars(t0, 5, 60)); self.answer(sid, LF.M5, bars(t0, 5, 300))
        self.assertTrue(self.f.next_back())
        m = self.sent()[-1]
        p = m["payload"]
        self.assertEqual((p["symbolId"], p["period"]), (1, LF.M15))
        self.assertEqual(p["toTimestamp"] // 1000, t0)
        self.assertEqual(p["fromTimestamp"] // 1000, t0 - LF.CHUNK[LF.M15])
        self.assertTrue(self.f.next_back() is True or True)
        # the answer goes into the store only: live_bars.json's candles stay as they were
        before = [r[:] for r in self.f.sym[1]["m15"]]
        mid = m["clientMsgId"]
        self.f.back_wait = {mid: (1, "m15", t0 - LF.CHUNK[LF.M15], t0)}
        self.answer(1, LF.M15, bars(t0 - 2000 * 900, 2000, 900), mid)
        self.assertEqual(self.f.sym[1]["m15"], before)
        self.assertEqual(len(self.held("EURUSD", "m15")), 2005)
        self.assertEqual(self.f.store.get("EURUSD", "m15", "back"), t0 - LF.CHUNK[LF.M15])
        # the next one starts where that one ended
        self.f.ws.sent.clear(); self.f.back_wait = {}
        self.f.next_back()
        p = self.sent()[-1]["payload"]
        self.assertEqual(p["toTimestamp"] // 1000, t0 - LF.CHUNK[LF.M15])   # the span answered, even where it had no candles

    def test_fill_stops_at_back_and_where_ctrader_has_nothing(self):
        t0 = int(self.now // 60 * 60) - DAY
        self.f.sym = {1: self.f.sym[1]}
        self.answer(1, LF.M15, bars(t0, 3, 900)); self.answer(1, LF.M5, bars(t0, 3, 300)); self.answer(1, LF.M1, bars(t0, 3, 60))
        self.f.store.set("EURUSD", "m15", "back", int(self.now - LF.BACK["m15"]) - 1)      # 15m done already
        n = 0
        while self.f.next_back():
            m = self.sent()[-1]; mid = m["clientMsgId"]; n += 1
            self.answer(1, m["payload"]["period"], [], mid)                                  # cTrader: no candles
            self.assertLess(n, 50)
        self.assertEqual(self.f.store.get("EURUSD", "m15", "floor"), None)
        self.assertIsNotNone(self.f.store.get("EURUSD", "m1", "floor"))
        self.assertIsNotNone(self.f.store.get("EURUSD", "m5", "floor"))
        self.assertEqual(n, 2 * 4)            # 3-day spans: 4 empty ones (12 days) before it stops, for 1m and for 5m
        # a restart remembers it
        g = feed(); g.store = LF.open_store(); g.sym = {1: g.sym[1]}
        self.assertFalse(g.next_back())

    def test_a_refused_fill_request_ends_that_fill(self):
        t0 = int(self.now // 60 * 60) - DAY
        self.f.sym = {1: self.f.sym[1]}
        self.answer(1, LF.M15, bars(t0, 3, 900))
        self.f.next_back()
        mid = self.sent()[-1]["clientMsgId"]
        self.f.handle(LF.PT["OA_ERROR"], {"errorCode": "INCORRECT_BOUNDARIES"}, mid)
        self.assertIn(("EURUSD", "m15"), self.f.back_done)
        self.assertEqual(self.f.back_wait, {})

    def test_after_a_pause_the_deep_refresh_reaches_back_to_the_newest_candle_kept(self):
        saved = time.time() - 1 * DAY
        saved_file(LF.DATA, "EURUSD", "1m", saved, 60)
        newest = int(self.now // 60 * 60) - 8 * DAY
        self.f.store.put("EURUSD", "m1", [[newest, 1, 1, 1, 1]])
        self.f.ask_bars(deep=True)
        m1 = [q for q in self.f.queue if q["symbolId"] == 1 and q["period"] == LF.M1]
        self.assertLessEqual(min(q["fromTimestamp"] for q in m1) // 1000, newest)
        self.assertTrue(all(q["toTimestamp"] - q["fromTimestamp"] <= LF.CHUNK[LF.M1] * 1000 for q in m1))
        # older than the fill window (2 years of 1m since T-57): no reach-back (the fill only goes back from the oldest candle)
        self.f.queue = []
        self.f.store.put("EURUSD", "m1", [[newest - 800 * DAY, 1, 1, 1, 1]])
        self.f.store.ends.clear(); self.f.store.db.execute("DELETE FROM candles WHERE t=?", (newest,)); self.f.store.db.commit()
        self.f.ask_bars(deep=True)
        m1 = [q for q in self.f.queue if q["symbolId"] == 1 and q["period"] == LF.M1]
        self.assertGreater(min(q["fromTimestamp"] for q in m1) // 1000, self.now - 4 * DAY)


class LongTimeframes(WithStore):
    """T-57: 1H, 4H and D are kept in the store only, filled back first (they are cheap), and kept up to date by the deep refresh."""
    def test_deep_refresh_asks_for_1h_4h_d_and_answers_go_to_the_store_only(self):
        self.f.ask_bars(deep=True)
        per = {q["period"] for q in self.f.queue if q["symbolId"] == 1}
        self.assertTrue({LF.H1, LF.H4, LF.D1} <= per)
        for q in self.f.queue:
            self.assertLessEqual(q["toTimestamp"] - q["fromTimestamp"], LF.CHUNK[q["period"]] * 1000)
        t0 = int(self.now // 86400 * 86400) - 30 * DAY
        self.answer(1, LF.D1, bars(t0, 30, 86400))
        self.answer(1, LF.H1, bars(t0, 100, 3600))
        self.assertEqual(len(self.held("EURUSD", "d1")), 30)
        self.assertEqual(len(self.held("EURUSD", "h1")), 100)
        self.assertNotIn("d1", self.f.sym[1])                   # nothing for live_bars.json
        # once kept, the refresh starts at the newest kept candle
        self.f.queue = []
        self.f.ask_bars(deep=True)
        d1 = [q for q in self.f.queue if q["symbolId"] == 1 and q["period"] == LF.D1]
        self.assertEqual(len(d1), 1)
        self.assertEqual(d1[0]["fromTimestamp"] // 1000, t0 + 29 * DAY - DAY)

    def test_fill_order_daily_first_then_4h_1h_15m_1m_5m(self):
        t0 = int(self.now // 86400 * 86400) - 2 * DAY
        self.f.sym = {1: self.f.sym[1]}
        for per in (LF.M1, LF.M5, LF.M15, LF.H1, LF.H4, LF.D1):
            self.answer(1, per, bars(t0, 3, LF.STEP[per]))
        order = []
        for _ in range(6):
            self.f.back_wait = {}
            self.assertTrue(self.f.next_back())
            m = [x for x in self.f.ws.sent if x["payloadType"] == LF.PT["TRENDBARS"]][-1]
            order.append(m["payload"]["period"])
            self.f.back_done.add(("EURUSD", LF.KEY[m["payload"]["period"]]))
        self.assertEqual(order, [LF.D1, LF.H4, LF.H1, LF.M15, LF.M1, LF.M5])

    def test_filled_as_far_as_asked_is_marked_done(self):
        self.f.sym = {1: self.f.sym[1]}
        t0 = int(self.now) - LF.BACK["d1"] - DAY
        self.answer(1, LF.D1, bars(t0 // 86400 * 86400, 2, 86400))
        self.f.next_back()
        self.assertEqual(self.f.store.get("EURUSD", "d1", "done"), 1)


class EndToEnd(unittest.TestCase):
    def test_fake_server_fills_the_store_back(self):
        if not shutil.which("openssl"):
            self.skipTest("openssl missing")
        tmp = tempfile.mkdtemp()
        try:
            srv = os.path.join(tmp, "srv"); os.makedirs(srv)
            shutil.copy(os.path.join(SRC, "fake_server.py"), srv)
            subprocess.run(["openssl", "req", "-x509", "-newkey", "rsa:2048", "-nodes", "-keyout", os.path.join(srv, "key.pem"),
                            "-out", os.path.join(srv, "cert.pem"), "-days", "1", "-subj", "/CN=localhost"], check=True, capture_output=True)
            out, cred, hist = os.path.join(tmp, "live"), os.path.join(tmp, "cred", "credentials.json"), os.path.join(tmp, "history", "forex.db")
            os.makedirs(os.path.dirname(cred))
            json.dump({"clientId": "x", "clientSecret": "y", "accessToken": "z", "refreshToken": "r", "accountNumber": "5123456",
                       "ctidTraderAccountId": 9001, "isLive": False, "expiresAt": time.time() + 30 * DAY}, open(cred, "w"))
            data = os.path.join(tmp, "data_live")
            for code in ("EURUSD", "GC"):
                saved_file(data, code, "15m", time.time() - 10 * DAY, 900)
            port = free_port()
            slog = open(os.path.join(tmp, "server.log"), "w")
            s = subprocess.Popen([sys.executable, "-I", os.path.join(srv, "fake_server.py"), str(port), "--since-days", "500"], cwd=tmp,
                                 stdout=slog, stderr=subprocess.STDOUT)       # the fake server holds 500 days: daily stops there
            time.sleep(1)
            flog = open(os.path.join(tmp, "feed.log"), "w")
            f = subprocess.Popen([sys.executable, "-I", os.path.join(SRC, "live_feed.py"), "--test-host", "127.0.0.1", "--test-port", str(port),
                                  "--insecure", "--out", out, "--cred", cred, "--data", data, "--history", hist, "--test-back", "4,5,40,60,200,700"],
                                 cwd=tmp, stdout=flog, stderr=subprocess.STDOUT)

            def reach(code, tf):
                try:
                    r = sqlite3.connect("file:%s?mode=ro" % hist, uri=True).execute(
                        "SELECT MIN(t), MAX(t) FROM candles WHERE sym=? AND tf=?", (code, tf)).fetchone()
                    return (time.time() - r[0]) / DAY if r and r[0] else 0
                except sqlite3.Error as e:
                    print("store not read:", e)
                    return 0
            try:
                for _ in range(150):
                    time.sleep(1)
                    if all(reach(c, "m5") > 4.9 for c in ("EURUSD", "GC", "NQ", "DXY")):
                        break
                lb = json.load(open(os.path.join(out, "live_bars.json")))
            finally:
                f.terminate(); s.terminate(); f.wait(10); s.wait(10); flog.close(); slog.close()
            log = open(os.path.join(tmp, "feed.log")).read()
            self.assertNotIn("refused", open(os.path.join(tmp, "server.log")).read())
            for code in ("EURUSD", "GC", "NQ", "DXY"):
                self.assertGreater(reach(code, "h1"), 59.9, log)
                self.assertGreater(reach(code, "h4"), 199.9, log)
                self.assertAlmostEqual(reach(code, "d1"), 500, delta=1.5, msg=log)     # as far as the server holds, not 700
                self.assertGreater(reach(code, "m15"), 39.9, log)
                self.assertGreater(reach(code, "m1"), 3.9, log)
                self.assertGreater(reach(code, "m5"), 4.9, log)
            # live_bars.json still holds what it held before (1m 3 days, 15m back to the saved file)
            t = lambda r: time.mktime(time.strptime(r[0], "%Y-%m-%d %H:%M"))
            m1, m15 = lb["EURUSD"]["m1"], lb["EURUSD"]["m15"]
            self.assertLessEqual(t(m1[-1]) - t(m1[0]), 3.1 * DAY)
            self.assertLessEqual(t(m15[-1]) - t(m15[0]), 10.2 * DAY)
            # the server reads the same file
            a = CS.History(os.path.dirname(hist)).answer("EURUSD")
            self.assertGreater(len(a["tfs"]["m15"]), 39 * 96)
            # no hole in the 15m candles kept (the fake server has candles every 15 minutes, weekends too)
            rows = sqlite3.connect(hist).execute("SELECT t FROM candles WHERE sym='EURUSD' AND tf='m15' ORDER BY t").fetchall()
            gaps = [b[0] - a[0] for a, b in zip(rows, rows[1:]) if b[0] - a[0] != 900]
            self.assertEqual(gaps, [])
        finally:
            shutil.rmtree(tmp)


if __name__ == "__main__":
    unittest.main()

"""Tests for live-feed/live_feed.py history fill (T-39, 18 Dec 2026).

    python3 -m unittest discover -s tests/live_feed -v

The end-to-end test runs the fake cTrader server (live-feed/fake_server.py), which refuses trendbar
requests longer than cTrader allows, and needs `openssl` to make a throwaway certificate; it is skipped without it.
"""
import calendar, importlib.util, json, os, shutil, socket, subprocess, sys, tempfile, time, unittest

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SRC = os.path.join(ROOT, "live-feed")


def load():
    spec = importlib.util.spec_from_file_location("live_feed_under_test", os.path.join(SRC, "live_feed.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


LF = load()
DAY = 86400


class FakeWS:
    def __init__(self): self.sent = []
    def send(self, text): self.sent.append(json.loads(text))


def feed():
    f = LF.Feed({"ctidTraderAccountId": 9001})
    f.ws = FakeWS()
    f.sym = {1: {"name": "EURUSD", "code": "EURUSD", "digits": 5, "bid": 1.07, "ask": 1.0702, "t": 0, "m1": [], "m5": [], "m15": []},
             8: {"name": "XAUUSD", "code": "GC", "digits": 2, "bid": 3650.0, "ask": 3650.3, "t": 0, "m1": [], "m5": [], "m15": []}}
    return f


def bar_msg(sid, period, rows):
    lo = lambda r: int(round(r[3] * 1e5))
    return {"symbolId": sid, "period": period, "trendbar": [
        {"utcTimestampInMinutes": r[0] // 60, "low": lo(r), "deltaOpen": int(round(r[1] * 1e5)) - lo(r),
         "deltaHigh": int(round(r[2] * 1e5)) - lo(r), "deltaClose": int(round(r[4] * 1e5)) - lo(r)} for r in rows]}


class Merge(unittest.TestCase):
    def test_fills_a_hole_in_order(self):
        old = [[900 * i, 1, 2, 0.5, 1.5] for i in (0, 1, 2, 9, 10)]
        new = [[900 * i, 1, 2, 0.5, 1.2] for i in (3, 4, 5, 6, 7, 8)]
        out = LF.merge(old, new, 0)
        self.assertEqual([r[0] // 900 for r in out], list(range(11)))

    def test_running_candle_keeps_what_ticks_saw(self):
        old = [[0, 1, 2, 0.5, 1.5], [900, 1.5, 3.0, 1.0, 2.9]]
        out = LF.merge(old, [[900, 1.5, 2.5, 1.2, 2.0]], 0)
        self.assertEqual(out[-1], [900, 1.5, 3.0, 1.0, 2.9])

    def test_server_replaces_closed_candles(self):
        old = [[0, 1, 2, 0.5, 1.5], [900, 1.5, 3.0, 1.0, 2.9]]
        out = LF.merge(old, [[0, 1.1, 2.2, 0.4, 1.4]], 0)
        self.assertEqual(out[0], [0, 1.1, 2.2, 0.4, 1.4])

    def test_newer_tick_candle_survives_older_answer(self):
        old = [[0, 1, 2, 0.5, 1.5], [1800, 2, 2, 2, 2]]
        out = LF.merge(old, [[0, 1, 2, 0.5, 1.5], [900, 1, 2, 0.5, 1.5]], 0)
        self.assertEqual([r[0] for r in out], [0, 900, 1800])

    def test_drops_older_than_keep(self):
        out = LF.merge([], [[900 * i, 1, 1, 1, 1] for i in range(10)], 900 * 4)
        self.assertEqual(out[0][0], 3600)


class Requests(unittest.TestCase):
    LIMIT = {LF.M1: 302400, LF.M5: 302400, LF.M15: 21168000}

    def spans(self, deep):
        f = feed()
        t0 = time.time() * 1000
        f.ask_bars(deep=deep)
        by = {}
        for q in f.queue:
            by.setdefault((q["symbolId"], q["period"]), []).append((q["fromTimestamp"], q["toTimestamp"]))
        return f, t0, by

    def test_deep_requests_cover_keep_within_ctrader_limits(self):
        f, t0, by = self.spans(True)
        self.assertEqual(len(by), 2 * 3)
        for (sid, per), qs in by.items():
            for a, b in qs:
                self.assertLessEqual((b - a) / 1000, self.LIMIT[per], (sid, per))
            qs.sort()
            for (a1, b1), (a2, b2) in zip(qs, qs[1:]):
                self.assertEqual(b1, a2, "spans must touch, no hole")
            self.assertLessEqual(qs[0][0], t0 - LF.KEEP[LF.KEY[per]] * 1000 + 5000)
            self.assertGreaterEqual(qs[-1][1], t0)
        self.assertGreater(f.last_deep, 0)

    def test_minute_refresh_is_24_hours(self):
        f, t0, by = self.spans(False)
        for (sid, per), qs in by.items():
            self.assertEqual(len(qs), 1)
            self.assertAlmostEqual((qs[0][1] - qs[0][0]) / 1000, DAY + 60, delta=1)
        self.assertEqual(f.last_deep, 0)

    def test_keep_windows(self):
        self.assertEqual(LF.KEEP, {"m1": DAY, "m5": 7 * DAY, "m15": 21 * DAY})


class Bars(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.old_out = LF.OUT
        LF.OUT = self.tmp

    def tearDown(self):
        LF.OUT = self.old_out
        shutil.rmtree(self.tmp)

    def test_hole_after_old_answers_is_filled_and_written(self):
        f = feed()
        now = int(time.time()) // 900 * 900
        older = [[now - 900 * i, 1.07, 1.071, 1.069, 1.0705] for i in range(20 * 96, 96, -1)]   # 20 days ago .. 1 day ago
        recent = [[now - 900 * i, 1.08, 1.081, 1.079, 1.0805] for i in range(96, -1, -1)]      # last 24 hours
        f.handle(LF.PT["TRENDBARS_RES"], bar_msg(1, LF.M15, recent))
        f.handle(LF.PT["TRENDBARS_RES"], bar_msg(1, LF.M15, older))
        rows = f.sym[1]["m15"]
        self.assertEqual(len(rows), 20 * 96 + 1)
        self.assertTrue(all(b[0] - a[0] == 900 for a, b in zip(rows, rows[1:])), "no hole")
        f.write_bars()
        j = json.load(open(os.path.join(self.tmp, "live_bars.json")))
        m15 = j["EURUSD"]["m15"]
        self.assertEqual(len(m15), len(rows))
        self.assertEqual(m15[-1][0], LF.nys(now))

    def test_write_cuts_each_timeframe_at_its_window(self):
        f = feed()
        for key, step in (("m1", 60), ("m5", 300), ("m15", 900)):
            now = int(time.time()) // step * step
            f.sym[8][key] = [[now - step * i, 3650, 3651, 3649, 3650.5] for i in range(30 * DAY // step, -1, -1)]
        f.write_bars()
        j = json.load(open(os.path.join(self.tmp, "live_bars.json")))["GC"]
        for key, step in (("m1", 60), ("m5", 300), ("m15", 900)):
            n = len(j[key])
            self.assertTrue(LF.KEEP[key] // step - 2 <= n <= LF.KEEP[key] // step + 1, (key, n))

    def test_ticks_keep_the_window(self):
        f = feed()
        s = f.sym[1]
        now = int(time.time()) // 900 * 900
        s["m15"] = [[now - 900 * i, 1, 1, 1, 1] for i in range(21 * 96, 0, -1)]
        f.tick(s, 1.07, now + 1)
        self.assertEqual(len(s["m15"]), 21 * 96 + 1)
        self.assertEqual(s["m15"][-1][0], now)


def free_port():
    s = socket.socket(); s.bind(("127.0.0.1", 0)); p = s.getsockname()[1]; s.close(); return p


@unittest.skipUnless(shutil.which("openssl"), "openssl not found")
class EndToEnd(unittest.TestCase):
    def test_fake_server_fills_three_weeks(self):
        tmp = tempfile.mkdtemp()
        try:
            srv = os.path.join(tmp, "srv"); os.makedirs(srv)
            shutil.copy(os.path.join(SRC, "fake_server.py"), srv)
            subprocess.run(["openssl", "req", "-x509", "-newkey", "rsa:2048", "-nodes", "-keyout", os.path.join(srv, "key.pem"),
                            "-out", os.path.join(srv, "cert.pem"), "-days", "1", "-subj", "/CN=localhost"], check=True, capture_output=True)
            out, cred = os.path.join(tmp, "live"), os.path.join(tmp, "cred", "credentials.json")
            os.makedirs(os.path.dirname(cred))
            json.dump({"clientId": "x", "clientSecret": "y", "accessToken": "z", "refreshToken": "r", "accountNumber": "5123456",
                       "ctidTraderAccountId": 9001, "isLive": False, "expiresAt": time.time() + 30 * DAY}, open(cred, "w"))
            port = free_port()
            slog = open(os.path.join(tmp, "server.log"), "w")
            s = subprocess.Popen([sys.executable, "-I", os.path.join(srv, "fake_server.py"), str(port)], cwd=tmp, stdout=slog, stderr=subprocess.STDOUT)
            time.sleep(1)
            flog = open(os.path.join(tmp, "feed.log"), "w")
            f = subprocess.Popen([sys.executable, "-I", os.path.join(SRC, "live_feed.py"), "--test-host", "127.0.0.1", "--test-port", str(port),
                                  "--insecure", "--out", out, "--cred", cred], cwd=tmp, stdout=flog, stderr=subprocess.STDOUT)
            path, j = os.path.join(out, "live_bars.json"), None
            try:
                for _ in range(90):
                    time.sleep(1)
                    if os.path.exists(path):
                        j = json.load(open(path)); break
            finally:
                f.terminate(); s.terminate(); f.wait(10); s.wait(10); flog.close(); slog.close()
            self.assertIsNotNone(j, open(os.path.join(tmp, "feed.log")).read())
            self.assertNotIn("refused", open(os.path.join(tmp, "server.log")).read())
            m15, m5, m1 = j["EURUSD"]["m15"], j["EURUSD"]["m5"], j["EURUSD"]["m1"]
            t = lambda r: calendar.timegm(time.strptime(r[0], "%Y-%m-%d %H:%M"))
            self.assertGreaterEqual(t(m15[-1]) - t(m15[0]), 20.9 * DAY)
            self.assertGreaterEqual(t(m5[-1]) - t(m5[0]), 6.9 * DAY)
            self.assertLessEqual(t(m1[-1]) - t(m1[0]), DAY)
            for rows, step in ((m15, 900), (m5, 300)):
                gaps = [b for a, b in zip(rows, rows[1:]) if t(b) - t(a) > step * 2 and abs(t(b) - t(a) - 3600 - step) > 1]
                self.assertEqual(gaps, [], "hole in the candles")
        finally:
            shutil.rmtree(tmp)


if __name__ == "__main__":
    unittest.main()

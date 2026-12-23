"""Tests for live-feed/live_feed.py history fill (T-39, 18 Dec 2026): live_bars.json reaches back to where data_live ends.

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
    f.sym = {1: {"name": "EURUSD", "code": "EURUSD", "digits": 5, "bid": 1.07, "ask": 1.0702, "t": 0, "m1": [], "m5": [], "m15": [], "from": {}},
             8: {"name": "XAUUSD", "code": "GC", "digits": 2, "bid": 3650.0, "ask": 3650.3, "t": 0, "m1": [], "m5": [], "m15": [], "from": {}}}
    return f


def saved_file(folder, code, tf, end_utc, step):
    """A data_live price file like the cBot's: time_et in New York time, ending at end_utc."""
    os.makedirs(folder, exist_ok=True)
    with open(os.path.join(folder, "%s_%s_ET.csv" % (code, tf)), "w") as f:
        f.write("time_et,open,high,low,close,volume\n")
        for i in range(50, -1, -1):
            f.write("%s,1.07,1.071,1.069,1.0705,10\n" % LF.nys(end_utc - step * i))


class DataFolder(unittest.TestCase):
    """Points the feed at a temporary data_live folder."""
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.data = os.path.join(self.tmp, "data_live")
        os.makedirs(self.data)
        self.old = (LF.OUT, LF.DATA)
        LF.OUT, LF.DATA = self.tmp, self.data

    def tearDown(self):
        LF.OUT, LF.DATA = self.old
        shutil.rmtree(self.tmp)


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


class Reach(DataFolder):
    def test_file_end_reads_new_york_time(self):
        for ny_text, utc_text in (("2026-12-11 07:15", "2026-12-11 12:15"), ("2026-07-01 10:00", "2026-07-01 14:00")):
            end = calendar.timegm(time.strptime(utc_text, "%Y-%m-%d %H:%M"))
            saved_file(self.data, "EURUSD", "15m", end, 900)
            self.assertEqual(LF.nys(end), ny_text)
            self.assertEqual(LF.file_end(os.path.join(self.data, "EURUSD_15m_ET.csv")), end)

    def test_file_end_without_candles(self):
        p = os.path.join(self.data, "EURUSD_5m_ET.csv")
        open(p, "w").write("time_et,open,high,low,close,volume\n")
        self.assertIsNone(LF.file_end(p))
        self.assertIsNone(LF.file_end(os.path.join(self.data, "nope.csv")))

    def test_reaches_back_to_where_the_saved_file_ends(self):
        now = time.time()
        end = int(now - 6 * DAY) // 60 * 60
        saved_file(self.data, "GC", "15m", end, 900)
        saved_file(self.data, "GC", "5m", end, 300)
        self.assertAlmostEqual(LF.reach("GC", "m15", now), end - 3600, delta=1)
        self.assertAlmostEqual(LF.reach("GC", "m5", now), end - 3600, delta=1)

    def test_fresh_file_still_holds_the_minimum(self):
        now = time.time()
        saved_file(self.data, "GC", "15m", now - 600, 900)
        self.assertAlmostEqual(LF.reach("GC", "m15", now), now - LF.MIN["m15"], delta=1)

    def test_very_old_file_holds_at_most_keep(self):
        now = time.time()
        saved_file(self.data, "GC", "5m", now - 90 * DAY, 300)
        self.assertAlmostEqual(LF.reach("GC", "m5", now), now - LF.KEEP["m5"], delta=1)

    def test_no_file_holds_the_minimum_and_no_folder_holds_keep(self):
        now = time.time()
        self.assertAlmostEqual(LF.reach("GC", "m15", now), now - LF.MIN["m15"], delta=1)
        LF.DATA = os.path.join(self.tmp, "missing")
        self.assertAlmostEqual(LF.reach("GC", "m15", now), now - LF.KEEP["m15"], delta=1)


class Requests(DataFolder):
    LIMIT = {LF.M1: 302400, LF.M5: 302400, LF.M15: 21168000}

    def spans(self, deep):
        f = feed()
        t0 = time.time() * 1000
        f.ask_bars(deep=deep)
        by = {}
        for q in f.queue:
            by.setdefault((q["symbolId"], q["period"]), []).append((q["fromTimestamp"], q["toTimestamp"]))
        return f, t0, by

    def test_deep_requests_reach_the_saved_file_within_ctrader_limits(self):
        end = int(time.time() - 10 * DAY) // 60 * 60
        for code in ("EURUSD", "GC"):
            saved_file(self.data, code, "15m", end, 900)
            saved_file(self.data, code, "5m", end, 300)
        f, t0, by = self.spans(True)
        want = {LF.M1: LF.MIN["m1"], LF.M5: t0 / 1000 - end + 3600, LF.M15: t0 / 1000 - end + 3600}
        self.assertEqual(len(by), 2 * 3)
        for (sid, per), qs in by.items():
            for a, b in qs:
                self.assertLessEqual((b - a) / 1000, self.LIMIT[per], (sid, per))
            qs.sort()
            for (a1, b1), (a2, b2) in zip(qs, qs[1:]):
                self.assertEqual(b1, a2, "spans must touch, no hole")
            self.assertAlmostEqual(qs[0][0], t0 - want[per] * 1000, delta=5000)
            self.assertGreaterEqual(qs[-1][1], t0)
        self.assertGreater(f.last_deep, 0)

    def test_minute_refresh_is_24_hours(self):
        f, t0, by = self.spans(False)
        for (sid, per), qs in by.items():
            self.assertEqual(len(qs), 1)
            self.assertAlmostEqual((qs[0][1] - qs[0][0]) / 1000, DAY + 60, delta=1)
        self.assertEqual(f.last_deep, 0)

    def test_windows(self):
        self.assertEqual(LF.KEEP, {"m1": 3 * DAY, "m5": 21 * DAY, "m15": 60 * DAY})
        self.assertEqual(LF.MIN, {"m1": 3 * DAY, "m5": 2 * DAY, "m15": 3 * DAY})


class Bars(DataFolder):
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

    def test_write_cuts_at_the_saved_file(self):
        f = feed()
        now = int(time.time()) // 900 * 900
        saved_file(self.data, "GC", "15m", now - 5 * DAY, 900)
        f.sym[8]["m15"] = [[now - 900 * i, 3650, 3651, 3649, 3650.5] for i in range(30 * 96, -1, -1)]
        f.ask_bars(deep=True)
        f.write_bars()
        m15 = json.load(open(os.path.join(self.tmp, "live_bars.json")))["GC"]["m15"]
        self.assertEqual(m15[0][0], LF.nys(now - 5 * DAY - 3600))
        self.assertEqual(m15[-1][0], LF.nys(now))

    def test_without_data_folder_write_cuts_each_timeframe_at_keep(self):
        LF.DATA = os.path.join(self.tmp, "missing")
        f = feed()
        for key, step in (("m1", 60), ("m5", 300), ("m15", 900)):
            now = int(time.time()) // step * step
            f.sym[8][key] = [[now - step * i, 3650, 3651, 3649, 3650.5] for i in range(70 * DAY // step, -1, -1)]
        f.ask_bars(deep=True)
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
    def test_fake_server_fills_back_to_the_saved_files(self):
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
            data = os.path.join(tmp, "data_live")
            end = time.time() - 10 * DAY
            for code in ("EURUSD", "GC"):
                saved_file(data, code, "15m", end, 900)
                saved_file(data, code, "5m", end, 300)
            port = free_port()
            slog = open(os.path.join(tmp, "server.log"), "w")
            s = subprocess.Popen([sys.executable, "-I", os.path.join(srv, "fake_server.py"), str(port)], cwd=tmp, stdout=slog, stderr=subprocess.STDOUT)
            time.sleep(1)
            flog = open(os.path.join(tmp, "feed.log"), "w")
            f = subprocess.Popen([sys.executable, "-I", os.path.join(SRC, "live_feed.py"), "--test-host", "127.0.0.1", "--test-port", str(port),
                                  "--insecure", "--out", out, "--cred", cred, "--data", data,
                                  "--history", os.path.join(tmp, "history", "forex.db")], cwd=tmp, stdout=flog, stderr=subprocess.STDOUT)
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
            self.assertGreaterEqual(t(m15[-1]) - t(m15[0]), 9.9 * DAY)
            self.assertGreaterEqual(t(m5[-1]) - t(m5[0]), 9.9 * DAY)
            self.assertGreaterEqual(t(m1[-1]) - t(m1[0]), 2.9 * DAY)
            self.assertLessEqual(t(m1[-1]) - t(m1[0]), 3.1 * DAY)
            for rows, step in ((m15, 900), (m5, 300)):
                gaps = [b for a, b in zip(rows, rows[1:]) if t(b) - t(a) > step * 2 and abs(t(b) - t(a) - 3600 - step) > 1]
                self.assertEqual(gaps, [], "hole in the candles")
        finally:
            shutil.rmtree(tmp)


if __name__ == "__main__":
    unittest.main()

"""Zone monitor tests on simulated feeds (synthetic prices, no market data, no network).
Run:  python3 -m unittest discover -s tests/monitor -v
Covers spec section 12, Phase 4: bullish and bearish 1H, news with 5M and 15M, enters but never confirms,
unfavourable close, gap across the zone, data disconnect, restart, duplicate alerts, zone edited or deleted;
plus incomplete candles, a 1H hour with a missing 15m candle, pause, invalidation, reset, news unavailable."""
import atexit, importlib, json, os, shutil, sys, tempfile, unittest
from datetime import datetime, timedelta, timezone

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "monitor"))
import zone_engine as E

T0 = datetime(2026, 12, 14, 9, 0)          # Monday, New York (EST, UTC-5)


def utc(ny_dt):
    """New York wall clock (December, EST) -> UTC seconds."""
    return (ny_dt + timedelta(hours=5)).replace(tzinfo=timezone.utc).timestamp()


def path(points, start=T0):
    """[(minute, price), ...] -> 1m candles moving in a straight line between the points."""
    out, prev = [], points[0][1]
    for (m0, p0), (m1, p1) in zip(points, points[1:]):
        for m in range(m0, m1):
            c = p0 + (p1 - p0) * (m + 1 - m0) / (m1 - m0)
            out.append([start + timedelta(minutes=m), prev, max(prev, c) + .05, min(prev, c) - .05, c])
            prev = c
    return out


def agg(m1, mins):
    g = {}
    for t, o, h, l, c in m1:
        k = t.replace(minute=t.minute // mins * mins)
        if k not in g: g[k] = [k, o, h, l, c]
        else: g[k][2] = max(g[k][2], h); g[k][3] = min(g[k][3], l); g[k][4] = c
    return [g[k] for k in sorted(g)]


def doc(m1, asof, code="NQ", drop15=(), cut=None):
    """live_bars.json as the live feed writes it at asof (New York): candles that started before asof (or cut)."""
    m1 = [r for r in m1 if r[0] < (cut or asof)]
    f = lambda rs: [[E.S(r[0]), round(r[1], 2), round(r[2], 2), round(r[3], 2), round(r[4], 2)] for r in rs]
    m15 = [r for r in agg(m1, 15) if E.S(r[0]) not in drop15]
    return {"_utc": int(utc(asof) * 1000), "_src": "test", code: {"m1": f(m1), "m5": f(agg(m1, 5)), "m15": f(m15)}}


def zone(**k):
    z = {"id": "z1", "did": "d1", "sym": "US100", "hi": 102, "lo": 100, "dir": "bull", "ctf": "1h", "tf": "15m",
         "label": "Weekly Discount", "created": "2026-12-14 08:30", "rev": 0, "cycle": 0, "news": "auto", "on": True}
    z.update(k)
    return z


# Bullish: down into the zone at 09:20, hour 09:00 closes 104 (opened 110: bearish), hour 10:00 dips to 101 and closes 106 (bullish)
BULL = path([(0, 110), (20, 101), (60, 104), (75, 101), (120, 106), (180, 107)])
# Bearish zone 108-110: up into it at 09:25, hour 09:00 closes 107 (opened 104: bullish = against), hour 10:00 tags 109 and closes 105
BEAR = path([(0, 104), (25, 109), (60, 107), (80, 109.5), (120, 105), (180, 104)])
CAL = ["2026-12-14,08:30,USD,High,Empire State Manufacturing Index,,,", "2026-12-14,10:00,EUR,High,ECB thing,,,",
       "2026-12-18,10:00,USD,Medium,Something,,,"]


class World:
    """A temporary home: zones.json, live_bars.json, calendar, and a fresh import of zone_monitor with fake channels."""

    def __init__(self, cal=CAL):
        self.dir = tempfile.mkdtemp(prefix="zm-")
        atexit.register(shutil.rmtree, self.dir, True)
        os.environ["SFP_MONITOR_DIR"] = os.path.join(self.dir, "monitor")
        os.environ["SFP_LIVE_BARS"] = os.path.join(self.dir, "live_bars.json")
        os.environ["SFP_MONITOR_CONF"] = os.path.join(self.dir, "conf")
        self.cal = os.path.join(self.dir, "cal.csv")
        if cal is not None:
            with open(self.cal, "w") as f: f.write("date,time,ccy,impact,event,forecast,previous,actual\n" + "\n".join(cal) + "\n")
        self.sent = []
        self.zones([])
        self.boot()

    def boot(self):
        import zone_monitor
        self.M = importlib.reload(zone_monitor)
        self.M.log = lambda *a: None
        self.M.send_mac = lambda a, c: self.sent.append(("mac", a["key"])) or "ok"
        self.M.send_telegram = lambda a, c, text=None: self.sent.append(("telegram", self.M.alert_text(a))) or "ok"
        self.M.send_github = lambda a, c, body: self.sent.append(("claude", body)) or "ok"
        self.notes = getattr(self, "notes", [])
        self.M.send_note = lambda name, n, c: self.notes.append((name, n["key"], n["text"])) or "ok"
        self.mon = self.M.Monitor()

    def zones(self, zs):
        os.makedirs(os.path.join(self.dir, "monitor"), exist_ok=True)
        with open(os.path.join(self.dir, "monitor", "zones.json"), "w") as f:
            json.dump({"_v": 1, "_cal": self.cal, "zones": zs}, f)

    def at(self, m1, asof, nowts=None, **k):
        with open(os.environ["SFP_LIVE_BARS"], "w") as f: json.dump(doc(m1, asof, **k), f)
        self.mon.cal_at = 0
        self.mon.tick(nowts or utc(asof))
        return self.mon.st

    def run(self, m1, start, end, every=5, **k):
        t = start
        while t <= end:
            self.at(m1, t, **k)
            t += timedelta(minutes=every)
        return self.mon.st

    def alerts(self):
        p = os.path.join(self.dir, "monitor", "alerts.jsonl")
        if not os.path.exists(p): return []
        with open(p) as f: return [json.loads(l) for l in f]

    def tg(self):
        return [x[1] for x in self.sent if x[0] == "telegram"]


class Rules(unittest.TestCase):
    def test_01_bullish_1h(self):
        w = World(); w.zones([zone()])
        st = w.at(BULL, T0 + timedelta(minutes=5))["z1"]
        self.assertEqual(st["status"], E.WATCHING)
        st = w.at(BULL, T0 + timedelta(minutes=25))["z1"]
        self.assertEqual(st["status"], E.ENTERED)
        st = w.run(BULL, T0 + timedelta(minutes=30), T0 + timedelta(minutes=115))["z1"]
        self.assertEqual(st["status"], E.WAITING, "hour 09:00 closed bearish: no confirmation")
        self.assertEqual(w.alerts(), [])
        st = w.at(BULL, T0 + timedelta(minutes=120, seconds=40))["z1"]
        self.assertEqual(st["status"], E.SENT)
        a = w.alerts()
        self.assertEqual(len(a), 1)
        self.assertEqual((a[0]["start"], a[0]["close_t"], a[0]["c"], a[0]["dir"], a[0]["ctf"]), ("2026-12-14 10:00", "2026-12-14 11:00", 106.0, "bull", "1h"))
        self.assertFalse(a[0]["late"])
        t = w.tg()[0]
        for s in ("MARKET DESK — SETUP CONFIRMED", "Instrument: NQ (US100)", "Zone: Weekly Discount", "Direction: Bullish",
                  "Confirmation: 1-hour candle 10:00 to 11:00 ET, closed 106", "Status: Confirmation received",
                  "News: High-impact news: USD Empire State Manufacturing Index 08:30", "#watch=z1"):
            self.assertIn(s, t)
        self.assertEqual(sorted(x[0] for x in w.sent), ["claude", "mac", "telegram"])

    def test_02_bearish_1h(self):
        w = World(); w.zones([zone(hi=110, lo=108, dir="bear", label="Premium")])
        st = w.run(BEAR, T0 + timedelta(minutes=5), T0 + timedelta(minutes=115))["z1"]
        self.assertEqual(st["status"], E.WAITING)
        st = w.at(BEAR, T0 + timedelta(minutes=121))["z1"]
        self.assertEqual(st["status"], E.SENT)
        self.assertEqual(w.alerts()[0]["start"], "2026-12-14 10:00")
        self.assertIn("Direction: Bearish", w.tg()[0])

    def test_03_news_5m_and_04_15m(self):
        for ctf, start, close in (("5m", "2026-12-14 09:20", "2026-12-14 09:25"), ("15m", "2026-12-14 09:15", "2026-12-14 09:30")):
            # 5m: the candle holding the entry (09:15) closes bearish, the next one (09:20) touches and closes bullish;
            # 15m: the candle holding the entry (09:15) closes bullish and confirms
            m1 = path([(0, 110), (18, 101.2), (22, 101.5), (24, 101.1), (30, 103), (60, 104)])
            w = World(); w.zones([zone(ctf=ctf)])
            w.run(m1, T0 + timedelta(minutes=5), T0 + timedelta(minutes=45))
            a = w.alerts()
            self.assertEqual(len(a), 1, ctf)
            self.assertEqual(a[0]["ctf"], ctf)
            self.assertEqual(a[0]["news"]["cls"], "high")
            self.assertEqual(a[0]["c"] > a[0]["o"], True)
            self.assertIn("Confirmation: %s candle" % E.CTF_NAME[ctf], w.tg()[0])
            self.assertIn("High-impact news", w.tg()[0])
            self.assertEqual((a[0]["start"], a[0]["close_t"]), (start, close), ctf)

    def test_05_enters_never_confirms_then_expires(self):
        m1 = path([(0, 110), (20, 101), (60, 100.5), (120, 100), (180, 99.5)])     # sinks through the zone, every hour bearish
        w = World(); w.zones([zone()])
        st = w.run(m1, T0 + timedelta(minutes=5), T0 + timedelta(minutes=180), every=15)["z1"]
        self.assertEqual(st["status"], E.WAITING)
        self.assertEqual(w.alerts(), [])
        fri = datetime(2026, 12, 18, 17, 1)
        st = w.at(m1, fri - timedelta(minutes=2))["z1"]           # Friday 16:59, feed fresh: still waiting
        self.assertEqual(st["status"], E.WAITING)
        with open(os.environ["SFP_LIVE_BARS"], "w") as f: json.dump(doc(m1, fri), f)
        w.mon.tick(utc(fri))
        self.assertEqual(w.mon.st["z1"]["status"], E.EXPIRED)
        self.assertEqual(w.mon.st["z1"]["exp"], "2026-12-18 17:00")
        self.assertEqual(w.alerts(), [])

    def test_06_unfavourable_then_skip_then_confirm(self):
        # hour 09 bearish (touch), hour 10 away from the zone and bullish (not checked), hour 11 back in and bullish
        m1 = path([(0, 110), (20, 101), (60, 104), (70, 108), (120, 112), (140, 101.5), (180, 113), (200, 114)])
        w = World(); w.zones([zone()])
        st = w.run(m1, T0 + timedelta(minutes=5), T0 + timedelta(minutes=125))["z1"]
        self.assertEqual(st["status"], E.WAITING)
        self.assertTrue(st["outside"])
        self.assertEqual(st["n"], 1)
        self.assertEqual(w.alerts(), [], "a bullish hour that never touched the zone does not confirm")
        w.at(m1, T0 + timedelta(minutes=181))
        a = w.alerts()
        self.assertEqual((len(a), a[0]["start"], a[0]["n"]), (1, "2026-12-14 11:00", 2))

    def test_07_gap_across_zone(self):
        m1 = path([(0, 110), (30, 105)]) + [[T0 + timedelta(minutes=30), 97, 98, 96.8, 97.5]] + \
            [[r[0] + timedelta(minutes=31), r[1], r[2], r[3], r[4]] for r in path([(0, 97.5), (29, 99)])] + \
            [[r[0] + timedelta(minutes=60), r[1], r[2], r[3], r[4]] for r in path([(0, 99), (30, 97), (60, 98)])]
        w = World(); w.zones([zone(dir="bear", ctf="1h")])
        w.at(m1, T0 + timedelta(minutes=5))
        st = w.at(m1, T0 + timedelta(minutes=32))["z1"]
        self.assertEqual((st["status"], st["entry"], st["gap"]), (E.ENTERED, "2026-12-14 09:30", True))
        w.at(m1, T0 + timedelta(minutes=61))
        a = w.alerts()
        self.assertEqual(len(a), 1, "hour 09:00 opened 110 and closed 99: bearish, and the gap counts as touching")
        self.assertTrue(a[0]["gap"])
        self.assertIn("gapped across it", w.tg()[0])

    def test_08_data_disconnect_and_missing_15m(self):
        w = World(); w.zones([zone()])
        w.at(BULL, T0 + timedelta(minutes=5)); w.at(BULL, T0 + timedelta(minutes=25))
        # feed stops writing at 09:25; the clock runs on to 11:05
        st = w.at(BULL, T0 + timedelta(minutes=25), nowts=utc(T0 + timedelta(minutes=125)))["z1"]
        self.assertEqual(st["status"], E.UNAVAILABLE)
        self.assertEqual(st["state"], E.ENTERED)
        self.assertEqual(w.alerts(), [])
        self.assertIn("live feed stale", st["detail"])
        with open(os.path.join(w.dir, "monitor", "state.json")) as f: state = json.load(f)
        self.assertFalse(state["feed"]["ok"])
        # back, but the 10:30 15m candle is missing: hour 10:00 can never confirm
        st = w.at(BULL, T0 + timedelta(minutes=125), drop15=("2026-12-14 10:30",))["z1"]
        self.assertEqual(st["status"], E.WAITING)
        self.assertIn("2026-12-14 10:00", st["skipped"])
        self.assertEqual(w.alerts(), [])
        # file missing entirely
        os.remove(os.environ["SFP_LIVE_BARS"]); w.mon.tick(utc(T0 + timedelta(minutes=130)))
        self.assertEqual(w.mon.st["z1"]["status"], E.UNAVAILABLE)

    def test_08b_incomplete_candle_never_confirms(self):
        w = World(); w.zones([zone()])
        w.run(BULL, T0 + timedelta(minutes=5), T0 + timedelta(minutes=118))
        # 10:59: the hour is bullish so far but not complete
        st = w.at(BULL, T0 + timedelta(minutes=119, seconds=50))["z1"]
        self.assertEqual((st["status"], w.alerts()), (E.WAITING, []))
        # 11:00:10: the 10:45 candle is the last row and the file was written only 10 s after its end: not final yet
        st = w.at(BULL, T0 + timedelta(minutes=120, seconds=10), cut=T0 + timedelta(minutes=120))["z1"]
        self.assertEqual((st["status"], w.alerts()), (E.WAITING, []))
        st = w.at(BULL, T0 + timedelta(minutes=120, seconds=31), cut=T0 + timedelta(minutes=120))["z1"]
        self.assertEqual(st["status"], E.SENT)

    def test_09_restart_while_monitoring(self):
        w = World(); w.zones([zone()])
        w.run(BULL, T0 + timedelta(minutes=5), T0 + timedelta(minutes=90))
        self.assertEqual(w.mon.st["z1"]["status"], E.WAITING)
        w.boot()           # the Mac restarted; the monitor starts again from state.json
        self.assertEqual(w.mon.st["z1"]["status"], E.WAITING)
        w.at(BULL, T0 + timedelta(minutes=150))      # it was down from 10:30 to 11:30: hour 10:00 is still checked
        a = w.alerts()
        self.assertEqual((len(a), a[0]["start"]), (1, "2026-12-14 10:00"))
        self.assertTrue(a[0]["late"], "sent 30 min after the candle closed: marked late")
        self.assertIn("LATE: candle closed 11:00 ET", w.tg()[0])

    def test_10_duplicates(self):
        w = World(); w.zones([zone()])
        w.run(BULL, T0 + timedelta(minutes=5), T0 + timedelta(minutes=180))
        self.assertEqual(len(w.alerts()), 1, "later bullish hours touching the zone do not alert again")
        self.assertEqual(len(w.tg()), 1)
        w.boot(); w.at(BULL, T0 + timedelta(minutes=181))
        self.assertEqual(len(w.tg()), 1, "restart does not resend")
        os.remove(os.path.join(w.dir, "monitor", "state.json"))    # state lost, alerts.jsonl kept
        w.boot(); w.run(BULL, T0 + timedelta(minutes=5), T0 + timedelta(minutes=181), every=30)
        self.assertEqual((len(w.alerts()), len(w.tg())), (1, 1), "the same cycle never alerts twice")
        self.assertEqual(w.mon.st["z1"]["status"], E.SENT)
        # a second record for the same drawing is ignored
        w.zones([zone(), zone(id="z2")]); w.at(BULL, T0 + timedelta(minutes=181))
        self.assertNotIn("z2", w.mon.st)

    def test_10b_channel_failure_retried_without_repeats(self):
        w = World(); w.zones([zone()])
        calls = {"n": 0}

        def flaky(a, c, text=None):
            calls["n"] += 1
            if calls["n"] == 1: raise OSError("network down")
            w.sent.append(("telegram", "x")); return "ok"
        w.M.send_telegram = flaky
        w.run(BULL, T0 + timedelta(minutes=5), T0 + timedelta(minutes=121), every=4)
        st = w.mon.st["z1"]
        self.assertEqual(st["status"], E.CONFIRMED, "Telegram failed: retried, not marked sent")
        w.at(BULL, T0 + timedelta(minutes=123))
        self.assertEqual(w.mon.st["z1"]["status"], E.SENT)
        self.assertEqual([x[0] for x in w.sent].count("mac"), 1)
        self.assertEqual([x[0] for x in w.sent].count("telegram"), 1)

    def test_11_edited_and_deleted(self):
        w = World(); w.zones([zone()])
        w.run(BULL, T0 + timedelta(minutes=5), T0 + timedelta(minutes=90))
        self.assertEqual(w.mon.st["z1"]["status"], E.WAITING)
        w.zones([zone(hi=90, lo=88, rev=1)])            # edges moved below price
        st = w.at(BULL, T0 + timedelta(minutes=95))["z1"]
        self.assertEqual((st["status"], st["since"]), (E.WATCHING, "2026-12-14 10:35"))
        w.run(BULL, T0 + timedelta(minutes=100), T0 + timedelta(minutes=180))
        self.assertEqual(w.alerts(), [], "the old cycle's waiting is gone; price never reached the new zone")
        w.zones([])
        w.at(BULL, T0 + timedelta(minutes=181))
        self.assertNotIn("z1", w.mon.st)
        log_lines = [h[3] for h in st["hist"]]
        self.assertIn("zone edited: new cycle", log_lines)

    def test_12_pause_invalidate_reset(self):
        w = World(); w.zones([zone()])
        w.run(BULL, T0 + timedelta(minutes=5), T0 + timedelta(minutes=90))
        w.zones([zone(on=False)])
        st = w.run(BULL, T0 + timedelta(minutes=95), T0 + timedelta(minutes=125))["z1"]
        self.assertEqual((st["status"], w.alerts()), (E.PAUSED, []), "no candle is checked while paused")
        w.zones([zone(inv=True)])
        st = w.at(BULL, T0 + timedelta(minutes=130))["z1"]
        self.assertEqual(st["status"], E.INVALIDATED)
        w.zones([zone(cycle=1)])                           # reset: new cycle from now
        st = w.at(BULL, T0 + timedelta(minutes=131))["z1"]
        self.assertEqual(st["status"], E.WATCHING)

    def test_13_news_unavailable_and_manual(self):
        w = World(cal=None); w.zones([zone(), zone(id="z2", did="d2", news="high", ctf="5m")])
        st = w.at(BULL, T0 + timedelta(minutes=5))
        self.assertEqual(st["z1"]["news"]["cls"], "unavailable")
        self.assertEqual((st["z2"]["news"]["cls"], st["z2"]["news"]["how"]), ("high", "manual"))
        old = ["2026-12-07,08:30,USD,High,Old,,,"]
        w2 = World(cal=old); w2.zones([zone()])
        self.assertIn("does not cover", w2.at(BULL, T0 + timedelta(minutes=5))["z1"]["news"]["note"])
        self.assertEqual(E.news_class(E.norm_zone(zone(sym="EURUSD"))[0], CAL, T0)["cls"], "high")
        self.assertEqual(E.news_class(E.norm_zone(zone(sym="USDJPY"))[0], ["2026-12-14,10:00,EUR,High,x,,,"], T0)["cls"], "normal")

    def test_14_engine_basics(self):
        z, why = E.norm_zone(zone(created="2026-12-19 10:00"))      # drawn on Saturday: expires next Friday
        self.assertEqual(E.S(z["exp"]), "2026-12-25 17:00")
        self.assertIsNone(E.norm_zone(zone(exp="never"))[0]["exp"])
        self.assertIsNone(E.norm_zone(zone(dir=""))[0])
        self.assertIsNone(E.norm_zone(zone(ctf="4h"))[0])
        self.assertEqual(E.norm_zone(zone(hi=1, lo=2))[0]["hi"], 2.0)
        self.assertEqual(E.S(E.ny(utc(datetime(2026, 12, 14, 9, 30)))), "2026-12-14 09:30")
        self.assertEqual(E.S(E.ny(datetime(2026, 7, 1, 13, 30, tzinfo=timezone.utc).timestamp())), "2026-07-01 09:30")
        self.assertFalse(E.favourable(z, 100, 100), "a doji is not favourable")


class FakeSource:
    """A price source with marketdata's own cache and re-read code, fed from simulated 1m candles."""
    def __new__(cls, m1, clock, fail):
        sys.path.append(os.path.join(HERE, "..", ".."))
        from marketdata import hyperliquid as hl
        def post(body):
            if fail[0]: raise OSError("offline")
            q = body["req"]; mins = {"1m": 1, "5m": 5, "15m": 15}[q["interval"]]
            rs = agg([r for r in m1 if utc(r[0]) < clock[0]], mins)
            return [{"t": int(utc(r[0]) * 1000), "o": str(r[1]), "h": str(r[2]), "l": str(r[3]), "c": str(r[4])}
                    for r in rs if q["startTime"] <= utc(r[0]) * 1000 + mins * 60000 - 1 and utc(r[0]) * 1000 <= q["endTime"]]
        return hl.Hyperliquid(post=post, clock=lambda: clock[0], budget=250)


class NoBinance:
    def down(self): return False
    def has(self, coin): return ""


class Perps(unittest.TestCase):
    SYM = "HL:xyz:AMD"

    def world(self, m1, **k):
        w = World(); w.zones([zone(sym=self.SYM, **k)])
        w.clock, w.fail = [utc(T0)], [False]
        self.feed(w, m1)
        return w

    def feed(self, w, m1):
        import perp_bars as PB
        w.src = FakeSource(m1, w.clock, w.fail)
        w.mon.perps = PB.PerpFeed(make=lambda: (w.src, NoBinance()), clock=lambda: w.clock[0])

    def go(self, w, a, b, every=30, live=True):
        t = a * 60
        while t <= b * 60:
            now = T0 + timedelta(seconds=t); w.clock[0] = utc(now)
            if live:
                with open(os.environ["SFP_LIVE_BARS"], "w") as f: json.dump({"_utc": int(utc(now) * 1000), "NQ": {}}, f)
            w.mon.tick(utc(now)); w.mon.perps.poll(); w.mon.tick(utc(now))
            t += every
        return w.mon.st.get("z1")

    def test_confirms_once_at_the_close(self):
        w = self.world(BEAR, hi=110, lo=108, dir="bear")
        self.assertEqual(self.go(w, 5, 18)["status"], E.WATCHING)
        self.assertEqual(self.go(w, 20, 30)["status"], E.ENTERED)
        self.assertEqual(self.go(w, 30, 120)["status"], E.WAITING)
        self.assertEqual(w.alerts(), [])
        self.assertEqual(self.go(w, 120, 122)["status"], E.SENT)
        a, = w.alerts()
        self.assertEqual((a["start"], a["sym"], a["late"]), ("2026-12-14 10:00", self.SYM, False))
        self.go(w, 122, 170)
        self.assertEqual(len(w.alerts()), 1)
        self.assertEqual(w.mon.perps.wanted, {}, "no more requests once the zone has alerted")

    def test_works_without_the_ctrader_feed(self):
        w = self.world(BEAR, hi=110, lo=108, dir="bear")
        self.assertEqual(self.go(w, 5, 122, live=False)["status"], E.SENT)

    def test_5m(self):
        w = self.world(BEAR, hi=110, lo=108, dir="bear", ctf="5m")
        self.assertEqual(self.go(w, 5, 50)["status"], E.SENT)

    def test_outage_never_confirms_then_catches_up(self):
        w = self.world(BEAR, hi=110, lo=108, dir="bear")
        self.go(w, 5, 70)
        w.fail[0] = True
        st = self.go(w, 71, 130)
        self.assertEqual((st["status"], w.alerts()), (E.UNAVAILABLE, []))
        self.assertIn("stale", st["detail"])
        w.fail[0] = False
        self.assertEqual(self.go(w, 131, 133)["status"], E.SENT)
        self.assertTrue(w.alerts()[0]["late"])

    def test_no_prices_at_all(self):
        w = self.world(BEAR); w.fail[0] = True
        st = self.go(w, 5, 8)
        self.assertEqual(st["status"], E.UNAVAILABLE)
        self.assertIn("offline", st["detail"])

    def test_paused_perp_is_not_read_and_ctrader_zones_go_on(self):
        w = self.world(BEAR)
        w.zones([zone(sym=self.SYM, on=False), zone(id="z2", did="d2")])
        w.clock[0] = utc(T0 + timedelta(minutes=25))
        w.at(BULL, T0 + timedelta(minutes=5))
        st = w.at(BULL, T0 + timedelta(minutes=25)); w.mon.perps.poll()
        self.assertEqual((st["z1"]["status"], st["z2"]["status"]), (E.PAUSED, E.ENTERED))
        self.assertEqual(w.src.spent, [])

    def test_budget_with_five_perps(self):
        w = self.world(BEAR)
        w.zones([zone(id="z%d" % i, did="d%d" % i, sym="HL:xyz:S%d" % i, hi=300, lo=299) for i in range(1, 6)])
        spent = []
        real = w.src._spend
        w.src._spend = lambda n: (real(n), spent.append((w.clock[0], n)))
        self.go(w, 0, 20)
        for t, _ in spent: self.assertLessEqual(sum(n for u, n in spent if t - 60 < u <= t), 250)
        self.assertEqual({z["status"] for z in w.mon.st.values()}, {E.WATCHING}, "all five stay fresh")

    def test_gold_perp_uses_the_charts_ctrader_candles(self):
        w = self.world(BEAR); w.zones([zone(sym="HL:xyz:XYZ100")])      # the source would give BEAR; the live feed holds BULL for NQ
        w.run(BULL, T0 + timedelta(minutes=5), T0 + timedelta(minutes=125))
        a, = w.alerts()
        self.assertEqual((a["code"], a["sym"], a["c"]), ("NQ", "HL:xyz:XYZ100", 106.0))
        self.assertEqual((w.mon.perps.wanted, w.src.spent), ({}, []))

    def test_twin_with_old_ctrader_candles_uses_the_perp(self):
        w = self.world(BEAR); w.zones([zone(sym="HL:xyz:XYZ100", hi=110, lo=108, dir="bear")])
        self.assertEqual(self.go(w, 5, 122)["status"], E.SENT)          # go() writes a feed without NQ candles
        self.assertEqual(w.alerts()[0]["code"], "HL:xyz:XYZ100")

    def test_perp_follows_its_markets_news(self):
        w = self.world(BEAR); w.clock[0] = utc(T0)
        w.zones([zone(sym="HL:xyz:EUR"), zone(id="z2", did="d2", sym="HL:xyz:AMD")])
        self.go(w, 5, 6)
        ev = {k: [e["ccy"] for e in z["news"]["events"]] for k, z in w.mon.st.items()}
        self.assertEqual(ev, {"z1": ["USD", "EUR"], "z2": ["USD"]})


class WakeClaude(unittest.TestCase):
    URL = "https://api.anthropic.com/v1/claude_code/routines/trig_01ABC/fire"

    def monitor(self):
        import zone_monitor
        World()
        M = importlib.reload(zone_monitor); M.log = lambda *a: None
        self.posts = []
        M.post = lambda url, data, headers=None, timeout=15: self.posts.append((url, data, headers)) or {"claude_code_session_url": "https://claude.ai/code/session_1"}
        return M

    def test_fires_the_task_with_the_alert(self):
        M = self.monitor()
        r = M.send_claude({}, {"claude_url": self.URL, "claude_token": "sk-ant-x"}, "the alert")
        (url, data, h), = self.posts
        self.assertEqual((url, data, h["Authorization"]), (self.URL, {"text": "the alert"}, "Bearer sk-ant-x"))
        self.assertEqual((h["anthropic-beta"], h["anthropic-version"]), ("experimental-cc-routine-2026-04-01", "2023-06-01"))
        self.assertIn("session_1", r)

    def test_token_only_goes_to_anthropic(self):
        M = self.monitor()
        for u in ("https://evil.example/fire", self.URL + "@evil.example", self.URL.replace("https", "http"), ""):
            self.assertIn("skipped", M.send_claude({}, {"claude_url": u, "claude_token": "sk-ant-x"}, "x"), u)
        self.assertEqual(self.posts, [])


class Notices(unittest.TestCase):
    def test_entry_once_even_after_a_restart(self):
        w = World(); w.zones([zone()])
        w.at(BULL, T0 + timedelta(minutes=5)); self.assertEqual([n for n in w.notes if "entry" in n[1]], [])
        w.at(BULL, T0 + timedelta(minutes=25)); w.boot(); w.at(BULL, T0 + timedelta(minutes=26))
        e = [n for n in w.notes if n[1].startswith("entry")]
        self.assertEqual([n[0] for n in e], ["mac", "telegram", "claude"])
        self.assertIn("closes at 10:00 ET", e[0][2]); self.assertIn("not confirmed", e[0][2])
        w.zones([zone(cycle=1)])
        w.at(BULL, T0 + timedelta(minutes=27)); w.at(BULL, T0 + timedelta(minutes=29))
        self.assertEqual(len([n for n in w.notes if n[1] == "entry:z1:0:1"]), 3)

    def test_old_entry_found_after_sleep_is_not_announced(self):
        w = World(); w.zones([zone()])
        w.at(BULL, T0 + timedelta(minutes=5)); st = w.at(BULL, T0 + timedelta(minutes=55))["z1"]
        self.assertEqual(st["status"], E.ENTERED)
        self.assertEqual([n for n in w.notes if n[1].startswith("entry")], [])

    def test_news_30_minutes_ahead_for_watched_markets_only(self):
        w = World(); w.zones([zone(), zone(id="z2", did="d2", sym="EURUSD", hi=3, lo=2, code="EURUSD")])
        news = lambda: [n for n in w.notes if n[0] == "mac" and n[1].startswith("news")]
        w.at(BULL, T0 + timedelta(minutes=25)); self.assertEqual(news(), [])          # 10:00 is 35 minutes away
        w.at(BULL, T0 + timedelta(minutes=31)); w.at(BULL, T0 + timedelta(minutes=40))
        n, = news()
        self.assertEqual(n[1], "news:2026-12-14 10:00")
        self.assertIn("EUR ECB thing", n[2]); self.assertIn("concerns: EURUSD", n[2])
        w2 = World(); w2.zones([zone(on=False)]); w2.at(BULL, T0 - timedelta(minutes=45))
        self.assertEqual(w2.notes, [])

    def test_failed_channel_is_retried_then_dropped(self):
        w = World(); w.zones([zone()]); tries = []
        def send(name, n, c):
            tries.append(name)
            if name == "claude": raise OSError("offline")
        w.M.send_note = send
        w.at(BULL, T0 + timedelta(minutes=5))
        for m in range(20, 40): w.at(BULL, T0 + timedelta(minutes=m))
        self.assertEqual((tries.count("mac"), tries.count("telegram")), (1, 1))
        self.assertTrue(5 <= tries.count("claude") <= 11, tries.count("claude"))
        self.assertEqual(w.mon.notes, [])

    def test_slow_service_does_not_hold_up_the_checks(self):
        import threading, time
        w = World(); w.zones([zone()]); go = threading.Event(); w.M.send_note = lambda *a: go.wait(5) and "ok"
        w.mon.bg = True
        w.at(BULL, T0 + timedelta(minutes=5)); t = time.time()
        st = w.at(BULL, T0 + timedelta(minutes=25))["z1"]
        th = threading.Thread(target=w.mon.send_notes, args=({}, utc(T0 + timedelta(minutes=25)))); th.start()
        w.at(BULL, T0 + timedelta(minutes=26))
        self.assertLess(time.time() - t, 1); self.assertEqual(st["status"], E.ENTERED)
        go.set(); th.join(5); self.assertEqual(w.mon.notes, [])

    def test_damaged_price_file_is_like_a_missing_one(self):
        w = World(); w.zones([zone()]); w.at(BULL, T0 + timedelta(minutes=5))
        for txt in ('{"_utc":"x"}', "[]", "null", "{", '{"_utc":null}'):
            with open(os.environ["SFP_LIVE_BARS"], "w") as f: f.write(txt)
            w.mon.tick(utc(T0 + timedelta(minutes=6)))
            self.assertEqual(w.mon.st["z1"]["status"], E.UNAVAILABLE, txt)
        self.assertEqual(w.at(BULL, T0 + timedelta(minutes=25))["z1"]["status"], E.ENTERED)


if __name__ == "__main__":
    unittest.main()

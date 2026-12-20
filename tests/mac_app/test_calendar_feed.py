"""Calendar feed in mac-app/server.py (T-44). No network: cal_refresh() gets a fake fetcher with sample answers shaped like
Forex Factory's weekly feed ({title, country, date, impact, forecast, previous}) and Nasdaq's earnings calendar
({data: {rows: [{symbol, name, marketCap, time}]}}). Run: python3 -m unittest tests/mac_app/test_calendar_feed.py"""
import datetime, importlib.util, json, os, sys, tempfile, unittest

HERE = os.path.dirname(os.path.abspath(__file__))
SRV = os.path.join(HERE, "..", "..", "mac-app", "server.py")


def load(home):
    os.environ["HOME"] = home
    os.environ["MD_CAL_DIR"] = os.path.join(home, "TradingCharts")
    spec = importlib.util.spec_from_file_location("md_server_cal", SRV)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


FF_THIS = [
    {"title": "CPI m/m", "country": "USD", "date": "2026-12-22T08:30:00-05:00", "impact": "High", "forecast": "0.3%", "previous": "0.2%"},
    {"title": "Christmas Day", "country": "USD", "date": "2026-12-25T00:00:00-05:00", "impact": "Holiday", "forecast": "", "previous": ""},
    {"title": "Tankan Manufacturing Index", "country": "JPY", "date": "2026-12-20T18:50:00-05:00", "impact": "Low", "forecast": "26", "previous": "24"},
    {"title": "German Ifo", "country": "EUR", "date": "2026-12-21T09:00:00Z", "impact": "Medium", "forecast": "88.1", "previous": "87.9"},
]
FF_NEXT = [{"title": "Unemployment Claims", "country": "USD", "date": "2026-12-31T08:30:00-05:00", "impact": "Medium", "forecast": "220K", "previous": "218K"}]
NQ = {"2026-12-21": {"data": {"rows": [
    {"symbol": "MU", "name": "Micron Technology, Inc.", "marketCap": "$145,000,000,000", "time": "time-after-hours"},
    {"symbol": "TINY", "name": "Tiny Co", "marketCap": "$900,000,000", "time": "time-pre-market"},
    {"symbol": "NKE", "name": "Nike, Inc.", "marketCap": "$95,000,000,000", "time": "time-after-hours"},
    {"symbol": "FDX", "name": "FedEx", "marketCap": "$70,000,000,000", "time": "time-not-supplied"}]}}}


def fake(fail=()):
    def get(url):
        if any(f in url for f in fail): raise OSError("blocked")
        if url.endswith("thisweek.json"): return FF_THIS
        if url.endswith("nextweek.json"): return FF_NEXT
        d = url.rsplit("=", 1)[1]
        return NQ.get(d, {"data": {"rows": []}})
    return get


class CalFeed(unittest.TestCase):
    def setUp(self):
        self.home = tempfile.mkdtemp()
        self.m = load(self.home)

    def read(self, p):
        with open(p, encoding="utf-8") as f: return f.read().splitlines()

    def test_ny_wall(self):
        u = datetime.datetime(2026, 12, 22, 13, 30, tzinfo=datetime.timezone.utc)
        self.assertEqual(self.m.ny_wall(u).strftime("%H:%M"), "08:30")      # winter: UTC-5
        u = datetime.datetime(2026, 7, 1, 12, 30, tzinfo=datetime.timezone.utc)
        self.assertEqual(self.m.ny_wall(u).strftime("%H:%M"), "08:30")      # summer: UTC-4
        self.assertEqual(self.m.ny_wall(datetime.datetime(2026, 3, 8, 6, 59)).hour, 1)   # before the March switch
        self.assertEqual(self.m.ny_wall(datetime.datetime(2026, 3, 8, 7, 0)).hour, 3)
        self.assertEqual(self.m.ny_wall(datetime.datetime(2026, 11, 1, 5, 59)).hour, 1)
        self.assertEqual(self.m.ny_wall(datetime.datetime(2026, 11, 1, 6, 0)).hour, 1)

    def test_fresh_files(self):
        r = self.m.cal_refresh(get=fake(), today=datetime.date(2026, 12, 21))
        self.assertEqual(r["news"][0], 5)
        L = self.read(self.m.CAL_NEWS)
        self.assertEqual(L[0], "date,time_et,currency,impact,event,forecast,previous,actual")
        self.assertIn("2026-12-22,08:30,USD,High,CPI m/m,0.3%,0.2%,", L)
        self.assertIn("2026-12-25,,USD,Holiday,Christmas Day,,,", L)
        self.assertIn("2026-12-21,04:00,EUR,Medium,German Ifo,88.1,87.9,", L)      # 09:00 UTC = 04:00 New York
        self.assertEqual(L[1].split(",")[0], "2026-12-20")                         # sorted by date
        E = self.read(self.m.CAL_EARN)
        self.assertEqual(E[0], "date,time,ticker,company,market_cap_b,indices")
        self.assertIn('2026-12-21,After close,MU,"Micron Technology, Inc.",145,US100 US500', E)
        self.assertIn('2026-12-21,After close,NKE,"Nike, Inc.",95,US500 US30', E)
        self.assertIn("2026-12-21,,FDX,FedEx,70,US500", E)
        self.assertFalse(any(",TINY," in l for l in E))                            # under $10B left out

    def test_merge_keeps_actuals_and_other_rows(self):
        os.makedirs(self.m.CAL_DIR)
        with open(self.m.CAL_NEWS, "w") as f:
            f.write("date,time_et,currency,impact,event,forecast,previous,actual\n"
                    "2026-12-10,08:30,USD,High,CPI m/m,0.3%,0.2%,0.3%\n"
                    "2026-12-22,08:30,USD,High,CPI m/m,0.2%,0.2%,0.4%\n")
        with open(self.m.CAL_EARN, "w") as f:
            f.write("date,time,ticker,company,market_cap_b,indices\n2026-12-21,,MU,Micron Technology,140,US100 US500\n2026-12-01,After close,CRM,Salesforce,250,US500 US30\n")
        r = self.m.cal_refresh(get=fake(), today=datetime.date(2026, 12, 21))
        L = self.read(self.m.CAL_NEWS)
        self.assertIn("2026-12-10,08:30,USD,High,CPI m/m,0.3%,0.2%,0.3%", L)        # older row kept
        self.assertIn("2026-12-22,08:30,USD,High,CPI m/m,0.3%,0.2%,0.4%", L)        # forecast updated, actual kept
        self.assertEqual(sum(1 for l in L if ",CPI m/m," in l), 2)
        E = self.read(self.m.CAL_EARN)
        self.assertIn("2026-12-21,After close,MU,Micron Technology,140,US100 US500", E)   # existing row kept, empty time filled
        self.assertIn("2026-12-01,After close,CRM,Salesforce,250,US500 US30", E)
        self.assertEqual(sum(1 for l in E if ",MU," in l), 1)
        r2 = self.m.cal_refresh(get=fake(), today=datetime.date(2026, 12, 21))
        self.assertEqual(r2["news"], (0, 0, False))                                  # second pass: nothing to write
        self.assertEqual(r2["earnings"], (0, False))

    def test_failures_change_nothing(self):
        os.makedirs(self.m.CAL_DIR)
        with open(self.m.CAL_NEWS, "w") as f: f.write("date,time_et,currency,impact,event,forecast,previous,actual\n2026-12-10,08:30,USD,High,CPI m/m,,,0.3%\n")
        before = open(self.m.CAL_NEWS).read()
        r = self.m.cal_refresh(get=fake(fail=("faireconomy", "nasdaq")), today=datetime.date(2026, 12, 21))
        self.assertTrue(str(r["news"]).startswith("not updated"))
        self.assertTrue(str(r["earnings"]).startswith("not updated"))
        self.assertEqual(open(self.m.CAL_NEWS).read(), before)
        self.assertFalse(os.path.exists(self.m.CAL_EARN))
        r = self.m.cal_refresh(get=fake(fail=("nextweek",)), today=datetime.date(2026, 12, 21))   # next week not out yet: this week still merged
        self.assertEqual(r["news"][0], 4)

    def test_earnings_off(self):
        os.environ["MD_EARNINGS_OFF"] = "1"
        try:
            r = self.m.cal_refresh(get=fake(), today=datetime.date(2026, 12, 21))
        finally:
            del os.environ["MD_EARNINGS_OFF"]
        self.assertNotIn("earnings", r)
        self.assertFalse(os.path.exists(self.m.CAL_EARN))

    def test_app_reads_the_file(self):
        """The app splits each line by position: date,time,ccy,imp,ev,fc,pv,ac (ecWeekRows); the written lines keep that order."""
        self.m.cal_refresh(get=fake(), today=datetime.date(2026, 12, 21))
        for l in self.read(self.m.CAL_NEWS)[1:]:
            self.assertRegex(l, r"^\d{4}-\d\d-\d\d,(\d\d:\d\d)?,[A-Z]{3},(High|Medium|Low|Holiday),")


if __name__ == "__main__":
    unittest.main()

"""Tests for the cTrader trade import in mac-app/server.py (T-40, 18 Dec 2026).

    python3 -m unittest discover -s tests/mac_app -v
"""
import importlib.util, json, os, shutil, tempfile, unittest

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def load(tmp):
    spec = importlib.util.spec_from_file_location("md_server_under_test", os.path.join(ROOT, "mac-app", "server.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    m.DATA = os.path.join(tmp, "data")
    m.DB = os.path.join(m.DATA, "journal-data.json")
    m.CT_SEEN = os.path.join(m.DATA, "ctrader-imported.json")
    m.CT_TRADES = os.path.join(tmp, "trades.json")
    m.STORE.clear()
    return m


GOLD = {"id": "ct-501", "positions": [501, 502], "sym": "XAUUSD", "side": "short", "open": "2026-12-17 08:00",
        "close": "2026-12-17 13:01", "entry": 3665.0, "exit": 3640.0, "volume": 2.0, "gross": 50.0, "swap": -1.0,
        "commission": -14.0, "net": 35.0}


class Import(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.m = load(self.tmp)

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def trades(self, T, ccy="USD"):
        with open(self.m.CT_TRADES, "w") as f:
            json.dump({"ccy": ccy, "trades": T}, f)

    def test_adds_a_journal_trade_and_saves(self):
        self.trades([GOLD])
        self.assertEqual(self.m.ct_import(), 1)
        d = self.m.STORE["trades/ct-501"]
        self.assertEqual((d["date"], d["week"], d["asset"], d["side"], d["time"], d["entry"], d["exit"], d["stop"], d["r"], d["usd"]),
                         ("2026-12-17", "2026-12-14", "XAUUSD", "short", "08:00", "3665.0", "3640.0", "", "", "35.0"))
        self.assertEqual(d["by"], "ctrader")
        self.assertEqual(d["note"], "From cTrader: closed 17 Dec 13:01 New York, net +35.00 USD, 2 positions (scaled in)")
        with open(self.m.DB) as f:
            self.assertIn("trades/ct-501", json.load(f))

    def test_other_currency_keeps_usd_empty(self):
        self.trades([dict(GOLD, net=2034.5)], ccy="INR")
        self.m.ct_import()
        d = self.m.STORE["trades/ct-501"]
        self.assertEqual(d["usd"], "")
        self.assertIn("net +2,034.50 INR", d["note"])
        self.assertEqual(d["ctrader"]["ccy"], "INR")

    def test_added_once_and_your_edits_stay(self):
        self.trades([GOLD])
        self.m.ct_import()
        self.m.STORE["trades/ct-501"]["r"] = "2"
        self.assertEqual(self.m.ct_import(), 0)
        self.assertEqual(self.m.STORE["trades/ct-501"]["r"], "2")

    def test_deleted_trade_stays_deleted(self):
        self.trades([GOLD])
        self.m.ct_import()
        del self.m.STORE["trades/ct-501"]
        m2 = load(self.tmp)                                   # also across a restart of the server
        self.assertEqual(m2.ct_import(), 0)
        self.assertNotIn("trades/ct-501", m2.STORE)

    def test_trade_logged_by_hand_is_not_added_twice(self):
        self.m.STORE["trades/t1"] = {"date": "2026-12-17", "asset": "XAUUSD", "side": "short", "r": "1"}
        self.trades([GOLD])
        self.assertEqual(self.m.ct_import(), 0)
        self.assertEqual([k for k in self.m.STORE if k.startswith("trades/")], ["trades/t1"])

    def test_two_cTrader_trades_on_one_day_both_come_in(self):
        self.trades([GOLD, dict(GOLD, id="ct-600", positions=[600], open="2026-12-17 09:30", close="2026-12-17 09:50")])
        self.assertEqual(self.m.ct_import(), 2)

    def test_bad_or_missing_file_changes_nothing(self):
        self.assertEqual(self.m.ct_import(), 0)
        with open(self.m.CT_TRADES, "w") as f:
            f.write("{half")
        self.assertEqual(self.m.ct_import(), 0)
        self.trades([{"id": "../x", "open": "2026-12-17 08:00"}, {"id": "ct-7"}])
        self.assertEqual(self.m.ct_import(), 0)
        self.assertEqual(self.m.STORE, {})

    def test_week_of(self):
        self.assertEqual(self.m.week_of("2026-12-20"), "2026-12-14")      # Sunday -> that week's Monday
        self.assertEqual(self.m.week_of("2026-12-14"), "2026-12-14")


if __name__ == "__main__":
    unittest.main()

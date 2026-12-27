"""get_chart_state (CA1) in the Market Desk connector. Run:  python3 -m unittest discover -s tests/connector -v

No browser here: a stand-in for chart_picture.py --state answers with a small page result and records what it was asked, so
these tests cover the switch (off by default: the tool list doesn't change), the answer's shape (New York times, each
rectangle's Watch as list_zones gives it, the size cap), errors, and that the page script only reads."""
import calendar, json, os, re, shutil, sys, tempfile, unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "connector"))
_TMP = tempfile.mkdtemp(prefix="mdc-state-")
for k, v in dict(MDC_HOME=_TMP, MDC_CONF=os.path.join(_TMP, "conf"), MDC_QUIET="1", MDC_NOW="2026-12-15 10:00",
                 MDC_NOW_UTC=str(calendar.timegm((2026, 12, 15, 15, 0, 5))), MDC_APP_URL="http://127.0.0.1:9").items():
    os.environ.setdefault(k, v)          # the other test files may have set them first; the same values work for all
import market_desk_mcp as M  # noqa: E402
import chart_picture as R    # noqa: E402

T = calendar.timegm((2026, 12, 15, 9, 45, 0))
STORE = {"settings/app": {"assets": ["EURUSD", "XAUUSD"]},
         "drawings/dG": {"type": "rect", "sym": "XAUUSD", "p1": 2650, "p2": 2640.5, "t1": T - 900, "t2": T},
         "watchzones/w1": {"id": "w1", "did": "dG", "sym": "XAUUSD", "dir": "bear", "ctf": "15m", "rev": 0, "cycle": 0}}


def page(drawings=1, label="supply"):
    return {"symbol": "XAUUSD", "timeframe": "m15", "decimals": 2, "today": "2026-12-15", "week_of": "2026-12-14",
            "last": {"time": T, "open": 1, "high": 3, "low": 0.5, "close": 2},
            "week": {"bias": None, "profile": "High / low not formed yet", "starred": False},
            "session_rules": {"rules": [["h", "Big range day", "x"], ["w", "a", "b"], ["c", "c", "d"], ["n", "e", "f"]], "suggested": "New York"},
            "ict": {"shown": True, "levels": [{"kind": "range", "name": "CBDR", "high": 2, "low": 1, "from": T - 900, "to": T, "on": True},
                                              {"kind": "open", "name": "Weekly open", "price": 2, "from": T, "on": False}]},
            "drawings": [{"id": "dG", "type": "rect", "label": label, "t1": T - 900, "t2": T, "p1": 2650, "p2": 2640.5}] +
                        [{"id": "h%d" % i, "type": "hline", "price": i, "label": label} for i in range(drawings - 1)],
            "positions": [{"id": "p1", "side": "long", "time": T - 900, "outcome": "Target hit", "outcome_time": T, "r": 2.0, "lots": 0.45}],
            "alerts": []}


FAKE = r'''
import json, sys, time
a = sys.argv[1:]
log, mode, answer = %r, %r, %r
with open(log, "a") as f:
    f.write(json.dumps(a) + "\n")
if mode == "slow":
    time.sleep(5)
if mode == "fail":
    print(json.dumps({"ok": False, "error": "no chart for XAUUSD: No cTrader prices for Gold"})); sys.exit(1)
if mode == "garbage":
    sys.exit(1)
print(answer)
'''


class State(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp(prefix="mdc-state-conf-")
        self.env = os.environ.get("MDC_CONF")
        os.environ["MDC_CONF"] = self.dir
        self.log = os.path.join(self.dir, "calls.jsonl")
        self.keep = (M.load_store, M.CP.RENDER, M.CP.TIMEOUT)
        M.load_store = lambda: (json.loads(json.dumps(STORE)), "test")
        self.fake("ok")

    def tearDown(self):
        M.load_store, M.CP.RENDER, M.CP.TIMEOUT = self.keep
        if self.env is None:
            os.environ.pop("MDC_CONF", None)
        else:
            os.environ["MDC_CONF"] = self.env
        shutil.rmtree(self.dir, ignore_errors=True)

    def fake(self, mode, answer=None):
        p = os.path.join(self.dir, "fake_render.py")
        with open(p, "w") as f:
            f.write(FAKE % (self.log, mode, json.dumps({"ok": True, "state": answer or page()})))
        M.CP.RENDER = p

    def switch_on(self, on=True):
        M.save_private("pictures.json", {"on": on, "python": sys.executable, "browsers": "", "channel": ""})

    def rpc(self, method, params=None):
        return M.rpc({"jsonrpc": "2.0", "id": 1, "method": method, "params": params or {}})

    def names(self):
        return [t["name"] for t in self.rpc("tools/list")["result"]["tools"]]

    def state(self, **args):
        return self.rpc("tools/call", {"name": "get_chart_state", "arguments": args})["result"]

    def calls(self):
        try:
            with open(self.log) as f:
                return [json.loads(l) for l in f]
        except OSError:
            return []

    def test_off_by_default(self):
        self.assertEqual(self.names(), [t[0] for t in M.TOOLS])
        r = self.rpc("tools/call", {"name": "get_chart_state", "arguments": {"symbol": "XAUUSD"}})
        self.assertEqual(r["error"]["code"], -32602)
        self.switch_on(False)
        self.assertNotIn("get_chart_state", self.names())
        self.assertEqual(self.calls(), [])

    def test_listed_when_on(self):
        self.switch_on()
        tools = {t["name"]: t for t in self.rpc("tools/list")["result"]["tools"]}
        t = tools["get_chart_state"]
        self.assertTrue(t["annotations"]["readOnlyHint"])
        self.assertEqual(t["inputSchema"]["required"], ["symbol"])
        for words in ("Read-only", "New York", "never infer"):
            self.assertIn(words, t["description"])
        self.assertEqual(list(tools)[:len(M.TOOLS)], [x[0] for x in M.TOOLS])
        self.assertEqual(M.VERSION, "1.4.1")

    def test_shape(self):
        self.switch_on()
        r = self.state(symbol="gold")
        self.assertFalse(r["isError"], r)
        self.assertEqual([c["type"] for c in r["content"]], ["text"])
        s = r["structuredContent"]
        self.assertEqual((s["symbol"], s["timeframe"], s["as_of"]), ("XAUUSD", "15m", "2026-12-15 10:00"))
        self.assertEqual((s["last"]["price"], s["last"]["candle_time_ny"]), (2, "2026-12-15 09:45"))
        self.assertIsNone(s["week"]["bias"])
        d = s["drawings"][0]
        self.assertEqual((d["time1_ny"], d["time2_ny"], d["price1"], d["price2"]), ("2026-12-15 09:30", "2026-12-15 09:45", 2650, 2640.5))
        self.assertEqual(d["watch"], self.rpc("tools/call", {"name": "list_zones", "arguments": {"symbol": "XAUUSD"}})
                         ["result"]["structuredContent"]["zones"][0]["watch"])
        self.assertEqual((s["positions"][0]["time_ny"], s["positions"][0]["outcome_time_ny"]), ("2026-12-15 09:30", "2026-12-15 09:45"))
        self.assertEqual([x["status"] for x in s["session_rules"]["rules"]], ["hit", "warning", "clear", "not checked"])
        self.assertEqual(s["ict"]["levels"][0]["from_ny"], "2026-12-15 09:30")
        self.assertNotIn("truncated", s)
        a = self.calls()[0]
        self.assertIn("--state", a)
        self.assertNotIn("--out", a)
        self.assertEqual((a[a.index("--sym") + 1], a[a.index("--tf") + 1], a[a.index("--app") + 1]), ("XAUUSD", "m15", M.app_url()))

    def test_long_answers_say_truncated(self):
        self.switch_on()
        self.fake("ok", page(drawings=400, label="x" * 2000))
        s = self.state(symbol="XAUUSD")["structuredContent"]
        self.assertLess(len(json.dumps(s)), M.CP.MAX_STATE + 1000)
        self.assertEqual(s["truncated"]["drawings"] + len(s["drawings"]), 400)
        self.assertEqual(s["drawings"][0]["id"], "dG")                  # a watched rectangle is never the first to go
        self.assertTrue(s["drawings"][0]["label"].endswith("(cut)"))

    def test_oldest_alerts_go_first_and_errors_are_capped(self):
        self.switch_on()
        p = page(drawings=1)
        p["alerts"] = [{"id": "a%d" % i, "price": i, "label": "y" * 500} for i in range(300)]     # as the app keeps them: oldest first
        p["could_not_read"] = ["drawing x: bad"] * 30 + ["e%d" % i for i in range(40)]
        self.fake("ok", p)
        s = self.state(symbol="XAUUSD")["structuredContent"]
        self.assertEqual(s["alerts"][-1]["id"], "a299")
        self.assertEqual(s["alerts"][0]["id"], "a%d" % s["truncated"]["alerts"])
        self.assertEqual((len(s["could_not_read"]), s["could_not_read"][-1]), (21, "... and 21 more"))

    def test_manual_exit_and_calendar_rules_in_the_page_script(self):
        js = R.STATE_JS                              # run for real by real_chart_state.py
        self.assertIn('o.kind==="manual"||o.t===t.t?null:o.t', js)
        self.assertIn("calendar_loaded:!!EC.news&&!EC.err", js)
        self.assertIn("EC.last>=today", js)
        for name in ("Ahead of NFP", "Holiday / long weekend", "News in London", "Multiple news drivers", "FOMC whipsaw"):
            self.assertIn('"%s"' % name, js)

    def test_errors(self):
        self.switch_on()
        r = self.state(symbol="XAUUSD", timeframe="3m")
        self.assertTrue(r["isError"])
        self.assertIn("timeframe must be", r["content"][0]["text"])
        self.assertEqual(self.calls(), [])
        for mode, msg in (("fail", "No cTrader prices for Gold"), ("garbage", "gave no answer"), ("slow", "took longer than 1 seconds")):
            self.fake(mode)
            if mode == "slow":
                M.CP.TIMEOUT = 1
            r = self.state(symbol="XAUUSD")
            self.assertTrue(r["isError"])
            self.assertIn(msg, r["content"][0]["text"])

    def test_app_exports_what_the_page_script_reads(self):
        with open(os.path.join(ROOT, "app", "market-desk.html"), encoding="utf-8") as f:
            app = f.read()
        given = re.search(r"function mdState\(\)\{return\{([^}]*)\}\}", app).group(1)
        self.assertIn("{%s}=mdState()" % given, R.STATE_JS)
        with open(os.path.join(ROOT, "connector", "chart_picture.py"), encoding="utf-8") as f:
            self.assertNotIn("typeof EX===", f.read())              # EX is inside the app's block, never a page global

    def test_page_script_only_reads(self):
        js = R.STATE_JS
        for word in ("dkPut", "dkDrop", "dkKeepRes", "wzPut", "wzSave", "wzDel", "saveSettings", "chsSave", "mdAlertsSet", "db.doc",
                     "db.collection", "setItem", "writeFile", "fetch(", "XMLHttpRequest", ".click("):
            self.assertNotIn(word, js, word)
        self.assertIsNone(re.search(r"DK\.(drw|pos)\[[^\]]*\]\s*=[^=]", js))
        self.assertIn("finally{Object.assign(ICTO,set)}", js)           # the ICT switches are put back


if __name__ == "__main__":
    unittest.main()

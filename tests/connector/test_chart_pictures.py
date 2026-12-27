"""Chart pictures (CP1) in the Market Desk connector. Run:  python3 -m unittest discover -s tests/connector -v

No browser here: a stand-in for chart_picture.py writes a tiny PNG and records what it was asked, so these tests cover
the switch (off by default, so the tool list doesn't change), the tool's checks and answer (an MCP image), failures and
time-outs, and the picture browser's read-only rule (every save is answered locally; other sites are blocked).
The real picture needs Playwright and Chromium and is drawn by  python3 market_desk_mcp.py --pictures test  on the server."""
import base64, calendar, json, os, shutil, sys, tempfile, unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "connector"))
_TMP = tempfile.mkdtemp(prefix="mdc-pic-")
for k, v in dict(MDC_HOME=_TMP, MDC_CONF=os.path.join(_TMP, "conf"), MDC_QUIET="1", MDC_NOW="2026-12-15 10:00",
                 MDC_NOW_UTC=str(calendar.timegm((2026, 12, 15, 15, 0, 5))), MDC_APP_URL="http://127.0.0.1:9").items():
    os.environ.setdefault(k, v)          # test_connector.py may have set them first; the same values work for both
import market_desk_mcp as M  # noqa: E402
import chart_picture as R    # noqa: E402  (imports without Playwright: Playwright is loaded only when a picture is drawn)

PNG = b"\x89PNG\r\n\x1a\n" + b"\x00" * 32
STORE = {"settings/app": {"assets": ["EURUSD", "XAUUSD", "US100"]},
         "drawings/dG": {"type": "rect", "sym": "XAUUSD", "p1": 2650, "p2": 2640.5, "t1": 1, "t2": 2},
         "drawings/dE": {"type": "rect", "sym": "EURUSD", "p1": 1.05, "p2": 1.04, "t1": 1, "t2": 2}}
FAKE = r'''
import json, sys, time
a = sys.argv[1:]
log, mode = %r, %r
with open(log, "a") as f:
    f.write(json.dumps(a) + "\n")
if mode == "slow":
    time.sleep(5)
if mode == "fail":
    print(json.dumps({"ok": False, "error": "no chart for XAUUSD: No cTrader prices for Gold"})); sys.exit(1)
if mode == "garbage":
    print("Traceback (most recent call last):\nModuleNotFoundError: No module named 'playwright'", file=sys.stderr); sys.exit(1)
if "--state" in a:
    print(json.dumps({"ok": True, "state": {"drawings": [{"id": "d"}], "positions": [], "alerts": [], "could_not_read": %r}}))
    sys.exit(0)
out = a[a.index("--out") + 1]
with open(out, "wb") as f:
    f.write(%r)
tf = a[a.index("--tf") + 1]
print(json.dumps({"ok": True, "file": out, "symbol": a[a.index("--sym") + 1], "timeframe": tf, "candles": 160,
                  "last_candle": 1765810800, "saves_blocked": 3, "other_sites_blocked": 0}))
'''


class Pictures(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp(prefix="mdc-pic-conf-")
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

    def fake(self, mode):
        p = os.path.join(self.dir, "fake_render.py")
        with open(p, "w") as f:
            f.write(FAKE % (self.log, mode, ["ICT: boom"] if mode == "state-bad" else [], PNG))
        M.CP.RENDER = p

    def switch_on(self, on=True):
        M.save_private("pictures.json", {"on": on, "python": sys.executable, "browsers": "", "channel": ""})

    def rpc(self, method, params=None):
        return M.rpc({"jsonrpc": "2.0", "id": 1, "method": method, "params": params or {}})

    def names(self):
        return [t["name"] for t in self.rpc("tools/list")["result"]["tools"]]

    def picture(self, **args):
        return self.rpc("tools/call", {"name": "get_chart_picture", "arguments": args})["result"]

    def calls(self):
        try:
            with open(self.log) as f:
                return [json.loads(l) for l in f]
        except OSError:
            return []

    # ---- off by default: Sunday's connector lists exactly what it listed before
    def test_off_by_default(self):
        self.assertEqual(self.names(), [t[0] for t in M.TOOLS])
        self.assertNotIn("get_chart_picture", self.names())
        r = self.rpc("tools/call", {"name": "get_chart_picture", "arguments": {"symbol": "XAUUSD"}})
        self.assertEqual(r["error"]["code"], -32602)
        self.assertFalse(M.pictures_on())
        self.assertEqual(self.calls(), [])

    def test_switched_off_or_missing_python(self):
        self.switch_on(False)
        self.assertNotIn("get_chart_picture", self.names())
        M.save_private("pictures.json", {"on": True, "python": os.path.join(self.dir, "nope", "python")})
        self.assertNotIn("get_chart_picture", self.names())

    # ---- on
    def test_listed_when_on(self):
        self.switch_on()
        tools = {t["name"]: t for t in self.rpc("tools/list")["result"]["tools"]}
        self.assertIn("get_chart_picture", tools)
        t = tools["get_chart_picture"]
        self.assertEqual(t["inputSchema"]["required"], ["symbol"])
        self.assertTrue(t["annotations"]["readOnlyHint"])
        self.assertEqual(list(tools)[:len(M.TOOLS)], [x[0] for x in M.TOOLS])   # the old tools unchanged, in order

    def test_picture_is_an_image(self):
        self.switch_on()
        r = self.picture(symbol="gold")
        self.assertFalse(r["isError"])
        img, txt = r["content"]
        self.assertEqual(img["type"], "image")
        self.assertEqual(img["mimeType"], "image/png")
        self.assertEqual(base64.b64decode(img["data"]), PNG)
        info = json.loads(txt["text"])
        self.assertEqual((info["symbol"], info["timeframe"], info["candles_on_chart"]), ("XAUUSD", "15m", 160))
        self.assertNotIn("_picture", info)
        self.assertNotIn("_picture", r["structuredContent"])
        a = self.calls()[0]
        self.assertEqual(a[a.index("--sym") + 1], "XAUUSD")
        self.assertEqual(a[a.index("--tf") + 1], "m15")
        self.assertEqual(a[a.index("--app") + 1], M.app_url())
        self.assertNotIn("--drawing", a)
        self.assertFalse(os.path.exists(a[a.index("--out") + 1]))    # the temporary file is gone

    def test_timeframes_and_drawing(self):
        self.switch_on()
        for asked, key, back in (("1h", "h1", "1h"), ("4H", "h4", "4h"), ("D1", "d1", "1d"), ("1w", "w1", "1w"), ("5min", "m5", "5m")):
            r = self.picture(symbol="XAUUSD", timeframe=asked)
            self.assertFalse(r["isError"], r)
            self.assertEqual(json.loads(r["content"][1]["text"])["timeframe"], back)
            a = self.calls()[-1]
            self.assertEqual(a[a.index("--tf") + 1], key)
        r = self.picture(symbol="XAUUSD", drawing_id="dG")
        a = self.calls()[-1]
        self.assertEqual(a[a.index("--drawing") + 1], "dG")
        self.assertEqual(json.loads(r["content"][1]["text"])["centred_on"], "dG")

    def test_bad_requests(self):
        self.switch_on()
        n = len(self.calls())
        for args, msg in (({"symbol": "XAUUSD", "timeframe": "3m"}, "timeframe must be"),
                          ({"symbol": "XAUUSD", "drawing_id": "zz"}, "no drawing with id zz"),
                          ({"symbol": "XAUUSD", "drawing_id": "dE"}, "is on EURUSD"),
                          ({}, "say which market")):
            r = self.picture(**args)
            self.assertTrue(r["isError"])
            self.assertIn(msg, r["content"][0]["text"])
        self.assertEqual(len(self.calls()), n)      # nothing was drawn for a bad request

    def test_render_failures(self):
        self.switch_on()
        self.fake("fail")
        r = self.picture(symbol="XAUUSD")
        self.assertTrue(r["isError"])
        self.assertIn("No cTrader prices for Gold", r["content"][0]["text"])
        self.fake("garbage")
        r = self.picture(symbol="XAUUSD")
        self.assertTrue(r["isError"])
        self.assertIn("playwright", r["content"][0]["text"])
        self.fake("slow")
        M.CP.TIMEOUT = 1
        r = self.picture(symbol="XAUUSD")
        self.assertTrue(r["isError"])
        self.assertIn("took longer than 1 seconds", r["content"][0]["text"])

    def test_status_says_on_or_off(self):
        self.assertEqual(M.t_status({})["chart_pictures"], "off")
        self.switch_on()
        self.assertEqual(M.t_status({})["chart_pictures"], "on")

    def test_command_line_switch(self):
        with self.assertRaises(SystemExit):           # not installed yet
            M.CP.switch(M, "on")
        M.save_private("pictures.json", {"on": False, "python": sys.executable})
        M.CP.switch(M, "on")
        self.assertTrue(M.pictures_on())
        M.CP.switch(M, "off")
        self.assertFalse(M.pictures_on())
        M.CP.switch(M, "test")                        # draws one picture even while off, and reads the chart once
        self.assertEqual(["--state" in c for c in self.calls()], [False, True])
        self.fake("state-bad")
        with self.assertRaises(SystemExit) as e:
            M.CP.switch(M, "test")
        self.assertIn("ICT: boom", str(e.exception))
        with open(os.path.join(self.dir, "pictures-test.png"), "rb") as f:
            self.assertEqual(f.read(), PNG)
        self.assertEqual(oct(os.stat(os.path.join(self.dir, "pictures.json")).st_mode & 0o777), "0o600")


class ReadOnlyBrowser(unittest.TestCase):
    """The picture's browser never saves anything and never reaches another site."""
    O = "http://127.0.0.1:8765"

    def test_reads_pass(self):
        for m, path in (("GET", "/"), ("GET", "/lwc.js"), ("GET", "/api/data"), ("GET", "/api/perps/chart?coin=BTC"),
                        ("GET", "/api/history?sym=EURUSD"), ("POST", "/api/fs/readFile"), ("POST", "/api/fs/exists"), ("HEAD", "/")):
            self.assertEqual(R.decide(m, self.O + path, self.O), "pass", path)
        self.assertEqual(R.decide("GET", "data:image/png;base64,AAAA", self.O), "pass")

    def test_saves_never_reach_the_app(self):
        for path in ("/api/set", "/api/delete", "/api/fs/writeFile", "/api/fs/mkdir", "/api/set?x=1"):
            self.assertEqual(R.decide("POST", self.O + path, self.O), "fake", path)
        for m, path in (("POST", "/api/anything-new"), ("PUT", "/api/set"), ("DELETE", "/api/data"), ("POST", "/")):
            self.assertEqual(R.decide(m, self.O + path, self.O), "abort-write", (m, path))

    def test_other_sites_blocked(self):
        for u in ("https://unpkg.com/lightweight-charts.js", "http://127.0.0.1:8766/mcp", "http://localhost:8765/api/data",
                  "https://example.com/x", "ws://127.0.0.1:8765/"):
            self.assertEqual(R.decide("GET", u, self.O), "abort", u)
            self.assertEqual(R.decide("POST", u, self.O), "abort", u)

    def test_view_settings_stay_in_the_throwaway_profile(self):
        with open(os.path.join(ROOT, "connector", "chart_picture.py")) as f:
            src = f.read()
        self.assertNotIn("user_data_dir", src)          # always a fresh, empty profile
        self.assertIn("new_context(", src)



class Scripts(unittest.TestCase):
    def test_shell_scripts_parse(self):
        import subprocess
        for f in ("connector/setup_chart_pictures.sh", "server/extras/chart-pictures.sh"):
            p = subprocess.run(["bash", "-n", os.path.join(ROOT, f)], capture_output=True, text=True)
            self.assertEqual(p.returncode, 0, f + ": " + p.stderr)

    def test_update_does_nothing_without_an_install(self):
        import subprocess
        d = tempfile.mkdtemp(prefix="mdc-pic-none-")
        try:
            p = subprocess.run(["bash", os.path.join(ROOT, "connector", "setup_chart_pictures.sh"), "--update"], capture_output=True,
                               text=True, env=dict(os.environ, MDC_CONF=os.path.join(d, "conf")))
            self.assertEqual(p.returncode, 0, p.stderr)
            self.assertIn("nothing to update", p.stdout)
            self.assertFalse(os.path.exists(os.path.join(d, "conf")))
        finally:
            shutil.rmtree(d, ignore_errors=True)


if __name__ == "__main__":
    unittest.main()

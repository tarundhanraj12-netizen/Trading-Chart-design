"""Market Desk connector tests: made-up prices and a made-up journal in a scratch home folder (no market data, no network
beyond 127.0.0.1). Run:  python3 -m unittest discover -s tests/connector -v
Covers the sign-in (OAuth 2.1 + PKCE, passcode lockout, token expiry and rotation), the MCP messages, every tool, and
watch changes both through Market Desk's own server (mac-app/server.py, started here on a spare port) and into the file."""
import base64, calendar, hashlib, http.client, json, os, shutil, socket, subprocess, sys, tempfile, threading, time, unittest
import urllib.parse

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "connector"))

TMP = tempfile.mkdtemp(prefix="mdc-test-")
os.environ.update(MDC_HOME=TMP, MDC_CONF=os.path.join(TMP, "conf"), MDC_QUIET="1", MDC_NOW="2026-12-15 10:00",
                  MDC_NOW_UTC=str(calendar.timegm((2026, 12, 15, 15, 0, 5))), MDC_APP_URL="http://127.0.0.1:9")
import market_desk_mcp as M  # noqa: E402


def perp_rows(step, n, p0):
    """Candles in the app's form, the last one running at 10:00 New York."""
    t = calendar.timegm((2026, 12, 15, 10, 0, 0)) // step * step
    return [[t - (n - 1 - i) * step, p0 + i, p0 + i + 2, p0 + i - 1, p0 + i + 1] for i in range(n)]


class FakePerps:
    """marketdata.perps.Perps with made-up prices, for when Market Desk is closed."""
    asked, down = [], False
    LIST = [("xyz:AMD", "AMD", "AMD", 205.0, 31, 9), ("abc:AMD", "AMD", "AMD", 1.0, None, 99), ("BTC", "BTC", "BTC", 90000, 9, 5),
            ("xyz:NVDA", "NVDA", "Nvidia", 200.0, 19, 5), ("xyz:GOLD", "GOLD", "Gold", 1.0, 2, 5), ("xyz:BRENTOIL", "BRENTOIL", "Brent crude oil", 80, 4, 5)]

    def _ask(self, *a):
        self.asked.append(a)
        if self.down: raise OSError("offline")

    def markets(self):
        self._ask("markets")
        from marketdata.hyperliquid import describe
        return [{"id": "HL:" + c, "coin": c, "ticker": t, "name": n, "short": t, "px": px, "tradeify": k, "vol": v, "find": n.lower(),
                 "group": describe(c)["group"], "dex": describe(c)["dex"], "venue": describe(c)["dex"] or "Hyperliquid", "chg": 1.5}
                for c, t, n, px, k, v in self.LIST]

    def chart(self, coin):
        self._ask("chart", coin)
        return {"m1": perp_rows(60, 5, 480), "m5": perp_rows(300, 5, 480), "m15": perp_rows(900, 5, 480), "h1": perp_rows(3600, 5, 480),
                "h4": perp_rows(14400, 5, 480), "d1": perp_rows(86400, 5, 480)}

    def live(self, coin):
        self._ask("live", coin)
        return {"mid": 205.5 if coin == "xyz:AMD" else 90001.0, "tails": {k: perp_rows(s, 2, 480) for k, s in (("m1", 60), ("m5", 300), ("m15", 900))}}


M.PDIRECT = FakePerps()

PASS = "correct horse battery"
CB = "https://claude.ai/api/mcp/auth_callback"
NOW = calendar.timegm((2026, 12, 15, 15, 0, 5))


def free_port():
    s = socket.socket(); s.bind(("127.0.0.1", 0)); p = s.getsockname()[1]; s.close(); return p


def w(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)


def csv15(code, start, n, p0):
    rows = ["time_et,open,high,low,close"]
    t = calendar.timegm(start)
    for i in range(n):
        o = p0 + i
        rows.append("%s,%s,%s,%s,%s" % (M.wstr(t + i * 900), o, o + 2, o - 1, o + 1))
    w(os.path.join(TMP, "TradingCharts", "data_live", code + "_15m_ET.csv"), "\n".join(rows) + "\n")


DRAW_GOLD = {"type": "rect", "sym": "XAUUSD", "p1": 2650, "p2": 2640.5, "t1": calendar.timegm((2026, 12, 14, 9, 0, 0)),
             "t2": calendar.timegm((2026, 12, 14, 13, 0, 0)), "color": "#2962ff", "text": "H1 demand"}
DRAW_EU = {"type": "rect", "sym": "EURUSD", "p1": 1.0510, "p2": 1.0490, "t1": calendar.timegm((2026, 11, 2, 9, 0, 0)),
           "t2": calendar.timegm((2026, 11, 2, 10, 0, 0)), "text": "old"}
STORE = {
    "settings/app": {"assets": ["EURUSD", "XAUUSD", "US100"], "folder": "~/SFP Journal"},
    "drawings/dG": DRAW_GOLD, "drawings/dE": DRAW_EU,
    "drawings/dL": {"type": "hline", "sym": "XAUUSD", "p": 2700},
    "watchzones/wz1": {"did": "dG", "sym": "XAUUSD", "dir": "bull", "ctf": "1h", "news": "auto", "exp": "fri", "label": "H1 demand",
                       "tf": "h1", "created": "2026-12-14 13:05", "on": True, "inv": False, "rev": 0, "cycle": 0, "hl": [2650, 2640.5]},
    "weeks/2026-12-14": {"plans": {"XAUUSD": {"bias": "long", "note": "buy dips into H1 demand"}}, "events": "CPI Tue",
                         "shot": "data:image/png;base64," + "A" * 5000},
    "trades/t1": {"date": "2026-12-08", "time": "08:15", "asset": "XAUUSD", "side": "long", "r": "2"},
    "trades/t2": {"date": "2026-12-11", "time": "09:40", "asset": "EURUSD", "side": "short", "r": "-1"},
    "trades/t0": {"date": "2026-10-01", "time": "09:00", "asset": "EURUSD", "side": "long", "r": "1"},
}


def make_home():
    tc = lambda *a: os.path.join(TMP, "TradingCharts", *a)
    w(tc("live", "live.json"), json.dumps({"_utc": (NOW - 2) * 1000, "_t": "2026-12-15 10:00:03", "_src": "openapi",
        "GC": {"bid": 2655.1, "ask": 2655.5, "t": "2026-12-15 10:00:03",
               "bar1": {"t": "2026-12-15 10:00", "o": 2655, "h": 2656, "l": 2654, "c": 2655.3},
               "bar5": {"t": "2026-12-15 10:00", "o": 2655, "h": 2656, "l": 2654, "c": 2655.3},
               "bar15": {"t": "2026-12-15 10:00", "o": 2655, "h": 2656, "l": 2654, "c": 2655.3}},
        "EURUSD": {"bid": 1.0500, "ask": 1.0502, "t": "2026-12-15 10:00:01", "bar15": {"t": "2026-12-15 10:00", "o": 1.05, "h": 1.0503, "l": 1.0499, "c": 1.0501}}}))
    w(tc("live", "live_bars.json"), json.dumps({"_utc": (NOW - 30) * 1000, "GC": {"m1": [], "m5": [],
        "m15": [["2026-12-15 09:30", 9000, 9001, 8999, 9000.5], ["2026-12-15 09:45", 9000.5, 9002, 9000, 9001]]}}))
    csv15("GC", (2026, 12, 15, 4, 0, 0), 24, 2600)   # 04:00 .. 09:45, live_bars replaces 09:30 and 09:45
    w(tc("monitor", "state.json"), json.dumps({"feed": {"ok": True}, "zones": {"wz1": {"status": "PRICE_ENTERED_ZONE", "rev": 0,
        "cycle": 0, "detail": "entered at 09:12"}}}))
    w(tc("monitor", "alerts.jsonl"), "\n".join(json.dumps(x) for x in [
        {"key": "a1", "code": "GC", "label": "old", "confirmed": "2026-12-12 10:00", "sent": {"mac": {"ok": True}}},
        {"key": "a2", "code": "GC", "label": "H1 demand", "confirmed": "2026-12-15 09:00", "late": False}]) + "\n")
    w(tc("forexfactory_calendar_ET.csv"), "date,time,ccy,impact,event,forecast,previous\n"
      "2026-12-15,08:30,USD,High,CPI m/m,0.3%,0.2%\n2026-12-15,04:00,EUR,High,German ZEW,10,7\n"
      "2026-12-15,10:00,USD,Medium,Business Inventories,,\n2026-12-16,14:00,USD,High,FOMC Statement,,\n"
      "2026-12-17,10:30,All,Medium,Crude Oil Inventories,,\n")
    w(os.path.join(TMP, "Market Desk", "data", "journal-data.json"), json.dumps(STORE))


def call(port, method, path, body=None, headers=None):
    c = http.client.HTTPConnection("127.0.0.1", port, timeout=10)
    if isinstance(body, dict) and (headers or {}).get("Content-Type") == "application/x-www-form-urlencoded":
        body = urllib.parse.urlencode(body)
    elif isinstance(body, (dict, list)):
        body = json.dumps(body)
    c.request(method, path, body=body, headers=headers or {})
    r = c.getresponse()
    data = r.read()
    c.close()
    return r.status, dict(r.getheaders()), data


FORM = {"Content-Type": "application/x-www-form-urlencoded"}


class Base(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        make_home()
        salt = "00" * 16
        M.save_private("config.json", {"public_url": "https://desk.example.ts.net", "salt": salt, "iter": 1000,
                                       "pass": M.pass_hash(PASS, salt, 1000), "port": 0})
        M.save_private("auth.json", {})
        cls.srv = M.ThreadingHTTPServer(("127.0.0.1", 0), M.H)
        cls.port = cls.srv.server_address[1]
        threading.Thread(target=cls.srv.serve_forever, daemon=True).start()

    @classmethod
    def tearDownClass(cls):
        cls.srv.shutdown()

    # ---- sign-in helpers
    def register(self, uris=(CB,)):
        s, _, b = call(self.port, "POST", "/register", {"redirect_uris": list(uris), "client_name": "Claude"}, {"Content-Type": "application/json"})
        return s, json.loads(b)

    def sign_in(self):
        _, c = self.register()
        ver = base64.urlsafe_b64encode(os.urandom(40)).rstrip(b"=").decode()
        ch = base64.urlsafe_b64encode(hashlib.sha256(ver.encode()).digest()).rstrip(b"=").decode()
        q = {"response_type": "code", "client_id": c["client_id"], "redirect_uri": CB, "code_challenge": ch,
             "code_challenge_method": "S256", "state": "xyz", "resource": "https://desk.example.ts.net/mcp"}
        s, h, _ = call(self.port, "POST", "/authorize", dict(q, passcode=PASS), FORM)
        self.assertEqual(s, 302)
        loc = urllib.parse.urlsplit(h["Location"])
        qs = dict(urllib.parse.parse_qsl(loc.query))
        s, _, b = call(self.port, "POST", "/token", {"grant_type": "authorization_code", "code": qs["code"], "redirect_uri": CB,
                                                      "client_id": c["client_id"], "code_verifier": ver}, FORM)
        self.assertEqual(s, 200, b)
        return json.loads(b), c, q, ver, qs

    def tok(self):
        if not getattr(type(self), "_tok", None):
            type(self)._tok = self.sign_in()[0]["access_token"]
        return type(self)._tok

    def rpc(self, method, params=None, id_=1):
        s, _, b = call(self.port, "POST", "/mcp", {"jsonrpc": "2.0", "id": id_, "method": method, "params": params or {}},
                       {"Content-Type": "application/json", "Authorization": "Bearer " + self.tok(),
                        "Accept": "application/json, text/event-stream"})
        self.assertEqual(s, 200, b)
        return json.loads(b)

    def tool(self, name, **args):
        r = self.rpc("tools/call", {"name": name, "arguments": args})["result"]
        return r if r["isError"] else r["structuredContent"]


class SignIn(Base):
    def test_metadata(self):
        s, _, b = call(self.port, "GET", "/.well-known/oauth-authorization-server")
        m = json.loads(b)
        self.assertEqual(m["issuer"], "https://desk.example.ts.net")
        self.assertEqual(m["code_challenge_methods_supported"], ["S256"])
        self.assertIn("none", m["token_endpoint_auth_methods_supported"])
        for p in ("/.well-known/oauth-protected-resource", "/.well-known/oauth-protected-resource/mcp"):
            r = json.loads(call(self.port, "GET", p)[2])
            self.assertEqual(r["resource"], "https://desk.example.ts.net/mcp")
            self.assertEqual(r["authorization_servers"], ["https://desk.example.ts.net"])

    def test_no_token_is_401_with_pointer(self):
        s, h, _ = call(self.port, "POST", "/mcp", {"jsonrpc": "2.0", "id": 1, "method": "tools/list"}, {"Content-Type": "application/json"})
        self.assertEqual(s, 401)
        self.assertIn('resource_metadata="https://desk.example.ts.net/.well-known/oauth-protected-resource"', h["WWW-Authenticate"])
        s, h, _ = call(self.port, "POST", "/mcp", "{}", {"Authorization": "Bearer nope"})
        self.assertEqual(s, 401)
        self.assertIn('error="invalid_token"', h["WWW-Authenticate"])

    def test_stalled_connection_is_dropped(self):
        old, M.H.timeout = M.H.timeout, 0.5
        try:
            self.assertEqual(old, 30)
            s = socket.create_connection(("127.0.0.1", self.port), 5)
            s.sendall(b"POST /mcp HTTP/1.1\r\nContent-Length: 10\r\n\r\nabc")
            self.assertEqual(s.recv(100), b""); s.close()
        finally:
            M.H.timeout = old

    def test_register_only_claude_callbacks(self):
        self.assertEqual(self.register(["https://evil.example/cb"])[0], 400)
        self.assertEqual(self.register(["http://192.168.1.5:3000/callback"])[0], 400)
        s, c = self.register(["http://localhost:51234/callback"])
        self.assertEqual(s, 201)
        self.assertEqual(c["token_endpoint_auth_method"], "none")

    def test_full_flow_refresh_rotation_and_reuse(self):
        t, c, q, ver, qs = self.sign_in()
        self.assertEqual(qs["state"], "xyz")
        self.assertEqual(qs["iss"], "https://desk.example.ts.net")
        self.assertEqual(t["token_type"], "Bearer")
        self.assertTrue(M.token_ok(t["access_token"]))
        # a code works once
        s, _, _ = call(self.port, "POST", "/token", {"grant_type": "authorization_code", "code": qs["code"], "redirect_uri": CB,
                                                      "client_id": c["client_id"], "code_verifier": ver}, FORM)
        self.assertEqual(s, 400)
        # refresh rotates: the new one works, the old one is used up
        s, _, b = call(self.port, "POST", "/token", {"grant_type": "refresh_token", "refresh_token": t["refresh_token"],
                                                      "client_id": c["client_id"]}, FORM)
        self.assertEqual(s, 200)
        t2 = json.loads(b)
        self.assertNotEqual(t2["refresh_token"], t["refresh_token"])
        s, _, b = call(self.port, "POST", "/token", {"grant_type": "refresh_token", "refresh_token": t["refresh_token"]}, FORM)
        self.assertEqual((s, json.loads(b)["error"]), (400, "invalid_grant"))

    def test_wrong_verifier_and_wrong_redirect(self):
        _, c = self.register()
        ch = base64.urlsafe_b64encode(hashlib.sha256(b"right").digest()).rstrip(b"=").decode()
        q = {"response_type": "code", "client_id": c["client_id"], "redirect_uri": CB, "code_challenge": ch, "code_challenge_method": "S256"}
        s, h, _ = call(self.port, "POST", "/authorize", dict(q, passcode=PASS), FORM)
        code = dict(urllib.parse.parse_qsl(urllib.parse.urlsplit(h["Location"]).query))["code"]
        s, _, _ = call(self.port, "POST", "/token", {"grant_type": "authorization_code", "code": code, "redirect_uri": CB,
                                                      "client_id": c["client_id"], "code_verifier": "wrong"}, FORM)
        self.assertEqual(s, 400)
        s, _, b = call(self.port, "GET", "/authorize?" + urllib.parse.urlencode(dict(q, redirect_uri="https://evil.example/cb")))
        self.assertEqual(s, 400)
        s, _, b = call(self.port, "GET", "/authorize?" + urllib.parse.urlencode(dict(q, code_challenge_method="plain")))
        self.assertEqual(s, 400)
        s, h, b = call(self.port, "GET", "/authorize?" + urllib.parse.urlencode(q))
        self.assertEqual(s, 200)
        self.assertIn(b"claude.ai", b)
        self.assertEqual(h["X-Frame-Options"], "DENY")
        # the page's form-action has to let the browser follow the redirect back to Claude
        fa = [d.strip() for d in h["Content-Security-Policy"].split(";") if d.strip().startswith("form-action")][0]
        self.assertIn("https://claude.ai", fa.split())

    def test_lockout_after_five_wrong_passcodes(self):
        _, c = self.register()
        q = {"response_type": "code", "client_id": c["client_id"], "redirect_uri": CB, "code_challenge": "x" * 43, "code_challenge_method": "S256"}
        try:
            for _ in range(5):
                self.assertEqual(call(self.port, "POST", "/authorize", dict(q, passcode="wrong"), FORM)[0], 401)
            s, _, b = call(self.port, "POST", "/authorize", dict(q, passcode=PASS), FORM)
            self.assertEqual(s, 401)
            self.assertIn(b"15 minutes", b)
        finally:
            M.FAILS.update(n=0, until=0)

    def test_expired_access_token(self):
        t = self.sign_in()[0]["access_token"]
        db = M.auth_db()
        db["access"][M.h(t)]["exp"] = NOW - 1
        M.save_private("auth.json", db)
        self.assertFalse(M.token_ok(t))


class Protocol(Base):
    def test_initialize_and_list(self):
        r = self.rpc("initialize", {"protocolVersion": "2025-06-18", "capabilities": {}, "clientInfo": {"name": "t", "version": "1"}})
        self.assertEqual(r["result"]["protocolVersion"], "2025-06-18")
        self.assertIn("tools", r["result"]["capabilities"])
        r = self.rpc("initialize", {"protocolVersion": "1999-01-01"})
        self.assertEqual(r["result"]["protocolVersion"], M.PROTOCOLS[0])
        names = [t["name"] for t in self.rpc("tools/list")["result"]["tools"]]
        self.assertEqual(names, ["market_status", "get_price", "get_candles", "list_perps", "list_zones", "get_alerts", "get_week_plan",
                                 "get_journal", "get_news", "watch_zone", "change_watch"])
        for t in self.rpc("tools/list")["result"]["tools"]:
            self.assertEqual(t["inputSchema"]["type"], "object")
            self.assertIn("readOnlyHint", t["annotations"])

    def test_notification_unknown_and_ping(self):
        s, _, _ = call(self.port, "POST", "/mcp", {"jsonrpc": "2.0", "method": "notifications/initialized"},
                       {"Authorization": "Bearer " + self.tok()})
        self.assertEqual(s, 202)
        self.assertEqual(self.rpc("ping")["result"], {})
        self.assertEqual(self.rpc("nope/nope")["error"]["code"], -32601)
        self.assertEqual(self.rpc("tools/call", {"name": "nope"})["error"]["code"], -32602)
        s, _, _ = call(self.port, "GET", "/mcp")
        self.assertEqual(s, 405)


class Reading(Base):
    def test_status(self):
        r = self.tool("market_status")
        self.assertTrue(r["live_feed"]["running"])
        self.assertEqual(r["journal"], "journal file")
        self.assertEqual(r["markets"], ["EURUSD", "XAUUSD", "US100"])

    def test_price(self):
        r = self.tool("get_price", symbol="gold")
        p = r["prices"][0]
        self.assertEqual((p["symbol"], p["bid"], p["ask"], p["mid"]), ("XAUUSD", 2655.1, 2655.5, 2655.3))
        self.assertIn("running_15m", p)
        self.assertFalse(r["stale"])
        r = self.tool("get_price")
        self.assertEqual([p["symbol"] for p in r["prices"]], ["EURUSD", "XAUUSD", "US100"])
        self.assertIn("error", r["prices"][2])
        self.assertTrue(self.tool("get_price", symbol="NOPE")["isError"])

    def test_candles(self):
        r = self.tool("get_candles", symbol="XAUUSD", timeframe="15m", count=4)
        c = r["candles"]
        self.assertEqual([x["t"] for x in c], ["2026-12-15 09:15", "2026-12-15 09:30", "2026-12-15 09:45", "2026-12-15 10:00"])
        self.assertEqual(c[1]["c"], 9000.5)          # live bars replace the file's candle
        self.assertTrue(c[-1]["running"])
        self.assertNotIn("running", c[-2])
        h = self.tool("get_candles", symbol="XAUUSD", timeframe="1h", count=3)["candles"]
        self.assertEqual([x["t"] for x in h], ["2026-12-15 08:00", "2026-12-15 09:00", "2026-12-15 10:00"])
        self.assertEqual(h[1]["h"], 9002)
        h4 = self.tool("get_candles", symbol="XAUUSD", timeframe="4H")["candles"]
        self.assertEqual([x["t"] for x in h4], ["2026-12-15 02:00", "2026-12-15 06:00", "2026-12-15 10:00"])   # gold's 4H starts 18:00 ET
        self.assertTrue(h4[-1]["running"])
        self.assertTrue(self.tool("get_candles", symbol="EURUSD", timeframe="2h")["isError"])

    def test_daily_candles_run_from_the_session_open(self):
        csv15("CL", (2026, 12, 14, 16, 0, 0), 72, 70)    # 14 Dec 16:00 .. 15 Dec 09:45, no daily file
        try:
            d = self.tool("get_candles", symbol="USOIL", timeframe="1d")["candles"]
            self.assertEqual([x["t"] for x in d], ["2026-12-14 00:00", "2026-12-15 00:00"])
            self.assertEqual((d[0]["o"], d[0]["c"]), (70, 74))     # 16:00 .. 16:45
            self.assertEqual((d[1]["o"], d[1]["c"]), (74, 142))    # from 17:00 on 14 Dec, like cTrader
        finally:
            os.remove(os.path.join(TMP, "TradingCharts", "data_live", "CL_15m_ET.csv"))

    def test_weekly_candles(self):
        path = os.path.join(TMP, "TradingCharts", "data_live", "CL_D1_ET.csv")
        w(path, "day,open,high,low,close\n2026-12-03,60,61,59,60.5\n2026-12-04,60.5,64,60,63\n2026-12-07,63,65,62,64\n"
                "2026-12-11,64,66,50,55\n2026-12-14,55,58,54,57\n2026-12-15,57,59,53,58\n")
        real = M._app, M.now_ny
        try:
            r = self.tool("get_candles", symbol="USOIL", timeframe="W1")
            c = r["candles"]
            self.assertEqual([x["t"] for x in c], ["2026-11-30 00:00", "2026-12-07 00:00", "2026-12-14 00:00"])   # each week's Monday
            self.assertEqual([c[1][k] for k in "ohlc"], [63, 66, 50, 55])
            self.assertEqual([c[2][k] for k in "ohlc"], [55, 59, 53, 58])
            self.assertEqual((r["timeframe"], [bool(x.get("running")) for x in c]), ("1w", [False, False, True]))
            self.assertIn("Friday 17:00", r["time"])
            asked, st = [], M.load_store()[0]
            def history(p, *a, **k):      # Market Desk's kept days: complete the oldest week; days already held are not used twice
                if "n=3600" in p: asked.append(p)      # older_days' own read (candles() reads the history too)
                return {"rows": [[M.wall("2026-11-27"), 1, 1, 1, 1], [M.wall("2026-11-30"), 58, 70, 57, 59], [M.wall("2026-12-03"), 0, 999, 0, 0]]}
            M._app = history
            c = M.week_candles(st, "USOIL", 30)
            self.assertEqual(c[:2], [[M.wall("2026-11-23"), 1, 1, 1, 1], [M.wall("2026-11-30"), 58, 70, 57, 63]])
            self.assertIn("sym=CL", asked[-1])
            asked.clear()
            M.week_candles(st, "USOIL", 2)
            self.assertEqual(asked, [])                              # recent weeks need no history
            M._app = real[0]
            for now, on in (((2026, 12, 18, 16, 59), True), ((2026, 12, 18, 17, 0), False), ((2026, 12, 20, 12, 0), False)):
                M.now_ny = lambda now=now: M.datetime(*now)
                self.assertEqual(bool(self.tool("get_candles", symbol="USOIL", timeframe="1w")["candles"][-1].get("running")), on, now)
        finally:
            M._app, M.now_ny = real
            os.remove(path)

    def test_zones(self):
        r = self.tool("list_zones")
        z = r["zones"]
        self.assertEqual([x["drawing_id"] for x in z], ["dG"])          # the November EURUSD box is older than 10 days
        g = z[0]
        self.assertEqual((g["high"], g["low"]), (2650, 2640.5))
        self.assertEqual(g["price_vs_zone"]["where"], "above")
        self.assertAlmostEqual(g["price_vs_zone"]["distance"], 5.3)
        self.assertEqual(g["watch"]["status"], "In the zone")
        self.assertEqual(g["watch"]["direction"], "bullish")
        r = self.tool("list_zones", symbol="EURUSD", days=90)
        self.assertEqual(r["zones"][0]["price_vs_zone"]["where"], "inside")

    def test_alerts(self):
        r = self.tool("get_alerts")
        self.assertEqual([a["key"] for a in r["alerts"]], ["a2", "a1"])
        self.assertNotIn("sent", r["alerts"][1])

    def test_week_plan(self):
        r = self.tool("get_week_plan")
        self.assertEqual(r["week_of"], "2026-12-14")
        self.assertEqual(r["week"]["plans"]["XAUUSD"]["bias"], "long")
        self.assertEqual(r["week"]["shot"], "(picture left out)")
        self.assertIsNone(self.tool("get_week_plan", week="2026-12-20")["plan"])   # a Sunday belongs to the next week

    def test_journal(self):
        r = self.tool("get_journal")
        self.assertEqual([t["id"] for t in r["trades"]], ["t1", "t2"])
        self.assertEqual(r["summary"], {"trades": 2, "with_r": 2, "total_r": 1.0, "wins": 1, "losses": 1})
        self.assertEqual(len(self.tool("get_journal", symbol="EURUSD", days=120)["trades"]), 2)

    def test_news(self):
        r = self.tool("get_news")
        self.assertEqual([e["event"] for e in r["events"]], ["CPI m/m", "German ZEW"])
        r = self.tool("get_news", symbol="XAUUSD")
        self.assertEqual([e["event"] for e in r["events"]], ["CPI m/m"])
        r = self.tool("get_news", when="week", currencies="USD", impact="all")
        self.assertEqual(len(r["events"]), 3)
        r = self.tool("get_news", when="week", symbol="oil", impact="medium")
        self.assertIn("Crude Oil Inventories", [e["event"] for e in r["events"]])
        self.assertIn("only goes up to", self.tool("get_news", when="2026-12-22")["note"])


class Perps(Base):
    """Stocks, crypto and other perps answer the same tools as the cTrader markets."""

    def setUp(self):
        make_home()
        self.put({"drawings/dA": {"type": "rect", "sym": "HL:xyz:AMD", "p1": 210.0, "p2": 200.0, "t1": 1, "t2": calendar.timegm((2026, 12, 15, 9, 0, 0)), "text": ""},
                  "drawings/dT": {"type": "rect", "sym": "HL:xyz:GOLD", "p1": 2650, "p2": 2640, "t1": 1, "t2": calendar.timegm((2026, 12, 15, 9, 0, 0))},
                  "trades/tA": {"date": "2026-12-14", "asset": "HL:xyz:AMD", "r": "1"}})
        FakePerps.asked, FakePerps.down = [], False

    def tearDown(self):
        FakePerps.down = False
        make_home()

    def put(self, more):
        w(os.path.join(TMP, "Market Desk", "data", "journal-data.json"), json.dumps(dict(STORE, **more)))

    def test_names(self):
        st = M.load_store()[0]
        for s, want in (("AMD", "HL:xyz:AMD"), ("amd perp", "HL:xyz:AMD"), ("HL:XYZ:amd", "HL:xyz:AMD"), ("nvidia", "HL:xyz:NVDA"),
                        ("BTCUSD", "HL:BTC"), ("bitcoin", "HL:BTC"), ("gold", "XAUUSD"), ("GC", "XAUUSD"), ("HL:xyz:GOLD", "HL:xyz:GOLD")):
            self.assertEqual(M.pick_sym(st, s), want, s)
        for s in ("NOPE", "HL:xyz:NOPE"):
            self.assertTrue(self.tool("get_price", symbol=s)["isError"], s)

    def test_price(self):
        p = self.tool("get_price", symbol="AMD")["prices"][0]
        self.assertEqual((p["symbol"], p["mid"], p["running_15m"]["t"]), ("HL:xyz:AMD", 205.5, "2026-12-15 10:00"))
        r = {p["symbol"]: p for p in self.tool("get_price")["prices"]}
        self.assertEqual(r["HL:xyz:AMD"]["mid"], 205.0)
        self.assertEqual(r["HL:xyz:GOLD"]["mid"], 2655.3)              # the chart's price for it: gold on cTrader
        self.assertEqual(r["XAUUSD"]["mid"], 2655.3)

    def test_candles(self):
        r = self.tool("get_candles", symbol="AMD", timeframe="1w")     # five UTC days, Friday 11 to Tuesday 15 December
        self.assertEqual([(x["t"], x["o"], x["h"], x["l"], x["c"]) for x in r["candles"]],
                         [("2026-12-07 00:00", 480, 484, 479, 483), ("2026-12-14 00:00", 483, 486, 482, 485)])   # Sunday closes a week
        self.assertEqual([bool(x.get("running")) for x in r["candles"]], [False, True])
        self.assertIn("UTC", r["time"])
        for tf in [k for k in M.TF if k != "1w"]:
            r = self.tool("get_candles", symbol="AMD", timeframe=tf, count=3)
            self.assertEqual(len(r["candles"]), 3, tf)
            self.assertTrue(r["candles"][-1].get("running"), tf)
            self.assertNotIn("running", r["candles"][-2])
        g, x = (self.tool("get_candles", symbol=s, timeframe="15m")["candles"] for s in ("HL:xyz:GOLD", "XAUUSD"))
        self.assertEqual(g, x)

    def test_timeframe_not_loaded_yet(self):
        real = FakePerps.chart
        FakePerps.chart = lambda s, c: dict(real(s, c), h1=[])
        try:
            r = self.tool("get_candles", symbol="AMD", timeframe="1h")
        finally:
            FakePerps.chart = real
        self.assertIn("ask again in a minute", r["content"][0]["text"])

    def test_zones_and_watch(self):
        z = {x["symbol"]: x for x in self.tool("list_zones")["zones"]}
        self.assertEqual((z["HL:xyz:AMD"]["price_now"], z["HL:xyz:AMD"]["price_vs_zone"]["where"]), (205.0, "inside"))
        self.assertEqual(z["HL:xyz:GOLD"]["price_vs_zone"]["where"], "above")
        self.assertEqual(sum(1 for a in FakePerps.asked if a[0] == "markets"), 1)
        r = self.tool("watch_zone", drawing_id="dA", direction="bearish")
        self.assertIn("HL:xyz:AMD", r["done"])

    def test_source_down(self):
        FakePerps.down = True
        z = {x["symbol"]: x for x in self.tool("list_zones")["zones"]}
        self.assertEqual((z["HL:xyz:AMD"]["price_vs_zone"]["where"], z["XAUUSD"]["price_vs_zone"]["where"]), ("no live price", "above"))
        r = {p["symbol"]: p for p in self.tool("get_price")["prices"]}
        self.assertIn("offline", r["HL:xyz:AMD"]["error"])
        self.assertEqual(r["XAUUSD"]["mid"], 2655.3)

    def test_no_ctrader_feed(self):
        os.remove(os.path.join(TMP, "TradingCharts", "live", "live.json"))
        self.assertEqual(self.tool("get_price", symbol="AMD")["prices"][0]["mid"], 205.5)

    def test_journal_status_and_news(self):
        self.assertEqual([t["id"] for t in self.tool("get_journal", symbol="AMD")["trades"]], ["tA"])
        self.assertEqual(self.tool("market_status")["perps_in_use"], ["HL:xyz:AMD", "HL:xyz:GOLD"])
        ev = lambda s: [e["event"] for e in self.tool("get_news", when="week", symbol=s, impact="medium")["events"]]
        self.assertIn("Crude Oil Inventories", ev("HL:xyz:BRENTOIL"))
        self.assertEqual(ev("HL:xyz:BRENTOIL"), ev("oil"))
        self.assertNotIn("German ZEW", ev("AMD"))


class PerpList(Base):
    """list_perps: every perp the chart can draw, with its id for get_price and get_candles."""

    def setUp(self):
        make_home()
        FakePerps.asked, FakePerps.down = [], False

    def tearDown(self):
        FakePerps.down = False

    def ids(self, **a):
        r = self.tool("list_perps", **a)
        return [p["id"] for p in r["perps"]]

    def test_all_busiest_first(self):
        r = self.tool("list_perps")
        self.assertEqual((r["total_listed"], r["matching"], r["shown"]), (6, 6, 6))
        self.assertEqual([p["id"] for p in r["perps"]], ["HL:abc:AMD", "HL:xyz:AMD", "HL:BTC", "HL:xyz:NVDA", "HL:xyz:GOLD", "HL:xyz:BRENTOIL"])
        self.assertNotIn("more", r)
        amd = r["perps"][1]
        self.assertEqual((amd["name"], amd["group"], amd["venue"], amd["price"], amd["volume_24h_usd"], amd["change_24h_pct"], amd["tradeify"]),
                         ("AMD", "Stocks and more", "xyz", 205.0, 9, 1.5, True))
        self.assertNotIn("tradeify", r["perps"][0])
        self.assertEqual(sum(1 for x in FakePerps.asked if x[0] == "markets"), 1)

    def test_filters(self):
        self.assertEqual(self.ids(group="stocks"), ["HL:abc:AMD", "HL:xyz:AMD", "HL:xyz:NVDA"])
        self.assertEqual(self.ids(group="crypto"), ["HL:BTC"])
        self.assertEqual(self.ids(group="commodities"), ["HL:xyz:GOLD", "HL:xyz:BRENTOIL"])
        self.assertEqual(self.ids(min_volume=10), ["HL:abc:AMD"])
        self.assertEqual(self.ids(tradeify_only=True), ["HL:xyz:AMD", "HL:BTC", "HL:xyz:NVDA", "HL:xyz:GOLD", "HL:xyz:BRENTOIL"])
        self.assertEqual(self.ids(search="nvidia"), ["HL:xyz:NVDA"])
        self.assertEqual(self.ids(search="xyz amd"), ["HL:xyz:AMD"])
        self.assertEqual(self.ids(search="nothing like this"), [])
        self.assertEqual(self.ids(sort="name")[:2], ["HL:abc:AMD", "HL:xyz:AMD"])
        self.assertEqual(self.ids(sort="group")[-1], "HL:BTC")
        for bad in ({"group": "bonds"}, {"sort": "price"}, {"min_volume": "lots"}):
            self.assertTrue(self.tool("list_perps", **bad)["isError"], bad)

    def test_charted_from_ctrader(self):
        r = {p["id"]: p for p in self.tool("list_perps")["perps"]}
        self.assertEqual(r["HL:xyz:GOLD"]["charted_from"], "XAUUSD")
        self.assertNotIn("charted_from", r["HL:xyz:AMD"])
        self.assertNotIn("charted_from", r["HL:xyz:BRENTOIL"])     # Brent has its own prices (it only follows oil's news)

    def test_pages(self):
        r = self.tool("list_perps", count=4)
        self.assertEqual((r["shown"], r["more"]), (4, "call again with offset 4 for the rest"))
        r = self.tool("list_perps", count=4, offset=4)
        self.assertEqual([p["id"] for p in r["perps"]], ["HL:xyz:GOLD", "HL:xyz:BRENTOIL"])
        self.assertNotIn("more", r)

    def test_every_listed_id_works_with_get_candles(self):
        for i in self.ids():
            self.assertEqual(self.tool("get_candles", symbol=i, timeframe="1d", count=2)["symbol"], i)

    def test_source_down(self):
        FakePerps.down = True
        r = self.tool("list_perps")
        self.assertTrue(r["isError"])
        self.assertIn("offline", r["content"][0]["text"])

    def test_from_the_open_app(self):
        real = M._app
        M._app = lambda path, body=None, timeout=3: {"v": 2, "markets": [
            {"id": "HL:xyz:TSLA", "coin": "xyz:TSLA", "ticker": "TSLA", "name": "Tesla", "group": "Stocks and more", "dex": "xyz",
             "venue": "XYZ", "px": 400.0, "chg": -2.0, "vol": 1234567.8, "find": "tsla xyz:tsla xyz tesla"}]} if path == "/api/perps/markets" else real(path, body, timeout)
        try:
            r = self.tool("list_perps")
        finally:
            M._app = real
        self.assertEqual([(p["id"], p["venue"], p["volume_24h_usd"]) for p in r["perps"]], [("HL:xyz:TSLA", "XYZ", 1234568)])
        self.assertFalse(FakePerps.asked)


class Watching(Base):
    """Watch changes with Market Desk closed: straight into the journal file, like the app would."""

    def setUp(self):
        make_home()

    def journal(self):
        with open(os.path.join(TMP, "Market Desk", "data", "journal-data.json")) as f:
            return json.load(f)

    def zones_file(self):
        with open(os.path.join(TMP, "TradingCharts", "monitor", "zones.json")) as f:
            return json.load(f)

    def test_new_watch_matches_app_format(self):
        r = self.tool("watch_zone", drawing_id="dE", direction="short", confirm_on="15m", label="EU supply")
        wid = r["watch_id"]
        rec = self.journal()["watchzones/" + wid]
        self.assertEqual({k: rec[k] for k in ("did", "sym", "dir", "ctf", "news", "exp", "label", "created", "on", "inv", "rev", "cycle")},
                         {"did": "dE", "sym": "EURUSD", "dir": "bear", "ctf": "15m", "news": "auto", "exp": "fri", "label": "EU supply",
                          "created": "2026-12-15 10:00", "on": True, "inv": False, "rev": 0, "cycle": 0})
        z = self.zones_file()
        self.assertEqual(z["_v"], 1)
        self.assertEqual(z["_cal"], "~/TradingCharts/forexfactory_calendar_ET.csv")
        e = [x for x in z["zones"] if x["id"] == wid][0]
        self.assertEqual(list(e), ["id", "did", "sym", "hi", "lo", "dir", "ctf", "tf", "label", "created", "exp", "on", "inv", "rev", "cycle", "news"])
        self.assertEqual((e["hi"], e["lo"], e["exp"]), (1.051, 1.049, ""))
        self.assertTrue(os.path.exists(os.path.join(TMP, "Market Desk", "data", "backups")))
        # the monitor's own reader accepts it
        sys.path.insert(0, os.path.join(ROOT, "monitor"))
        import zone_engine as E
        zs, warn = E.load_zones(z)
        self.assertEqual(warn, [])
        self.assertEqual(zs[wid]["dir"], "bear")
        self.assertTrue(self.tool("market_status")["watch_file_matches_journal"])

    def test_change_direction_new_cycle_and_actions(self):
        r = self.tool("watch_zone", drawing_id="dG", direction="bearish")
        self.assertEqual(r["watch_id"], "wz1")
        self.assertIn("new cycle", r["done"])
        self.assertEqual(self.journal()["watchzones/wz1"]["rev"], 1)
        self.tool("change_watch", watch_id="wz1", action="pause")
        self.assertFalse(self.journal()["watchzones/wz1"]["on"])
        self.assertFalse(self.zones_file()["zones"][0]["on"])
        self.tool("change_watch", watch_id="wz1", action="invalidate")
        self.assertTrue(self.zones_file()["zones"][0]["inv"])
        self.tool("change_watch", watch_id="wz1", action="reset")
        w = self.journal()["watchzones/wz1"]
        self.assertEqual((w["cycle"], w["inv"], w["on"]), (1, False, True))
        self.tool("change_watch", watch_id="wz1", action="stop")
        self.assertNotIn("watchzones/wz1", self.journal())
        self.assertEqual(self.zones_file()["zones"], [])
        self.assertTrue(self.tool("change_watch", watch_id="wz1", action="pause")["isError"])

    def test_moved_edges_bump_rev(self):
        st = self.journal()
        st["drawings/dG"]["p1"] = 2660
        w(os.path.join(TMP, "Market Desk", "data", "journal-data.json"), json.dumps(st))
        self.tool("change_watch", watch_id="wz1", action="pause")
        z = self.zones_file()["zones"][0]
        self.assertEqual((z["hi"], z["rev"]), (2660, 1))
        self.assertEqual(self.journal()["watchzones/wz1"]["hl"], [2660, 2640.5])

    def test_refusals(self):
        self.assertTrue(self.tool("watch_zone", drawing_id="dL", direction="bullish")["isError"])   # a line, not a box
        r = self.tool("watch_zone", drawing_id="dG", direction="")
        self.assertTrue(r["isError"])
        self.assertIn("bias", r["content"][0]["text"])
        self.assertTrue(self.tool("watch_zone", drawing_id="dG", direction="bull", confirm_on="4h")["isError"])


class KeptHistory(Base):
    """Price files that stop on 11 Dec while the server's history goes on: the gap is filled, as on the chart."""

    def setUp(self):
        d = lambda k: os.path.join(TMP, "TradingCharts", "data_live", "CL_%s_ET.csv" % k)
        T = M.wall
        rows = lambda head, L: head + ",open,high,low,close\n" + "".join("%s,%s,%s,%s,%s\n" % (M.wstr(r[0]), *r[1:]) for r in L)
        self.files = [[T("2026-12-11 10:00"), 50, 52, 49, 51], [T("2026-12-11 10:15"), 51, 53, 50, 52]]
        self.paths = [d(k) for k in ("5m", "15m", "4H", "D1")]
        w(d("5m"), rows("time_et", self.files))
        w(d("15m"), rows("time_et", self.files))
        w(d("4H"), rows("time_et", [[T("2026-12-11 10:00"), 48, 53, 47, 52]]))
        w(d("D1"), "day,open,high,low,close\n2026-12-11,45,53,44,52\n")
        low = [[T("2026-12-09 10:00"), 30, 31, 29, 30],                       # before the files: goes in front
               [T("2026-12-11 10:00"), 1, 1, 1, 1],                          # already in the files: the files' candle stays
               [T("2026-12-14 10:00"), 60, 62, 59, 61], [T("2026-12-15 09:45"), 70, 71, 69, 70.5]]
        self.kept = {"m5": low, "m15": low,
                     "h1": [[T("2026-12-09 10:00"), 30, 33, 28, 32], [T("2026-12-14 10:00"), 1, 1, 1, 1]],
                     "h4": [[T("2026-12-09 10:00"), 30, 34, 27, 33], [T("2026-12-14 10:00"), 1, 1, 1, 1]],
                     "d1": [[T("2026-12-09"), 30, 35, 26, 34], [T("2026-12-14"), 1, 1, 1, 1]]}
        self.real, self.asked = M._app, []

        def app(path, *a, **k):
            if not path.startswith("/api/history?"):
                return self.real(path, *a, **k)
            q = dict(urllib.parse.parse_qsl(path.partition("?")[2]))
            self.asked.append(q)
            return {"sym": q["sym"], "tf": q["tf"], "rows": self.kept[q["tf"]][-int(q["n"]):]}
        M._app = app
        self.addCleanup(lambda: setattr(M, "_app", self.real))
        self.addCleanup(lambda: [os.remove(p) for p in self.paths])

    def times(self, tf):
        return [M.wstr(r[0]) for r in M.candles(M.load_store()[0], "USOIL", tf)]

    def test_gap_filled(self):
        want = ["2026-12-09 10:00", "2026-12-11 10:00", "2026-12-11 10:15", "2026-12-14 10:00", "2026-12-15 09:45"]
        for tf in ("5m", "15m"):
            self.assertEqual(self.times(tf), want, tf)
        c = self.tool("get_candles", symbol="USOIL", timeframe="15m")["candles"]
        self.assertEqual([x["o"] for x in c], [30, 50, 51, 60, 70])          # the files win where both have a candle
        self.assertEqual(set(q["sym"] for q in self.asked), {"CL"})

    def test_higher_timeframes(self):
        st = M.load_store()[0]
        T = M.wall
        h1 = M.candles(st, "USOIL", "1h")
        self.assertEqual(h1, [[T("2026-12-09 10:00"), 30, 33, 28, 32], [T("2026-12-11 10:00"), 50, 53, 49, 52],
                              [T("2026-12-14 10:00"), 60, 62, 59, 61], [T("2026-12-15 09:00"), 70, 71, 69, 70.5]])
        h4 = M.candles(st, "USOIL", "4h")
        self.assertEqual([r[0] for r in h4], [T("2026-12-09 10:00"), T("2026-12-11 10:00"), T("2026-12-14 10:00"), T("2026-12-15 06:00")])
        self.assertEqual((h4[0][1:], h4[2][1:]), ([30, 34, 27, 33], [60, 62, 59, 61]))   # own candle before the files, 15m after
        d1 = M.candles(st, "USOIL", "1d")
        self.assertEqual([M.wstr(r[0])[:10] for r in d1], ["2026-12-09", "2026-12-11", "2026-12-14", "2026-12-15"])
        self.assertEqual((d1[0][1:], d1[2][1:]), ([30, 35, 26, 34], [60, 62, 59, 61]))

    def test_live_feed_is_newest(self):
        p = os.path.join(TMP, "TradingCharts", "live", "live_bars.json")
        with open(p) as f:
            old = f.read()
        self.addCleanup(w, p, old)
        w(p, json.dumps({"CL": {"m15": [["2026-12-15 09:45", 80, 81, 79, 80.5]]}}))
        self.assertEqual(M.candles(M.load_store()[0], "USOIL", "15m")[-1][1:], [80, 81, 79, 80.5])

    def test_without_the_app_as_before(self):
        def down(*a, **k):
            raise ConnectionRefusedError("refused")
        M._app = down
        self.assertEqual(M.candles(M.load_store()[0], "USOIL", "15m"), self.files)
        self.assertEqual(len(M.candles(M.load_store()[0], "USOIL", "1d")), 1)


class WatchingThroughApp(Base):
    """Watch changes while Market Desk runs: through its own server (mac-app/server.py), which holds the newest copy."""

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.app_dir = tempfile.mkdtemp(prefix="mdc-app-", dir=TMP)
        shutil.copy(os.path.join(ROOT, "mac-app", "server.py"), cls.app_dir)
        w(os.path.join(cls.app_dir, "data", "journal-data.json"), json.dumps(STORE))
        cls.app_port = free_port()
        cls.proc = subprocess.Popen([sys.executable, "-I", os.path.join(cls.app_dir, "server.py")],
                                    env=dict(os.environ, MD_PORT=str(cls.app_port), HOME=TMP), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        for _ in range(50):
            try:
                socket.create_connection(("127.0.0.1", cls.app_port), 0.2).close(); break
            except OSError:
                time.sleep(0.1)
        os.environ["MDC_APP_URL"] = "http://127.0.0.1:%d" % cls.app_port

    @classmethod
    def tearDownClass(cls):
        os.environ["MDC_APP_URL"] = "http://127.0.0.1:9"
        cls.proc.terminate(); cls.proc.wait(5)
        super().tearDownClass()

    def test_watch_goes_through_the_app(self):
        self.assertEqual(self.tool("market_status")["journal"], "Market Desk app")
        r = self.tool("watch_zone", drawing_id="dE", direction="bullish", confirm_on="5m", expires="never")
        self.assertIn("through the open app", r["note"])
        _, _, b = call(self.app_port, "GET", "/api/data", headers={"Host": "127.0.0.1"})
        rec = json.loads(b)["watchzones/" + r["watch_id"]]
        self.assertEqual((rec["dir"], rec["ctf"], rec["exp"]), ("bull", "5m", "never"))
        with open(os.path.join(self.app_dir, "data", "journal-data.json")) as f:
            self.assertIn("watchzones/" + r["watch_id"], json.load(f))
        with open(os.path.join(TMP, "TradingCharts", "monitor", "zones.json")) as f:
            z = [x for x in json.load(f)["zones"] if x["id"] == r["watch_id"]][0]
        self.assertEqual(z["exp"], "never")


if __name__ == "__main__":
    unittest.main()

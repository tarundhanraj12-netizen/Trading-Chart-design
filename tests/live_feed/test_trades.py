"""Tests for the closed-trade read in live-feed/live_feed.py (T-40, 18 Dec 2026).

    python3 -m unittest discover -s tests/live_feed -v

The end-to-end test runs the fake cTrader server (live-feed/fake_server.py) and needs `openssl`; it is skipped without it.
"""
import importlib.util, json, os, shutil, socket, subprocess, sys, tempfile, time, unittest

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SRC = os.path.join(ROOT, "live-feed")
spec = importlib.util.spec_from_file_location("live_feed_trades_under_test", os.path.join(SRC, "live_feed.py"))
LF = importlib.util.module_from_spec(spec)
spec.loader.exec_module(LF)

H = 3600 * 1000
T0 = 1797500000 * 1000                          # 17 Dec 2026 ~ 08:53 UTC
NAMES = {8: "XAUUSD", 1: "EURUSD"}


def deal(did, pid, side, vol, px, t, sid=8, close=None, **kw):
    d = {"dealId": did, "orderId": did, "positionId": pid, "volume": vol, "filledVolume": vol, "symbolId": sid,
         "createTimestamp": t, "executionTimestamp": t, "executionPrice": px, "tradeSide": side, "dealStatus": 2,
         "commission": -350, "moneyDigits": 2}
    if close: d["closePositionDetail"] = dict(close, moneyDigits=2)
    d.update(kw)
    return d


def shut(vol, gross):
    return {"entryPrice": 0, "grossProfit": gross, "swap": -50, "commission": -350, "closedVolume": vol}


class FakeWS:
    def __init__(self): self.sent = []
    def send(self, text): self.sent.append(json.loads(text))


class ClosedTrades(unittest.TestCase):
    def test_one_position_long(self):
        T = LF.closed_trades([deal(1, 10, 1, 100, 3650.0, T0), deal(2, 10, 2, 100, 3660.5, T0 + H, close=shut(100, 1050))], NAMES, {8: 2})
        self.assertEqual(len(T), 1)
        t = T[0]
        self.assertEqual((t["id"], t["sym"], t["side"], t["entry"], t["exit"], t["volume"]), ("ct-10", "XAUUSD", "long", 3650.0, 3660.5, 1.0))
        self.assertEqual(t["open"], LF.nys(T0 / 1000))
        self.assertEqual(t["close"], LF.nys((T0 + H) / 1000))
        # gross 10.50, swap -0.50, commission -3.50 on open and -3.50 on close
        self.assertEqual((t["gross"], t["swap"], t["commission"], t["net"]), (10.5, -0.5, -7.0, 3.0))

    def test_scale_in_is_one_trade(self):
        D = [deal(1, 10, 2, 100, 3660.0, T0), deal(2, 11, 2, 300, 3670.0, T0 + H),
             deal(3, 10, 1, 100, 3640.0, T0 + 4 * H, close=shut(100, 2000)), deal(4, 11, 1, 300, 3644.0, T0 + 5 * H, close=shut(300, 7800))]
        T = LF.closed_trades(D, NAMES, {8: 2})
        self.assertEqual(len(T), 1)
        t = T[0]
        self.assertEqual((t["id"], t["positions"], t["side"], t["volume"]), ("ct-10", [10, 11], "short", 4.0))
        self.assertEqual(t["entry"], 3667.5)                       # (3660*1 + 3670*3) / 4
        self.assertEqual(t["exit"], 3643.0)                        # (3640*1 + 3644*3) / 4
        self.assertEqual(t["open"], LF.nys(T0 / 1000))
        self.assertEqual(t["close"], LF.nys((T0 + 5 * H) / 1000))
        self.assertEqual(t["net"], round(20 + 78 - 1 - 14, 2))

    def test_scale_in_waits_until_every_position_is_closed(self):
        D = [deal(1, 10, 2, 100, 3660.0, T0), deal(2, 11, 2, 100, 3670.0, T0 + H),
             deal(3, 10, 1, 100, 3640.0, T0 + 4 * H, close=shut(100, 2000))]
        self.assertEqual(LF.closed_trades(D, NAMES), [])

    def test_partly_closed_position_is_still_open(self):
        D = [deal(1, 10, 1, 200, 1.07, T0, sid=1), deal(2, 10, 2, 100, 1.08, T0 + H, sid=1, close=shut(100, 100))]
        self.assertEqual(LF.closed_trades(D, NAMES), [])
        D.append(deal(3, 10, 2, 100, 1.09, T0 + 2 * H, sid=1, close=shut(100, 200)))
        t = LF.closed_trades(D, NAMES)[0]
        self.assertEqual((t["sym"], t["exit"], t["volume"]), ("EURUSD", 1.085, 2.0))

    def test_later_trade_same_day_is_separate(self):
        D = [deal(1, 10, 1, 100, 3650.0, T0), deal(2, 10, 2, 100, 3655.0, T0 + H, close=shut(100, 500)),
             deal(3, 12, 1, 100, 3652.0, T0 + 2 * H), deal(4, 12, 2, 100, 3650.0, T0 + 3 * H, close=shut(100, -200))]
        self.assertEqual([t["id"] for t in LF.closed_trades(D, NAMES)], ["ct-10", "ct-12"])

    def test_opposite_side_is_not_merged(self):
        D = [deal(1, 10, 1, 100, 3650.0, T0), deal(2, 11, 2, 100, 3651.0, T0 + H),
             deal(3, 10, 2, 100, 3655.0, T0 + 2 * H, close=shut(100, 500)), deal(4, 11, 1, 100, 3649.0, T0 + 2 * H, close=shut(100, 200))]
        T = LF.closed_trades(D, NAMES)
        self.assertEqual([(t["id"], t["side"]) for t in T], [("ct-10", "long"), ("ct-11", "short")])

    def test_unknown_open_and_rejected_deals_are_left_out(self):
        D = [deal(2, 10, 2, 100, 3660.5, T0 + H, close=shut(100, 1050)),                     # opened before the window
             deal(5, 20, 1, 100, 3650.0, T0, dealStatus=4), deal(6, 20, 2, 100, 3651.0, T0 + H, close=shut(100, 100), dealStatus=4)]
        self.assertEqual(LF.closed_trades(D, NAMES), [])

    def test_names_symbols_the_journal_doesnt_list(self):
        D = [deal(1, 10, 1, 100, 90000.0, T0, sid=99), deal(2, 10, 2, 100, 91000.0, T0 + H, sid=99, close=shut(100, 1000))]
        self.assertEqual(LF.closed_trades(D, {99: "BTCUSD"})[0]["sym"], "BTCUSD")
        self.assertEqual(LF.closed_trades(D, {})[0]["sym"], "symbol 99")


class Requests(unittest.TestCase):
    def feed(self, out):
        LF.OUT = out
        f = LF.Feed({"ctidTraderAccountId": 9001})
        f.ws = FakeWS()
        f.names, f.ccy = NAMES, "INR"
        f.sym = {8: {"name": "XAUUSD", "code": "GC", "digits": 2}}
        return f

    def test_reads_three_weeks_in_week_long_requests_and_writes_once(self):
        tmp = tempfile.mkdtemp()
        try:
            f = self.feed(tmp)
            f.ask_deals()
            reqs = [m for m in f.ws.sent if m["payloadType"] == LF.PT["DEALS"]]
            self.assertEqual(len(reqs), 3)
            spans = sorted((m["payload"]["fromTimestamp"], m["payload"]["toTimestamp"]) for m in reqs)
            self.assertTrue(all(b - a <= LF.DEALS_CHUNK * 1000 for a, b in spans))
            self.assertTrue(all(spans[i][1] == spans[i + 1][0] for i in range(2)))
            self.assertGreaterEqual(spans[-1][1] - spans[0][0], LF.DEALS_BACK * 1000)
            D = [deal(1, 10, 1, 100, 3650.0, T0), deal(2, 10, 2, 100, 3660.5, T0 + H, close=shut(100, 1050))]
            path = os.path.join(tmp, "trades.json")
            f.handle(LF.PT["DEALS_RES"], {"deal": D, "hasMore": False}, reqs[0]["clientMsgId"])
            f.handle(LF.PT["DEALS_RES"], {"deal": [], "hasMore": False}, reqs[1]["clientMsgId"])
            self.assertFalse(os.path.exists(path), "written before every answer arrived")
            f.handle(LF.PT["DEALS_RES"], {"deal": [], "hasMore": False}, reqs[2]["clientMsgId"])
            j = json.load(open(path))
            self.assertEqual((j["ccy"], j["days"], [t["id"] for t in j["trades"]]), ("INR", 21, ["ct-10"]))
        finally:
            shutil.rmtree(tmp)

    def test_cut_answer_asks_for_the_rest(self):
        tmp = tempfile.mkdtemp()
        try:
            f = self.feed(tmp)
            f.ask_deal_span(T0 - 10 * H, T0 + 10 * H)
            mid = f.ws.sent[-1]["clientMsgId"]
            f.handle(LF.PT["DEALS_RES"], {"deal": [deal(2, 10, 2, 100, 3660.5, T0 + H, close=shut(100, 1050))], "hasMore": True}, mid)
            last = f.ws.sent[-1]["payload"]
            self.assertEqual((last["fromTimestamp"], last["toTimestamp"]), (T0 - 10 * H, T0 + H))
            self.assertFalse(os.path.exists(os.path.join(tmp, "trades.json")))
            f.handle(LF.PT["DEALS_RES"], {"deal": [deal(1, 10, 1, 100, 3650.0, T0)], "hasMore": False}, f.ws.sent[-1]["clientMsgId"])
            self.assertEqual(len(json.load(open(os.path.join(tmp, "trades.json")))["trades"]), 1)
        finally:
            shutil.rmtree(tmp)

    def test_error_keeps_the_last_file(self):
        tmp = tempfile.mkdtemp()
        try:
            f = self.feed(tmp)
            open(os.path.join(tmp, "trades.json"), "w").write('{"trades":[{"id":"ct-1"}]}')
            f.ask_deals()
            reqs = [m["clientMsgId"] for m in f.ws.sent]
            f.handle(LF.PT["OA_ERROR"], {"errorCode": "X"}, reqs[0])
            for mid in reqs[1:]: f.handle(LF.PT["DEALS_RES"], {"deal": [], "hasMore": False}, mid)
            self.assertEqual(json.load(open(os.path.join(tmp, "trades.json")))["trades"], [{"id": "ct-1"}])
        finally:
            shutil.rmtree(tmp)


def free_port():
    s = socket.socket(); s.bind(("127.0.0.1", 0)); p = s.getsockname()[1]; s.close(); return p


@unittest.skipUnless(shutil.which("openssl"), "openssl not found")
class EndToEnd(unittest.TestCase):
    def test_fake_server_trades_reach_trades_json(self):
        tmp = tempfile.mkdtemp()
        try:
            srv = os.path.join(tmp, "srv"); os.makedirs(srv)
            shutil.copy(os.path.join(SRC, "fake_server.py"), srv)
            subprocess.run(["openssl", "req", "-x509", "-newkey", "rsa:2048", "-nodes", "-keyout", os.path.join(srv, "key.pem"),
                            "-out", os.path.join(srv, "cert.pem"), "-days", "1", "-subj", "/CN=localhost"], check=True, capture_output=True)
            out, cred = os.path.join(tmp, "live"), os.path.join(tmp, "cred", "credentials.json")
            os.makedirs(os.path.dirname(cred))
            json.dump({"clientId": "x", "clientSecret": "y", "accessToken": "z", "refreshToken": "r", "accountNumber": "5123456",
                       "ctidTraderAccountId": 9001, "isLive": False, "expiresAt": time.time() + 30 * 86400}, open(cred, "w"))
            port = free_port()
            slog = open(os.path.join(tmp, "server.log"), "w")
            s = subprocess.Popen([sys.executable, "-I", os.path.join(srv, "fake_server.py"), str(port)], cwd=tmp, stdout=slog, stderr=subprocess.STDOUT)
            time.sleep(1)
            flog = open(os.path.join(tmp, "feed.log"), "w")
            f = subprocess.Popen([sys.executable, "-I", os.path.join(SRC, "live_feed.py"), "--test-host", "127.0.0.1", "--test-port", str(port),
                                  "--insecure", "--out", out, "--cred", cred], cwd=tmp, stdout=flog, stderr=subprocess.STDOUT)
            path, j = os.path.join(out, "trades.json"), None
            try:
                for _ in range(60):
                    time.sleep(1)
                    if os.path.exists(path):
                        j = json.load(open(path)); break
            finally:
                f.terminate(); s.terminate(); f.wait(10); s.wait(10); flog.close(); slog.close()
            self.assertIsNotNone(j, open(os.path.join(tmp, "feed.log")).read())
            self.assertEqual(j["ccy"], "USD")
            self.assertEqual(len(j["trades"]), 1, j)                     # the EURUSD position is still open
            t = j["trades"][0]
            self.assertEqual((t["sym"], t["side"], t["positions"], t["entry"], t["exit"], t["net"]),
                             ("XAUUSD", "short", [501, 502], 3665.0, 3640.0, round(20 + 30 - 1 - 14, 2)))
        finally:
            shutil.rmtree(tmp)


if __name__ == "__main__":
    unittest.main()

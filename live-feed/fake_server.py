"""Fake cTrader Open API (JSON over TLS WebSocket) for testing live_feed.py."""
import base64, hashlib, json, os, random, socket, ssl, struct, sys, threading, time

PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 18036
EXPIRE_FIRST = "--expired" in sys.argv     # first account auth fails with an expired token
SINCE = float(sys.argv[sys.argv.index("--since-days") + 1]) * 86400 if "--since-days" in sys.argv else 1e12   # history held
NAMES = ["EURUSD", "GBPUSD", "USDJPY", "AUDUSD", "USDCHF", "NZDUSD", "USDCAD", "XAUUSD", "SpotCrude", "NAS100", "US500", "US30", "USDX", "BTCUSD"]
BASE = {"EURUSD": 1.08, "GBPUSD": 1.29, "USDJPY": 161.1, "AUDUSD": 0.653, "USDCHF": 0.858, "NZDUSD": 0.539, "USDCAD": 1.435,
        "XAUUSD": 3727.0, "SpotCrude": 77.8, "NAS100": 26080.0, "US500": 7060.0, "US30": 49260.0, "USDX": 105.2, "BTCUSD": 90000}
DIG = {"USDJPY": 3, "XAUUSD": 2, "SpotCrude": 3, "NAS100": 1, "US500": 1, "US30": 1, "USDX": 3, "BTCUSD": 1}
state = {"expired": EXPIRE_FIRST}

# deal history (T-40): a gold short scaled in with a second position yesterday, both closed; a EURUSD long still open
_T = int(time.time() // 86400 * 86400 - 86400) * 1000
def _deal(did, pid, side, vol, px, t, close=None):
    d = {"dealId": did, "orderId": did, "positionId": pid, "volume": vol, "filledVolume": vol, "symbolId": NAMES.index("XAUUSD") + 1,
         "createTimestamp": t, "executionTimestamp": t, "executionPrice": px, "tradeSide": side, "dealStatus": 2, "commission": -350, "moneyDigits": 2}
    if close: d["closePositionDetail"] = dict(close, moneyDigits=2)
    return d
H = 3600000
DEALS = [_deal(11, 501, 2, 100, 3660.0, _T + 13 * H), _deal(12, 502, 2, 100, 3670.0, _T + 14 * H),
         _deal(13, 501, 1, 100, 3640.0, _T + 18 * H, {"entryPrice": 3660.0, "grossProfit": 2000, "swap": -50, "commission": -350, "closedVolume": 100}),
         _deal(14, 502, 1, 100, 3640.0, _T + 18 * H + 60000, {"entryPrice": 3670.0, "grossProfit": 3000, "swap": -50, "commission": -350, "closedVolume": 100}),
         dict(_deal(15, 503, 1, 100000, 1.07, _T + 20 * H), symbolId=1)]


def recv_frame(c, buf):
    while True:
        if len(buf) >= 2:
            n, i = buf[1] & 127, 2
            if n == 126: n, i = struct.unpack(">H", buf[2:4])[0], 4
            elif n == 127: n, i = struct.unpack(">Q", buf[2:10])[0], 10
            mask = buf[i:i + 4]; i += 4
            if len(buf) >= i + n:
                op = buf[0] & 15
                data = bytes(b ^ mask[k % 4] for k, b in enumerate(buf[i:i + n]))
                return op, data, buf[i + n:]
        d = c.recv(65536)
        if not d: raise ConnectionError
        buf += d


def send(c, lock, obj):
    data = json.dumps(obj).encode(); n = len(data)
    hdr = bytes([0x81]) + (bytes([n]) if n < 126 else bytes([126]) + struct.pack(">H", n) if n < 65536 else bytes([127]) + struct.pack(">Q", n))
    with lock: c.sendall(hdr + data)


def serve(c):
    lock = threading.Lock()
    req = b""
    while b"\r\n\r\n" not in req: req += c.recv(4096)
    key = [l.split(b": ")[1] for l in req.split(b"\r\n") if l.lower().startswith(b"sec-websocket-key")][0]
    acc = base64.b64encode(hashlib.sha1(key + b"258EAFA5-E914-47DA-95CA-C5AB0DC11B85").digest())
    c.sendall(b"HTTP/1.1 101 Switching Protocols\r\nUpgrade: websocket\r\nConnection: Upgrade\r\nSec-WebSocket-Accept: " + acc + b"\r\n\r\n")
    subs, price, buf, alive = [], {i: BASE[n] for i, n in enumerate(NAMES, 1)}, b"", [True]

    def ticker():
        while alive[0]:
            time.sleep(0.1)
            for sid in list(subs):
                n = NAMES[sid - 1]; price[sid] *= 1 + random.uniform(-2e-4, 2e-4)
                b = int(round(price[sid], DIG.get(n, 5)) * 1e5)
                try: send(c, lock, {"payloadType": 2131, "payload": {"ctidTraderAccountId": 9001, "symbolId": sid, "bid": b, "ask": b + 20, "timestamp": int(time.time() * 1000)}})
                except Exception: alive[0] = False; return
    threading.Thread(target=ticker, daemon=True).start()
    try:
        while True:
            op, data, buf = recv_frame(c, buf)
            if op == 8: break
            if op != 1: continue
            m = json.loads(data); pt, p, mid = m["payloadType"], m.get("payload", {}), m.get("clientMsgId")
            r = lambda t, pl: send(c, lock, {"clientMsgId": mid, "payloadType": t, "payload": pl})
            if pt == 51: continue
            if pt == 2100: r(2101, {})
            elif pt == 2149: r(2150, {"accessToken": p["accessToken"], "ctidTraderAccount": [{"ctidTraderAccountId": 9001, "isLive": False, "traderLogin": 5123456}]})
            elif pt == 2102:
                if state["expired"]: r(2142, {"errorCode": "CH_ACCESS_TOKEN_INVALID", "description": "Access token expired"})
                else: r(2103, {"ctidTraderAccountId": 9001})
            elif pt == 2173: state["expired"] = False; r(2174, {"accessToken": "NEWTOKEN", "tokenType": "bearer", "expiresIn": 2628000, "refreshToken": "NEWREFRESH"})
            elif pt == 2114: r(2115, {"symbol": [{"symbolId": i, "symbolName": n, "enabled": True} for i, n in enumerate(NAMES, 1)]})
            elif pt == 2116: r(2117, {"symbol": [{"symbolId": i, "digits": DIG.get(NAMES[i - 1], 5)} for i in p["symbolId"]]})
            elif pt == 2127: subs.extend(p["symbolId"]); r(2128, {})
            elif pt == 2137:
                step = {1: 60, 5: 300, 7: 900, 9: 3600, 10: 14400, 12: 86400}[p["period"]]; sid = p["symbolId"]; t0 = (p["fromTimestamp"] // 1000) // step * step
                t0 = max(t0, int(time.time() - SINCE) // step * step)        # the server holds nothing older than SINCE
                span = (p.get("toTimestamp", time.time() * 1000) - p["fromTimestamp"]) / 1000
                if span > {1: 302400, 5: 302400, 7: 21168000, 9: 21168000, 10: 31622400, 12: 31622400}[p["period"]]:     # cTrader's span limit per request
                    print("refused trendbars: period %d, span %.0f s" % (p["period"], span), flush=True); r(2142, {"errorCode": "INCORRECT_BOUNDARIES", "description": "period too long"}); continue
                now = min(time.time(), p.get("toTimestamp", time.time() * 1000) / 1000); bars = []; px = BASE[NAMES[sid - 1]]
                t = t0
                while t <= now:
                    lo = int(px * 0.999 * 1e5); bars.append({"volume": 10, "low": lo, "deltaOpen": int(px * 1e5) - lo, "deltaHigh": int(px * 1.001 * 1e5) - lo, "deltaClose": int(px * 1.0002 * 1e5) - lo, "utcTimestampInMinutes": t // 60})
                    t += step
                r(2138, {"ctidTraderAccountId": 9001, "period": p["period"], "symbolId": sid, "trendbar": bars})
            elif pt == 2121: r(2122, {"ctidTraderAccountId": 9001, "trader": {"ctidTraderAccountId": 9001, "depositAssetId": 15, "moneyDigits": 2}})
            elif pt == 2112: r(2113, {"ctidTraderAccountId": 9001, "asset": [{"assetId": 3, "name": "EUR"}, {"assetId": 15, "name": "USD"}]})
            elif pt == 2133:
                lo, hi = p.get("fromTimestamp", 0), p.get("toTimestamp", 2147483646000)
                r(2134, {"ctidTraderAccountId": 9001, "deal": [d for d in DEALS if lo <= d["executionTimestamp"] < hi], "hasMore": False})
            else: r(2142, {"errorCode": "UNKNOWN", "description": "fake server: %d" % pt})
    except Exception:
        pass
    alive[0] = False; c.close()


ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
ctx.load_cert_chain(os.path.join(os.path.dirname(__file__), "cert.pem"), os.path.join(os.path.dirname(__file__), "key.pem"))
s = socket.socket(); s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1); s.bind(("127.0.0.1", PORT)); s.listen(5)
print("fake server on", PORT, flush=True)
while True:
    raw, _ = s.accept()
    try: threading.Thread(target=serve, args=(ctx.wrap_socket(raw, server_side=True),), daemon=True).start()
    except Exception as e: print("tls", e)

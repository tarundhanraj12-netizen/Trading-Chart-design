#!/usr/bin/env python3
"""Market Desk on this Mac: serves the app on http://127.0.0.1:8765 and stands in for Claude's storage and file access
(the API that local-app/shim.js calls). Standard library only. Your journal is kept in data/journal-data.json next to this file.

- Listens on 127.0.0.1 only and answers only requests addressed to 127.0.0.1 or localhost (no other device, no other site).
- Writes need the X-SFP header that the app sends, which another web page can't send to this server.
- File access is limited to your home folder.
- Trades you close in cTrader come into the Journal by themselves (18 Dec 2026, T-40): the live feed writes them to
  ~/TradingCharts/live/trades.json and this server adds each new one as a journal trade, once. A trade you delete
  stays deleted, and a trade you already logged by hand (same day, market and side) isn't added twice.
"""
import base64, datetime, json, os, re, shutil, sys, threading, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

PORT = int(os.environ.get("MD_PORT", "8765"))
HERE = os.path.dirname(os.path.abspath(__file__))
APP = os.path.join(HERE, "app")
DATA = os.path.join(HERE, "data")
DB = os.path.join(DATA, "journal-data.json")
HOME = os.path.realpath(os.path.expanduser("~"))
STATIC = {"/": "index.html", "/index.html": "index.html", "/lwc.js": "lwc.js"}
LOCK = threading.Lock()
CT_TRADES = os.environ.get("MD_CT_TRADES") or os.path.join(HOME, "TradingCharts", "live", "trades.json")
CT_SEEN = os.path.join(DATA, "ctrader-imported.json")   # ids already added once (so a deleted trade stays deleted)
CT_EVERY = 30                                            # seconds between looks at trades.json


def load():
    try:
        with open(DB, encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return {}


STORE = load()


def save():
    os.makedirs(DATA, exist_ok=True)
    day = os.path.join(DATA, "backups", "journal-data-%s.json" % datetime.date.today().isoformat())
    if os.path.exists(DB) and not os.path.exists(day):
        os.makedirs(os.path.dirname(day), exist_ok=True)
        shutil.copy2(DB, day)  # one copy per day, before the day's first change
    tmp = DB + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(STORE, f, ensure_ascii=False, separators=(",", ":"))
    os.replace(tmp, DB)


def week_of(day):
    d = datetime.date.fromisoformat(day)
    return (d - datetime.timedelta(days=d.weekday())).isoformat()


def money(v):
    return ("+" if v > 0 else "-" if v < 0 else "") + "{:,.2f}".format(abs(v))


def ct_doc(t, ccy, now):
    """One closed cTrader trade (live_feed.py closed_trades) as a journal trade. Stop and R stay empty for you."""
    day, hm = t["open"][:10], t["open"][11:16]
    n = len(t.get("positions") or [])
    net = t.get("net")
    c = datetime.datetime.strptime(t["close"][:16], "%Y-%m-%d %H:%M")
    note = "From cTrader: closed %d %s %s New York" % (c.day, c.strftime("%b"), c.strftime("%H:%M"))
    if net is not None: note += ", net %s %s" % (money(net), ccy or "")
    if n > 1: note += ", %d positions (scaled in)" % n
    return {"date": day, "week": week_of(day), "asset": t["sym"], "side": t["side"], "time": hm,
            "entry": "" if t.get("entry") is None else str(t["entry"]), "stop": "",
            "exit": "" if t.get("exit") is None else str(t["exit"]), "r": "",
            "usd": str(net) if net is not None and ccy == "USD" else "", "note": note.strip(), "tags": [],
            "by": "ctrader", "created": now, "updated": now,
            "ctrader": {"positions": t.get("positions") or [], "close": t["close"], "volume": t.get("volume"),
                        "gross": t.get("gross"), "swap": t.get("swap"), "commission": t.get("commission"),
                        "net": net, "ccy": ccy}}


def ct_import():
    """Adds the closed trades in trades.json that were never added before. Returns how many were added."""
    try:
        with open(CT_TRADES, encoding="utf-8") as f:
            j = json.load(f)
    except (OSError, ValueError):
        return 0
    try:
        with open(CT_SEEN, encoding="utf-8") as f:
            seen = set(json.load(f))
    except (OSError, ValueError):
        seen = set()
    before, added = len(seen), 0
    now = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.000Z")
    with LOCK:
        logged = {(v.get("date"), v.get("asset"), v.get("side")) for k, v in STORE.items()   # trades you logged by hand
                  if k.startswith("trades/") and isinstance(v, dict) and v.get("by") != "ctrader"}
        for t in j.get("trades") or []:
            tid = str(t.get("id", ""))
            if not re.fullmatch(r"ct-\d+", tid) or tid in seen: continue
            try:
                d = ct_doc(t, j.get("ccy"), now)
            except (KeyError, TypeError, ValueError):
                continue
            seen.add(tid)
            if "trades/" + tid in STORE or (d["date"], d["asset"], d["side"]) in logged: continue
            STORE["trades/" + tid] = d
            added += 1
        if added: save()
    if len(seen) != before:
        os.makedirs(DATA, exist_ok=True)
        tmp = CT_SEEN + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(sorted(seen), f)
        os.replace(tmp, CT_SEEN)
    return added


def ct_loop():
    while True:
        try:
            n = ct_import()
            if n: print("Journal: added %d trade%s from cTrader" % (n, "" if n == 1 else "s"), flush=True)
        except Exception as e:
            print("Journal: cTrader trades not added (%s)" % e, flush=True)
        time.sleep(CT_EVERY)


def home_path(p):
    q = os.path.realpath(os.path.expanduser(str(p or "")))
    if q != HOME and not q.startswith(HOME + os.sep):
        raise PermissionError("outside your home folder")
    return q


class H(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def ok_host(self):
        h = (self.headers.get("Host") or "").split(":")[0]
        return h in ("127.0.0.1", "localhost")

    def send(self, code, body, ctype="application/json"):
        b = body if isinstance(body, bytes) else json.dumps(body).encode()
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(b)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(b)

    def do_GET(self):
        if not self.ok_host():
            return self.send(403, {"error": "forbidden"})
        path = self.path.split("?")[0].split("#")[0]
        if path == "/api/data":
            with LOCK:
                return self.send(200, STORE)
        name = STATIC.get(path)
        if not name:
            return self.send(404, {"error": "not found"})
        with open(os.path.join(APP, name), "rb") as f:
            b = f.read()
        self.send(200, b, "text/html; charset=utf-8" if name.endswith(".html") else "text/javascript; charset=utf-8")

    def do_POST(self):
        if not self.ok_host() or self.headers.get("X-SFP") != "1":
            return self.send(403, {"error": "forbidden"})
        try:
            n = int(self.headers.get("Content-Length") or 0)
            j = json.loads(self.rfile.read(n) or b"{}")
            p = self.path
            if p == "/api/set":
                with LOCK:
                    STORE[str(j["path"])] = j.get("data")
                    save()
                return self.send(200, {"ok": True})
            if p == "/api/delete":
                with LOCK:
                    STORE.pop(str(j["path"]), None)
                    save()
                return self.send(200, {"ok": True})
            if p == "/api/fs/readFile":
                q = home_path(j.get("path"))
                if not os.path.isfile(q):
                    return self.send(404, {"error": "not_found"})
                with open(q, "rb") as f:
                    b = f.read()
                data = base64.b64encode(b).decode() if j.get("enc") == "base64" else b.decode("utf-8", "replace")
                return self.send(200, {"data": data})
            if p == "/api/fs/writeFile":
                q = home_path(j.get("path"))
                os.makedirs(os.path.dirname(q), exist_ok=True)
                b = base64.b64decode(j["b64"]) if "b64" in j else str(j.get("text", "")).encode("utf-8")
                tmp = q + ".tmp-md"
                with open(tmp, "wb") as f:
                    f.write(b)
                os.replace(tmp, q)
                return self.send(200, {"ok": True})
            if p == "/api/fs/exists":
                return self.send(200, {"exists": os.path.exists(home_path(j.get("path")))})
            if p == "/api/fs/mkdir":
                os.makedirs(home_path(j.get("path")), exist_ok=True)
                return self.send(200, {"ok": True})
            return self.send(404, {"error": "not found"})
        except PermissionError as e:
            return self.send(403, {"error": str(e)})
        except Exception as e:
            return self.send(500, {"error": str(e)})


if __name__ == "__main__":
    try:
        srv = ThreadingHTTPServer(("127.0.0.1", PORT), H)
    except OSError as e:
        sys.exit("Port %d is busy (%s). Is Market Desk already open?" % (PORT, e))
    print("Market Desk: http://127.0.0.1:%d  (journal: %s)" % (PORT, DB), flush=True)
    threading.Thread(target=ct_loop, daemon=True).start()
    srv.serve_forever()

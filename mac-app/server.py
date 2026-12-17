#!/usr/bin/env python3
"""Market Desk on this Mac: serves the app on http://127.0.0.1:8765 and stands in for Claude's storage and file access
(the API that local-app/shim.js calls). Standard library only. Your journal is kept in data/journal-data.json next to this file.

- Listens on 127.0.0.1 only and answers only requests addressed to 127.0.0.1 or localhost (no other device, no other site).
- Writes need the X-SFP header that the app sends, which another web page can't send to this server.
- File access is limited to your home folder.
"""
import base64, datetime, json, os, shutil, sys, threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

PORT = int(os.environ.get("MD_PORT", "8765"))
HERE = os.path.dirname(os.path.abspath(__file__))
APP = os.path.join(HERE, "app")
DATA = os.path.join(HERE, "data")
DB = os.path.join(DATA, "journal-data.json")
HOME = os.path.realpath(os.path.expanduser("~"))
STATIC = {"/": "index.html", "/index.html": "index.html", "/lwc.js": "lwc.js"}
LOCK = threading.Lock()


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
    srv.serve_forever()

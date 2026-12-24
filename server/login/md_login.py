#!/usr/bin/env python3
"""Market Desk login (server kit, 24 Dec 2026): the lock in front of the Market Desk app on the cloud server.

Caddy asks this small program about every request to the app's address (forward_auth to /auth/check). A browser that
signed in carries a signed cookie and goes straight through; anything else is sent to the sign-in page (a page load) or
refused with 401 (the app's own /api calls). The password is checked once per sign-in, not on every request, so the app
stays as fast as on the Mac.

- The password is stored only as a salted hash (PBKDF2-SHA256, 300,000 rounds), like the Claude connector's passcode.
- Five wrong tries lock the sign-in for 15 minutes.
- A sign-in lasts 60 days on that browser. `--sign-out` signs every browser out at once (it changes the signing key).
- Listens on 127.0.0.1 only; Caddy is the only thing that talks to it.

    python3 md_login.py --setup       choose the password (typed twice, never shown)
    python3 md_login.py --sign-out    sign every browser out
    python3 md_login.py               run it (127.0.0.1:8767)
Standard Python only. Files: ~/.market-desk-login/config.json (readable by this account only).
"""
import base64, getpass, hashlib, hmac, html, json, os, secrets, sys, threading, time, urllib.parse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

PORT = int(os.environ.get("MDL_PORT", "8767"))
CONF_DIR = os.environ.get("MDL_CONF") or os.path.join(os.path.expanduser("~"), ".market-desk-login")
CONF = os.path.join(CONF_DIR, "config.json")
COOKIE = "md_session"
DAYS = 60
ROUNDS = 300000
MAX_TRIES, LOCK_FOR = 5, 15 * 60
LOCK = threading.Lock()
FAILS = []          # times of recent wrong passwords (all clients together: it is one person's server)


def read_conf():
    try:
        with open(CONF, encoding="utf-8") as f:
            j = json.load(f)
            return j if isinstance(j, dict) else {}
    except (OSError, ValueError):
        return {}


def save_conf(c):
    os.makedirs(CONF_DIR, exist_ok=True)
    os.chmod(CONF_DIR, 0o700)
    tmp = CONF + ".tmp"
    fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        json.dump(c, f, indent=1)
    os.replace(tmp, CONF)


def pass_hash(pw, salt, n):
    return hashlib.pbkdf2_hmac("sha256", pw.encode(), bytes.fromhex(salt), n).hex()


def check_pass(pw, c=None):
    c = c or read_conf()
    if not c.get("pass") or not pw:
        return False
    return hmac.compare_digest(pass_hash(pw, c["salt"], int(c["iter"])), c["pass"])


def sign(exp, key):
    return hmac.new(bytes.fromhex(key), str(exp).encode(), hashlib.sha256).hexdigest()


def make_cookie(c, now=None):
    exp = int((now or time.time()) + DAYS * 86400)
    return "%d.%s" % (exp, sign(exp, c["key"]))


def cookie_ok(value, c, now=None):
    try:
        exp_s, mac = str(value or "").split(".", 1)
        exp = int(exp_s)
    except ValueError:
        return False
    if not c.get("key") or exp < (now or time.time()):
        return False
    return hmac.compare_digest(sign(exp, c["key"]), mac)


def locked(now=None):
    now = now or time.time()
    with LOCK:
        FAILS[:] = [t for t in FAILS if now - t < LOCK_FOR]
        return len(FAILS) >= MAX_TRIES


def safe_next(n):
    n = str(n or "/")
    return n if n.startswith("/") and not n.startswith("//") and "\\" not in n else "/"


PAGE = """<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Market Desk</title><style>body{font:16px -apple-system,system-ui,sans-serif;background:#131722;color:#d1d4dc;display:flex;
justify-content:center;padding:60px 16px}main{max-width:360px;width:100%%}h1{font-size:20px}p{color:#9598a1}
input{width:100%%;box-sizing:border-box;padding:12px;font-size:16px;border-radius:8px;border:1px solid #363a45;background:#1e222d;color:#fff}
button{margin-top:12px;width:100%%;padding:12px;font-size:16px;border:0;border-radius:8px;background:#2962ff;color:#fff}
.e{color:#f23645}</style></head><body><main><h1>Market Desk</h1>%(msg)s
<form method="post" action="/login" onsubmit="var n=this.next;if(location.hash&amp;&amp;n.value.indexOf('#')<0)n.value+=location.hash"><input type="hidden" name="next" value="%(next)s">
<input type="password" name="password" placeholder="Password" autocomplete="current-password" autofocus required>
<button type="submit">Sign in</button></form></main></body></html>"""


class H(BaseHTTPRequestHandler):
    server_version = "MarketDeskLogin"
    timeout = 30

    def log_message(self, *a):
        pass

    def out(self, code, body=b"", ctype="text/plain; charset=utf-8", extra=None):
        b = body.encode() if isinstance(body, str) else body
        self.send_response(code)
        for k, v in (extra or {}).items():
            self.send_header(k, v)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(b)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(b)

    def cookie(self):
        for part in (self.headers.get("Cookie") or "").split(";"):
            k, _, v = part.strip().partition("=")
            if k == COOKIE:
                return v
        return ""

    def page(self, code, nxt, msg=""):
        m = '<p class="e">%s</p>' % html.escape(msg) if msg else "<p>Sign in to open Market Desk.</p>"
        self.out(code, PAGE % {"msg": m, "next": html.escape(safe_next(nxt), quote=True)}, "text/html; charset=utf-8")

    def do_GET(self):
        p = urllib.parse.urlsplit(self.path)
        if p.path == "/auth/check":
            if cookie_ok(self.cookie(), read_conf()):
                return self.out(204)
            uri = self.headers.get("X-Forwarded-Uri") or "/"
            method = self.headers.get("X-Forwarded-Method") or "GET"
            if method == "GET" and not uri.startswith("/api/") and uri not in ("/lwc.js",):
                return self.out(302, "", extra={"Location": "/login?next=" + urllib.parse.quote(safe_next(uri), safe="")})
            return self.out(401, json.dumps({"error": "signed out: reload the page to sign in"}), "application/json")
        if p.path == "/login":
            return self.page(200, dict(urllib.parse.parse_qsl(p.query)).get("next", "/"))
        if p.path == "/logout":
            return self.out(302, "", extra={"Location": "/login", "Set-Cookie": "%s=; Path=/; Max-Age=0; Secure; HttpOnly; SameSite=Lax" % COOKIE})
        return self.out(404, "not found")

    def do_POST(self):
        if urllib.parse.urlsplit(self.path).path != "/login":
            return self.out(404, "not found")
        n = min(int(self.headers.get("Content-Length") or 0), 4096)
        f = dict(urllib.parse.parse_qsl(self.rfile.read(n).decode("utf-8", "replace")))
        nxt = safe_next(f.get("next"))
        if locked():
            return self.page(429, nxt, "Too many wrong tries. Sign-in is locked for 15 minutes.")
        c = read_conf()
        if not check_pass(f.get("password", ""), c):
            with LOCK:
                FAILS.append(time.time())
            time.sleep(1)
            return self.page(401, nxt, "That password isn't right.")
        ck = "%s=%s; Path=/; Max-Age=%d; Secure; HttpOnly; SameSite=Lax" % (COOKIE, make_cookie(c), DAYS * 86400)
        return self.out(303, "", extra={"Location": nxt, "Set-Cookie": ck})


def setup():
    c = read_conf()
    print("Market Desk login: choose the password for the app's web address (at least 12 characters).")
    print("It is saved only as a hash, in %s." % CONF)
    while True:
        a = getpass.getpass("Password: ")
        if len(a) < 12:
            print("Too short."); continue
        if getpass.getpass("Type it again: ") != a:
            print("They don't match."); continue
        break
    salt = secrets.token_hex(16)
    c.update({"salt": salt, "iter": ROUNDS, "pass": pass_hash(a, salt, ROUNDS), "key": c.get("key") or secrets.token_hex(32)})
    save_conf(c)
    print("Saved. Browsers that are signed in stay signed in; use --sign-out to sign them all out.")


def main():
    a = sys.argv[1:]
    if "--setup" in a:
        return setup()
    if "--sign-out" in a:
        c = read_conf(); c["key"] = secrets.token_hex(32); save_conf(c)
        return print("Every browser is signed out of Market Desk.")
    c = read_conf()
    if not c.get("pass"):
        print("No password yet: run  mdesk password  (until then nobody can open the app).", flush=True)
    if not c.get("key"):
        c["key"] = secrets.token_hex(32); save_conf(c)
    srv = ThreadingHTTPServer(("127.0.0.1", PORT), H)
    print("Market Desk login on http://127.0.0.1:%d" % PORT, flush=True)
    srv.serve_forever()


if __name__ == "__main__":
    main()

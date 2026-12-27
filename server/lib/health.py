#!/usr/bin/env python3
"""Market Desk server health check (server kit, 24 Dec 2026). Runs every minute (market-desk-health.timer) as the
marketdesk account, and on demand with `mdesk health`.

Checks:
  - each Market Desk service is running (app, login, live feed, zone monitor, Claude connector) and Caddy too
    (the live feed and the connector only once their keys are set up)
  - the app, the login and the connector answer on this server
  - from the internet side: the app's address asks for the login, the connector's address answers, and both
    certificates have at least 14 days left (Caddy renews at 30)
  - the live feed's prices are fresh while the forex market is open (New York hours; quiet at the daily 17:00 break,
    at weekends and on 25 Dec and 1 Jan)
  - the zone monitor has written its status in the last 2 minutes
  - the cTrader access token has more than 2 days left (the feed renews it 3 days before)
  - the disk has at least 2 GB and 10% free

With --notify: a problem seen on two checks in a row sends one Telegram message, and another when it's fixed.
Healthchecks.io gets a ping every minute (HC_PING_URL), or a /fail ping with the problems, so it also tells you
if the whole server stops. With --gate: only the services and the local answers, used by `mdesk deploy` to decide
whether a new version stays or is rolled back.
Standard Python only.
"""
import json, os, shutil, socket, ssl, subprocess, sys, time, urllib.error, urllib.request
from datetime import datetime, timedelta, timezone

HOME = os.environ.get("MD_HOME") or os.path.expanduser("~")
TC = os.path.join(HOME, "TradingCharts")
LIVE = os.path.join(TC, "live", "live.json")
STATE = os.path.join(TC, "monitor", "state.json")
CRED = os.path.join(HOME, ".sfp-openapi", "credentials.json")
CONN = os.path.join(HOME, ".market-desk-connector", "config.json")
LOGIN = os.path.join(HOME, ".market-desk-login", "config.json")
MONCONF = os.path.join(HOME, ".sfp-monitor", "config.json")
MEMO = os.path.join(HOME, ".market-desk-health", "state.json")
UNITS = {"app": "market-desk-app", "login": "market-desk-login", "feed": "market-desk-feed", "monitor": "market-desk-monitor",
         "connector": "market-desk-connector", "caddy": "caddy"}
FEED_STALE = 300          # seconds without a new price while the market is open
MONITOR_STALE = 120
DISK_GB, DISK_PCT = 2, 10
TOKEN_DAYS = 2
CERT_DAYS = 14


def read_json(p):
    try:
        with open(p, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return None


# ---------------------------------------------------------------- New York time (same rule as the feed and the monitor)
def _nth_sunday(y, m, n):
    d = datetime(y, m, 1)
    d += timedelta(days=(6 - d.weekday()) % 7)
    return d + timedelta(weeks=n - 1)


def ny(ts):
    u = datetime.fromtimestamp(ts, timezone.utc).replace(tzinfo=None)
    start = _nth_sunday(u.year, 3, 2) + timedelta(hours=7)
    end = _nth_sunday(u.year, 11, 1) + timedelta(hours=6)
    return u - timedelta(hours=4 if start <= u < end else 5)


def market_open(ts):
    """Forex hours in New York time: Sunday 18:05 to Friday 17:00, quiet 16:55 to 18:10 each day, closed 25 Dec and 1 Jan."""
    n = ny(ts)
    if (n.month, n.day) in ((12, 25), (1, 1)):
        return False
    wd, hm = n.weekday(), n.hour * 60 + n.minute      # Monday 0 .. Sunday 6
    if wd == 5:
        return False
    if wd == 4:
        return hm < 16 * 60 + 55
    if wd == 6:
        return hm >= 18 * 60 + 10
    return not (16 * 60 + 55 <= hm < 18 * 60 + 10)


# ---------------------------------------------------------------- checks
def unit_state(name):
    try:
        r = subprocess.run(["systemctl", "show", name, "-p", "ActiveState", "-p", "SubState", "-p", "MainPID",
                            "-p", "NRestarts", "-p", "ActiveEnterTimestampMonotonic"], capture_output=True, text=True, timeout=10)
        d = dict(l.split("=", 1) for l in r.stdout.splitlines() if "=" in l)
    except (OSError, subprocess.SubprocessError):
        d = {}
    return d


def http_get(url, host=None, timeout=8):
    req = urllib.request.Request(url, headers={"User-Agent": "market-desk-health", **({"Host": host} if host else {})})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.status, r.read(4096)
    except urllib.error.HTTPError as e:
        return e.code, b""


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a, **k):
        return None


def public_get(host, path="/"):
    op = urllib.request.build_opener(NoRedirect)
    try:
        with op.open(urllib.request.Request("https://%s%s" % (host, path), headers={"User-Agent": "market-desk-health"}), timeout=10) as r:
            return r.status, r.read(4096)
    except urllib.error.HTTPError as e:
        return e.code, b""


def cert_days(host, now):
    ctx = ssl.create_default_context()
    with socket.create_connection((host, 443), timeout=10) as s:
        with ctx.wrap_socket(s, server_hostname=host) as t:
            end = ssl.cert_time_to_seconds(t.getpeercert()["notAfter"])
    return (end - now) / 86400


def setups():
    return {"feed": bool((read_json(CRED) or {}).get("accessToken")),
            "connector": bool((read_json(CONN) or {}).get("pass")),
            "login": bool((read_json(LOGIN) or {}).get("pass"))}


def run_checks(env, now=None, gate=False):
    """[(key, ok, text)]."""
    now = now or time.time()
    out = []
    have = setups()
    need = ["app", "login", "monitor"] + [k for k in ("feed", "connector") if have[k]] + ([] if gate else ["caddy"])
    for k in ("app", "login", "feed", "monitor", "connector", "caddy"):
        if k not in need:
            # Caddy is always set up; the gate only leaves it out, so say where it is checked.
            why = "checked by mdesk status" if k == "caddy" else "not set up yet"
            out.append(("unit:" + k, True, "%s: %s" % (k, why))); continue
        st = unit_state(UNITS[k])
        ok = st.get("ActiveState") == "active"
        out.append(("unit:" + k, ok, "%s service: %s" % (k, "running" if ok else "%s (%s)" % (st.get("ActiveState", "?"), st.get("SubState", "?")))))
    try:
        code, body = http_get("http://127.0.0.1:8765/", host="127.0.0.1:8765")
        out.append(("local:app", code == 200, "app answers here" if code == 200 else "app answered HTTP %s" % code))
    except Exception as e:
        out.append(("local:app", False, "app doesn't answer here (%s)" % e))
    try:
        code, body = http_get("http://127.0.0.1:8767/login")
        out.append(("local:login", code == 200, "login page answers" if code == 200 else "login answered HTTP %s" % code))
    except Exception as e:
        out.append(("local:login", False, "login doesn't answer (%s)" % e))
    if not have["login"] and not gate:
        out.append(("login:password", False, "the app's login has no password yet: run  mdesk password"))
    if have["connector"]:
        try:
            code, body = http_get("http://127.0.0.1:8766/")
            ok = code == 200 and b"connector is running" in body
            out.append(("local:connector", ok, "connector answers here" if ok else "connector answered HTTP %s" % code))
        except Exception as e:
            out.append(("local:connector", False, "connector doesn't answer here (%s)" % e))
    if gate:
        return out
    app, mcp = env.get("MD_APP_HOST", ""), env.get("MD_CONNECTOR_HOST", "")
    if app:
        try:
            code, _ = public_get(app)
            ok = code in (302, 303, 401)
            out.append(("public:app", ok, "app address asks for the login" if ok else
                        ("app address is OPEN without the login (HTTP 200)" if code == 200 else "app address answered HTTP %s" % code)))
            d = cert_days(app, now)
            out.append(("cert:app", d >= CERT_DAYS, "app certificate: %d days left" % d))
        except Exception as e:
            out.append(("public:app", False, "app address unreachable from the internet side (%s)" % e))
    if mcp and have["connector"]:
        try:
            code, body = public_get(mcp)
            ok = code == 200 and b"connector is running" in body
            out.append(("public:connector", ok, "connector address answers" if ok else "connector address answered HTTP %s" % code))
            d = cert_days(mcp, now)
            out.append(("cert:connector", d >= CERT_DAYS, "connector certificate: %d days left" % d))
        except Exception as e:
            out.append(("public:connector", False, "connector address unreachable from the internet side (%s)" % e))
    if have["feed"]:
        try:
            age = now - os.path.getmtime(LIVE)
        except OSError:
            age = None
        if market_open(now):
            ok = age is not None and age < FEED_STALE
            out.append(("feed:fresh", ok, "prices fresh (%ds old)" % age if ok else
                        "no new prices for %s while the market is open" % ("ever" if age is None else "%d min" % (age // 60))))
        else:
            out.append(("feed:fresh", True, "market closed (prices %s)" % ("none yet" if age is None else "%d min old" % (age // 60))))
        exp = (read_json(CRED) or {}).get("expiresAt")
        if exp:
            days = (float(exp) - now) / 86400
            out.append(("feed:token", days > TOKEN_DAYS, "cTrader token: %.1f days left" % days if days > TOKEN_DAYS else
                        "cTrader token runs out in %.1f days and wasn't renewed" % days))
    try:
        age = now - os.path.getmtime(STATE)
        out.append(("monitor:fresh", age < MONITOR_STALE, "zone monitor wrote %ds ago" % age if age < MONITOR_STALE else
                    "zone monitor silent for %d min" % (age // 60)))
    except OSError:
        out.append(("monitor:fresh", False, "zone monitor has written no status yet"))
    du = shutil.disk_usage(HOME)
    free_gb, pct = du.free / 1e9, 100.0 * du.free / du.total
    ok = free_gb >= DISK_GB and pct >= DISK_PCT
    out.append(("disk", ok, "disk: %.1f GB free (%d%%)" % (free_gb, pct)))
    return out


# ---------------------------------------------------------------- telling Tarun
def telegram(env, text):
    tok, chat = env.get("MD_TELEGRAM_TOKEN", ""), env.get("MD_TELEGRAM_CHAT", "")
    if not (tok and chat):
        c = read_json(MONCONF) or {}
        tok, chat = c.get("telegram_token", ""), c.get("telegram_chat", "")
    if not (tok and chat):
        return False
    body = json.dumps({"chat_id": chat, "text": text, "disable_web_page_preview": True}).encode()
    req = urllib.request.Request("https://api.telegram.org/bot%s/sendMessage" % tok, data=body, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=15) as r:
        return bool(json.loads(r.read().decode() or "{}").get("ok"))


def hc_ping(env, problems):
    url = env.get("HC_PING_URL", "").strip()
    if not url.startswith("https://"):
        return
    data = ("\n".join(problems) or "ok").encode()[:9000]
    try:
        urllib.request.urlopen(urllib.request.Request(url.rstrip("/") + ("/fail" if problems else ""), data=data,
                                                      headers={"User-Agent": "market-desk-health"}), timeout=10).read()
    except Exception as e:
        print("Healthchecks.io ping failed: %s" % e, flush=True)


def decide(memo, results, now):
    """Returns (memo, messages). A problem counts after two checks in a row; it is reported once, and once when fixed."""
    seen = memo.get("seen", {})
    told = memo.get("told", {})
    bad = {k: t for k, ok, t in results if not ok}
    msgs = []
    for k, t in bad.items():
        seen[k] = seen.get(k, 0) + 1
        if seen[k] >= 2 and k not in told:
            told[k] = now
            msgs.append("Problem: " + t)
    for k in list(seen):
        if k not in bad:
            seen.pop(k)
    for k in list(told):
        if k not in bad:
            told.pop(k)
            txt = next((t for kk, ok, t in results if kk == k), k)
            msgs.append("Fixed: " + txt)
    return {"seen": seen, "told": told, "at": now}, msgs


def save_memo(m):
    os.makedirs(os.path.dirname(MEMO), exist_ok=True)
    tmp = MEMO + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(m, f)
    os.replace(tmp, MEMO)


def wait_gate(env, seconds):
    """True once every required service runs with the same process for two checks 10 s apart and answers."""
    end, last = time.time() + seconds, None
    while time.time() < end:
        r = run_checks(env, gate=True)
        pids = {k: unit_state(UNITS[k]).get("MainPID") for k in ("app", "login", "monitor", "feed", "connector")}
        if all(ok for _, ok, _ in r):
            if last == pids:
                return True, r
            last = pids
        else:
            last = None
        time.sleep(10)
    return False, run_checks(env, gate=True)


def main(a):
    env = dict(os.environ)
    if "--say" in a:
        try:
            return 0 if telegram(env, a[a.index("--say") + 1]) else 1
        except Exception as e:
            print("Telegram message not sent: %s" % e); return 1
    if "--gate" in a:
        secs = int(a[a.index("--wait") + 1]) if "--wait" in a else 90
        ok, r = wait_gate(env, secs)
        for k, good, t in r:
            print("%s %s" % ("ok  " if good else "FAIL", t))
        return 0 if ok else 1
    r = run_checks(env)
    if "--notify" in a:
        now = time.time()
        memo, msgs = decide(read_json(MEMO) or {}, r, now)
        if msgs:
            try:
                telegram(env, "Market Desk server\n" + "\n".join(msgs))
            except Exception as e:
                print("Telegram message not sent: %s" % e, flush=True)
            print("\n".join(msgs), flush=True)
        save_memo(memo)
        hc_ping(env, [t for _, ok, t in r if not ok])
        return 0
    for k, good, t in r:
        print("%s %s" % ("ok  " if good else "FAIL", t))
    return 0 if all(g for _, g, _ in r) else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

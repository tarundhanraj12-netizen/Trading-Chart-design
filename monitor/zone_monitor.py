#!/usr/bin/env python3
"""Market Desk zone monitor (16 Dec 2026): watches the zones Tarun marks "Watch this zone" in Market Desk and
alerts him only when his confirmation rule is met (see zone_engine.py). Runs in the background on the Mac,
next to the live feed, so the chart does not need to be open. Reads only; places no orders, needs no broker access.

Files (each has one writer):
  reads   ~/TradingCharts/monitor/zones.json      written by Market Desk: the watched zones and their settings
          ~/TradingCharts/monitor/weekplan.json   written by Market Desk: this week's plan, for the alert's brief
          ~/TradingCharts/live/live_bars.json     written by the live feed every minute (1m, 5m, 15m candles)
          ~/TradingCharts/forexfactory_calendar_ET.csv   the economic calendar Market Desk already uses
          Watched perps ("HL:...") are not in live_bars.json: perp_bars.py reads their candles from the chart's own sources
  writes  ~/TradingCharts/monitor/state.json      each zone's state, the feed status, last update (Market Desk shows it)
          ~/TradingCharts/monitor/alerts.jsonl    one line per alert, never repeated
          ~/TradingCharts/monitor/monitor.log     every state change
Alerts go to: a Mac notification, Telegram (instant), and a comment on a pull request in Tarun's PRIVATE alerts
repository on GitHub, which wakes Claude in Claude Duet with the alert, the candles, his week plan and the
week's news for that asset. Keys are saved only on this Mac in ~/.sfp-monitor/config.json (readable by you only):
  python3 zone_monitor.py --setup      type the keys once (Telegram bot, optional GitHub)
  python3 zone_monitor.py --setup-claude   type the Claude task's address and token once: an alert then starts Claude at once
  python3 zone_monitor.py --test       send a test alert to every channel
Standard Python only: nothing to install.
"""
import getpass, json, os, re, subprocess, sys, threading, time, urllib.error, urllib.request
from datetime import timedelta

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import zone_engine as E
import perp_bars as PB

HOME = os.path.expanduser("~")
BASE = os.environ.get("SFP_MONITOR_DIR") or os.path.join(HOME, "TradingCharts", "monitor")
LIVE = os.environ.get("SFP_LIVE_BARS") or os.path.join(HOME, "TradingCharts", "live", "live_bars.json")
CAL = os.path.join(HOME, "TradingCharts", "forexfactory_calendar_ET.csv")
CONF_DIR = os.environ.get("SFP_MONITOR_CONF") or os.path.join(HOME, ".sfp-monitor")
CONF = os.path.join(CONF_DIR, "config.json")
ZONES, WEEK = os.path.join(BASE, "zones.json"), os.path.join(BASE, "weekplan.json")
STATE, ALERTS = os.path.join(BASE, "state.json"), os.path.join(BASE, "alerts.jsonl")
EVERY = 5                 # seconds between checks
STALE = 180               # live_bars.json older than this (seconds) = feed down
RETRY = 60                # seconds between retries of a failed channel
TRIES = 20                # attempts per channel before giving up (the alert stays in alerts.jsonl and the app)
NEWS_AHEAD = 30           # minutes before a high-impact event that a watched market's notice goes out
NOTE_FOR = 600            # a notice is dropped when it is this many seconds old: an entry or a news warning is no use late
# Market Desk opens the zone's chart: on this Mac by default; on the cloud server MD_APP_URL is its https address (server kit)
CHART = (os.environ.get("MD_APP_URL") or "http://127.0.0.1:8765/").rstrip("/") + "/#watch="
OPEN_AT = "Open chart" if os.environ.get("MD_APP_URL") else "Open chart on your Mac"
VERSION = "1"


def log(*a):
    print(time.strftime("%Y-%m-%d %H:%M:%S ") + " ".join(str(x) for x in a), flush=True)


def swap(path, text):
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        f.write(text)
    os.replace(tmp, path)


def read_json(path):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return None


def load_conf():
    return read_json(CONF) or {}


# ---------------------------------------------------------------- alert text
def money(v):
    return ("%.5f" % v).rstrip("0").rstrip(".") if abs(v) < 50 else "{:,.2f}".format(v)


def news_line(n):
    if not n: return "unavailable"
    if n["cls"] == "unavailable": return "unavailable (%s)" % n["note"]
    s = "High-impact news" if n["cls"] == "high" else "Normal conditions"
    return s + (" (set by you)" if n["how"] == "manual" else (": " + n["note"]) if n["note"] else "")


def alert_text(a):
    late = "LATE: candle closed %s ET, sent %s ET\n" % (a["close_t"][11:], a.get("sent_at", a["confirmed"])[11:16]) if a["late"] else ""
    return ("MARKET DESK — SETUP CONFIRMED\n" + late +
            "Instrument: %s%s\n" % (a["code"], "" if a["code"] == a["sym"] else " (%s)" % a["sym"]) +
            "Zone: %s (%s to %s)\n" % (a["label"], money(a["lo"]), money(a["hi"])) +
            "Direction: %s\n" % ("Bullish" if a["dir"] == "bull" else "Bearish") +
            "Confirmation: %s candle %s to %s ET, closed %s\n" % (E.CTF_NAME[a["ctf"]], a["start"][11:], a["close_t"][11:], money(a["c"])) +
            "Confirmed at: %s ET\n" % a["close_t"] +
            "Status: Confirmation received\n" +
            "News: %s\n" % news_line(a.get("news")) +
            "Entered the zone: %s ET%s\n" % (a["entry"], ", gapped across it" if a["gap"] else "") +
            "%s: %s%s" % (OPEN_AT, CHART, a["id"]))


def brief_md(a, bars, week, cal_lines):
    """The pull request comment that wakes Claude: the alert, recent candles, the week plan, the week's news."""
    out = ["<!-- market-desk-alert key=%s -->" % a["key"], "### Market Desk alert: %s %s %s" % (a["code"], a["label"], "bullish" if a["dir"] == "bull" else "bearish"),
           "", "```", alert_text(a), "```", "", "**Last %s candles** (New York time, newest last)" % a["ctf"], "",
           "| start | open | high | low | close |", "|---|---|---|---|---|"]
    cs = [c for c in bars.candles(a["code"], a["ctf"]) if c[5] and c[6]][-12:] if bars else []
    out += ["| %s | %s | %s | %s | %s |" % (E.S(c[0])[5:], money(c[1]), money(c[2]), money(c[3]), money(c[4])) for c in cs]
    plan = ((week or {}).get("assets") or {}).get(a["sym"]) or {}
    out += ["", "**Week plan for %s** (week of %s, from Market Desk)" % (a["sym"], (week or {}).get("week", "?"))]
    out += ["- %s: %s" % (k, str(v)[:400].replace("\n", " ")) for k, v in plan.items() if isinstance(v, (str, int, float)) and str(v).strip()] or ["- nothing saved for this asset"]
    out += ["", "**This week's high and medium impact news for %s**" % a["sym"]]
    ev = week_news(PB.news_sym(a["sym"]), cal_lines, E.P(a["close_t"]))
    out += ["- %s %s %s %s (%s)" % e for e in ev] or ["- none in the calendar file" if cal_lines is not None else "- calendar file not readable"]
    out += ["", "_Written by the zone monitor on Tarun's Mac. Read only: no orders._"]
    return "\n".join(out)


def week_news(sym, lines, now):
    if not lines: return []
    sun = (now - timedelta(days=(now.weekday() + 1) % 7)).date()
    days = {str(sun + timedelta(days=i)) for i in range(7)}
    ccys = set(E.OWN.get(sym, "").split()) | {"USD"}
    out = []
    for l in lines:
        c = E.csv_row(l)
        if len(c) >= 5 and c[0] in days and c[3] in ("High", "Medium") and (c[2] in ccys or (sym == "USOIL" and c[2] == "All")):
            out.append((c[0], c[1], c[2], c[4], c[3]))
    return out


# ---------------------------------------------------------------- channels
def post(url, data, headers=None, timeout=15):
    req = urllib.request.Request(url, data=json.dumps(data).encode(), headers=dict({"Content-Type": "application/json"}, **(headers or {})))
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode() or "{}")


def send_mac(a, conf):
    if sys.platform != "darwin": return "skipped (not a Mac)"
    t = "%s %s: %s confirmed" % (a["code"], a["label"], E.CTF_NAME[a["ctf"]])
    b = "%s close %s%s" % ("Bullish" if a["dir"] == "bull" else "Bearish", money(a["c"]), " (late)" if a["late"] else "")
    q = lambda s: s.replace("\\", "\\\\").replace('"', '\\"')
    subprocess.run(["osascript", "-e", 'display notification "%s" with title "Market Desk" subtitle "%s" sound name "Glass"' % (q(b), q(t))],
                   check=True, timeout=10, capture_output=True)
    return "ok"


def send_telegram(a, conf, text=None):
    if not (conf.get("telegram_token") and conf.get("telegram_chat")): return "skipped (not set up)"
    r = post("https://api.telegram.org/bot%s/sendMessage" % conf["telegram_token"],
             {"chat_id": conf["telegram_chat"], "text": text or alert_text(a), "disable_web_page_preview": True})
    if not r.get("ok"): raise RuntimeError(r.get("description") or "Telegram refused")
    return "ok"


def send_github(a, conf, body):
    if not (conf.get("github_token") and conf.get("github_repo") and conf.get("github_pr")): return "skipped (not set up)"
    post("https://api.github.com/repos/%s/issues/%s/comments" % (conf["github_repo"], conf["github_pr"]), {"body": body},
         {"Authorization": "Bearer " + conf["github_token"], "Accept": "application/vnd.github+json", "User-Agent": "market-desk-zone-monitor"})
    return "ok"


FIRE = "https://api.anthropic.com/v1/claude_code/routines/"      # a Claude scheduled task's API trigger (Fire URL)


def fire_ok(url):
    return bool(re.match(re.escape(FIRE) + r"trig_[A-Za-z0-9]+/fire$", str(url or "")))


def send_claude(a, conf, body):
    """Starts Tarun's "Market Desk zone alert" task on Claude with the alert in it; without one, the GitHub comment as before."""
    if not (conf.get("claude_token") and fire_ok(conf.get("claude_url"))): return send_github(a, conf, body)
    r = post(conf["claude_url"], {"text": body}, {"Authorization": "Bearer " + conf["claude_token"], "anthropic-version": "2023-06-01",
                                                  "anthropic-beta": "experimental-cc-routine-2026-04-01"}, timeout=30)
    return "ok " + str(r.get("claude_code_session_url") or "")


def deliver(a, conf, bars, week, cal_lines, nowts=None, saved=lambda: None):
    """Try every channel that has not worked yet; saved() is called after each one, so a restart never
    sends a channel twice. Returns True when nothing is left to try."""
    nowts = nowts or time.time()
    a.setdefault("sent", {})
    a.setdefault("sent_at", E.S(E.ny(nowts)))
    left = False
    for name, fn in (("mac", lambda: send_mac(a, conf)), ("telegram", lambda: send_telegram(a, conf)),
                     ("claude", lambda: send_claude(a, conf, brief_md(a, bars, week, cal_lines)))):
        s = a["sent"].get(name) or {}
        if s.get("ok") or s.get("tries", 0) >= TRIES: continue
        if s.get("tries") and nowts - s.get("at", 0) < RETRY:
            left = True; continue
        try:
            a["sent"][name] = {"ok": True, "res": fn(), "at": nowts, "tries": s.get("tries", 0) + 1}
        except Exception as e:      # network down, bad key: retried, never blocks the other channels
            a["sent"][name] = {"ok": False, "err": str(e)[:200], "at": nowts, "tries": s.get("tries", 0) + 1}
            log("alert %s: %s failed (try %d): %s" % (a["key"], name, a["sent"][name]["tries"], e))
            left = left or a["sent"][name]["tries"] < TRIES
        saved()
    return not left


# ---------------------------------------------------------------- notices: price entered a zone, news is near (24 Dec 2026)
def entry_note(z, st, now):
    """Price has just reached a watched zone. Not a confirmation; that alert comes by itself."""
    mins = E.CTF[z["ctf"]]
    start = now.replace(minute=now.minute // mins * mins if mins < 60 else 0, second=0, microsecond=0)
    return {"key": "entry:%s:%d:%d" % (z["id"], z["rev"], z["cycle"]), "title": "%s entered %s" % (z["code"], z["label"]),
            "line": "%s zone %s to %s, not confirmed yet" % ("Bullish" if z["dir"] == "bull" else "Bearish", money(z["lo"]), money(z["hi"])),
            "text": "MARKET DESK \u2014 PRICE ENTERED YOUR ZONE (not confirmed)\nInstrument: %s%s\nZone: %s (%s to %s)\nDirection: %s\nEntered: %s ET%s\n"
                    "Confirmation needed: a %s candle closing %s; the running one closes at %s ET\nNews: %s\n%s: %s%s" % (
                        z["code"], "" if z["code"] == z["sym"] else " (%s)" % z["sym"], z["label"], money(z["lo"]), money(z["hi"]),
                        "Bullish" if z["dir"] == "bull" else "Bearish", st["entry"], ", gapped across it" if st.get("gap") else "",
                        E.CTF_NAME[z["ctf"]], "above its open" if z["dir"] == "bull" else "below its open",
                        E.S(start + timedelta(minutes=mins))[11:], news_line(st.get("news")), OPEN_AT, CHART, z["id"])}


def news_notes(active, cal, now):
    """One notice per time of day for the high-impact events that start within NEWS_AHEAD minutes, with the watched markets they concern."""
    at = {}
    for z in active:
        for e in E.news_class(dict(z, news="auto", sym=PB.news_sym(z["sym"])), cal, now)["events"]:
            if not re.match(r"\d\d:\d\d$", e["time"]): continue
            left = (E.P("%s %s" % (e["date"], e["time"])) - now).total_seconds() / 60
            if 0 < left <= NEWS_AHEAD:
                x = at.setdefault("%s %s" % (e["date"], e["time"]), ([], []))
                for v, k in ((x[0], "%s %s" % (e["ccy"], e["event"])), (x[1], z["code"])):
                    if k not in v: v.append(k)
    return [{"key": "news:" + t, "title": "High-impact news at %s ET" % t[11:], "line": "%s (you watch %s)" % (", ".join(ev), ", ".join(ms)),
             "text": "MARKET DESK \u2014 HIGH-IMPACT NEWS SOON\nTime: %s ET\nEvents: %s\nYour watched markets it concerns: %s" % (t, "; ".join(ev), ", ".join(ms))}
            for t, (ev, ms) in sorted(at.items())]


def send_note(name, n, conf):
    if name == "telegram": return send_telegram(None, conf, n["text"])
    if name == "claude": return send_claude(None, conf, n["text"])
    if sys.platform != "darwin": return "skipped (not a Mac)"
    q = lambda s: s.replace("\\", "\\\\").replace('"', '\\"')
    subprocess.run(["osascript", "-e", 'display notification "%s" with title "Market Desk" subtitle "%s"' % (q(n["line"]), q(n["title"]))],
                   check=True, timeout=10, capture_output=True)
    return "ok"


# ---------------------------------------------------------------- the loop
class Monitor:
    def __init__(self):
        os.makedirs(BASE, exist_ok=True)
        st = read_json(STATE) or {}
        self.st = st.get("zones") or {}
        self.noted = dict(st.get("notices") or {})      # notices already made: key -> UTC seconds
        self.notes, self.nlock, self.bg = [], threading.Lock(), False
        self.keys = set()
        try:
            with open(ALERTS, encoding="utf-8") as f:
                for l in f:
                    try: self.keys.add(json.loads(l)["key"])
                    except (ValueError, KeyError): pass
        except OSError:
            pass
        self.cal, self.cal_at, self.warned, self.last_feed = None, 0, set(), None
        self.perps = PB.PerpFeed()
        log("Zone monitor %s started: %d zone states loaded, %d alerts on file." % (VERSION, len(self.st), len(self.keys)))

    def note(self, n, nowts):
        """Queue a notice once; its key is saved before it is sent, so a restart never repeats it."""
        if n["key"] in self.noted: return
        self.noted = {k: t for k, t in self.noted.items() if nowts - t < 30 * 86400}
        self.noted[n["key"]] = nowts
        with self.nlock: self.notes.append(dict(n, at=nowts, left=["mac", "telegram", "claude"], tried=0))
        log("notice: %s: %s" % (n["title"], n["line"]))

    def send_notes(self, conf, nowts):
        """Runs beside the checks (see run), so a slow or unreachable service never holds up the zones."""
        with self.nlock: todo = list(self.notes)
        for n in todo:
            if n["tried"] and nowts - n["tried"] < RETRY: continue
            n["tried"] = nowts
            for name in list(n["left"]):
                try:
                    send_note(name, n, conf); n["left"].remove(name)
                except Exception as e:
                    log("notice %s: %s failed: %s" % (n["key"], name, e))
        with self.nlock: self.notes = [n for n in self.notes if n["left"] and nowts - n["at"] < NOTE_FOR]

    def _notes_loop(self):
        while True:
            try: self.send_notes(load_conf(), time.time())
            except Exception as e: log("Notices: check failed:", repr(e))
            time.sleep(1)

    def done(self, z):
        st = self.st.get(z["id"])
        return bool(st) and st.get("rev") == z["rev"] and st.get("cycle") == z["cycle"] and st.get("state") in (E.SENT, E.INVALIDATED, E.EXPIRED)

    def calendar(self, path):
        if time.time() - self.cal_at > 300:
            self.cal_at = time.time()
            try:
                with open(os.path.expanduser(path), encoding="utf-8") as f:
                    self.cal = [l for l in f.read().splitlines()[1:] if len(l) > 11]
            except OSError:
                self.cal = None
        return self.cal

    def tick(self, nowts=None):
        nowts = nowts or time.time()
        now = E.ny(nowts)
        zdoc = read_json(ZONES) or {}
        zones, warn = E.load_zones(zdoc)
        for w in warn:
            if w not in self.warned: self.warned.add(w); log(w)
        bdoc = read_json(LIVE)
        if not (isinstance(bdoc, dict) and isinstance(bdoc.get("_utc"), (int, float)) and bdoc["_utc"]): bdoc = None      # damaged: as if missing
        bars = E.Bars(bdoc)
        age = nowts - bdoc["_utc"] / 1000.0 if bdoc else None
        feed_ok = age is not None and age < STALE
        feed_why = "" if feed_ok else ("live feed file missing or unreadable" if age is None else "live feed stale: last update %d min ago" % (age // 60))
        if feed_ok != self.last_feed:
            log("Market data: " + ("ok" if feed_ok else feed_why)); self.last_feed = feed_ok
        cal = self.calendar(zdoc.get("_cal") or CAL)
        week = read_json(WEEK)
        conf = load_conf()
        for zid in list(self.st):
            if zid not in zones:
                log("zone %s (%s %s) no longer watched: removed" % (zid, self.st[zid].get("code", ""), self.st[zid].get("label", "")))
                del self.st[zid]
        need = {}
        for zid, z in zones.items():         # perps with a zone still being watched, and the timeframes they need
            z["code"] = PB.ctrader_code(z["sym"], bars, now) or z["code"]      # the gold perp charts from gold's own candles
            if PB.is_perp(z["code"]) and z["on"] and not z["inv"] and not self.done(z):
                need.setdefault(z["code"], {"m1"}).add("m5" if z["ctf"] == "5m" else "m15")
        self.perps.want(need)
        ctrader = (bars, feed_ok, feed_why)
        for zid, z in zones.items():
            bars, ok, why = ctrader
            if z["code"] in need:
                bars, ok, why = self.perps.get(z["code"], nowts, STALE)
                if ok is None: continue      # first load, a few seconds: the zone keeps the state it has
                bars = bars or E.Bars(None)
            st, steps = E.step(z, self.st.get(zid), bars, now, E.news_class(dict(z, sym=PB.news_sym(z["sym"])), cal, now), ok, why)
            st["code"], st["label"], st["sym"] = z["code"], z["label"], z["sym"]
            for frm, to, why in steps:
                log("zone %s (%s %s): %s%s -> %s: %s" % (zid, z["code"], z["label"], frm or "", "" if frm else "start", to, why))
            a = st.get("alert")
            if st["state"] == E.CONFIRMED and a:
                if a["key"] in self.keys and not a.get("logged"):
                    # this cycle already alerted (its state was lost): never alert twice
                    a["logged"] = True
                    E._go(st, now, E.SENT, "duplicate alert held back: this cycle already alerted", [])
                    log("zone %s (%s %s): duplicate alert %s held back" % (zid, z["code"], z["label"], a["key"]))
                    self.st[zid] = st
                    continue
                if a["key"] not in self.keys:
                    with open(ALERTS, "a", encoding="utf-8") as f:
                        f.write(json.dumps({k: v for k, v in a.items() if k != "sent"}, separators=(",", ":")) + "\n")
                    self.keys.add(a["key"]); a["logged"] = True
                self.st[zid] = st
                saved = lambda: self.save(feed_ok, feed_why, age, cal, nowts)
                saved()        # recorded before sending: a restart only tries the channels not yet sent
                if deliver(a, conf, bars, week, cal, nowts, saved):
                    E._go(st, now, E.SENT, "alert sent (%s)" % ", ".join("%s %s" % (k, "ok" if v.get("ok") else "failed")
                                                                      for k, v in a["sent"].items()), [])
                    log("zone %s (%s %s): %s -> %s" % (zid, z["code"], z["label"], E.CONFIRMED, E.SENT))
            self.st[zid] = st
            if any(s[1] == E.ENTERED for s in steps) and st["state"] in (E.ENTERED, E.WAITING) and (now - E.P(st["entry"])).total_seconds() < NOTE_FOR:
                self.note(entry_note(z, st, now), nowts)
        active = [z for zid, z in zones.items() if z["on"] and not z["inv"] and (self.st.get(zid) or {}).get("state") in (E.WATCHING, E.ENTERED, E.WAITING)]
        for n in news_notes(active, cal, now): self.note(n, nowts)
        self.save(feed_ok, feed_why, age, cal, nowts)
        if not self.bg: self.send_notes(conf, nowts)

    def save(self, feed_ok, feed_why, age, cal, nowts):
        doc = {"_v": 1, "_utc": int(nowts * 1000), "_t": E.S(E.ny(nowts)), "monitor": VERSION,
               "feed": {"ok": feed_ok, "why": feed_why, "age": None if age is None else int(age)},
               "calendar": {"ok": cal is not None}, "zones": self.st, "notices": self.noted}
        swap(STATE, json.dumps(doc, separators=(",", ":"), default=str) + "\n")

    def run(self):
        self.perps.start()
        self.bg = True
        threading.Thread(target=self._notes_loop, daemon=True, name="notices").start()
        while True:
            try:
                self.tick()
            except Exception as e:       # one bad file must not stop the monitor
                log("Check failed:", repr(e))
            time.sleep(EVERY)


# ---------------------------------------------------------------- setup and test
def setup():
    print("\nMarket Desk zone monitor: alert setup")
    print("Keys are saved only on this Mac, in %s (readable by you only). Press Return to keep a saved value.\n" % CONF)
    c = load_conf()

    def ask(key, label, secret=False):
        v = (getpass.getpass if secret else input)("%s%s: " % (label, " (saved)" if c.get(key) else "")).strip()
        if v: c[key] = v

    print("1) Telegram. In Telegram, message @BotFather, send /newbot, and paste the token it gives you.")
    ask("telegram_token", "Telegram bot token", True)
    if c.get("telegram_token") and not c.get("telegram_chat"):
        input("Now open your new bot in Telegram, press Start, send it any message, then press Return here.")
        try:
            with urllib.request.urlopen("https://api.telegram.org/bot%s/getUpdates" % c["telegram_token"], timeout=15) as r:
                ups = json.loads(r.read().decode()).get("result") or []
            chats = [u["message"]["chat"]["id"] for u in ups if u.get("message")]
            if chats: c["telegram_chat"] = str(chats[-1]); print("Found your chat.")
            else: print("No message found yet. Run the setup again after messaging the bot.")
        except Exception as e:
            print("Could not reach Telegram:", e)
    print("\n2) Claude in Claude Duet (optional). Needs a PRIVATE GitHub repository with one open pull request,")
    print("   and a fine-grained token for that repository only, with Pull requests: Read and write.")
    ask("github_repo", "Repository (owner/name), or Return to skip")
    if c.get("github_repo"):
        ask("github_pr", "Pull request number")
        ask("github_token", "GitHub token", True)
        try:
            req = urllib.request.Request("https://api.github.com/repos/" + c["github_repo"],
                                         headers={"Authorization": "Bearer " + c.get("github_token", ""), "User-Agent": "market-desk-zone-monitor"})
            with urllib.request.urlopen(req, timeout=15) as r:
                if not json.loads(r.read().decode()).get("private"):
                    print("That repository is PUBLIC, so your alerts and week plan would be public. Not saved.")
                    for k in ("github_repo", "github_pr", "github_token"): c.pop(k, None)
        except Exception as e:
            print("Could not check the repository (%s). Saved anyway; run --test to try it." % e)
    os.makedirs(CONF_DIR, exist_ok=True)
    os.chmod(CONF_DIR, 0o700)
    swap(CONF, json.dumps(c, indent=1))
    os.chmod(CONF, 0o600)
    print("\nSaved.")
    test()


def setup_claude():
    print("\nMarket Desk: start Claude the moment a zone confirms")
    print("Saved only on this Mac, in %s (readable by you only).\n" % CONF)
    url = input("Fire URL from the Claude task: ").strip()
    if not fire_ok(url): sys.exit("That isn't a Claude task's Fire URL (it ends in /fire). Nothing was changed.")
    tok = getpass.getpass("Token (stays hidden while you paste it): ").strip()
    if not re.match(r"sk-ant-[A-Za-z0-9_-]{20,}$", tok): sys.exit("That doesn't look like the task's token. Nothing was changed.")
    c = dict(load_conf(), claude_url=url, claude_token=tok)
    try:
        r = send_claude(None, c, "This is a test from the Market Desk zone monitor, not a real alert.")
    except urllib.error.HTTPError as e:
        sys.exit("Claude refused it (HTTP %d%s). Nothing was changed." % (e.code, ": wrong address or token" if e.code in (401, 403, 404) else ""))
    except Exception as e:
        sys.exit("Couldn't reach Claude (%s). Nothing was changed." % e)
    os.makedirs(CONF_DIR, exist_ok=True)
    os.chmod(CONF_DIR, 0o700)
    fd = os.open(CONF + ".tmp", os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w", encoding="utf-8") as f: json.dump(c, f, indent=1)
    os.replace(CONF + ".tmp", CONF)
    print("\nIt works: Claude started a test run.\n%s" % r[3:])


def test():
    conf = load_conf()
    now = E.ny(time.time())
    a = {"key": "test:%d" % time.time(), "id": "test", "sym": "US100", "code": "NQ", "label": "Test zone (not a real alert)", "dir": "bull",
         "ctf": "1h", "tf": "15m", "hi": 21010.0, "lo": 20990.0, "start": E.S(now - timedelta(hours=1)), "close_t": E.S(now), "o": 21000.0,
         "h": 21020.0, "l": 20995.0, "c": 21012.5, "entry": E.S(now - timedelta(minutes=50)), "gap": False,
         "news": {"cls": "normal", "how": "manual", "events": [], "note": "set by you"}, "late": False, "confirmed": E.S(now)}
    for name, fn in (("Mac notification", lambda: send_mac(a, conf)), ("Telegram", lambda: send_telegram(a, conf)),
                     ("Claude", lambda: send_claude(a, conf, "Test from the Market Desk zone monitor. Not a real alert."))):
        try: print("%s: %s" % (name, fn()))
        except Exception as e: print("%s: failed: %s" % (name, e))


if __name__ == "__main__":
    if "--setup-claude" in sys.argv: setup_claude()
    elif "--setup" in sys.argv: setup()
    elif "--test" in sys.argv: test()
    else: Monitor().run()

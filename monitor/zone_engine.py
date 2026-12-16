"""Market Desk zone monitor: the engine (pure logic: no files, no network, no clock of its own).

Times are New York wall-clock datetimes, as in live_bars.json ("YYYY-MM-DD HH:MM").
Tarun's rules (spec section 4) and the defaults agreed on 16 Dec 2026 (DECISIONS T-26):
  - a zone is entered when a candle's range, counted from the previous candle's close, reaches the zone
    (so a gap across the zone counts as entry, and the alert says it gapped);
  - from the confirmation-timeframe candle that holds the entry on, every COMPLETED candle whose range
    touches the zone is checked: bullish zone = close > open, bearish zone = close < open (a doji is neither);
  - the first favourable close confirms; candles that miss the zone are skipped; nothing else is checked
    (no FVG, displacement, volume, RSI, sweeps);
  - 1H candles are built from the four 15m candles of the New York hour (as the app does); an hour with a
    missing 15m candle is never used;
  - the confirmation timeframe is the zone's own setting; the engine never changes it;
  - invalidation is only Tarun's click; expiry at the zone's time (default: Friday 17:00 ET of the week it
    was drawn, or never); moving a zone's edges, direction or timeframe restarts its cycle at WATCHING_ZONE;
  - one alert per cycle; a new cycle needs his reset or a new zone.
"""
from datetime import datetime, timedelta, timezone

WATCHING, ENTERED, WAITING = "WATCHING_ZONE", "PRICE_ENTERED_ZONE", "WAITING_FOR_CONFIRMATION"
CONFIRMED, SENT = "CONFIRMATION_RECEIVED", "ALERT_SENT"
INVALIDATED, EXPIRED, PAUSED, UNAVAILABLE = "INVALIDATED", "EXPIRED", "PAUSED", "MONITORING_UNAVAILABLE"
DONE = (CONFIRMED, SENT, INVALIDATED, EXPIRED)

CODE = {"US100": "NQ", "US500": "ES", "US30": "YM", "XAUUSD": "GC", "USOIL": "CL"}   # same as live_feed.py
OWN = {"EURUSD": "EUR", "GBPUSD": "GBP", "AUDUSD": "AUD", "NZDUSD": "NZD", "USDCHF": "CHF", "USDJPY": "JPY",
       "USDCAD": "CAD", "EURJPY": "EUR JPY", "GBPJPY": "GBP JPY", "EURGBP": "EUR GBP", "AUDJPY": "AUD JPY"}  # app's EC_OWN
CTF = {"1h": 60, "15m": 15, "5m": 5}
CTF_NAME = {"1h": "1-hour", "15m": "15-minute", "5m": "5-minute"}
FMT = "%Y-%m-%d %H:%M"
SETTLE = timedelta(seconds=30)      # a candle is final once the bars file was written this long after its end
LATE = timedelta(minutes=5)         # alerts sent later than this after the candle closed are marked late
HIST = 40                           # transitions kept per zone in state.json (all of them go to monitor.log)


def P(s):
    return datetime.strptime(str(s)[:16], FMT)


def S(d):
    return d.strftime(FMT) if d else None


# ---------------------------------------------------------------- New York time (same rule as live_feed.py)
def _nth_sunday(y, m, n):
    d = datetime(y, m, 1)
    d += timedelta(days=(6 - d.weekday()) % 7)
    return d + timedelta(weeks=n - 1)


def ny(ts):
    """UTC seconds -> New York wall-clock datetime (US DST: 2nd Sunday Mar 07:00 UTC .. 1st Sunday Nov 06:00 UTC)."""
    u = datetime.fromtimestamp(ts, timezone.utc).replace(tzinfo=None)
    start = _nth_sunday(u.year, 3, 2) + timedelta(hours=7)
    end = _nth_sunday(u.year, 11, 1) + timedelta(hours=6)
    return u - timedelta(hours=4 if start <= u < end else 5)


def friday_close(d):
    """Friday 17:00 ET that ends the trading week holding d (Sunday 17:00 .. Friday 17:00)."""
    f = (d + timedelta(days=(4 - d.weekday()) % 7)).replace(hour=17, minute=0, second=0, microsecond=0)
    return f if d < f else f + timedelta(days=7)


# ---------------------------------------------------------------- zones (written by Market Desk)
def norm_zone(z):
    """A zone from zones.json -> clean dict, or (None, reason)."""
    try:
        hi, lo = float(z["hi"]), float(z["lo"])
        if hi < lo: hi, lo = lo, hi
        d = str(z.get("dir", "")).lower()
        d = "bull" if d in ("bull", "bullish", "long", "buy") else "bear" if d in ("bear", "bearish", "short", "sell") else None
        if not d: return None, "no direction"
        ctf = str(z.get("ctf", "1h")).lower()
        if ctf not in CTF: return None, "confirmation timeframe %r is not 1h, 15m or 5m" % ctf
        created = P(z["created"]) if z.get("created") else None
        exp = z.get("exp")
        exp = (friday_close(created) if created else None) if exp in (None, "") else None if exp == "never" else P(exp)
        sym = str(z["sym"])
        news = str(z.get("news", "auto")).lower()
        return {"id": str(z["id"]), "did": str(z.get("did") or ""), "sym": sym, "code": z.get("code") or CODE.get(sym, sym),
                "hi": hi, "lo": lo, "dir": d, "ctf": ctf, "tf": z.get("tf") or "", "label": str(z.get("label") or "Zone"),
                "created": created, "exp": exp, "on": z.get("on", True) is not False, "inv": bool(z.get("inv")),
                "rev": int(z.get("rev") or 0), "cycle": int(z.get("cycle") or 0),
                "news": news if news in ("auto", "high", "normal") else "auto"}, None
    except (KeyError, TypeError, ValueError) as e:
        return None, "unreadable (%s)" % e


def load_zones(doc):
    """zones.json -> ({id: zone}, [warnings]). One record per drawing: a second record for the same drawing is ignored."""
    out, warn, by_draw = {}, [], {}
    for z in (doc or {}).get("zones") or []:
        n, why = norm_zone(z)
        if not n:
            warn.append("zone %s skipped: %s" % (z.get("id") if isinstance(z, dict) else "?", why)); continue
        if n["id"] in out:
            warn.append("zone %s listed twice: second copy ignored" % n["id"]); continue
        if n["did"] and n["did"] in by_draw:
            warn.append("zone %s watches the same drawing as zone %s: ignored" % (n["id"], by_draw[n["did"]])); continue
        if n["did"]: by_draw[n["did"]] = n["id"]
        out[n["id"]] = n
    return out, warn


# ---------------------------------------------------------------- candles (live_bars.json)
class Bars:
    """One live_bars.json snapshot. asof = New York time the file was written (from its _utc)."""

    def __init__(self, doc):
        self.asof = ny(doc["_utc"] / 1000.0) if doc and doc.get("_utc") else None
        self.doc = doc or {}
        self.memo = {}

    def rows(self, code, key):
        if (code, key) in self.memo: return self.memo[code, key]
        out = self.memo[code, key] = []
        for r in ((self.doc.get(code) or {}).get(key) or []):
            try:
                out.append((P(r[0]), float(r[1]), float(r[2]), float(r[3]), float(r[4])))
            except (TypeError, ValueError, IndexError):
                pass
        out.sort(key=lambda r: r[0])
        return out

    def has(self, code):
        return bool(self.doc.get(code))

    def candles(self, code, ctf):
        """[(start, o, h, l, c, complete, ok)] for the confirmation timeframe.
        ok False = the candle can never be trusted (1H hour with a missing 15m candle)."""
        if ctf == "1h":
            return self._hours(code)
        step = timedelta(minutes=CTF[ctf])
        rs = self.rows(code, "m" + ctf[:-1])
        return [(r[0], r[1], r[2], r[3], r[4], self._done(rs, i, step), True) for i, r in enumerate(rs)]

    def _done(self, rs, i, step):
        return i < len(rs) - 1 or (self.asof is not None and self.asof >= rs[i][0] + step + SETTLE)

    def _hours(self, code):
        rs, step = self.rows(code, "m15"), timedelta(minutes=15)
        hours = {}
        for i, r in enumerate(rs):
            hours.setdefault(r[0].replace(minute=0), []).append((r, self._done(rs, i, step)))
        out = []
        for h in sorted(hours):
            q = hours[h]
            full = sorted(x[0][0].minute for x in q) == [0, 15, 30, 45]
            last_done = q[-1][1] and q[-1][0][0].minute == 45
            over = self.asof is not None and self.asof >= h + timedelta(hours=1) + SETTLE
            rr = [x[0] for x in q]
            out.append((h, rr[0][1], max(x[2] for x in rr), min(x[3] for x in rr), rr[-1][4],
                        (full and last_done) or over, full))
        return out


def touches(z, h, l, prev_c):
    """Range of the candle, counted from the previous close (covers gaps), reaches [lo, hi]."""
    lo_, hi_ = (min(l, prev_c), max(h, prev_c)) if prev_c is not None else (l, h)
    return lo_ <= z["hi"] and hi_ >= z["lo"]


def favourable(z, o, c):
    return c > o if z["dir"] == "bull" else c < o


# ---------------------------------------------------------------- news (forexfactory_calendar_ET.csv)
def csv_row(line):
    c, q, f = [], False, ""
    for ch in line:
        if ch == '"': q = not q
        elif ch == "," and not q: c.append(f); f = ""
        else: f += ch
    c.append(f)
    return c


def trading_day(now):
    """The trading day holding now: 17:00 ET starts the next day."""
    return (now + timedelta(hours=7)).date()


def news_class(z, lines, now):
    """{'cls': 'high' | 'normal' | 'unavailable', 'how': 'auto' | 'manual', 'events': [...], 'note': str}
    Auto: a High-impact calendar event today (trading day) in one of the asset's currencies (USD + its own;
    USOIL also 'All' and Crude Oil Inventories). Manual override: the zone's news setting."""
    if z["news"] in ("high", "normal"):
        return {"cls": z["news"], "how": "manual", "events": [], "note": "set by you"}
    if lines is None:
        return {"cls": "unavailable", "how": "auto", "events": [], "note": "calendar file not readable"}
    day = str(trading_day(now))
    ccys = set(OWN.get(z["sym"], "").split()) | {"USD"}
    oil = z["sym"] == "USOIL"
    latest, ev = "", []
    for l in lines:
        c = csv_row(l)
        if len(c) < 5: continue
        latest = max(latest, c[0])
        if c[0] != day or c[3] != "High": continue
        if c[2] in ccys or (oil and (c[2] == "All" or "crude oil inventories" in c[4].lower())):
            ev.append({"date": c[0], "time": c[1], "ccy": c[2], "event": c[4]})
    if latest < day:
        return {"cls": "unavailable", "how": "auto", "events": [], "note": "calendar file does not cover %s" % day}
    return {"cls": "high" if ev else "normal", "how": "auto", "events": ev,
            "note": ", ".join("%s %s %s" % (e["ccy"], e["event"], e["time"]) for e in ev)}


# ---------------------------------------------------------------- the state machine
def new_state(z, now, why):
    return {"state": WATCHING, "status": WATCHING, "rev": z["rev"], "cycle": z["cycle"], "since": S(now.replace(second=0, microsecond=0)),
            "entry": None, "gap": False, "last1": None, "lastc": None, "n": 0, "outside": False, "alert": None,
            "detail": "waiting for price to reach the zone", "skipped": [], "hist": [[S(now), None, WATCHING, why]]}


def _go(st, now, to, why, log):
    frm = st.get("status")
    st["state"] = to if to != UNAVAILABLE else st["state"]
    st["status"] = to
    st["hist"] = (st.get("hist") or [])[-(HIST - 1):] + [[S(now), frm, to, why]]
    log.append((frm, to, why))


def step(z, st, bars, now, news, feed_ok=True, feed_why=""):
    """Advance one zone. z = normalised zone, st = its saved state (or None), bars = Bars, now = New York time
    of this check, news = news_class() result, feed_ok False = the bars file is missing or stale.
    Returns (state, log) where log is [(from, to, why)] for monitor.log."""
    log = []
    if st is None:
        st = new_state(z, now, "watch started")
        log.append((None, WATCHING, "watch started"))
    elif st.get("rev") != z["rev"] or st.get("cycle") != z["cycle"]:
        why = "zone edited: new cycle" if st.get("rev") != z["rev"] else "reset: new cycle"
        hist = st.get("hist") or []
        st = new_state(z, now, why)
        st["hist"] = hist[-(HIST - 1):] + st["hist"]
        log.append((None, WATCHING, why))
    st["news"] = news
    st["exp"] = S(z["exp"])
    if z["inv"]:
        if st["status"] != INVALIDATED:
            _go(st, now, INVALIDATED, "invalidated by you", log); st["detail"] = "invalidated by you"
        return st, log
    if st["state"] in DONE:
        return st, log
    if not z["on"]:
        if st["status"] != PAUSED:
            _go(st, now, PAUSED, "paused by you", log); st["detail"] = "paused: no candles are checked"
        return st, log
    if st["status"] == PAUSED:
        hist = st["hist"]
        st = new_state(z, now, "resumed: new cycle")
        st["hist"] = hist[-(HIST - 1):] + st["hist"]
        st["news"], st["exp"] = news, S(z["exp"])
        log.append((PAUSED, WATCHING, "resumed: new cycle"))

    if feed_ok and bars.has(z["code"]):
        if st["status"] == UNAVAILABLE:
            _go(st, now, st["state"], "market data back", log)
            st["detail"] = "market data back"
        _scan(z, st, bars, now, log)
    elif st["status"] != UNAVAILABLE and st["state"] not in DONE:
        _go(st, now, UNAVAILABLE, feed_why or "no market data for %s" % z["code"], log)
        st["detail"] = feed_why or "no market data for %s" % z["code"]

    if st["state"] not in DONE and z["exp"] and now >= z["exp"]:
        _go(st, now, EXPIRED, "expired %s ET" % S(z["exp"]), log); st["detail"] = "expired %s ET" % S(z["exp"])
    return st, log


def _scan(z, st, bars, now, log):
    if st["state"] == WATCHING:
        _entry(z, st, bars, now, log)
    if st["state"] in (ENTERED, WAITING):
        _confirm(z, st, bars, now, log)


def _entry(z, st, bars, now, log):
    rs = bars.rows(z["code"], "m1") or bars.rows(z["code"], "m5")
    since = P(st["since"])
    last = P(st["last1"]) if st.get("last1") else None
    stp = timedelta(minutes=1 if bars.rows(z["code"], "m1") else 5)
    for i, r in enumerate(rs):
        t, o, h, l, c = r
        if t < since or (last and t <= last): continue
        if z["exp"] and t >= z["exp"]: break
        prev = rs[i - 1][4] if i > 0 else None
        if touches(z, h, l, prev):
            gap = not touches(z, h, l, None)
            st["entry"], st["gap"] = S(t), gap
            st["detail"] = "price reached the zone at %s ET%s" % (S(t)[11:], " (gapped across it)" if gap else "")
            _go(st, now, ENTERED, "price entered the zone (%s candle %s ET%s)" % ("1m" if stp.seconds == 60 else "5m", S(t), ", gap" if gap else ""), log)
            return
        if bars._done(rs, i, stp):
            st["last1"] = S(t)


def _confirm(z, st, bars, now, log):
    mins = CTF[z["ctf"]]
    e = P(st["entry"])
    first = e.replace(minute=(e.minute // mins) * mins) if mins < 60 else e.replace(minute=0)
    lastc = P(st["lastc"]) if st.get("lastc") else None
    cs = bars.candles(z["code"], z["ctf"])
    if cs and lastc and cs[0][0] > lastc + timedelta(minutes=mins) and "gap" not in st.get("warned", ""):
        st["warned"] = "gap"
        log.append((st["status"], st["status"], "candles after %s ET are no longer in the data: they were not checked" % S(lastc)))
    prev_c = None
    for i, (t, o, h, l, c, done, ok) in enumerate(cs):
        if t < first or (lastc and t <= lastc):
            prev_c = c; continue
        if not done: break
        end = t + timedelta(minutes=mins)
        if z["exp"] and end > z["exp"]: break
        if not ok:
            if S(t) not in st["skipped"]:
                st["skipped"] = (st["skipped"] + [S(t)])[-20:]
                log.append((st["status"], st["status"], "1H candle %s ET has a missing 15m candle: not used" % S(t)))
            st["lastc"] = S(t); prev_c = None; continue
        holds_entry = t == first
        if holds_entry or touches(z, h, l, prev_c if i > 0 and cs[i - 1][0] + timedelta(minutes=mins) == t else None):
            st["n"] += 1
            st["outside"] = False
            if favourable(z, o, c):
                st["lastc"] = S(t)
                st["alert"] = {"key": "%s:%d:%d" % (z["id"], z["rev"], z["cycle"]), "id": z["id"], "sym": z["sym"], "code": z["code"],
                               "label": z["label"], "dir": z["dir"], "ctf": z["ctf"], "tf": z["tf"], "hi": z["hi"], "lo": z["lo"],
                               "start": S(t), "close_t": S(end), "o": o, "h": h, "l": l, "c": c, "entry": st["entry"], "gap": st["gap"],
                               "news": st.get("news"), "late": now - end > LATE, "confirmed": S(now), "n": st["n"], "sent": {}}
                st["detail"] = "%s candle %s ET closed %s at %s" % (CTF_NAME[z["ctf"]], S(t)[11:], "bullish" if z["dir"] == "bull" else "bearish", c)
                _go(st, now, CONFIRMED, "%s candle %s ET closed %s (o %s c %s)" % (z["ctf"], S(t), "bullish" if z["dir"] == "bull" else "bearish", o, c), log)
                return
            st["lastc"] = S(t)
            st["detail"] = "%d candle%s checked, last closed against the zone" % (st["n"], "" if st["n"] == 1 else "s")
            if st["status"] != WAITING:
                _go(st, now, WAITING, "%s candle %s ET closed against the zone (o %s c %s)" % (z["ctf"], S(t), o, c), log)
            else:
                log.append((WAITING, WAITING, "%s candle %s ET closed against the zone (o %s c %s)" % (z["ctf"], S(t), o, c)))
        else:
            st["lastc"] = S(t)
            st["outside"] = True
            st["detail"] = "price outside the zone; %d candle%s checked" % (st["n"], "" if st["n"] == 1 else "s")
            if st["status"] != WAITING:
                _go(st, now, WAITING, "%s candle %s ET did not touch the zone" % (z["ctf"], S(t)), log)
        prev_c = c

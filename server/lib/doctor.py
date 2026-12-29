#!/usr/bin/env python3
"""mdesk doctor (server kit, 24 Dec 2026): can this server reach everything Market Desk uses, and do its two names point here?
Reads nothing private and sends no keys: plain connections and public pages only. Standard Python only."""
import datetime, json, os, socket, ssl, sys, urllib.error, urllib.request

# Nasdaq never answers "/" from a server, so ask exactly what the app asks (cal_http and CAL_NQ in mac-app/server.py; a test keeps them equal)
NASDAQ_PATH = "/api/calendar/earnings?date=%s"
NASDAQ_HEADERS = {"User-Agent": "Mozilla/5.0 (Macintosh) MarketDesk/1.0", "Accept": "application/json"}

CHECKS = [   # (what it's for, host, port, https path or None for a plain TLS connection)
    ("cTrader live prices (live account)", "live.ctraderapi.com", 5036, None),
    ("cTrader live prices (demo account)", "demo.ctraderapi.com", 5036, None),
    ("Perps: Hyperliquid", "api.hyperliquid.xyz", 443, "/info"),
    ("Perps: Binance (crypto)", "fapi.binance.com", 443, "/fapi/v1/ping"),
    ("News calendar: Forex Factory feed", "nfs.faireconomy.media", 443, "/ff_calendar_thisweek.json"),
    ("Earnings calendar: Nasdaq", "api.nasdaq.com", 443, NASDAQ_PATH % datetime.date.today().isoformat()),
    ("Telegram alerts", "api.telegram.org", 443, "/"),
    ("Claude alert task", "api.anthropic.com", 443, "/"),
    ("Healthchecks.io watchdog", "hc-ping.com", 443, "/"),
    ("GitHub (updates)", "github.com", 443, "/"),
]


def tls(host, port):
    ctx = ssl.create_default_context()
    with socket.create_connection((host, port), timeout=10) as s:
        with ctx.wrap_socket(s, server_hostname=host):
            return "connected"


def https(host, path):
    req = urllib.request.Request("https://%s%s" % (host, path), headers=NASDAQ_HEADERS if host == "api.nasdaq.com" else {"User-Agent": "Mozilla/5.0 MarketDesk-doctor"},
                                 data=b'{"type":"meta"}' if host == "api.hyperliquid.xyz" else None)
    if host == "api.hyperliquid.xyz":
        req.add_header("Content-Type", "application/json")
    try:
        with urllib.request.urlopen(req, timeout=15) as r:
            return "HTTP %d" % r.status, r.status < 400
    except urllib.error.HTTPError as e:
        # an answer at all means the network path works; 451 and 403 from a price source mean it refuses this country
        refused = e.code in (403, 451) and host in ("fapi.binance.com", "api.hyperliquid.xyz", "nfs.faireconomy.media")
        return "HTTP %d%s" % (e.code, " (refused from this server's location)" if refused else ""), not refused


def public_ip():
    for url in ("http://169.254.169.254/metadata/v1/interfaces/public/0/ipv4/address",):   # DigitalOcean's own metadata
        try:
            with urllib.request.urlopen(url, timeout=3) as r:
                return r.read().decode().strip()
        except Exception:
            pass
    return ""


def main():
    bad = 0
    print("Network:")
    for what, host, port, path in CHECKS:
        try:
            if path is None:
                txt, ok = tls(host, port), True
            else:
                txt, ok = https(host, path)
        except Exception as e:
            txt, ok = "no connection (%s)" % (e.__class__.__name__ if not str(e) else str(e)[:80]), False
        bad += not ok
        print("  %s %-40s %s" % ("ok  " if ok else "FAIL", what, txt))
    ip = public_ip()
    print("\nAddresses (this server's IP: %s):" % (ip or "unknown"))
    for key in ("MD_APP_HOST", "MD_CONNECTOR_HOST"):
        h = os.environ.get(key, "")
        if not h:
            print("  FAIL %-17s not set in /etc/market-desk/market-desk.env" % key); bad += 1; continue
        try:
            got = sorted({a[4][0] for a in socket.getaddrinfo(h, 443, socket.AF_INET)})
        except socket.gaierror:
            got = []
        ok = bool(got) and (not ip or ip in got)
        bad += not ok
        print("  %s %-17s %s -> %s" % ("ok  " if ok else "FAIL", key, h, ", ".join(got) or "doesn't resolve"))
    print("\n%s" % ("Everything is reachable." if not bad else "%d problem(s) above." % bad))
    return 0 if not bad else 1


if __name__ == "__main__":
    sys.exit(main())

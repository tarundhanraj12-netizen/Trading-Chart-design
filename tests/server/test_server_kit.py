"""Tests for the cloud server kit (server/): addresses and Caddyfile, the app's login, the health check's rules,
and the Mac-to-server copy check. Standard library only:  python3 -m unittest discover -s tests/server -v"""
import importlib.util, json, os, shutil, sqlite3, subprocess, sys, tempfile, textwrap, threading, time, unittest
import urllib.error, urllib.parse, urllib.request
from unittest import mock
from datetime import datetime, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def load(name, rel):
    spec = importlib.util.spec_from_file_location(name, os.path.join(ROOT, rel))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


render = load("md_render", "server/lib/render.py")
health = load("md_health", "server/lib/health.py")
vc = load("md_verify_copy", "server/lib/verify_copy.py")
doctor = load("md_doctor", "server/lib/doctor.py")


def utc(*a):
    return datetime(*a, tzinfo=timezone.utc).timestamp()


class Render(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.mkdtemp()
        self.env = os.path.join(self.d, "market-desk.env")
        shutil.copy(os.path.join(ROOT, "server", "market-desk.env.example"), self.env)
        with open(os.path.join(ROOT, "server", "Caddyfile.template")) as f:
            self.tpl = f.read()

    def tearDown(self):
        shutil.rmtree(self.d)

    def test_set_get_keeps_comments(self):
        render.set_env(self.env, "MD_APP_HOST", "desk.139-59-10-20.sslip.io")
        render.set_env(self.env, "NEW_KEY", "x")
        self.assertEqual(render.read_env(self.env)["MD_APP_HOST"], "desk.139-59-10-20.sslip.io")
        txt = open(self.env).read()
        self.assertIn("# The two web addresses", txt)
        self.assertEqual(txt.count("MD_APP_HOST="), 1)
        self.assertEqual(oct(os.stat(self.env).st_mode & 0o777), "0o600")

    def test_caddyfile_both_hosts(self):
        render.set_env(self.env, "MD_APP_HOST", "desk.139-59-10-20.sslip.io")
        render.set_env(self.env, "MD_CONNECTOR_HOST", "mcp.139-59-10-20.sslip.io")
        out = render.caddyfile(render.read_env(self.env), self.tpl)
        self.assertIn("desk.139-59-10-20.sslip.io {", out)
        self.assertIn("mcp.139-59-10-20.sslip.io {", out)
        self.assertIn("forward_auth 127.0.0.1:8767", out)
        self.assertIn("header_up Host 127.0.0.1:8765", out)
        self.assertNotIn("{{", out)
        self.assertNotIn("email", out)
        # the connector block has no login in front of it
        self.assertNotIn("forward_auth", out.split("mcp.139-59-10-20.sslip.io {")[1])

    def test_caddyfile_email_and_own_domain(self):
        env = {"MD_APP_HOST": "Desk.Example.com", "MD_CONNECTOR_HOST": "mcp.example.com", "MD_ACME_EMAIL": "me@example.com"}
        out = render.caddyfile(env, self.tpl)
        self.assertIn("\temail me@example.com\n", out)
        self.assertIn("desk.example.com {", out)

    def test_caddyfile_refuses_bad_hosts(self):
        for env in ({}, {"MD_APP_HOST": "https://desk.example.com", "MD_CONNECTOR_HOST": "mcp.example.com"},
                    {"MD_APP_HOST": "same.example.com", "MD_CONNECTOR_HOST": "same.example.com"},
                    {"MD_APP_HOST": "desk.example.com {", "MD_CONNECTOR_HOST": "mcp.example.com"},
                    {"MD_APP_HOST": "a.example.com", "MD_CONNECTOR_HOST": "b.example.com", "MD_ACME_EMAIL": "x} y"}):
            with self.assertRaises(ValueError):
                render.caddyfile(env, self.tpl)

    def test_runtime_env(self):
        render.set_env(self.env, "MD_APP_HOST", "desk.example.com")
        out = os.path.join(self.d, "runtime.env")
        self.assertEqual(render.main(["runtime", self.env, out]), 0)
        self.assertIn("MD_APP_URL=https://desk.example.com/\n", open(out).read())


class MarketHours(unittest.TestCase):
    def test_hours(self):
        # winter: New York = UTC-5
        self.assertTrue(health.market_open(utc(2026, 12, 29, 15, 0)))     # Tue 10:00 NY
        self.assertFalse(health.market_open(utc(2026, 12, 29, 22, 30)))   # Tue 17:30 NY: daily break
        self.assertFalse(health.market_open(utc(2026, 12, 26, 15, 0)))    # Saturday
        self.assertFalse(health.market_open(utc(2026, 12, 27, 16, 0)))    # Sunday 11:00 NY (move day)
        self.assertTrue(health.market_open(utc(2026, 12, 27, 23, 30)))    # Sunday 18:30 NY: open
        self.assertFalse(health.market_open(utc(2027, 1, 1, 15, 0)))      # 1 Jan
        self.assertTrue(health.market_open(utc(2027, 1, 8, 21, 0)))       # Fri 16:00 NY
        self.assertFalse(health.market_open(utc(2027, 1, 8, 22, 0)))      # Fri 17:00 NY: closed
        # summer: New York = UTC-4
        self.assertTrue(health.market_open(utc(2027, 7, 6, 22, 30)))      # Tue 18:30 NY
        self.assertFalse(health.market_open(utc(2027, 7, 6, 21, 0)))      # 17:00 NY: break


class Decide(unittest.TestCase):
    def test_two_in_a_row_then_fixed_once(self):
        bad = [("feed:fresh", False, "no new prices for 6 min while the market is open")]
        good = [("feed:fresh", True, "prices fresh (2s old)")]
        m, msgs = health.decide({}, bad, 1)
        self.assertEqual(msgs, [])
        m, msgs = health.decide(m, bad, 2)
        self.assertEqual(msgs, ["Problem: no new prices for 6 min while the market is open"])
        m, msgs = health.decide(m, bad, 3)
        self.assertEqual(msgs, [])
        m, msgs = health.decide(m, good, 4)
        self.assertEqual(msgs, ["Fixed: prices fresh (2s old)"])
        m, msgs = health.decide(m, good, 5)
        self.assertEqual(msgs, [])

    def test_one_off_blip_says_nothing(self):
        m, msgs = health.decide({}, [("disk", False, "low")], 1)
        m, msgs = health.decide(m, [("disk", True, "fine")], 2)
        self.assertEqual(msgs, [])
        self.assertEqual(m["seen"], {})


class GateWording(unittest.TestCase):
    def run_gate(self, gate):
        saved = health.setups, health.unit_state, health.http_get
        health.setups = lambda: {"feed": False, "connector": False, "login": True}
        health.unit_state = lambda name: {"ActiveState": "active"}
        health.http_get = lambda url, host=None, timeout=8: (200, b"")
        try:
            return {k: t for k, _, t in health.run_checks({}, gate=gate)}
        finally:
            health.setups, health.unit_state, health.http_get = saved

    def test_gate_does_not_call_caddy_unset(self):
        r = self.run_gate(True)
        self.assertEqual(r["unit:caddy"], "caddy: checked by mdesk status")
        self.assertEqual(r["unit:feed"], "feed: not set up yet")
        self.assertEqual(r["unit:connector"], "connector: not set up yet")

    def test_full_check_reports_caddy_state(self):
        self.assertEqual(self.run_gate(False)["unit:caddy"], "caddy service: running")


class Doctor(unittest.TestCase):
    def test_nasdaq_check_asks_what_the_app_asks(self):
        sent = []

        def fake(req, timeout=None):
            sent.append((req.full_url, dict(req.header_items()), req.data))
            r = mock.MagicMock()
            r.__enter__.return_value.status = 200
            r.__enter__.return_value.read.return_value = b"{}"
            return r

        day = "2026-12-29"
        with tempfile.TemporaryDirectory() as home, mock.patch.dict(os.environ, {"HOME": home, "MD_PERPS_OFF": "1", "MD_HISTORY_OFF": "1"}):
            app = load("md_app_for_doctor", "mac-app/server.py")
        path = [p for _, host, _, p in doctor.CHECKS if host == "api.nasdaq.com"]
        self.assertEqual(len(path), 1)
        self.assertRegex(path[0], r"^/api/calendar/earnings\?date=\d{4}-\d\d-\d\d$")
        with mock.patch("urllib.request.urlopen", fake):
            app.cal_http(app.CAL_NQ % day)
            self.assertEqual(doctor.https("api.nasdaq.com", doctor.NASDAQ_PATH % day), ("HTTP 200", True))
        self.assertEqual(sent[0], sent[1])


class Login(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d = tempfile.mkdtemp()
        os.environ["MDL_CONF"] = cls.d
        cls.L = load("md_login", "server/login/md_login.py")
        salt = "00" * 16
        cls.L.save_conf({"salt": salt, "iter": 1000, "pass": cls.L.pass_hash("correct horse battery", salt, 1000), "key": "11" * 32})
        cls.srv = cls.L.ThreadingHTTPServer(("127.0.0.1", 0), cls.L.H)
        cls.port = cls.srv.server_address[1]
        threading.Thread(target=cls.srv.serve_forever, daemon=True).start()

    @classmethod
    def tearDownClass(cls):
        cls.srv.shutdown()
        shutil.rmtree(cls.d)
        os.environ.pop("MDL_CONF", None)

    def setUp(self):
        self.L.FAILS.clear()

    def req(self, path, data=None, headers=None):
        class NR(urllib.request.HTTPRedirectHandler):
            def redirect_request(self, *a, **k):
                return None
        op = urllib.request.build_opener(NR)
        r = urllib.request.Request("http://127.0.0.1:%d%s" % (self.port, path), data=data, headers=headers or {})
        try:
            with op.open(r, timeout=10) as resp:
                return resp.status, dict(resp.headers), resp.read()
        except urllib.error.HTTPError as e:
            return e.code, dict(e.headers), e.read()

    def login(self, pw, nxt="/"):
        return self.req("/login", urllib.parse.urlencode({"password": pw, "next": nxt}).encode())

    def test_signed_out_page_load_goes_to_sign_in(self):
        code, h, _ = self.req("/auth/check", headers={"X-Forwarded-Method": "GET", "X-Forwarded-Uri": "/#watch=abc"})
        self.assertEqual(code, 302)
        self.assertTrue(h["Location"].startswith("/login?next="))

    def test_signed_out_api_call_is_refused(self):
        code, _, body = self.req("/auth/check", headers={"X-Forwarded-Method": "POST", "X-Forwarded-Uri": "/api/set"})
        self.assertEqual(code, 401)
        code, _, _ = self.req("/auth/check", headers={"X-Forwarded-Method": "GET", "X-Forwarded-Uri": "/api/data"})
        self.assertEqual(code, 401)

    def test_sign_in_then_through(self):
        code, h, _ = self.login("correct horse battery", "/#watch=z1")
        self.assertEqual(code, 303)
        self.assertEqual(h["Location"], "/#watch=z1")
        ck = h["Set-Cookie"]
        for part in ("HttpOnly", "Secure", "SameSite=Lax", "Max-Age=%d" % (60 * 86400)):
            self.assertIn(part, ck)
        val = ck.split(";")[0]
        code, _, _ = self.req("/auth/check", headers={"Cookie": "other=1; " + val, "X-Forwarded-Uri": "/api/data"})
        self.assertEqual(code, 204)

    def test_wrong_password_and_lockout(self):
        for i in range(5):
            code, _, body = self.login("wrong password!")
            self.assertEqual(code, 401)
        code, _, body = self.login("correct horse battery")
        self.assertEqual(code, 429)
        self.assertIn(b"locked", body)

    def test_forged_or_expired_cookie(self):
        c = self.L.read_conf()
        self.assertFalse(self.L.cookie_ok("9999999999.deadbeef", c))
        old = self.L.make_cookie(c, now=time.time() - 61 * 86400)
        self.assertFalse(self.L.cookie_ok(old, c))
        self.assertTrue(self.L.cookie_ok(self.L.make_cookie(c), c))
        self.assertFalse(self.L.cookie_ok(self.L.make_cookie(c), dict(c, key="22" * 32)))   # after --sign-out

    def test_next_stays_on_this_site(self):
        for bad in ("//evil.example/x", "https://evil.example/", "\\\\evil", "javascript:alert(1)"):
            self.assertEqual(self.L.safe_next(bad), "/")
        self.assertEqual(self.L.safe_next("/#watch=a"), "/#watch=a")


class CopyCheck(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.mkdtemp()
        self.mac = os.path.join(self.d, "mac")
        j = os.path.join(self.mac, "Market Desk", "data")
        os.makedirs(j)
        store = {"trades/t1": {}, "trades/t2": {}, "weeks/2026-12-21": {}, "drawings/d1": {},
                 "settings/app": {"folder": "/Users/tarun/SFP Journal", "liveData": "~/TradingCharts/live", "assets": ["EURUSD"]}}
        json.dump(store, open(os.path.join(j, "journal-data.json"), "w"))
        os.makedirs(os.path.join(self.mac, "TradingCharts", "data_live"))
        open(os.path.join(self.mac, "TradingCharts", "data_live", "NQ_15m_ET.csv"), "w").write("time_et,o,h,l,c\n1,2,3,4,5\n6,7,8,9,10\n")
        os.makedirs(os.path.join(self.mac, "TradingCharts", "monitor"))
        json.dump({"zones": [{"id": "a"}, {"id": "b"}]}, open(os.path.join(self.mac, "TradingCharts", "monitor", "zones.json"), "w"))
        open(os.path.join(self.mac, "TradingCharts", "monitor", "alerts.jsonl"), "w").write("{}\n{}\n{}\n")
        os.makedirs(os.path.join(self.mac, "TradingCharts", "history"))
        con = sqlite3.connect(os.path.join(self.mac, "TradingCharts", "history", "forex.db"))
        con.execute("create table bars(sym, t)"); con.executemany("insert into bars values(?,?)", [("EURUSD", i) for i in range(7)])
        con.commit(); con.close()

    def tearDown(self):
        shutil.rmtree(self.d)

    def test_counts(self):
        c = vc.manifest(self.mac)["counts"]
        self.assertEqual(c["journal: trades"], 2)
        self.assertEqual(c["journal: weeks"], 1)
        self.assertEqual(c["zones.json: zones"], 2)
        self.assertEqual(c["rows: " + os.path.join("TradingCharts", "data_live", "NQ_15m_ET.csv")], 3)
        self.assertEqual(c["rows: " + os.path.join("TradingCharts", "monitor", "alerts.jsonl")], 3)
        self.assertEqual(c["rows: %s [bars]" % os.path.join("TradingCharts", "history", "forex.db")], 7)

    def test_counts_reads_a_wal_database_copy_and_awkward_paths(self):
        live = os.path.join(self.d, "live.db")
        root = os.path.join(self.d, "a copy #1 ?100%")
        os.makedirs(os.path.join(root, "history"))
        dst = os.path.join(root, "history", "forex perps.db")
        src = sqlite3.connect(live)
        self.assertEqual(src.execute("pragma journal_mode=wal").fetchone()[0], "wal")
        src.execute("create table bars(t)"); src.executemany("insert into bars values(?)", [(i,) for i in range(5)])
        src.commit()
        out = sqlite3.connect(dst)
        src.backup(out)
        out.close(); src.close()
        with open(dst, "rb") as f:
            self.assertEqual(f.read(20)[18:], b"\x02\x02")   # the copy is still a WAL database
        self.assertEqual(os.listdir(os.path.dirname(dst)), ["forex perps.db"])   # and has no -wal or -shm beside it
        m = vc.manifest(root)
        self.assertEqual(m["counts"], {"rows: %s [bars]" % os.path.join("history", "forex perps.db"): 5})
        self.assertEqual(os.listdir(os.path.dirname(dst)), ["forex perps.db"])   # counting adds no files

    def test_identical_copy_passes_and_damage_is_caught(self):
        m = vc.manifest(self.mac)
        srv = os.path.join(self.d, "srv")
        shutil.copytree(self.mac, srv)
        self.assertEqual(vc.check(srv, m), 0)
        with open(os.path.join(srv, "TradingCharts", "data_live", "NQ_15m_ET.csv"), "a") as f:
            f.write("11,12,13,14,15\n")
        os.remove(os.path.join(srv, "TradingCharts", "monitor", "zones.json"))
        self.assertEqual(vc.check(srv, m), 1)

    def test_fix_paths_only_mac_home_settings(self):
        p = os.path.join(self.mac, "Market Desk", "data", "journal-data.json")
        self.assertEqual(vc.fix_paths(p, "/Users/tarun/"), 0)
        s = json.load(open(p))["settings/app"]
        self.assertEqual(s["folder"], "~/SFP Journal")
        self.assertEqual(s["liveData"], "~/TradingCharts/live")
        self.assertEqual(s["assets"], ["EURUSD"])
        self.assertEqual(len(json.load(open(p))), 5)


@unittest.skipUnless(shutil.which("rsync"), "needs rsync")
class CopyFromMac(unittest.TestCase):
    """server/copy-from-mac.sh end to end with a throwaway HOME: ssh, scp, sqlite3 and the upload are stand-ins."""

    STUBS = {
        "ssh": """
            cmd = A[-1]
            if "verify_copy.py" in cmd:
                sys.stdout.write(open(os.environ["VERIFY"]).read())
            elif "mktemp" in cmd:
                print(os.environ["INCOMING"])
            elif "install-copy" in cmd:
                r = os.environ["INCOMING"]
                sys.exit(subprocess.call([sys.executable, os.environ["VERIFY"], "check", r + "/home", r + "/manifest.json"]))
        """,
        "scp": "shutil.copy(A[-2], os.environ['INCOMING'] + '/manifest.json')",
        "rsync": """
            if ":" in A[-1]:
                shutil.copytree(A[-2], os.environ["INCOMING"] + "/home")
            else:
                os.execv(os.environ["RSYNC"], ["rsync"] + A)
        """,
        "sqlite3": "shutil.copy(A[0], A[1].split(\"'\")[1])",
    }

    def setUp(self):
        self.d = tempfile.mkdtemp()
        self.home, self.stub, self.incoming = (os.path.join(self.d, n) for n in ("home", "stub", "incoming"))
        for d in (self.stub, self.incoming):
            os.makedirs(d)
        for name, body in self.STUBS.items():
            p = os.path.join(self.stub, name)
            with open(p, "w") as f:
                f.write("#!%s\nimport os, shutil, subprocess, sys\nA = sys.argv[1:]\n" % sys.executable + textwrap.dedent(body))
            os.chmod(p, 0o755)
        self.files = ["Market Desk/data/journal-data.json", "Market Desk/data/ctrader-imported.json",
                      "TradingCharts/forexfactory_calendar_ET.csv", "TradingCharts/earnings_calendar_ET.csv",
                      "TradingCharts/monitor/zones.json", "TradingCharts/monitor/weekplan.json",
                      "TradingCharts/monitor/state.json", "TradingCharts/monitor/alerts.jsonl", "SFP Journal/studies/board.json"]
        self.history = ["TradingCharts/data_live/NQ_15m_ET.csv", "TradingCharts/history/forex.db"]
        for rel in self.files + self.history:
            p = os.path.join(self.home, rel)
            os.makedirs(os.path.dirname(p), exist_ok=True)
            with open(p, "w") as f:
                f.write("" if rel.endswith(".db") else "{}\n")

    def tearDown(self):
        shutil.rmtree(self.d)

    def copy(self, *args):
        env = {"HOME": self.home, "PATH": self.stub + ":/usr/bin:/bin", "INCOMING": self.incoming,
               "RSYNC": shutil.which("rsync"), "VERIFY": os.path.join(ROOT, "server", "lib", "verify_copy.py")}
        r = subprocess.run(["bash", os.path.join(ROOT, "server", "copy-from-mac.sh"), "root@203.0.113.7"] + list(args),
                           env=env, capture_output=True, text=True, timeout=60)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        return r.stdout

    def sent(self):
        root = os.path.join(self.incoming, "home")
        return sorted(os.path.relpath(os.path.join(d, f), root).replace(os.sep, "/") for d, _, fs in os.walk(root) for f in fs)

    def test_everything_by_default(self):
        out = self.copy()
        self.assertEqual(self.sent(), sorted(self.files + self.history))
        self.assertIn("all identical", out)

    def test_no_history_sends_only_your_files_and_still_checks_them(self):
        out = self.copy("--no-history")
        self.assertEqual(self.sent(), sorted(self.files))
        self.assertIn("skipped: --no-history", out)
        self.assertIn("%d files, all identical" % len(self.files), out)

    def test_no_history_dry_run_sends_nothing(self):
        out = self.copy("--dry-run", "--no-history")
        self.assertEqual(os.listdir(self.incoming), [])
        self.assertIn("%d files" % len(self.files), out)


class Units(unittest.TestCase):
    def test_every_service_restarts_and_runs_as_marketdesk(self):
        d = os.path.join(ROOT, "server", "systemd")
        for f in os.listdir(d):
            with open(os.path.join(d, f)) as fh:
                txt = fh.read()
            if f.endswith(".service") and "Type=simple" in txt:
                self.assertIn("Restart=always", txt, f)
                self.assertIn("User=marketdesk", txt, f)
                self.assertIn("StartLimitIntervalSec=0", txt, f)
                self.assertIn("ProtectSystem=strict", txt, f)
                self.assertEqual(txt.count("RestartSec="), 1, f)

    def test_chart_pictures_installs_what_it_needs_before_playwright_runs(self):
        with open(os.path.join(ROOT, "server", "extras", "chart-pictures.sh")) as f:
            txt = f.read()
        self.assertIn("for pkg in python3-venv libatomic1; do", txt)
        self.assertIn('apt-get install -y -q "$pkg"', txt)
        self.assertLess(txt.index("libatomic1; do"), txt.index('bash "$SETUP" --install'))

    def test_timers_are_started_not_only_enabled(self):
        with open(os.path.join(ROOT, "server", "mdesk")) as f:
            txt = f.read()
        self.assertIn('systemctl enable --quiet --now "${TIMERS[@]}"', txt)
        for line in txt.splitlines():
            if "systemctl enable" in line and "TIMERS" in line:
                self.assertIn("--now", line)

    def test_crash_test_kills_the_main_process_and_carries_on(self):
        with open(os.path.join(ROOT, "server", "mdesk")) as f:
            body = f.read().split("cmd_crash_test() {")[1].split("\n}\n")[0]
        kill = [l for l in body.splitlines() if l.strip().startswith("systemctl kill")]
        self.assertEqual(len(kill), 1)
        self.assertIn("--kill-whom=main -s KILL", kill[0])
        self.assertIn("bad=1; continue; }", kill[0])

    def test_monitor_link_follows_the_server_address(self):
        os.environ["MD_APP_URL"] = "https://desk.example.com/"
        try:
            sys.path.insert(0, os.path.join(ROOT, "monitor"))
            m = load("zm_server_link", "monitor/zone_monitor.py")
            self.assertEqual(m.CHART, "https://desk.example.com/#watch=")
            self.assertEqual(m.OPEN_AT, "Open chart")
        finally:
            os.environ.pop("MD_APP_URL", None)
            sys.path.remove(os.path.join(ROOT, "monitor"))


if __name__ == "__main__":
    unittest.main()

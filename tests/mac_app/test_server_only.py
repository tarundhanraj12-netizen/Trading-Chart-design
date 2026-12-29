"""Tests for "use the server app only" (SV1, 29 Dec 2026): mac-app/use-server.sh, pull-backup.sh and the launchers
install.sh makes. Each script runs under a throwaway HOME with stand-ins for launchctl, curl, ssh, scp, open, pgrep,
pkill and lsof first on PATH, so nothing on this Mac is touched and nothing is sent anywhere. Mac only (skipped on the
server).

    python3 -m unittest discover -s tests/mac_app -v
"""
import io, json, os, plistlib, shutil, subprocess, sys, tarfile, tempfile, textwrap, unittest

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
MAC = os.path.join(ROOT, "mac-app")
URL = "https://desk.203-0-113-7.sslip.io"
FEED, MON, CONN, LINK = ("com.sfpjournal.livefeed", "com.sfpjournal.zonemonitor",
                         "com.sfpjournal.mdconnector", "com.sfpjournal.publiclink")

STUBS = {
    "launchctl": """
        S = os.path.join(os.environ["STUB"], "launchd.json")
        st = json.load(open(S)) if os.path.exists(S) else {"loaded": [], "disabled": []}
        cmd = A[0]
        rc = 0
        if cmd == "print":
            rc = 0 if A[1].split("/")[-1] in st["loaded"] else 113
        elif cmd == "print-disabled":
            print("disabled services = {")
            for l in st["disabled"]:
                print('\\t"%s" => disabled' % l)
            print("}")
        elif cmd == "disable":
            st["disabled"] = sorted(set(st["disabled"]) | {A[1].split("/")[-1]})
        elif cmd == "enable":
            st["disabled"] = [l for l in st["disabled"] if l != A[1].split("/")[-1]]
        elif cmd == "bootout":
            l = A[1].split("/")[-1]
            rc = 0 if l in st["loaded"] else 3
            st["loaded"] = [x for x in st["loaded"] if x != l]
        elif cmd == "bootstrap":
            l = os.path.basename(A[2])[:-len(".plist")]
            if l in st["disabled"] or not os.path.exists(A[2]):
                rc = 5
            else:
                st["loaded"] = sorted(set(st["loaded"]) | {l})
        json.dump(st, open(S, "w"))
        sys.exit(rc)
    """,
    "curl": """
        url = [a for a in A if a.startswith("http")][-1]
        out = A[A.index("-o") + 1] if "-o" in A else None
        base = "https://raw.githubusercontent.com/"
        if url.startswith(base):
            rel = url[len(base):].split("/", 3)[3].replace("%20", " ")
            shutil.copy(os.path.join(os.environ["REPO"], rel), out)
        elif url.startswith("https://unpkg.com/"):
            open(out, "w").write("// LightweightCharts stand-in\\n")
        elif url.startswith("http://127.0.0.1"):
            sys.exit(int(os.environ.get("LOCAL_RC", "7")))
        else:
            sys.exit(int(os.environ.get("REMOTE_RC", "0")))
    """,
    "open": "",
    "lsof": "sys.exit(1)",
    "pgrep": "sys.exit(0 if os.environ.get('APP_RUNNING') else 1)",
    "pkill": "",
    # the server: runs the script's own remote command against a folder standing in for /home/marketdesk/backups
    "ssh": """
        if os.environ.get("SSH_RC"):
            sys.exit(int(os.environ["SSH_RC"]))
        srv = os.environ["SERVER"]
        p = subprocess.run(["/bin/bash", "-c", A[-1].replace("/home/marketdesk/backups", srv)], capture_output=True, text=True)
        sys.stdout.write(p.stdout.replace(srv, "/home/marketdesk/backups"))
        sys.exit(p.returncode)
    """,
    "stat": "print(os.path.getsize(A[-1]))",   # GNU `stat -c %s`, as on the server
    "scp": """
        src = os.path.join(os.environ["SERVER"], os.path.basename(A[-2].split(":", 1)[1]))
        data = open(src, "rb").read()
        if os.environ.get("SCP_CUT"):
            data = data[:len(data) // 2]
        open(A[-1], "wb").write(data)
    """,
}


@unittest.skipUnless(sys.platform == "darwin", "Mac scripts")
class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.home = os.path.join(self.tmp, "home")
        self.stub = os.path.join(self.tmp, "stub")
        self.server = os.path.join(self.tmp, "server")
        self.desk = os.path.join(self.home, "Market Desk")
        self.agents = os.path.join(self.home, "Library", "LaunchAgents")
        self.app = os.path.join(self.home, "Applications", "Market Desk.app", "Contents", "MacOS", "MarketDesk")
        self.command = os.path.join(self.desk, "Open Market Desk.command")
        for d in (self.home, self.stub, self.server):
            os.makedirs(d)
        for name, body in STUBS.items():
            p = os.path.join(self.stub, name)
            with open(p, "w") as f:
                f.write("#!%s\nimport json, os, shutil, subprocess, sys\nA = sys.argv[1:]\n" % sys.executable)
                f.write("open(os.path.join(os.environ['STUB'], 'calls'), 'a').write(json.dumps([%r] + A) + '\\n')\n" % name)
                f.write(textwrap.dedent(body))
            os.chmod(p, 0o755)

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def run_sh(self, *args, stdin="", **env):
        e = {"HOME": self.home, "PATH": self.stub + ":/usr/bin:/bin", "STUB": self.stub, "SERVER": self.server, "REPO": ROOT,
             "TMPDIR": self.tmp}
        e.update(env)
        return subprocess.run(["/bin/bash"] + list(args), env=e, input=stdin, capture_output=True, text=True, timeout=60)

    def calls(self, name=None):
        try:
            with open(os.path.join(self.stub, "calls")) as f:
                c = [json.loads(line) for line in f]
        except FileNotFoundError:
            return []
        return [x for x in c if name is None or x[0] == name]

    def forget(self):
        if os.path.exists(os.path.join(self.stub, "calls")):
            os.remove(os.path.join(self.stub, "calls"))

    def read(self, p):
        with open(p, encoding="utf-8") as f:
            return f.read()

    def write(self, p, s):
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "w", encoding="utf-8") as f:
            f.write(s)

    def install(self):
        r = self.run_sh(os.path.join(MAC, "install.sh"))
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        return r

    def launchd(self, loaded=None, disabled=None):
        p = os.path.join(self.stub, "launchd.json")
        if loaded is not None:
            self.write(p, json.dumps({"loaded": loaded, "disabled": disabled or []}))
        return json.loads(self.read(p)) if os.path.exists(p) else {"loaded": [], "disabled": []}

    def agent(self, *labels):
        for l in labels:
            self.write(os.path.join(self.agents, l + ".plist"), "<plist/>")


def without_block(s):
    """A launcher as install.sh made it before SV1."""
    a, b = s.index("# server-choice:"), s.index("# server-choice end\n") + len("# server-choice end\n")
    return s[:a] + s[b:]


def block(s):
    return s[s.index("# server-choice:"):s.index("# server-choice end\n")]


class Launchers(Base):
    def test_one_block_in_all_three_places(self):
        blocks = {block(self.read(os.path.join(MAC, n))) for n in ("install.sh", "use-server.sh", "Open Market Desk.command")}
        self.assertEqual(len(blocks), 1)

    def opened(self, launcher):
        self.forget()
        r = self.run_sh(launcher, LOCAL_RC="0")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        return [c[1:] for c in self.calls("open") if c[1] != "-Ra"]

    def test_install_launchers_follow_the_choice_and_update_keeps_it(self):
        self.install()
        choice = os.path.join(self.desk, "server-url")
        self.assertIn("--app=http://127.0.0.1:8765/", self.opened(self.app)[0])
        self.write(choice, URL + "/\n")
        out = self.install().stdout
        self.assertEqual(self.read(choice), URL + "/\n")
        self.assertIn("opens the server app: " + URL, out)
        for f in ("use-server.sh", "pull-backup.sh"):
            self.assertEqual(self.read(os.path.join(self.desk, f)), self.read(os.path.join(MAC, f)))
        self.assertIn("--app=" + URL + "/", self.opened(self.app)[0])
        self.assertEqual(self.calls("curl"), [])                      # the Mac's own server isn't looked for or started
        self.assertEqual(self.opened(self.command), [[URL + "/"]])


class UseServer(Base):
    def setUp(self):
        super().setUp()
        self.install()
        for p in (self.app, self.command):                            # this Mac's launchers are from before SV1
            self.write(p, without_block(self.read(p)))
        self.agent(FEED, MON, CONN, LINK)
        self.launchd(loaded=[FEED, MON, CONN, LINK])
        self.forget()
        self.script = os.path.join(MAC, "use-server.sh")
        self.choice = os.path.join(self.desk, "server-url")
        self.list = os.path.join(self.desk, "server-disabled")

    def use(self, *args, **kw):
        return self.run_sh(self.script, *(args or (URL,)), **kw)

    def test_switches_launchers_and_jobs_then_off_restores(self):
        before = self.read(self.app)
        journal = os.path.join(self.desk, "data", "journal-data.json")
        self.write(journal, "{}")
        r = self.use(stdin="\n\n\n\n")                                 # Return = yes for the four jobs
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(self.read(self.choice), URL + "/\n")
        for p in (self.app, self.command):
            self.assertIn("# server-choice:", self.read(p))
            self.assertTrue(os.access(p, os.X_OK))
        self.assertEqual(without_block(self.read(self.app)), before)   # only the block was added
        self.assertEqual(self.launchd(), {"loaded": [], "disabled": sorted([FEED, MON, CONN, LINK])})
        self.assertEqual(self.read(self.list), "".join("%s loaded\n" % l for l in (FEED, MON, CONN, LINK)))
        self.run_sh(self.app)
        self.assertIn("--app=" + URL + "/", self.calls("open")[-1])

        r = self.use("--off")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(self.launchd(), {"loaded": sorted([FEED, MON, CONN, LINK]), "disabled": []})
        self.assertFalse(os.path.exists(self.choice))
        self.assertFalse(os.path.exists(self.list))
        self.assertEqual(self.read(journal), "{}")
        self.assertEqual(sorted(os.listdir(self.agents)), sorted(l + ".plist" for l in (FEED, MON, CONN, LINK)))
        self.forget()
        self.run_sh(self.app, LOCAL_RC="0")
        self.assertIn("--app=http://127.0.0.1:8765/", self.calls("open")[-1])

    def test_no_and_no_answer_leave_jobs_running(self):
        for answers in ("n\nn\nn\nn\n", ""):                            # said no; input closed
            r = self.use(stdin=answers)
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            self.assertEqual(self.launchd()["disabled"], [])
            self.assertEqual(len(self.launchd()["loaded"]), 4)
            self.assertFalse(os.path.exists(self.list))

    def test_only_what_it_switched_off_is_switched_on(self):
        # monitor: not installed. connector: the user had already switched it off. link: installed but not running.
        os.remove(os.path.join(self.agents, MON + ".plist"))
        self.launchd(loaded=[FEED], disabled=[CONN])
        r = self.use(stdin="y\ny\n")
        self.assertIn("zone monitor (%s): not found" % MON, r.stdout)
        self.assertIn("(%s): already off" % CONN, r.stdout)
        self.assertEqual(self.read(self.list), "%s loaded\n%s unloaded\n" % (FEED, LINK))
        r = self.use(stdin="")                                          # a second run keeps the record
        self.assertEqual(self.read(self.list), "%s loaded\n%s unloaded\n" % (FEED, LINK))
        self.use("--off")
        self.assertEqual(self.launchd(), {"loaded": [FEED], "disabled": [CONN]})

    def test_a_job_that_cannot_start_stays_on_the_list(self):
        self.use(stdin="y\ny\ny\ny\n")
        os.remove(os.path.join(self.agents, FEED + ".plist"))
        r = self.use("--off")
        self.assertIn("%s: not found any more" % FEED, r.stdout)
        self.assertFalse(os.path.exists(self.list))

    def test_app_server_is_stopped_only_on_yes(self):
        r = self.use(stdin="n\nn\nn\nn\n\n", APP_RUNNING="1")           # Return = no
        self.assertIn("own server", r.stdout)
        self.assertEqual(self.calls("pkill"), [])
        self.use(stdin="n\nn\nn\nn\ny\n", APP_RUNNING="1")
        self.assertEqual(self.calls("pkill"), [["pkill", "-f", os.path.join(self.desk, "server.py")]])

    def test_bad_address_or_unreachable_changes_nothing(self):
        before = self.read(self.app)
        for args, env in ((("http://desk.example.com",), {}), (("https://x/$(id)",), {}), ((URL,), {"REMOTE_RC": "6"}), ((), {})):
            r = self.run_sh(self.script, *args, stdin="y\ny\ny\ny\n", **env)
            self.assertNotEqual(r.returncode, 0, args)
        self.assertEqual(self.read(self.app), before)
        self.assertFalse(os.path.exists(self.choice))
        self.assertEqual(self.calls("launchctl"), [])


class PullBackup(Base):
    def setUp(self):
        super().setUp()
        os.makedirs(self.desk)
        self.script = os.path.join(MAC, "pull-backup.sh")
        self.out = os.path.join(self.desk, "server-backups")

    def backup(self, day, path=None):
        p = path or os.path.join(self.server, "market-desk-%s.tar.gz" % day)
        with tarfile.open(p, "w:gz") as t:
            data = os.urandom(4000)
            info = tarfile.TarInfo("Market Desk/data/journal-data.json"); info.size = len(data)
            t.addfile(info, io.BytesIO(data))
        return p

    def pull(self, *args, **env):
        return self.run_sh(self.script, *(args or ("root@203.0.113.7",)), **env)

    def test_copies_the_newest_and_checks_it(self):
        self.backup("2026-12-27"); newest = self.backup("2026-12-28")
        self.write(os.path.join(self.server, "market-desk-2026-12-29.tar.gz.tmp"), "half written")
        r = self.pull()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(os.listdir(self.out), ["market-desk-2026-12-28.tar.gz"])
        got = os.path.join(self.out, "market-desk-2026-12-28.tar.gz")
        with open(got, "rb") as a, open(newest, "rb") as b:
            self.assertEqual(a.read(), b.read())
        self.assertEqual(os.stat(got).st_mode & 0o777, 0o600)
        self.assertEqual(os.stat(self.out).st_mode & 0o777, 0o700)

    def test_keeps_the_newest_14_and_nothing_else_is_touched(self):
        os.makedirs(self.out)
        for d in range(1, 17):
            self.write(os.path.join(self.out, "market-desk-2026-11-%02d.tar.gz" % d), "old")
        self.write(os.path.join(self.out, "my notes.txt"), "keep")
        self.backup("2026-12-28")
        self.assertEqual(self.pull().returncode, 0)
        names = sorted(os.listdir(self.out))
        self.assertIn("my notes.txt", names)
        kept = [n for n in names if n.endswith(".tar.gz")]
        self.assertEqual(len(kept), 14)
        self.assertEqual((kept[0], kept[-1]), ("market-desk-2026-11-04.tar.gz", "market-desk-2026-12-28.tar.gz"))

    def test_failures_keep_the_good_copy(self):
        self.backup("2026-12-28")
        self.assertEqual(self.pull().returncode, 0)
        good = os.path.join(self.out, "market-desk-2026-12-28.tar.gz")
        with open(good, "rb") as f:
            was = f.read()
        for env in ({"SCP_CUT": "1"}, {"SSH_RC": "255"}):
            self.assertNotEqual(self.pull(**env).returncode, 0, env)
        self.write(os.path.join(self.server, "market-desk-2026-12-29.tar.gz"), "not a tar file")
        r = self.pull()
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("damaged", r.stderr)
        self.assertEqual(os.listdir(self.out), ["market-desk-2026-12-28.tar.gz"])
        with open(good, "rb") as f:
            self.assertEqual(f.read(), was)

    def test_no_backup_on_the_server_and_bad_arguments(self):
        r = self.pull()
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("mdesk backup", r.stderr)
        for args in (("-oProxyCommand=x@y",), ("root",), ("root@host", "--nope"), ("root@-x",)):
            self.assertNotEqual(self.pull(*args).returncode, 0, args)

    def test_install_and_uninstall_daily(self):
        r = self.pull("root@203.0.113.7", "--install-daily")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        pl = os.path.join(self.agents, "com.marketdesk.pull-backup.plist")
        with open(pl, "rb") as f:
            p = plistlib.load(f)
        me = os.path.join(self.desk, "pull-backup.sh")
        self.assertEqual(p["ProgramArguments"], ["/bin/bash", me, "root@203.0.113.7"])
        self.assertEqual(p["StartCalendarInterval"], {"Hour": 23, "Minute": 30})
        self.assertEqual(p["EnvironmentVariables"], {"MD_PULL_BATCH": "1"})
        self.assertEqual(self.read(me), self.read(self.script))
        self.assertEqual(self.launchd()["loaded"], ["com.marketdesk.pull-backup"])
        # the job's own command works, and asks ssh never to prompt
        self.backup("2026-12-28")
        self.assertEqual(self.run_sh(*p["ProgramArguments"][1:], **p["EnvironmentVariables"]).returncode, 0)
        self.assertIn("BatchMode=yes", self.calls("ssh")[-1])
        r = self.pull("--uninstall-daily")
        self.assertEqual(r.returncode, 0)
        self.assertFalse(os.path.exists(pl))
        self.assertEqual(self.launchd()["loaded"], [])
        self.assertEqual(os.listdir(self.out), ["market-desk-2026-12-28.tar.gz"])


if __name__ == "__main__":
    unittest.main()

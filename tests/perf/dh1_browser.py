#!/usr/bin/env python3
"""DH1 in a real browser: a perp opened after many others gets its history on the chart.

Starts mac-app/server.py of the given tree in a scratch HOME on port 18765, with the fake Hyperliquid and Binance of the
tests (no network, nothing real), 60 perps opened before, then ETH opened on the Chart tab in headless Chrome, driven
over its debugging pipe (standard library only, no Playwright).

    python3 tests/perf/dh1_browser.py <lwc.js> [tree]        tree: the repository to test (default: this one)
"""
import datetime, faulthandler, importlib.util, json, os, shutil, subprocess, sys, tempfile, threading, time
faulthandler.dump_traceback_later(100, exit=True)

HERE = os.path.dirname(os.path.abspath(__file__))
LWC = os.path.abspath(sys.argv[1])
ROOT = os.path.abspath(sys.argv[2]) if len(sys.argv) > 2 else os.path.dirname(os.path.dirname(HERE))
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
PORT = 18765

tmp = tempfile.mkdtemp(prefix="dh1-")
os.environ.update(HOME=tmp, MD_PORT=str(PORT), MD_CAL_OFF="1", MD_PERPS_OFF="1",
                  MD_HISTORY_DIR=os.path.join(tmp, "history"))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(HERE)), "tests", "marketdata"))
from test_hyperliquid import Fake, FakeBinance  # noqa: E402


def load(name, path, **kw):
    spec = importlib.util.spec_from_file_location(name, path, **kw)
    m = importlib.util.module_from_spec(spec)
    sys.modules[name] = m
    spec.loader.exec_module(m)
    return m


pkg = os.path.join(ROOT, "marketdata")
load("marketdata", os.path.join(pkg, "__init__.py"), submodule_search_locations=[pkg])
import marketdata.hyperliquid as hl, marketdata.binance as bn, marketdata.perps as pm  # noqa: E402

os.makedirs(os.path.join(tmp, "app"))
subprocess.run([sys.executable, os.path.join(ROOT, "local-app", "build_local.py"), os.path.join(ROOT, "app", "market-desk.html"),
                os.path.join(ROOT, "local-app", "shim.js"), os.path.join(tmp, "app", "index.html")], check=True, capture_output=True)
shutil.copy(LWC, os.path.join(tmp, "app", "lwc.js"))
srv = load("md_server", os.path.join(ROOT, "mac-app", "server.py"))
srv.APP = os.path.join(tmp, "app")
srv.DATA = os.path.join(tmp, "data")                 # the journal file too: nothing is written next to the code
srv.DB = os.path.join(srv.DATA, "journal-data.json")
srv.STORE.clear()
srv.STORE["settings/app"] = {"folder": "~/md-test", "lastBackup": datetime.date.today().isoformat()}
fake, bget = Fake(time.time), FakeBinance(time.time)
srv.PERPS, srv.PERPS_MOD = pm.Perps(hl.Hyperliquid(post=fake), bn.Binance(get=bget)), pm
srv.history_start()
for n in range(60):                                  # the perps opened before, as on the server
    srv.HIST_PERPS.opened("xyz:C%02d" % n)
httpd = srv.ThreadingHTTPServer(("127.0.0.1", PORT), srv.H)
threading.Thread(target=httpd.serve_forever, daemon=True).start()


class Chrome:
    def __init__(self):
        to_r, to_w = os.pipe()
        from_r, from_w = os.pipe()

        def fds():
            a, b = os.dup(to_r), os.dup(from_w)
            os.dup2(a, 3)
            os.dup2(b, 4)
        self.p = subprocess.Popen([CHROME, "--headless=new", "--remote-debugging-pipe", "--no-first-run", "--use-mock-keychain", "--password-store=basic", "--no-proxy-server",
                                   "--user-data-dir=" + os.path.join(tmp, "chrome"), "--window-size=1440,900"],
                                  preexec_fn=fds, close_fds=False, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                                  env=dict(os.environ, HOME=tmp))
        os.close(to_r)
        os.close(from_w)
        self.w, self.r, self.buf, self.n, self.session = to_w, from_r, b"", 0, None

    def call(self, method, **params):
        self.n += 1
        m = {"id": self.n, "method": method, "params": params}
        if self.session:
            m["sessionId"] = self.session
        os.write(self.w, json.dumps(m).encode() + b"\0")
        while True:
            while b"\0" not in self.buf:
                d = os.read(self.r, 1 << 16)
                if not d:
                    raise OSError("Chrome closed")
                self.buf += d
            one, self.buf = self.buf.split(b"\0", 1)
            j = json.loads(one)
            if j.get("id") == self.n:
                if "error" in j:
                    raise OSError(j["error"])
                return j["result"]

    def js(self, code):
        r = self.call("Runtime.evaluate", expression=code, returnByValue=True, awaitPromise=True)
        if "exceptionDetails" in r:
            raise OSError(r["exceptionDetails"]["exception"].get("description"))
        return r["result"].get("value")


STATE = """(()=>{const {EX,DK}=mdState();const t=x=>x?new Date(x*1000).toISOString().slice(0,16):null;
 const h=(__mdHS.hs()["HL:ETH"]||{}).v;return{sym:EX.sym,tf:EX.tf,bars:EX.bars.length,first:t(EX.bars[0]&&EX.bars[0].time),
 history:h?h.m15.length:0}})()"""
bad = 0
c = Chrome()
try:
    tid = c.call("Target.createTarget", url="about:blank")["targetId"]
    c.session = c.call("Target.attachToTarget", targetId=tid, flatten=True)["sessionId"]
    c.call("Page.enable")
    view = {"sfpView": "exec", "sfpExSym": "HL:ETH", "sfpExTf": "m15", "sfpLocalInit": "1"}
    c.call("Page.addScriptToEvaluateOnNewDocument",
           source="for(const [k,v] of Object.entries(%s))localStorage.setItem(k,v)" % json.dumps(view))
    c.call("Page.navigate", url="http://127.0.0.1:%d/" % PORT)
    for _ in range(300):
        time.sleep(0.1)
        if c.js("typeof mdState==='function'&&!!mdState().EX.chart&&mdState().EX.bars.length>0"):
            break
    time.sleep(3)
    loaded = c.js(STATE)
    print("loaded       ", json.dumps(loaded))
    for _ in range(6):
        c.js("mdState().EX.chart.timeScale().setVisibleLogicalRange({from:10,to:200})")
        time.sleep(1.5)
    back = c.js(STATE)
    print("scrolled back", json.dumps(back))
    for name, ok in (("the chart is ETH 15m", loaded["sym"] == "HL:ETH" and loaded["tf"] == "m15"),
                     ("history is read on the first open", loaded["history"] > 0),
                     ("scrolling back goes further than the perps chart's own candles (21 days)",
                      back["bars"] > 10000 and back["first"] < loaded["first"] or back["bars"] >= loaded["bars"] + 10000)):
        print("PASS" if ok else "FAIL", name)
        bad += not ok
finally:
    c.p.terminate()
    c.p.wait(10)
    srv.HIST_PERPS.stop = True
    httpd.shutdown()
    shutil.rmtree(tmp, ignore_errors=True)
print("%d failed" % bad)
sys.exit(1 if bad else 0)
